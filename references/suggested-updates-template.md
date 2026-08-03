# Suggested Updates Template

Shared reference for report sections that route findings to CLAUDE.md and memory. Used by review and verification skills in their report format.

## Suggested CLAUDE.md Updates

**These updates are applied directly to CLAUDE.md by the skill's POST-REPORT phase.** The section in the report serves as a record of what was changed. Include these sub-sections when the audit produces relevant findings. Each skill adds its own domain-specific sub-sections alongside these shared ones. Omit the entire section if no updates are needed.

### Known Issues Updates (shared)

Close the loop on Known Issues & Tech Debt:
- **RESOLVED:** findings independently verified at an exact commit → remove from Known Issues
- **ADD:** medium+ severity findings that won't be fixed immediately → add to Known Issues with severity (high/med/low)
- **Also check** existing Known Issues only against linked verification evidence

### Project Intelligence Additions (shared)

Non-obvious project decisions discovered during analysis. Route to the appropriate PI sub-category (Gotchas, Things That Look Wrong But Aren't, Tool & Workflow Notes, etc.).

**Before suggesting a new PI entry:** check existing PI entries in CLAUDE.md — suggest updating or merging rather than adding if a related entry already exists.

### Tool & Workflow References (shared)

External systems, boards, docs, dashboards referenced in code or comments. Goes to Project Intelligence > Tool & Workflow Notes. Check existing entries first — don't duplicate.

---

## Suggested Memory Updates

Include this section when the audit reveals something about the **USER**, not the project. Omit entirely if nothing personal/feedback-worthy was discovered.

**Scope:** Only `user` or `feedback` memory types per `references/memory-schema.md`.

**Include both directions:**
- What works well (validated approaches, confirmed preferences)
- What to avoid (anti-patterns — approaches that failed, techniques rejected, paths that wasted time)

**Examples of valid memory suggestions:**
- "User deprioritizes test coverage findings" (feedback)
- "User prefers fixing security issues first" (feedback)
- "Approach X was tried and rejected because Y" (feedback — anti-pattern)
- "User is a senior dev, communicates in Polish" (user)

**NOT memory — route to CLAUDE.md instead:**
- Project decisions, architectural choices, tool references
- Conventions, patterns, coding standards
