<p align="center"><img src="src/forgeloop/dashboard/assets/logo.svg" alt="ForgeLoop: plan, build, verify, improve" width="520"></p>

<p align="center">
<b>Your autonomous AI project team: it plans, architects, builds, tests and learns, for any stack.</b><br>
Point your coding agent at this repo and get research-backed docs, a critiqued plan and proven, reviewed commits.
</p>

<p align="center">
<a href="#quick-start">Quick start</a> ·
<a href="#how-it-works">How it works</a> ·
<a href="#the-dashboard">Dashboard</a> ·
<a href="#works-with-any-agent">Any agent</a> ·
<a href="docs/WORKFLOW.md">Docs</a>
</p>

---

AI agents are fast. On a real project they also lose track of work, mark things done without proof, start ten tasks and finish none, stop halfway with "blocked", and fill the repo with stray files and long instruction files.

**ForgeLoop is the harness that stops that.** It gives your agent:
- a dependency-aware task plan it changes only through a CLI;
- strict rules for claiming, testing, reviewing and committing;
- cheap terminal views, so it never reads big files;
- a local dashboard where you watch everything live.

It works with any stack (Rust, Go, Laravel/PHP, TypeScript, Python, mixed) and any agent that can run shell commands.

## Quick start

You need Python 3.10+ and Git. There are no other dependencies: no pip, no npm, no Docker.

**1. Install the engine once per machine** (versions sit side by side in `~/.forgeloop/engines/`):
```sh
git clone <forgeloop-repo-url> forgeloop && cd forgeloop
forgeloop.cmd setup            # Linux/macOS: ./forgeloop setup
forgeloop.cmd setup --path     # also add ~/.forgeloop/bin to your user PATH (otherwise it prints how)
```
If `fl.py` ever says the engine is missing, run `setup` again (or `python .forgeloop/fl.py vendor` for CI). The full guide, with expected output and a troubleshooting table, is [docs/INSTALL.md](docs/INSTALL.md).

| Global, once per machine (`~/.forgeloop/`) | Per project |
|---|---|
| `engines/<version>/` the engine; `engines/current.txt` | `.forgeloop/`: `fl.py`, `VERSION`, `config/`, `project/` (plan), `runtime/`, `logs/` |
| `bin/` the `forgeloop` shims | `.claude/` (agents, skills, settings), `AGENTS.md`, `CLAUDE.md` |
| `projects.json` registry used by the hub | `.mcp.json` (the `forgeloop` MCP server) |

**2. Add ForgeLoop to a project** (new or existing; preview first, nothing is overwritten silently):
```sh
forgeloop.cmd install /path/to/project            # preview
forgeloop.cmd install /path/to/project --apply
```
The project gets only its data, a 30-line launcher (`.forgeloop/fl.py`) pinned to the engine version, and the agent instructions. No engine code. For CI or cloud agents without the global engine, run `python .forgeloop/fl.py vendor` and commit `.forgeloop/engine/`.

**3. Open your agent in the project folder** and say:

> Read AGENTS.md and run the project-onboard workflow.

The agent then:
1. inspects the code;
2. asks only the questions it can't answer itself;
3. proposes a dependency-ordered plan;
4. after you approve, runs it with `project-run`.

**Coming from 0.5?** Inside the project run `~/.forgeloop/bin/forgeloop update apply --mode global --dry-run`, then without `--dry-run`. Unedited engine copies in `.forgeloop/` are removed, edited ones archived; plan, config and your edits stay.

Onboarding asks whether to keep, update or only audit your current AI setup. `project-migrate` archives stale instructions reversibly.

## How it works

```mermaid
flowchart LR
  A[Onboard: inspect, ask, plan] --> B[Claim a ready task]
  B --> C[Implement in owned files]
  C --> D[Run registered tests]
  D --> E{Independent review}
  E -- fail --> F[Finding, then fix task] --> C
  E -- pass --> G[Complete and scoped commit]
  G --> B
  C -. missing work .-> H[Create task, delegate, resume]
  H -.-> C
```

- **Thinks before planning:** an Opus `architect` researches current best practices and writes `docs/ARCHITECTURE.md` (mermaid), `STRUCTURE.md`, ADRs and `BEST-PRACTICES.md` with sources.
- **Ponytail pass:** every draft plan and large task is challenged (needed? simpler? CPU, memory, I/O cost?) and kept, simplified, merged, dropped or deferred.
- **Real user docs:** `/project-docs` keeps README, API, RUNBOOK and ONBOARDING true to the code.
- **Findings become fixes:** test failures and 5-10 critic roundtables feed fix tasks; backups and old logs are cleaned after verification.

