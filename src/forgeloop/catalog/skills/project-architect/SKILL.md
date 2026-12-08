---
name: project-architect
description: "Analyze the code or goal, research current best practices, write ARCHITECTURE, STRUCTURE, ADRs and BEST-PRACTICES docs, then turn gaps into plan tasks."
---
Run with the `architect` agent (Opus). Rules: `.forgeloop/docs/protocols/design.md`.

1. **Evidence.** `fl.py project scan`, `fl.py answer tree --limit 40`, manifests, lockfiles, entry points, CI. For a new project, read the profile goal and scope. Note exact language, framework and tool versions.
2. **Research.** For each core technology search the web for the current official docs, release notes and security advisories for the *locked* version (not just latest). Prefer primary sources. Keep 1 line + URL + date per finding; max 10 sources.
3. **Write user docs** (create or update in place; never invent code that does not exist, mark planned parts `(planned)`):
   - `docs/ARCHITECTURE.md`: purpose, components table (name, responsibility, path), one mermaid `flowchart` for data flow, one `sequenceDiagram` for the main request, external dependencies, trust boundaries.
   - `docs/STRUCTURE.md`: target file tree; one reason per folder; mark moves `current -> target`.
   - `docs/DECISIONS/ADR-NNN-slug.md`: one per significant choice (stack, storage, boundaries, deployment). Sections: Status, Context, Decision, Alternatives (with why rejected), Consequences. Never rewrite an accepted ADR: supersede it.
   - `docs/BEST-PRACTICES.md`: stack-specific rules, each with the version it applies to and a source URL; group as Must / Should / Avoid; include build, test, security and performance rules.
4. **Gaps to plan.** Diff current code against the target docs. Each gap becomes a task (why, acceptance, files, model, risk) in a JSON array; run `/project-ponytail` on it, then `fl.py project import gaps.json` and `fl.py project validate`. Record each ADR with `fl.py project decision "ADR-NNN: ..."`.
5. Keep each doc short (under ~150 lines); link instead of repeating. Re-run after large changes; update only affected sections.
