"""Draws the charts in results/ from the collected results."""
import csv

import matplotlib
matplotlib.use("Agg")       # draw to files, no window needed
import matplotlib.pyplot as plt

from .paths import RESULTS

BLUE, ORANGE, INK, MUTED, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e4e4e4"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "text.color": INK,
                     "axes.edgecolor": GRID, "axes.labelcolor": MUTED,
                     "xtick.color": MUTED, "ytick.color": INK,
                     "axes.spines.top": False, "axes.spines.right": False})


def _save(figure, name: str) -> None:
    RESULTS.mkdir(exist_ok=True)
    figure.savefig(RESULTS / name, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(figure)


def _label(result) -> str:
    return f'{result["task_id"]}\n{result["function"]}'


def coverage_vs_mutation(results: list) -> None:
    """Two bars per problem: branch coverage next to mutation score."""
    figure, axes = plt.subplots(figsize=(6.4, 2.1))
    series = [("Branch coverage", "branch_pct", ORANGE, -0.2),
              ("Mutation score", "mutation_score", BLUE, 0.2)]
    for name, field, colour, shift in series:
        places = [i + shift for i in range(len(results))]
        values = [r["original"][field] for r in results]
        axes.bar(places, values, width=0.36, color=colour, label=name)
        for x, value in zip(places, values):
            axes.text(x, value + 1.5, f"{value:.0f}", ha="center", fontsize=8)
    axes.set_xticks(range(len(results)), [_label(r) for r in results], fontsize=8)
    axes.set_ylim(0, 115)
    axes.set_yticks([0, 25, 50, 75, 100])
    axes.set_ylabel("%")
    axes.grid(axis="y", color=GRID, linewidth=0.8)
    axes.set_axisbelow(True)
    axes.tick_params(length=0)
    axes.legend(frameon=False, ncols=2, loc="lower left", bbox_to_anchor=(0, 1))
    _save(figure, "coverage_vs_mutation.png")


def improvement(results: list) -> None:
    """Mutation score with the original tests and with our extra tests."""
    figure, axes = plt.subplots(figsize=(7, 2.7))
    rows = list(reversed(results))
    old = [r["original"]["mutation_score"] for r in rows]
    new = [r["improved"]["mutation_score"] for r in rows]
    axes.hlines(range(len(rows)), old, new, color="#c8c8c8", linewidth=2, zorder=1)
    axes.scatter(old, range(len(rows)), s=60, color=ORANGE, label="Original tests", zorder=2)
    axes.scatter(new, range(len(rows)), s=60, color=BLUE, label="With our extra tests", zorder=3)
    for y, (a, b) in enumerate(zip(old, new)):
        if b > a:
            axes.text(a - 1.5, y, f"{a:.0f}", ha="right", va="center", fontsize=8)
        axes.text(b + 1.5, y, f"{b:.0f}", ha="left", va="center", fontsize=8)
    axes.set_yticks(range(len(rows)), [_label(r).replace("\n", "  ") for r in rows], fontsize=8)
    axes.set_xlim(30, 104)
    axes.set_xlabel("Mutation score (%)")
    axes.grid(axis="x", color=GRID, linewidth=0.8)
    axes.set_axisbelow(True)
    axes.tick_params(length=0)
    axes.legend(frameon=False, ncols=2, loc="lower left", bbox_to_anchor=(0, 1))
    _save(figure, "improvement.png")


def scan_histogram() -> None:
    """How the mutation scores of all Java problems are distributed."""
    file = RESULTS / "all_java_scan.csv"
    if not file.exists():       # only available after --scan-all
        return
    with open(file, encoding="utf-8") as rows:
        scores = [float(r["mutation_score"]) for r in csv.DictReader(rows) if not r["error"]]
    names = ["40-49", "50-59", "60-69", "70-79", "80-89", "90-99", "100"]
    counts = [sum(low <= s < low + 10 for s in scores) for low in range(40, 101, 10)]
    if sum(counts) != len(scores):
        raise RuntimeError("a score is outside the histogram")
    figure, axes = plt.subplots(figsize=(7, 2.3))
    axes.bar(names, counts, width=0.6, color=BLUE)
    for x, count in enumerate(counts):
        axes.text(x, count + 1.5, str(count), ha="center", fontsize=8)
    axes.set_xlabel("Mutation score of the original test suite (%)")
    axes.set_ylabel("Problems")
    axes.set_ylim(0, max(counts) * 1.15)
    axes.grid(axis="y", color=GRID, linewidth=0.8)
    axes.set_axisbelow(True)
    axes.tick_params(length=0)
    _save(figure, "all_java_histogram.png")


def draw_all(results: list) -> None:
    coverage_vs_mutation(results)
    improvement(results)
    scan_histogram()
