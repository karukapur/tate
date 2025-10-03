from __future__ import annotations
import shutil
from typing import Optional, Dict

__all__ = ["infer_command"]

_def = dict  # alias for readability


def _which(cmd: str) -> bool:
    return shutil.which(cmd) is not None


def infer_command(query: str) -> Optional[Dict]:
    """Return a rule-based command mapping or None.

    The mapping contains: {command, explanation, risky, destructive}
    """
    q = query.lower().strip()

    # Conda/Mamba env listing
    if any(w in q for w in ("anaconda", "conda", "mamba")) and "environment" in q and (
        "list" in q or "show" in q
    ):
        if _which("mamba"):
            return {
                "command": "mamba env list",
                "explanation": "List all Conda/Mamba environments.",
                "risky": False,
                "destructive": False,
            }
        return {
            "command": "conda env list",
            "explanation": "List all Conda environments.",
            "risky": False,
            "destructive": False,
        }

    # Find PDFs in home
    if ("pdf" in q and ("home" in q or "~/" in q or "~" in q)) or (
        "find" in q and "pdf" in q
    ):
        return {
            "command": r"find ~ -type f -iname '*.pdf'",
            "explanation": "Recursively find all PDF files in your home directory.",
            "risky": False,
            "destructive": False,
        }

    # Disk usage
    if ("disk" in q and ("usage" in q or "space" in q)) or ("check disk" in q) or ("df" in q):
        return {
            "command": "df -h",
            "explanation": "Show filesystem disk space usage (human-readable).",
            "risky": False,
            "destructive": False,
        }

    # IP address
    if ("ip address" in q) or ("my ip" in q) or ("show ip" in q):
        if _which("ip"):
            return {
                "command": "ip addr show",
                "explanation": "Display network interfaces and IP addresses.",
                "risky": False,
                "destructive": False,
            }
        return {
            "command": "ifconfig",
            "explanation": "Display network interfaces and IP addresses.",
            "risky": False,
            "destructive": False,
        }

    # Processes
    if ("running processes" in q) or ("list" in q and "process" in q):
        return {
            "command": "ps aux --sort=-%cpu",
            "explanation": "List processes sorted by CPU usage.",
            "risky": False,
            "destructive": False,
        }

    # Memory usage
    if "memory" in q and ("usage" in q or "used" in q or "free" in q):
        return {
            "command": "free -h",
            "explanation": "Show memory usage.",
            "risky": False,
            "destructive": False,
        }

    # Git status
    if "git" in q and "status" in q:
        return {
            "command": "git status",
            "explanation": "Show git working tree status.",
            "risky": False,
            "destructive": False,
        }

    # Delete/remove safeguard — refuse by default
    if any(w in q for w in ("delete", "remove ", "rm ", "erase", "wipe")):
        return {
            "command": "echo '[safety] Destructive intent detected. Use explicit command if you are sure.'",
            "explanation": "Refusing to auto-generate destructive command.",
            "risky": True,
            "destructive": True,
        }

    return None