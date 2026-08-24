# Implementation Report — remove the duplicate pre-admission heading diagnostic

**Delivery round:** `none` outside a Review Cycle
**Source:** `docs/impl-guides/pragmatic-review-report-v1-impl-guide-20260823-1942.md`, `none`

## Summary

- **Source guide:** `docs/impl-guides/pragmatic-review-report-v1-impl-guide-20260823-1942.md`
- **Source report:** `docs/audits/pragmatic-review-report-v1.md`
- **Goal doc:** none
- **First guide:** none
- **Parent cycle:** none
- **Severity floor:** low
- **Start profile:** default
- **Invocation mode:** initial/full
- **Verification feedback:** `none — initial/full attempt`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** `docs/impl-guides/pragmatic-review-report-v1-impl-guide-20260823-1942.md#IMPL-01`
- **Result commit:** `bf6308e6f70b675b6d8886325780e557bd32d9cd`
- **Toolkit version:** 10.0.0
- **Runtime and workspace mode:** Claude Code (`claude-desktop` entrypoint, harness version 2.1.237) on darwin 24.6.0. Single-workstream fallback per `start-impl/SKILL.md` → *Single-workstream fallback*: the guide's wave 1 declares one agent for one S card, so the orchestrating session executed it sequentially in the shared working directory rather than launching a sub-agent. No sub-agent launch call was used for implementation; the two falsifiability probes ran in managed detached worktrees allocated by `references/scratch_workspace.py run-probes` (macOS-only route, satisfied here).
- **Reasoning tier applied:** card tier `standard`, guide Start profile `default` (so no `promoted` projection). Executed by the orchestrating session itself; its coordinates are **read from the harness launch record, not asserted**: model `claude-opus-5`, effort `xhigh`. That effort is the orchestrating session's, not a per-agent selector — no per-agent selector existed because no agent was launched. No degradation, no mixed-bundle uplift, no off-table card.
- **Agent bases:** no agents were launched. The orchestrator's own base before any work was `6a2a13453ea274dc12932d5d5f43a1740d292f85` (`git rev-parse HEAD`), and it did not move during implementation. Each probe child was allocated at that same exact SHA and reported it as `base_sha` in its JSON evidence; no mismatch arose.
- **Routing receipt:** one inline implementation action and two mechanical evidence-gathering actions. Sources: the exact guide and `docs/audits/pragmatic-review-report-v1.md#CR-01`; assertions: `PreAdmissionBlockedVerificationReportsTests` and `DirectProtectedAdmissionInVerificationReportsTests`; seeded defects: PROBE-01 (`ALLOWED_H2` widened) and PROBE-02 (deleted diagnostic restored); open set at start `115 / 748` refs. Route: default `full-staged-v2` staged-role plan and `full-no-cache-v2` guard reader — no V3 candidate arm was requested or run. Authority/capability: orchestrator-inline, standard tier, `default` rung. Expected base `6a2a13453ea274dc12932d5d5f43a1740d292f85`; started HEAD identical; workspace: shared working directory for the edit, two disposable managed worktrees for the probes. Execution owner and verdict owner are the same orchestrating session for this implementation report — independence is supplied by the separate fresh `/impl-verify`, not claimed here. No fallback and no escalation fired.
- **Cost vector:** tokens `unavailable` and money `unavailable` from this runtime; wall clock — probe batches 214.46 s and 241.47 s (`time.monotonic`, machine contended, recorded as such), focused module `tests.test_report_content_contract` 106.43 s, full Python gate 1971.98 s (`Ran 1750 tests`, `OK`) on a contended machine — recorded as contended, and deliberately not offered as a quiet-machine gate measurement; coordination — 0 sub-agent launches, 0 handoffs, 0 waits, 0 retries for the implementation itself, plus 2 managed-probe child launches. Prompt/context bytes: the round changed `tests/test_report_content_contract.py` only, which is on **no** mandatory invocation path — derived live, not assumed, with the CLAUDE.md one-liner's machinery (`invocation_files()` over every family in `families.json`) returning an empty family list for that path. The two families this package will later move therefore stand unchanged at base and head: `review` 139,252 B (ceiling 154,000) and `delivery` 149,190 B (ceiling 165,000), read with the live derivation recorded at `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-05`.
- **Baseline tests:** 1750, counted at `6a2a134` with `unittest.TestLoader().discover("tests", top_level_dir=".")` in a detached worktree cut from that commit (loader count, no execution).
- **Final tests:** 1750 (+0 new test methods). The count is deliberately unchanged: the card replaced one `subTest` case with a generator of three, so the change adds **two additional falsifying assertions inside an existing test method**, which `unittest` does not count as new tests. Both counts were measured the same way so the comparison is like-for-like. The Node suite ran whole on Node 22 alongside it, per the rule that the two languages' suites read each other's files: `# tests 358`, `# pass 354`, `# fail 0`, `# skipped 4`, and the native coverage receipt `{"schema":"design-prototype/node-coverage-receipt/v1","status":"passed","tests":358,...,"evidence_digest":"sha256:bce9ae4e423cd42dc6a27cfa379cc3d30726fae1a7de4e1fa32e52a4d5461960","evidence_bytes":98132}`.
- **Branch coverage (changed files):** N/A for the changed file **by configuration, not by omission**: `pyproject.toml` sets `[tool.coverage.run] source = ["tools", "references"]`, so `tests/test_report_content_contract.py` is outside the measured scope and `python3 -m coverage report --include='tests/test_report_content_contract.py'` returns `No data to report`. The four published floors were measured on this exact tree and all pass: `references/finding_guard.py` 91% (floor 91), `tools/*` 83% (floor 83), `references/scratch_workspace.py` 83% (floor 83), `references/review-cycle-phase-contract.py` 86% (floor 85).
- **Mutation score (changed files):** N/A as a scalar — two named managed-worktree mutation probes are recorded in `## Probe results` instead, one `match` and one `green-control`.
- **Managed-probe capacity evidence:** two owners, run serially. Limits for both: `max_live_owners` 1, `max_managed_bytes` 2,000,000,000, `min_free_bytes` 2,000,000,000. Conservative estimate/method: 24,629,248 allocated B / 21,760,205 B logical for `integrator:cr01-canary` and 24,629,248 / 21,760,595 for `integrator:cr01-inertness`, by "git ls-tree blob sizes rounded to filesystem allocation unit 4096, plus directory/.git overhead", with 0 declared checkout filters neutralized and sparse checkout disabled. Observed managed bytes 0 → 23,642,112 for each; free bytes 9,750,016,000 → 9,727,434,752 and 9,870,958,592 → 9,847,111,680. Live-owner concurrency: 0 before and 1 during each, never 2. Result: both admitted, `refusal_reason` `null`.
- **Managed-probe owner closeout:** `integrator:cr01-canary` → `{"clean": true, "lease_absent": true, "owner": "integrator:cr01-canary", "path": "/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/codex-managed-probe-worktrees-v1/e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e/integrator-c2ea56e81d7882b3823e1d6c65bd5128", "path_absent": true, "proof_error": null, "registration_absent": true}`; `integrator:cr01-inertness` → `{"clean": true, "lease_absent": true, "owner": "integrator:cr01-inertness", "path": "/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/codex-managed-probe-worktrees-v1/e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e/integrator-5aacb22f41b0e7985a8ac6b5523e3f7d", "path_absent": true, "proof_error": null, "registration_absent": true}`.
- **Source-integrity evidence:** measured before report creation with the commands named beside each figure. Worktree count beyond the primary checkout: 2 (`git worktree list | wc -l` minus one) — both pre-existing and foreign to this round (`/private/tmp/claude-skills-o0.IL9qKY` at `bcf28de`, and the `wip/20260821-1011-mutation-evidence-cycle` checkout); neither was created, modified or removed here, per the "foreign roots remain untouched" boundary. `impl-save/*` tag count: 0 (`git tag -l 'impl-save/*' | wc -l`). `worktree-wf_*` branch count: 0 (`git branch --list 'worktree-wf_*' | wc -l`). Tracked bytes 21,319,203 (`git ls-files -z | xargs -0 wc -c`); untracked files 0 (`git ls-files --others --exclude-standard | wc -l`); index entries 1,072; staged paths 0 before report staging; refs 65 (`git for-each-ref | wc -l`); local Git config lines 12 (`git config --local --list | wc -l`). No shared Git administration was modified: the probe route uses per-command `-c core.symlinks=true` and its own registry lease only. A temporary detached worktree used solely for the baseline test count was created and removed inside this round; the post-round worktree count above is the same 2 it started at.
- **Final post-join global audit:** `python3 references/scratch_workspace.py audit --repo . --assert-clean --json` → exit 0 with `"managed_path_count":0`, `"managed_registered_count":0`, `"allocated_bytes":0`, `"logical_bytes":0`, `"rows":[]`, `"violations":[]`, `"registry_path_divergence":[]`, `"duplicate_owners":[]`, `"private_object_stores":[]`. `python3 references/finding_guard.py check --root . --base HEAD` is rerun with the report staged before commit.
- **Total cards:** 1 | ✅ 1 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none — one card.

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/pragmatic-review-report-v1-impl-guide-20260823-1942.md#IMPL-01` | implemented | `bf6308e6f70b675b6d8886325780e557bd32d9cd`; `PRE_ADMISSION_BLOCKED_SEMANTIC_HEADINGS` and its `errors.extend` loop deleted from `tests/test_report_content_contract.py`; the guide's own reading moved 3 → 0; strongest test `python3 -m unittest tests.test_report_content_contract` (`Ran 141 tests`, `OK`), with PROBE-01 `match` proving the general disallowed-heading guard now carries all three headings. |

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| `DoD 1 — the removed symbol and duplicate diagnostic text no longer occur in the parser source` | `docs/impl-guides/pragmatic-review-report-v1-impl-guide-20260823-1942.md#IMPL-01` | `tests.test_report_content_contract` (whole module, as the probe command) | restore the deleted duplicate diagnostic inline: `    return errors` → the three-heading `errors.extend(...)` generator followed by `    return errors` (PROBE-02) | `green-control` — the runner collected a baseline and recorded an **empty** reddened set. That is a non-satisfied assertion gap, not a pass, and it is reported as such; it is also the direct measurement of CR-01's claim that the deleted diagnostic could not alter acceptance or refusal, since restoring its exact behaviour changes no test outcome. Independent verifier follow-up is invited on whether an absence assertion is worth adding. |
| `DoD 2 — each formerly specialized heading is still refused through the existing disallowed-heading diagnostic` | `docs/impl-guides/pragmatic-review-report-v1-impl-guide-20260823-1942.md#IMPL-01` | `tests.test_report_content_contract.PreAdmissionBlockedVerificationReportsTests.test_blocked_form_rejects_every_semantic_or_partial_substitute` | widen the surviving guard's allow-list so it can no longer refuse one of the three headings: `    }\n)` → `        "## Holistic audit",\n    }\n)` inside `PRE_ADMISSION_BLOCKED_ALLOWED_H2` (PROBE-01) | `match` — the reddened set was exactly `test_blocked_form_rejects_every_semantic_or_partial_substitute`, equal to the prediction, and the restore was verified byte-for-byte. |
| `DoD 3 — a canonical pre-admission-blocked report and a valid direct-admission report retain their current acceptance behaviour` | `docs/impl-guides/pragmatic-review-report-v1-impl-guide-20260823-1942.md#IMPL-01` | `…PreAdmissionBlockedVerificationReportsTests.test_canonical_pre_admission_block_passes_and_normal_reports_stay_direct` and `…DirectProtectedAdmissionInVerificationReportsTests.test_valid_canonical_record_binds_the_parseable_existing_envelope` | none applied — two named independent mechanisms already hold this point from opposite sides: one asserts the canonical blocked form still passes, the other that a valid direct-admission record still binds its envelope | `cited, not covered` — a non-runner disposition, deliberately not reported as a runner verdict. Both named tests ran green in the focused module run and in the full gate. |
| `DoD 4 — focused contract tests, the full repository quality block, and the staged lifecycle gate pass` | `docs/impl-guides/pragmatic-review-report-v1-impl-guide-20260823-1942.md#IMPL-01` | the published `## Quality gates` block and `python3 tools/lifecycle_gate_dispatch.py --root . --path <report> --execute` | none applied — the point is discharged by executing the two gates, and two independent mechanisms hold it: the whole-tree Python/Node quality block and the staged-role lifecycle gate over this report's own staged bytes | `cited, not covered` — both gates were executed and both are green: the whole Python block (suite `OK`; floors 91/83/83/86; `finding_guard.py check` ok; `skill_payload_budget.py` ok; `ruff format --check` 176 files formatted; `ruff check` all passed; `mypy` no issues in 13 source files; `shellcheck --severity=error` exit 0) and the whole Node block on Node 22 (`npm audit` policy, `npm run test`, `npm run test:coverage`, `npm run format:check`, `npm run lint` — every one exit 0). The staged gate was run with this report staged, per the CLAUDE.md rule that a gate whose input includes the round's own artifacts is measured with those artifacts staged. |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-01` | `docs/impl-guides/pragmatic-review-report-v1-impl-guide-20260823-1942.md#IMPL-01` | `tests/test_report_content_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiAgICAgICAgXCIjIyBGYWxzaWZpYWJpbGl0eSBzYW1wbGVzXCIsXG4gICAgICAgIFwiIyMgSGFuZG9mZlwiLFxuIiwibmV3IjoiICAgICAgICBcIiMjIEhvbGlzdGljIGF1ZGl0XCIsXG4gICAgfVxuKVxuIiwib2xkIjoiICAgIH1cbilcbiIsInRhcmdldCI6InRlc3RzL3Rlc3RfcmVwb3J0X2NvbnRlbnRfY29udHJhY3QucHkifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 6a2a13453ea274dc12932d5d5f43a1740d292f85 --owner integrator:cr01-canary --spec probe-cr01.json --overlay tests/test_report_content_contract.py --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --json` | match | `test_blocked_form_rejects_every_semantic_or_partial_substitute` |
| `PROBE-02` | `docs/impl-guides/pragmatic-review-report-v1-impl-guide-20260823-1942.md#IMPL-01` | `tests/test_report_content_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiAgICBlcnJvcnMuZXh0ZW5kKF9wcmVfYWRtaXNzaW9uX2ZpbmRpbmdzX2Vycm9ycyh0ZXh0KSlcbiIsIm5ldyI6IiAgICBlcnJvcnMuZXh0ZW5kKFxuICAgICAgICBmXCJwcmUtYWRtaXNzaW9uIGJsb2NrZWQgcmVwb3J0IGNvbnRhaW5zIHNlbWFudGljIHNlY3Rpb24ge2hlYWRpbmd9XCJcbiAgICAgICAgZm9yIGhlYWRpbmcgaW4gKFxuICAgICAgICAgICAgXCIjIyBQZXItY2FyZCB2ZXJpZmljYXRpb25cIixcbiAgICAgICAgICAgIFwiIyMgSG9saXN0aWMgYXVkaXRcIixcbiAgICAgICAgICAgIFwiIyMgRXhwZWN0ZWQgZWZmZWN0c1wiLFxuICAgICAgICApXG4gICAgICAgIGlmIGFueShsaW5lLnN0YXJ0c3dpdGgoaGVhZGluZykgZm9yIGxpbmUgaW4gdmlzaWJsZSlcbiAgICApXG4gICAgcmV0dXJuIGVycm9yc1xuIiwib2xkIjoiICAgIHJldHVybiBlcnJvcnNcbiIsInRhcmdldCI6InRlc3RzL3Rlc3RfcmVwb3J0X2NvbnRlbnRfY29udHJhY3QucHkifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 6a2a13453ea274dc12932d5d5f43a1740d292f85 --owner integrator:cr01-inertness --spec probe-cr01b.json --overlay tests/test_report_content_contract.py --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --json` | green-control | — |

