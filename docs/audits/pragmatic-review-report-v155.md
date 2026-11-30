# Pragmatic Review — v155

## Review moment
- **Date:** 2026-11-30 20:48:46
- **Branch:** claude/delivery-overhead-cuts-20261013 (reviewed in detached shared clones at the reviewed commit)
- **Commit:** f2c7743b41a9afc7acf88e079d229d069ee417fd — docs: record O(7) of the consumer-chain cycle after G-414 (residual EFF-01 rejected; target subset empty)
- **Scope:** one reported resume refusal after a same-guide repair round, in the 16.12.48 class form (`references/finding-class.md`, operator decision G-391, "fix classes, not instances").
  - **Subject.** A consumer cycle (travelio-creative cycle 3, toolkit 16.12.54, layout `new`, round bound 5) repaired one partial card on its round-1 guide. The repair's implementation report and its verification both carry round 1's `**Delivery round:** 1 of 5`. `resume` then asks for O(2), and `observe --iter 2 --delivery-round 2` refuses with "linked completed attempts do not cover ledger baseline + 1 through current cost". In the consumer's cycle 2 the same shape passed.
  - **Trigger.** The consumer report and the coordinator's follow-up, relayed in the brief and treated as a claim set: every reading was reproduced on synthetic repositories built the way `DeliveryFlowFixture` builds one, in both layouts. No consumer repository was read.
  - **Toolkit text read:**
    - `tools/round_close.py` (`render_report`, `report`, `report_author`, `_guide_links`, `_attempt_report`, `resume_machine` with its Global-gate successor check, `rounds`/`linked_rounds`/`act_resumed_rounds`, `verification_by_round`, the link replay loop, `_same_attempt`, `render_progress`), `tools/report_preflight.py` (`render_draft`, `draft_errors`, `chain_head_errors`), `tools/report_kit.py` (`generate`, the signer brief), `tools/wave_driver.py` (`launch_verify`, `DECISIONS_HEADING`, `_owned_paths`), `tools/context_packet.py` (`protected_payload`), `tools/global_gate_resumption.py` (`read`, `report_errors`), `tools/round_evidence.py` (`_unadmitted_writer_act`, the adoption reader), `references/finding_guard.py` (`inline_repair_bound`).
    - `references/review-cycle-phase-contract.py` (`FrozenPredecessorAttempt`, `_advance_delivery_round`), `review-cycle/SKILL.md`, `start-impl/SKILL.md`, `impl-guide/SKILL.md`, `impl-verify/SKILL.md`, `references/prototype-delivery-phase-machine.md`, `references/review-lifecycle.md`, `references/continuous-mode.md`, `references/package-intake.md`, `references/measurement-corrections.md`, `references/implementation-report-authorship.md`, `CLAUDE.md` (Lifecycle, read from disk at the commit), `references/finding-class.md`, `references/inline-repair.md`, `references/untrusted-content.md`.
    - `docs/audits/pragmatic-review-report-v118.md` (CR-01, T-round), `docs/audits/pragmatic-review-report-v153.md` (format).
    - Tests: `tests/test_delivery_flow_e2e.py` (`DeliveryFlowFixture`, `first_chain_round`, `repair_chain_card`, `launch_verify`), `tests/test_consumer_chain_e2e_6.py`, `tests/test_round_close_2.py` (`RemeasurementResumeTests`), `tests/test_round_close_effect_branch.py`, `tests/test_observation_targets.py`.
  - **Where readings ran.**
    - `/private/tmp/claude-501/r155`: a shared clone detached at the reviewed commit, with only the reproduction module untracked (`repro/test_v155_repro.py`). Every base reading.
    - `/private/tmp/claude-501/p155`: a fresh shared clone at the reviewed commit with `fix-CR-01.patch` applied. Every patched e2e and unit reading and the revert controls.
    - `…/c30-next-20261116/v155/clone`: the shared clone the brief names. Lint and the census and evidence modules on the patched tree; then reset to the reviewed commit with only this report staged for its gate.
    - Each run sourced `env.sh`, unset `TMUX` and `TMUX_PANE`, set the private `PLUMBRULE_HOST_GATE_LOCK` and used a fresh `TMPDIR` from `mktemp -d` under the system per-user temp directory. One test module per process. No real `claude` or `codex` was started. The readings are in `test.log` (R1–R12).
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.54

