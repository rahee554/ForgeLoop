# Changelog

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
