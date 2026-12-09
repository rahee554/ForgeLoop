# ForgeLoop setup guide

Exact commands, each with its expected result in one line. `FL` means `python .forgeloop/fl.py` (run inside a project). Commands use `forgeloop` (the shim in `~/.forgeloop/bin`); if it is not on PATH, use `python ~/.forgeloop/bin/forgeloop.py` instead, or `forgeloop.cmd` / `./forgeloop` from the ForgeLoop repo.

## A. Global setup (once per machine)

Prerequisites: Python 3.10+ (`python --version` prints `Python 3.1x`), Git (`git --version`). Nothing else: no pip, npm or Docker. Claude Code (`claude --version`) and Codex are optional runtimes.

| Step | Windows | Linux / macOS | Expected |
|---|---|---|---|
| 1. Clone | `git clone <repo-url> forgeloop` then `cd forgeloop` | same | a `forgeloop` folder with `src/forgeloop/` |
| 2. Install the engine | `forgeloop.cmd setup --path` | `./forgeloop setup --path` | JSON with `"version"`, `"installed": [...]` and `"path": "Added to your user PATH..."` |
| 3. New terminal, verify | `forgeloop version` | `forgeloop version` | JSON with `"engine": "<version>"` |

- Without `--path`, setup prints how to add `~/.forgeloop/bin` to PATH (`"on_path": false`). On Windows `--path` edits only your user-level PATH (registry), never the machine PATH. On Linux/macOS it prints `export PATH="$HOME/.forgeloop/bin:$PATH"` for your shell profile.
- Global files: `~/.forgeloop/engines/<version>/forgeloop` (the engine, versions side by side), `engines/current.txt`, `bin/` (shims), `projects.json` (the hub registry). Set `FORGELOOP_HOME` to use another folder (tests do).
- **Update the engine:** `git pull` in the ForgeLoop repo, then `forgeloop setup` again: `"installed"` lists the new version next to the old one; `current.txt` points to it.
- **Remove an engine:** delete `~/.forgeloop/engines/<version>/`. Projects pinned to it then fall back to the newest installed engine of the same major version, or print the fix (section D).
- **Remove everything:** delete `~/.forgeloop/` (and the PATH entry). Projects keep their `.forgeloop/` data.

## B. Add ForgeLoop to a project

| Step | Command | Expected |
|---|---|---|
| 1. Preview | `forgeloop install /path/to/project` | JSON with `"apply": false`, `"conflicts": []` |
| 2. Apply | `forgeloop install /path/to/project --apply` | `Installed ForgeLoop <version>` and `MCP server: added in .mcp.json` |
| 2b. CI / cloud (no global engine) | `forgeloop install /path/to/project --apply --vendored` | `.forgeloop/engine/forgeloop/cli.py` exists |
| 3. Verify | `cd /path/to/project` then `FL doctor` | `"ok": true`; each problem prints a `fix` command |
| 4. Version | `FL version` | `"pinned"` equals `"engine"` |
| 5. Onboard | open your agent in the project: "Read AGENTS.md and run the project-onboard workflow" | `FL answer summary` shows `"onboarded": true` afterwards |
| 6. Dashboard | `FL dashboard` | `ForgeLoop hub: http://127.0.0.1:8765/p/<key>/` and the browser opens |
| 7. MCP check | `FL mcp` is the server; the dashboard **Status** page shows "Answers initialize: Yes"; or `claude mcp list` | `forgeloop` listed; `.mcp.json` has `mcpServers.forgeloop` |
| 8. Autonomous mode (optional) | `FL autonomy grant --all` then `FL configure --mode autonomous --apply` | `"applied": true`; start a new session |
| 9. Trust the folder (Claude, unattended runs) | run `claude` once in the project and accept the trust dialog | the Status page shows "Workspace trusted: Trusted" |

Existing `AGENTS.md`, `.claude/` or `.mcp.json` entries are never overwritten: AGENTS.md is staged for a merge at `.forgeloop/AGENTS.forgeloop.md`, other servers in `.mcp.json` are kept.

## C. Migrating

| From | Command | Expected |
|---|---|---|
| 0.6 | `forgeloop setup` (in the new repo checkout), then in the project `FL update apply --dry-run`, then `FL update apply` | `"to": "<new version>"`, `"settings_regenerated": true`, `"mcp": "added"` |
| 0.5 (engine code inside `.forgeloop/`) | `FL update apply --mode global --dry-run`, then without `--dry-run` | unedited engine folders removed, edited ones archived under `.forgeloop/archive/legacy-engine-*` |
| 0.1 | `forgeloop install /path --upgrade-v01` (preview first) | legacy files archived, plan and config kept |

A 0.6 project whose pinned engine is gone uses the newest installed engine of the same major version and prints `Run python .forgeloop/fl.py update apply`. The plan, config and your edits are never touched.