| Principle | What enforces it |
|---|---|
| **One source of truth** | A JSON task DAG, changed only through `fl.py project`. Agents read small views (`fl.py answer next`, `task ID`, `search`, `health`), never the whole plan. Old history is archived automatically. |
| **Done means proven** | Completing a task requires recorded evidence, passing registered tests and independent reviewers: 1 normally, 5 for high risk, 8 for critical. Owners can't review their own work. Security findings can't be outvoted. |
| **Never stop halfway** | "Not built yet" is work, not a blocker. A task can only be blocked as a dependency on an existing fix task, or with a recorded owner-decision, credentials, capacity or external reason. |
| **No duplicates, no chaos** | Imports reject duplicate tasks. Claims enforce model quotas, file ownership and a review-backlog limit. Leases reveal abandoned work. |
| **Safe by default** | Standard permission mode asks before sensitive actions. Commits are task-scoped: no `git add -A`, no force push, no automatic push. A Bash guard catches unquoted redirects and mangled Windows paths before they litter your repo. |
| **Fully autonomous** | The owner grants permissions once. Agents never ask: they decide, record decisions, block owner-only items and keep working until the plan is done. |
| **Fits the project** | Only the agents and skills that match the detected stack are installed; onboarding writes project-specific agents for the rest. |
| **Stays current** | Each project knows its ForgeLoop version, checks for updates once a day, and `fl.py update apply` upgrades it without touching files you changed. |
| **Many projects** | One switcher (Ctrl+K) lists every project on the machine with progress, version and mode, and starts its dashboard. |
| **Low token use** | Instruction files are short indexes of links. Agents load one protocol or skill at a time. Screenshot review goes to the cheapest model. |
| **Self-checking setup** | `doctor` flags oversized or contradictory instructions, broad permissions, invalid hooks, reviewers with write access, personal paths and root clutter. |

## The dashboard

`forgeloop.cmd dashboard` serves a local page on 127.0.0.1. It needs no build step, and it can't run commands on your machine.

- **Overview:** progress, health warnings (stale work, review backlog, bottlenecks, critical path), live agents and recent activity.
- **Board:** a kanban of planned, running, review, blocked and done. Status changes still go through the agent CLI with evidence.
- **Timeline:** a Gantt chart of task timing and a dependency graph with the critical path highlighted.
- **Agents:** live sessions grouped by runtime (Claude, Codex, …), capacity per model tier, and the full role and skill roster.
- **Quality:** tests, coverage gaps and findings. **History:** events, commits, backups and decisions.
- **Workspace:** every ForgeLoop project on this machine, AI runtime integrations, and editable policy.

Light theme by default, with a dark toggle.

## Works with any agent

| Runtime | Entry point |
|---|---|
| Claude Code | `.claude/CLAUDE.md` (imports `AGENTS.md`), plus role agents and skills chosen for the project's stack, lifecycle hooks and permission profiles |
| Codex · Cursor · Copilot · Jules · Amp · Aider | `AGENTS.md` |
| Gemini CLI | set `contextFileName` to `AGENTS.md` |

- **Skills and roles** are plain Markdown, so any agent can follow them.
- **Non-Claude runtimes** report their sessions with `fl.py agents`, and show up on the dashboard next to Claude.
- **Many agents** can share one plan safely through claims and file ownership.
- **Many projects** each keep their own state and port, and appear together in the Workspace view.

## Everyday commands

```sh
forgeloop.cmd                   # menu
forgeloop.cmd status            # one-line project summary
forgeloop.cmd answer next       # what's ready
forgeloop.cmd answer health     # stale work, backlog, duplicates, critical path
forgeloop.cmd doctor            # check the setup
forgeloop.cmd projects          # all ForgeLoop projects on this machine
forgeloop.cmd configure --apply # sync quotas and permissions into Claude settings
```

On Linux and macOS, replace `forgeloop.cmd` with `python .forgeloop/fl.py`.

## What gets added to your project

```text
your-project/
  AGENTS.md          shared agent contract (short index of links)
  forgeloop.cmd      shim for .forgeloop/fl.py
  .mcp.json          registers the forgeloop MCP server
  .claude/           Claude Code instructions, chosen agents and skills, settings with hooks
  .forgeloop/
    fl.py  VERSION   launcher, pinned engine version
    config/ project/ policy and the plan (yours)
    docs/            protocols and input examples agents read
    runtime/ logs/   generated, ignored
```

The engine (CLI, dashboard, hub, runner) lives once per machine in `~/.forgeloop/engines/<version>/`. That's all. Your code, README and CI stay yours. Read the [structure](docs/STRUCTURE.md) and [configuration](docs/CONFIGURATION.md) docs for details.

## Docs

| Doc | Covers |
|---|---|
| [INSTALL](docs/INSTALL.md) | global setup, adding a project, migrating, troubleshooting |
| [FEATURES](docs/FEATURES.md) | every feature: agent command, MCP tool, dashboard page, data location |
| [MCP](docs/MCP.md) | registering the MCP server, verifying it, all 32 tools |


## Honest limits

- **ForgeLoop coordinates; your agent executes.** Native sub-agents, concurrency and hooks depend on your agent's CLI version.
- **Quotas are policy.** Model quotas and token budgets are enforced on task claims, not at the API level.
- **The dashboard shows only what was reported.** Live agents come from hooks or the `fl.py agents` CLI; ForgeLoop never infers them.
- **No automatic installs.** The Playwright browser runner and external skills need your approval before anything is installed.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) and the maintainer contract in [AGENTS.md](AGENTS.md). Engine code is in `src/forgeloop/`. Run the tests with:
```sh
python -m unittest discover -s tests -v
```
Changes are listed in the [CHANGELOG](CHANGELOG.md).
