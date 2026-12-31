# How Good Are the Tests in HumanEval-X?

HumanEval-X is a benchmark for AI models that write code. A solution counts as
"correct" if it passes the benchmark's tests. This project checks **the tests
themselves**: if we put a bug in the program, do the tests notice?

The tool evaluates six Java problems with mutation testing (PIT), code coverage
(JaCoCo), input-space analysis and simple static metrics.

## Quick start

```
python -m pip install -r requirements.txt
python run.py
```

`python run.py` is the single command that runs everything. It takes about one
to two minutes (on Windows you can also write `py run.py`) and writes all tables and charts to `results/`.

## Requirements

| What | Version | Notes |
|---|---|---|
| Python | 3.10 or newer | plus `matplotlib` (see `requirements.txt`) |
| JDK | 17 or newer | a full JDK with `javac`, not only a JRE |
| Internet | first run only | downloads PIT, JaCoCo and JUnit to `tools/` |

The tool looks for a JDK in this order: `JAVA_HOME`, `PATH`, the JDK inside the
VS Code Java extension, and the usual install folders. If none is found, install
one (for example from <https://adoptium.net>) and set `JAVA_HOME`.

The exact tool versions and their SHA-256 checksums are fixed in
`evaltool/toolchain.py`, so everybody gets the same results. We tested the tool
on Windows 11 with Python 3.13 and JDK 25.

## Optional: scan the whole benchmark

```
python run.py --scan-all
```

This also runs coverage and mutation testing on all 164 Java problems. It takes
about ten minutes. We used it to choose our six problems.

## How it works

1. **Load** the problems from the original dataset file (`evaltool/dataset.py`).
2. **Compile** the reference solution with its tests (`workspace.py`).
3. **Coverage**: run the tests under JaCoCo (`coverage.py`).
4. **Mutation testing**: PIT makes small changes in the reference solution and
   runs the tests on each changed version (`mutation.py`).
5. **Check the survivors**: every mutant that passed the tests is compared with
   the reference on hundreds of other inputs (`differential.py`). If we find an
   input with a different output, the mutant is a *real bug that the tests
   missed*. If not, it is *probably equivalent* to the reference.
6. **Input-space analysis**: record the real inputs of the tests and match them
   with the categories from the prompt (`inputs.py`, `categories.py`).
7. **Faulty programs**: run our own wrong programs against the tests.
8. **Oracle check**: compare the reference solution with our own solution, which
   was written only from the prompt.
9. **Improved tests**: repeat steps 3 to 5 with our extra tests.

## Files

| Path | Content |
|---|---|
| `run.py` | main program |
| `evaltool/` | the evaluation tool (Python) |
| `java_support/` | two small Java helpers that print inputs and outputs |
| `problems/Java_*/Oracle.java` | our solution, written from the prompt |
| `problems/Java_*/Probe.java` | the inputs used to compare two programs |
| `problems/Java_*/faulty/` | wrong programs that pass the original tests |
| `problems/Java_*/ExtraTests.java` | our improved tests |
| `data/` | HumanEval-X, Java part, unchanged |
| `results/` | output of the tool |
| `report/`, `presentation/`, `video/` | the other parts of the project |

## Output files in `results/`

| File | Content |
|---|---|
| `summary.csv` | one row per problem with all measures |
| `mutants_original.csv` | every mutant with the original tests, and what happened to it |
| `mutants_improved.csv` | the same with our extra tests |
| `input_categories.csv` | input categories and the number of tests in each |
| `faulty_programs.csv` | our wrong programs: do they pass the tests? |
| `reference_errors.csv` | inputs for which the reference solution is wrong |
| `all_java_scan.csv` | scan of all 164 problems (from `--scan-all`) |
| `results.json` | everything about the six problems in one file |
| `*.png` | charts |

## Add another problem

Create `problems/Java_<number>/` with `Oracle.java`, `Probe.java`,
`ExtraTests.java` and a `faulty/` folder. Then add its input categories to
`evaltool/categories.py`.

## Sources and tools

- HumanEval-X dataset (Apache License 2.0):
  <https://huggingface.co/datasets/THUDM/humaneval-x>
- PIT 1.31.1 <https://pitest.org>, JaCoCo 0.8.16 <https://www.jacoco.org>,
  JUnit 4.13.2 <https://junit.org/junit4>, matplotlib <https://matplotlib.org>
- AI assistant: Claude Code (Anthropic) helped to write the code, the oracles,
  the faulty programs, the extra tests, the report and the slides. The tool
  checks this material automatically: each oracle must pass the original tests,
  and each faulty program must give a wrong answer on at least one input.
