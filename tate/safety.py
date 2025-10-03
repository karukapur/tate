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