# Developing ForgeLoop

This repo is the ForgeLoop **engine**, not a project template. Engine code: `src/forgeloop/` ([layout](docs/STRUCTURE.md)).

## Always
1. Start with `python .forgeloop/fl.py answer summary`. The plan is local and ignored. If `.forgeloop/` is missing, run `forgeloop.cmd install . --apply`.
2. Change the plan only through `fl.py project`. Never open or edit any `plan.json`.
3. Run tests: `python -m unittest discover -s tests`. For frontend changes, also run `node --check` on the changed JS.
4. Release rule: every change batch bumps the patch version (0.6.x) in `src/forgeloop/VERSION`, `pyproject.toml` and `CHANGELOG.md`.
5. Before committing:
   - run `forgeloop.cmd clean-stray --delete`;
   - `git add` explicit paths, never `-A`;
   - never push without the owner.
6. Never touch real user projects. Test in temp folders with `FORGELOOP_HOME` set to a temp dir.

## Commands
| Need | Run |
|---|---|
| engine from source | `forgeloop.cmd <cmd>` (sh: `./forgeloop`) = `python -m forgeloop` with `src` on the path |
| install engine globally | `forgeloop.cmd setup` |
| add ForgeLoop to a project | `forgeloop.cmd install DIR [--apply] [--vendored]` |
| everything else | `forgeloop.cmd help`; the protocols are in [commands.md](src/forgeloop/docs/protocols/commands.md) |

Project protocols for agents using ForgeLoop: `src/forgeloop/docs/protocols/`. Roles for this repo: `.claude/agents/`.
