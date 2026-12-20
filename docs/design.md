# meridian: design

Status (2026-12-20): version 0.2.0. The plugin is public: templates, tools with tests, and the four skills. `init` ran on one real repository with scheduled agents; `CHANGELOG.md` lists what that run changed. Parallax and pulsar are changed as "What changes in the other two" describes, and released. The name follows parallax: a meridian is the reference line measurements are taken against.

## The ecosystem

Three Claude Code plugins, each useful alone, with no concept owned twice.

| Plugin | Owns | One-line rule |
|---|---|---|
| **parallax** | Documentation | The code is the oracle; docs follow. |
| **meridian** | Development: how a change is made, checked and tracked | Every rule names what enforces it. |
| **pulsar** | Autonomy: who works unattended, when, and inside what limits | Agents coordinate through shared state, inside a sandbox. |

### Who owns what

| Concept | Owner | Leaves |
|---|---|---|
| Docs pages, docs site, sync, dive, gap, glossary, decision records | parallax | |
| Tickets: issues with a priority tier, ideas table, ticket scripts, the filing gate | meridian | parallax |
| Work states of an issue (triage and execution labels) | meridian | pulsar |
| Development rules: testing, lint, architecture, change flow | meridian | pulsar `RULES.md` (generic part), project `CLAUDE.md` |
| The project's check commands, fast and full | meridian | pulsar `config.toml` `[checks]` |
| Commit, branch and pull-request conventions; issue and PR templates | meridian | pulsar `PROTOCOL.md` |
| Routines, runner, timers, sprints | pulsar | |
| Roles (`plan`, `code`, `review`), the guard hook, the merge gate | pulsar | |
| Sandbox, scoped token, branch protection | pulsar | |
| Milestones and the page for the phone | pulsar | |

### How they meet without depending on each other

- **One folder for the set.** meridian and pulsar keep their files in `.skills/<plugin>/` (moved from `.meridian/` and `.pulsar/` on 2026-12-20), so a repository gets one folder for both. Parallax stays in `docs/parallax/`: it is public, and its files are docs.
- **A marker file per plugin** in the target repository: `docs/parallax/parallax.toml`, `.skills/meridian/meridian.toml`, `.skills/pulsar/config.toml`. A plugin that finds another's marker uses it; one that does not carries on.
- **Run-time files are committed to the target repository.** Scripts and rules work in a fresh clone with no plugin installed. pulsar depends on this.
- **Hand-offs go through the repository, not through skill calls.** parallax has a suspicion → it runs meridian's ticket script if `.skills/meridian/` exists, otherwise it reports the suspicion and stops. pulsar needs the checks → it reads `.skills/meridian/meridian.toml` if present, otherwise its own `config.toml`.
- **No `dependencies` in any `plugin.json`.** Declared dependencies install and enable each other and make a plugin fail to load when one is missing, which is the coupling to avoid.
- **The three declare nothing about each other.** See "Distribution" for how they are still installable as a set.

### Distribution

Sold two ways from one marketplace repository (for example `LuCazzola/skills`):

- **Separately.** The marketplace lists parallax, meridian and pulsar, each sourced from its own GitHub repository. Anyone installs the one they want.
- **As one package.** A fourth, empty plugin in the same marketplace declares the three as `dependencies`, so installing it installs and enables all of them. The coupling lives only in this bundle: the three plugins still declare nothing about each other.

```json
{
  "name": "lucazzola",
  "owner": { "name": "Luca Cazzola" },
  "plugins": [
    { "name": "parallax", "source": { "source": "github", "repo": "LuCazzola/parallax" } },
    { "name": "meridian",    "source": { "source": "github", "repo": "LuCazzola/meridian" } },
    { "name": "pulsar", "source": { "source": "github", "repo": "LuCazzola/pulsar" } },
    { "name": "all",      "source": "./all" }
  ]
}
```

