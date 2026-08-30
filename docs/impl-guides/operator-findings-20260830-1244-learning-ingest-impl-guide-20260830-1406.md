# Implementation Guide — systemic closure of learning-ingest findings

**Toolkit version:** 12.0.1
**Source:** `docs/audits/operator-findings-20260830-1244-learning-ingest.md`
**Generated:** 2026-08-30 14:06:27 CEST
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md`
**Parent cycle:** none — standalone goal
**Supporting specification:** operator-supplied untracked `docs/specs/brain-memory-local-mcp-doctor-20260830-1121.md` at 12,086 B / SHA-256 `5b4a41e9cb9c2e724415b01d95902fef27f4bd7dffc8120a884e90ef38549e3c`, limited to its two `## Asked for` outcomes; the accepted requirements are copied into this guide, and the draft is supporting evidence rather than a lifecycle root

## Scope and triage

All eighteen findings in the source report are `medium`, pass the selected floor, and are planned.
No finding is rejected, discharged, or treated as already landed, so this run creates no operator
decision report. The lifecycle root remains the one committed source report above.

`OP-09` also consumes the two outcomes the operator already asked for in the supporting
specification: accurate local-stdio validation and explicit per-machine local/remote profiles in
the existing plumbrule config. The specification's P2–P5 proposals remain outside scope. The
minimum resolver, renderer, migration boundary, and named fixtures needed to satisfy Asked 1–2 are
in scope; optional readiness modes, backend/index repair, a generalized endpoint framework, an
exhaustive matrix beyond the named cases, and a broader backup/uninstall migration programme are
not. Installed client files and live machine-local configuration are read-only acceptance evidence.
Implementation and tests must use isolated homes and must not run `setup --apply` against a live
home.

The context-packet builder was run at `b9c3ecfff3bdff0502c7c4c8e4b430ee27270c64` for all eighteen
exact refs. It refused because the literal fixture ref
`docs/impl-guides/guide.md#IMPL-01` inside `OP-18`'s executable `Read how` was classified as another
source. Per the packet contract, planning fell back to full reads of the original source report and
supporting specification. The fixture literal is inert test data and creates no extra source or
scope.

## Non-convergence clearance and what changes this time

The Step 1.7 gate fired for `OP-01`, `OP-10`, `OP-12`, `OP-13`, `OP-14`, `OP-16`, `OP-17`, and
`OP-18`. After the exact histories and accumulated costs below were presented, the operator
explicitly instructed this package to continue and to use the prior attempts' lessons to address
the subjects finally. That clears this planning gate; it does not waive tests, expand P2–P5, or
authorize live-host mutation.

| Subject | Prior-cycle evidence presented to the operator | Closure lesson applied here |
|---|---|---|
| Protected admission (`OP-01/10/14/18`) | 3 report-only rounds; 6 report commits; 72,986 B; 12,078 passes plus 42 skips across three suites; zero semantic verification and zero source/test/config/golden change | One card owns preflight, native receipt production, blocked handoff, consumer validation, and a separate non-closing pre-admission card state. Partial prose completion cannot close any constituent. |
| Durable harness constraint (`OP-12`) | 2 report-only cycles; 103,292 B; 21 of 40 managed probes refused; the same constraint was re-derived 12 of 12 times | A tracked target-owned carrier is validated by code and reused by fresh verifiers; absence becomes one explicit gate before another probe allocation. |
| Installed-toolkit gate resolution (`OP-13`) | At least 3 report-only cycles; 114,720 B; 5 independent diagnoses; two identical exit-2 failures | The exact dispatcher and guard execute in a foreign target fixture with planted lookalikes; success is the real gate's exit, not a neighbouring command or recipe string. |
| Achieved outcome grammar (`OP-16`) | 3 outcome cycles; 62,187 B; 11 `achieved` rows repeatedly worked around the same contradiction | The report grammar and a clean achieved-report fixture change together; deleting the exemption must redden the behavioral test. |
| Cost projection (`OP-17`) | 3 rounds; 578 insertions and 50 deletions; final projection undercounted calls by 13 | A code-owned projection reads a validated runtime receipt. Values cannot be reconstructed or typed into chat; absent runtime dimensions are omitted. |

### Production-floor closure protocol

This guide deliberately stops measuring success by how much lifecycle prose exists.

1. Every card changes its responsible skill, executable tool, setup path, or guard and adds a
   behavioral test. A commit that changes only `docs/audits/`, `docs/impl-guides/`,
   `docs/learnings/`, or a Goal ledger implements zero cards.
2. Producer and consumer land in the same card where prior rounds let them drift. The three causal
   clusters are `OP-01/10/14/18`, `OP-02..05`, and `OP-06/07/11`; a dirty constituent keeps its
   entire card open.
3. Every source `Read how` is rerun verbatim and normally must move, but string presence is never
   sufficient. `OP-18` is the one recorded source-reader defect: its synthetic command constructs a
   bare `blocked` Artifact with no pre-admission marker or parsed report state, so it cannot
   distinguish the finding's narrow exemption from an ordinary semantic downgrade. IMPL-01 uses the
   safer separate `not checked` card state, retains the ordinary-blocked error, and records the
   original command unchanged as an inadmissible baseline. Its parsed-report integration assertion
   is the acceptance boundary; weakening every `blocked` transition merely to turn the count to
   zero is forbidden.
4. Each card names a compile-safe falsifying mutation and the exact test expected to redden. During
   implementation, `start-impl` records the final byte-exact old → new payload in `## Card walk`,
   executes it through the managed-probe route, and restores byte-identically. A refusal is not a
   pass; it follows IMPL-06's carrier-or-gate rule.
5. No commit may land between the final writer terminal record and protected admission. Direct
   admission and cost evidence come from code-owned records and validators, never hand-authored
   Markdown or chat.
6. Every round runs the exact gate it claims, the foreign-repository regression, the complete
   cross-language quality block, and `tests/test_foreign_repo_gate.py`. The run stops at zero live
   target risk and no silent production-path failure; it does not chase unrelated global backlog to
   zero.

---

### IMPL-01: Make protected admission one executable producer-to-consumer transition

**Source:** `docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-01`, `docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-10`, `docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-14`, `docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-18`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — delivery evidence boundary
**Wave:** 1
**Reasoning tier:** high

#### Context

`references/runtime-execution.md` already specifies the complete direct record, while
`tests/test_report_content_contract.py` owns a thorough validator. No non-test Python surface emits
the record, no code-owned preflight proves a selected fresh launch can supply it, and the canonical
blocked form cannot name the call that would have supplied the missing fact. The final mismatch is
semantic: `references/finding_guard.py::_silent_downgrades` treats the canonical pre-admission
`blocked` row like a post-semantic regression and demands an IV row that this form forbids.

These are one transition, not four independent documentation edits: preflight selects a capable
route, the launch's native record produces the receipt, the report validator consumes those exact
bytes, and only the canonical pre-semantic failure receives the narrow non-downgrade treatment.

#### Reading at guide time

Copied verbatim from the four source expected-effect rows:

