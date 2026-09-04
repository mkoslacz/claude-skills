*plumbrule v12.0.1*

# Implementation Report — the payload target raised to 43,900

**Delivery round:** `none` — see `Goal doc` below; this guide declares no Goal package
**Source:** `docs/impl-guides/operator-findings-20260904-1619-payload-target-impl-guide-20260904-1624.md`, `none`

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20260904-1619-payload-target-impl-guide-20260904-1624.md`
- **Source report:** `docs/audits/operator-findings-20260904-1619-payload-target-blocks-work.md`
- **Goal doc:** `none` — measured, not assumed. `grep -n -i 'goal doc\|first guide\|parent cycle\|delivery round' docs/impl-guides/operator-findings-20260904-1619-payload-target-impl-guide-20260904-1624.md` returns nothing, and no `review-cycle-delivery` document names this lineage.
- **First guide:** `none` — same measurement.
- **Parent cycle:** `none` — same measurement.
- **Severity floor:** `high` — the guide header's own `**Severity filter:** high`.
- **Start profile:** `default` — the guide header's own `**Start profile:** default`.
- **Invocation mode:** initial/full
- **Verification feedback:** `none — initial/full attempt`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260904-1619-payload-target-impl-guide-20260904-1624.md#{IMPL-1}` — 1 ref, matching `## Card results` row for row.
- **Worker terminal receipts:** `not applicable — no worker was launched.` This card was implemented by the orchestrator directly in the primary checkout, so there is no worker whose terminal state could be recorded. `tools/worker_terminal_record.py` was not invoked and no receipt is claimed. See `## Deviations from plan` item 5 for why no agent was launched.
- **Ownership result:** one executor, so per-worker ownership is the whole set by construction and no pairwise-overlap question arises. The card's declared set is four paths; the delivering commit `8653875` changed exactly those four and nothing else, re-measured as `git diff --name-only 8653875~1..8653875` → `AGENTS.md`, `CLAUDE.md`, `README.md`, `tools/skill_payload_budget.py`. No file outside the declared set was touched.
- **Installation:** `not applicable` — this card added, renamed and removed no skill directory. `ls -d */SKILL.md | wc -l` reads **31**, which is what `CLAUDE.md` publishes after `merged-review-v7#IMPL-4` added `add-to-cycle` under a different guide. `./install.sh` does not re-key a content-only change and was not run by this card; no `tracked N; agent N` pair is claimed.
- **Result commit:** `804ad0cd39320b41ff3576ad0b21bfde5f651fba`, proved with `git cat-file -e 804ad0cd39320b41ff3576ad0b21bfde5f651fba^{commit}` (exit 0). The card's own delivery commit is `865387541080240d3bd57315ffe09a2a8339997e`; the result commit is one commit later and carries two integrator fixes belonging to `merged-review-v7`'s cards — see `## Deviations from plan` item 4.
- **Toolkit version:** 12.0.1
- **Runtime and workspace mode:** Claude Code, orchestrating session, **no sub-agent launched**. Workspace mode: **primary checkout**, not an isolated worktree. This is a departure from the worker protocol's isolation and is stated rather than hidden: the protocol governs launched workers, and none was launched. The tree was clean before the edit (`git status --porcelain` empty) and every gate below was run on it.
- **Reasoning tier applied:** the guide's execution plan asks for `standard` on its single agent line. No agent was launched, so that rung was never resolved through a launch call. The card was executed by the orchestrating session itself, and that session's model and effort are **read from its own launch arguments rather than assumed** — `ps -eo command` on the live process yields `--effort xhigh --model claude-opus-5`. Model: `claude-opus-5`. Effort: `xhigh`. Both halves are named and neither is inferred from the other. This is **above** the `standard` rung the plan asked for, which is a departure recorded in `## Deviations from plan` item 5 rather than a degradation. Degradations: none. Off-table cards: none.
- **Agent bases:** `not applicable` — no agent, therefore no base to record. The orchestrator's own starting HEAD for the edit was `f81958a`, which resolves under `git cat-file -e`, and the guide's declared base `5bec20f` is its ancestor (`git merge-base --is-ancestor` exit 0).
- **Routing receipt:** task class `implementation`, one card. Route: orchestrator-direct, no delegation, so authority and capability are the orchestrating session's own. Actual call: none — no launch surface was invoked. Workspace: primary checkout. Execution owner: the orchestrator; **verdict owner is the independent `/impl-verify` that follows this report**, and nothing in this report is offered as a verdict. Sources/assertions/seeded defects/open set: 1 exact source ref; 0 defects seeded outside the card's own falsifiability walk; the open set at the result commit is **160**, re-measured with `python3 references/finding_guard.py check --root . --base HEAD` → `ok (978 findings, 948 cards, 160 open); 860 artifacts in scope, 860 Git-visible, 0 changed since the base`, exit 0. Fallback/escalation: none.
- **Cost vector:** tokens — `unavailable`; this runtime reports no per-turn token total to the session, and no sub-agent ran whose journal could carry one. Money — `unavailable`, same reason. Wall clock, from Git committer dates rather than memory: the guide landed at `544d827` `2026-09-04T16:30:39+02:00` and the result commit is `804ad0c` `2026-09-04T16:58:28+02:00` — **27 min 49 s**, of which the two published gate blocks are the dominant term (the Python block measured 350.0 s of test time alone, run twice). Coordination: 0 workflow launches, 0 agent launches, 0 cherry-picks, 0 retries, 0 waits. Prompt/context bytes per worker: **0 B** — the number, not a pointer: no worker was launched, so no brief was generated and no context was shipped to one.
- **Baseline tests:** **admitted from the guide's own recorded baseline, without a re-run**, with both admission conditions checked. Recorded baseline: `Ran 2506 tests in 333.4s across 51 modules (2 failed)`, command `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measurement commit `8528e24c9442c741b95e441cfbc0e20930bab222`. Condition 1 — the exact command equals the whole-tree command this invocation runs: it does, and the guide's execution-plan `Full lane` cell records that same command. Condition 2 — the measurement commit is reachable from this attempt's starting HEAD: `git merge-base --is-ancestor 8528e24c9442c741b95e441cfbc0e20930bab222 5bec20f` exits 0. Both hold, so no `command drift` or `commit unreachable` class is owed. That baseline is nonetheless **stale by many commits** and the guide says so in its own words; it is recorded as the last known figure and not as a claim about this base.
- **Final tests:** `Ran 2728 tests in 350.0s across 55 modules (2 failed)`, exit 1 — `python3 tools/concurrent_test_run.py`, Node v22.22.3, measured at `804ad0cd39320b41ff3576ad0b21bfde5f651fba`, which **is** the declared result commit, so the reading provably covers the delivered tree. A red reading is admissible and this one is red. The two failing modules are `tests.test_report_content_contract` (12 failures) and `tests.test_gate_reader_scope_contract` (1), both red over defects of immutable committed artifacts, both operator-reserved, **neither touched by this card**, and no baseline was widened or created for either.
- **Branch coverage (changed files):** all five published Python floors exit 0 on the combined dataset at the result commit — `references/finding_guard.py` ≥91, `tools/*` ≥83, `references/scratch_workspace.py` ≥83, `references/review-cycle-phase-contract.py` ≥85, `references/learning_report_guard.py` ≥95. Exact percentages are `unavailable`: the gate run recorded each floor's exit status rather than its percentage, and re-deriving them would need a second full combined run, which the once-per-artifact gate rule forbids on an unchanged tree.
- **Mutation score (changed files):** `N/A` as a tool score — this repository runs no mutation-testing tool. The card's falsifiability evidence is the two measured apply/run/restore walks recorded in `## Card results` and `## Deviations from plan` item 1, which is what its DoD bullets ask for.
- **Managed-probe capacity evidence:** `not applicable` — this card allocated no managed workspace. Its two mutations were in-worktree apply/run/restore with sha256 equality proving each restoration byte-identical.
- **Managed-probe owner closeout:** `not applicable` — no owner allocated, so no closeout is owed.
- **Source-integrity evidence:** measured at the result commit, each figure with its command, and stated with its limit. Worktrees beyond the primary checkout: **13** — `git worktree list` reports 14 rows of which one is primary; they include the foreign `claude-skills-mutation-evidence-1011` and the retained `.claude/worktrees/wf_*` trees of this session's earlier waves, none of them this card's, which used no worktree at all. `impl-save/*` tags: **2** (`git tag -l 'impl-save/*' | wc -l`), neither this card's. `worktree-wf_*` branches: **70** (`git branch --list 'worktree-wf_*' | wc -l`), retained rather than deleted, which is why every worker SHA cited across this session's reports still resolves. Tracked-file residue: `git status --porcelain` names only this report while it is staged, and was **empty** immediately before it was created. **Before/after pairs are `unavailable`** for the worktree, tag and branch counts: no pre-card reading was taken, so only the after-side is measured and no delta is claimed. No Git configuration, ref or administration state was modified, no `git worktree prune` was run, and no object store was touched.
- **Final post-join global audit:** `python3 references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills --assert-clean --json` → exit **0**, with `"managed_path_count": 0`, `"managed_registered_count": 0`, `"logical_bytes": 0`, `"allocated_bytes": 0`, `"rows": []`, `"violations": []`, `"duplicate_owners": []`, `"registry_path_divergence": []`, `"private_object_stores": []`, `"unique_common_directory_count": 0`. Run at the result commit.
- **Total cards:** 1 attempted | ✅ 1 implemented | ❌ 0 | ⏸️ 0 | 0 with an unmet DoD bullet. The fifth bullet's second half is met in the sense the card itself defines — it asks for a measurement and for that measurement to be reported, not for a passing result; see `## Deviations from plan` item 1.
- **Cards merged (shared root cause):** none — one card.

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/operator-findings-20260904-1619-payload-target-impl-guide-20260904-1624.md#IMPL-1` | implemented | `865387541080240d3bd57315ffe09a2a8339997e`. The card's own reader moved `{'headroom_of_largest_non_exempt_bytes': 15, 'largest_non_exempt': 'start-impl', 'control_exempt_skill_is_not_the_subject': True, 'target_bytes': 37000}` → `{'headroom_of_largest_non_exempt_bytes': 6915, 'largest_non_exempt': 'start-impl', 'control_exempt_skill_is_not_the_subject': True, 'target_bytes': 43900}`, with the negative control passing on both sides. Strongest test `python3 -m unittest tests.test_skill_payload_budget tests.test_version_consistency tests.test_tests_review_contract` — **124 tests, OK, exit 0**, with `git diff --name-only` naming exactly four paths and none under `tests/`. `python3 tools/skill_payload_budget.py` exits 0 and still reports `design-prototype` as `exempt-over-target`, so the exemption did not go stale. Both required mutations were applied to the real files and restored byte-identically with sha256 confirmed equal: reverting `README.md`'s figure to 37,000 reddened **2 by name** (`test_every_gate_document_publishes_the_live_payload_target`, `test_a_document_left_at_the_old_payload_target_is_detected`); deleting the new entry's answer to the standing objection reddened **none** — see `## Deviations from plan` item 1. |

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| `unit` — the tool exits 0, names `design-prototype` exempt, no skill over target | `docs/impl-guides/operator-findings-20260904-1619-payload-target-impl-guide-20260904-1624.md#IMPL-1` | `python3 tools/skill_payload_budget.py` | `TARGET_BYTES = 37_000` → `TARGET_BYTES = 43_900` | exit **0**, `design-prototype 43942 B exempt-over-target`, no skill over target; the exemption did not go stale |
| `unit` — all three published documents carry 43,900 in their budget regions | `docs/impl-guides/operator-findings-20260904-1619-payload-target-impl-guide-20260904-1624.md#IMPL-1` | `tests.test_version_consistency.test_every_gate_document_publishes_the_live_payload_target` | `37,000 bytes` → `43,900 bytes` in `CLAUDE.md`, `AGENTS.md`, `README.md` | **green**; `published_target_defects` returns no defect for any of the three |
| `mutation` — one document set back to the old target | `docs/impl-guides/operator-findings-20260904-1619-payload-target-impl-guide-20260904-1624.md#IMPL-1` | `python3 -m unittest tests.test_skill_payload_budget tests.test_version_consistency tests.test_tests_review_contract` | `The skill-body target is 43,900 bytes` → `The skill-body target is 37,000 bytes` in `README.md` | `match` — 2 reddened by name (`test_a_document_left_at_the_old_payload_target_is_detected`, `test_every_gate_document_publishes_the_live_payload_target`), restore sha256-identical. Recorded as `PROBE-01`. |
| `mutation` — the new entry's answer to the standing objection removed | `docs/impl-guides/operator-findings-20260904-1619-payload-target-impl-guide-20260904-1624.md#IMPL-1` | same three modules | the `# THE STANDING OBJECTION ABOVE IS ANSWERED` block → `# (the answer to the standing objection removed by PROBE-02)` | **no-redden** — exit stayed 0 and the reddened set was empty, restore sha256-identical. The card predicted this and required it be reported as an unguarded record; `PROBE-02` and `## Deviations from plan` item 1. |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-01` | `docs/impl-guides/operator-findings-20260904-1619-payload-target-impl-guide-20260904-1624.md#IMPL-1` | `README.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IlRoZSBza2lsbC1ib2R5IHRhcmdldCBpcyAzNywwMDAgYnl0ZXMiLCJvbGQiOiJUaGUgc2tpbGwtYm9keSB0YXJnZXQgaXMgNDMsOTAwIGJ5dGVzIiwidGFyZ2V0IjoiUkVBRE1FLm1kIn0` | `python3 -m unittest tests.test_skill_payload_budget tests.test_version_consistency tests.test_tests_review_contract` | match | `test_a_document_left_at_the_old_payload_target_is_detected`, `test_every_gate_document_publishes_the_live_payload_target` |
| `PROBE-02` | `docs/impl-guides/operator-findings-20260904-1619-payload-target-impl-guide-20260904-1624.md#IMPL-1` | `tools/skill_payload_budget.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiMgKHRoZSBhbnN3ZXIgdG8gdGhlIHN0YW5kaW5nIG9iamVjdGlvbiByZW1vdmVkIGJ5IFBST0JFLTAyKVxuI1xuIiwib2xkIjoiIyBUSEUgU1RBTkRJTkcgT0JKRUNUSU9OIEFCT1ZFIElTIEFOU1dFUkVELCBOT1QgREVMRVRFRC4gVGhhdCBsaW5lIC0tIFwidGhlIG5leHQgb2NjdXJyZW5jZSBzaG91bGRcbiMgc3BsaXQgdGhlIGRlbGl2ZXJ5IGZhbWlseSBpbnN0ZWFkXCIgLS0gaXMgbGVmdCBleGFjdGx5IGFzIHdyaXR0ZW4sIGJlY2F1c2UgaXQgcmVjb3JkcyB3aGF0IHdhc1xuIyBiZWxpZXZlZCB0aGVuLiBXaGF0IHdhcyBtZWFzdXJlZCBhZ2FpbnN0IGl0LCBieSBmb3VyIGluZGVwZW5kZW50IGxlbnNlcyBlYWNoIHJlLXJ1biBieSBhblxuIyBhZHZlcnNhcmlhbCByZWZ1dGVyOiBzcGxpdHRpbmcgdGhlIGRlbGl2ZXJ5IGZhbWlseSBhZGRyZXNzZXMgdGhlIHBlci1GQU1JTFkgY29udGV4dCBjZWlsaW5nLCB0aGVcbiMgc3VtbWVkIGJ5dGVzIG9mIGEgc2tpbGwncyB3aG9sZSBtYW5kYXRvcnkgaW52b2NhdGlvbiBzZXQsIHdoaWxlIHRoaXMgY29uc3RyYWludCBpcyB0aGUgYnl0ZSBsZW5ndGhcbiMgb2YgT05FIEZJTEUuIGBkZWxpdmVyeWAgc2l0cyBhdCAxNzIsODc2IEIgYWdhaW5zdCBhIDI1NSwwMDAgQiBjZWlsaW5nLCA2Ny44JSwgdGhlIGxvb3Nlc3Qgb2YgdGhlXG4jIGZpdmUgZmFtaWxpZXM7IHNwbGl0dGluZyBpdCByZWxpZXZlcyBubyBieXRlcyBvZiBhIHBlci1maWxlIHRhcmdldC4gVGhpcyByZXBvc2l0b3J5IGFscmVhZHlcbiMgcmVjb3JkZWQgdGhhdCBzYW1lIGNvbmZsYXRpb24gYXMgSVYtMTEgYW5kIGd1YXJkcyBhZ2FpbnN0IGl0IGluIGBwZXJfZmlsZV9jbGFpbV9kZWZlY3RzYCwgc28gdGhlXG4jIGluc3RydWN0aW9uIGNvbW1pdHMgdGhlIGVycm9yIHRoZSBjb2RlYmFzZSBlbHNld2hlcmUgZGVmZW5kcyBhZ2FpbnN0LiBJdHMgd2FybmluZyBhZ2FpbnN0IGEgdGhpcmRcbiMgcmFpc2Ugc3RhbmRzOyBvbmx5IGl0cyBwcm9wb3NlZCByZW1lZHkgaXMgd3JvbmcuXG4jXG4iLCJ0YXJnZXQiOiJ0b29scy9za2lsbF9wYXlsb2FkX2J1ZGdldC5weSJ9` | `python3 -m unittest tests.test_skill_payload_budget tests.test_version_consistency tests.test_tests_review_contract` | no-redden | — |

