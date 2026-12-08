---
name: project-run
description: "Execute a validated plan autonomously, resume from task state, and dispatch safe parallel work."
---

Read runtime policy and commands.md. Run status, ready. Before claiming a high/critical, >5-file or new-dependency task, run `/project-ponytail` on it and apply the verdict. At claim, load `fl.py learn list --tags <task tags> --limit 5` into the worker brief; after each task, failure or review, record one lesson with `fl.py learn add --category ...` (see protocols/skills.md). Assign only disjoint ready tasks with explicit contracts and model tiers. Record actual agent IDs separately from claims; reserve slots for blockers and review, respect quota and depth even for nested agents. Parallelize across independent files, not maximum agents blindly. Worker claims, snapshots, implements, tests, submits. Run independent reviewer(s), record verdicts, complete only after gates. Prioritize user priorities and critical path. On failure reopen, fix and re-test up to retry policy; create blocker fix and attach dependency when needed. Continue ready independent work. If no runnable tasks, inspect blocked/review tasks and resolve or surface concrete blocker. Commit coherent batches using fl.py quality. Final integration tests, security, docs and Git verification; report untested items. No idle polling loops in Claude; use dashboard for progress. Do not repeatedly read full plans.

Never stop halfway: missing work becomes a task you delegate or do, then resume; block only with a recorded kind (see .forgeloop/docs/protocols/execution.md). Start each loop with `fl.py answer health`.

Autonomous mode (`environment.json` mode `autonomous`): never ask the owner. A refused or owner-only action becomes an `owner-decision` block and you continue. Stop only when every task is done, cancelled or blocked on the owner, then give one final report. See `.forgeloop/docs/protocols/autonomy.md`.
