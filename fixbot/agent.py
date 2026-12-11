"""The FixBot agent loop: investigate -> reproduce -> fix -> verify -> retry."""
import difflib
import os
import pathlib
import shutil
import tempfile

import json

from openai import OpenAI

from .tools import TOOL_SCHEMAS, Workspace, dispatch

MODEL = os.environ.get("FIXBOT_MODEL", "gemini-3.8-flash")
BASE_URL = os.environ.get("LLM_BASE_URL", "https://generativelanguage.googleapis.com/v1beta/openai/")
API_KEY = os.environ.get("LLM_API_KEY") or os.environ.get("GEMINI_API_KEY", "")
MAX_STEPS = 25

SYSTEM = """You are FixBot, an autonomous software engineer. You receive a GitHub issue and a repo.
Work like this:
1. Explore the repo (list_files, search_code, read_file).
2. REPRODUCE first: call run_tests before changing anything, so you know the failing state.
3. Find the root cause. Make the smallest correct fix with edit_file. Never edit tests to make them pass.
4. VERIFY: call run_tests again. If anything fails, read the output, rethink, and try again.
5. When all tests pass, stop and write a short PR description: root cause, what you changed, proof.
Be concise. Never claim success unless the latest run_tests passed."""

C = {"dim": "\033[90m", "cyan": "\033[96m", "green": "\033[92m", "red": "\033[91m", "bold": "\033[1m", "end": "\033[0m"}


def say(color, text):
    print(f"{C[color]}{text}{C['end']}", flush=True)


def snapshot(root):
    return {str(p.relative_to(root)): p.read_text() for p in pathlib.Path(root).rglob("*.py")
            if "__pycache__" not in p.parts}


def make_diff(before, after):
    out = []
    for name in sorted(after):
        if before.get(name) != after[name]:
            out += difflib.unified_diff(before.get(name, "").splitlines(), after[name].splitlines(),
                                        f"a/{name}", f"b/{name}", lineterm="")
    return "\n".join(out)


def run_agent(repo, issue, in_place=False):
    work = pathlib.Path(repo).resolve()
    if not in_place:  # sandbox: never touch the original repo
        tmp = pathlib.Path(tempfile.mkdtemp(prefix="fixbot_"))
        shutil.copytree(work, tmp / "repo", ignore=shutil.ignore_patterns("__pycache__", ".git"))
        work = tmp / "repo"

    ws = Workspace(work)
    before = snapshot(work)
    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)
    tools = [{"type": "function", "function": {"name": t["name"], "description": t["description"],
                                               "parameters": t["input_schema"]}} for t in TOOL_SCHEMAS]
    messages = [{"role": "system", "content": SYSTEM},
                {"role": "user", "content": f"GitHub issue:\n\n{issue}\n\nFix it in the repo."}]

    say("bold", f"\n FixBot  |  model: {MODEL}\n Issue: {issue}\n")
    final = ""

    for step in range(1, MAX_STEPS + 1):
        resp = client.chat.completions.create(model=MODEL, messages=messages, tools=tools, tool_choice="auto")
        msg = resp.choices[0].message
        messages.append(msg.model_dump(exclude_none=True))  # keeps provider extras (thought signatures)

        if msg.content and msg.content.strip():
            say("cyan", f"[think] {msg.content.strip()}")
            final = msg.content.strip()
        if not msg.tool_calls:  # model finished
            break

        for call in msg.tool_calls:
            args = json.loads(call.function.arguments or "{}")
            arg = ", ".join(f"{k}={str(v)[:50]!r}" for k, v in args.items())
            say("dim", f"[tool ] {call.function.name}({arg})")
            out = dispatch(ws, call.function.name, args)
            if call.function.name == "run_tests":
                ok = ws.last_test_passed
                say("green" if ok else "red", f"[tests] run #{ws.test_runs}: {'ALL PASSED' if ok else 'FAILING'}")
            messages.append({"role": "tool", "tool_call_id": call.id, "content": out})

    diff = make_diff(before, snapshot(work))
    say("bold", "\n=== RESULT ===")
    say("green" if ws.last_test_passed else "red",
        f"Tests passed: {ws.last_test_passed}  |  test runs: {ws.test_runs}")
    say("bold", "\n--- Proposed patch ---")
    print(diff or "(no changes)")
    say("bold", "\n--- PR description ---")
    print(final)
    return {"passed": ws.last_test_passed, "runs": ws.test_runs, "diff": diff, "workdir": str(work)}