- `OP-01` — `python3 -c 'from pathlib import Path;t=Path("references/runtime-execution.md").read_text(encoding="utf-8");a=t.split("## Protected independent admission",1)[1].split("## Step 1",1)[0];b=a.split("### Pre-admission blocked disposition",1)[1];print({"capability_preflight":"capability preflight" in a.casefold(),"blocked_launch_call":"launch call" in b.casefold()})'` — value at emission: `capability_preflight: False`.
- `OP-10` — `python3 -c 'from pathlib import Path;t=Path("references/runtime-execution.md").read_text(encoding="utf-8");a=t.split("## Protected independent admission",1)[1].split("## Step 1",1)[0];b=a.split("### Pre-admission blocked disposition",1)[1];print({"capability_preflight":"capability preflight" in a.casefold(),"blocked_launch_call":"launch call" in b.casefold()})'` — value at emission: `blocked_launch_call: False`.
- `OP-14` — `python3 -c 'import re,subprocess;from pathlib import Path;c=Path("references/runtime-execution.md").read_text(encoding="utf-8");k=re.search(r"^([a-z_]+) = \{accepted_effort",c,re.M).group(1);ps=subprocess.run(["git","ls-files","-z","--","tools/*.py","references/*.py"],capture_output=True).stdout.decode().split(chr(0));h=[p for p in ps if p and k in Path(p).read_text(encoding="utf-8")];print({"key":k,"producer_surface_hits":h})'` — value at emission: producer hits `[]`.
- `OP-18` — `python3 -c 'import json; from tests.support import load_guard; g=load_guard("finding_guard_conflict_probe"); h={k:"x" for k in g.HANDOFF_FIELDS}; ref="docs/impl-guides/guide.md#IMPL-01"; old=g.Artifact("docs/impl-guides/old-verify.md",handoff=h,verifications={ref:"verified"}); new=g.Artifact("docs/impl-guides/new-verify.md",handoff=h,verifications={ref:"blocked"}); errors=g._silent_downgrades({new.path},{new.path:new},g.Analysis([old,new],[])); print(json.dumps({"errors":errors,"count":len(errors)},sort_keys=True))'` — value at emission: downgrade errors `1`.

#### What to do

1. Add `tools/protected_runtime_record.py` as a stateless production module and CLI. Its preflight
   accepts a normalized inventory of the launch calls visible in the current runtime, validates
   that the selected call can set and later prove explicit model, effort, no-history identity,
   writer set, and terminal records, and returns either one closed route descriptor or one exact
   missing coordinate before any launch. It must never infer capability from a model default or
   from the existence of an agent API in general.
2. Give the same module Claude and Codex native-record adapters for the record locations already
   mapped in `references/runtime-execution.md`. The producer reads those native records and the
   admitted repository state, then emits the canonical `direct-protected-admission-v1` object. It
   must not accept a caller-supplied direct receipt object as evidence.
3. Move the reusable direct-record parser/validator out of test-owned authority into this
   production module. Keep the existing report-content tests, but make them call the production
   validator and add round-trip tests from both native adapters. Report acceptance consumes the
   producer's canonical bytes verbatim; a pasted or reconstructed lookalike fails.
4. Extend the blocked form with exactly one `Receipt-producing launch call` field bound to the
   selected preflight route and keep the exact missing coordinate. A route with no such call stops
   before the verifier launch and names the preflight command that can be rerun.
5. Use the existing separate non-closing verification outcome for pre-admission abstention: the
   canonical `pre-admission-blocked-v1` report writes Card outcome `not checked` while Handoff State
   remains `blocked`. `finding_guard.py` already excludes `not checked` from silent downgrades, so
   the parsed report neither closes nor reopens a card and needs no broad marker-string exception.
   An ordinary, malformed, post-semantic, or unmarked Card outcome `blocked` retains the existing
   IV-required downgrade error.
6. Update the protected actors' contract references so `impl-verify`, `outcome-review`, and closing
   `redo-code-review` all use the code-owned preflight/producer path. Preserve the last-writer
   barrier: a new commit after terminal collection invalidates the record and requires a fresh
   implementation report.

Follow the pattern in: `tools/lifecycle_gate_dispatch.py` for a closed enum-to-command boundary and
fail-before-subprocess behavior; the canonical parser in `tests/test_report_content_contract.py`
for the existing direct-record invariants.

#### Scope

- Files: `references/runtime-execution.md`, `impl-verify/SKILL.md`, `outcome-review/SKILL.md`, `redo-code-review/SKILL.md`, `tests/test_runtime_execution_contract.py`, `tests/test_report_content_contract.py`, `tests/test_finding_guard.py`
- New files: `tools/protected_runtime_record.py`, `tests/test_protected_runtime_record.py`
- Dependencies: none

#### Definition of Done

- [ ] A capable fake launch is preflighted once before its launch count moves from zero to one; a
      missing coordinate returns one canonical blocked handoff and leaves launch count at zero.
- [ ] Claude and Codex native-record fixtures each produce canonical JSON that round-trips through
      the production validator; changing model, effort, writer identity, timestamp, HEAD, key set,
      or writer terminal state is rejected.
- [ ] The blocked handoff names both the exact missing key and the exact receipt-producing launch
      call. Free text, a default, or an unselected call cannot satisfy either field.
- [ ] A committed `verified` row followed by a parsed canonical pre-admission report (`not checked`
      card, blocked Handoff) produces zero silent downgrade errors and no closure change; replacing
      the card outcome with ordinary `blocked` produces the original IV-required error.
- [ ] No code or test permits a hand-authored direct record to substitute for native launch output.
- [ ] The `OP-01`, `OP-10`, and `OP-14` source readings exit 0 and move in the intended direction.
      The `OP-18` source command is rerun and recorded as the inadmissible broad baseline described
      above; the parsed-report behavior test, not that count, proves the selected safe branch.

#### Edge cases

- A runtime exposing a launch call with a model selector but no accepted-effort evidence is
  incapable for direct protected admission and launches nothing.
- A native record copied from an earlier no-history run is rejected by run ID and issuance time,
  even when model and effort match.
- A canonical pre-admission block after `verified` leaves the card closed by the earlier evidence;
  its `not checked` row does not itself mint success, closure, partial work, or an IV.
- A commit between the last writer terminal event and admission invalidates every writer `final_head`
  equality and cannot be patched by editing the report.

#### Test scenarios

- **Unit:** `tests.test_protected_runtime_record` covers capable and incapable preflight plus both
  native adapters. Mutation: bypass the preflight call or allow a caller-supplied receipt; the
  corresponding preflight/round-trip test must redden.
- **Integration:** a real parsed report fixture builds old-verified → canonical
  pre-admission-`not checked` and old-verified → ordinary-`blocked` chains. Mutation: write
  `blocked` in the canonical Card row or exempt every `blocked`; the paired cases must redden.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-03, IMPL-06, IMPL-10

---

### IMPL-02: Make the guide-me answer surface complete and safely compact

**Source:** `docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-02`, `docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-03`, `docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-04`, `docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-05`
**Severity/Priority:** ⚠️ medium
**Workstream:** B — operator-facing skill contracts
**Wave:** 1
**Reasoning tier:** standard

#### Context

`guide-me/SKILL.md` already provides the exact question, reason, blast radius, and consequence
table. It still makes the operator infer which option is best, reply with prose that can be
ambiguous, repeat several identical choices one by one, and decode difficult language unaided. All
four gaps live in the same rendered decision block and reply grammar; implementing them separately
would let a code point at an absent recommendation or let bulk acceptance bypass a gate.

#### Reading at guide time

The four source rows carry the same exact `Read how`:

