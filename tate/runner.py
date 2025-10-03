from __future__ import annotations
import subprocess
from typing import Dict


def run_posix(command: str) -> int:
    """Run the command using /bin/bash -lc so tilde/globs expand."""
    completed = subprocess.run(["/bin/bash", "-lc", command])
    return completed.returncode


def to_json(result: Dict) -> Dict:
    return {
        "command": result.get("command", ""),
        "explanation": result.get("explanation", ""),
        "risky": bool(result.get("risky", False)),
        "destructive": bool(result.get("destructive", False)),
    }