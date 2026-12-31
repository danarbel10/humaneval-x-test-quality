"""Writes the results as CSV, JSON and a readable table."""
import csv
import json

from .paths import RESULTS


def write_csv(name: str, rows: list) -> None:
    RESULTS.mkdir(exist_ok=True)
    with open(RESULTS / name, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def summary_rows(results: list) -> list:
    rows = []
    for r in results:
        old, new, space = r["original"], r["improved"], r["inputs"]
        rows.append({
            "task_id": r["task_id"], "function": r["function"],
            "test_calls": space["test_calls"],
            "different_outputs": space["different_outputs"],
            "throw_statements": space["throw_statements"],
            "line_coverage": old["line_pct"], "branch_coverage": old["branch_pct"],
            "mutants": old["mutants_total"], "killed": old["mutants_killed"],
            "mutation_score": old["mutation_score"],
            "real_bugs_missed": old["real_bugs_missed"],
            "probably_equivalent": old["probably_equivalent"],
            "adjusted_score": old["adjusted_score"],
            "input_categories": f'{space["categories_covered"]}/{space["categories_total"]}',
            "improved_line_coverage": new["line_pct"],
            "improved_branch_coverage": new["branch_pct"],
            "improved_mutation_score": new["mutation_score"],
            "improved_real_bugs_missed": new["real_bugs_missed"],
            "improved_adjusted_score": new["adjusted_score"],
            "reference_wrong_inputs": r["reference_vs_oracle"]["differences"],
            "probe_inputs": r["probe_inputs"],
        })
    return rows


def write_all(results: list) -> None:
    def flat(rows_of):
        return [{"task_id": r["task_id"], **row} for r in results for row in rows_of(r)]

    write_csv("summary.csv", summary_rows(results))
    write_csv("mutants_original.csv", flat(lambda r: r["original"]["mutants"]))
    write_csv("mutants_improved.csv", flat(lambda r: r["improved"]["mutants"]))
    write_csv("input_categories.csv", flat(lambda r: r["inputs"]["categories"]))
    write_csv("faulty_programs.csv", flat(lambda r: r["faulty_programs"]))
    write_csv("reference_errors.csv", flat(lambda r: [
        {"probe_inputs": r["probe_inputs"], **r["reference_vs_oracle"]}]))
    (RESULTS / "results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")


def print_table(results: list) -> None:
    print(f'\n{"problem":<10}{"line%":>7}{"branch%":>9}{"mutation%":>11}'
          f'{"missed bugs":>13}{"inputs":>8}{"improved%":>11}{"reference errors":>18}')
    for row in summary_rows(results):
        print(f'{row["task_id"]:<10}{row["line_coverage"]:>7}{row["branch_coverage"]:>9}'
              f'{row["mutation_score"]:>11}{row["real_bugs_missed"]:>13}'
              f'{row["input_categories"]:>8}{row["improved_mutation_score"]:>11}'
              f'{row["reference_wrong_inputs"]:>18}')