## Summary

**A delivery round has two sources of truth, and `resume` trusts the weaker one.** The contracts define a round as one implementation attempt and its fresh verification, so the attempt chain already determines it. `resume` instead reads the round from the verification report's own `**Delivery round:**` line, which a model writes by hand. No producer derives that value or checks it. A repair whose verifier copied the previous round's label therefore costs the cycle its ledger, and the reports are immutable.

- **CR-01 (❌ crit.): `resume` places attempts by a hand-written label instead of by attempt order.** **Instances: 6**, in `tools/round_close.py`. Two are in `_guide_links` (the link's round is the verification's ordinal). Four are in `resume_machine`: the Global-gate successor check and `act_resumed_rounds`, which compare against the blocked report's ordinal.
- **Reproduced in both layouts** (R1). Round 1 leaves IMPL-2 partial, and O(1) is committed. The repair runs through prepare, `close-round --final`, the facts route, `launch-verify --verification <round-1 head>` and the verifier payload, with both reports labelled `1 of 2`. `resume` asks for O(2), and `observe --iter 2 --delivery-round 2` refuses with the consumer's message. With the verification labelled `2 of 2` and the implementation report still `1 of 2` (the cycle-2 shape), everything passes. `resume` never reads the implementation report's label.
- **No producer writes a derived round.** `round_close.render_report` and `report_preflight.render_draft` copy `facts["delivery_round"]` verbatim. The report-kit signer brief, launch-verify and `context_packet.protected_payload` say nothing about the round. So the signer and the verifier each guess. Cycle 2's verifier counted, and cycle 3's copied the implementation report.
- **The fix subtracts the label from every decision `resume` makes** (`fix-CR-01.patch`). One function, `attempt_rounds`, numbers links by attempt order from the ledger's baseline. The label keeps only its recorded bound `n`, which `references/package-intake.md` reads. v118's re-measurement label check can no longer fire, so it is deleted. With the fix the consumer's unchanged committed state records O(2) with its original `observe` call and resumes `verify clean` at rounds `[1, 2]` (R6). No correction command is needed.

**The cost is paid now** by a consumer cycle that cannot record O(2). **Breakage is clean** (R7, R9, R10): every module that reads `resume` passes, along with the chain matrix, the census modules and lint. Two `tests.test_delivery_flow_e2e` cells fail identically at the reviewed commit.

