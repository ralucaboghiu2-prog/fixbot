# 2:30 Demo Video Script (record screen + voice)

**[0:00-0:20] Problem** (face or title slide)
"Developers waste hours on small bugs. AI tools suggest fixes, but nobody checks if they work. I built FixBot: an agent that fixes the bug AND proves the fix."

**[0:20-0:45] Show the bug**
Terminal: `cd demo_repo && python -m pytest -q`  -> 1 failed.
"A customer reports: coupon SAVE10 doesn't apply at exactly 100. Our test confirms it."

**[0:45-1:50] Run the agent (the money shot)**
`python -m fixbot demo_repo --issue "Coupon SAVE10 is not applied when the cart total is exactly 100"`
Narrate as it runs:
- "First it reproduces the failure, tests run #1 fail."
- "It searches and reads the code on its own."
- "It finds the root cause: an off-by-one, greater-than instead of greater-or-equal."
- "It makes a one-character fix, then re-runs the tests: all passed."
Point at the colored test lines and the final patch.

**[1:50-2:10] Safety + architecture** (show README diagram)
"It works in a sandbox, never edits tests, and retries if its fix fails."

**[2:10-2:30] Impact + future**
"Next: a GitHub App that opens a verified PR for every labeled issue. Thanks!"

## Recording tips
- Terminal font big (18pt+), dark theme, clear the screen first.
- Do a full dry run first; record the best take.
- Keep it UNDER 3 minutes.