`all/.claude-plugin/plugin.json` holds only `"dependencies": ["parallax", "meridian", "pulsar"]`. To confirm when built: that an empty plugin with only dependencies validates and installs.

Git submodules are ruled out: Claude Code copies an installed plugin into a cache and has no supported way to nest one plugin in another, and a user with parallax installed twice would get its hook firing twice.

Each plugin's fallback when the others are absent:

| Missing | Effect |
|---|---|
| meridian | parallax reports suspicions without filing them. pulsar uses its own `[checks]` and a minimal built-in task-label set. |
| parallax | meridian has no docs rule to point at; its ideas table still renders on GitHub. pulsar agents orient from `CLAUDE.md` only. |
| pulsar | parallax and meridian serve interactive work exactly as they do today. |

## What meridian is

meridian makes a repository's development rules explicit and checkable, and keeps track of work that was noticed but not done. It serves a person working with Claude Code interactively; pulsar agents are one more consumer.

### The rule model

Derived from LeRoboLab, where the rules that hold are the ones something enforces. Every rule has four parts:

| Part | Example (from LeRoboLab) |
|---|---|
| **Rule** | An underscore name is never read or imported from outside its class or file. |
| **Why** | A private name is its owner's to change. |
| **Enforced by** | `ruff` `SLF001`, `PLC2701` |
| **Scope** | `src/`; `scripts/` exempt because diagnostics read internals |

"Enforced by" is one of, strongest first:

1. **Lint rule**: a named rule in the linter config, with its reason in a comment beside it.
2. **Test**: an architecture test (layering, layout, naming).
3. **Hook or CI**: a required check.
4. **Review question**: a line in the pull-request template that the author must answer.
5. **Judgement**: nothing enforces it. Allowed, and labelled as such, so nobody mistakes it for a guarantee.

`/meridian:rule` refuses to add a rule without this field and offers to build the enforcement (a lint selection, a test, a template line). Promoting a rule up this ladder is the normal way rules mature.

### Default rules

Shipped as a starting set; `init` proposes them and the user keeps, edits or drops each. Project-specific rules are added in the same format.

**Testing**

| Rule | Enforced by |
|---|---|
| Red before green, one slice at a time: the failing test first, then only enough code to pass it. | Judgement; review question |
| A test is never edited to make it pass. A test changes only when the requirement does, and the pull request says which requirement. | Review question (PR template) |
| Test behaviour through the public interface. A test survives a refactor that leaves behaviour unchanged. | Review question |
| No tautological tests: expected values come from an independent source. Break the code and watch the test go red before relying on it. | Judgement |
| A test file must earn its place: it belongs to one of the kinds the project lists; extend an existing file first. | Review question; the kinds live in `RULES.md` |
| The pull-request test tier stays under a time budget; a slow new test displaces an old one or is marked slow. | CI timeout |
| Verify end to end before calling something done, and report what was observed. | Judgement |

**Lint and architecture**

| Rule | Enforced by |
|---|---|
| Lint is a short, chosen list of rules, each with its reason written beside it, at a pinned linter version. | Judgement |
| The same commands run in the pre-push hook and in CI. | Both call `check.py` |
| Architecture rules are tests (import layers, file layout, naming), not prose. | Test |
| An API that was removed is banned by lint, with a message naming its replacement. | Lint (banned-API rule) |
| A broad or silent `except` says why. | Lint |

**Change flow**

| Rule | Enforced by |
|---|---|
| Work happens on a `feat/…` or `fix/…` branch and reaches the default branch through a pull request. | Branch protection where available |
| A commit subject is `type(scope): <the behaviour that is now true>`. | Judgement |
| A fix closes its issue with `Fixes #N: <what fixed it>`. | Judgement |
| A pull request merges only with its required checks green; the checks are named. | Branch protection, or the rule itself where the plan does not enforce it |
| Fast checks (seconds) run before every push. | `.githooks/pre-push` |

**Design**