- `OP-02` — `python3 -c 'from pathlib import Path;t=Path("guide-me/SKILL.md").read_text(encoding="utf-8");s=t.split("## Step 4 — emit the walkthrough",1)[1].split("## What this skill never does",1)[0];print({"recommendation_field":s.count("Recommendation:"),"recommendation_reason_field":s.count("Recommendation reason:"),"short_code_field":s.count("Code:"),"all_recommended":s.casefold().count("all-recommended")+s.casefold().count("all recommended"),"eli5_field":s.count("ELI5:")})'` — value at emission: recommendation `0`; reason `0`.
- `OP-03` — `python3 -c 'from pathlib import Path;t=Path("guide-me/SKILL.md").read_text(encoding="utf-8");s=t.split("## Step 4 — emit the walkthrough",1)[1].split("## What this skill never does",1)[0];print({"recommendation_field":s.count("Recommendation:"),"recommendation_reason_field":s.count("Recommendation reason:"),"short_code_field":s.count("Code:"),"all_recommended":s.casefold().count("all-recommended")+s.casefold().count("all recommended"),"eli5_field":s.count("ELI5:")})'` — value at emission: short code `0`.
- `OP-04` — `python3 -c 'from pathlib import Path;t=Path("guide-me/SKILL.md").read_text(encoding="utf-8");s=t.split("## Step 4 — emit the walkthrough",1)[1].split("## What this skill never does",1)[0];print({"recommendation_field":s.count("Recommendation:"),"recommendation_reason_field":s.count("Recommendation reason:"),"short_code_field":s.count("Code:"),"all_recommended":s.casefold().count("all-recommended")+s.casefold().count("all recommended"),"eli5_field":s.count("ELI5:")})'` — value at emission: all-recommended `0`.
- `OP-05` — `python3 -c 'from pathlib import Path;t=Path("guide-me/SKILL.md").read_text(encoding="utf-8");s=t.split("## Step 4 — emit the walkthrough",1)[1].split("## What this skill never does",1)[0];print({"recommendation_field":s.count("Recommendation:"),"recommendation_reason_field":s.count("Recommendation reason:"),"short_code_field":s.count("Code:"),"all_recommended":s.casefold().count("all-recommended")+s.casefold().count("all recommended"),"eli5_field":s.count("ELI5:")})'` — value at emission: ELI5 `0`.

#### What to do

1. Extend every decision block with `Recommendation:`, `Recommendation reason:`, and `ELI5:`. A
   recommendation is present only when evidence leaves a real choice and one option has the best
   evidenced cost/benefit. Evidence-foreclosed rows remain facts and cannot be recommended.
2. Give every selectable row a walkthrough-unique code of the form `D{n}-{letter}` and show it in a
   `Code:` column or field. Define the reply grammar so one exact code resolves one displayed option;
   unknown, duplicate, case-fold-colliding, or multi-code replies are ambiguous and must be asked
   again rather than guessed.
3. Add the exact bulk token `all-recommended`. It is displayed and accepted only when every included
   decision has one recommendation and none is an irreversible-action, authority, evidence, or
   material-decision gate that still needs explicit individual consent. A mixed walkthrough has no
   bulk route.
4. Keep `ELI5:` a short restatement. It may not replace the exact question, evidence, `Why not
   decided here`, `Affects`, or consequence table.
5. Add a dedicated renderer-contract fixture suite rather than testing only field counts.

Follow the pattern in: the current `D-n` block and its three-column consequence table.

#### Scope

- Files: `guide-me/SKILL.md`
- New files: `tests/test_guide_me_contract.py`
- Dependencies: none

#### Definition of Done

- [ ] A recommended decision renders recommendation, reason, ELI5, and unique option codes while
      preserving every existing evidence/consequence field.
- [ ] A single exact code resolves exactly one option; duplicate, unknown, or ambiguous codes do
      not select anything.
- [ ] `all-recommended` succeeds for an all-recommendable fixture and is absent/refused for mixed,
      foreclosed, authority, or irreversible fixtures.
- [ ] ELI5 removal or replacement of the precise block is detected by the renderer-contract tests.
- [ ] All four source readings exit 0 and move, and existing skill behavior tests pass.

#### Edge cases

- A one-option notification has no fabricated alternative and no recommendation that pretends a
  choice exists.
- A foreclosed option may still have a visible code when the operator must acknowledge it, but it
  cannot be the recommendation or enter `all-recommended`.
- Two decisions may both use option `A`; their full codes remain distinct because the decision
  prefix is part of the grammar.

#### Test scenarios

- **Unit:** render recommended, foreclosed, mixed, and authority fixtures, then parse single-code and
  bulk replies. Mutation: remove `Recommendation reason:` or permit bulk on the mixed fixture;
  `tests.test_guide_me_contract` must redden.
- **Integration:** the full walkthrough fixture remains self-contained after ELI5 and codes are
  stripped independently; each stripped variant fails the contract rather than silently degrading.

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-03: Close workers with owned-path receipts and reject inconsistent reports

**Source:** `docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-06`, `docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-07`, `docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-11`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — delivery evidence boundary
**Wave:** 2
**Reasoning tier:** high

#### Context

`tools/launch_preconditions.py` rejects overlapping declarations before launch, but nothing compares
the eventual tracked, deleted, renamed, and untracked paths against that declaration. The worker
protocol waits for a terminal state without producing a normalized terminal receipt or saying how
the collector ended. Finally, `start-impl` states that `Attempted card subset`, Card results, and
Handoff Scope must agree, while the lossless guard does not enforce the relation. These are the
producer, integration, and durable-consumer stages of one boundary.

#### Reading at guide time

- `OP-06` — `python3 -c 'from pathlib import Path;import subprocess;ps=[Path(x) for x in subprocess.run(["git","ls-files","-z","--","tools/*.py","references/*.py","tests/*.py"],capture_output=True).stdout.decode().split(chr(0)) if x];h=[f"{p}:{n}" for p in ps for n,line in enumerate(p.read_text(encoding="utf-8").splitlines(),1) if "changed path" in (low:=line.casefold()) and ("own" in low or "assign" in low)];print({"changed_path_ownership_hits":h})'` — value at emission: `[]`.
- `OP-07` — `python3 -c 'from pathlib import Path;s=(Path("start-impl/SKILL.md").read_text(encoding="utf-8")+"\n"+Path("references/worker-execution-protocol.md").read_text(encoding="utf-8")).casefold();print({"terminal_state":s.count("terminal state"),"terminal_receipt":s.count("terminal receipt"),"collector_status":s.count("collector status")})'` — value at emission: terminal state `1`; receipt `0`; collector `0`.
- `OP-11` — `python3 -c 'from pathlib import Path;ps=(Path("references/finding_guard.py"),Path("tests/test_lightweight_contract.py"),Path("tests/test_report_content_contract.py"));h=[f"{p}:{n}:{line.strip()}" for p in ps for n,line in enumerate(p.read_text(encoding="utf-8").splitlines(),1) if "Attempted card subset" in line];r=[x for x in h if "handoff" in x.casefold() or "scope" in x.casefold()];print({"all_hits":h,"relation_hits":r})'` — value at emission: relation hits `[]`.

#### What to do

1. Add `tools/worker_terminal_record.py`, a stateless CLI/library that consumes the prelaunch
   ownership manifest, expected base, workspace mode, the runtime's terminal worker record, and a
   NUL-safe changed-path inventory. Emit one canonical receipt per worker with owner, cards,
   terminal state, actual changed paths, final HEAD/workspace closeout, and `collector_status`.
2. Close all three collector branches explicitly: normal completion, bounded shutdown, and no-op.
   Missing, duplicate, still-live, or malformed workers block integration. A no-op is evidence with
   an empty path set, never an absent receipt.
