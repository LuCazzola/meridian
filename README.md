# Meridian

> **meridian**, *noun*: the line a position is measured against.

Development rules that each name what enforces them, with tickets for what is left undone.

Meridian is a Claude Code plugin. It writes down how a repository is developed, in a form both people and agents can check a change against, and it keeps track of work that was noticed but not done.

## The hard rule

**Every rule names what enforces it.** A lint rule, a test, a hook, a question in the pull-request template, or, said openly, nothing but judgement. A rule moves up that ladder when something is built to enforce it.

## What you get

In your repository, under `.meridian/`:

| File | Holds |
|---|---|
| `RULES.md` | The rules, each with its reason and its enforcement: testing, lint and architecture, change flow, design, and your own |
| `meridian.toml` | The check commands (fast and full), the ticket gate, the label names |
| `tickets/` | How tickets work, and the ideas table |
| `tools/` | `check.py`, and the ticket and work-state scripts. They need only Python and `gh`, not the plugin |

Plus a pre-push hook, a bug template and a pull-request template.

## The skills

| Skill | Does |
|---|---|
| `meridian:setup` | Reads how the repository already works, proposes rules, installs what you accept |
| `meridian:rule` | Adds or strengthens a rule, and proves its enforcement bites |
| `meridian:check` | Runs the checks and reads a change against the rules |
| `meridian:ticket` | Files something noticed and left undone |
| `meridian:triage` | Moves issues between work states, up to "ready for an agent" |

## Works alone, and with

Meridian needs nothing else. It is one of three plugins that fit together without depending on each other:

- [parallax](https://github.com/LuCazzola/parallax): documentation that follows the code.
- meridian: how a change is made, checked and tracked.
- [pulsar](https://github.com/LuCazzola/pulsar): agents that develop and maintain a repository unattended.

## Requirements

Claude Code, Python 3.11+, `git`, and `gh` for GitHub issues (without it you get the ideas table only).

## Development

```bash
python3 -m unittest discover -s test
claude plugin validate .
```

## License

MIT
