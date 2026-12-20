<p align="center"><img src="assets/logo.svg" alt="Meridian logo" width="120"></p>

# Meridian

> **meridian**, *noun*: the line a position is measured against.

Development rules that each name what enforces them.

## A line to measure against

A star has no position until you measure it against a line. A change is the same: "good" means
nothing until there is a rule to hold it against.

Most repos have such rules, but as habits. An agent cannot follow a habit it was never told.
Meridian is a Claude Code plugin that writes the rules down, and ties each one to the thing that
checks it.

## The hard rule

**Every rule names what enforces it.**

- A lint rule, a test, a hook, or a question in the pull-request template.
- Or, said openly: nothing but judgement.
- A rule moves up that ladder when something is built to enforce it.

## Install

```text
/plugin marketplace add LuCazzola/meridian
/plugin install meridian@meridian
```

Then, in your repo:

```text
/meridian:init
```

## What you get

Everything lives in `.skills/meridian/`:

| File | Holds |
|---|---|
| `RULES.md` | The rules, each with its reason and what enforces it |
| `meridian.toml` | The check commands, fast and full, and the label names |
| `tickets/` | How tickets work, and a table of ideas |
| `tools/` | The check script, the rule-table check and the ticket scripts. They need only Python and `gh` |

Outside that folder: a pre-push hook in `.githooks/`, and a bug template and a pull-request
template in `.github/`.

## The skills

| Skill | Runs | Does |
|---|---|---|
| `meridian:init` | Once, by you, and again after a plugin update | Reads how the repo already works, proposes rules, installs what you accept. On a repo that has Meridian it shows what is new and applies what you accept |
| `meridian:rule` | When you want a rule | Adds or strengthens a rule, and proves that its check bites |
| `meridian:ticket` | When something is left undone | Files it: an issue, or a row in the ideas table |
| `meridian:triage` | When issues pile up | Moves an issue between work states, up to "ready for an agent" |

Claude starts `ticket` and `triage` by itself when the moment fits.

## The set

Meridian is one of three plugins. Each works alone, and they use each other when a repo has them.

- [parallax](https://github.com/LuCazzola/parallax): docs that follow the code.
- [pulsar](https://github.com/LuCazzola/pulsar): agents that work on the repo while you sleep.
  They obey Meridian's rules and use its work states.

## Status

Unit-tested, and in use on one real repo with scheduled agents. [CHANGELOG.md](CHANGELOG.md) lists what that first run changed. Expect faults.

## Requirements

- Claude Code
- Python 3.11+ and `git`
- `gh` for GitHub issues. Without it you get the ideas table only

## Development

```bash
python3 -m unittest discover -s test
claude plugin validate .
```

## License

MIT
