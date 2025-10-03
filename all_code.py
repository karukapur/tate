# ──────────────────────────────────────────────────────────────────────────────
# Project layout
# ──────────────────────────────────────────────────────────────────────────────
# tate/
# ├─ pyproject.toml
# ├─ README.md
# └─ tate/a
#    ├─ __init__.py
#    ├─ __main__.py        # CLI entrypoint
#    ├─ rules.py           # Offline rule engine
#    ├─ llm.py             # OpenRouter (DeepSeek) backend
#    ├─ safety.py          # Destructive/risky detection helpers
#    ├─ prompts.py         # System prompt for LLM
#    ├─ runner.py          # Command execution helpers
#    └─ config.py          # Settings & env handling
# tests/
# └─ test_rules.py
# ──────────────────────────────────────────────────────────────────────────────

# =========================
# pyproject.toml
# =========================
pyproject_toml = """
[build-system]
requires = ["hatchling>=1.24.0"]
build-backend = "hatchling.build"

[project]
name = "tate-cli"
version = "0.1.0"
description = "tate — a lightweight CLI that turns natural language into exact Linux commands (rules + LLM)."
readme = "README.md"
requires-python = ">=3.8"
authors = [{name = "Karan Kapur"}]
license = {text = "MIT"}
dependencies = [
  "openai>=1.50.0",
  "rich>=13.7.1",
]

[project.scripts]
tate = "tate.__main__:main"

[tool.hatch.build.targets.wheel]
packages = ["tate"]
"""

# =========================
# README.md (short)
# =========================
readme_md = """
# tate

`tate` converts natural language into exact Linux shell commands. It combines:

1. **Offline rules** (fast, privacy-preserving) for common tasks.
2. **LLM backend** (DeepSeek via OpenRouter) for everything else.

## Install (editable dev)

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e .
```

## Configure LLM (optional)

```bash
export OPENROUTER_API_KEY="<your key>"
```

## Use

```bash
tate "anaconda environment list please"
tate "find all pdf files in home directory"
tate "check disk space usage"

# with execution
tate "find all pdf files in home directory" --run

# offline only (no API calls)
tate "check disk usage" --no-llm
```

## Safety
- By default `tate` avoids destructive commands. For obvious destructive intents,
  it prints a safety warning instead of generating `rm`/`mv`/`dd` etc.

MIT License.
"""

# =========================
# tate/__init__.py
# =========================
init_py = """
# SPDX-License-Identifier: MIT
__all__ = []
"""

# =========================
# tate/config.py
# =========================
config_py = """
from __future__ import annotations
import os
from dataclasses import dataclass

@dataclass(frozen=True)
class Settings:
    # Env var name for OpenRouter API key
    openrouter_env: str = "OPENROUTER_API_KEY"
    # Base URL for OpenRouter
    base_url: str = "https://openrouter.ai/api/v1"
    # Model to use
    model: str = "deepseek/deepseek-chat-v3.1:free"

    @property
    def api_key(self) -> str | None:
        key = os.environ.get(self.openrouter_env, "").strip()
        return key or None

SETTINGS = Settings()
"""

# =========================
# tate/prompts.py
# =========================
prompts_py = """
SYSTEM_PROMPT = (
    "You are an expert Linux terminal assistant. Given a plain-language request,\n"
    "produce a SINGLE, EXACT, POSIX-compatible shell command for Linux. Prefer\n"
    "widely available tools (coreutils, find, grep, sed, awk). Avoid distro-\n"
    "specific package managers unless explicitly requested. Do NOT add sudo by\n"
    "default. If read-only alternatives exist, prefer them.\n\n"
    "Return strict JSON: {\\"command\\": str, \\"explanation\\": str, \\"risky\\": bool, \\"destructive\\": bool}.\n"
    "No markdown or backticks. Command must be one line."
)
"""

# =========================
# tate/safety.py
# =========================
safety_py = """
from __future__ import annotations
import re
from typing import Tuple

# Heuristics to flag potentially destructive intents
_DESTRUCTIVE_WORDS = [
    r"\brm\b", r"\bmkfs\b", r"\bdd\b", r"\bparted\b", r"\brmdir\b", r"\bmv\b",
    r"\bchown\b", r"\bchmod\b", r"\btruncate\b", r"\bshred\b",
]

def assess_risk(command: str) -> Tuple[bool, bool]:
    cmd = command.strip().lower()
    destructive = any(re.search(p, cmd) for p in _DESTRUCTIVE_WORDS)
    risky = destructive or ("sudo " in cmd)
    return risky, destructive
"""

# =========================
# tate/rules.py
# =========================
rules_py = r"""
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
"""

