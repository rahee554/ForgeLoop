# Changelog

## 0.5.1

- Runner: "Start working" on the dashboard, or `runner.py start`, runs the project unattended. A supervisor launches headless Claude Code or Codex sessions while ready or review work remains, pauses when there is no progress, and shows a live log. It can focus on chosen tasks.
- Action center on Overview: whether work is running and why not, what needs the owner, what is next, and start, stop and resolve buttons. New Blockers page, where owner decisions are resolved and recorded from the UI.
- Owner decisions: agents record questions with options and a recommendation (`project.py ask`). The owner answers on the new Owner decisions page. Answers are stored as owner decisions linked to the question and tasks, and unblock those tasks. Decisions carry who made them and the linked tasks.
- Responsive layout for every page; large plans render quickly.
- Autonomous page (run status, start and stop, live log, needs-you, next-up), a one-line run strip on Overview, and a compact agent hierarchy graph (session → agents → nested sub-agents, with labels, model tiers and durations).
- Runner fixes: refuses to start in a folder Claude Code has not trusted (exact path match), and runs with project settings only, so personal user-level hooks that wait for a person cannot stall unattended sessions.
- Telemetry: sub-agents record their parent, label and type; sessions record their kind and go idle after 10 min of silence. Live updates no longer refetch the full state every 2 s.
- Hub: works with projects still on older versions, and caches registry lookups (a stuck page was traced to this).

## 0.5.0

- Versioned installs: every project records where its ForgeLoop came from (`.forgeloop/source.json`) and a hash of each managed file (`.forgeloop/installed.json`).
- Daily update check: runs in the background at session start, at most once a day. The session brief and the dashboard show when a newer version exists.
- Safe updates: `update.py apply` replaces only the files the project has not edited. Edited files are kept and the new version is staged for review. Plan, config, settings and AGENTS.md are never overwritten, and settings are regenerated afterwards. `update.py adopt` records installs made before 0.5, recognising any past ForgeLoop version as unedited.
- One port for every project: `forgeloop.cmd dashboard` opens the hub at http://127.0.0.1:8765/p/<project>/. The hub starts each project's own server on a private port when it is first opened, and proxies requests, including live updates, to it. Projects keep their own version, plan and token. Older dashboards still work behind the hub.
- Project switcher: every page has a searchable switcher (Ctrl+K) showing each project's progress, version, mode and updates. It can start offline dashboards. The Workspace project table supports sorting, start, copy path and forget.

## 0.4.0

- Fully autonomous mode: the owner grants permissions once (`autonomy.py request|grant`, `configure.py --mode autonomous`). After that nothing prompts. Ungranted actions are refused, not asked, and the agent records an owner-decision block and moves on. The Stop hook keeps the session working while ready or review tasks remain, with a no-progress guard.
- Scope-based install: only the agents and skills that match the project's detected stack are copied (`templates/catalog.json`, `--tags`, `--all-agents`). project-onboard writes project-specific agents for whatever is missing.
- project-onboard runs end to end without waiting: it infers and records assumptions as decisions instead of asking.
- `migrate-import` adopts an existing plan (tasks, findings, decisions) and relaxes dependencies of done tasks on unfinished ones, with a report. `import-markdown-tasks.py` converts markdown task folders.
- Many projects on one machine: dashboards bind their port exclusively (Windows let two share 8765), fall back to the next free port, and expose `/api/identity` so the project list shows each project's real URL. Deleted or temporary projects are hidden; tests no longer write to the real registry.
- doctor checks autonomous settings; shell guard denies instead of asking in autonomous mode.

## 0.3.0

- Works with any agent: `AGENTS.md` shared contract (Codex, Cursor, Copilot, Gemini and others). `agents.py` reports non-Claude sessions to the dashboard.
- Never stop halfway: `block` requires a kind; dependency blocks need an existing fix task. New execution, plan, hygiene and runtimes protocols.
- Short instructions: `AGENTS.md` and `.claude/CLAUDE.md` are link indexes; agents load one protocol at a time.
- Plan health: stale work, review backlog (enforced on claim), critical path, bottlenecks and duplicates via `answer.py health|search|critical`.
- Duplicate-task guard on import. Task timestamps for timelines. Events archived to keep the plan small. No-op transactions no longer rewrite the plan.
- `doctor` checks instruction size and drift, portability, permissions, hooks, agent tool hygiene and root clutter.
- Bash hygiene guard hook; session-start brief with health and next tasks; scratch area with expiry; commit size warning.
- Multi-project registry (`~/.forgeloop/projects.json`, `forgeloop.cmd projects`).
- New dashboard (light/dark, kanban board, Gantt timeline, dependency graph, live agents per runtime) and new logo.
- Stack-specific agents moved to `.forgeloop/library/agents` for on-demand install.

## 0.2.0

- Moved ForgeLoop internals to `.forgeloop/`; retained minimal native Claude integration in `.claude/`.
- Added single `forgeloop.cmd` launcher and cross-platform Python dispatcher.
- Added metadata-only SQLite agent/session telemetry with SSE dashboard notifications.
- Replaced manual plan file locks with SQLite-serialized JSON writes.
- Added conflict-aware clean install and explicit v0.1.0 migration with archival.
- Preserved the original planning, testing, findings, Git, backup and maintenance flows.
- Added lifecycle, SSE, install and migration regression tests.

## 0.1.0 — initial reusable harness
- Stack discovery, onboarding, dependency planning and collision-safe existing-project installation.
- JSON project state, scoped task claims, model quotas, blockers, test evidence, findings, review gates, commits and backups.
- Localhost dashboard with settings and priority editing; compact agent CLI.
- Specialist agents, low-token visual review, optional Playwright checks, toolchain provisioning and build guidance.
- Stray-file maintenance, log retention, reversible migration, starter CI and contribution workflow.

This records changes to ForgeLoop itself. Each adopted project has its own live event-based changelog in the dashboard and `answer.py changelog`.
