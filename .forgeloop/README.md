<p align="center"><img src="dashboard/assets/logo.svg" alt="ForgeLoop" width="420"></p>

# What is in `.forgeloop/`

This folder is ForgeLoop, the project-management harness your AI coding agent uses to plan, build, test, review and commit this project. **It is not your application.** Your code stays where it is.

- **People:** run `forgeloop.cmd dashboard` (Linux/macOS: `python .forgeloop/scripts/main.py dashboard`) to watch progress, or `forgeloop.cmd` for a menu.
- **Agents:** start from [`AGENTS.md`](../AGENTS.md) in the project root. Never read this folder wholesale.

## Layout

```text
your-project/
  AGENTS.md                  shared agent contract (link index)
  forgeloop.cmd              single launcher
  .claude/                   Claude Code: CLAUDE.md, settings.json, agents/, skills/
  .forgeloop/
    VERSION, manifest.json
    config/environment.json  editable policy: quotas, review quorum, health limits, git, build, logs
    core/                    task store, insights, quality gate, findings, agent registry, project registry
    scripts/                 CLI: project, answer, agents, quality, doctor, dashboard, install, migrate…
    project/plan.json        the single source of truth for tasks, decisions, tests, findings, commits
    project/history/         archived older events (JSON lines)
    dashboard/               local server, frontend (no build step) and logo
    integrations/claude/     lifecycle hook, Bash hygiene guard, permission profiles
    docs/protocols/          short agent procedures, loaded one at a time
    library/                 optional stack agents and reviewed external skill sources
    templates/               input examples and upgrade metadata
    tests/                   regression tests
    runtime/                 SQLite telemetry, locks, reports, scratch/ (ignored)
    logs/ artifacts/ backups/ archive/   generated and recoverable data (ignored)
```

Installing into an existing project adds only `AGENTS.md`, `forgeloop.cmd`, `.claude/` and `.forgeloop/`. Existing files are never overwritten silently.

## How state is stored

- **One plan, one policy:** `project/plan.json` and `config/environment.json` are the only authoritative files.
  - All writes go through the CLI or the dashboard, as atomic replacements serialized by a SQLite lock.
  - A transaction that changes nothing writes nothing.
  - When the event log grows past 400 entries, older events move to `project/history/`.
- **Agents read views, not files:** `answer.py summary|next|task|search|health|critical`. Insights (stale work, review backlog, critical path, bottlenecks, duplicates) come from `core/insights.py`, shared by the CLI, the dashboard and the session-start brief.
- **Live agents are recorded as metadata only, in a separate SQLite database:**
  - Claude Code reports through hooks; other runtimes report through `scripts/agents.py`.
  - Raw prompts and tool inputs are never stored.
  - An agent that sends no events for 15 minutes is shown as "unconfirmed", not "running".
- **Many projects:** each dashboard registers itself in `~/.forgeloop/projects.json`, so you can switch between projects on one machine.

## Limits

- Everything is local: it's not meant for shared network drives or distributed scheduling.
- Model labels come from agent definitions, not billing data.
- Token and cost totals, and process control, are not measured.
