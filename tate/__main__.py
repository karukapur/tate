from __future__ import annotations
import os
import sys
from rich.console import Console
from rich.panel import Panel

from .rules import infer_command
from .llm import translate_with_llm, LLMUnavailable
from .runner import run_posix, to_json
from .safety import assess_risk

console = Console()

# Behavior is controlled ONLY via env vars (no CLI flags):
# - TATE_OFFLINE_ONLY=1 : never call LLM, use rules only
# - TATE_ASSUME_YES=1   : run without confirmation
# - TATE_PRINT_ONLY=1   : print command, do NOT run
# - TATE_JSON=1         : output JSON instead of pretty text
# - TATE_EXPLAIN=1      : include explanation in pretty output

def _env_true(name: str) -> bool:
    return os.environ.get(name, "").strip() in {"1", "true", "TRUE", "yes", "on"}

def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        console.print("[red]Usage:[/red] tate <natural language request>")
        sys.exit(2)

    query = " ".join(argv).strip()

    offline_only = _env_true("TATE_OFFLINE_ONLY")
    assume_yes   = _env_true("TATE_ASSUME_YES")
    print_only   = _env_true("TATE_PRINT_ONLY")
    as_json      = _env_true("TATE_JSON")
    explain      = _env_true("TATE_EXPLAIN")

    # 1) offline rules first
    result = infer_command(query)

    # 2) LLM fallback if allowed
    if result is None and not offline_only:
        try:
            result = translate_with_llm(query)
        except LLMUnavailable as e:
            result = {
                "command": f"echo 'LLM disabled: {str(e)}'",
                "explanation": "No API key found.",
                "risky": False,
                "destructive": False,
            }
    elif result is None and offline_only:
        result = {
            "command": "echo 'No offline rule matched; unset TATE_OFFLINE_ONLY to enable LLM.'",
            "explanation": "Offline mode had no match.",
            "risky": False,
            "destructive": False,
        }

    # 3) safety assessment overlay
    risky, destructive = assess_risk(result.get("command", ""))
    result["risky"] = result.get("risky", False) or risky
    result["destructive"] = result.get("destructive", False) or destructive

    # 4) print output
    if as_json:
        console.print_json(data=to_json(result))
    else:
        console.print(f"[bold green]{result['command']}[/bold green]")
        if explain and result.get("explanation"):
            console.print(f"[dim]{result['explanation']}[/dim]")
        if result["risky"] or result["destructive"]:
            label = "Risky" if result["risky"] else ""
            if result["destructive"]:
                label = f"{label} & Destructive" if label else "Destructive"
            console.print(Panel(label, title="Safety", border_style="yellow"))

    # 5) execute (default), unless PRINT_ONLY
    if print_only:
        sys.exit(0)

    cmd = result.get("command", "").strip()
    if not cmd:
        sys.exit(2)

    # By default, ask for a simple confirmation unless TATE_ASSUME_YES=1
    if not assume_yes:
        console.print("Press [bold]Enter[/bold] to run, or Ctrl-C to cancel…")
        try:
            input()
        except KeyboardInterrupt:
            console.print("[yellow]Aborted by user.[/yellow]")
            sys.exit(0)

    rc = run_posix(cmd)
    sys.exit(rc)

if __name__ == "__main__":
    main()
