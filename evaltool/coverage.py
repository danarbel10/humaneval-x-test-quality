"""Technique 1: code coverage of the reference solution, measured by JaCoCo."""
import xml.etree.ElementTree as ET

from .toolchain import AGENT_JAR, CLI_JAR, Java
from .workspace import Program, run_tests


def measure(java: Java, program: Program, suite: str) -> dict:
    """Run the tests once under JaCoCo and return line and branch counters."""
    data, xml = program.folder / f"{suite}.exec", program.folder / f"{suite}.xml"
    agent = f"-javaagent:{AGENT_JAR}=destfile={data},includes=Solution*"
    if not run_tests(java, program, suite, [agent]):
        raise RuntimeError("the reference solution does not pass this test suite")

    # Report only on Solution, not on the test classes.
    args = ["report", data]
    for class_file in sorted(program.classes.glob("Solution*.class")):
        args += ["--classfiles", class_file]
    done = java.run([CLI_JAR], "org.jacoco.cli.internal.Main", args + ["--xml", xml])
    if done.returncode != 0:
        raise RuntimeError("JaCoCo report failed:\n" + done.stderr[:500])

    result = {}
    for counter in ET.parse(xml).getroot().findall("counter"):
        kind = counter.get("type").lower()
        if kind in ("line", "branch"):
            covered, missed = int(counter.get("covered")), int(counter.get("missed"))
            result[kind + "_covered"] = covered
            result[kind + "_total"] = covered + missed
    for kind in ("line", "branch"):     # code without any branch counts as 100%
        total = result.setdefault(kind + "_total", 0)
        result.setdefault(kind + "_covered", 0)
        result[kind + "_pct"] = round(100 * result[kind + "_covered"] / total, 1) if total else 100.0
    return result
