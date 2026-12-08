---
name: project-skill-scout
description: "Find the best existing skills, plugins and MCP servers for this stack online, let the roundtable pick, install winners pinned after security review, or build a custom skill."
---
Rules: `.forgeloop/docs/protocols/skills.md`.

1. **Needs.** From the profile, stack tags and plan, list concrete needs (e.g. "Laravel testing", "Rust profiling", "browser checks"). Skip needs an installed skill already covers.
2. **Search the web.** Sources in order: https://github.com/anthropics/skills, curated skill/plugin marketplaces, the official MCP registry and https://github.com/modelcontextprotocol/servers, then vendor repos. Max 3 candidates per need: name, url, last commit date, stars/maintainers, licence, what it runs.
3. **Roundtable.** Post the shortlist to `/project-roundtable` with `research-agent`, `security-reviewer`, `critic-necessity` and one stack specialist. Each scores fit, quality, maintenance, licence and security 0-5 and records with `fl.py project decision`. Highest total wins; any security FAIL disqualifies.
4. **Install** (approval rules of the current mode apply): read every file of the winner; no install scripts, hooks or binaries run without review; pin an exact commit or version; copy into `.claude/skills/<name>/` (MCP: add to `.mcp.json` pinned). Record in `.forgeloop/project/external-skills.json`: name, url, commit/version, date, reason, reviewer.
5. **Build** when nothing scores >= 3 on fit: write `.claude/skills/<name>/SKILL.md` per skill-creator conventions (frontmatter `name` + trigger-rich `description`, one job, imperative steps, under ~60 lines, references in sibling files).
6. **Re-scout** every 30 days through `/project-maintenance`: check pinned items for updates and advisories; upgrade only through steps 3-4.
