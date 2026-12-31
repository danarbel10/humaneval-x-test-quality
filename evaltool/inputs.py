"""Technique 3: input-space analysis and simple static metrics.

We do not guess the inputs by reading the test text. A generated wrapper class
records every call while the original tests run. Each recorded input is then
matched against the categories in categories.py.
"""
import json
import re

from .categories import CATEGORIES
from .paths import BUILD, JAVA_SUPPORT
from .toolchain import Java
from .workspace import fresh, write

WRAPPER = """
class Solution {{
    public {returns} {name}({params}) {{
        String input = Recorder.args({names});   // before the call: it may change its input
        {returns} output = new Reference().{name}({names});
        Recorder.log(input, output);
        return output;
    }}
}}
"""


def signature(problem):
    """Return (return type, method name, parameter text, [parameter names])."""
    returns, name, params = re.findall(r"public ([\w<>\[\]]+) (\w+)\((.*?)\)\s*\{",
                                       problem.prompt)[-1]
    names = [p.split()[-1] for p in re.split(r",(?![^<]*>)", params)]
    return returns, name, params, names


def record_calls(java: Java, problem) -> list:
    """Run the original tests and return [{'args': [...], 'output': ...}, ...]."""
    folder = fresh(BUILD / problem.key / "recorder")
    returns, name, params, names = signature(problem)
    wrapper = problem.imports + WRAPPER.format(
        returns=returns, name=name, params=params, names=", ".join(names))
    reference = problem.solution_source.replace("class Solution", "class Reference", 1)
    java.compile([write(folder / "Reference.java", reference),
                  write(folder / "Solution.java", wrapper),
                  write(folder / "Main.java", problem.test_source),
                  JAVA_SUPPORT / "Recorder.java"], folder / "classes")
    done = java.run([folder / "classes"], "Main")
    if done.returncode != 0:
        raise RuntimeError("recording failed: " + done.stderr[:300])
    return [json.loads(line) for line in done.stdout.splitlines()]


def analyse(java: Java, problem) -> dict:
    calls = record_calls(java, problem)
    categories = []
    for kind, label, matches in CATEGORIES[problem.task_id]:
        hits = [c["args"] for c in calls if matches(*c["args"])]
        categories.append({"kind": kind, "category": label, "tests": len(hits),
                           "example": json.dumps(hits[0])[1:-1] if hits else ""})
    covered = sum(c["tests"] > 0 for c in categories)
    return {
        "categories": categories,
        "categories_covered": covered,
        "categories_total": len(categories),
        # static metrics
        "test_calls": len(calls),
        "different_outputs": len({json.dumps(c["output"]) for c in calls}),
        "throw_statements": len(re.findall(r"throw new AssertionError", problem.test)),
    }