| Rule | Enforced by |
|---|---|
| Question whether new code is needed; prefer the smallest change. | Judgement |
| Before building anything bigger than a helper, look for an existing tool and report what was found. | Judgement |
| A comment states a non-obvious constraint in one to three lines. | Judgement |
| Ask the human only for what only the human can give (an account, a payment, a licence, a new dependency, a file only the human changes). Any other unclear choice is decided by the session, the option easiest to undo, stated in the pull request. A blocker another issue can remove makes the issue `blocked`, not `ready-for-human`. | Judgement |

Docs rules are parallax's and are not restated here.

### Tickets and work states

The ticket system moves from parallax unchanged in behaviour:

- **Issues** on GitHub with one priority tier (`Prio:CRITICAL`, `Prio:HIGH`, `Prio:WANTED`, `Prio:MINOR`, the order work is taken in) and `needs-triage` until reproduced.
- **Ideas** in a table in the repository, reviewed in the same pull request as the code they concern.
- **Observed, Reproduce and Suspected cause** kept apart; every ticket is a lead, not a fact.
- **The filing gate** (`auto_file_issues`): ask before publishing an issue on a public repository. Unattended sessions file an idea instead.
- **Scripts** `open_ticket.py`, `edit_ticket.py`, `close_ticket.py`, and the bug issue template.

meridian adds the work states, so that the life of an issue is defined in one place. The triage half is the vocabulary LeRoboLab already uses:

| State | Meaning |
|---|---|
| `needs-triage` | Not yet reproduced or evaluated |
| `needs-info` | Waiting on the reporter |
| `ready-for-agent` | Fully specified, with acceptance checks; an agent may take it |
| `ready-for-human` | Needs what only a person can give: an account, a payment, a licence, a new dependency, hardware, a decision that is theirs |
| `blocked` | Waits for another issue to close; `set_state.py --unblock` releases it |
| `in-progress` | Claimed; a branch exists |
| `in-review` | Pull request open |
| `changes-requested` | Review sent it back |
| `wontfix` | Will not be actioned |

The label strings are a mapping in `meridian.toml`, so a repository can keep its own names. A state's default label is its name, with one exception: `ready-for-human` is labelled `needs-human`, which says what the state means to a person who reads the issue list. pulsar drops its `pulsar:*` labels and moves issues through these.

Goals have one source. The milestone an issue is attached to says which goal it serves; milestones are pulsar's (see the ownership table), so meridian keeps no goal data and creates no goal label. `init` offers to fold labels that repeat a milestone into the milestone and delete them.

A ticket and a task remain different things: a ticket records something noticed, a task is planned work. `ready-for-agent` is what turns either into work.

### Files in a target repository

```
.skills/meridian/
  meridian.toml            # marker; checks, label mapping, ticket gate
  RULES.md              # the rule tables
  tickets/
    README.md           # how tickets work
    ideas.md            # the ideas table
  tools/
    check.py            # runs the fast or full checks from meridian.toml
    check_rules.py      # fails when a rule names no check, or cites a test that does not exist
    open_ticket.py, edit_ticket.py, close_ticket.py
    set_state.py        # moves an issue to a work state
.githooks/pre-push      # python3 .skills/meridian/tools/check.py --fast
.github/ISSUE_TEMPLATE/bug.md
.github/pull_request_template.md
CLAUDE.md               # a short block between meridian markers pointing to RULES.md
```

`meridian.toml`:

```toml
[checks]
fast = ["uvx ruff@0.17.6 check"]          # seconds; pre-push
full = ["docker exec app pytest"]         # CI and before a pull request

[tickets]
auto_file_issues = "private"              # "always" | "private" | "never"

[labels]
ready-for-agent = "ready-for-agent"       # state = label string in this repository
```

When parallax is present, its `check_docs.py` is added to `fast`, and parallax may render `.skills/meridian/tickets/` in the docs site.

### Skills

