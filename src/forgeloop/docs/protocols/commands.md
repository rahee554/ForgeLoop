# Minimal command index
Prefer the MCP tools (server `forgeloop`, registered in .mcp.json): plan_goal, split_task, estimate, critical_path, forecast, prioritize, merge_duplicates, rephase, assign, review_backlog, triage_findings, resolve_blockers, recover_stale, doctor_fix, health, risks, bottlenecks, velocity, drift, report, search, research_note, runner, ask, answer, task_start, task_finish, learn_add/list/summary/distill. Fall back to `fl.py` below if MCP is unavailable.
All commands from repository root; `FL=python .forgeloop/fl.py`, `P=FL project`, `Q=FL quality` (notation, not shell variables: type them out). `FL help` lists every command.

| Operation | Arguments |
|---|---|
| inspect | P status / ready / scan / list / show ID / validate |
| onboard | P onboard profile.json |
| add DAG | P import tasks.json (array, atomic validation) |
| priority | P priority ID 0..100 |
| take work | P claim ID AGENT (returns lease) |
| backup | Q snapshot ID path1 path2 |
| testing | Q register test.json; Q run TEST_ID; Q status |
| submit | P submit ID LEASE "evidence and test IDs" |
| review | P review ID REVIEWER pass/fail "evidence" |
| finish | P complete ID |
| blockers | P block ID LEASE "reason"; P import fixes.json; P attach-dep ID FIX; P unblock ID "resolution" |
| release | P release ID LEASE "reason" |
| recovery | P recover ID "verified agent stopped" (coordinator only); P reopen ID "failed review" |
| commit | Q commit ID[,ID] "type: meaningful message" |
| lessons | FL learn add "text" --category workflow/owner-style/project/structure/errors/testing/performance/tooling [--tags a,b --kind worked/failed/convention --task ID]; FL learn list [--category C --tags a,b]; FL learn summary; FL learn distill [--category C]; FL learn prune [--apply]; confirm/refute/delete ID |
| maintenance | FL maintenance; Q clean-logs [--apply]; Q cleanup-backups |
| cleaner | FL clean-stray [--delete] |
| owner questions | P ask "Q?" --option A --option B [--option C --option D] --recommend 0 (2-4 options; dashboard adds "Other") --task ID --context "..."; P answer Q-0001 --choice 1 --text "..." (dashboard: Owner decisions); P withdraw Q-0001 "reason"; P decision "text" [--task ID] [--by owner] |
| autonomy | FL autonomy request / grant NAME... [--all] / revoke NAME / status; then FL configure --mode autonomous --apply |
| runner | FL runner start [--runtime claude/codex] [--focus ID,ID] / stop / status (autonomous mode only; also on the dashboard) |
| update | FL update check [--force] (writes runtime/update.json with the changelog) / adapt (print the update-adapter instruction, write adapt-request.json) / apply [--to VERSION] [--dry-run] / apply --mode global (0.5 project) / adopt / status / auto off\|install\|patch / rollback (automatic engine updates: install.md) |
| engine | FL version / FL vendor (copy the engine into .forgeloop/engine for CI); machine install: `forgeloop.cmd setup` in the ForgeLoop repo |
| reshape plan | P split ID parts.json; P merge KEEP DROP; P rephase ID PHASE; P assign ID haiku/sonnet/opus; P priorities map.json |
| supersede (replace a task, even a claimed one) | P supersede OLD NEW --reason "why"; releases OLD's lease, moves its dependents to NEW; a late submit from OLD's lease is refused |
| follow-up (non-blocking review note) | P followup ID "note" creates a planned task ID-F1 that inherits the files |
| test lock and background runs | Q run ID --background starts detached; one test run at a time across agents (`Q status` shows `running_test`); Q stop ends only the run ForgeLoop recorded |
| MCP | FL mcp (stdio server; registered by install/update) |
| config | FL configure --mode standard --total 8 --haiku 4 --sonnet 3 --opus 1 --apply |

Input examples: `.forgeloop/docs/templates/*.json`. State updates are atomic. `ready` is not a reservation: claim handles races. Preserve lease privately. Inspect exact status before changes. A task may be done but not committed; do not release its backups until verified commit. Never manually remove stale locks until PID verified stopped. Tests run executable argv without shell; select trusted local commands only. Log output may contain secrets; redact at source and never upload logs.

Compact answers: `FL answer next`, `task ID`, `blockers`, `testing [ID]`, `policy`, `tree --limit 30`, `summary`.
Environment: `FL environment` (detect), then `--apply --authorized` after approval. Optional browser assertions: `FL browser spec.json` in the Playwright-enabled interpreter. See environment-setup, fast-browser-testing, build-optimization skills.

Migration: `FL migrate audit --save`; approved archive: `FL migrate archive manifest.json --approved`; restore: `FL migrate restore ID --approved`. Manifest contains exact paths, SHA256 and reasons. Only explicit docs/agent/skill/hook/command/rule files, no source files or protected root configs.

Changelog discipline: every release lists, under its `## X.Y.Z` heading, the user-visible changes that projects must act on (docs, settings, agents) as bullets. `update check` copies the sections between the pinned and the latest version into `runtime/update.json`, and the `update-adapter` agent (`update adapt`, also written by `update auto-run` after a patch or minor re-pin) applies only what those bullets require and records each change in `.forgeloop/runtime/update/adaptation-report.md`.