### Automatic updates

Once a day (hourly while offline) the session-start hook runs `FL update auto-run` in the background, and the global `forgeloop` command runs `update auto-run --machine` after a command (install only). Code comes only from the `repo` that `setup` recorded in `~/.forgeloop/engines/<version>/source.json` (channel `git`, set when you run setup from a clone), and only from strict `vX.Y.Z` tags: the clone must match the tag commit and `src/forgeloop/VERSION`, else nothing is installed.

| Mode (`FL update auto off\|install\|patch`, default `patch`) | Effect |
|---|---|
| `off` | nothing |
| `install` | new versions are installed side by side; the project keeps its pin |
| `patch` | also re-pins to a newer patch of the project's own `major.minor` through `update apply` (changes stay uncommitted); a new minor or major is installed, `FL update status` shows `needs_consent`, and you run `FL update apply` |

- Never automatic: vendored projects (`.forgeloop/engine/`), the ForgeLoop repo itself (engine run from `src/`), and the `pip-git` / `pypi` channels, which are not installed (not implemented; upgrade with pip). `current.txt` never moves across a minor.
- Opt out: `FL update auto off`, or `"auto_update": false` in `~/.forgeloop/config.json`, or `FORGELOOP_NO_AUTO_UPDATE=1`. `CI` set means off.
- A re-pin waits (`pending_repin` in `FL update status`) while a task lease is live, the runner or a dashboard is running, or `~/.forgeloop/update.lock` is held. State: `.forgeloop/runtime/update.json` and `~/.forgeloop/update-state.json`.
- `FL update rollback` returns to the previous pin and stops automatic updates from choosing the version you left. If `FL doctor` fails right after an automatic re-pin, it rolls back by itself and blocks that version. The previous engine is kept by `setup --prune` for 14 days.
- Offline or unreachable origin: git calls time out after 20 s, the error is recorded (`"offline": true`) and the command that triggered it is never affected.

## D. Troubleshooting

| Symptom | Cause | Fix (then expect) |
|---|---|---|
| `no engine` / `ForgeLoop engine X is not installed` from `fl.py` | the pinned engine is not under `~/.forgeloop/engines/` | in the ForgeLoop repo: `forgeloop setup` (or in the project: `python .forgeloop/fl.py vendor` for CI), then retry: JSON with `"engine"` |
| `ForgeLoop X is not installed; using Y` | pin differs from the installed engine | `FL update apply`: `"to": "Y"` and the warning stops |
| `doctor`: `engine-pin` | project pin differs from the running engine | `FL update apply` |
| `~/.forgeloop/engines` keeps growing | every `setup` adds a version side by side | in the ForgeLoop repo: `forgeloop setup --prune`: JSON `"pruned"` lists removed versions, `"kept"` the pinned/current ones with reasons |
| `forgeloop: command not found` | `~/.forgeloop/bin` not on PATH | `forgeloop setup --path` (Windows) or add the export line (Linux/macOS), open a new terminal; or use `python .forgeloop/fl.py` |
| `Claude Code has not trusted this folder` (runner refuses, Status shows Not trusted) | no trust accepted | run `claude` in the folder once and accept the dialog; `FL runner start` then works |
| a hook fails or `logs/hooks.log` shows `ERROR` | engine missing, or settings point to a moved launcher | `FL doctor`; `FL configure --apply` rewrites the hooks; read **Logs > Hooks** in the dashboard. Hooks never block a session |
| `Dashboard did not start` / port in use | another process holds the port | the hub uses 8765; a project server picks a free port. Set `dashboard.preferred_port` in `.forgeloop/config/environment.json`, or `FL dashboard --port 0 --internal` |
| MCP not connecting (`claude mcp list` shows failed) | `.mcp.json` missing, `python` not on PATH, or the server is not approved | `FL update apply` (registers it), `FL configure --apply` (approves it), `FL mcp` should wait on stdin without errors; Status page shows the probe error |
| `Invalid running lease` / plan write waits | a crashed process holds the plan lock (SQLite releases it on exit) | wait 15 s and retry; check no `python` process is still running `fl.py`; never delete `plan-lock.db` while one is; a stale task is `FL project recover ID "agent stopped"` |
| `doctor` reports `autonomy` | grants missing or settings out of date | `FL autonomy grant --all`, then `FL configure --mode autonomous --apply` |
| `.mcp.json` is invalid JSON | hand edit | fix the JSON (or delete the file), then `FL update apply` |
| plan commands fail with `Dependency cycle` or `Invalid status` | bad input | read the message; fix the input; never edit `plan.json` |

Still stuck: `FL doctor` prints the exact fix for every problem it knows; `FL version` shows engine, path and pin.

## E. Related guides

[FEATURES.md](FEATURES.md) explains every feature per project; [MCP.md](MCP.md) covers MCP registration, verification, all tools and troubleshooting.