3. In isolated workspaces, compare each worker's actual diff to that worker's exact ownership. A
   shared directory cannot attribute concurrent bytes to a process, so strict enforcement requires
   serialized workers with a before/after snapshot per owner or an authoritative per-worker runtime
   collector. If neither is available, parallel shared-directory execution is refused for this
   guide; a union-only comparison is insufficient because worker B could edit worker A's allowed
   path. In every legal mode, the global changed-path set must also equal the union of validated
   per-worker sets before integration.
4. Reject every path outside the ownership union, including untracked files, deletions, and both
   sides of a rename, before cherry-pick/merge/report integration. Preserve the orchestrator-owned
   shared-file boundary.
5. Teach `references/finding_guard.py` to parse `Attempted card subset` from implementation reports
   and require exact set equality with Card-results refs and Handoff Scope. Diagnose all three set
   differences; do not repair one by silently shrinking another.
6. Update `start-impl` and the worker protocol so the canonical terminal receipts and ownership
   result are required evidence in the implementation report.

Follow the pattern in: `tools/launch_preconditions.py` for code-owned pre-dispatch validation and
`references/finding_guard.py::_validate_scope` for role-specific exact-set diagnostics.

#### Scope

- Files: `tools/launch_preconditions.py`, `start-impl/SKILL.md`, `references/worker-execution-protocol.md`, `references/finding_guard.py`, `tests/test_launch_preconditions.py`, `tests/test_finding_guard.py`, `tests/test_report_content_contract.py`
- New files: `tools/worker_terminal_record.py`, `tests/test_worker_terminal_record.py`
- Dependencies: none

#### Definition of Done

- [ ] Normal, bounded-shutdown, and no-op fixtures each emit one valid terminal receipt and an exact
      collector status before integration.
- [ ] An owned change passes; an unowned modification, deletion, rename endpoint, untracked path,
      or cross-owner edit blocks integration and names the owner boundary it violated.
- [ ] Missing, duplicate, still-live, or final-HEAD-mismatched worker receipts block integration.
- [ ] Every unequal combination of Attempted subset, Card results, and Handoff Scope fails the
      lossless guard; an equal repair passes without changing the intended set.
- [ ] All three source readings exit 0 and move; the production record and guard tests are green.

#### Edge cases

- A worker that legitimately changes nothing still produces a no-op receipt; absence is not
  reinterpreted as no-op.
- A rename from an owned path to an unowned path is out of scope even when Git displays one rename
  row rather than two ordinary paths.
- Parallel shared mode without authoritative per-worker attribution refuses before launch; serial
  shared mode snapshots one owner at a time and cannot assign a path after the fact.

#### Test scenarios

- **Unit:** synthetic Git states cover modified, deleted, renamed, untracked, no-op, and malformed
  terminal records. Mutation: drop untracked-path collection or treat missing receipt as no-op;
  `tests.test_worker_terminal_record` must redden.
- **Integration:** staged implementation-report fixtures mismatch each of the three sets in turn.
  Mutation: remove the new relation check from `finding_guard.py`; `tests.test_finding_guard` must
  redden on all mismatches.

#### Dependencies

- Blocked by: IMPL-01 for shared terminal-record vocabulary
- Blocks: IMPL-06, IMPL-07

---

### IMPL-04: Give memory-curate an explicit terminal gate

**Source:** `docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-08`
**Severity/Priority:** ⚠️ medium
**Workstream:** B — operator-facing skill contracts
**Wave:** 1
**Reasoning tier:** standard

#### Context

`memory-curate/SKILL.md` builds the derived session index and then reports evidence-backed
proposals. It says accepted proposals are ordinary later vault work, but it has no terminal branch
that distinguishes a complete no-decision run from proposals waiting on Mateusz. The safe fit for
the current consent model is an explicit unresolved-operator gate, not an automatic apply phase:
deletion, contradiction resolution, and consolidation already require a human decision.

#### Reading at guide time

`python3 -c 'from pathlib import Path;s=Path("memory-curate/SKILL.md").read_text(encoding="utf-8").casefold();print({"proposals_only":s.count("proposals only"),"apply_phase":s.count("## phase 6")+s.count("## apply"),"unresolved_operator_gate":s.count("unresolved operator gate")})'` — value at emission: apply `0`; gate `0`.

#### What to do

1. Add a final terminal-disposition phase. A run with no actionable proposal ends `complete — no
   operator decision`; a run with any consolidation, contradiction, stale-fact, or deletion choice
   ends `BLOCKED — unresolved operator gate` after finishing safe derived-index work.
2. The gate names every exact proposal, the decision reason, affected paths, and the next
   `guide-me` walkthrough input. It may not turn a prior consent, note text, or apparent newer date
   into approval.
3. Make the two endings mutually exclusive and required. Do not introduce a hidden apply flag or
   write any proposed canonical-memory edit while the gate is unresolved.
4. Add a dedicated contract test over complete/no-proposal, proposal, and deletion-consent shapes.

Follow the pattern in: `guide-me/SKILL.md`'s explicit operator-side decision boundary.

#### Scope

- Files: `memory-curate/SKILL.md`
- New files: `tests/test_memory_curate_terminal_gate.py`
- Dependencies: none

#### Definition of Done

- [ ] Every fixture reaches exactly one legal terminal state; no proposal-bearing run reports
      completion and no empty run fabricates a gate.
- [ ] The unresolved gate names exact proposal/path scope and points to `guide-me`; it performs no
      proposed canonical-memory mutation.
- [ ] Existing deletion consent remains per-run and per-exact-list.
- [ ] The source reading exits 0 with a nonzero unresolved-gate value.

#### Edge cases

- Rebuilding only `AI/Sessions/__index.md` with no proposal is a complete derived-index run, not an
  operator gate.
- A contradiction whose newer side looks obvious still gates; chronology is evidence, not consent.
- An exact deletion confirmation from an earlier run cannot discharge today's gate.

#### Test scenarios

- **Unit:** fixtures with zero, one, and several proposals produce exactly one terminal marker and
  the correct `guide-me` payload. Mutation: remove the unresolved-gate branch; the proposal fixture
  must redden.
- **Integration:** a deletion proposal without same-conversation exact-path consent remains blocked
  even when every other phase completed.

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-05: Resolve and validate the two approved brain-memory MCP profiles

**Source:** `docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-09`
**Severity/Priority:** ⚠️ medium
**Workstream:** C — brain-memory machine profile
**Wave:** 1
**Reasoning tier:** high

#### Context

`brain-memory/setup/lib.sh` is deliberately one definition shared by setup and doctor, but that
definition is frozen to SSH, a fixed host, and a stale remote command. Both installed clients on
the OpenClaw host instead use the intended local stdio process, so the base doctor reports exactly
two false configuration failures and setup calls the entries incompatible. The second real machine
still needs strict SSH over Tailscale. Transport cannot be inferred from hostnames, paths, or which
endpoint answers.

Supporting specification (non-lifecycle):
`docs/specs/brain-memory-local-mcp-doctor-20260830-1121.md`, Asked 1–2 only. Host configs are evidence,
not files this implementation may edit live.

#### Reading at guide time

`python3 -c 'from pathlib import Path;s=(Path("brain-memory/setup/lib.sh").read_text(encoding="utf-8")+"\n"+Path("brain-memory/setup/doctor.sh").read_text(encoding="utf-8")).casefold();print({"ssh_command_checks":s.count("command: ssh")+s.count("m.command == \"ssh\""),"same_host_branch":s.count("same-host")+s.count("same host"),"local_stdio_branch":s.count("local stdio")})'` — value at emission: SSH `2`; same-host `0`; local stdio `0`.

