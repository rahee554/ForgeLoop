<p align="center"><img src="../src/forgeloop/dashboard/assets/logo.svg" alt="ForgeLoop" width="420"></p>

# How ForgeLoop is laid out

ForgeLoop is the project-management harness your AI coding agent uses to plan, build, test, review and commit a project. **It is not your application.** Since 0.6 the engine is installed once per machine; a project keeps only its data and a small launcher.

- **People:** run `forgeloop.cmd dashboard` (Linux/macOS: `python .forgeloop/fl.py dashboard`) to watch progress, or `forgeloop.cmd` for a menu.
- **Agents:** start from [`AGENTS.md`](../AGENTS.md) in the project root. Never read `.forgeloop/` wholesale.

## Layout

```text
~/.forgeloop/                      machine-wide (FORGELOOP_HOME overrides)
  engines/<version>/forgeloop/     an engine, side by side; engines/current.txt names the newest setup
  bin/forgeloop(.cmd)              global command: defers to a project's fl.py, else the current engine
  projects.json                    registry of projects for the hub and switcher

your-project/
  AGENTS.md                  shared agent contract (link index)
  forgeloop.cmd              shim for .forgeloop/fl.py
  .claude/                   Claude Code: CLAUDE.md, settings.json (hooks call fl.py), chosen agents/ and skills/
  .forgeloop/
    fl.py                    launcher: runs the engine version pinned in VERSION
    VERSION                  pinned engine version
    source.json installed.json   where the install came from; hashes of managed files (safe updates)
    config/environment.json  editable policy: quotas, review quorum, health limits, git, build, logs
    project/plan.json        the single source of truth for tasks, decisions, tests, findings, commits
    project/history/         archived older events (JSON lines)
    docs/protocols/          short agent procedures, loaded one at a time
    docs/templates/          input examples (profile, tasks, test, browser)
    engine/forgeloop/        optional vendored engine (`fl.py vendor`) for CI and cloud agents
    runtime/                 SQLite telemetry, locks, reports, scratch/ (ignored)
    logs/ artifacts/ backups/ archive/   generated and recoverable data (ignored)
```

Engine package (`src/forgeloop/` in the repo): `cli.py` and `paths.py`; `core/` (task store, insights, quality gate, findings, registries); `scripts/` (one file per command); `dashboard/` (hub, server and a no-build frontend); `integrations/claude/` (hooks and permission profiles); `catalog/` (agents, skills, project AGENTS.md and CLAUDE.md); `docs/protocols/`, `templates/`, `launcher/`.

Installing into an existing project adds only `AGENTS.md`, `forgeloop.cmd`, `.claude/` and `.forgeloop/`. Existing files are never overwritten silently.

## How state is stored

- **One plan, one policy:** `project/plan.json` and `config/environment.json` are the only authoritative files.
  - All writes go through the CLI or the dashboard, as atomic replacements serialized by a SQLite lock.
  - A transaction that changes nothing writes nothing.
  - When the event log grows past 400 entries, older events move to `project/history/`.
- **Agents read views, not files:** `fl.py answer summary|next|task|search|health|critical`. Insights (stale work, review backlog, critical path, bottlenecks, duplicates) come from `core/insights.py`, shared by the CLI, the dashboard and the session-start brief.
- **Live agents are recorded as metadata only, in a separate SQLite database:**
  - Claude Code reports through hooks; other runtimes report through `fl.py agents`.
  - Raw prompts and tool inputs are never stored.
  - An agent that sends no events for 15 minutes is shown as "unconfirmed", not "running".
- **Many projects:** each dashboard registers itself in `~/.forgeloop/projects.json`, so you can switch between projects on one machine.

## Limits

- Everything is local: it's not meant for shared network drives or distributed scheduling.
- Model labels come from agent definitions, not billing data.
- Token and cost totals, and process control, are not measured.
