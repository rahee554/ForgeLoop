# Repository structure

```text
src/forgeloop/        the engine package (installed per machine by `setup`; see HARNESS.md)
  cli.py paths.py     `python -m forgeloop <cmd>`; engine and project discovery
  core/ scripts/      plan engine and one script per command
  dashboard/          hub, per-project server, no-build frontend
  integrations/       Claude hooks and permission profiles
  catalog/            agents, skills, and the project AGENTS.md / CLAUDE.md templates
  docs/protocols/     agent procedures, copied into each project
  templates/ launcher/  config and input templates; fl.py and the project shim
tests/                end-to-end tests: `python -m unittest discover -s tests`
docs/                 user docs (this folder)
forgeloop.cmd forgeloop   dev shims: run the engine from src/
AGENTS.md CLAUDE.md .claude/   maintainer setup for developing ForgeLoop
pyproject.toml        package metadata (version mirrors src/forgeloop/VERSION)
```

The layout of an installed project, and how state is stored, is in [HARNESS.md](HARNESS.md). Only `src/forgeloop/` ships; nothing else in this repo is installed into user projects. The repo's own `.forgeloop/` (ForgeLoop managing itself) is local and ignored.
