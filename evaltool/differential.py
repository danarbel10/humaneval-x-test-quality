"""Compares two programs on many inputs to find out whether they really differ.

* surviving mutant vs. reference : a difference proves that the mutant is a real
  bug the tests missed; no difference suggests an equivalent mutant.
* reference or faulty program vs. our oracle : a difference is a wrong answer.
"""
from .toolchain import Java

TIMEOUT = 15    # seconds; a normal probe run takes less than one second


HANGS = "never stops"


def probe(java: Java, classpath: list) -> list:
    """Run Probe.java and return [(input, output), ...].

    If the program never stops, the last input gets the output "never stops".
    """
    done = java.run(classpath, "Probe", timeout=TIMEOUT)
    rows = [tuple(line.split("\t")) for line in done.stdout.splitlines()]
    if done.returncode == -1:
        rows[-1] = (rows[-1][0], HANGS)
    return rows


def compare(expected: list, actual: list) -> dict:
    """Count the differences and keep the shortest one as a witness."""
    if actual[-1][1] == HANGS:
        expected = expected[:len(actual)]       # later inputs were never reached
    if [e[0] for e in expected] != [a[0] for a in actual]:
        raise RuntimeError("the two programs were not run on the same inputs")
    wrong = [(e, a) for e, a in zip(expected, actual) if e != a]
    shortest = min(wrong, key=lambda pair: len(pair[0][0]), default=(("", ""), ("", "")))
    return {"differences": len(wrong), "input": shortest[0][0],
            "expected": shortest[0][1], "actual": shortest[1][1]}