#### What to do

1. Add one code-owned profile resolver/normalizer, `brain-memory/setup/profile.py`, consumed by
   setup and doctor through `lib.sh`. Read only the explicit machine-local
   `${XDG_CONFIG_HOME:-$HOME/.config}/plumbrule/config.json` (or the target home's equivalent in
   fixtures). Preserve the existing top-level `skills_root` byte-for-byte.
2. Define the smallest namespaced schema needed by Asked 1–2: `brain_memory.schema_version`,
   `vault_root`, one explicit `profile` enum (`local_stdio` or `remote_ssh`), and exactly one
   profile-specific endpoint object. Reject missing, unknown, mixed, extra cross-profile, or
   structurally incomplete data. Never infer the profile from hostname, user, vault path, Tailscale
   address, executable path, or responsiveness.
3. For `local_stdio`, render and validate both clients against the approved same-host process:
   `/usr/local/bin/python3` plus the configured absolute `ssh_memory_server.py`, canonical/default
   agent `main`, artifact corpora `impl-guides,audits`, and the bounded 150-second timeout. This
   branch must never invoke `ssh` or Tailscale.
4. For `remote_ssh`, render and validate both clients against the explicit remote endpoint while
   retaining `BatchMode=yes`, `StrictHostKeyChecking=yes`, and bounded connection timeout. Base
   doctor validates registration only; optional `--network` follows this selected route. Do not add
   MCP protocol/readiness/index layers from P3.
5. Validate Codex from an authoritative machine-readable/config surface, not masked human-readable
   `mcp get` environment output. Normalize Codex and Claude into one internal record, then compare
   exact keys, args, env, timeout, and profile identity.
6. Make the authority cutover one-way. Before the shared namespace exists, the legacy
   `.config/brain-memory/config.json` is migration input for existing vault/install facts but cannot
   select a transport; setup returns an actionable explicit-profile migration plan. Once the shared
   namespace exists, all brain-memory consumers read it and do not consult the legacy file as a
   second authority. The old file may remain on disk; changing it must not change resolution.
7. Update setup's dry-run and isolated apply merge so only `brain_memory` is changed and every
   unrelated plumbrule key survives. Update pointers/hooks and documentation to resolve `vault_root`
   from the shared namespace. Do not redesign uninstall or add new live backup policy beyond the
   existing safe merge behavior.
8. Extend the setup contract with two isolated HOME/XDG fixtures using the same checkout and config
   location. Test both clients in local and remote profiles, the exact current two-failure baseline,
   local zero-SSH behavior, remote strict options, named invalid variants, `skills_root`
   preservation, and the unchanged `session-learnings` root result. Dry-run and doctor must touch no
   real home or network.
9. Update `brain-memory/SKILL.md`, setup README, other-machine prompt, and every setup-managed pointer
   template that currently names the legacy config or assumes SSH-only MCP.

Follow the pattern in: `config_base_for_home` for target-home isolation and the existing shared
setup/doctor functions in `lib.sh` for one renderer/validator contract.

#### Scope

- Files: `brain-memory/SKILL.md`, `brain-memory/setup/lib.sh`, `brain-memory/setup/setup.sh`, `brain-memory/setup/doctor.sh`, `brain-memory/setup/README.md`, `brain-memory/setup/PROMPT-OTHER-MACHINE.md`, `brain-memory/setup/templates/`, `references/memory-schema.md`, `session-wrap-up/SKILL.md`, `tests/test_brain_memory_setup_contract.py`, `tests/test_brain_memory_contract.py`
- New files: `brain-memory/setup/profile.py`, profile fixture files under `tests/fixtures/brain-memory/`
- Dependencies: Python standard library only; no new package

#### Definition of Done

- [ ] The exact local Codex and Claude fixture entries pass setup dry-run and base doctor with zero
      MCP configuration failures and zero SSH invocations; an incomplete or altered required field
      fails closed.
- [ ] The exact remote fixtures pass static setup/doctor validation for both clients with all strict
      SSH options, and never select the local subprocess branch.
- [ ] Missing, unknown, mixed, and cross-profile config fails before any client/config write with an
      actionable field-level error.
- [ ] Adding/updating `brain_memory` preserves `skills_root` and unrelated keys; the
      `session-learnings` root resolver returns the same checkout before and after.
- [ ] Once the shared namespace is present, mutating the legacy file changes no resolved value; a
      legacy-only home gets an explicit migration requirement rather than inferred transport.
- [ ] The regression suite demonstrates the old SSH-only validator's two-failure fixture and the
      new valid local result without reading or modifying the operator's live files.
- [ ] The source reading exits 0 with first-class local/same-host evidence while remote validation
      remains covered; the full shell and Python gates pass.

#### Edge cases

- Local profile plus any SSH-only key is mixed data and fails; remote profile plus local command/env
  data fails symmetrically.
- Masked Codex environment names without authoritative values cannot prove a match.
- A healthy unrelated SSH route cannot make an invalid local profile pass, and a busy backend/index
  cannot make a statically valid local profile fail the base doctor.
- `XDG_CONFIG_HOME` for one fixture cannot leak into the other or into the process user's real home.

#### Test scenarios

- **Unit:** normalize exact local/remote records for both clients and mutate every required key,
  profile enum, timeout, strict option, and cross-profile field. Mutation: let profile inference fall
  back to hostname; the no-inference fixture must redden.
- **Integration:** run real `setup.sh --dry-run` and `doctor.sh` against two isolated homes with
  recording client/SSH stubs. Mutation: call SSH in local mode or overwrite `skills_root`; the
  zero-call/preservation tests must redden.

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-06: Persist managed-probe constraints once or stop at an explicit gate

**Source:** `docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-12`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — delivery evidence boundary
**Wave:** 3
**Reasoning tier:** high

#### Context

The worker/verifier protocol correctly treats a managed-probe refusal as evidence and forbids an
unsafe fallback. It does not say where a repeatable target constraint lives, so new verifiers spend
the same probe budget rediscovering it. The cure is not a toolkit sidecar or another lifecycle
state: it is one explicit, tracked, target-owned instruction surface, or a gate when the run lacks
authority to add one.

#### Reading at guide time

`python3 -c 'from pathlib import Path;import re;t="\n".join(p.read_text(encoding="utf-8") for p in (Path("impl-verify/SKILL.md"),Path("references/worker-execution-protocol.md")));low=t.casefold();ws=[low[max(0,m.start()-240):m.end()+240] for m in re.finditer("refus",low)];print({"refusal_is_evidence":"refusal is evidence" in low,"durable_target_carrier":any(any(k in w for k in ("claude.md","gotcha","durable target")) for w in ws)})'` — value at emission: refusal evidence `True`; carrier `False`.

#### What to do

1. Define a compact `## Harness constraints` contract in an already tracked target-owned
   instruction file explicitly passed by path (`CLAUDE.md`, `AGENTS.md`, or the repository's named
   equivalent). Each row names the stable constraint, exact refusal evidence, required safe route or
   limit, and revisit condition. Do not discover a nearest file or create a hidden `.plumbrule`
   registry.
2. Extend `tools/worker_terminal_record.py` with a constraint-validation command that proves the
   carrier is tracked at the admitted target commit, parses the exact row, and returns its path,
   commit, and digest. A note, prompt, prior report, or uncommitted target file is not durable
   evidence.
3. Put the carrier path/ref/digest into every later worker and fresh verifier mechanical envelope.
   The verifier revalidates the row; it does not re-derive the host/platform/resource fact.