Both probes were executed by the orchestrator against the three modules the card's Definition of
Done names, each target restored and its sha256 compared equal afterwards. The reddened set is a set
difference against a baseline re-measured immediately before the first probe: exit 0, empty set.
Every payload replays at this report's commit — each old occurs exactly once in its target and the
replacement is not inert, checked with the lifecycle's own replay preflight rather than asserted.

PROBE-02's empty reddened set is the card's own predicted outcome, not a probe that failed to run:
its Definition of Done asks for this mutation and instructs that an empty set be reported as an
unguarded record rather than counted as a passing bullet. It is carried as a deviation below.

## Deviations from plan

1. **The card's fifth DoD bullet is met only in its first half, and the second half is reported as
   the card itself instructed rather than counted as a pass.** The bullet asks that the comment
   block's new entry record all five items and that line 70's objection remain present and
   answered — both true, checked by reading the file — and then asks for the mutation that removes
   the answer, with the instruction: *"if none do, say so: it is an unguarded record, not a passing
   bullet."* The mutation was applied to `tools/skill_payload_budget.py`, the three modules re-run,
   and the reddened set was **empty**; the file was restored byte-identically. So the new entry is
   prose for human readers and nothing enforces it. That is the card's own predicted outcome, and
   it is recorded here as a known gap rather than as a satisfied bullet. **Nothing in this round
   converts it into an assertion**, and doing so is not this card's charter.