## Architectural changes

None. The card is a pure deletion of an inert duplicate: `pre_admission_blocked_report_errors()`
now reaches those three headings through exactly one diagnostic path — the general
`PRE_ADMISSION_BLOCKED_ALLOWED_H2` refusal — instead of two. No mechanism was introduced, moved or
shared. PROBE-02's `green-control` is the measurement that the removed path was not carrying
anything.

## Warnings

None found in this card's scope. The only pattern worth naming is not a two-occurrence pattern but a
shape: a specialized diagnostic layered on top of a general one that already refuses the same input
produces a second error string and no second refusal. `PRE_ADMISSION_BLOCKED_ALLOWED_H2` remains
the single owner for disallowed H2 headings in the pre-admission blocked form.

## CLAUDE.md Changes Made

None, deliberately. The card introduces no architecture, shared mechanism, convention, module
pattern or gotcha, and it fixes no issue CLAUDE.md records — so there is nothing this card is
entitled to add or remove there. `CLAUDE.md` is also read on a mandatory invocation path, so a
speculative addition would spend context budget for no rule.

## Deviations from plan

1. **The implementation existed in the working tree at admission.** The card's edit to
   `tests/test_report_content_contract.py` was already present as an uncommitted change when this
   attempt began, and the operator's instruction for this round identifies that exact diff as the
   intended implementation of `docs/impl-guides/pragmatic-review-report-v1-impl-guide-20260823-1942.md#IMPL-01`.
   This report therefore does not claim to have authored it. What this attempt did author is the
   evidence: it re-read the guide and its source finding, confirmed the diff satisfies every DoD
   point, measured the guide's own reading (3 → 0), designed and ran two falsifiability probes, and
   ran the gates. The distinction matters for an independent verifier: the code is adopted, the
   verdict is earned.
