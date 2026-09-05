# Card A traded gate time for corpus checking of the staged artifact — measured

Measured by the orchestrator at HEAD `51ef035`, 2026-09-04, after the verification committed.

## The measurement

    python3 -m unittest tests.test_report_content_contract                     -> exit 1, 258 tests, 12 FAILURES
    LIFECYCLE_GATE_SCOPE=staged-artifact python3 -m unittest ...same module... -> exit 0, 192 tests, OK

All twelve failures live in the whole-tree class. Their names are unambiguous corpus sweeps:
`test_the_committed_corpus_is_scoped_at_the_rule_commit` (x2),
`test_every_post_boundary_report_states_its_prompt_context_number`,
`test_every_post_rule_report_names_the_model_its_tier_resolved_to`,
`test_every_post_rule_verification_report_has_one_valid_direct_record`,
`test_each_role_has_a_nonvacuous_clean_post_rule_corpus`,
`test_every_post_rule_confirmation_claim_carries_checkable_evidence`,
`test_pre_rule_reports_are_baseline_not_illegal_rewrite_targets`,
`test_the_reading_finds_no_defective_carrier_on_the_current_tree`,
`test_the_recorded_admission_exception_still_names_a_live_defect`,
`test_the_recorded_exception_still_names_a_live_defect` (x2).

## The causal chain, and it is structural rather than a slip

1. `IMPL-15` (Card A) split the report reader by declared class: **192 per-artifact tests on the
   staged-role gate, 66 corpus and reader-control tests on the whole-tree gate.**
2. Both of this round's lifecycle artifacts — the implementation report `cbc3dec` and the
   verification report `51ef035` — passed their staged-role gate. That gate ran **192 tests, OK**.
3. The corpus checks that would have caught their defects now run **only** in the whole-tree gate.
4. The integrator runs the whole-tree gate **before** the report exists — mine ran at `575ebff`,
   one commit earlier. So no gate ever read either report against the corpus rules.
5. Twelve corpus-level defects are now in two **immutable** artifacts. The implementation report
   contributed 8; the verification report added 4 more on top.

## What this costs, stated plainly

Before Card A the staged-role gate ran the whole module, so a staged report WAS checked against
corpus-wide rules before it could be committed. Card A bought **261 s -> 123 s** of staged-gate time
by removing exactly that check. The trade is real and nobody named it: not the source finding
(`…-1405#OP-01`), not the specification, not the card, and not the launch brief the orchestrator
wrote for the wave-2 agent.

The source finding's own words were "the staged-role gate keeps every check that reads the staged
blob". The wave-2 agent flagged that this needed interpretation and recorded its reading — a check
whose subject is an index-visible record its own HEAD does not carry, measured at 12 tests. That
reading is defensible in isolation and still produced this hole, because a corpus sweep reads the
staged blob **as a member of the corpus**, which the reading excludes.

## Orchestrator's own share of this

CLAUDE.md and a standing memory note both say a round's own report is a gate input and that
measuring before it exists ships permanent defects. The orchestrator applied that rule to the
staged-role gate — every artifact tonight was staged and gated — and did **not** notice that Card A
had just moved half of the relevant checks out of that gate. The rule was followed and the defect
shipped anyway, because the rule named a gate rather than a set of checks.

## The fix this points to, for the next round to plan properly

The staged-role gate should run the per-artifact class **plus the corpus sweeps restricted to the
staged artifact** — not the per-artifact class alone. That keeps Card A's prize (the cost is
proportional to the artifact, not to the 229-report corpus) while restoring the property Card A
removed (a staged artifact is checked against every rule that applies to it). Both halves are
compatible; the current split simply chose the wrong axis for one class.

Related and already emitted by the verification: `#IV-01` names the symptom and the timing cause
(the integration reading predates the report). This note adds the Card A causal link, which `IV-01`
does not carry.