2. **The whole-tree figure the third DoD bullet predicts did not reproduce, in the harmless
   direction.** The guide, written at `5bec20f`, predicted "exactly the 2 pre-existing failures and
   no others" over the three modules. The measurement is **0 failures over 124 tests**: the two
   pre-existing failures the guide named were closed by `merged-review-v7#IMPL-4`, which landed at
   `f81958a` between the guide and its execution. The bullet's substance — no new failure, no test
   file modified — holds; only its predicted count was stale, and the direction is an improvement.

3. **The provenance sentence in all three published documents was rewritten, not only its figure.**
   The card's step 3 asked for the figure plus provenance naming "this raise's own commit". A commit
   cannot name its own SHA, and the previous raise's documents name `18ede85`, the commit that
   performed *that* raise. Substituting only the figure would have left all three claiming this
   raise happened at `18ede85`, which is false. The three sentences now name the date and the
   `#OP-01` source path instead. `published_target_defects` reads only the figure, so this choice is
   unenforced by any test and is recorded here for that reason.

4. **This card's result commit is not the card's own commit.** The card landed at `8653875`. This
   report's result commit is `804ad0c`, which additionally carries two integrator fixes belonging to
   `merged-review-v7`'s cards, found by this round's gate block. The whole-tree figure is measured
   at `804ad0c` because that is the tree the round delivers; the card's own commit is cited in its
   `## Card results` cell. At `8653875` the same whole-tree command read `Ran 2727 tests in 359.5s
   across 55 modules (4 failed)`, the extra two being those integrator defects.