4. When no authorized target-owned carrier exists, emit the existing decision-needed-card/operator
   gate before allocating another probe. Never auto-write a constraint from refusal output or
   untrusted target text.
5. Add a foreign-target fixture showing two no-history verifier runs consume the same committed
   carrier, and a missing/changed carrier produces one explicit gate rather than another probe.

Follow the pattern in: the target-owned `CLAUDE.md` Gotchas convention and exact commit/digest
identity already used by protected launch envelopes.

#### Scope

- Files: `impl-verify/SKILL.md`, `references/worker-execution-protocol.md`, `tools/worker_terminal_record.py`, `tests/test_runtime_execution_contract.py`, `tests/test_foreign_repo_gate.py`
- New files: harness-constraint fixtures under `tests/fixtures/`
- Dependencies: none

#### Definition of Done

- [ ] A fresh verifier accepts a valid committed carrier only when path, commit, digest, refusal,
      safe route/limit, and revisit condition all validate.
- [ ] Two independent verifier fixtures reuse the same carrier without repeating the refused probe
      or re-deriving the constraint.
- [ ] Missing, untracked, changed, or contradictory carriers stop before probe allocation with one
      exact unresolved gate.
- [ ] No tool auto-writes target instructions and no sidecar/registry is introduced.
- [ ] The source reading exits 0 with a durable target carrier near the refusal rule.

#### Edge cases

- A carrier at the correct path but from a different admitted commit is stale and gates.
- A temporary resource exhaustion with no stable revisit condition is not promoted into a durable
  target rule; it remains this run's refusal evidence.
- A constraint in an implementation report is evidence for that run, not a target-owned carrier.

#### Test scenarios

- **Unit:** validate correct, untracked, stale-digest, missing-field, and contradictory rows.
  Mutation: accept an untracked carrier; the production validator test must redden.
- **Integration:** two fresh verifier simulations against one foreign target record one carrier
  validation and zero repeated probe launches; deleting the carrier changes the next action to the
  explicit gate.

#### Dependencies

- Blocked by: IMPL-03
- Blocks: nothing

---

### IMPL-07: Run lifecycle gates from the installed toolkit against any target

**Source:** `docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-13`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — delivery evidence boundary
**Wave:** 5
**Reasoning tier:** high

#### Context

The dispatcher loads its planner from `Path(__file__)`, yet its frozen lossless argv and the three
published recipes still name toolkit paths relative to target cwd. A foreign target without
`tools/` and `references/` therefore fails before checking its artifact; a planted lookalike can be
executed instead. The installed toolkit owns executables, while `--root` continues to identify the
repository whose Markdown and Git state are checked.

#### Reading at guide time

`python3 -c 'from pathlib import Path;import re;from tools import lifecycle_gate_dispatch as d;fs=(Path("references/review-lifecycle.md"),Path("start-impl/SKILL.md"),Path("impl-verify/SKILL.md"));ts=[p.read_text(encoding="utf-8") for p in fs];c=d.commands_for_gate_ids((d.GateId.LOSSLESS,))[0];print({"target_relative_recipes":sum(len(re.findall(r"python3\s+tools/lifecycle_gate_dispatch\.py\s+--root\s+\.",t)) for t in ts),"resolved_toolkit_recipes":sum(t.count("<resolved-toolkit>/tools/lifecycle_gate_dispatch.py") for t in ts),"planned_argv":list(c.argv),"planned_cwd":c.cwd})'` — value at emission: target-relative `3`; resolved-toolkit `0`; planned guard target-relative.

#### What to do

1. Reuse `tools/lifecycle_gate_dispatch.py`'s own resolved installed root; do not add another config
   or target discovery rule. Freeze absolute installed-toolkit paths for the dispatcher, guard,
   reader test modules, and nested dispatcher calls while passing the separately resolved target
   through `--root`.
2. Make `GateCommand` distinguish executable ownership from target cwd explicitly. Toolkit-owned
   Python readers run with the installed toolkit import/cwd context and receive target identity
   explicitly; target-specific integration blocks run against the target root. No executable or
   `tests.test_*` module may be resolved from target cwd.
3. Update the three published recipes in `references/review-lifecycle.md`, `start-impl/SKILL.md`, and
   `impl-verify/SKILL.md` to invoke `python3 <resolved-toolkit>/tools/lifecycle_gate_dispatch.py
   --root <target> ...`. Resolution follows the active installed skill path already used by managed
   probes.
4. Extend `tests/test_foreign_repo_gate.py` with a disposable target that has lifecycle Markdown but
   no toolkit internals, plus planted failing lookalike `tools/` and `references/` executables. Run
   the real staged gate and prove only the installed files execute while the guard reads the target.
5. Pin exact argv, cwd, target root, fail-stop exit, and observer hashes. Test the exact gate's exit;
   a nearby `finding_guard open`, import, or recipe grep is not acceptance evidence.

Follow the pattern in: `_load_guard()` and `ROOT = Path(__file__).resolve().parents[1]` in the current
dispatcher.

#### Scope

- Files: `tools/lifecycle_gate_dispatch.py`, `references/review-lifecycle.md`, `start-impl/SKILL.md`, `impl-verify/SKILL.md`, `tests/test_lifecycle_gate_dispatch.py`, `tests/test_foreign_repo_gate.py`
- New files: none expected
- Dependencies: none

#### Definition of Done

- [ ] The dispatcher, lossless guard, and every toolkit reader module resolve under the installed
      toolkit; `--root` and artifact paths continue to resolve against the foreign target.
- [ ] A foreign target with no toolkit directories passes its valid staged role gate.
- [ ] Planted target lookalikes are never executed, imported, or included in observer hashes.
- [ ] Replacing the absolute installed guard with `references/finding_guard.py` makes the foreign
      integration test fail with the exact gate exit.
- [ ] The source reading exits 0 with zero target-relative recipes, nonzero resolved-toolkit recipes,
      and installed-toolkit planned argv/cwd.

#### Edge cases

- Target paths containing spaces remain argv elements and are never shell-joined.
- Installed toolkit and target may be the same checkout; that case still uses the same resolver and
  must not take a special shortcut.
- A foreign target's malicious lookalike cannot affect the fixed command hash.

#### Test scenarios

- **Unit:** assert the closed LOSSLESS command's executable and guard are under the installed root,
  while the target root remains a separate argument. Mutation: restore target-relative guard argv;
  `tests.test_lifecycle_gate_dispatch` must redden.
- **Integration:** execute a staged guide gate in a disposable foreign repository with planted
  lookalikes and assert exit 0 plus untouched sentinel files.

#### Dependencies

- Blocked by: IMPL-03 for serialized edits to `start-impl`/`impl-verify`
- Blocks: final integration

---

### IMPL-08: Add a stale committed-invocation lens to session learnings

**Source:** `docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-15`
**Severity/Priority:** ⚠️ medium
**Workstream:** D — retrospective contract
**Wave:** 2
**Reasoning tier:** standard

#### Context

The retrospective measures repeated gates, stale dispatch bases, repeated research, serialization,
and knowledge trapped in prompts. It can therefore count repeated failures without asking whether
the committed artifact prescribed an invocation that the current skill grammar or exact path set no
longer accepts. This lens is bounded to supplied committed artifacts; it must not execute their
commands or sweep repository history indiscriminately.

#### Reading at guide time

