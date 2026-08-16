# Goal — close latest-changes Review Cycle findings through independent outcome measurement

**Toolkit version:** 8.1.1
**Generated:** 2026-08-16 13:14 +0200
**Goal doc:** `docs/impl-guides/latest-changes-review-20260816-0922-impl-guide-20260816-1314-goal.md`
**First guide:** `docs/impl-guides/latest-changes-review-20260816-0922-impl-guide-20260816-1314.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260816-1314.md`
**Severity floor:** low
**Start profile:** default
**Review Cycle pipeline:** delivery
**Resume artifact:** none — the predecessor package has no implementation or verification evidence
**Source reports:** `docs/audits/latest-changes-review-20260816-0922.md`
**Migration predecessor:** `docs/impl-guides/latest-changes-review-20260816-0922-impl-guide-20260816-1155.md`, `docs/impl-guides/latest-changes-review-20260816-0922-impl-guide-20260816-1155-goal.md`, `docs/impl-guides/review-cycle-delivery-20260816-1155.md`
**Migration state:** active successor; predecessor is unattempted and never executable

## Goal

Close exactly `LCR-01` through `LCR-11` with one canonical five-field Goal package, independent
verification, and outcome measurement, without adopting the repository-wide historical backlog.

## Business acceptance criteria

| ID | Criterion (observable) | How to verify |
|---|---|---|
| BC-1 | Full re-audit cannot admit forged snapshot deltas or omitted same-subject recurrence lineage. | Direct adversarial oracle tests pass and a fresh verification report covers IMPL-01. |
| BC-2 | Runtime profile, guide metadata, Goal identity, and every full replan preserve one deterministic contract. | Focused runtime, Goal, and Review Cycle contract tests pass, including second-generation resume. |
| BC-3 | Execution-evidence, routing-language, and context-delta measurements are token-safe and auditable. | Targeted contract/fixture tests pass and the payload/context readings agree with their structured baseline. |
| BC-4 | The source report's 11 expected-effect readings are all met. | Fresh `/outcome-review` has no target EFF finding. |

## Legacy package migration

This document explicitly reissues the unattempted 11:55 package. Its target set, floor, profile,
and BC meaning are copied without expansion; the old goal document remains immutable evidence and
is not asserted to be a valid stable Goal package. The successor guide and parent plan above are the
only execution/verification authority. Do not run `/start-impl` or `/impl-verify` against the
predecessor.

## Loop playbook

1. Start only with the First guide above. Record one implementation report, then independently run
   `/impl-verify {First guide} {newer implementation report}` in a fresh no-history context.
2. A dirty current-guide card follows its exact repair path. A target IV/EFF uses a replacement guide
   that copies this Goal doc, First guide, Parent cycle, severity floor, and Start profile byte for
   byte; it never creates another Goal package.
3. After cumulative clean verification and green global gates, independently run
   `/outcome-review docs/audits/latest-changes-review-20260816-0922.md {closing verification report}`.
   Drain any target EFF branch before success.
4. Success requires all four BCs green, every target card independently verified, no target finding
   open at or above `low`, and no target EFF in the latest outcome report. Scope, decision,
   recurrence, version, or unavailable-fresh-context gates are `BLOCKED`, never success.

This Goal document carries no `## Handoff`: it mints no findings and is stable package metadata, not a
lifecycle artifact.
