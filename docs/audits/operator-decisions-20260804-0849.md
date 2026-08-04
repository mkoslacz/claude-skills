# Operator decisions — two findings whose recommendations had already shipped

*claude-skills v5.9.0*

`docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837.md` proposed both rows
below in its `### Triage` section and, as `impl-guide/SKILL.md:75-81` requires, wrote neither. The
operator confirmed exactly these two, in this conversation, and no others.

Both share one shape, and it is the shape `outcome-review/SKILL.md` documents as **class C — a defect
of the finding rather than of the implementation**: everything each asked for already exists, and the
artifact each criticises is a committed lifecycle report the immutability guard forbids repairing. A
card written for either could only assert that some *later* artifact says what an unchangeable one
omitted. The worked example the class carries, `IMPL-14`, is a guide admitting outright that "the card
exists so the ref can be closed rather than staying open forever"; writing these cards would reproduce
that defect twice.

`…-2026.md#IV-01` is the second proposal of the same rejection. The 2140 Guide B proposed it first and
it went unconfirmed, so it correctly stayed open and kept being reported — the mechanism working, not
an oversight.

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when |
|---|---|---|---|---|
| `docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140-verify-report-20260804-0030.md#IV-04` | rejected | Mateusz Koślacz | The recommendation is a reporting habit for future rounds — give the integration workstream its own `Reasoning tier applied` row — not a change to any artifact. The report it names is committed and immutable, so the missing row can never be added to it, and a card could only assert that some later report carries one. The habit is adopted rather than carded: `…-0837.md#IMPL-9`'s DoD already requires that row for the next round, citing this finding as the reason. | An implementation report again omits a workstream's tier **and** the omission hides a tier that actually resolved off-table, so the gap conceals a resolution rather than a formatting slip. |
| `docs/impl-guides/operator-findings-20260803-1724-impl-guide-20260803-1741-verify-report-20260803-2026.md#IV-01` | rejected | Mateusz Koślacz | Everything it asked for shipped in `215988a` — the same commit that emitted the finding — as `CLAUDE.md`'s standing rule to record a probe result as a set difference rather than a raw failure total, carrying its own 37→33 reconciliation. The report it criticises, `…-impl-report-20260803-2009.md:80`, is an immutable committed artifact, so the recorded `37` can never become `33`. Proposed once already by the 2140 Guide B and left unconfirmed, which is why it stayed open until now. | A probe result is recorded again as a raw failure total against a tree carrying known red tests, so the standing rule is measurably not being followed. |

## Handoff
- Source: `docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837.md`
- Scope: `docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140-verify-report-20260804-0030.md#IV-04`, `docs/impl-guides/operator-findings-20260803-1724-impl-guide-20260803-1741-verify-report-20260803-2026.md#IV-01`
- State: `decided`
- Evidence: `operator-confirmed in this conversation on 2026-08-04; both refs measured unplanned by finding_guard.py open before the rows were written, so the no-override rule does not apply; measured open count 10 before, 8 after`
- Next: `/start-impl docs/impl-guides/operator-findings-20260804-0832-impl-guide-20260804-0837.md`