| Skill | Invoked by | Does |
|---|---|---|
| `meridian:init` | the user, once | Inspects the repository (linter, tests, CI, hooks, existing conventions), proposes the rule set, installs the files. Migrates tickets out of `docs/parallax/` when found. |
| `meridian:rule` | the user | Adds, changes or retires a rule. Requires "enforced by" and offers to build it. |
| `meridian:ticket` | the model or the user | Files something noticed and left undone. Moved from `parallax:ticket`. |
| `meridian:triage` | the user, or pulsar's planner | Moves issues between work states: reproduces, asks for info, writes acceptance checks, marks ready. |

No plugin-level hook: the git hooks in the repository run the fast checks whether or not the plugin is installed.

**Updating an installed repository.** `init` run again is the update path. `meridian.toml` records the plugin version that set the repository up. `scripts/compare.py` puts each installed file in one of these states: the same as its template, an older template nobody touched (replace it), changed by the user only (leave it), or changed on both sides (show the diff). It tells an older template from a user's edit by the hashes in `templates.lock.json`, one entry per release. `RULES.md` is compared row by row and `meridian.toml` key by key, because both hold the repository's own choices. Nothing is replaced without a yes.

## What changes in the other two

Done in both working trees on 2026-12-19, uncommitted. Parallax's change is on the branch `feat/tickets-move-to-meridian`.

**parallax**

- Remove the `ticket` skill, the ticket scripts and pages from its templates, and `[tickets]` from `parallax.toml`.
- `sync`, `dive` and `gap` record a suspicion through `.skills/meridian/tools/open_ticket.py` when `.skills/meridian/` exists, and otherwise report it in their reply.
- `init` gains a migration note for repositories that still hold tickets under `docs/parallax/`, pointing to `meridian:init`.
- `sync` needed no change: it never filed tickets itself.

**pulsar**

- `PROTOCOL.md` loses the pull-request, commit and label conventions and the "With parallax" ticket lines; it points to `.skills/meridian/RULES.md` and `.skills/meridian/tickets/README.md` when present.
- `RULES.md` keeps only autonomy rules (roles, protected files, merge gate, milestones, branch protection).
- `config.toml` loses `[checks]` when `.skills/meridian/meridian.toml` exists; the builder runs `check.py --full` before a pull request and the reviewer runs it again.
- The planner uses meridian's work states; the reviewer applies `RULES.md` by rule; the gardener's triage duty becomes `meridian:triage`.
- The dashboard reads the label mapping from `meridian.toml`.
- `init` offers `/parallax:init` and `/meridian:init` first, in that order of independence: neither is required.

## Build order

1. **meridian core**: `init`, `RULES.md` with the default set, `check.py`, the git hooks. Usable alone on a repository with no tickets.
2. **Tickets move**: scripts and skill copied from parallax into meridian with tests; `meridian:init` migration; then removed from parallax in a release that points to meridian.
3. **Work states and `triage`.**
4. **`meridian:rule`.**
5. **pulsar adopts meridian**: protocol, rules, config and dashboard as listed above.
6. **The shared marketplace repository and the bundle plugin.**

Proving ground: LeRoboLab already has almost every piece by hand (ruff with reasons, architecture tests, pre-push hook, PR template, tickets, triage labels). `meridian:init` run there should reproduce its current setup with few differences; each difference is either a gap in meridian or a rule LeRoboLab keeps for itself.

## Open decisions

- **How strict the defaults are.** Built as: all default rules are offered at setup and none is silently installed. To revisit if a fixed, imposed set is wanted.
- **Location of the ideas table.** Built as `.skills/meridian/tickets/ideas.md`, which is hidden from casual browsing. `docs/tickets/ideas.md` would be more visible but claims a `docs/` path next to parallax.
- **Languages.** The rule model is language-neutral; the default enforcement recipes (ruff, import-linter, pytest tiers) are Python-first, like parallax's API reference.
- **Commit-message hook.** Not built: LeRoboLab follows the format without one. The rule stays at "Judgement" until someone wants it enforced.
