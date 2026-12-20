# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

Meridian is a Claude Code plugin: development rules that each name what enforces them, plus tickets and work states. `docs/design.md` holds the design, the ownership table shared with the sibling plugins, and the build order. Everything in this repository is written in English.

## Commands

- `python3 -m unittest discover -s test` runs all tests.
- `python3 -m unittest test.test_tools.Tools.test_full_runs_fast_then_full` runs one.
- `claude plugin validate .` validates the plugin.
- `python3 scripts/compare.py --record` stores the hashes of the current templates in `templates.lock.json`. Run it after any change under `templates/`; a test fails until you do.
- `claude --plugin-dir .` loads it locally; skills appear as `/meridian:<skill>`.

## Architecture

- `templates/meridian/` is copied to `.skills/meridian/` in a target repository by `/meridian:init`. Its `tools/` scripts must run there with only the Python standard library and `gh`, with no plugin installed: pulsar runs agents in fresh clones and depends on this.
- `tools/open_ticket.py` is the shared module: the other ticket scripts and `set_state.py` import its `gh`, `config` and `label` helpers. Tests run the scripts as subprocesses in a throwaway repository with a fake `gh` on the PATH that logs its calls.
- The ticket scripts came from parallax 0.5.0 (`templates/docs/parallax/tools/`). Keep their behaviour and output format compatible until parallax has dropped its copies, so repositories can migrate without rewriting issues.
- `templates/meridian/RULES.md` is the default rule set. Every rule row needs an "Enforced by" value from the ladder at the top of that file.

- `scripts/compare.py` is the update path: `/meridian:init` on an installed repository runs it to tell a file the user changed from one that is only older. It knows an older template by its hash in `templates.lock.json`, one entry per released version. A release bumps the version in `plugin.json` and `marketplace.json`, adds its section to `CHANGELOG.md`, and records the hashes.

## Boundaries with the sibling plugins

Three independent plugins: parallax (documentation), meridian (development), pulsar (autonomy). None may depend on another: no `dependencies` in `plugin.json`, no calls to another plugin's skills. They meet through marker files in the target repository (`docs/parallax/parallax.toml`, `.skills/meridian/meridian.toml`, `.skills/pulsar/config.toml`). A concept has one owner; before adding one here, check the ownership table in `docs/design.md`.
- A skill exists only for something a person invokes when they need it, or something the model invokes to force a behaviour. What a script already does (`check.py`) or what a file already says (`RULES.md`) gets no skill. `meridian:check` was removed for this reason: the checks are `python3 .skills/meridian/tools/check.py`, and reading a change against the rules is the reviewer's job.