**Lens note.** The patch adds one function and two test modules. The subtraction is the second source of truth: the report's ordinal no longer decides anything in `resume`.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ❌ crit. | `tools/round_close.py`: the six places where `resume` takes an attempt's delivery round from a report's hand-written `**Delivery round:** i of n` ordinal.<br>• `_guide_links` (lines 6018 and 6044) refuses unless `i <= n <= bound`, then stores the verification's `i` as the link's round. `resume_machine` uses that number for `rounds` (the "linked completed attempts" coverage check), `linked_rounds`, `verification_by_round`/`remeasured_by_round` (which observation replays where), the v118 re-measurement check and the JSON `guide_chain[].rounds`.<br>• `resume_machine`'s Global-gate successor check (lines 6650 and 6652) requires both successor labels to equal the blocked report's own ordinal + 1. `act_resumed_rounds` (lines 6841 and 6844) counts an act only when the derived link number equals that ordinal.<br>The value comes from nowhere derived. `render_report` (line 768) and `render_draft` (`tools/report_preflight.py` line 3060) copy `facts["delivery_round"]`. The report-kit signer brief, launch-verify and the verifier payload never name it.<br>Class: `resume` places every completed attempt in delivery-round order by the attempt chain alone, and no value it compares or counts is read from a report's `Delivery round` ordinal; sweep: `python3 -c "import ast,pathlib;p='tools/round_close.py';u=ast.unparse;F=[n for n in ast.parse(pathlib.Path(p).read_text()).body if isinstance(n,ast.FunctionDef) and n.name in('_guide_links','resume_machine')];W=lambda f:list(ast.walk(f));M=lambda f:(lambda m:m.union({g.target.id for c in W(f) if isinstance(c,ast.GeneratorExp) for g in c.generators if isinstance(g.target,ast.Name) and m.intersection(n.id for n in ast.walk(g.iter) if isinstance(n,ast.Name))}))({a.targets[0].id for a in W(f) if isinstance(a,ast.Assign) and isinstance(a.targets[0],ast.Name) and 'DELIVERY_ROUND_FIELD' in u(a.value)});[print(x) for x in sorted({f'{p}:{s.lineno}' for f in F for m in [M(f)] for s in W(f) if isinstance(s,ast.Subscript) and ((isinstance(s.value,ast.Name) and s.value.id in m and u(s.slice)=='1') or u(s.slice)==repr('implementation_order'))})]"`; instances: 6 | **Paid by every repair round whose verifier copies its predecessor's label: a cycle whose next observation is refused, with no lawful step.** Reproduced on the consumer's route in both layouts (R1). `resume` at the repair verification says "write O(2) with round_close.py observe first". `observe --iter 2 --delivery-round 2 --phase repair --round-cost 2` then says "resume: linked completed attempts do not cover ledger baseline + 1 through current cost", because `rounds == [1, 1]`. The reports are committed and immutable. No successor of a verification report exists, and a fresh re-verification of the same implementation report is a re-measurement that keeps the wrong label's link. The consumer's cycle 2 passed only because its verifier happened to write `2 of 5` (R1, the cycle-2 cells). **Fix cost:** none at runtime; `attempt_rounds` is one pass over links `resume` already holds. **Size:** `tools/round_close.py` +56/−17 | **Nothing lawful.** Every chain whose labels were right gets the same numbers. The check `rounds == range(baseline + 1, …)` already forced the first link to `baseline + 1`, and each new attempt to the next integer. Every touched unit module passes (R7: 187 + 131 + 23 + 18 + 13 + 5 + 21 + 18 + 22 + 5 + 1 + 9 + 53 + 43 tests). So does the chain matrix (R10). Two behaviours change on purpose. (1) **A label is no longer refused for its ordinal.** v118's `test_a_remeasurement_keeps_its_implementations_delivery_round` mislabelled a re-measurement `5 of 50` and expected the refusal "must keep its implementation's delivery round". It now asserts the re-measurement is placed in round 4 and spends nothing (`[4, 4]`, `spent_rounds` 4). (2) **An attempt past the bound** is refused with the same message, by comparing the derived round with the label's recorded `n`. `test_attempt_three_cannot_extend_the_two_attempt_package` is unchanged and green (R7). Still read and kept: the label's `n` (`references/package-intake.md`: "A bound below the `n` any verification recorded in `Delivery round: i of n` refuses"). Also kept: `progress`, `_same_attempt`, and the Global-gate act's own reader and draft gate (Priced and kept) | **For:** the contracts define the round by the attempt, never by a field. `review-cycle/SKILL.md`: "`delivery_round` is one executable implementation → fresh independent verification attempt". `references/prototype-delivery-phase-machine.md`: "`implement-1 → verify-1` is round 1 and `implement-2 → verify-2` is round 2: a dirty repair never shares the earlier attempt's delivery-round budget". The templates hold an empty slot: "`**Delivery round:** {N} of {bound}`". **Against:** v118 listed "(b) A re-measurement must keep its implementation's `Delivery round` (T-round)" under "What stays refused". It is a pin added beside v118's fix, not a measured failure: v118's "Recorded justification" reads "None for the refusal". `git log -S` for "linked completed attempts do not cover" gives `288cd96e`, and for "verification needs a Delivery round within its recorded bound" gives `8750997c`; both introduce the coverage and bound checks, not the trust in the ordinal. "successor reports must spend the next existing delivery round" gives `7a672852` (IMPL-12, Global-gate acts). No record names a mislabelled report as a shape to refuse | **Subtract the second source of truth from `resume`.** (1) `attempt_rounds(implementations, first=baseline + 1)` numbers every link. A link whose implementation report differs from its predecessor's opens the next round; a re-measurement keeps it. `resume_machine` renumbers its segments right after reading the ledger baseline. (2) `_guide_links` reads only the label's `n` (`n <= bound`). The derived round must still be `<= n`, so the bound refusal keeps its message. (3) The Global-gate successor check keeps the bound and drops the ordinal: the successor follows the blocked report with a new implementation report, so it is the next round by construction. `act_resumed_rounds` uses the derived numbers. (4) The v118 re-measurement label check is deleted: with derived numbers it cannot fire. No correction command, ledger field or state store is added. Tests: `tests/test_repair_round_label_e2e.py` (legacy) and `tests/test_repair_round_label_e2e_2.py` (layout `new`) drive the consumer's route with both reports labelled `1 of 2` and assert O(2) exits 0 and `resume` gives `verify clean`, rounds `[1, 2]`, spent 2. `AttemptRoundsTests` pins the numbering in both layouts' spellings. `repair_chain_card` gains `delivery_rounds` and `launch_feedback`, and `launch_verify` an optional `verification`. Revert controls: R5. `fix-CR-01.patch` numstat: `14 3 tests/test_delivery_flow_e2e.py`, `93 0 tests/test_repair_round_label_e2e.py`, `13 0 tests/test_repair_round_label_e2e_2.py`, `39 6 tests/test_round_close_2.py`, `56 17 tools/round_close.py`. **Inline fit: no.** R11 reads "it changes more than one file plus one added-only test file", and for the source alone "it changes tools/round_close.py by more than 3 added or removed lines". The subject is a toolkit CR, not an open `IV`/`EFF` of a running chain. P1 route |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v155.md#CR-01` | places where `resume` takes an attempt's delivery round from a report's `Delivery round` ordinal | `python3 -c "import ast,pathlib;p='tools/round_close.py';u=ast.unparse;F=[n for n in ast.parse(pathlib.Path(p).read_text()).body if isinstance(n,ast.FunctionDef) and n.name in('_guide_links','resume_machine')];W=lambda f:list(ast.walk(f));M=lambda f:(lambda m:m.union({g.target.id for c in W(f) if isinstance(c,ast.GeneratorExp) for g in c.generators if isinstance(g.target,ast.Name) and m.intersection(n.id for n in ast.walk(g.iter) if isinstance(n,ast.Name))}))({a.targets[0].id for a in W(f) if isinstance(a,ast.Assign) and isinstance(a.targets[0],ast.Name) and 'DELIVERY_ROUND_FIELD' in u(a.value)});[print(x) for x in sorted({f'{p}:{s.lineno}' for f in F for m in [M(f)] for s in W(f) if isinstance(s,ast.Subscript) and ((isinstance(s.value,ast.Name) and s.value.id in m and u(s.slice)=='1') or u(s.slice)==repr('implementation_order'))})]"`, run from the repository root; proxy: substring tests over the unparsed source of two functions, a `[1]` subscript of a name bound to a `DELIVERY_ROUND_FIELD` search (or iterated from such names) and any `['implementation_order']` subscript; negative control: the patched tree (`fix-CR-01.patch` applied) → no output (R3) | 6 instances: `tools/round_close.py:6018`, `tools/round_close.py:6044`, `tools/round_close.py:6650`, `tools/round_close.py:6652`, `tools/round_close.py:6841`, `tools/round_close.py:6844`; target: 0 |

