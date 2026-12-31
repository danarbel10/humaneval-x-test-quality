"""Runs all techniques on one problem and collects the results."""
from concurrent.futures import ThreadPoolExecutor

from . import coverage, inputs, mutation
from .differential import compare, probe
from .paths import PROBLEMS
from .toolchain import Java
from .workspace import IMPROVED, ORIGINAL, Program, build, run_tests


def evaluate_suite(java: Java, reference: Program, reference_out: list, suite: str) -> dict:
    """Coverage + mutation testing + a check of every surviving mutant."""
    result = coverage.measure(java, reference, suite)
    mutants = mutation.run(java, reference, suite)
    result.update(mutation.score(mutants))

    def describe(m) -> dict:
        row = {"line": m.line, "source": m.source, "operator": m.operator,
               "change": m.description, "status": m.status, "verdict": "killed",
               "witness_input": "", "reference_output": "", "mutant_output": ""}
        if not m.killed:
            # The mutated Solution.class comes first, so it hides the original one.
            found = compare(reference_out, probe(java, [m.class_dir, reference.classes]))
            row["verdict"] = "real bug missed" if found["differences"] else "probably equivalent"
            row["witness_input"] = found["input"]
            row["reference_output"] = found["expected"]
            row["mutant_output"] = found["actual"]
        return row

    with ThreadPoolExecutor(4) as pool:
        result["mutants"] = list(pool.map(describe, mutants))

    verdicts = [row["verdict"] for row in result["mutants"]]
    result["real_bugs_missed"] = verdicts.count("real bug missed")
    result["probably_equivalent"] = verdicts.count("probably equivalent")
    # Equivalent mutants cannot be killed by any test, so this score ignores them.
    useful = result["mutants_total"] - result["probably_equivalent"]
    result["adjusted_score"] = round(100 * result["mutants_killed"] / useful, 1) if useful else 100.0
    return result


def check_faulty_program(java: Java, problem, oracle_out: list, file) -> dict:
    """Does a hand-written wrong program pass the tests? Is it really wrong?"""
    program = build(java, problem, file.stem, file.read_text(encoding="utf-8"))
    found = compare(oracle_out, probe(java, [program.classes]))
    if not found["differences"]:
        raise RuntimeError(f"{file.name} is not faulty on any probe input")
    return {"program": file.stem,
            "passes_original_tests": run_tests(java, program, ORIGINAL),
            "passes_improved_tests": run_tests(java, program, IMPROVED),
            "wrong_probe_inputs": found["differences"], "probe_inputs": len(oracle_out),
            "example_input": found["input"], "correct_output": found["expected"],
            "program_output": found["actual"]}


def evaluate(java: Java, problem) -> dict:
    material = PROBLEMS / problem.key
    reference = build(java, problem, "reference", problem.solution_source)
    oracle = build(java, problem, "oracle",
                   (material / "Oracle.java").read_text(encoding="utf-8"))

    # Sanity check: our oracle must agree with both test suites.
    for suite in (ORIGINAL, IMPROVED):
        if not run_tests(java, oracle, suite):
            raise RuntimeError(f"{problem.task_id}: the oracle fails {suite}")

    reference_out = probe(java, [reference.classes])
    oracle_out = probe(java, [oracle.classes])
    faulty = sorted((material / "faulty").glob("*.java"))
    with ThreadPoolExecutor(2) as pool:
        original = pool.submit(evaluate_suite, java, reference, reference_out, ORIGINAL)
        improved = pool.submit(evaluate_suite, java, reference, reference_out, IMPROVED)
        programs = [check_faulty_program(java, problem, oracle_out, f) for f in faulty]
        return {
            "task_id": problem.task_id,
            "function": inputs.signature(problem)[1],
            "probe_inputs": len(oracle_out),
            "inputs": inputs.analyse(java, problem),
            "faulty_programs": programs,
            "reference_vs_oracle": compare(oracle_out, reference_out),
            "original": original.result(),
            "improved": improved.result(),
        }
