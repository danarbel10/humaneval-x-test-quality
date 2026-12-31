"""Evaluates the HumanEval-X (Java) test suites. Usage:

    python run.py              evaluate the six selected problems (main command)
    python run.py --scan-all   also scan all 164 Java problems (takes minutes)
"""
import argparse
import sys
import time
from concurrent.futures import ThreadPoolExecutor

from evaltool import charts, output, scan
from evaltool.categories import CATEGORIES
from evaltool.dataset import load_problems
from evaltool.evaluate import evaluate
from evaltool.paths import RESULTS
from evaltool.toolchain import Java, ensure_jars


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--scan-all", action="store_true",
                        help="also run coverage and mutation testing on all 164 problems")
    options = parser.parse_args()
    if sys.stdout.encoding.lower() != "utf-8":
        sys.stdout.reconfigure(encoding="utf-8")

    start = time.time()
    print("Checking tools ...")
    ensure_jars()
    java = Java()
    problems = load_problems()

    if options.scan_all:
        print(f"Scanning all {len(problems)} problems ...")
        output.write_csv("all_java_scan.csv", scan.scan(java, list(problems.values())))

    print(f"Evaluating {len(CATEGORIES)} selected problems ...")
    with ThreadPoolExecutor(scan.WORKERS) as pool:
        results = list(pool.map(lambda task: evaluate(java, problems[task]), CATEGORIES))

    output.write_all(results)
    charts.draw_all(results)
    output.print_table(results)
    print(f"\nDone in {time.time() - start:.0f} seconds. Results are in {RESULTS.name}/")


if __name__ == "__main__":
    main()
