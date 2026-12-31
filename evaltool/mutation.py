"""Technique 2: mutation testing with PIT."""
import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

from .toolchain import Java, tool_classpath
from .workspace import Program

# STRONGER = PIT's default operators plus removed conditions.
# INLINE_CONSTS changes constants (0 -> 1, 10 -> 11), a typical off-by-one bug.
MUTATORS = "STRONGER,INLINE_CONSTS"
DETECTED = {"KILLED", "TIMED_OUT", "MEMORY_ERROR", "RUN_ERROR"}


@dataclass
class Mutant:
    line: int
    source: str          # the source line that was changed
    operator: str        # e.g. ConditionalsBoundary
    description: str     # PIT's explanation of the change
    status: str          # KILLED, SURVIVED, NO_COVERAGE, TIMED_OUT ...
    class_dir: Path      # folder with the mutated Solution.class

    @property
    def killed(self) -> bool:
        return self.status in DETECTED


def run(java: Java, program: Program, suite: str) -> list:
    """Run PIT and return every mutant with its status."""
    report = program.folder / f"pit_{suite}"
    done = java.run(
        [program.classes, *tool_classpath()],
        "org.pitest.mutationtest.commandline.MutationCoverageReport",
        ["--reportDir", report, "--targetClasses", "Solution*",
         "--targetTests", suite, "--sourceDirs", program.src,
         "--mutators", MUTATORS, "--outputFormats", "XML",
         "--features", "+EXPORT",            # also save the mutated classes
         "--threads", "2", "--timeoutConst", "2000", "--timestampedReports", "false"],
        timeout=600)
    xml = report / "mutations.xml"
    if done.returncode != 0 or not xml.exists():
        raise RuntimeError(f"PIT failed for {program.problem.task_id}:\n"
                           + (done.stdout + done.stderr)[-1500:])

    exported = _exported_mutants(report)
    lines = program.problem.solution_source.splitlines()
    mutants = []
    for node in ET.parse(xml).getroot().findall("mutation"):
        line = int(node.findtext("lineNumber"))
        operator = node.findtext("mutator").rsplit(".", 1)[1]
        key = (node.findtext("mutatedClass"), node.findtext("mutatedMethod"),
               node.findtext("mutator"), node.findtext("indexes/index"))
        mutants.append(Mutant(line, lines[line - 1].strip(),
                              re.sub(r"Mutator$|_MUTATOR$", "", operator),
                              node.findtext("description"), node.get("status"),
                              exported.get(key)))
    return sorted(mutants, key=lambda m: (m.line, m.operator, m.description))


def _exported_mutants(report: Path) -> dict:
    """Map (class, method, operator, index) to the folder PIT exported it to."""
    found = {}
    for details in report.glob("export/**/details.txt"):
        text = details.read_text(encoding="utf-8")
        m = re.search(r"clazz=([^,\]]+), method=([^,\]]+),.*?indexes=\[(\d+)[^\]]*\], "
                      r"mutator=([^,\]]+)", text, re.S)
        if m:
            found[(m.group(1), m.group(2), m.group(4), m.group(3))] = details.parent
    return found


def score(mutants: list) -> dict:
    killed = sum(m.killed for m in mutants)
    return {"mutants_total": len(mutants), "mutants_killed": killed,
            "mutation_score": round(100 * killed / len(mutants), 1) if mutants else 0.0}
