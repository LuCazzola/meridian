---
name: init
description: Set up meridian in this repository - development rules, checks, tickets and work states.
disable-model-invocation: true
---

Install meridian in the current git repository. Templates are in `${CLAUDE_PLUGIN_ROOT}/templates`. Everything written to the repository is in English.

If `.skills/meridian/meridian.toml` exists, report what is installed and ask which part to redo; leave the rest. If an older `.meridian/` exists instead, move it first with `git mv .meridian .skills/meridian` and correct the path in the git hook.

meridian keeps its files in `.skills/meridian/`. `.skills/` is the one folder the plugins of this set share, so a repository gets one folder for all of them.

## 1. Inspect

Read before asking anything: the languages and package layout, the linter and its config, the test runner and any tiers or markers, CI workflows, git hooks (`core.hooksPath`, `.githooks/`, a pre-commit config), issue and pull-request templates, `CLAUDE.md` and `AGENTS.md`, and the last thirty commit subjects and branch names.

Done when you can say, for each default rule in `templates/meridian/RULES.md`, which of these holds:

- **Already here**: the repository follows it, and you can name the evidence and what enforces it.
- **Fits**: not followed yet, and nothing stands in the way.
- **Does not fit**: say why.

## 2. Agree on the rules

Show one table: rule ID, rule, your verdict, and the enforcement you found or propose. Then ask the user to keep, edit or drop each; install nothing they did not accept. For T5, ask which kinds of test file the repository accepts.

Rules already written as prose in `CLAUDE.md` or `AGENTS.md` move into `RULES.md` in its format, under "Project rules" when they are specific to this repository. A rule lives in one place: replace the prose with the meridian block from `templates/CLAUDE-stub.md`.

Offer to raise a rule's enforcement where it is cheap: a lint rule to select, a line for the pull-request template. Build only what the user accepts.

## 3. Agree on the checks

Fill `[checks]` in `meridian.toml`: `fast` holds what takes seconds (lint, a docs check), `full` the test suite as CI runs it. When `docs/parallax/parallax.toml` exists:

- `python3 docs/parallax/tools/check_docs.py` belongs in `fast`.
- The strict docs build, `python3 docs/parallax/tools/serve.py --build`, belongs in `full`. Through `uvx` the build writes a tool folder. When `docs/parallax/tools/serve.py` does not set `UV_TOOL_DIR` itself (`grep -c UV_TOOL_DIR docs/parallax/tools/serve.py` prints 0), write the check as `UV_TOOL_DIR="$PWD/<a folder git ignores>/uv-tools" python3 docs/parallax/tools/serve.py --build`. A sandboxed session then needs no write access to `~/.local/share/uv/tools`, where other projects' tools live.

## 4. Agree on the ticket gate

`[tickets] auto_file_issues` decides when a session files a GitHub issue without asking. Run `gh repo view --json visibility`, then ask it as a question; do not leave the default in silently. Give this table, with the row for this repository's visibility marked:

| Value | In a session with a person | In an unattended session (a scheduled agent) |
|---|---|---|
| `always` | Files the issue | Files the issue. On a public repository, paths and behaviour are published with nobody reading them first |
| `private` (default) | Private repository: files. Public: shows the draft and asks | Private repository: files the issue. Public: nobody can answer, so it files an idea, and no issue appears |
| `never` | Shows the draft and asks | Files an idea, and no issue appears |

Say the consequence plainly: where the gate asks first, scheduled agents open no issues by themselves, and what they notice lands in the ideas table until a person or a triage moves it. A user who runs scheduled agents on a public repository and wants their findings as issues chooses `always`.

## 5. Install

1. Copy `templates/meridian/` to `.skills/meridian/`. Set `source_roots` to the package roots you found, and `[tickets] auto_file_issues` to the agreed value.
2. Write the agreed `RULES.md`.
3. Hooks: with no hook setup present, copy `templates/githooks/pre-push` to `.githooks/` and ask before running `git config core.hooksPath .githooks`. With one present, add `python3 .skills/meridian/tools/check.py` to it instead.
4. Copy the issue and pull-request templates into `.github/`, merging with existing ones.
5. Put the block from `templates/CLAUDE-stub.md` in `CLAUDE.md` (and `AGENTS.md` if the repository keeps one), between its markers.
6. Point CI at `python3 .skills/meridian/tools/check.py --full` where the workflow is simple enough to change safely; otherwise list the commands CI and `meridian.toml` must keep in common.

Done when `python3 .skills/meridian/tools/check.py --list` prints the agreed fast checks and `python3 .skills/meridian/tools/check.py` passes, or you can name the check that fails and why.

## 6. Labels

With `gh` available, create the priority labels (`Prio:CRITICAL`, `Prio:HIGH`, `Prio:WANTED`, `Prio:MINOR`) and one label per work state, named as `[labels]` in `meridian.toml` says (the label of `ready-for-human` is `needs-human` by default). Where the repository already uses other names for a state, map to them in `[labels]` and create nothing. Ask first on a public repository.

A state has one label. Run `python3 .skills/meridian/tools/set_state.py --stray`: it lists each label of the repository that means a work state under a name `[labels]` does not use (for example a literal `ready-for-human` beside `needs-human`). For each, say which issues carry it, move those issues with `set_state.py` to the state they are in, and offer to delete the label (`gh label delete <name> --yes`). Delete nothing without a yes.

## 7. Tickets from parallax

When `docs/parallax/tools/open_ticket.py` exists, the repository holds tickets set up by an older parallax. Offer to move them:

1. Move every row of `docs/parallax/pages/tickets/ideas.md` into `.skills/meridian/tickets/ideas.md`, IDs unchanged.
2. Remove `open_ticket.py`, `edit_ticket.py` and `close_ticket.py` from `docs/parallax/tools/`.
3. Replace the two parallax ticket pages with one line pointing to `.skills/meridian/tickets/`, and fix references to `parallax:ticket` in `CLAUDE.md`.
4. Run `python3 docs/parallax/tools/check_docs.py` and fix what it reports.

GitHub issues need no migration: the labels and body format are the same.

## 8. Report

List what was installed, each rule with its enforcement, and the rules left at "Judgement" that would be cheap to enforce.
