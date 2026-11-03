# Implementation guide — 16.12.0 second delivery: the verifier reads a card's tier from the execution plan its writers launched under (pragmatic review v48)

**Toolkit version:** 16.11.1
**Source:** `docs/audits/pragmatic-review-report-v48.md`
**Generated:** 2026-11-03 19:33 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/pragmatic-review-report-v48-impl-guide-20261103-1910-goal.md`
**First guide:** `docs/impl-guides/pragmatic-review-report-v48-impl-guide-20261103-1910.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261103-1910.md`
**Acceptance sweep:** none

## Subject history and triage

This guide plans the second delivery of 16.12.0: `docs/audits/pragmatic-review-report-v48.md` (`CR-01`, ⚠️ med.) alone. `docs/audits/operator-decisions-20261103-1540-impl2-range-redelivery-and-v48-admission.md#G-160` admits it into the 16.12.0 release as its own delivery, planned after the first cycle's first round is verified, and delivered and verified before the release step. The first cycle's guide is `docs/impl-guides/operator-findings-20261103-1143-unadmitted-writer-recovery-impl-guide-20261103-1155.md`. This guide shares no card with it. It changes `tools/wave_driver.py` and `tests/test_wave_driver.py`, which that guide's IMPL-11 changed inside `close_round` and `DelegatedAndSiblingCloseTests`; that edit is integrated at the planning base and lies apart from this card's lines.

The package stamp `1910` is the coordinator's run identity, shared with the parent cycle plan the coordinator writes after this guide. This planner wrote both files on 2026-11-03, starting at 19:08 CET.

The severity filter is `low`, so the one finding clears it and becomes one card: IMPL-1 plans `CR-01`.

`python3 references/finding_guard.py open --root .` at the planning base lists 70 refs of 1,691 findings: `CR-01`, the first guide's 13 refs (`not verified` there, while that round's protected verifier was running; `## Open at planning`) and 56 others. None of the 56 is a persisting recurrence of this subject. The nearest neighbour, `docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-04`, concerns `collect`'s ownership boundary for the integration writer, another mechanism.

This guide proposes nothing `rejected`, `discharged` or `landed` and writes no decision row. The decisions it relies on are already committed (`## Triage notes`). No card waits for an operator decision.

Mateusz's standing directions are "nie pytaj tylko działaj" and "Bez efektu produkcyjnego nie ma zmiany". IMPL-1's Definition of Done therefore ends in two production effects. The first is `CR-01`'s own `Read how` at the round's result commit; the card's new test fails against the planning base, so reverting the fix turns a named test red. The second is the reason this delivery exists: `szallasappsource`'s committed guide `docs/impl-guides/operator-findings-20261102-1400-nop-figma-parity-impl-guide-20261102-1400.md` (branch `claude/nop-figma-parity-20261102`), which `launch-verify` refuses today and whose bytes are immutable, read through the delivered reader. The integration owner takes that reading after the final close and before the verifier launches.

Planning base and evidence:
- The planning base is `416bcea2fea4cbb89c0d5b525be0551c6bd5d26d`, which commits the first round's implementation report.
- It differs from the whole-tree baseline's commit `c1bbdb15c7e1eac364a8f78b2f2f896d4c05af54` only under `docs/`: `git diff --name-only c1bbdb15 416bcea2` prints one path, `docs/impl-guides/operator-findings-20261103-1143-unadmitted-writer-recovery-impl-guide-20261103-1155-impl-report-20261103-1800.md`.
- Since v48's review commit `525a2670ec766bc56e2577894a4a3ee3e792eec9`, `tools/wave_driver.py` changed only inside `close_round`, and `tests/test_wave_driver.py` only in its stub and in `DelegatedAndSiblingCloseTests`. `git diff --quiet 525a2670 416bcea2 -- tests/test_protected_runtime_record.py tests/test_protected_codex_flow.py tools/tier_honouring.py tools/protected_codex.py` exits 0. `judgment_tier_fields` and the seven tests v48 names are therefore byte-identical to what the reviewer measured.
- The prototype `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/v48/fix.patch` has SHA-256 `73a797f69f58bb3639413d70ebcf0d0349f601d6706fbc2a523f9bcb94880c6f`, and `git apply --check` exits 0 at the planning base. It is evidence for planning, not a deliverable. IMPL-1 may reuse its approach, and its Context says where it falls short.
- Every planning reading ran under the published gate's interpreter (`PYTHONPATH=/Users/botmateusz/.claude/skills-runtime/lib/python3.14/site-packages`, `VIRTUAL_ENV` unset) in a disposable `git clone --shared` of the planning base at `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/v48-plan/clone`. The probes that mutate the tree ran in a second disposable clone beside it, `…/v48-plan/probe`. Both clones are deleted after the guide's gate. No whole suite ran, because the first round's verifier gate was in flight. Every planning test below ran by name, and the only whole modules run were the staged gate's Markdown readers over this guide and its Goal doc.
- The consumer repository `/Users/botmateusz/workspaces/szallas-apps-master/szallasappsource` was only read, every Git command with `GIT_OPTIONAL_LOCKS=0`. At planning its branch tip read `f0c0363be29692af60cba3b0f22880786823767d`. The guide's last change is its adding commit `6ab6954efc9d376d3e20ca98d1f2f15520f90161`, and its bytes at that commit and at the tip have the same SHA-256, `7794b277e3085c2045911de9e8f5ef14c91293c189edab9196b99edc017ce8da`.