## Questions answered

1. **(a) Reproductions at `f2c7743b`** (`test.log` R1; each cell alone, one process, fresh `TMPDIR`; 71–113 s).
   - **The shape.** `TWO_CARD_PACKAGE`; round 1 through `first_chain_round` with IMPL-2 `partial`, O(1) committed, `resume` → `verify dirty`, dirty IMPL-2. Then `repair_chain_card` on IMPL-2: `prepare --verification <round-1 head>`, writer commits, `close-round --final`, report-kit, `report-author --role signer`, `round_close.py report`, `launch-verify --verification <round-1 head>`, the verifier's `context_packet.protected_payload` and its report-route publication. Only the two labels vary.
   - **Readings** (R1):

     | Cell | impl label | verify label | `resume` at repair head | `observe --iter 2 --delivery-round 2 --phase repair --round-cost 2` | after O(2) `resume` | `progress` repair round |
     |---|---|---|---|---|---|---|
     | cycle-3 legacy | 1 of 2 | 1 of 2 | 1, "write O(2) … first" | **1**, "linked completed attempts do not cover ledger baseline + 1 through current cost" | — | 1 of 2 |
     | cycle-3 new | 1 of 2 | 1 of 2 | 1, same | **1**, same | — | 1 of 2 |
     | cycle-2 legacy | 1 of 2 | 2 of 2 | 1, same | 0 | 0, `verify clean`, rounds `[1, 2]` | 2 of 2 |
     | cycle-2 new | 1 of 2 | 2 of 2 | 1, same | 0 | 0, `verify clean`, rounds `[1, 2]` | 2 of 2 |

   - **Which producer writes the label, and from what input.**
     - The implementation report: `round_close.py report` → `render_report` (`tools/round_close.py` line 768) prints `facts["delivery_round"]` verbatim. In the facts route that key comes from the signer's `facts-signed.json`; the coordinator relays that the consumer's signer wrote `"1 of 5"` and nothing edited it. `report_kit.generate`'s signer brief lists Summary labels, sections, card IDs and required readings, but no round. `draft_errors` does not check it.
     - The verification: the verifier's draft, `render_draft` (`tools/report_preflight.py` line 3060), copies `facts["delivery_round"]` verbatim. `launch-verify --verification` only adds the previous head to the payload's source tuple. `context_packet.protected_payload` binds the instruction, sources and envelope; it carries no round. A `grep -in "delivery.round"` over `wave_driver.py`, `context_packet.py`, `report_kit.py` and `implementation_authorship.py` finds nothing.
     - So both values are a model's guess. The verifier reads the implementation report in full and can copy its label (cycle 3) or count the chain (cycle 2).
   - **Why cycle 2 differed.** `resume` reads only the verification's label. `_guide_links` searches `verify_text`, never `impl_text`; the implementation report's label is read only for a Global-gate resumption. Cycle 2's verifier wrote `2 of 5`, so `rounds` was `[1, 2]` and the coverage check passed, whatever its implementation report said. The cycle-2 cells reproduce exactly that.

