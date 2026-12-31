"""Compiles one program together with the tests of its problem."""
import shutil
from dataclasses import dataclass
from pathlib import Path

from .dataset import Problem
from .paths import BUILD, JAVA_SUPPORT, PROBLEMS
from .toolchain import Java, tool_classpath

ORIGINAL = "OriginalTest"      # only the HumanEval-X tests
IMPROVED = "ImprovedTest"      # the HumanEval-X tests plus our ExtraTests.java

# PIT needs JUnit tests, but HumanEval-X tests are a plain main() method.
# This adapter calls main(); an AssertionError makes the JUnit test fail.
JUNIT_ADAPTER = """
public class {name} {{
    @org.junit.Test
    public void runTests() throws Exception {{
        {calls}
    }}
}}
"""


@dataclass(frozen=True)
class Program:
    """A compiled solution: the reference, our oracle or a faulty program."""
    problem: Problem
    folder: Path
    src: Path
    classes: Path


def write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def fresh(folder: Path) -> Path:
    """Return an empty folder."""
    if folder.exists():
        shutil.rmtree(folder)
    folder.mkdir(parents=True)
    return folder


def build(java: Java, problem: Problem, name: str, source: str) -> Program:
    """Compile one solution with all tests, so that javac runs only once."""
    folder = fresh(BUILD / problem.key / name)
    src = folder / "src"
    files = [write(src / "Solution.java", source),
             write(src / "Main.java", problem.test_source),
             write(src / f"{ORIGINAL}.java", JUNIT_ADAPTER.format(
                 name=ORIGINAL, calls="Main.main(new String[0]);"))]
    material = PROBLEMS / problem.key
    if material.exists():       # only the selected problems have extra material
        files += [write(src / f"{IMPROVED}.java", JUNIT_ADAPTER.format(
                      name=IMPROVED,
                      calls="Main.main(new String[0]); ExtraTests.main(new String[0]);")),
                  material / "ExtraTests.java", material / "Probe.java",
                  JAVA_SUPPORT / "Harness.java", JAVA_SUPPORT / "Recorder.java"]
    java.compile(files, folder / "classes", tool_classpath())
    return Program(problem, folder, src, folder / "classes")


def run_tests(java: Java, program: Program, suite: str, jvm_args=()) -> bool:
    """Run one suite with JUnit. True means that every test passed."""
    done = java.run([program.classes, *tool_classpath()], "org.junit.runner.JUnitCore",
                    [suite], jvm_args=jvm_args, timeout=20)
    return done.returncode == 0
