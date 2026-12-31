"""Finds a JDK (17 or newer) and downloads PIT, JaCoCo and JUnit."""
import hashlib
import os
import re
import shutil
import subprocess
import urllib.request
from pathlib import Path

from .paths import TOOLS

MAVEN = "https://repo1.maven.org/maven2/"
# Exact versions and checksums, so everybody runs the same tools.
JARS = {
    "org/apache/commons/commons-lang3/3.18.0/commons-lang3-3.18.0.jar":
        "4eeeae8d20c078abb64b015ec158add383ac581571cddc45c68f0c9ae0230720",
    "org/apache/commons/commons-text/1.14.0/commons-text-1.14.0.jar":
        "121fce2282910c8f0c3ba793a5436b31beb710423cbe2d574a3fb7a73c508e92",
    "org/hamcrest/hamcrest-core/1.3/hamcrest-core-1.3.jar":
        "66fdef91e9739348df7a096aa384a5685f4e875584cce89386a7a47251c4d8e9",
    "junit/junit/4.13.2/junit-4.13.2.jar":
        "8e495b634469d64fb8acfa3495a065cbacc8a0fff55ce1e31007be4c16dc57d3",
    "org/jacoco/org.jacoco.agent/0.8.16/org.jacoco.agent-0.8.16-runtime.jar":
        "37ae2f374ad77e85c59c6e5b46565226c3ac3cb460ac19de0bcb844ac2f43e33",
    "org/jacoco/org.jacoco.cli/0.8.16/org.jacoco.cli-0.8.16-nodeps.jar":
        "1f2a806225623fbd9f53d1ee0e42a6975323de0adebe01c12fc464ed147d756a",
    "org/pitest/pitest/1.31.1/pitest-1.31.1.jar":
        "7e9f8c486456a752013840bf857803a01c57661645cb0db2270fd082d57ee7a5",
    "org/pitest/pitest-command-line/1.31.1/pitest-command-line-1.31.1.jar":
        "ea581fb9fd9c617a901dac18af9718c7f4c86845b17312141af5c3989276359c",
    "org/pitest/pitest-entry/1.31.1/pitest-entry-1.31.1.jar":
        "11e9685150ec822a240ac5cba80f9b673f1a29dc2d635f3689e52e50ca3e29bd",
}
AGENT_JAR = TOOLS / "org.jacoco.agent-0.8.16-runtime.jar"
CLI_JAR = TOOLS / "org.jacoco.cli-0.8.16-nodeps.jar"
EXE = ".exe" if os.name == "nt" else ""


def ensure_jars() -> None:
    """Download each missing jar and check its SHA-256."""
    TOOLS.mkdir(exist_ok=True)
    for path, expected in JARS.items():
        target = TOOLS / path.rsplit("/", 1)[1]
        if not target.exists():
            print("  downloading", target.name)
            urllib.request.urlretrieve(MAVEN + path, target)
        if hashlib.sha256(target.read_bytes()).hexdigest() != expected:
            target.unlink()
            raise RuntimeError(f"bad checksum for {target.name}, please run again")


def tool_classpath() -> list:
    """All jars except the JaCoCo ones, which are used separately."""
    return [str(p) for p in sorted(TOOLS.glob("*.jar")) if "jacoco" not in p.name]


def _candidate_homes():
    if os.environ.get("JAVA_HOME"):
        yield Path(os.environ["JAVA_HOME"])
    on_path = shutil.which("javac")
    if on_path:
        yield Path(on_path).resolve().parent.parent
    # The "Extension Pack for Java" of VS Code ships with a complete JDK.
    yield from sorted(Path.home().glob(".vscode/extensions/redhat.java-*/jre/*"),
                      reverse=True)
    for base in ("C:/Program Files/Java", "C:/Program Files/Eclipse Adoptium",
                 "/usr/lib/jvm", "/Library/Java/JavaVirtualMachines"):
        for home in sorted(Path(base).glob("*"), reverse=True):
            yield home
            yield home / "Contents" / "Home"


def find_jdk() -> Path:
    """Return the bin folder of the first JDK that is version 17 or newer."""
    for home in _candidate_homes():
        javac = home / "bin" / f"javac{EXE}"
        if javac.exists():
            done = subprocess.run([str(javac), "-version"], capture_output=True, text=True)
            version = re.search(r"javac (\d+)", done.stdout + done.stderr)
            if version and int(version.group(1)) >= 17:
                return javac.parent
    raise RuntimeError("No JDK 17+ found. Install one and set JAVA_HOME (see README).")


class Java:
    """Small helper that runs java and javac with a class path."""

    def __init__(self):
        self.bin = find_jdk()

    def compile(self, sources, out_dir, classpath=()):
        out_dir.mkdir(parents=True, exist_ok=True)
        cmd = [str(self.bin / f"javac{EXE}"), "--release", "17", "-g", "-nowarn", "-proc:none",
               "-encoding", "UTF-8", "-d", str(out_dir)]
        if classpath:
            cmd += ["-cp", os.pathsep.join(map(str, classpath))]
        done = subprocess.run(cmd + [str(s) for s in sources],
                              capture_output=True, text=True, encoding="utf-8")
        if done.returncode != 0:
            reason = re.search(r"error: (.*)", done.stderr)
            raise RuntimeError("compile error: " + (reason.group(1) if reason else "unknown")
                               + "\n" + done.stderr)

    def run(self, classpath, main, args=(), jvm_args=(), timeout=120, cwd=None):
        """Run a main class. A timeout is reported as return code -1."""
        cmd = [str(self.bin / f"java{EXE}"), *jvm_args, "-cp",
               os.pathsep.join(map(str, classpath)), main, *map(str, args)]
        try:
            return subprocess.run(cmd, capture_output=True, text=True, cwd=cwd,
                                  encoding="utf-8", errors="replace", timeout=timeout)
        except subprocess.TimeoutExpired as stopped:
            output = stopped.stdout or ""       # what was printed before the timeout
            if isinstance(output, bytes):       # Linux and macOS return bytes here
                output = output.decode("utf-8", "replace")
            return subprocess.CompletedProcess(cmd, -1, output, "timeout")