Attempted cycles, derived per subject from the lineage. An attempted cycle wrote a card for the subject, executed it, recorded an outcome, and the subject still did not close.

| Subject | Earlier cycle that named it | Card ref and recorded outcome | Attempted |
|---|---|---|---|
| `CR-01`, a second runtime reader of a card's tier | `50b38e82` (2026-10-15, `[IMPL-6]` of `docs/impl-guides/operator-findings-20261015-0015-delivery-speed-and-quality-impl-guide-20261015-0017.md`) wrote `judgment_tier_fields` over the card line. `036d3ce4` (2026-10-15, `[IMPL-5]` of the same guide) added the `launch-outcome` caller, `4bbd4a58` (2026-10-15, `[IMPL-11]` of `docs/impl-guides/operator-findings-20261015-1428-delivery-close-and-codex-parity-impl-guide-20261015-1431.md`) the Codex caller, and `550f1203` (2026-10-30, `[IMPL-2]` of `docs/impl-guides/operator-findings-20261030-1233-inline-repair-and-opus-high-impl-guide-20261030-1315.md`) the Opus admission test. Each closed what it named, so each converged, and none named the card-line and agent-line disagreement | not attempted: never carded | 0 |

The origin commits were read with `git log --format='%h %cs %s' -S'judgment_tier_fields' -- tools/ tests/`. The subject reaches neither three attempted cycles nor two attempted cycles that each ended with a fresh finding, so the non-converging gate does not fire. Every earlier cycle listed changed tool or test files, so the subject has no paperwork cycle.