2. **(b) The round is a derived fact. The report's ordinal is a label `resume` should not need.** Every text that defines the round defines it by the attempt:
   - `review-cycle/SKILL.md`: "**Delivery-round identity.** `delivery_round` is one executable implementation → fresh independent verification attempt for one admitted topic/subject/branch: the initial guide's `/start-impl` → verify, each dirty exact repair `/start-impl` → verify, or the first `/start-impl` → verify after an IV/EFF guide. It is **not** a counter of guides, steps, workstreams, phases, guide execution waves, outcomes, or `O(n)` observations."
   - `start-impl/SKILL.md`: "The admitted attempt starts a Review Cycle `delivery_round` and its fresh independent `/impl-verify` ends it. … The guide's first invocation is one round; every dirty exact-repair invocation is the next."
   - `impl-guide/SKILL.md`: "the guide's first `/start-impl` invocation and its fresh independent verify form one round, while every dirty exact repair `/start-impl` → fresh verify is the next round."
   - `references/prototype-delivery-phase-machine.md`: "`delivery_round` counts one executable `/start-impl` attempt ending in its fresh independent `/impl-verify` … Every dirty exact repair starts the next round", and "`implement-1 → verify-1` is round 1 and `implement-2 → verify-2` is round 2: a dirty repair never shares the earlier attempt's delivery-round budget."
   - `CLAUDE.md` (Lifecycle) also counts by attempt identity, never by field: "A report explicitly superseding the same implementation attempt does not consume another delivery round". A re-measurement "necessarily **reuses** the implementation report its predecessor consumed".
   - **The label has no rule of its own.** `start-impl/SKILL.md` and `impl-verify/SKILL.md` give only the slot "`**Delivery round:** {N} of {bound} | `none` outside a Review Cycle`". `references/review-lifecycle.md` does not mention the field. The one rule that reads it reads `n`, not `i`: `references/package-intake.md`, "A bound below the `n` any verification recorded in `Delivery round: i of n` refuses".
   - **So the derivation is right.** `resume` already counts by implementation identity in `rounds` ("A re-measurement reuses its predecessor's implementation: no new round") and then trusts the ordinal of each counted link. CR-01 makes the second half agree with the first.

