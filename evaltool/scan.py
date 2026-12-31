"""Scans many problems with coverage + mutation testing, several at a time."""
import os
from concurrent.futures import ThreadPoolExecutor

from . import coverage, mutation
from .toolchain import Java
from .workspace import ORIGINAL, build

WORKERS = max(1, min(8, (os.cpu_count() or 2) // 2))


def scan_one(java: Java, problem) -> dict:
    row = {"task_id": problem.task_id, "line_pct": "", "branch_pct": "",
           "mutants_total": "", "mutants_killed": "", "mutation_score": "", "error": ""}
    try:
        program = build(java, problem, "scan", problem.solution_source)
        cover = coverage.measure(java, program, ORIGINAL)
        row.update(line_pct=cover["line_pct"], branch_pct=cover["branch_pct"])
        row.update(mutation.score(mutation.run(java, program, ORIGINAL)))
    except RuntimeError as error:       # keep going, but write the reason down
        row["error"] = str(error).splitlines()[0]
    return row


def scan(java: Java, problems: list) -> list:
    with ThreadPoolExecutor(WORKERS) as pool:
        return list(pool.map(lambda problem: scan_one(java, problem), problems))
