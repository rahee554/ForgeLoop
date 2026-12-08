---
name: project-maintenance
description: "Inspect logs, clean generated artifacts and detect stray empty files safely."
---

Run maintenance.py to evaluate retention policy. Default stray report, explicit opt-in delete. Review candidate names; preserve legitimate empty markers, Gittracked/ignored files, active tasks, snapshots, symlinks. Use clean-stray.py for explicit check. Never clean unrelated artifacts or production data. Inspect recent failure logs selectively, avoid secret exposure. Verify that only intended files were deleted. No detached process installed.
