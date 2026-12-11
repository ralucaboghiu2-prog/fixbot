# FixBot: an AI agent that fixes bugs and proves it

**FixBot reads a GitHub issue, finds the root cause in your code, fixes it, and then *verifies its own fix* by running your tests. If the tests still fail, it rethinks and retries.** It never edits tests to cheat, and it never touches your original repo (it works in a sandbox copy and hands you a patch).

## The problem
Developers lose hours on small bugs: reading the issue, hunting through code, fixing, re-running tests. Most "AI coding" tools suggest a fix and hope. FixBot closes the loop: **reproduce -> fix -> verify -> retry**.

## How it works
```
Issue -> [Explore repo] -> [Run tests: reproduce failure] -> [Find root cause]
      -> [Minimal edit] -> [Run tests again] -> pass? -> Patch + PR description
                                              -> fail? -> read output, retry
```
**Tools the agent uses (tool calling, autonomous loop):**
| Tool | Purpose |
|---|---|
| `list_files` / `read_file` / `search_code` | Understand the codebase |
| `run_tests` | Reproduce the bug and verify the fix |
| `edit_file` | Apply a minimal, exact-match patch |

**Safety by design:** all paths are confined to the workspace, edits need an exact unique match, tests have a 60s timeout, and the original repo is never modified unless you pass `--in-place`.

## Quick start
```bash
pip install -r requirements.txt
export GEMINI_API_KEY=your_key_here   # free key from aistudio.google.com/apikey

# 1. See the bug (1 failing test)
cd demo_repo && python -m pytest -q && cd ..

# 2. Let FixBot fix it
python -m fixbot demo_repo --issue "Coupon SAVE10 is not applied when the cart total is exactly 100"
```
Use it on your own project: `python -m fixbot /path/to/repo --issue "..."` (needs a pytest suite).

Works with any OpenAI-compatible provider: set `LLM_API_KEY`, `LLM_BASE_URL` and `FIXBOT_MODEL`. Run `python list_models.py` to see available model names.

## Business value
Every engineering team has a backlog of small, well-defined bugs. FixBot turns "issue -> verified patch" into minutes, ready to become a GitHub App that opens a PR automatically on every labeled issue.

## Roadmap
- GitHub App: auto-open a PR when an issue is labeled `fixbot`
- Support for JS/Go test runners
- Multi-file refactors and a human-approval step before merge

## Tech
Python, Gemini API (function calling via OpenAI-compatible endpoint), pytest.
