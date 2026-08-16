# Goal — close latest-changes Review Cycle findings through independent outcome measurement

**Generated:** 2026-08-16 11:55 +0200
**Source report:** `docs/audits/latest-changes-review-20260816-0922.md`
**First guide:** `docs/impl-guides/latest-changes-review-20260816-0922-impl-guide-20260816-1155.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260816-1155.md`
**Severity floor:** low
**Start profile:** default
**Base commit:** `c145b3ec9f17bfb739e5b2b90824d17d18b50935`

## Acceptance criteria

| # | Criterion | Evidence at closure |
|---|---|---|
| BC-1 | Full re-audit cannot admit forged snapshot deltas or omitted same-subject recurrence lineage. | Direct adversarial oracle tests pass and a fresh verification report covers IMPL-01. |
| BC-2 | Runtime profile, guide metadata, Goal identity, and every full replan preserve one deterministic contract. | Focused runtime, Goal, and Review Cycle contract tests pass, including second-generation resume. |
| BC-3 | Execution-evidence, routing-language, and context-delta measurements are token-safe and auditable. | Targeted contract/fixture tests pass and the payload/context readings agree with their structured baseline. |
| BC-4 | The source report's 11 expected-effect readings are all met. | Fresh `/outcome-review` has no target EFF finding. |

## Direct driver condition

Operate only on the target set `docs/audits/latest-changes-review-20260816-0922.md#{LCR-01..LCR-11}`
at severity floor `low`. Start with the first guide above and preserve this exact Goal identity,
first-guide path, parent-cycle path, severity floor, and start profile on every replan. Run an
implementation attempt, commit its in-scope code/tests, write and commit one implementation report,
then obtain `/impl-verify` in a genuinely fresh no-history context with only the exact guide and
newer report. A dirty target report creates a replacement guide from that exact report; do not repair
on the prior guide. Once verification is cumulatively clean, obtain `/outcome-review` in another
fresh no-history context using the source report and closing verification report. An EFF re-enters
through its exact effect source and a replacement guide. Do not silently adopt external findings;
stop on a scope, decision, recurrence, version, or unavailable-fresh-context gate. Success requires
every target card independently verified, BC-1 through BC-4 green, no target finding open at or above
`low`, and the latest outcome report without target EFF.

This Goal document carries no `## Handoff`: it mints no findings and is stable package metadata, not a
lifecycle artifact.
