# impl-verify on-demand templates and checklists

Detail moved out of `impl-verify/SKILL.md` so that skill stays under its byte target. Each section
keeps its rule or template unchanged; read only the section the skill names, when the step or report
section that needs it is reached.

## Layer checklist

Step 2d, for each card:
- Did the changes land in the correct directories/modules (per "Scope of changes" in the card)
- Does the new code respect project patterns documented in CLAUDE.md or AGENTS.md and the files they import (architecture, conventions, module template)
- Are there no abstraction leaks (business logic in controllers, I/O in domain, etc.)

## Endpoint checklist

Step 2e, for a card that adds or changes an endpoint:
- Do the new/changed endpoints exist
- Is the request/response format consistent with the contract
- Is input validation in place
- Are error responses consistent with the rest of the API

## Dashboard

The report's `## Dashboard` section and the completion score that follows it:

```markdown
## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | N |
| ✅ Implemented | N (X%) |
| ⚠️ Partial | N (X%) |
| ❌ Not implemented | N (X%) |
| 🔀 Differently than plan | N |
| 🗑️ No longer needed | N |
| Total DoD points | N |
| DoD points met | N (X%) |
| Tests required | N |
| Tests existing | N (X%) |
| Tests passing | N / N |
| Falsifiability samples recorded | N of N walked cards |
| Branch coverage (changed files) | X% (or N/A) |
| Mutation score (changed files) | X% (or N/A) |
| New findings (holistic audit) | N |

## Completion score: {X}%

Calculate: (implemented * 1.0 + partial * 0.5) / (total - no_longer_needed) * 100
```

## Per-card verification

One section per card the report details (re-measured, regressed, or carrying a new target `IV-nn`):

```markdown
### IMPL-1 — {title} ✅/⚠️/❌/🔀/🗑️

**Status:** {one-sentence description}

**DoD checklist:**
- [x] Criterion 1 — `src/foo.ts:42`
- [ ] Criterion 2 — **MISSING**: description of what's absent
- [x] Criterion 3 — `tests/foo.test.ts`

**Tests:**
- Unit: ✅ 3/3 exist, passing
- Integration: ⚠️ 1/2 — missing test for error path
- E2E: N/A (not required by card)

**Edge cases:**
- ✅ Empty input — handled in `src/foo.ts:55`
- ❌ Concurrent access — not handled

**Architecture:** ✅ Changes in the correct layer

**Notes:** [optional; an inherited-requirement limitation is `partial`, not a note]
```

## Holistic audit

The report's `## Holistic audit` section, one subsection per Step 3 area:

```markdown
### Consistency across cards — ✅/⚠️/❌
[findings...]

### Regressions — ✅/⚠️/❌
[test results, build status]

### Missed aspects — ✅/⚠️/❌
[findings from source reports that were not addressed]

### Implementation cleanliness — ✅/⚠️/❌
[debug code, TODOs, documentation]

### Quality metrics — ✅/⚠️/❌
[coverage and mutation results, comparison with impl-report baseline if available]

### Security & performance of new code — ✅/⚠️/❌
[findings...]
```

## Suggested updates

The report's sub-sections after `## Suggested CLAUDE.md Updates`' own line, then its memory section:

```markdown
### Pattern Clarifications
[For each ambiguity in CLAUDE.md:]
- {Section}: {What to clarify — reference specific IMPL-N cards}

### New Patterns to Document
[For patterns introduced by start-impl:]
- {Pattern}: {Where it lives, when to use it}

[Omit if none.]

## Suggested Memory Updates
[Use the template; record implementation preferences or anti-patterns only.]

[Omit if none.]
```