Tiers. IMPL-1 is `standard`, and it repeats no card that recorded `failed` or `partial`.
- It changes one function and three test modules, four files, so it is not `economy`, which allows at most three. Its fixture migration also leaves the executor one judgment a mechanical card would not: keeping the economy half of the floor test able to fail (IMPL-1's Reading).
- No triage line names an architectural reason. The card removes a reader and adds no shared mechanism, so it is not `high`.
- Under `#X-09`, `standard` runs on Codex Luna (the newest Luna release the live catalogue offers) at its strongest accepted effort, through the Claude Workflow delegated pipeline. No card runs natively.

Wave derivation. The one card is checked against the four relations Step 4 names.
- File ownership gives one component and one agent: Agent 1 owns `tools/wave_driver.py`, `tests/test_wave_driver.py`, `tests/test_protected_runtime_record.py` and `tests/test_protected_codex_flow.py`.
- Dependency: none.
- Relation 1 (a card records a measurement over another card's bytes): none. No Definition of Done states a byte count, payload size or headroom figure over a repository path.
- Relation 2 (a card extends an artifact a sibling creates this round): none. No card creates a tracked file.
- Relation 3 (a card's edit moves a value recorded elsewhere) was derived by running the readers that write and pin the values, at the planning base:
  - `CLAUDE.md`'s context-budget one-liner, in its list form, prints `[]` for each of the four files. None lies on an invocation path, no `SKILL.md` changes, and no context re-record is owed.
  - The pinned texts. `git grep -n` for `needs exactly one reasoning tier` and `invalid reasoning tier` outside `docs/` finds the two refusals in `tools/wave_driver.py` and their two pins in `tests/test_wave_driver.py`, both inside the card's Scope.
  - The tests whose values move. `judgment_tier_fields` is called directly from `tests/test_wave_driver.py`, `tests/test_protected_runtime_record.py` and `tests/test_protected_codex_flow.py`. It is reached through `launch-verify` and `launch-outcome` from `tests/test_wave_driver.py`, `tests/test_wave_driver_routes.py`, `tests/test_launch_outcome_routes.py` and `tests/test_delivery_flow_e2e.py`. The protected Codex derivation runs only for an `/impl-verify` instruction with an `independent verification` envelope, which only `tests/test_protected_codex_flow.py` builds. The indirect reachers read `LAUNCHABLE_GUIDE` in `tests/test_wave_driver.py` or the e2e fixture guide, and in both the card tier and the agent tier agree on every card, so their values do not move. The tests that rewrite those tiers (`MixedTierWaveTests`, `EconomyCardWaveTests` and the mixed native and delegated refusal) rewrite the card line and the agent line together and run `prepare`, not this function. What moves is exactly the seven tests v48 names plus the economy half of `test_launch_verify_tier_fields_follow_attempted_cards_and_keep_the_floor`, all inside the card's Scope (IMPL-1's Reading quotes the runs).
- Relation 4 (a card whose subject exists only after a sibling's removal): none.
- No pair of Definition-of-Done claims is mutually unsatisfiable; the guide has one card.

One wave therefore holds the one card in one agent.

Wall clock, for sizing only (no card is measured against it). The baseline gate spent 616.3 s in `tests.test_wave_driver`, 72.6 s in `tests.test_protected_codex_flow`, 47.6 s in `tests.test_launch_outcome_routes` and 25.5 s in `tests.test_protected_runtime_record`.

The repository declares no whole-set acceptance command, so `**Acceptance sweep:**` is `none`. The card's own readings and tests are its measurement.

## Triage notes

Decisions this guide relies on, already committed and cited, never restated here as decisions:
- `docs/audits/operator-decisions-20261103-1540-impl2-range-redelivery-and-v48-admission.md#G-160`: v48 enters the 16.12.0 release as its own delivery, planned by `/impl-guide docs/audits/pragmatic-review-report-v48.md low --goal` after the first cycle's first round is verified, and delivered and verified before the release step.
- `docs/audits/operator-decisions-20261103-1150-c23-cycle-delegation-and-admission.md#X-09`: economy and standard implementation under this session's invocation `claude-code:42d256a2-f705-40ec-a846-7f6bfc36a6a5` runs on Codex Luna at its strongest accepted effort, through the Claude Workflow delegated pipeline. `high` stays native Claude, and protected roles stay under the delegated capability floor.

Choices the source left to the planner, taken here and not operator decisions:
- **One reader and no fallback: the fixtures gain a plan.** A fallback to the card line for a guide without a plan would keep the second reader v48 removes, with its own grammar, for exactly the guides no staged gate admits. Six of the seven tests that break build card-only guides, which `prepare` refuses (`read_wave_agents` raises `WAVE_DRIVER_PLAN` without a plan) and the staged gate refuses (a card no agent line assigns). The seventh removes a card line, which is no longer read. None fails on a production path (v48's Breaks cell; IMPL-1's Reading). The subtraction is therefore the code hunk plus fixture edits, and no production input loses a route.
- **The reader is fed the anchored, last-occurrence plan.** IMPL-1 reads the tier through `tier.read_plan(plan_reading_text(guide_text))`, the composition `read_wave_agents` (so `prepare`) and the `--decisions` reader already use in `tools/wave_driver.py`. The prototype's `tier.read_plan(guide_text)` slices through `tier.plan_section`, which takes the first line-anchored `## Execution plan`, so a guide whose card body quotes that heading hands it the card body (the slicing rule `impl-guide/SKILL.md` states for every execution-plan reader). On the module's own decoy fixture `GUIDE`, the bare form raises `TierHonouringError: execution plan lists no agents` for IMPL-1, and the anchored form returns `standard` (IMPL-1's Reading). The reader is still `tier.read_plan`, so this is v48's mechanism and not a second parser. One visible consequence: a guide with no plan refuses with the slice's own `WAVE_DRIVER_PLAN: guide carries no execution plan` instead of the `TierHonouringError` text v48 quotes. `main`'s handler exits 2 for both.
- **One refusal for a card with no single planned tier.** A card that no agent line names, or whose agent line resolves no single tier, refuses with the existing `WAVE_DRIVER_JUDGMENT: {card} needs exactly one reasoning tier`. `tier.read_plan` returns a tier word or `None`, so the `has invalid reasoning tier` branch has no other value left to refuse, and it is deleted. `test_launch_verify_refuses_a_missing_attempted_card_tier` keeps its exact stderr line.
- **The code-span case closes with the subtraction.** The staged gate admits a card line whose tier is a code span (`exact_named_value` strips the span), and at the planning base `judgment_tier_fields` refuses that line with ``invalid reasoning tier '`high`'`` (v48's Price). Once the runtime no longer reads the card line, no card-line shape reaches it. The agent line is read by `tier.read_plan`'s word match, which `prepare` already applies to the same line, so a span there resolves in both. No separate code is owed. IMPL-1's second new test carries a code-span card line, so the case stays guarded.
- **The economy half of the floor test moves to the agent lines.** Under the prototype, `test_launch_verify_tier_fields_follow_attempted_cards_and_keep_the_floor` stays green with the `economy` → `standard` floor deleted, because its economy half rewrites only the card lines while the agent lines still say `standard` and `high` (IMPL-1's Reading). That half must put `economy` on the agent lines too.
- **The Codex flow fixtures share one plan-carrying guide.** `tests/test_protected_codex_flow.py` carries the same card-only two-card guide three times. One module constant with a two-agent plan replaces the three copies, and every assertion stays. v48 proposes a one-agent plan for every migrated fixture. An agent line carries one tier, so a guide whose two cards differ in tier (here `standard` and `high`, which `test_impl_verify_derives_tier_from_attempted_subset_of_mixed_guide` exists to separate) needs one agent per card, and so does the refusal test, whose cards differ in what their agent lines say. `test_opus_admission_uses_high_for_launch_verify_at_standard_and_high` keeps v48's one agent.

Source assumptions carried into the card:
- A-01: the consumer branch `claude/nop-figma-parity-20261102` is readable when the integration owner takes the consumer reading. If it is not, the reading names the guide's adding commit `6ab6954efc9d376d3e20ca98d1f2f15520f90161` in place of the branch, since the bytes there carry the same SHA-256. If neither is readable, the reading is recorded as `unavailable — claude/nop-figma-parity-20261102 and 6ab6954 unreadable`, reported to the operator, and `CR-01`'s reading remains the card's verdict.

## Open at planning

- G-160 places this delivery after the first cycle's first round is verified. That verification landed while this guide was being planned: `docs/impl-guides/operator-findings-20261103-1143-unadmitted-writer-recovery-impl-guide-20261103-1155-verify-report-20261103-1920.md` (12 of 13 cards verified, IMPL-5 `partial`) at `eacd0ad5`, its O(1) observation at `f969cca8`, and the reservation of that cycle's repair wave `c23-a2-w1` at `2cfc2416`. All three change only `docs/` (`git diff --name-status 416bcea2 2cfc2416`). The repair re-delivers IMPL-5, whose Scope (`tools/round_evidence.py`, `tests/test_round_evidence.py`, `tests/test_report_preflight.py`) is disjoint from this card's.
- This guide and its package are committed, and its wave is prepared, only outside `c23-a2-w1`'s window from cut to close. If a later repair of that cycle changes `tools/wave_driver.py` or one of this card's test files before this wave is prepared, the writer starts from the then-current HEAD and re-runs IMPL-1's Reading before editing.
- `CLAUDE.md`'s current-state lines, `version.txt` and `CHANGELOG.md` change at the 16.12.0 release step, which is the operator's act, after both 16.12.0 deliveries are verified and `CLAUDE.md`'s readers run.
- The message to the session "NOP Figma parity 1:1" (the version and the exact command) is a release-step act. Nothing tells it the fix exists before a release does.

Outside this guide's scope, and named so their absence is not read as completion:
- the first guide's 13 refs and the 56 other refs `finding_guard.py open` lists at the planning base;
- every `## Priced and kept` row of v48 and its three dropped additive recommendations;
- the other callers that hand `tier.read_plan` a whole guide: `launch_outcome`'s `agent_waves` map in `tools/wave_driver.py`, and the plan reads in `tools/round_evidence.py`, `tools/codex_wave.py`, `tools/round_close.py`, `tools/inner_redispatch.py`, `tools/delegated_routing.py` and `tools/reader_adjudications.py`. None of them derives the verifier's tier, and no finding names them.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v48.md#CR-01` | `wave_driver.py launch-verify` (`launch_verify` → `judgment_tier_fields` over the report's effective attempted cards → the `execution_context` and launch-context `reasoning_tier` and `required_reasoning_tier` → `protected_runtime_record.py --preflight`'s judgment floor); `wave_driver.py launch-outcome` (`launch_outcome` → `judgment_tier_fields` over the verification's verified cards); `codex_thread.py` → `protected_codex`'s verify admission (`PROTECTED_REASONING_TIER_REQUIRED`, `PROTECTED_REASONING_TIER_MISMATCH`); IMPL-1, Agent 1 | `CR-01` reading; the consumer reading on IMPL-1's Definition of Done | Orchestrator integration owner, who also takes the consumer reading after the final close |

## Cards

### IMPL-1: `judgment_tier_fields` reads each attempted card's tier from the execution plan its writers launched under

**Source:** `docs/audits/pragmatic-review-report-v48.md#CR-01`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — One runtime reader of a card's tier
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5924 tests in 2157.2s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c1bbdb15c7e1eac364a8f78b2f2f896d4c05af54` (the first 16.12.0 guide's wave 1 run `c23-w1b`, final close; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/records.noindex/c23-w1b/close-round/full-gate.log`, SHA-256 `74ba219eb6399d97338989f07b7dbd107027d110d381586338c3f79e985c799e`, record `full-gate-run-v1` with exit 0); the planning base `416bcea2fea4cbb89c0d5b525be0551c6bd5d26d` differs from it only under `docs/`. Modules: `tests.test_wave_driver` 616.3 s, `tests.test_protected_codex_flow` 72.6 s, `tests.test_protected_runtime_record` 25.5 s; the seconds figures are retained only to size the run.

#### Context

`judgment_tier_fields` in `tools/wave_driver.py` gives the protected verifier its judged tier. `launch_verify` calls it over the report's attempted cards, `launch_outcome` over the verification's verified cards, and `tools/protected_codex.py` over the attempted cards before a Codex verifier thread exists. It reads each card's own tier line with the regex `(?m)^\*\*Reasoning tier:\*\*\s*(\S+)\s*$`.

The writers were launched from another place. `prepare` (through `read_wave_agents`), `round_evidence.py declare` and `plan-admission`, and `tier_honouring.py` read the same card's tier from its execution-plan agent line through `tier.read_plan`. The staged gate keeps the two equal at guide commit, because `guide_card_plan_assignments` refuses a card whose pair differs from its agent's. The gate also refuses a card line with prose after the tier word, but it admits one shape the regex refuses: a code span. `szallasappsource`'s committed guide carries the prose shape on IMPL-03 and IMPL-04, committed without passing that gate (v48's Summary). v48's Price records that its writers ran at `high` from the agent lines, and that `launch-verify` then refused the signed report. That guide is immutable, so only the runtime reader can let it through. The planning reading below repeats the refusal over its committed bytes.

v48's prototype replaces the regex with a plan lookup (+2/−1). It falls short in three places, which the steps below repair:
- it slices the plan through `tier.plan_section`, first occurrence, where this module's own readers take the last line-anchored occurrence through `plan_reading_text`;
- it leaves seven tests red: six build guides that carry no plan, and the seventh removes the card line the new reader no longer reads;
- migrating `test_launch_verify_tier_fields_follow_attempted_cards_and_keep_the_floor` by its card lines alone leaves the `economy` → `standard` floor untested.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v48.md#CR-01` — From the repository root: `python3 -m unittest tests.test_wave_driver.LaunchVerifyTests.test_judgment_tier_fields_read_the_execution_plan_agent_tier`. The observable is the exit status of the test the card writes. Revert probe: with the card-line `re.findall` restored, it errors with `WaveDriverError: WAVE_DRIVER_JUDGMENT: IMPL-1 needs exactly one reasoning tier`

Value at emission: At `525a2670ec766bc56e2577894a4a3ee3e792eec9` the test is absent. With only the test added it reads `FAILED (errors=1)`, and with the prototype `OK` (`Ran 1 test`)

Re-run at the planning base `416bcea2` in the planning probe clone: exit 1, `FAILED (errors=1)`, with `AttributeError: type object 'LaunchVerifyTests' has no attribute 'test_judgment_tier_fields_read_the_execution_plan_agent_tier'`. With only the prototype's test half applied: exit 1, `FAILED (errors=1)`, ending `tools.wave_driver.WaveDriverError: WAVE_DRIVER_JUDGMENT: IMPL-1 needs exactly one reasoning tier`. With the whole prototype: exit 0, `OK`.

Planning reading over the consumer's committed guide, the command IMPL-1's Definition of Done names, run at the planning base from the planning probe clone's root: exit 0, printing `{'IMPL-1': 'standard', 'IMPL-2': 'standard', 'IMPL-3': 'WAVE_DRIVER_JUDGMENT: IMPL-3 needs exactly one reasoning tier', 'IMPL-4': 'WAVE_DRIVER_JUDGMENT: IMPL-4 needs exactly one reasoning tier', 'IMPL-5': 'standard', 'IMPL-6': 'standard', 'IMPL-7': 'standard', 'IMPL-8': 'standard', 'IMPL-9': 'standard', 'IMPL-10': 'standard', 'IMPL-11': 'standard', 'IMPL-12': 'standard', 'IMPL-13': 'standard', 'IMPL-14': 'standard', 'IMPL-15': 'standard', 'IMPL-16': 'standard', 'IMPL-17': 'standard', 'IMPL-18': 'standard', 'IMPL-19': 'standard', 'IMPL-20': 'standard', 'IMPL-21': 'standard'} WAVE_DRIVER_JUDGMENT: IMPL-3 needs exactly one reasoning tier`. With the prototype applied, and again with the planning variant below, it exits 0 and prints the after-value IMPL-1's Definition of Done states: every card resolved, `IMPL-3` and `IMPL-4` as `high`, and `high` for the whole set.

Planning probes, run in the probe clone under the same interpreter:
- The prototype applied, then the seven tests v48 names, by name. The four `LaunchVerifyTests` methods `test_judgment_tier_fields_refuse_unknown_cards_and_invalid_tiers`, `test_launch_verify_refuses_a_missing_attempted_card_tier`, `test_launch_verify_tier_fields_follow_attempted_cards_and_keep_the_floor` and `test_judgment_tier_fields_read_the_execution_plan_agent_tier` exit 1, `FAILED (failures=1, errors=1)`: the first two fail and the last two pass. `tests.test_protected_runtime_record.ProtectedRuntimeRecordTests.test_opus_admission_uses_high_for_launch_verify_at_standard_and_high` exits 1, `FAILED (errors=1)`, with `TierHonouringError` (the guide carries no execution plan). The four `ProtectedDispatchFlowTests` methods `test_impl_verify_refuses_missing_reasoning_tier_before_thread_creation`, `test_impl_verify_refuses_missing_required_reasoning_tier_before_thread_creation`, `test_impl_verify_refuses_mismatched_judgment_fields_before_thread_creation` and `test_impl_verify_derives_tier_from_attempted_subset_of_mixed_guide` exit 1, `FAILED (failures=4)`, each stderr reading `delegated thread blocked:` and the no-plan refusal.
- The floor under the prototype. With `tiers.append("standard" if value == "economy" else value)` replaced by `tiers.append(value)`, `test_launch_verify_tier_fields_follow_attempted_cards_and_keep_the_floor` exits 0, `OK`. The same replacement at the planning base exits 1, `FAILED (failures=1)`.
- A planning variant of the steps below: the anchored composition, the folded refusal, and the migrations of steps 3 and 4 (without the no-agent and no-plan cases of step 3's first bullet), plus both new tests. Its ten named tests (both new tests, the seven migrated ones and the floor test) exit 0, `Ran 10 tests`, `OK`. Over the planning base's `tools/wave_driver.py` the same ten tests exit 1, `FAILED (failures=2, errors=2)`: both new tests error, and the migrated refusal and missing-tier tests fail. With the floor removed from the variant, the floor test exits 1, `FAILED (failures=1)`. With `tier.read_plan(guide_text)` in place of the anchored composition, the decoy test exits 1 with `TierHonouringError: execution plan lists no agents`.
- In-process over the same variant: a card no agent line names refuses with `WAVE_DRIVER_JUDGMENT: IMPL-2 needs exactly one reasoning tier`, a guide with no plan with `WAVE_DRIVER_PLAN: guide carries no execution plan`, an agent line whose tier is a code span returns `high`, and an `economy` agent line returns `standard`.

#### What to do

1. In `judgment_tier_fields` (`tools/wave_driver.py`), delete the card-line `re.findall`. Read each attempted card's tier from the execution plan through `tier.read_plan(plan_reading_text(guide_text))`, the composition `read_wave_agents` and the `--decisions` reader already use in this module, and read the plan once per call. Do not use the prototype's bare `tier.read_plan(guide_text)`. Add no option and no fallback to the card line.
2. Keep the `no attempted cards` and `unknown card {card}` refusals (the card-heading lookup through `card_sections`), the `economy` → `standard` floor and the strongest-tier result. A card that is not named by exactly one agent line with a single tier refuses with the existing `WAVE_DRIVER_JUDGMENT: {card} needs exactly one reasoning tier`. Delete the `has invalid reasoning tier` branch, because `tier.read_plan` yields a tier word or `None` and the branch has no other value left to refuse. Say in the docstring that the tier is the agent line's.
3. Migrate the seven tests v48 lists so that each fixture carries a plan, and keep what each asserts:
   - `LaunchVerifyTests.test_judgment_tier_fields_refuse_unknown_cards_and_invalid_tiers` gains a Start profile line and a plan. It still refuses an unknown card with `unknown card IMPL-9`. A card whose agent line names no tier word (`reasoning: unlisted`) and a card no agent line names each refuse with `needs exactly one reasoning tier`, and the same cards without the plan refuse with `WAVE_DRIVER_PLAN: guide carries no execution plan`.
   - `LaunchVerifyTests.test_launch_verify_refuses_a_missing_attempted_card_tier` removes the tier from IMPL-1's agent line instead of its card line. It keeps its exact stderr line `wave driver: WAVE_DRIVER_JUDGMENT: IMPL-1 needs exactly one reasoning tier`, asserted once.
   - `ProtectedRuntimeRecordTests.test_opus_admission_uses_high_for_launch_verify_at_standard_and_high` builds a one-agent plan whose agent line carries the judged tier.
   - The four `ProtectedDispatchFlowTests` methods `test_impl_verify_refuses_missing_reasoning_tier_before_thread_creation`, `test_impl_verify_refuses_missing_required_reasoning_tier_before_thread_creation`, `test_impl_verify_refuses_mismatched_judgment_fields_before_thread_creation` and `test_impl_verify_derives_tier_from_attempted_subset_of_mixed_guide` read one module-level two-card guide with a two-agent plan (IMPL-1 `standard`, IMPL-2 `high`), which replaces the three copies of today's card-only guide. Every assertion stays, `derive.assert_called_once_with(guide, ["IMPL-1"])` included.
4. In `test_launch_verify_tier_fields_follow_attempted_cards_and_keep_the_floor`, make the economy half set the agent lines' `reasoning:` values to `economy` as well as the card lines, so the half still exercises the floor.
5. Write two tests in `LaunchVerifyTests`:
   - `test_judgment_tier_fields_read_the_execution_plan_agent_tier`, the one v48's reading names: a one-card guide whose card line is `**Reasoning tier:** high — triage names the architectural change` and whose one agent line says `reasoning: high` returns `{'reasoning_tier': 'high', 'required_reasoning_tier': 'high'}` and does not raise. The prototype's test has this shape.
   - One test that the reading follows the anchored plan: `judgment_tier_fields(GUIDE, ("IMPL-1",))` over the module's decoy `GUIDE` returns `standard`, and so does the same guide with IMPL-1's card line rewritten as the code span `` `standard` ``.

Follow the pattern in: `read_wave_agents` and the `--decisions` reader in `tools/wave_driver.py`, which compose `tier.read_plan` with `plan_reading_text` already.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`, `tests/test_protected_runtime_record.py`, `tests/test_protected_codex_flow.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `test_judgment_tier_fields_read_the_execution_plan_agent_tier` exists in `LaunchVerifyTests` and passes. Against the planning base's `tools/wave_driver.py` it errors with `WAVE_DRIVER_JUDGMENT: IMPL-1 needs exactly one reasoning tier`.
- [ ] The anchored-plan test exists in `LaunchVerifyTests` and passes: over the decoy `GUIDE`, IMPL-1 resolves `standard`, with its card line plain and as a code span. It fails against the planning base's `tools/wave_driver.py` (the code-span half), and against `tier.read_plan(guide_text)` in place of the anchored composition.
- [ ] `judgment_tier_fields` no longer reads the card line. Its card-line `re.findall` and its `has invalid reasoning tier` branch are gone, the tier comes from `tier.read_plan(plan_reading_text(guide_text))`, and no option or card-line fallback is added.
- [ ] `test_judgment_tier_fields_refuse_unknown_cards_and_invalid_tiers` passes and asserts four refusals: `unknown card IMPL-9`; `needs exactly one reasoning tier` for a card whose agent line names no tier word and for a card no agent line names; and `WAVE_DRIVER_PLAN: guide carries no execution plan` for the same cards without a plan.
- [ ] `test_launch_verify_refuses_a_missing_attempted_card_tier` removes the tier from IMPL-1's agent line, and its stderr still carries exactly one line `wave driver: WAVE_DRIVER_JUDGMENT: IMPL-1 needs exactly one reasoning tier`.
- [ ] `test_opus_admission_uses_high_for_launch_verify_at_standard_and_high` and the four `ProtectedDispatchFlowTests` `test_impl_verify_*` methods above pass over plan-carrying guides, with every assertion kept. Apart from the refusal test's no-plan case, no fixture that reaches `judgment_tier_fields` is a card-only guide.
- [ ] The economy half of `test_launch_verify_tier_fields_follow_attempted_cards_and_keep_the_floor` sets `economy` on the agent lines, so the test fails when the `economy` → `standard` floor is removed.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v48 `CR-01`'s reading, run from the toolkit repository root at the round's result commit under the published gate's interpreter, prints `OK`.
- [ ] Production effect on the consumer's committed guide, read by the integration owner at the round's result commit, after the final close and before the verifier launches. The consumer repository is only read. The command runs from the root of a clean `git clone --shared` of the result under this project's work root, under the published gate's interpreter: `GIT_OPTIONAL_LOCKS=0 git -C /Users/botmateusz/workspaces/szallas-apps-master/szallasappsource show claude/nop-figma-parity-20261102:docs/impl-guides/operator-findings-20261102-1400-nop-figma-parity-impl-guide-20261102-1400.md | python3 -c 'import sys; sys.path.insert(0, "."); from tools import round_evidence as e, wave_driver as w; t = sys.stdin.read(); cards = list(e.card_sections(t)); exec("def one(c):\n try:\n  return w.judgment_tier_fields(t, c)[\"reasoning_tier\"]\n except ValueError as x:\n  return str(x)"); print({c: one([c]) for c in cards}, one(cards))'`. It exits 0 and prints exactly `{'IMPL-1': 'standard', 'IMPL-2': 'standard', 'IMPL-3': 'high', 'IMPL-4': 'high', 'IMPL-5': 'standard', 'IMPL-6': 'standard', 'IMPL-7': 'standard', 'IMPL-8': 'standard', 'IMPL-9': 'standard', 'IMPL-10': 'standard', 'IMPL-11': 'standard', 'IMPL-12': 'standard', 'IMPL-13': 'standard', 'IMPL-14': 'standard', 'IMPL-15': 'standard', 'IMPL-16': 'standard', 'IMPL-17': 'standard', 'IMPL-18': 'standard', 'IMPL-19': 'standard', 'IMPL-20': 'standard', 'IMPL-21': 'standard'} high`. At the planning base it refuses `IMPL-3` and `IMPL-4` and the whole set (Reading). Under A-01, an unreadable branch is replaced in the command by `6ab6954efc9d376d3e20ca98d1f2f15520f90161`. The integration owner records the command, its stdout and its exit status in the implementation report's IMPL-1 evidence.

#### Edge cases
- A card line the planning base's regex refuses, whether prose after the tier word (which the staged gate refuses too) or a code span (which the staged gate admits), no longer decides anything: the card's tier is its agent line's.
- A guide whose card body quotes the plan heading above the real plan resolves every card from the real plan, the last line-anchored `## Execution plan`.
- A guide with no execution plan is refused with `WAVE_DRIVER_PLAN: guide carries no execution plan`, never resolved from its card lines.
- An `economy` agent tier still yields `standard`, and the strongest attempted tier still wins: the floor test's economy half, and its `("IMPL-1", "IMPL-3")` case reading `high`.
- Not testable as a separate case, and why: a card that two agent lines name. The staged gate refuses such a plan (`execution plan assigns card … to more than one agent`), and the function's exactly-one rule refuses it with the same message as a card no agent line names, which the refusal test covers.

#### Test scenarios
- **Unit:** over a one-card guide whose card line is `**Reasoning tier:** high — triage names the architectural change` and whose agent line says `reasoning: high`, `judgment_tier_fields` returns `{'reasoning_tier': 'high', 'required_reasoning_tier': 'high'}`; with the card-line regex restored it raises `IMPL-1 needs exactly one reasoning tier`.
- **Unit:** over the decoy `GUIDE`, IMPL-1 resolves `standard`, plain and with a code-span card line; reading the plan through `tier.read_plan(guide_text)` makes it raise `TierHonouringError: execution plan lists no agents`.
- **Integration:** `launch-verify` over the fixture guide with IMPL-1's tier removed from its agent line exits 2 with exactly one stderr line `wave driver: WAVE_DRIVER_JUDGMENT: IMPL-1 needs exactly one reasoning tier`. The protected Codex verify admission over the plan-carrying two-card guide refuses `PROTECTED_REASONING_TIER_MISMATCH` naming `reasoning_tier='standard'` before any thread exists.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

Wave 1 is the only wave, and its one agent is delegated. Agent 1 runs through the Claude Workflow delegated pipeline on Codex Luna (the newest release the live catalogue offers) at its strongest accepted effort, under `docs/audits/operator-decisions-20261103-1150-c23-cycle-delegation-and-admission.md#X-09`. No card needs an operator answer before the wave is prepared. The plan has no ordered wave pair and no shared agent, so no relation forced an ordering. No commit lands between the wave's cut and its close.

### Guide execution wave 1
- **Agent 1 — Workstream A: One runtime reader of a card's tier** — IMPL-1 — files: `tools/wave_driver.py`, `tests/test_wave_driver.py`, `tests/test_protected_runtime_record.py`, `tests/test_protected_codex_flow.py` — complexity: S — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | S | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands: the card's own reading plus its own tests. Run a test class or method, or a fast module whole; never the whole suite, and never a module of several hundred seconds whole. Concretely, for IMPL-1:
- the ten tests steps 3 to 5 name, by name;
- then `tests.test_wave_driver.LaunchVerifyTests`, `tests.test_wave_driver.LaunchOutcomeTests`, `tests.test_protected_runtime_record` and `tests.test_protected_codex_flow.ProtectedDispatchFlowTests`;
- then `CR-01`'s reading.

Run every reading once, serially, from a clean `git clone --shared` of the result under this project's work root, never in the primary checkout. Run them under the published gate's interpreter (`PYTHONPATH=/Users/botmateusz/.claude/skills-runtime/lib/python3.14/site-packages`, `VIRTUAL_ENV` unset).

Runs and integration:
- Records root. This package keeps its runs under the coordinator's evidence root `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103`, which the first 16.12.0 package shares. If it is absent, provision it with `python3 tools/evidence_retention.py root evidence c23-1612-20261103 --repo /Users/botmateusz/workspaces/claude/claude-skills`.
  - Every `prepare` and `close` passes `--records-root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/records.noindex`.
  - Every delegated `prepare` passes `--executor-choice docs/audits/operator-decisions-20261103-1150-c23-cycle-delegation-and-admission.md#X-09 --cycle-invocation claude-code:42d256a2-f705-40ec-a846-7f6bfc36a6a5 --orchestrator-runtime claude-code`.
  - Run `tools/claude_models.py refresh` before `prepare`, `report-kit`, `launch-verify` and `launch-outcome`.
  - The shared root is closed once, with `evidence_retention.py close`, after the later of the two 16.12.0 packages reaches `cycle_complete`, never while the other package is still open.
- Wave 1. The delegated run `c23-v48-w1` is prepared with `--cards IMPL-1` and closed by `close-round 1 c23-v48-w1 --final`. The final integration owner is `orchestrator:integration-final`.
- Context re-record. None is owed, because relation 3 derived no moved value. After the writer is integrated, the integration owner runs `python3 tools/context_budget_rerecord.py check --root .` once. If it prints anything other than `0 files changed`, that is a deviation, recorded and applied as its own commit with `apply --advance-provenance`.
- Whole-tree gate. The orchestrator runs the integrated whole-tree gate once, at the round's final integration commit, under the host lock, with `ASYSTENT_REPRO_ROOT=/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/asystent-frozen-9118d6c0` and `/usr/local/opt/node@22/bin` first on `PATH`.
- Consumer reading. After the final close and before the verifier launches, the integration owner takes IMPL-1's consumer reading once and records it in the implementation report (IMPL-1's Definition of Done).
- Before the verifier. With no wave, gate or protected owner in flight, the protected verifier launches: `launch-verify --model opus --effort high`.
- Closing outcome. The closing outcome owner of `docs/audits/pragmatic-review-report-v48.md` re-runs `CR-01`'s reading at the closing verification-chain head.
- Release step. `CLAUDE.md`'s current-state lines, `version.txt` (16.12.0) and `CHANGELOG.md` change at the release step, after both 16.12.0 deliveries are verified and `CLAUDE.md`'s readers run. Only once a release exists is the session "NOP Figma parity 1:1" sent the version and the exact command.

## Handoff
- Source: `docs/audits/pragmatic-review-report-v48.md`
- Scope: `docs/audits/pragmatic-review-report-v48.md#CR-01`
- State: `planned`
- Evidence: `uncommitted`; planned at `416bcea2fea4cbb89c0d5b525be0551c6bd5d26d` (its `tools/`, `references/` and `tests/` trees equal the baseline `c1bbdb15c7e1eac364a8f78b2f2f896d4c05af54`)
- Next: `/start-impl docs/impl-guides/pragmatic-review-report-v48-impl-guide-20261103-1910.md`