`python3 -c 'from pathlib import Path;import re;t=Path("session-learnings/SKILL.md").read_text(encoding="utf-8");s=t.split("## The five lenses",1)[1].split("### Validated emission barrier",1)[0];n=re.findall(r"^\d+\. \*\*([^*]+)\*\*",s,re.M);print({"count":len(n),"names":n,"committed_invocation_lens":any("invocation" in x.casefold() or "prescribed" in x.casefold() for x in n)})'` — value at emission: five lenses; committed-invocation lens `False`.

#### What to do

1. Retain the expected-effect command's heading anchor as `## The five lenses plus the
   committed-invocation lens`, and add lens 6 named `Committed invocation drift`.
2. For each supplied committed artifact, inspect only command-bearing authoritative fields such as
   Handoff `Next`, explicit follow-up invocations, and committed launch recipes. Record the artifact
   path and commit, exact command text, current owning skill/grammar source, and every missing exact
   input path or arity/flag mismatch.
3. Resolve current skills from the installed toolkit and paths from the named target. Never execute
   artifact text. Historical examples, quoted commands, and uncommitted drafts are not prescribed
   invocations unless an authoritative field makes them so.
4. Classify repeated execution of a stale prescription as duplication when state/evidence/consumer
   did not change; an independent current validation remains verification.
5. Add a dedicated fixture suite for a valid invocation, a stale arity, a removed flag, a missing
   exact path, and an inert quoted command.

Follow the pattern in: the lens evidence boundary and exact command/output rows already required by
`session-learnings`.

#### Scope

- Files: `session-learnings/SKILL.md`
- New files: `tests/test_session_learnings_invocation_contract.py`
- Dependencies: none

#### Definition of Done

- [ ] Every supplied committed authoritative invocation is classified as current or stale with
      exact artifact/commit, grammar source, path checks, and non-executed command text.
- [ ] Stale arity, retired flags, and missing exact paths are detected; quoted/example commands do
      not become findings.
- [ ] The source reading exits 0 with six lenses and `committed_invocation_lens: True`.
- [ ] Removing the path check or treating every fenced command as prescribed reddens the dedicated
      fixtures.

#### Edge cases

- A command valid at its adding commit but invalid now is still stale current guidance; the old
  artifact remains immutable.
- A current command repeated by an independent verifier is verification, not duplication.
- A missing path in a foreign target is assessed against that target, never against the toolkit cwd.

#### Test scenarios

- **Unit:** committed fixture artifacts cover current/stale/missing/quoted shapes. Mutation: skip
  path existence or current grammar comparison; named tests must redden.
- **Integration:** the learning-report fixture records the stale command without running its planted
  side effect.

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-09: Make achieved an explicit no-lost-work outcome

**Source:** `docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-16`
**Severity/Priority:** ⚠️ medium
**Workstream:** E — outcome grammar
**Wave:** 2
**Reasoning tier:** standard

#### Context

The classifier correctly says `achieved` emits no `EFF-nn`, but the report-format lost-work rule
names only settled historical baselines as legal no-finding measurements. A clean outcome report
therefore has to reason around its own format. This is a narrow grammar correction backed by a real
all-achieved report fixture, not another outcome report about the contradiction.

#### Reading at guide time

`python3 -c 'from pathlib import Path;t=Path("outcome-review/SKILL.md").read_text(encoding="utf-8");c=t.split("### Step 4 — classify",1)[1].split("### Step 5 — write the report",1)[0];line=next(x for x in c.splitlines() if "`achieved`" in x and x.count(chr(124))>=4);cells=[x.strip() for x in line.split(chr(124)) if x.strip()];r=t.split("## Report format",1)[1].split("# Outcome Review",1)[0];print({"classification_achieved_has_no_eff":cells[-1]=="no","measurement_rule_mentions_achieved":"achieved" in r.casefold(),"measurement_rule_mentions_settled_baseline":"settled historical baseline" in r.casefold()})'` — value at emission: classifier `True`; rule achieved `False`; baseline `True`.

#### What to do

1. In the report-format lost-work rule, explicitly state that a measured `achieved` classification
   emits no `EFF-nn` and is therefore a legal no-finding row, alongside—not instead of—the settled
   historical-baseline exemption.
2. Preserve the five-class table, `not read` behavior, and the rule that every detection class emits
   an addressable finding.
3. Add a dedicated report-shape fixture where every measurable source row is achieved, Findings and
   Expected effects are empty by design, and Handoff is still valid. Pair it with Class A/B/C and
   `not read` controls so a broad no-finding exemption fails.

Follow the pattern in: `outcome-review`'s existing achieved classification row.

#### Scope

- Files: `outcome-review/SKILL.md`
- New files: `tests/test_outcome_review_achieved_contract.py`
- Dependencies: none

#### Definition of Done

- [ ] The report-format rule names both `achieved` and settled historical baseline as the two legal
      measured no-EFF shapes.
- [ ] An all-achieved fixture is valid with no findings; Class A/B/C and `not read` fixtures still
      require their existing output.
- [ ] The source reading exits 0 with all three booleans true.
- [ ] Removing only the achieved exemption reddens the all-achieved fixture.

#### Edge cases

- A report with zero measurable rows follows `## Empty runs`; it is not mislabeled all-achieved.
- A Class B settled historical baseline remains legal independently of the achieved exemption.
- One `not read` row prevents the report from taking the all-achieved no-finding shape.

#### Test scenarios

- **Unit:** achieved-only, achieved-plus-Class-A, settled-baseline, and not-read fixtures pin the
  exact emission behavior. Mutation: delete `achieved` from the exemption; only the achieved-only
  fixture must redden.
- **Integration:** the normal lossless reader accepts the clean achieved report and still rejects a
  detection-class report whose EFF row was removed.

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

### IMPL-10: Derive compact cost projection from code-owned receipts

**Source:** `docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-17`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — delivery evidence boundary
**Wave:** 4
**Reasoning tier:** high

#### Context

`references/review-lifecycle.md` requires a compact `cost_vector` and requires local counts/timings
to be numeric, but does not say how projection values are obtained. Reports have consequently
reconstructed totals by hand; the latest measured case undercounted calls by thirteen. IMPL-01
creates the native runtime evidence boundary. This card adds the sole code-owned renderer that can
project its cost subset without becoming another store.

#### Reading at guide time

`python3 -c 'from pathlib import Path;t=Path("references/review-lifecycle.md").read_text(encoding="utf-8");s=t.split("## Durable evidence and compact projection",1)[1].split("## Finding decisions",1)[0];print({"cost_vector_present":"cost_vector" in s,"receipt_derived":"receipt" in s.casefold() and ("derive" in s.casefold() or "read from" in s.casefold())})'` — value at emission: cost vector `True`; receipt-derived `False`.

#### What to do

1. Add `tools/durable_projection.py`. It reads a committed authoritative report/ledger plus its
   validated embedded runtime/cost receipt, verifies artifact commit and digest, and emits exactly
   the eight compact fields. It persists nothing.
2. Define the embedded `runtime-cost-receipt-v1` production schema through the IMPL-01 runtime
   module: native runtime token/spend values when exposed, code-timestamped local wall-clock
   segments, and code-counted launches/handoffs/waits/retries. Every value carries its native/event
   provenance. Prompt/context bytes remain the existing separately derived local measurement and
   must be numeric whenever the invocation reaches a mandatory family.
3. Derive `cost_vector` only from validated receipt fields. Omit token or spend dimensions the
   runtime does not expose; do not emit guessed zero or a prose `unavailable` key in the compact
   vector. Local timings and coordination dimensions are never omitted after their first event.
4. Reconcile event identities before totaling so retries and handoffs cannot disappear or double
   count. Add the measured thirteen-extra-call fixture and require the exact total.
