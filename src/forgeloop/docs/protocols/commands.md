# Minimal command index
All commands from repository root; `P=python .forgeloop/fl.py project`, `Q=python .forgeloop/fl.py quality` (notation, not shell variables). Use literal command paths on Windows.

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
| maintenance | python .forgeloop/fl.py maintenance; Q clean-logs [--apply]; Q cleanup-backups |
| cleaner | python .forgeloop/fl.py clean-stray [--delete] |
| owner questions | P ask "Q?" --option A --option B [--option C --option D] --recommend 0 (2-4 options; dashboard adds "Other") --task ID --context "..."; P answer Q-0001 --choice 1 --text "..." (dashboard: Owner decisions); P withdraw Q-0001 "reason"; P decision "text" [--task ID] [--by owner] |
| autonomy | python .forgeloop/fl.py autonomy request / grant NAME... [--all] / revoke NAME / status; then configure.py --mode autonomous --apply |
| runner | python .forgeloop/fl.py runner start [--runtime claude/codex] [--focus ID,ID] / stop / status (autonomous mode only; also on the dashboard) |
| update | python .forgeloop/fl.py update check [--force] / apply [--from PATH] [--dry-run] / adopt --from PATH |
| config | python .forgeloop/fl.py configure --mode standard --total 8 --haiku 4 --sonnet 3 --opus 1 --apply |

Use templates under `.forgeloop/templates`. State updates are atomic. `ready` is not a reservation: claim handles races. Preserve lease privately. Inspect exact status before changes. A task may be done but not committed; do not release its backups until verified commit. Never manually remove stale locks until PID verified stopped. Tests run executable argv without shell; select trusted local commands only. Log output may contain secrets; redact at source and never upload logs.

Compact answers: `python .forgeloop/fl.py answer next`, `task ID`, `blockers`, `testing [ID]`, `policy`, `tree --limit 30`, `summary`.
Environment: `python .forgeloop/fl.py environment` (detect), then `--apply --authorized` after approval. Optional browser assertions: `python .forgeloop/fl.py browser spec.json` in the Playwright-enabled interpreter. See environment-setup, fast-browser-testing, build-optimization skills.

Migration: `python .forgeloop/fl.py migrate audit --save`; approved archive: `.../migrate.py archive manifest.json --approved`; restore: `.../migrate.py restore ID --approved`. Manifest contains exact paths, SHA256 and reasons. Only explicit docs/agent/skill/hook/command/rule files, no source files or protected root configs.
