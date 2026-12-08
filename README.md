<p align="center"><img src=".forgeloop/dashboard/assets/logo.svg" alt="ForgeLoop: plan, build, verify, improve" width="520"></p>

<p align="center">
<b>Point your AI coding agent at this repo, and it sets up and runs your project the managed way.</b><br>
Planning, parallel agents, tests, reviews and commits, with proof at every step.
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

**New project:** copy this repo into an empty folder, then:
```sh
git init
forgeloop.cmd dashboard        # Linux/macOS: python .forgeloop/scripts/main.py dashboard
```
Open your agent in the folder and say:

> Read AGENTS.md and run the project-onboard workflow.

The agent then:
1. inspects the code;
2. asks only the questions it can't answer itself;
3. proposes a dependency-ordered plan;
4. after you approve, runs it with `project-run`.

**Existing project:** preview first, then apply. Nothing is overwritten silently.
```sh
python .forgeloop/scripts/install.py /path/to/project          # preview
python .forgeloop/scripts/install.py /path/to/project --apply
```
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

| Principle | What enforces it |
|---|---|
| **One source of truth** | A JSON task DAG, changed only through `project.py`. Agents read small views (`answer.py next`, `task ID`, `search`, `health`), never the whole plan. Old history is archived automatically. |
| **Done means proven** | Completing a task requires recorded evidence, passing registered tests and independent reviewers: 1 normally, 5 for high risk, 8 for critical. Owners can't review their own work. Security findings can't be outvoted. |
| **Never stop halfway** | "Not built yet" is work, not a blocker. A task can only be blocked as a dependency on an existing fix task, or with a recorded owner-decision, credentials, capacity or external reason. |
| **No duplicates, no chaos** | Imports reject duplicate tasks. Claims enforce model quotas, file ownership and a review-backlog limit. Leases reveal abandoned work. |
| **Safe by default** | Standard permission mode asks before sensitive actions. Commits are task-scoped: no `git add -A`, no force push, no automatic push. A Bash guard catches unquoted redirects and mangled Windows paths before they litter your repo. |
| **Fully autonomous** | The owner grants permissions once. Agents never ask: they decide, record decisions, block owner-only items and keep working until the plan is done. |
| **Fits the project** | Only the agents and skills that match the detected stack are installed; onboarding writes project-specific agents for the rest. |
| **Stays current** | Each project knows its ForgeLoop version, checks for updates once a day, and `update.py apply` upgrades it without touching files you changed. |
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
- **Non-Claude runtimes** report their sessions with `agents.py`, and show up on the dashboard next to Claude.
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

On Linux and macOS, replace `forgeloop.cmd` with `python .forgeloop/scripts/main.py`.

## What gets added to your project

```text
your-project/
  AGENTS.md          shared agent contract (short index of links)
  forgeloop.cmd      single launcher
  .claude/           Claude Code instructions, agents, skills, hooks, settings
  .forgeloop/        plan, CLI, dashboard, protocols, config, runtime state
```

That's all. Your code, README and CI stay yours. Read the [structure](docs/STRUCTURE.md) and [configuration](docs/CONFIGURATION.md) docs for details.

## Honest limits

- **ForgeLoop coordinates; your agent executes.** Native sub-agents, concurrency and hooks depend on your agent's CLI version.
- **Quotas are policy.** Model quotas and token budgets are enforced on task claims, not at the API level.
- **The dashboard shows only what was reported.** Live agents come from hooks or the `agents.py` CLI; ForgeLoop never infers them.
- **No automatic installs.** The Playwright browser runner and external skills need your approval before anything is installed.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Run the tests with:
```sh
python -m unittest discover -s .forgeloop/tests -v
```
Changes are listed in the [CHANGELOG](CHANGELOG.md).