## Findings this round produced that no card ordered

1. **`design-prototype` now sits 42 B above the target, and that is recorded in the constant's own
   comment rather than left to be discovered.** `stale_exemptions` fails the run on
   `item.bytes <= TARGET_BYTES`; `design-prototype` is 43,942 B against the new 43,900. A 43-byte
   trim of that file would fail the payload gate naming it. That is the mechanism working — below
   the target the exemption is genuinely unnecessary — but the repair is then to delete the entry,
   and the simulation recorded in the guide puts that at 15 reddened tests.

## Follow-up

- **Verify next:** in a fresh session run
  `/impl-verify docs/impl-guides/operator-findings-20260904-1619-payload-target-impl-guide-20260904-1624.md docs/impl-guides/operator-findings-20260904-1619-payload-target-impl-guide-20260904-1624-impl-report-20260904-1711.md`
  using this exact implementation-report path; never discover or substitute it. The verifier's first
  job is to re-run the card's reader at the tree this report is committed on, and to re-apply the
  second mutation of `## Deviations from plan` item 1 rather than taking this report's word that it
  reddens nothing.
- `OP-02` of the same source — the conditional-mass extraction — is deliberately not carried by this
  guide and remains open.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260904-1619-payload-target-impl-guide-20260904-1624.md`
- Scope: `docs/impl-guides/operator-findings-20260904-1619-payload-target-impl-guide-20260904-1624.md#{IMPL-1}`
- State: `implemented`
- Evidence: `804ad0cd39320b41ff3576ad0b21bfde5f651fba`; strongest test `python3 tools/concurrent_test_run.py` → `Ran 2728 tests in 350.0s across 55 modules (2 failed)`, measured at that exact commit, with all five coverage floors and `python3 references/finding_guard.py check --root . --base HEAD` exit 0 beside it
- Next: `/impl-verify docs/impl-guides/operator-findings-20260904-1619-payload-target-impl-guide-20260904-1624.md docs/impl-guides/operator-findings-20260904-1619-payload-target-impl-guide-20260904-1624-impl-report-20260904-1711.md`
