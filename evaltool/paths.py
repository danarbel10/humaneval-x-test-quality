"""Folder layout used by every module."""
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "data" / "humaneval_java.jsonl"
PROBLEMS = ROOT / "problems"          # our material: oracles, faulty programs, tests
JAVA_SUPPORT = ROOT / "java_support"  # small Java helpers
TOOLS = ROOT / "tools"                # downloaded jars (not in git)
RESULTS = ROOT / "results"            # CSV / JSON / charts
# Compiled classes and PIT output go to the system temp folder. This keeps the
# repository clean and is much faster than a folder that is synced to the cloud.
BUILD = Path(tempfile.gettempdir()) / "humaneval_x_eval"