# =========================
# tate/llm.py
# =========================
llm_py = """
from __future__ import annotations
import json
from typing import Dict
from .config import SETTINGS
from .prompts import SYSTEM_PROMPT

class LLMUnavailable(RuntimeError):
    pass


def translate_with_llm(query: str) -> Dict:
    """Use OpenRouter + DeepSeek to translate a query to a shell command.

    Returns a dict {command, explanation, risky, destructive}.
    Raises LLMUnavailable if the key is missing.
    """
    api_key = SETTINGS.api_key
    if not api_key:
        raise LLMUnavailable(
            f"Set {SETTINGS.openrouter_env} to enable LLM translations."
        )

    from openai import OpenAI
    client = OpenAI(base_url=SETTINGS.base_url, api_key=api_key)

    user = (
        "Task: " + query +
        "\nLinux distro unspecified; assume common utilities present. "
        "If elevated privileges are usually required, do NOT add sudo by default; "
        "prefer read-only alternatives when possible."
    )

    resp = client.chat.completions.create(
        model=SETTINGS.model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user},
        ],
        temperature=0.2,
        max_tokens=256,
    )

    content = resp.choices[0].message.content.strip()
    try:
        data = json.loads(content)
        if not isinstance(data, dict) or "command" not in data:
            raise ValueError("Invalid JSON from model")
        # sanitize
        data["command"] = data["command"].strip().replace("\n", " ")
        data.setdefault("explanation", "")
        data.setdefault("risky", False)
        data.setdefault("destructive", False)
        return data
    except Exception:
        # fallback: treat content as raw command line
        return {
            "command": content.splitlines()[0],
            "explanation": "Generated by LLM.",
            "risky": False,
            "destructive": False,
        }
"""

# =========================
# tate/runner.py
# =========================
runner_py = """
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
"""

# =========================
# tate/__main__.py
# =========================
main_py = """
from __future__ import annotations
import argparse
import sys
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Confirm
from rich.text import Text

from .rules import infer_command
from .llm import translate_with_llm, LLMUnavailable
from .runner import run_posix, to_json
from .safety import assess_risk

console = Console()


def _print_result(result: dict, show_explain: bool, as_json: bool) -> None:
    if as_json:
        console.print_json(data=result)
        return

    cmd = result.get("command", "").strip()
    explanation = result.get("explanation", "").strip()
    risky = bool(result.get("risky", False))
    destructive = bool(result.get("destructive", False))

    console.print(Text(cmd, style="bold green"))
    if show_explain and explanation:
        console.print(Text(explanation, style="dim"))
    if risky or destructive:
        label = "Risky" if risky else ""
        if destructive:
            label = f"{label} & Destructive" if label else "Destructive"
        console.print(Panel(label, title="Safety", border_style="yellow"))


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="tate",
        description="tate — natural language to exact Linux shell commands",
    )
    parser.add_argument("query", nargs="+", help="What do you want to do?")
    parser.add_argument("--run", action="store_true", help="Execute the command after confirmation.")
    parser.add_argument("--no-llm", action="store_true", help="Disable LLM; only offline rules.")
    parser.add_argument("--explain", action="store_true", help="Show a short explanation if available.")
    parser.add_argument("--json", action="store_true", help="Output machine-readable JSON.")

    args = parser.parse_args(argv)
    query = " ".join(args.query).strip()

    # 1) offline rules
    result = infer_command(query)

    # 2) LLM fallback
    if result is None and not args.no_llm:
        try:
            result = translate_with_llm(query)
        except LLMUnavailable as e:
            result = {
                "command": f"echo 'LLM disabled: {str(e)}'",
                "explanation": "No API key found.",
                "risky": False,
                "destructive": False,
            }
    elif result is None and args.no_llm:
        result = {
            "command": "echo 'No offline rule matched; try without --no-llm or be more specific.'",
            "explanation": "Offline mode had no match.",
            "risky": False,
            "destructive": False,
        }

    # 3) extra safety assessment over final command
    risky, destructive = assess_risk(result.get("command", ""))
    # If rules/LLM already flagged, keep True; otherwise adopt assessment
    result["risky"] = result.get("risky", False) or risky
    result["destructive"] = result.get("destructive", False) or destructive

    # 4) print
    _print_result(result if not args.json else to_json(result), args.explain, args.json)

    # 5) optional execute
    if args.run:
        cmd = result.get("command", "").strip()
        if not cmd:
            console.print("[red]No command to run.[/red]")
            sys.exit(2)
        if not Confirm.ask(f"Run this command?\n[bold]{cmd}[/bold]"):
            console.print("[yellow]Aborted by user.[/yellow]")
            sys.exit(0)
        rc = run_posix(cmd)
        sys.exit(rc)

if __name__ == "__main__":
    main()
"""

# =========================
# tests/test_rules.py
# =========================
test_rules_py = """
from tate.rules import infer_command

def test_conda_list():
    r = infer_command("anaconda environment list please")
    assert r and "env list" in r["command"]


def test_find_pdfs():
    r = infer_command("find all pdf files in home directory")
    assert r and "find ~" in r["command"] and "-iname '*.pdf'" in r["command"]


def test_disk_usage():
    r = infer_command("check disk space usage")
    assert r and r["command"].startswith("df -h")
"""

# ──────────────────────────────────────────────────────────────────────────────
# Copy helper: When you save this project, create files with the above content.
# ──────────────────────────────────────────────────────────────────────────────
# (You can copy/paste each block into your editor, or ask me to export a tar.)
