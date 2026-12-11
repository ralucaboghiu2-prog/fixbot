import argparse
import sys

from .agent import run_agent

p = argparse.ArgumentParser(prog="fixbot", description="Autonomous bug-fixing agent")
p.add_argument("repo", help="path to the repo (must have pytest tests)")
p.add_argument("--issue", required=True, help="issue text")
p.add_argument("--in-place", action="store_true", help="edit the repo directly instead of a sandbox copy")
a = p.parse_args()
r = run_agent(a.repo, a.issue, a.in_place)
sys.exit(0 if r["passed"] else 1)