3. **(c) The class, its sweep and its instances** (R1, R3).
   - **The invariant:** `resume` places each completed attempt in delivery-round order by the attempt chain alone.
   - **Every producer and reader of `Delivery round`** (`grep -n "DELIVERY_ROUND_FIELD\|delivery_round'\]" tools/*.py`, the `link[4]` uses, preflight, launch payloads):

     | Site | Role | In class? |
     |---|---|---|
     | `round_close.py` `_guide_links` (6018, 6044) | the link's round for `resume` | **instances 1–2** |
     | `round_close.py` `resume_machine` Global-gate successor check (6650, 6652) | successor ordinal = blocked ordinal + 1 | **instances 3–4** |
     | `round_close.py` `resume_machine` `act_resumed_rounds` (6841, 6844) | counts an act by the blocked report's ordinal | **instances 5–6** |
     | `link[4]` consumers (`rounds`, `linked_rounds`, `verification_by_round`, the replay loop's re-measurement check, `guide_chain[].rounds`) | consume the instance-1 value | follow from instance 2 |
     | `render_report` (768), `render_draft` (3060) | producers; copy the facts key | the source of the mislabel; outside the class once nothing in `resume` reads the ordinal (dropped recommendation 1) |
     | report-kit signer brief, `launch-verify`, `context_packet.protected_payload` | name no round | no producer |
     | `draft_errors`, `chain_head_errors` | no round check | no reader |
     | `global_gate_resumption.read` (165), `report_errors` (266) | a typed act binds its blocked report by digest; a draft gate for resumed reports | Priced and kept |
     | `render_progress` (8943, 8950, 8954, 9272) | the operator display | Priced and kept |
     | `_same_attempt` (8230) | two reports of one attempt keep one label | Priced and kept |
     | `inner_redispatch.py` (1340), `_ledger_spent_rounds`, `observation_correction` | the ledger's own `Delivery round` column, not a report field | no |

   - **Count: 6 at base, 0 patched** (R3). Each hunk's revert brings back its own cells (R3 controls): the `act_resumed_rounds` hunk two, the successor check two, the link number one.
   - **The smallest fix is the reader side alone.**
     - **Producers that derive** would need the ledger baseline and the replan chain at report-kit time: either a `resume` replay per report (v102 measured 31.8 s on a 498-artifact consumer) or a second chain walker beside `resume`'s.
     - **A staged gate that refuses a mislabelled draft** needs the same derivation. Anchored on the guide's first label instead, it would demand a wrong value after a mislabelled replan's first attempt.
     - Once `resume` derives, the label decides nothing, and neither is needed for correctness. Both are in Additive recommendations found and dropped, and in operator question 2. No second state store is added.

4. **(d) The consumer's lawful route from its unchanged committed state** (R6, the consumer's exact calls on the patched tree, both layouts).
   - **Before the fix there is none.** No verification successor exists. A re-verification of the 1938 report is a re-measurement and keeps the mislabelled 1956 link. A new implementation report would be a third attempt on top of an unrecorded second.
   - **No typed correction command is needed after the fix.** A `correct-round` successor in the style of `correct-head` would also be refused by `_same_attempt`, which requires one attempt's reports to keep one label. Deriving makes the committed `1 of 5` irrelevant to `resume`. The label stays in the immutable reports; `progress` will still print it (Priced and kept).
   - **After the fix is released** (G = the guide, V2 = `…-verify-report-20261130-1956.md`, L = the cycle's live ledger, S1 = the O(1) snapshot):

     ```bash
     python3 <toolkit>/tools/round_close.py resume --root . --guide "$G" --verification "$V2" --ledger "$L"
     #   exit 1: resume: O(1) cardinality/digest does not bind the reconstructed canonical set; … write O(2) with round_close.py observe first
     python3 <toolkit>/tools/round_close.py observe --root . --ledger "$L" --guide "$G" \
       --iter 2 --delivery-round 2 --phase repair --round-cost 2 --progress-render \
       --gate none --terminator none --previous "$S1" \
       [--target-subset <each target ref still open, as the O(1) row recorded its own>]
     #   exit 0: prints the round-2 snapshot path
     # commit the ledger and that snapshot by the route O(1) was committed
     python3 <toolkit>/tools/round_close.py resume --root . --guide "$G" --verification "$V2" --ledger "$L"
     #   exit 0: guide_chain rounds [1, 2]; phase per IMPL-102's verified outcome in 1956
     ```

   - **Measured on the synthetic chain** (R6): the first `resume` 1 as above, `observe` 0, then `resume` 0 with `verify clean`, `guide_chain[0].rounds` `[1, 2]`, in both layouts. In the fixture the repair verifies IMPL-2, so the target subset is empty. The consumer passes its own still-open targets.

5. **(e) Widening one card's declared Scope before repair attempt 3 on the same guide.**
   - **No route amends a committed card's `#### Scope`.** `references/review-lifecycle.md`: "a committed lifecycle artifact is immutable — corrections create a new linked file". None of the three candidates the operator named is a scope amendment:
     - **A new replan guide** is refused while the card is dirty (`_accept_target_iv_guide`; v153 question 2), and a re-card of a dirty card's sources has no typed provenance.
     - **The same-guide committed supplement** (`references/measurement-corrections.md`) adds "Only the exact reader file … to that existing owner's scope", for an independently adjudicated reader defect. It is not a product-path route.
     - **`prepare --decisions`** renders text into the brief. `DECISIONS_PRECEDENCE`: "A line refines its card and never narrows it: it removes no Definition of Done bullet, test or owned file". It changes no ownership reader.
   - **The owning contract for this exact case** is `references/implementation-report-authorship.md`, `### A product path outside the agent line`: "A dirty card whose remaining change lies in a product path its agent line's files cell does not admit keeps the committed guide and takes an `--integration-repair` adoption … Name the path and its reason to the writer through `prepare --decisions`. The `collect`, `close` or `close-round` that collects that writer refuses its bytes until each such path is passed as `--integration-path P --integration-repair P=REASON`; the collection then records writer, agent, path and reason under `integration_adoption`, and the implementation report lists each adopted path as a deviation. A change that needs another card or layer takes a target-IV replan whose card's Scope names it."
   - **So attempt 3 is:**
     - `prepare <G> <wave> <base> --cards <card> --verification <newest head> --decisions <json naming the file and its reason>`;
     - the writer edits it;
     - `close-round … --final --integration-path <file> --integration-repair <file>=<reason>`;
     - the report lists the adopted path as a deviation.
   - The retroactive `capture --unadmitted <register#Decision>` act ("Adopted paths") is a last resort for commits already made, not a prospective route. Nothing needs implementing.

## Readings

- **Base** (`/private/tmp/claude-501/r155`, the reproduction module): R1, the four cells with their step logs and literal refusals.
- **Patched** (`/private/tmp/claude-501/p155`, `fix-CR-01.patch` applied):
  - R3: the sweep at base (6 lines) and patched (no output), with three hunk-revert controls;
  - R4: `tests.test_repair_round_label_e2e` 70 s and `tests.test_repair_round_label_e2e_2` 68 s, each `Ran 1 test`, OK;
  - R5: revert controls (base `tools/round_close.py`, patched tests): both e2e cells fail at `observe` with "linked completed attempts do not cover ledger baseline + 1 through current cost"; `AttemptRoundsTests` errors (`no attribute 'attempt_rounds'`) and the re-measurement test fails on the v118 refusal;
  - R6: the consumer's calls on the patched tree, both layouts;
  - R7: the unit modules that drive `resume`, one process each, all OK: `tests.test_round_close` 187, `tests.test_round_close_2` 131, `tests.test_round_close_effect_branch` 23, `tests.test_global_gate_resumption` 18, `tests.test_observation_targets` 13, `tests.test_observation_zero` 5, `tests.test_observation_correction` 21, `tests.test_launch_outcome_routes` 18, `tests.test_measurement_corrections` 22, `tests.test_round_close_outcome_recovery` 5, `tests.test_round_close_outcome_recovery_3` 1, `tests.test_terminal_effect_branch` 9, `tests.test_round_close_outcome_resume` 53, `tests.test_resume_closures` 43.
- **Evidence clone with the patch** (R8, R9): `ruff format --check .` ("351 files already formatted"), `ruff check .` ("All checks passed!"), `python3 -m mypy` ("Success: no issues found in 55 source files"), all exit `0`; `tests.test_lightweight_contract` 130 (prose-assertion sweep included), `tests.test_source_field_census` 24, `tests.test_git_spawn_census` 42, `tests.test_report_preflight` 72, `tests.test_round_evidence` 234, all OK.
- R10: the chain matrix and the e2e modules on the patched tree, one per process, all OK. `tests.test_delivery_flow_e2e_2` 1 test, 66 s; `_3` 1, 130 s; `_4` 3, 67 s; `_5` 2, 96 s; `_6` 1, 27 s. `tests.test_consumer_chain_e2e_2` 1, 61 s; `_3` 1, 69 s; `_4` 1, 76 s; `_5` 1, 130 s; `_6` 1, 178 s; `_7` 1, 152 s; `_8` 1, 137 s; `_9` 1, 143 s; `_10` 1, 212 s. `tests.test_replan_admission_e2e` 123 s and `_2` 109 s. `tests.test_consumer_chain_e2e` 26 tests, 127 s.
  - `tests.test_delivery_flow_e2e` ran 18 tests with two failures, `test_launcher_relaunch` and `test_refused_workstream`: "DELEGATED_RUN_NOT_DURABLE: choose a persistent wave run directory" from a `/private/tmp` checkout. Both fail identically at the reviewed commit (R10-base). This module holds the changed `repair_chain_card` and `launch_verify` helpers.
- R11: `inline_repair_bound` on the patch's numstat. R12: `git apply --check` on a clean clone at the reviewed commit, exit `0`, and this report's staged gate.

## What was not done

- **The whole suite was not run**, because the brief forbids the whole-tree runner. The modules that drive `resume`, the touched modules, the chain matrix and the census modules were run.
- **Two `tests.test_delivery_flow_e2e` cells fail identically at the reviewed commit** (`test_launcher_relaunch`, `test_refused_workstream`). Their delegated runs refuse a run directory under `/private/tmp`, where the e2e runs were placed (R10-base). They were not rerun from a durable checkout.
- **No producer change is in the patch.** See question 3 and operator question 2.
- **`progress` still prints a committed mislabel** (R6: "1 of 2" after O(2)). It is a display, and it cannot see a continuation's ledger baseline. See Priced and kept.
- **The consumer repository was not read.** The (d) commands come from the synthetic chain; the consumer substitutes its own paths and target subset.

## Open operator questions

1. **Route.** `fix-CR-01.patch` does not fit the inline bound (R11). Land it through the P1 route?
2. **Producers.** After CR-01 the ordinal decides nothing in `resume`, but `progress` and a human reader still see it. Leave the producers as they are (A), or have report-kit print the derived round into the signer brief and the verifier payload (B)? B would read the ledger and replay `resume` at the feedback head once per round.
3. **v118's T-round pin.** CR-01 replaces "a re-measurement that names another delivery round stays refused" with "it is placed in its implementation's round". Confirm.
4. **Release shaping.** This report is consumer-labelled. Its cells reach O(2) and `resume`, not the terminal, so a release that links it needs a `CHAIN_MATRIX` cell or a `NO_CHAIN_SHAPE` reason in `tests/test_consumer_chain_e2e.py`.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| the label's recorded bound `n` | one regex read per link | `references/package-intake.md` reads it: "A bound below the `n` any verification recorded … refuses" | `test_attempt_three_cannot_extend_the_two_attempt_package` green (R7) |
| `render_progress`'s label reading | prints a mislabel ("1 of 2" in R6) | an operator display that decides nothing; counting cannot see a continuation's ledger baseline, which the label carries | R6 |
| `_same_attempt`'s label equality | refuses a same-attempt successor that changes the label | one attempt keeps one label; it decides no position | `tools/round_close.py` line 8230 |
| `global_gate_resumption.read` and `report_errors` | read the blocked report's ordinal | a typed operator act binds the blocked report's bytes by digest; `report_errors` is a draft gate for resumed reports; `resume` no longer takes a position from either | `tests.test_global_gate_resumption` 18 OK (R7) |
| the coverage check `rounds == range(baseline + 1, …)` | none new | it is the ledger-against-attempts check; it now compares the ledger with the attempt count | R6, R7 |

## Additive recommendations found and dropped

- **Producers that derive the round** (report-kit signer brief, verifier payload). This needs the ledger baseline and the replan chain at report time: a `resume` replay per round, or a second chain walker. Operator question 2.
- **A staged-gate check that refuses a mislabelled draft.** It has the same derivation need, and anchored on a guide's first label it could demand a wrong value.
- **A `correct-round` successor command.** Not needed once `resume` derives, and `_same_attempt` would refuse it.
- **A `progress` that counts attempts.** It would need the ledger baseline that `progress` deliberately does not read.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `f2c7743b41a9afc7acf88e079d229d069ee417fd`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v155.md`
