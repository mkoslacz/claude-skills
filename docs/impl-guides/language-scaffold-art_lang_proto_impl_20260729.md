# Implementation Report — repository language and prototype scaffolding

# Lineage

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Guide:** `art_lang_proto_plan_20260729` at
  `sha256:920d83bf3bbda1e54175633a7424046845a6b41ae7f88da00be0f08e0a7627f2`;
  both guide cases remain open pending `/impl-verify`.
- **Source proposal:** `art_lang_proto_proposal_20260729` at
  `sha256:ca04858e5f382bd8712ec141d59c92d8b32bce02c28317560b4966b2c3afd419`.
- **Source ref set:** `repo_claude_skills` / `toolkit` at
  `sha256:0c5c7b8714863b64dd565c25377682c2feb43b8f517ddcd81dadfbf7defef62f`.
  The registered integration carries the guide forward; it was not
  re-registered after earlier guides changed the tree.
- **Graph frontier:** `evt_lp_integration_20260729`
  (`sha256:54c630364ecefdbf3b230995fead95d2ebed0f0314047c84eae1041a78fee627`).
- **Attempts:**
  - `attempt_lp_d_language_policy` — IMPL-7;
    `case_5331e5b9e2f7b87c1dac2f87`; hypothesis
    `hyp_9e4765829c4cee2e`
    (`sha256:9e4765829c4cee2e2d578166e9a15c7b69b601bcf97db302d524f92970f5b720`);
    approach
    `sha256:f7ccda42086aca386acc21d3799c3c6aafc34918c564810a920f2a89dc70394a`.
    **Expected / result refs:** `sha256:6b40d9b8…` →
    `sha256:5ce24dac…`; **work state:** implemented; **integration:**
    `manual_hotfix` with committed evidence.
  - `attempt_lp_e_prototype_scaffold` — IMPL-8;
    `case_5b9e9be425ef575d6ff60255`; hypothesis
    `hyp_d34d534d774896d2`
    (`sha256:d34d534d774896d2f063c7c28543de724791a6e393b3bbe9024a509131407c45`);
    approach
    `sha256:b4882c95e9d8b2f4e64508c065b314e1fd8f3f080128f570bbdc3af7a9c32016`.
    **Expected / result refs:** `sha256:6b40d9b8…` →
    `sha256:5ce24dac…`; **work state:** implemented; **integration:**
    workstream commit `d6f796ec…` cherry-picked as `80817ede…`.
- **Integration:** `evt_lp_integration_20260729`; operation `manual_hotfix`;
  `sha256:6b40d9b8…` → `sha256:5ce24dac…`; bound the exact two-case union.
  **Integration proof:** `run_lang_proto_integration_20260729` /
  `art_lang_proto_integration_20260729` at
  `sha256:711c12973c0863c268166d2834e37d55b40567c8834fdfbdaaba3cec0980ca96`.
- **Movement records:** none. The direct D completion occurred inside the
  registered attempt and integration workflow, so it is recorded as a manual
  integration operation rather than out-of-pipeline code movement.
- **Evidence/release boundary:** unverified; local branch only, not pushed and
  not deployed.

## Semantic retrieval

- **Semantic summary:** Repository-facing material now has one English default
  with a product-language exemption and a migration boundary, guarded across
  every current repository-writing/auditing skill. `design-prototype` now
  discovers whether to build, scaffold, or complete by inspecting the disk and
  adds only missing contract pieces. 707 tests and 78.6% branch coverage pass,
  but neither capability has been verified or deployed.
- **Delivery state:** implemented, not verified or deployed.
- **Provenance:** guide
  `docs/impl-guides/language-scaffold-plan-art_lang_proto_plan_20260729.md`;
  source
  `docs/impl-guides/repo-language-scaffold-art_lang_proto_proposal_20260729.md`;
  changes `80817ed..1f1ac13`; verification commands and outcomes below.
- **Live/deployment boundary:** local `codex/impl-guides-20260729` only; not
  pushed or deployed.
- **Retrieval terms:** repository language policy; product-language exemption;
  prototype scaffold; complete in place; contract-gap inventory; no regenerate.

## Summary

- **Source guide:** `docs/impl-guides/language-scaffold-plan-art_lang_proto_plan_20260729.md`
- **Source report:** `docs/impl-guides/repo-language-scaffold-art_lang_proto_proposal_20260729.md`
- **Toolkit version:** 1.28.0 (`v1.28.0`)
- **Baseline tests:** 701 passing
- **Final tests:** 707 passing (+6), no failures
- **Branch coverage:** 78.6% total, threshold 73%
- **Mutation score:** N/A — quality tier 2; both new scoped prose pins were
  mutated and failed before restoration.
