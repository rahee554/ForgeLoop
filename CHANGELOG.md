# Changelog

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