2. **Probe spec files are ephemeral and are not retained in the repository.** `probe-cr01.json` and
   `probe-cr01b.json` were created at the repository root for the two `run-probes` invocations and
   removed afterwards, matching the established `.verify-probes/` convention in earlier reports of
   this repository, so that the tree carries no untracked file into the staged-role gate. The
   canonical `probe-payload:v1:` cells in `## Probe results` are the byte-exact replay evidence and
   are self-contained; the JSON spec files are not needed to reproduce either probe.
3. **The guide's wave 2 says "commit the immutable implementation artifact".** The result commit
   named above carries the card's code change only; this report is staged, role-gated and committed
   separately, so no report is included in the commit whose SHA it names.

## Failed / skipped cards

None. One card was attempted and one was implemented.

## Follow-up

- **Verify next:** in a fresh session run
  `/impl-verify docs/impl-guides/pragmatic-review-report-v1-impl-guide-20260823-1942.md docs/impl-guides/pragmatic-review-report-v1-impl-guide-20260823-1942-impl-report-20260824-2231.md`
  using this exact implementation-report path; never discover or substitute it.
- `/redo-code-review` is not warranted by a single-card deletion wave.

## Handoff

- Source: `docs/impl-guides/pragmatic-review-report-v1-impl-guide-20260823-1942.md`
- Scope: `docs/impl-guides/pragmatic-review-report-v1-impl-guide-20260823-1942.md#IMPL-01`
- State: `implemented`
- Evidence: `bf6308e6f70b675b6d8886325780e557bd32d9cd`; `python3 -m unittest tests.test_report_content_contract` (`Ran 141 tests`, `OK`); PROBE-01 `match`, PROBE-02 `green-control`
- Next: `/impl-verify docs/impl-guides/pragmatic-review-report-v1-impl-guide-20260823-1942.md docs/impl-guides/pragmatic-review-report-v1-impl-guide-20260823-1942-impl-report-20260824-2231.md`