- **Total cards:** 2 | ✅ 2 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none

## Results

| IMPL | Title | Status | Fix level | Files changed | New tests | Notes |
|------|-------|--------|-----------|---------------|-----------|-------|
| IMPL-7 | One repository-language policy | ✅ | shared mechanism | `references/repo-language-policy.md`, `references/review-areas.md`, 17 applicable skill files | 4 | Six ambiguous cases; 17/18 citation coverage derived from `*/SKILL.md`; `brain-memory` is the explicit vault-only exception |
| IMPL-8 | Scaffold and complete existing prototypes | ✅ | skill contract | `design-prototype/SKILL.md` | 2 | Disk-derived `build` / `scaffold` / `complete`; 29,155 B under 88,000 B |

**Files changed by the release but claimed by no single card:** `CHANGELOG.md`
and `version.txt` (mandatory 1.28.0 release context).

## Architectural changes

- The language distinction is semantic, not heuristic: who reads the string
  and what it does decides whether it is engineering English or product
  language. A comment explaining a Polish user string is English; a fixture
  asserting that string is exempt.
- Citation coverage is derived from the filesystem and permits only the
  separately asserted `brain-memory` vault exception, avoiding a new stale
  hand-maintained list of skill names.
- Prototype entry is a state classifier. Scaffold adopts an existing project's
  conventions without modifying it outside the dedicated prototype directory;
  complete inventories missing contract pieces instead of using phases as a
  license to recreate what already exists.

## Quality gates

| Gate | Command form | Result |
|------|--------------|--------|
| Unit suite | `python3 -m unittest discover -s tests -t .` | 707 passing |
| Style | `python3 -m ruff check . --cache-dir /tmp/claude-skills-ruff-cache` | clean |
| Types | `python3 -m mypy --cache-dir /tmp/claude-skills-mypy-cache` | clean, 14 source files |
| Coverage | redirected `COVERAGE_FILE=/tmp/claude-skills-coverage` run and report | 78.6%, threshold 73% |
| Graph | `python3 references/lineage-v4.py lint --root .` | complete; historical unadmitted rows remain warnings |

## Deviations from plan

- IMPL-7's Scope listed nine skills while the execution plan called the set
  eleven and the DoD required it to be derived. The source-derived result is
  17: every `*/SKILL.md` except the explicitly vault-only `brain-memory`.
  This expanded the card's concrete file set rather than leaving repository
  report writers or auditors ungoverned.
- The guide requires a new exact-string unit test but lists no test file and
  says `tests/test_shared_reference_integrity.py` passes unchanged. A focused
  new policy test was added; the existing shared-reference test remains
  untouched.
- `design-prototype` is a language-policy writer but is owned by IMPL-8. Its
  citation was added in E, preserving exclusive file ownership while satisfying
  the derived set.
- The D workstream recovery supplied no patch, so the orchestrator completed
  that registered card directly and recorded the integration as `manual_hotfix`
  with exact commits rather than pretending it was a cherry-pick.

## Failed / skipped cards

None.

## Findings

| # | Type | Severity | Location | Problem | Recommendation |
|---|------|----------|----------|---------|----------------|
| 1 | Contract defect | medium | `references/lineage-v4.md` Case-scoped attempts | The contract defines inputs for hypothesis, root-cause and evidence digests but not `approach_digest`. Two planning runs independently used an approach-object convention, so a future capability planner can produce an incomparable value without a refusal. | Define and pin the canonical `approach_digest` input beside the other digest formulas. |
| 2 | Plan consistency defect | medium | `docs/impl-guides/language-scaffold-plan-art_lang_proto_plan_20260729.md` IMPL-7 Scope and Execution plan | IMPL-7 lists nine cited skills, calls the same set eleven in the execution plan, and simultaneously requires a set derived from repository-writing/auditing duties. The actual derived set is 17, so an implementer cannot satisfy all three statements without expanding the immutable scope. | Make planning derive and print the complete skill set before sealing the guide, including explicit exclusions and cross-card ownership collisions. |
| 3 | Plan consistency defect | low | `docs/impl-guides/language-scaffold-plan-art_lang_proto_plan_20260729.md` IMPL-7 Scope and Test scenarios | The card requires a new scoped unit pin yet declares no test file, while also requiring the existing shared-reference integrity test to pass unchanged. The implementation necessarily adds an unowned test file, weakening exclusive-file planning. | Require each card that mandates a new test to name its test owner or explicitly authorize a new focused test file. |

## Follow-up

- Run `/impl-verify` separately for this guide against `sha256:5ce24dac…`;
  it alone may record `verified_delivered` for the two capability cases.
- Route these three process findings through the registered report's own
  `ingest-findings --artifact-file` event; do not modify this immutable report.