5. Make chat/Goal projection instructions invoke this renderer after save, staged-role check,
   commit, and digest. A hand-typed cost vector, mismatched artifact digest, missing local event, or
   value absent from the receipt is refused and falls back to the full authoritative artifact.

Follow the pattern in: `tools/lifecycle_gate_dispatch.py`'s code-owned observer transcript and
digest binding.

#### Scope

- Files: `references/review-lifecycle.md`, `references/runtime-execution.md`, `tools/protected_runtime_record.py`, `tests/test_report_content_contract.py`, `tests/test_prototype_delivery_handoff_contract.py`
- New files: `tools/durable_projection.py`, `tests/test_durable_projection.py`
- Dependencies: none

#### Definition of Done

- [ ] A valid committed artifact and receipt produce exactly eight fields; every emitted cost value
      equals a receipt/event value with provenance.
- [ ] Missing runtime token/spend dimensions are omitted, while local wall/coordination and required
      prompt/context byte measurements remain numeric.
- [ ] A manual, stale-digest, invented, undercounted, or overcounted cost vector is refused.
- [ ] The thirteen-extra-call regression reports all thirteen rather than the prior lower total.
- [ ] The source reading exits 0 with `receipt_derived: True`; complete projection/report tests pass.

#### Edge cases

- A runtime with no money API omits `money`; it does not imply zero spend.
- A no-op delivery still has numeric wall/coordination evidence and zero launches derived from an
  actual closed event inventory.
- A receipt from the right run attached to the wrong artifact fails commit/digest binding.

#### Test scenarios

- **Unit:** present/absent native dimensions, duplicate event IDs, missing local event, stale digest,
  and the thirteen-call fixture. Mutation: accept a supplied `cost_vector` string; the manual-value
  refusal test must redden.
- **Integration:** create, commit, digest, and project a disposable authoritative artifact; editing
  one receipt value without recommitting makes projection fail.

#### Dependencies

- Blocked by: IMPL-01
- Blocks: final integration

---

## New patterns this guide introduces

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| Native protected-runtime preflight and record producer | IMPL-01 | `tools/protected_runtime_record.py` | protected verification/outcome/re-audit; IMPL-10 |
| Worker terminal and ownership receipt | IMPL-03 | `tools/worker_terminal_record.py` | `start-impl` integration; IMPL-06 |
| Explicit two-profile brain-memory resolver | IMPL-05 | `brain-memory/setup/profile.py` | setup, doctor, managed pointers/hooks |
| Receipt-derived durable projection | IMPL-10 | `tools/durable_projection.py` | chat and Goal compact projections |

## Execution plan

Runtime and workspace mode are resolved at execution time per
`references/runtime-execution.md`. The plan serializes every overlapping core lifecycle file under
one agent and uses parallelism only where ownership is disjoint. Per-agent model/effort selectors
carry each card's tier; no tier-only wave is needed. All waves belong to one initial
`/start-impl` attempt, and only its fresh verification completes delivery round 1.

### Guide execution wave 1 — root mechanisms (parallel)

- **Agent 1 — Workstream A: delivery evidence boundary** — IMPL-01 — files:
  `tools/protected_runtime_record.py`, protected-actor skills/reference, guard and direct-record tests
  — complexity: XL — reasoning: high
- **Agent 2 — Workstream B: operator-facing skill contracts** — IMPL-02, IMPL-04 — files:
  `guide-me/SKILL.md`, `memory-curate/SKILL.md`, their two dedicated tests — complexity: M —
  reasoning: standard
- **Agent 3 — Workstream C: brain-memory machine profile** — IMPL-05 — files: brain-memory setup,
  profile resolver, managed memory references/docs, brain-memory tests/fixtures — complexity: XL —
  reasoning: high

### Guide execution wave 2 — worker boundary and independent skill consumers (parallel; after wave 1)

- **Agent 1 — Workstream A: delivery evidence boundary** — IMPL-03 — files:
  `tools/worker_terminal_record.py`, `tools/launch_preconditions.py`, `start-impl/SKILL.md`,
  `references/worker-execution-protocol.md`, guard/report/worker tests — complexity: L — reasoning:
  high
- **Agent 4 — Workstream D: retrospective contract** — IMPL-08 — files:
  `session-learnings/SKILL.md`, `tests/test_session_learnings_invocation_contract.py` — complexity:
  M — reasoning: standard
- **Agent 5 — Workstream E: outcome grammar** — IMPL-09 — files: `outcome-review/SKILL.md`,
  `tests/test_outcome_review_achieved_contract.py` — complexity: S — reasoning: standard

### Guide execution wave 3 — target constraint (after wave 2)

- **Agent 1 — Workstream A: delivery evidence boundary** — IMPL-06 — files:
  `impl-verify/SKILL.md`, `references/worker-execution-protocol.md`, worker record and foreign/runtime
  tests — complexity: L — reasoning: high

### Guide execution wave 4 — durable projection (after waves 1–3)

- **Agent 1 — Workstream A: delivery evidence boundary** — IMPL-10 — files:
  `tools/durable_projection.py`, protected runtime producer, lifecycle/runtime references, projection
  and report tests — complexity: L — reasoning: high

### Guide execution wave 5 — installed-toolkit gate resolution (after wave 4)

- **Agent 1 — Workstream A: delivery evidence boundary** — IMPL-07 — files: lifecycle dispatcher,
  lifecycle/start/verify recipes, dispatcher and foreign-target tests — complexity: L — reasoning:
  high

### Guide execution wave 6 (sequential) — integration and production-floor proof

- Run `./install.sh` after all skill changes, then the complete documented quality block with Node
  22 on PATH, including all Python coverage floors, shellcheck, npm audit normalization, npm tests,
  and Node coverage/lint/format.
- Run `python3 -m unittest tests.test_foreign_repo_gate` explicitly and execute the real staged gate
  in its planted-lookalike fixture.
- Execute every card's named falsifying mutation through managed probes, preserve exact red sets and
  byte-identical restore, then rerun the exact affected test and final full gates.
- Rerun all eighteen source `Read how` commands verbatim and record before/after values in the
  implementation report. Treat a moved string count as corroboration, never as behavioral proof.
- Run `python3 references/finding_guard.py check --root . --base HEAD` and verify the exact process
  exit before commit. No report-only round or adjacent green command can substitute.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies |
|---|---|---|---|---|---|---|
| 1 | 3 | IMPL-01, IMPL-02, IMPL-04, IMPL-05 | XL/M/S/XL | high, standard | default | none |
| 2 | 3 | IMPL-03, IMPL-08, IMPL-09 | L/M/S | high, standard | default | wave 1 |
| 3 | 1 | IMPL-06 | L | high | default | wave 2 |
| 4 | 1 | IMPL-10 | L | high | default | waves 1–3 |
| 5 | 1 | IMPL-07 | L | high | default | wave 4 |
| 6 | 1 sequential | integration | L | high | default | wave 5 |

## Handoff

- Source: `docs/audits/operator-findings-20260830-1244-learning-ingest.md`
- Scope: `docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-01`, `docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-02`, `docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-03`, `docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-04`, `docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-05`, `docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-06`, `docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-07`, `docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-08`, `docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-09`, `docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-10`, `docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-11`, `docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-12`, `docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-13`, `docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-14`, `docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-15`, `docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-16`, `docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-17`, `docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-18`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/operator-findings-20260830-1244-learning-ingest-impl-guide-20260830-1406.md`
