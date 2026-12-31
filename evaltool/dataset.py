"""Loads HumanEval-X problems (Java) from the original JSONL file."""
import hashlib
import json
import re
import urllib.request
from dataclasses import dataclass

from .paths import DATA_FILE

URL = ("https://huggingface.co/datasets/THUDM/humaneval-x/"
       "resolve/main/data/java/data/humaneval.jsonl")
SHA256 = "2157a77a6ff808020adc20142228b4ff698048c0696b33110786400c47c5d79c"


@dataclass(frozen=True)
class Problem:
    task_id: str      # e.g. "Java/0"
    prompt: str       # imports + class header + docstring + signature
    solution: str     # body of the reference solution
    test: str         # class Main with the hidden tests

    @property
    def key(self) -> str:
        """Name that is safe for folders, e.g. Java_0."""
        return self.task_id.replace("/", "_")

    @property
    def imports(self) -> str:
        return "\n".join(re.findall(r"^import .*;", self.prompt, re.M)) + "\n"

    @property
    def solution_source(self) -> str:
        return self.prompt + self.solution

    @property
    def test_source(self) -> str:
        return self.imports + self.test


def load_problems() -> dict:
    """Return {task_id: Problem}. Downloads the dataset if it is missing."""
    if not DATA_FILE.exists():
        DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(URL, DATA_FILE)
    raw = DATA_FILE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise RuntimeError(f"{DATA_FILE} is not the expected dataset version")
    rows = [json.loads(line) for line in raw.decode("utf-8").splitlines() if line]
    return {r["task_id"]: Problem(r["task_id"], r["prompt"],
                                  r["canonical_solution"], r["test"])
            for r in rows}
