---
name: check
description: Use in a repo with .meridian/meridian.toml before a push or a pull request, or to review someone's change - runs the repository's checks and reads the change against .meridian/RULES.md.
argument-hint: "[base ref or pull request number]"
---

# Check

Only for a repo with `.meridian/meridian.toml`.

The change under check is the diff from the base to the current head: `$ARGUMENTS` if given (a ref, or a pull request number to fetch), otherwise the default branch.

1. **Run the checks.** `python3 .meridian/tools/check.py --full`. Report each command with pass or fail and, for a failure, the output that shows it. A check you could not run counts as failed; say why it could not run.
2. **Read the change against every rule** in `.meridian/RULES.md` that something automated does not already enforce. For each rule the change breaks, give the rule ID, the file and line, and what you saw. Rules about tests need the diff of the test files: a test that was edited, removed, loosened or marked as an expected failure breaks T2 unless the change states the requirement that moved.
3. **Answer the pull-request template** for the author when asked to prepare a pull request, from what you ran and saw.

Report failed checks first, then broken rules ordered by how strongly each is enforced, then a line listing the rules you read the change against and found kept. Say plainly when the change is clean.

Report only. Fixing what you found is the author's call.
