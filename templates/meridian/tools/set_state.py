"""Move a GitHub issue to a work state: adds that state's label and removes every other state
label it knows, under the repository's name, the default name and the state's own name. States
and their label strings are `[labels]` in meridian.toml."""

from __future__ import annotations

import argparse

from open_ticket import DEFAULT_LABELS, gh, issue_json, label, require_github

STATES = ["needs-triage", "needs-info", "ready-for-agent", "ready-for-human",
          "in-progress", "in-review", "changes-requested", "wontfix"]
NEEDS_COMMENT = ("needs-info", "ready-for-human", "wontfix")  # the question, the blocker, or the reason


def state_labels() -> set[str]:
    """Every label that means a work state: the repository's names, the default names and the
    state names themselves. A stray one must not survive a move, or an issue shows two states."""
    return {label(s) for s in STATES} | {DEFAULT_LABELS.get(s, s) for s in STATES} | set(STATES)


def stray_labels(repo_labels: list[str]) -> list[str]:
    """Labels of the repository that mean a work state under a name this repository does not use."""
    used = {label(s) for s in STATES}
    return sorted(name for name in repo_labels if name in state_labels() - used)


def set_state(number: str, state: str, comment: str | None = None) -> str:
    require_github()
    n = number.lstrip("#")
    current = [entry["name"] for entry in issue_json(n, "labels")["labels"]]
    stale = [name for name in current if name in state_labels() and name != label(state)]
    gh("issue", "edit", n, "--add-label", label(state), *[a for s in stale for a in ("--remove-label", s)])
    if comment:
        gh("issue", "comment", n, "--body", comment)
    return f"#{n} {state}"


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("number", nargs="?", help="issue number (#12 or 12)")
    p.add_argument("state", nargs="?", choices=STATES)
    p.add_argument("--stray", action="store_true",
                   help="list the repository's labels that mean a work state under a name it does not use")
    p.add_argument("--comment", help="why it moved; required for needs-info, ready-for-human and wontfix")
    a = p.parse_args()
    if a.stray:
        require_github()
        print("\n".join(stray_labels(gh("label", "list", "--limit", "500", "--json", "name", "--jq", ".[].name").splitlines())))
        raise SystemExit(0)
    if not (a.number and a.state):
        p.error("give an issue number and a state")
    if a.state in NEEDS_COMMENT and not a.comment:
        p.error(f"moving to {a.state} needs --comment: the question, the blocker, or the reason")
    print(set_state(a.number, a.state, a.comment))
