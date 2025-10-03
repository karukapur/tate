# 🐚 tate — Natural Language to Terminal Commands

**tate** is a lightweight CLI assistant that turns your **natural language requests** into precise **Linux shell commands**. No memorizing obscure flags. No constant `-h` lookups. Just type what you want as you’d say it, and let tate translate it.

---

## ✨ Features

* **Natural Language Input**
  Everything after the word `tate` is your request.
  Example:

  ```bash
  tate find all pdf files in home directory
  ```

* **Two-Tier Engine**

  1. **Offline Rules** — instant, private translations for common tasks (conda, git, find, disk usage, network info, etc.).
  2. **LLM Fallback** — if rules don’t match, tate asks a language model (DeepSeek via OpenRouter) for an exact POSIX shell command.

* **Safety First**

  * Refuses destructive commands by default (`rm -rf`, `dd`, `mkfs`, etc.).
  * Flags anything risky/destructive in the output.
  * Default behavior: **ask you to press Enter before running**.

* **Seamless UX**

  * No flags needed—just speak naturally.
  * Behavior controlled by **environment variables** (see below).
  * Designed for **speed** (rules) and **flexibility** (LLM).

* **Script-Friendly Output**
  Toggle JSON mode with an env var, perfect for chaining into other tools.

---

## 🚀 Install

```bash
git clone https://github.com/yourname/tate.git
cd tate
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
```

---

## 🔧 Configuration

All customization is through environment variables (no CLI flags):

```bash
export OPENROUTER_API_KEY="<your key>"   # enable LLM fallback

# Optional toggles:
export TATE_OFFLINE_ONLY=1   # disable LLM; rules only
export TATE_ASSUME_YES=1     # auto-run without confirmation
export TATE_PRINT_ONLY=1     # only print the command, do not run
export TATE_JSON=1           # output JSON instead of pretty text
export TATE_EXPLAIN=1        # include explanation text
```

---

## 🖥️ Usage

```bash
tate anaconda environment list please
tate check disk space usage
tate show my ip address
tate find all pdf files in home directory
```

### Flow

1. Parse request → try **offline rules**
2. If no match and LLM enabled → query OpenRouter
3. Print command (plus explanation if enabled)
4. Ask for confirmation (unless overridden)
5. Execute safely

---

## 🛡️ Safety & Guarantees

* **No silent deletes.** tate refuses to generate destructive commands unless explicitly allowed.
* **Transparency.** Every translation shows the exact command before running.
* **Control.** You decide: run, skip, print-only, or script the JSON.

---

## 🧩 Examples

```bash
# Find all PDFs in home directory
tate find all pdf files in home directory
# -> find ~ -type f -iname '*.pdf'

# Show disk usage
tate check disk space usage
# -> df -h

# List conda environments
tate anaconda environment list please
# -> conda env list
```

---

## 🧪 Development

```bash
pytest tests/
```
