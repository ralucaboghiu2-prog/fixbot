"""Sandboxed tools the agent can call. Everything is confined to one workspace folder."""
import pathlib
import subprocess
import sys

MAX_OUT = 6000


class Workspace:
    def __init__(self, root):
        self.root = pathlib.Path(root).resolve()
        self.test_runs = 0
        self.last_test_passed = None

    def _safe(self, rel):
        p = (self.root / rel).resolve()
        if self.root != p and self.root not in p.parents:
            raise ValueError(f"Path escapes workspace: {rel}")
        return p

    def list_files(self, path="."):
        base = self._safe(path)
        files = []
        for p in sorted(base.rglob("*")):
            if p.is_file() and not any(x in p.parts for x in (".git", "__pycache__", ".pytest_cache", "venv")):
                files.append(str(p.relative_to(self.root)))
        return "\n".join(files) or "(empty)"

    def read_file(self, path):
        text = self._safe(path).read_text()
        numbered = "\n".join(f"{i+1:4}| {l}" for i, l in enumerate(text.splitlines()))
        return numbered[:MAX_OUT]

    def search_code(self, query):
        hits = []
        for p in sorted(self.root.rglob("*.py")):
            if any(x in p.parts for x in ("__pycache__", "venv", ".git")):
                continue
            for i, line in enumerate(p.read_text().splitlines(), 1):
                if query.lower() in line.lower():
                    hits.append(f"{p.relative_to(self.root)}:{i}: {line.strip()}")
        return "\n".join(hits[:50]) or "No matches."

    def edit_file(self, path, old, new):
        p = self._safe(path)
        text = p.read_text()
        n = text.count(old)
        if n == 0:
            return "ERROR: 'old' text not found. Read the file again and copy it exactly."
        if n > 1:
            return f"ERROR: 'old' text matches {n} places. Include more context so it is unique."
        p.write_text(text.replace(old, new))
        return f"OK: edited {path}"

    def run_tests(self):
        self.test_runs += 1
        try:
            r = subprocess.run(
                [sys.executable, "-m", "pytest", "-q", "--tb=short", "-p", "no:cacheprovider"],
                cwd=self.root, capture_output=True, text=True, timeout=60,
            )
        except subprocess.TimeoutExpired:
            self.last_test_passed = False
            return "ERROR: tests timed out after 60s"
        self.last_test_passed = r.returncode == 0
        out = (r.stdout + r.stderr)[-MAX_OUT:]
        return f"exit_code={r.returncode}\n{out}"


TOOL_SCHEMAS = [
    {"name": "list_files", "description": "List all files in the repo (or a sub-folder).",
     "input_schema": {"type": "object", "properties": {"path": {"type": "string"}}}},
    {"name": "read_file", "description": "Read a file with line numbers.",
     "input_schema": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}},
    {"name": "search_code", "description": "Case-insensitive search for text in all .py files.",
     "input_schema": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}},
    {"name": "edit_file", "description": "Replace one exact, unique snippet of text in a file.",
     "input_schema": {"type": "object", "properties": {
         "path": {"type": "string"}, "old": {"type": "string"}, "new": {"type": "string"}},
         "required": ["path", "old", "new"]}},
    {"name": "run_tests", "description": "Run the project's pytest suite and return the output.",
     "input_schema": {"type": "object", "properties": {}}},
]


def dispatch(ws, name, args):
    try:
        return getattr(ws, name)(**args)
    except Exception as e:  # tool errors go back to the model so it can recover
        return f"ERROR: {e}"
