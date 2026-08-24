# Implementation Verification Report — the duplicate pre-admission heading diagnostic

**Delivery round:** `none` outside a Review Cycle
**Source:** `docs/impl-guides/pragmatic-review-report-v1-impl-guide-20260823-1942.md`, `docs/impl-guides/pragmatic-review-report-v1-impl-guide-20260823-1942-impl-report-20260824-2231.md`, `none`

## Verification moment
- **Date:** 2026-08-24 23:33:00
- **Branch:** `main`
- **Commit:** `ba744bed5ca48d6ed31da071b7e38e4f963acc13` — *docs: record the CR-01 implementation [IMPL-01]*
- **Impl guide:** `docs/impl-guides/pragmatic-review-report-v1-impl-guide-20260823-1942.md`
- **Implementation report:** `docs/impl-guides/pragmatic-review-report-v1-impl-guide-20260823-1942-impl-report-20260824-2231.md`
- **Goal doc:** none
- **First guide:** none
- **Parent cycle:** none
- **Severity floor:** low
- **Start profile:** default
- **Previous verification-chain head:** `none` — initial/full pass on this guide
- **Attempted cards:** `docs/impl-guides/pragmatic-review-report-v1-impl-guide-20260823-1942.md#IMPL-01` — explicit, no duplicate, none outside the guide, and equal to the guide's single initial target card
- **Source reports:** `docs/audits/pragmatic-review-report-v1.md`
- **Reviewer:** Claude (impl-verify skill), fresh independent no-history session carrying no implementation reasoning
- **Toolkit version:** 10.0.0
- **Reasoning tier applied:** Claude Code runtime. Both halves resolved, and both **read from this session's own harness launch record rather than asserted**: the model half is **Opus 5** (`claude-opus-5`, from an assistant record's `message.model`) and the effort half is **`xhigh`** (from that record's `effort`). Neither was inferred from a configuration default or an inherited setting, which is what `references/runtime-execution.md` Step 2 requires of a live value. The final implementing rung the 2231 implementation report records is card tier `standard`, Start profile `default`, `claude-opus-5` at `xhigh`; this verifier is therefore at a rung at least as strong as the implementing rung on both coordinates, and never `economy`.
- **Protected admission:** complete; `resolved_model=claude-opus-5`; `resolved_effort=xhigh`; `expected_base=ba744bed5ca48d6ed31da071b7e38e4f963acc13`; `no_history_run_id=aaf66a3a44245be4c`; `execution_owner=execution:aaf66a3a44245be4c`; `verdict_owner=verdict:aaf66a3a44245be4c`
- **Routing receipt:** source/open set — the exact guide, the exact implementation report, and `docs/audits/pragmatic-review-report-v1.md#CR-01`; open set read by `python3 references/finding_guard.py open` at admission — `open findings: 114 / 748`, in which `docs/audits/pragmatic-review-report-v1.md#CR-01` no longer appears because this guide plans it (the 2231 implementation report read `115 / 748` before its own commit landed). Route: default `full-staged-v2` staged-role plan and `full-no-cache-v2` guard reader; no V3 candidate arm requested or run, and no whole-block evidence reuse claimed — every gate below was executed by this session. Authority/capability: direct fresh protected verifier, `standard` class floor, final rung `claude-opus-5` at `xhigh`. Expected base `ba744bed5ca48d6ed31da071b7e38e4f963acc13`; started HEAD identical (`git rev-parse HEAD`), tree clean (`git status --porcelain` empty), so the recovery contract's fast-forward arm was never reached. Workspace: the shared primary checkout for reading and gates, plus one disposable managed worktree for the probe batch. Execution owner and verdict owner are both this fresh session; no writer owner is either. No fallback and no escalation fired.
- **Cost vector:** tokens `unavailable` and money `unavailable` from this runtime — the harness exposes no per-session counter to read, and a number is not invented for the row. Wall clock, all `time.monotonic` or shell-measured on a **contended** machine (the probe batch and the full Python suite overlapped by design, the probes running in a detached worktree rather than on this tree): probe batch 245.97 s for two specs and four command actions; full Python suite with this report staged 1,185.945 s of test time inside a 1,188 s gate step (`Ran 1750 tests`, `OK`), and a separate 1,209.428 s pre-staging control run of the identical command at the same HEAD before this report existed; Node suite 92,363 ms (`# duration_ms 92362.997101`) plus 37 s for `npm ci` and 24 s for native coverage. Coordination — 0 sub-agent launches, 0 handoffs, 0 waits, 0 retries; 1 managed-probe owner and 2 managed-probe child launches. Prompt/context bytes: this round writes only this report under `docs/impl-guides/`, which the live derivation over `families.json` reports as reaching **no** mandatory invocation-path family, so no context-budget ceiling is touched or re-floored.
- **Managed-probe capacity evidence:** one owner, two specs run serially. Limits `--max-live-owners 1`, `--max-managed-bytes 2000000000`, `--min-free-bytes 2000000000`. Conservative estimate 24,207,360 allocated / 21,341,168 logical bytes, `lfs_bytes` 0; method *"git ls-tree blob sizes rounded to filesystem allocation unit 4096, plus directory/.git overhead; repository line-ending config expands=False; CRLF worst case (every LF doubled) applied to 0 paths; $Id$ keyword worst case applied to 0 paths; working-tree-encoding worst case (four bytes per code point plus a byte-order mark) applied to 0 paths; 0 declared checkout filters neutralized per command (none), so every filtered path — a Git LFS pointer file included — materializes as its raw blob at exactly this size; sparse checkout enabled=False; 0 submodule entries counted as empty directories; live declared spec/overlay bytes, symlink targets, and parent directories rounded to filesystem allocation unit 4096"*, with `neutralized_filters` `[]`. Observed managed allocated bytes 0 → 23,666,688 and managed logical 0 → 21,385,182; free bytes 9,201,319,936 → 9,177,542,656. Live-owner concurrency: `live_owners_before` `[]`, `live_owners_after` `["verifier:cr01-headings"]` — 1 against a limit of 1, never 2. Result `"admitted": true`, `"refusal_reason": null`, `"allocation_created": true`; no refusal at any point, and `base_sha` came back `ba744bed5ca48d6ed31da071b7e38e4f963acc13`, the exact commit under test. Batch evidence: `specs_planned` 2, `specs_started` 2, `specs_skipped` 0, `children_started` 2, `children_without_validated_evidence` 0, `failed_child_attempts` 0, `restorations_verified` 2, `reset_count` 2, `reset_failures` 0, `grouped_fail_stop` false, `automatic_fallback_executed` false.
- **Managed-probe owner closeout:** one serial owner, `verifier:cr01-headings` → `{"clean": true, "lease_absent": true, "owner": "verifier:cr01-headings", "path": "/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/codex-managed-probe-worktrees-v1/e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e/verifier-03b29829b76636764c0fe593ad14c23d", "path_absent": true, "proof_error": null, "registration_absent": true}`.
- **Source-integrity evidence:** measured immediately before the probe batch and again after its owner-local closeout, with the same commands both times. Unchanged across the batch: `HEAD` `ba744bed5ca48d6ed31da071b7e38e4f963acc13`; tracked bytes 21,339,579; index entries 1,073; staged paths 0; refs 65 (`git for-each-ref`); local Git config lines 12 (`git config --local --list`); `git worktree list` 3 lines — the primary checkout plus **2 pre-existing foreign roots this round neither created, modified nor removed**; `impl-save/*` tags 0; `worktree-wf_*` branches 0; `head_tree` and `index_tree` both `13e403eac5fca242a17f9775a541f10b513a74e1`; `git diff HEAD` empty. The only difference between the two readings is this verifier's own two untracked probe-spec files, present before the batch and removed after it, leaving `git status --porcelain` empty and untracked files 0. No shared Git administration was touched: the probe route uses its own registry lease and per-command configuration only.
- **Final post-join global audit:** run after the single owner reached terminal closeout, so no peer could be live. `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills --assert-clean --json` → exit 0 with `"managed_path_count":0`, `"managed_registered_count":0`, `"allocated_bytes":0`, `"logical_bytes":0`, `"rows":[]`, `"violations":[]`, `"duplicate_owners":[]`, `"private_object_stores":[]`, `"registry_path_divergence":[]`.

## Protected independent admission

```json
{"admission_started_at":"2026-08-24T21:20:50.475Z","admitted_writer_rows":[{"final_head":"ba744bed5ca48d6ed31da071b7e38e4f963acc13","joined_at":"2026-08-24T21:19:35.833Z","owner":"writer:fbdceea4-0b80-457d-b64b-fb9988ee5328","terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"xhigh","accepted_model":"claude-opus-5","admitted_writer_owners":["writer:fbdceea4-0b80-457d-b64b-fb9988ee5328"],"execution_owner":"execution:aaf66a3a44245be4c","expected_base":"ba744bed5ca48d6ed31da071b7e38e4f963acc13","issued_at":"2026-08-24T21:20:50.475Z","no_history_run_id":"aaf66a3a44245be4c","verdict_owner":"verdict:aaf66a3a44245be4c"},"schema":"direct-protected-admission-v1","verifier_resolved_effort":"xhigh","verifier_resolved_model":"claude-opus-5"}
```

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 1 |
| ✅ Implemented | 1 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 4 |
| DoD points met | 4 (100%) |
| Tests required | 2 (the card's one unit and one integration scenario) |
| Tests existing | 2 (100%) |
| Tests passing | 1750 / 1750 Python (`Ran 1750 tests`, `OK`); 358 Node (354 pass / 0 fail / 0 cancelled / 4 skipped) |
| Falsifiability samples recorded | 1 of 1 walked cards |
| Branch coverage (changed files) | N/A by configuration — see `### Quality metrics` |
| Mutation score (changed files) | N/A as a scalar — two managed revert probes, both `match` |
| New findings (holistic audit) | 0 |

## Completion score: 100%

Calculate: (1 implemented × 1.0 + 0 partial × 0.5) / (1 total − 0 no longer needed) × 100 = 100%.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/pragmatic-review-report-v1-impl-guide-20260823-1942.md#IMPL-01` | verified | `bf6308e6f70b675b6d8886325780e557bd32d9cd`. Re-measured independently, not read from the implementation report: the guide's own reading `rg -n 'PRE_ADMISSION_BLOCKED_SEMANTIC_HEADINGS\|contains semantic section' tests/test_report_content_contract.py \| wc -l` returns `0` (emission value `3`), and `hasattr(module, 'PRE_ADMISSION_BLOCKED_SEMANTIC_HEADINGS')` is `False`. All three formerly specialized headings are still refused, each by the surviving general diagnostic and by nothing else — measured, one error string each: `['pre-admission blocked report contains a disallowed heading']`. A restored-duplicate differential over eight fixtures shows **0** acceptance decisions changed. Strongest independent test `python3 -m unittest tests.test_report_content_contract` (`Ran 141 tests`, `OK`, measured as the probe batch's own baseline twice). `SAMPLE-01` and `SAMPLE-02` both `match`, reddening exactly `test_blocked_form_rejects_every_semantic_or_partial_substitute` — and deliberately on the two headings the implementation report did **not** probe. |

## Verification chain

- Report under test: `docs/impl-guides/pragmatic-review-report-v1-impl-guide-20260823-1942-impl-report-20260824-2231.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/pragmatic-review-report-v1-impl-guide-20260823-1942-verify-report-20260824-2333.md`
- Attempted set: `docs/impl-guides/pragmatic-review-report-v1-impl-guide-20260823-1942.md#IMPL-01`
- Re-measured set: `docs/impl-guides/pragmatic-review-report-v1-impl-guide-20260823-1942.md#IMPL-01` — this is the initial/full pass, so there is no previously verified card to abstain on and no `not checked` row is owed
- Cumulative verified set: `docs/impl-guides/pragmatic-review-report-v1-impl-guide-20260823-1942.md#IMPL-01`

### Contract validation before any card was measured

Every clause below was checked before implementation meaning was read, and each failed closed on its own evidence rather than on prose in the report under test.

- **Committed and self-consistent.** The implementation report is committed at `ba744bed` (its adding commit, and this session's HEAD). Its `**Source guide:**` and its `## Handoff` `Source:` both name the exact guide argument, and its single `## Card results` ref `…-20260823-1942.md#IMPL-01` belongs to that guide.
- **Goal tuple.** Outside a Review Cycle, so the five-value package is `none` / `none` / `none` / `low` / `default`. The guide states `**Severity filter:** low` and `**Start profile:** default`; the implementation report states Goal doc `none`, First guide `none`, Parent cycle `none`, Severity floor `low`, Start profile `default`. They agree, and no successor migration was needed or attempted.
- **Attempted set.** Explicit (`**Attempted card subset:**`), one ref, no duplicate, nothing outside the guide, and equal to all initial target cards — the guide defines exactly one card.
- **Chain head.** The implementation report names `Previous verification-chain head: none`, which is correct for a first pass; no prior verification report for this guide exists in `git ls-files`.
- **Git ancestry, not filenames.** The guide's adding commit is `1172a18460e494d769e1b80b020bb46c15efab13` (2026-08-23 19:50:07 +0200); the implementation report's is `ba744bed5ca48d6ed31da071b7e38e4f963acc13` (2026-08-24 23:18:59 +0200). `git merge-base --is-ancestor 1172a184 ba744bed` exits 0, so the report commit is strictly newer on the graph rather than by name or mtime. The card's own result commit `bf6308e6f70b675b6d8886325780e557bd32d9cd` (22:30:38 +0200) sits between them and is an ancestor of HEAD.

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `SAMPLE-01` | `docs/impl-guides/pragmatic-review-report-v1-impl-guide-20260823-1942.md#IMPL-01` | `tests/test_report_content_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgXCIjIyBGYWxzaWZpYWJpbGl0eSBzYW1wbGVzXCIsXG4gICAgICAgIFwiIyMgSGFuZG9mZlwiLFxuICAgICAgICBcIiMjIFBlci1jYXJkIHZlcmlmaWNhdGlvblwiLFxuICAgIH1cbilcbiIsIm9sZCI6IiAgICAgICAgXCIjIyBGYWxzaWZpYWJpbGl0eSBzYW1wbGVzXCIsXG4gICAgICAgIFwiIyMgSGFuZG9mZlwiLFxuICAgIH1cbilcbiIsInRhcmdldCI6InRlc3RzL3Rlc3RfcmVwb3J0X2NvbnRlbnRfY29udHJhY3QucHkifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref ba744bed5ca48d6ed31da071b7e38e4f963acc13 --owner verifier:cr01-headings --spec verify-probe-a.json --spec verify-probe-b.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --json` | match | `test_blocked_form_rejects_every_semantic_or_partial_substitute` |
| `SAMPLE-02` | `docs/impl-guides/pragmatic-review-report-v1-impl-guide-20260823-1942.md#IMPL-01` | `tests/test_report_content_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgXCIjIyBGYWxzaWZpYWJpbGl0eSBzYW1wbGVzXCIsXG4gICAgICAgIFwiIyMgSGFuZG9mZlwiLFxuICAgICAgICBcIiMjIEV4cGVjdGVkIGVmZmVjdHNcIixcbiAgICB9XG4pXG4iLCJvbGQiOiIgICAgICAgIFwiIyMgRmFsc2lmaWFiaWxpdHkgc2FtcGxlc1wiLFxuICAgICAgICBcIiMjIEhhbmRvZmZcIixcbiAgICB9XG4pXG4iLCJ0YXJnZXQiOiJ0ZXN0cy90ZXN0X3JlcG9ydF9jb250ZW50X2NvbnRyYWN0LnB5In0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref ba744bed5ca48d6ed31da071b7e38e4f963acc13 --owner verifier:cr01-headings --spec verify-probe-a.json --spec verify-probe-b.json --max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 2000000000 --json` | match | `test_blocked_form_rejects_every_semantic_or_partial_substitute` |

Both rows are one `run-probes` batch under a single serial owner at the exact 40-character commit under
test, with no overlay and no staged input: the tree was clean and `head_tree` equalled `index_tree`, so
the probes measured committed bytes rather than a staged variant of them. `SAMPLE-01`'s child reported
`baseline_ran` `141` and `ran` `141`; `SAMPLE-02`'s the same, so each mutation was measured against a
collected baseline rather than against a collapsed one. `restore_verified` is `true` for both, and the
batch counted `restorations_verified` 2 with `reset_failures` 0. Both selections came back
`"selected_route":"full-singleton"` with `"reason":"default-route-omitted"` — no grouping arm was
requested, so each probe is one mutation, one command and one predicted set. The two spec files named
in `Command` were created at the repository root for the batch and removed immediately after it; the
canonical `probe-payload:v1:` cells above are the byte-exact replay evidence and are self-contained,
and each was independently round-tripped through `decode_probe_payload` and preflighted with
`replay_payload_errors` against the committed target, which reported the old text present verbatim
exactly once and the replacement non-inert.

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/pragmatic-review-report-v1-impl-guide-20260823-1942.md#IMPL-01` | 3 — the three `subTest` case identities the card's hunk creates in `test_blocked_form_rejects_every_semantic_or_partial_substitute`: `semantic heading ## Per-card verification`, `semantic heading ## Holistic audit`, `semantic heading ## Expected effects` | 2 — `S = ceil(sqrt(3)) = 2`; route `full-singleton` (no `grouping_route` supplied, so `G = C = 2` singleton groups, `F = 0`, one measured baseline each, 4 command actions total, no pilot and no inherited baseline); selected identities `semantic heading ## Per-card verification` (`SAMPLE-01`) and `semantic heading ## Expected effects` (`SAMPLE-02`), chosen because they are the two the implementation report's own `PROBE-01` did not exercise | `tests/test_report_content_contract.py` `PRE_ADMISSION_BLOCKED_ALLOWED_H2` widened by one member so the surviving general guard can no longer refuse that heading — `SAMPLE-01` adds `"## Per-card verification"`, `SAMPLE-02` adds `"## Expected effects"`; byte-exact payloads in `## Probe results` | `test_blocked_form_rejects_every_semantic_or_partial_substitute` for each, measured as this run's baseline set difference and equal to each prediction | byte-identical — `restore_verified` `true` for both children, `restorations_verified` 2, `reset_failures` 0, and the post-batch source reading is byte-for-byte the pre-batch one |

---

## Per-card verification

### IMPL-01 — Remove the duplicate pre-admission semantic-heading diagnostic ✅

**Status:** The duplicate constant and its `errors.extend` loop are gone from the parser, all three
formerly specialized headings are still refused through the one surviving general diagnostic, and no
acceptance decision moved for either report form.

**DoD checklist:**

- [x] **The removed symbol and duplicate diagnostic text no longer occur in the parser source** — the
  guide's own reading returns `0` against an emission value of `3`. Re-derived two ways rather than
  one: the textual reading, and an import-level one (`hasattr(module,
  'PRE_ADMISSION_BLOCKED_SEMANTIC_HEADINGS')` is `False`), because a textual reading alone cannot tell
  a deleted binding from a renamed one. The symbol still appears in the three committed lifecycle documents that
  describe the removal — the source report, the guide and the implementation report, and now this
  report as a fourth — and that is correct rather than a miss: none of them is parser source, and the
  guide's reading is scoped to `tests/test_report_content_contract.py` alone, so none of them can move
  it. The deletion landed in `bf6308e`, 11 insertions and 14
  deletions in `tests/test_report_content_contract.py` and nothing else.
- [x] **Each formerly specialized heading is still refused through the existing disallowed-heading
  diagnostic** — measured directly against the module, not inferred. For a canonical blocked fixture
  carrying each heading in turn, `pre_admission_blocked_report_errors` returns exactly
  `['pre-admission blocked report contains a disallowed heading']`: one error, from the general guard
  at the `PRE_ADMISSION_BLOCKED_ALLOWED_H2` membership test, and the string
  `contains semantic section` appears in none of the three results. `SAMPLE-01` and `SAMPLE-02` then
  falsify the claim from the other side for two of the three headings — widening the allow-list by
  exactly that one member reddens `test_blocked_form_rejects_every_semantic_or_partial_substitute`,
  so the refusal is load-bearing rather than incidental.
- [x] **A canonical pre-admission-blocked report and a valid direct-admission report retain their
  current acceptance behaviour** — measured on both sides. Blocked side: the canonical fixture returns
  `[]`, and a differential that restores the deleted loop in memory and re-runs eight fixtures
  (canonical, each heading alone, all three together, a semantic recommendation, a bad marker, and a
  non-blocked card outcome) changes **0** acceptance decisions; the removed loop could only ever
  append a second string to a list that was already non-empty, because all three headings are outside
  `PRE_ADMISSION_BLOCKED_ALLOWED_H2` by construction. Direct side: the canonical direct-admission
  fixture returns `[]` from both `direct_protected_admission_report_errors` and
  `verification_admission_report_errors`, and it never reached the deleted code at all —
  `verification_admission_report_errors` routes to the blocked parser only when the blocked marker is
  present, and it is not.
- [x] **Focused contract tests, the full repository quality block, and the staged lifecycle gate
  pass** — see `### Quality gates` below. All three were executed by this session with this report
  staged; none was carried forward from the implementation report's run.

**Tests:**

- Unit: ✅ the card's scenario exists and is exercised for all three headings, not one —
  `PreAdmissionBlockedVerificationReportsTests.test_blocked_form_rejects_every_semantic_or_partial_substitute`
  now generates one case per heading, and
  `test_canonical_pre_admission_block_passes_and_normal_reports_stay_direct` holds the accepted side.
- Integration: ✅ `python3 -m unittest tests.test_report_content_contract` → `Ran 141 tests`, `OK`
  (measured twice as the probe batch's own baselines), and
  `python3 references/finding_guard.py check --root . --base HEAD` run with this report staged.
- E2E: N/A — the card is a parser-internal deletion with no runtime surface.

**Edge cases:**

- ✅ *`## Expected effects`, `## Per-card verification` and `## Holistic audit` each remain forbidden
  H2 headings even though their specialized diagnostic is gone* — all three measured refused above,
  and two of the three additionally protected by a `match` probe.
- ✅ *The removal changes no parser result for a canonical blocked report or a valid direct-admission
  report* — 0 acceptance changes across the eight-fixture differential, and `[]` from both direct
  parsers.

**Architecture:** ✅ The change is confined to `tests/test_report_content_contract.py`, exactly the
one file the card's `#### Scope` names, with no new file and no dependency. It removes a second
diagnostic path rather than adding a mechanism, leaving `PRE_ADMISSION_BLOCKED_ALLOWED_H2` as the
single owner of disallowed H2 refusal in the blocked form — the direction CLAUDE.md asks for when it
says every identity parser consumes one representation.

**Notes — the implementation report's `green-control`, followed up.** The 2231 report's `## Card walk`
dispositions DoD 1 as `green-control`: restoring the deleted diagnostic byte-exactly reddened nothing,
which the worker protocol requires be marked as a non-satisfied assertion gap for independent verifier
follow-up and never as a pass. The implementer marked it correctly and invited this follow-up. This
verifier's answer, with the measurement behind it: **no assertion is owed, and none should be added.**
Restoring the duplicate cannot redden a behavioural test because it changes no behaviour — that is the
finding, not a gap in coverage of it, and the eight-fixture differential above is the direct proof
(0 acceptance decisions move). An assertion pinning the *absence of a source symbol* would guard a
text property rather than a behaviour, and it is precisely the class of machinery `CR-01` was raised
to remove; adding it would re-spend the cost the card just recovered. The regression is not
unobservable either: `CR-01`'s own expected effect reads
`rg -n 'PRE_ADMISSION_BLOCKED_SEMANTIC_HEADINGS\|contains semantic section' tests/test_report_content_contract.py \| wc -l`,
which returns `3` again the moment the duplicate comes back, and `outcome-review` re-reads that cell.
So the observable is carried by an existing, executable lifecycle mechanism — `cited, not covered`
rather than uncovered. No `IV-nn` is emitted for it, and the reasoning is recorded here rather than
left as silence.

---

## Holistic audit

### Consistency across cards — ✅

One card, one workstream, one file, so no cross-card conflict is structurally possible. Nothing shared
(utils, types, middleware) was introduced or touched, and no duplication was added: the round's net
effect on the repository is 11 insertions and 14 deletions in a single module.

### Regressions — ✅

The full Python suite and the full Node suite both ran whole, in both languages, with this report
staged — the CLAUDE.md rule that an agent running only its own language's block will commit the
other's breakage applies here even though the card touched Python only, because the two suites read
each other's files. Results in `### Quality gates`. The staged run was preceded by a **pre-staging control**: the
identical `python3 -m coverage run --branch -m unittest discover -s tests -t .` at this same HEAD
*before this report existed on disk*, which returned `Ran 1750 tests in 1209.428s`, `OK`. That control
is what makes the staged run's `OK` mean something — without it, a green staged run cannot distinguish
"the tree was already green" from "this report happens not to have broken it", and a red one cannot
be attributed. Both are green and both ran 1750 tests, so this round introduces no regression and this
report introduces none either. No previously `verified` card exists to downgrade:
this is the first verification of this guide, so no `IV-nn` regression row is owed, and none is
emitted. The build has no compile step beyond import; `ruff`, `mypy` and `shellcheck` are recorded
below.

### Missed aspects — ✅

`docs/audits/pragmatic-review-report-v1.md` declares exactly one finding, `CR-01`, and its
`## Additive recommendations found and dropped` section reads `none`. The guide made that one finding
one card at the `low` floor, so nothing was filtered out by severity and nothing from the source
report was skipped. The report's `## Priced and kept` table lists three subjects the reviewer
deliberately retained — the direct staged-report admission parser, the B5 context-budget fixture, and
the producer-facing short form — and this round touched none of them, which is the correct outcome:
they were priced and kept, not deferred. No new problem was introduced by the implementation itself;
the two mutation probes are the evidence that the surviving path still refuses.

### Implementation cleanliness — ✅

No debug or WIP code, no commented-out code kept "for later", and no TODO/FIXME/XXX marker in the
added lines — the additions are three heading string literals and a generator wrapper. The commit
message is a real one naming the card, the source finding and the guide, and no separate WIP commit
was left behind. Documentation was correctly **not** updated: `CLAUDE.md` records no issue this card
fixes and gains no convention from it, and the implementation report says so explicitly rather than
adding a speculative paragraph to a file on every skill's mandatory invocation path. The two probe
spec files this verifier created were removed before staging, so the tree carries no untracked file
into the staged-role gate. No documentation went stale either, which was measured rather than assumed: a sweep for the
removed symbol and its diagnostic string across `references/*.py`,
`tests/test_runtime_execution_contract.py` and `impl-verify/SKILL.md` returns nothing, and the two
places that *describe* the blocked form (`references/runtime-execution.md` → `### Pre-admission
blocked disposition` and `impl-verify/SKILL.md` → `## PRE-ADMISSION BLOCKED FORM`) state the
behaviour — which headings are allowed — rather than naming the deleted constant, so both remain
accurate. No migration exists to reverse.

### Quality metrics — ✅

`references/quality-feedback-loop.md`'s hierarchy resolves to *coverage only* here: the repository
configures `coverage` and publishes four floors, and configures no mutation tool — the managed revert
probes are this repository's mutation evidence instead, and two were run.

Branch coverage on the changed file is **N/A by configuration, not by omission**: `pyproject.toml`
sets `[tool.coverage.run] source = ["tools", "references"]`, so `tests/test_report_content_contract.py`
is outside the measured scope by design and `--include` on it reports no data. That is worth naming
rather than hiding — CLAUDE.md's own warning applies, that this block answers whether a line executed
and never whether anything would notice if it stopped working, which is exactly why the falsifiability
samples above rather than a coverage number are what protect this card. The four published floors were
measured on this exact tree and are recorded below.

### Security & performance of new code — ✅

Nothing applicable is introduced. The change adds no input, no endpoint, no authentication or
authorization path, no query, and no loop or retry. Its one behavioural effect is to remove a list
append, so the parser does strictly less work on the refusal path than before. The three added string
literals are compile-time constants compared against reader-visible lines, not user-controlled data
reaching an interpreter.

### Quality gates — both blocks, whole, with this report staged

| Gate | Result |
|---|---|
| `python3 -m coverage run --branch -m unittest discover -s tests -t .` | rc 0 — **`Ran 1750 tests in 1185.945s`, `OK`**, with Node 22 (`v22.22.3`) first on `PATH`. The count is itself the evidence that the right Node was selected: this suite reports a lower count on ambient Node 26 while still printing `OK`. 1750 is also the number the implementation report counted at `6a2a134`, so the round added and lost no test method, exactly as it said |
| four coverage floors (91 / 83 / 83 / 85) | rc 0 / rc 0 / rc 0 / rc 0 — measured 91% / 83% / 83% / 86% against floors 91 / 83 / 83 / 85. The first three sit **exactly on** their floors, so any statement not covered by the round's own suite would have breached rather than merely narrowed them |
| `python3 references/finding_guard.py check --root . --base HEAD` | rc 0 — `finding guard: ok (748 findings, 513 cards, 114 open); 714 artifacts in scope, 714 Git-visible, 1 changed since the base`. The one changed artifact is this report and nothing else. Open stays at the 114 read at admission: this verification emits no finding, and `#CR-01` had already left the open set when this guide planned it |
| `python3 tools/skill_payload_budget.py` | rc 0 — `total: 468823 B`, `largest: design-prototype (43942 B)` against a 33,000 B target and a 50,000 B hard cap. The single over-target entry is the recorded `design-prototype` exemption with its measurement, and the tool did not report it stale |
| `python3 -m ruff format --check .` / `python3 -m ruff check .` | rc 0 / rc 0 — `176 files already formatted`; `All checks passed!` |
| `python3 -m mypy` | rc 0 — `Success: no issues found in 13 source files` |
| `shellcheck --severity=error` over tracked `*.sh` | rc 0 — no diagnostic across the 8 tracked `*.sh` files. The exit code is read from `${PIPESTATUS[1]}`, not from `$?` after the pipe, which is the CLAUDE.md gotcha that once reported a red gate here as green |
| `npm ci` / `npm audit` policy | rc 0 / rc 0 — `npm ci` clean in 37 s; raw `npm audit` exited 0 with its stdout, stderr and exit status each preserved to a file and handed to the policy checker, which reported `npm audit policy accepted 0 advisory paths with 0 approved exceptions.` |
| `npm run test` | rc 0 — `# tests 358` / `# pass 354` / `# fail 0` / `# cancelled 0` / `# skipped 4` / `# duration_ms 92362.997101` |
| `npm run test:coverage` | rc 0 — receipt `{"schema":"design-prototype/node-coverage-receipt/v1","status":"passed","tests":358,"evidence_digest":"sha256:d1c0e5568db5ec060a7d3ba80d3b6768b9aacd7bfe87f256b94be3b1483d5de6","evidence_bytes":98025}` on Node 22, the mandatory major for a comparable native-coverage measurement |
| `npm run format:check` / `npm run lint` | rc 0 / rc 0 — `All matched files use Prettier code style!`; `eslint --max-warnings=0` silent |
| `python3 tools/lifecycle_gate_dispatch.py --root . --path <this report> --execute` | rc 0 — route `full-staged-v2`, disposition `full`, running the complete eight-reader Markdown union (`lossless`, `markdown-finding-reader`, `markdown-falsifiability-reader`, `markdown-goal-reader`, `markdown-lightweight-reader`, `markdown-report-reader`, `markdown-review-cycle-reader`, `markdown-runtime-reader`) over the one staged path, this report. **This is the last command run before the commit and it gates the commit itself:** it is executed over the exact bytes committed, after every cell in this table was filled in, and a non-zero result stops the commit rather than being written up as a caveat |

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|

No target `IV-nn` finding is emitted. The table is written empty rather than omitted because an absent
section and a section nobody wrote read identically, and those are the two states a later reader must
be able to tell apart. The one candidate this pass considered — the implementation report's
`green-control` on DoD 1 — is dispositioned with its measurement in `### IMPL-01 — …` above: the
restored duplicate changes no behaviour, so no behavioural assertion can exist for it, and the
regression remains observable through `CR-01`'s own expected effect, which `outcome-review` re-reads.

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|

No row is owed: this report emits no finding, and a row here without a finding above would claim an
effect for work nobody planned.

## Recommendation

- ✅ **Implementation complete** — cumulative closure covers the guide's only target card
  (`#IMPL-01`, `verified`), no target `IV-nn` is open against this guide, and both language blocks
  plus the staged lifecycle gate are green on this exact tree with this report staged.

## Suggested CLAUDE.md Updates

None. The card introduces no architecture, shared mechanism, convention or gotcha, and resolves no
Known Issue that CLAUDE.md records, so there is nothing this round is entitled to add or remove there.
`CLAUDE.md` is read on every skill's mandatory invocation path, so a speculative addition would spend
context budget on no rule — the same reasoning the implementation report gave, re-derived here rather
than inherited.

## Handoff
- Source: `docs/impl-guides/pragmatic-review-report-v1-impl-guide-20260823-1942.md`, `docs/impl-guides/pragmatic-review-report-v1-impl-guide-20260823-1942-impl-report-20260824-2231.md`, `none`
- Scope: `docs/impl-guides/pragmatic-review-report-v1-impl-guide-20260823-1942.md#IMPL-01`
- State: `verified`
- Evidence: `bf6308e6f70b675b6d8886325780e557bd32d9cd` for the card and `ba744bed5ca48d6ed31da071b7e38e4f963acc13` for the verified tree; both documented gate blocks run whole with this report staged — `python3 -m coverage run --branch -m unittest discover -s tests -t .` → `Ran 1750 tests in 1185.945s`, `OK`; four coverage floors rc 0 at 91 / 83 / 83 / 86; `python3 references/finding_guard.py check --root . --base HEAD` → `ok (748 findings, 513 cards, 114 open); 714 artifacts in scope, 714 Git-visible, 1 changed since the base`; `npm run test` → `# tests 358` / `# pass 354` / `# fail 0` / `# skipped 4`; `ruff`, `mypy`, `shellcheck`, `npm audit` policy, `npm run test:coverage`, `npm run format:check` and `npm run lint` all rc 0; and the staged-role dispatch green over the committed bytes. Two revert probes were executed independently under the mandated `run-probes` CLI at the exact 40-character commit under test, both `match`, with capacity, closeout, source-integrity and post-join audit evidence recorded above. The strongest single independent test of this round's substance is `python3 -m unittest tests.test_report_content_contract.PreAdmissionBlockedVerificationReportsTests.test_blocked_form_rejects_every_semantic_or_partial_substitute`, which both `SAMPLE-01` and `SAMPLE-02` redden from the exact commit under test, and which no count-based floor in the module can replace
- Next: `none`
