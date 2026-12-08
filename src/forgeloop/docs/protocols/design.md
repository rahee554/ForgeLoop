# Design: architecture docs and the ponytail pass

Read when onboarding, planning, or before a large task.

- **Order at onboarding:** profile -> `/project-architect` (docs + ADRs) -> draft plan -> `/project-ponytail` on the draft -> import -> validate. No code before the docs and the critiqued plan exist.
- **Docs are evidence-based.** Every component, path and version in `docs/ARCHITECTURE.md`, `docs/STRUCTURE.md` and `docs/BEST-PRACTICES.md` comes from the code, manifests or a cited source. Unbuilt parts say `(planned)`.
- **Research** uses primary sources (official docs, release notes, advisories) for the locked version, with URL and date. Third-party skills follow `project-research`.
- **ADRs** are numbered, append-only; a change supersedes the old ADR. Each is recorded with `fl.py project decision`.
- **Ponytail verdicts:** keep / simplify / merge / drop / defer, one reason each, applied only through `fl.py project`. Cost notes cover complexity, memory, CPU, I/O and bundle size; unmeasured numbers say `unmeasured`.
- **Triggers in project-run:** risk high or critical, more than ~5 files, a new dependency, service, cache or queue.
- **Never** trade away acceptance, security, accessibility, error handling or tests for speed or size.
