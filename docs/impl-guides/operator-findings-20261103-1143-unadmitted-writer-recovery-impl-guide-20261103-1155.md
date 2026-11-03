# Implementation guide — 16.12.0: an operator-decided recovery for a delivered card whose writer left no record, and four reviews of refusal and display texts

**Toolkit version:** 16.11.1
**Source:** `docs/audits/operator-findings-20261103-1143-unadmitted-writer-recovery.md`, `docs/audits/pragmatic-review-report-v43.md`, `docs/audits/pragmatic-review-report-v44.md`, `docs/audits/pragmatic-review-report-v45.md`, `docs/audits/pragmatic-review-report-v46.md`
**Generated:** 2026-11-03 12:34 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20261103-1143-unadmitted-writer-recovery-impl-guide-20261103-1155-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261103-1143-unadmitted-writer-recovery-impl-guide-20261103-1155.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261103-1155.md`
**Acceptance sweep:** none

## Subject history and triage

This guide plans the 16.12.0 delivery in one guide and one Review Cycle. `docs/audits/operator-decisions-20261103-1150-c23-cycle-delegation-and-admission.md#G-155` admits pragmatic reviews v43 to v46 beside the operator-findings source. The five ordered roots are:
- `docs/audits/operator-findings-20261103-1143-unadmitted-writer-recovery.md` (`OP-01`..`OP-05`), the first source, promoted from the accepted specification `docs/specs/unadmitted-writer-recovery-20261103-1140.md`. It answers Mateusz's request of 2026-11-03 for "jakiejś oficjalnej, odradzanej oczywiście ścieżki recovery" when a writer leaves no record for cards whose code is already integrated.
- `docs/audits/pragmatic-review-report-v43.md` (`CR-01`..`CR-03`), `docs/audits/pragmatic-review-report-v44.md` (`CR-01`, `CR-02`), `docs/audits/pragmatic-review-report-v45.md` (`CR-01`, `CR-02`) and `docs/audits/pragmatic-review-report-v46.md` (`CR-01`): refusal and display texts that consumer sessions reported on 16.11.1, plus one fallback (v44 `CR-01`).

The package stamp `1155` is the coordinator's run identity, shared with the parent cycle plan. This planner wrote both files on 2026-11-03, starting at 11:53 CET.

The severity filter is `low`, so all 13 findings clear it. Each becomes one card, numbered in root order:
- IMPL-1..IMPL-5 plan `OP-01`..`OP-05`;
- IMPL-6..IMPL-8 plan v43 `CR-01`..`CR-03`;
- IMPL-9 and IMPL-10 plan v44 `CR-01` and `CR-02`;
- IMPL-11 and IMPL-12 plan v45 `CR-01` and `CR-02`;
- IMPL-13 plans v46 `CR-01`.

One card per finding keeps each finding's own reading, Definition of Done and verification row. Cards that share files share one agent anyway.

`python3 references/finding_guard.py open --root .` at the planning base lists 69 refs of 1,689 findings: these 13 and 56 others. None of the 56 is a persisting recurrence of these subjects. The nearest neighbours concern other mechanisms:
- `docs/impl-guides/stranded-work-recovery-verify-report-20260902-2052.md#IV-02` is an unchecked evidence cell;
- `docs/audits/operator-findings-20261005-2313-recovery-partial-source-eligibility.md#OP-01` is outcome-measurement recovery eligibility.

This guide proposes nothing `rejected`, `discharged` or `landed` and writes no decision row. The decisions it relies on are already committed (`## Triage notes`). One card, IMPL-2, carries a `**Decision needed:**`: a genuine operator question that the planning reading below raised (`## Triage notes`, Operator question).

Mateusz's standing directions are "nie pytaj tylko działaj" and "Bez efektu produkcyjnego nie ma zmiany". Every card's Definition of Done therefore ends in the production effect its finding's `Read how` measures at the round's result commit. Each card's new test fails against the planning base, so reverting the fix turns a named test red. The delivery has one further production reading. The closing outcome owner of root 1 takes it on a disposable `git clone --shared` copy of `szallasappsource` (`## Triage notes`, Consumer reading). It is recorded beside OP-01's verdict and never changes it, because the fixture test is that verdict's basis.

Planning base and evidence:
- The planning base is `d7179f7cecd3395f9e1aee9e4589ce2f7fabc8f9`, which commits G-155 and X-09.
- The planning base differs from the 16.11.1 release commit `60200a15dd4d9f0707b3f22c5ec46a77b0f0c747` only under `docs/`: `git diff --name-only 60200a15 d7179f7c | grep -v '^docs/'` prints nothing.
- Every planning reading below ran under the published gate's interpreter (`PYTHONPATH=/Users/botmateusz/.claude/skills-runtime/lib/python3.14/site-packages`, `VIRTUAL_ENV` unset) in a disposable `git clone --shared` of the planning base at `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/plan/clone`.
- The pin probe (relation 3) ran in a second disposable clone beside it, `…/plan/probe`.
- Both clones are deleted after the guide's gate.
- The consumer repository `/Users/botmateusz/workspaces/szallas-apps-master/szallasappsource` was only read, every Git command with `GIT_OPTIONAL_LOCKS=0`.

Attempted cycles, derived per subject from the lineage. An attempted cycle wrote a card for the subject, executed it, recorded an outcome, and the subject still did not close.

| Subject | Earlier cycle that named it | Card ref and recorded outcome | Attempted |
|---|---|---|---|
| `OP-01`..`OP-05`, a delivered card whose writer left no record | `docs/audits/pragmatic-review-report-v42.md#CR-01` (16.11.1, closed `landed` by G-154) changed what the final close-round handover names, a different subject. The `szallas` neutral-backend cycle the specification cites is a consumer session, not a card here | not attempted: no guide ever carded a recovery route | 0 |
| v43 `CR-01`, the executor-scope message | `e3aa3e09` (2026-10-08) wrote the one message for two conditions | not attempted: never carded | 0 |
| v43 `CR-02`, the `execution_budget` refusal's pointer | `ee103dad` (2026-09-26) wrote the refusal | not attempted: never carded | 0 |
| v43 `CR-03`, `progress`'s version source | `8e300525` (2026-09-10) added the target-root read | not attempted: never carded | 0 |
| v44 `CR-01`, the sweep's working-directory roots | `a94b29c2` (2026-11-01, `[IMPL-3]`) wrote the default roots. That 16.11.0 cycle released after verification, so it converged; the fallback defect is fresh | not attempted: never carded | 0 |
| v44 `CR-02`, the prune refusal's missing option | `c86d9a42` (2026-09-06) wrote the refusal for `codex_wave.py close --prune` | not attempted: never carded | 0 |
| v45 `CR-01`, the close-round capture refusal | `92b1e57b` (2026-10-14, `[IMPL-1]`) wrote the message | not attempted: never carded | 0 |
| v45 `CR-02`, `refresh`'s self-referring hint | `60353364` (2026-10-09, `[IMPL-11]`) added `refresh` with the pass-through | not attempted: never carded | 0 |
| v46 `CR-01`, `close`'s refusal | `4313a9ac` (2026-10-24, `[IMPL-12]`) wrote the refusal | not attempted: never carded | 0 |

No subject reaches three attempted cycles, or two attempted cycles that each ended with a fresh finding, so the non-converging gate does not fire. Every earlier cycle listed changed tool or test files, so no subject has a paperwork cycle. The origin commits were read with `git log -1 --format='%h %cs %s' <commit>`.

Tiers. No card is `high`, and none repeats a card that recorded `failed` or `partial`.
- IMPL-6, IMPL-9, IMPL-10, IMPL-11, IMPL-12 and IMPL-13 are `economy`. Each changes one refusal text or one fallback in at most three files, with revert-checkable tests, and leaves no design choice open.
- IMPL-5, IMPL-7 and IMPL-8 are economy-sized, but they share Agent 1 with `standard` cards, and an agent carries one tier. Under `#X-09`, economy and standard run on the same Codex Luna pair at its strongest accepted effort, so the uplift costs nothing.
- IMPL-1, IMPL-2, IMPL-3 and IMPL-4 are `standard`.
- No triage line names an architectural reason. The route's design decisions are the operator's (the specification's answers "1 nie, 2 verified, P1-P4 tak"): a capture variant shaped like `--lost`, no new store, an ordinary `verified`, and no delivery round. `## New Patterns This Guide Introduces` fixes the act, block and deviation shapes the cards share, so no card leaves a cross-module design choice to its executor.
- IMPL-4 touches round accounting, and it is not architectural either. The phase contract already counts one round per implementation attempt plus its fresh verify, and nothing in it reads writer admission. The card adds no phase, transition, counter or state. It pins that property with a test and repairs only a refusal the test exposes at its own call site.

All 13 cards therefore run on Codex Luna (the newest Luna release the live catalogue offers) at its strongest accepted effort, through the Claude Workflow delegated pipeline under `#X-09`. No card runs natively.

Wave derivation. Agents are packed by component (union-find over card → file), then checked against the four relations Step 4 names.
- File ownership gives six disjoint components, one agent each:
  - IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-5, IMPL-7 and IMPL-8 (Agent 1). IMPL-1, IMPL-2 and IMPL-5 change `tools/round_evidence.py` and `tests/test_round_evidence.py`. IMPL-3, IMPL-4, IMPL-7 and IMPL-8 change `tests/test_round_close.py`, and IMPL-3, IMPL-4 and IMPL-8 change `tools/round_close.py`.
  - IMPL-6 changes `tools/delegated_routing.py` and `tests/test_delegated_routing.py` (Agent 2). IMPL-1 imports that module's table reader and never edits it.
  - IMPL-9 and IMPL-13 change `tools/evidence_retention.py` and `tests/test_evidence_retention.py` (Agent 3).
  - IMPL-10 changes `tools/codex_wave.py` and `tests/test_codex_wave.py` (Agent 4).
  - IMPL-11 changes `tools/wave_driver.py` and `tests/test_wave_driver.py` (Agent 5).
  - IMPL-12 changes `tools/claude_models.py` and `tests/test_claude_models.py` (Agent 6).
- Dependency.
  - IMPL-2, IMPL-3 and IMPL-5 follow IMPL-1 inside Agent 1. IMPL-1 creates the act reader, the capture block and the deviation grammar they read, and the recovery route IMPL-5's text names.
  - IMPL-4 follows IMPL-1 and IMPL-3. Its test replays a committed history whose report carries IMPL-1's deviation, through the resume IMPL-3 extends.
  - Every blocker sits earlier in the same agent.
- Relation 1 (a card records a measurement over another card's bytes): none. No card's Definition of Done states a byte count, payload size or headroom figure over a repository path.
- Relation 2 (a card extends an artifact a sibling creates this round): none. No card creates a tracked file. The act registers and reports the tests build live in temporary fixture repositories.
- Relation 3 (a card's edit moves a value recorded elsewhere) was derived by running the readers that write and pin the values, at the planning base:
  - `CLAUDE.md`'s context-budget one-liner, in its list form, prints `[]` for every non-test file a card changes: `tools/round_evidence.py`, `tools/round_close.py`, `tools/report_preflight.py`, `tools/terminal_owner.py`, `tools/inner_redispatch.py`, `tools/delegated_routing.py`, `tools/evidence_retention.py`, `tools/codex_wave.py`, `tools/wave_driver.py`, `tools/claude_models.py`, `references/review-cycle-phase-contract.py`, `references/implementation-report-authorship.md`. None lies on an invocation path, no `SKILL.md` changes, and no context re-record is owed.
  - The pinned refusal texts. `grep -rn` over `tests/` found 13 tests that pin a text one of these cards rewrites. With the cards' new texts applied in the probe clone, exactly three failed, each by whole-string equality, and the other ten passed (the IMPL-5, IMPL-7 and IMPL-11 Readings quote the run):
    - `tests.test_report_preflight.VerifierReadinessTests.test_a_zero_padded_card_is_one_card_to_the_readiness_reader`, which IMPL-5 owns;
    - `tests.test_round_close.LedgerInitTests.test_a_fresh_package_reaches_its_first_admitted_writer`, which IMPL-7 owns;
    - `tests.test_wave_driver.DelegatedAndSiblingCloseTests.test_delegated_close_round_captures_codex_record_and_rejects_dirty_worktree`, which IMPL-11 owns.

    Each owning card carries its pinned module in its own Scope, so no two cards rewrite one recorded value.
- Relation 4 (a card whose subject exists only after a sibling's removal): none.
- No pair of Definition-of-Done claims is mutually unsatisfiable. IMPL-5 keeps the `missing card receipts: <cards>` prefix byte-identical, which keeps IMPL-1's negative control and the four unchanged prefix pins true.

One wave therefore holds all 13 cards in six parallel agents.

Wall clock, for sizing only (no card is measured against it). The 16.11.1 release gate spent:
- 1,017.2 s in `tests.test_delivery_flow_e2e` (17 tests; IMPL-1);
- 665.0 s in `tests.test_wave_driver` (IMPL-11);
- 599.6 s in `tests.test_report_content_contract` (IMPL-3);
- 328.2 s in `tests.test_round_close` (IMPL-3, IMPL-4, IMPL-7, IMPL-8);
- 311.3 s in `tests.test_round_evidence` (IMPL-1, IMPL-2, IMPL-5);
- 181.3 s in `tests.test_codex_wave` (IMPL-10);
- 115.7 s in `tests.test_report_preflight` (IMPL-5);
- 80.4 s in `tests.test_inner_redispatch` (IMPL-7);
- 49.4 s in `tests.test_evidence_retention` (IMPL-9, IMPL-13);
- 2.5 s in `tests.test_delegated_routing` (IMPL-6) and 2.0 s in `tests.test_claude_models` (IMPL-12).

The repository declares no whole-set acceptance command, so `**Acceptance sweep:**` is `none`. Each card's own reading and tests are its measurement.

## Triage notes

Decisions this guide relies on, already committed and cited, never restated here as decisions:
- `docs/audits/operator-decisions-20261103-1150-c23-cycle-delegation-and-admission.md#G-155`: v43 to v46 are roots 2 to 5, planned in this one guide beside the operator-findings source. Delivery uses cards with independent verification and one closing outcome per root. The release is the operator's act.
- `docs/audits/operator-decisions-20261103-1150-c23-cycle-delegation-and-admission.md#X-09`: economy and standard implementation under this session's invocation `claude-code:42d256a2-f705-40ec-a846-7f6bfc36a6a5` runs on Codex Luna at its strongest accepted effort, through the Claude Workflow delegated pipeline. `high` stays native Claude, and protected roles stay under the delegated capability floor.
- The specification's decisions, quoted in the source's E-03 ("1 nie, 2 verified, P1-P4 tak, promuj"): the recovery spends no delivery round, a recovered card closes with the ordinary `verified`, the route is a capture variant counted by `collect`, the consumer reading is the closing outcome's, one recovery per card per guide, and writers only.

Operator question (IMPL-2's `**Decision needed:**`). B-03 asks that a named commit "touching a file outside those scopes" be refused. The planning reading in IMPL-2's `#### Reading at guide time` ran that rule over the consumer's real history. At its branch tip, 9 of the 10 cards `IMPL-05`..`IMPL-14` have per-card commits that add or change unit-test files under `app/test/` which neither the card's `#### Scope` nor its agent line declares. Only `IMPL-08`'s commits stay inside. For example, IMPL-05's `8fbb916a8cbc` adds `app/test/primary_button_ds_test.dart`. The question, its two options and their consequences:
- **A — refuse every path outside the named cards' `#### Scope`, as B-03 is written.** The route stays as narrow as specified. On the consumer it recovers `IMPL-08` alone, and the other nine stay `missing card receipts` until an ordinary repair attempt or a re-carding guide re-delivers them. The closing outcome's consumer reading then records `UNADMITTED_WRITER_SCOPE` for those nine.
- **B — let the act name extra paths, each with a reason, and adopt them like `collect`'s integration adoption (recommended).** An optional act cell, `Adopted paths`, lists `path=reason` entries. The capture admits exactly those paths, records them in its `unadmitted_writer` block, and prints the `collect --integration-path P --integration-repair P=REASON` flags that adopt them. That is the mechanism `collect` already gives the integration owner for a named writer's undeclared path (D9-A, `integration_adoption`). An undeclared out-of-scope path still refuses by name, and the verifier re-measures adopted bytes like every other byte of the card. On the consumer, all ten cards can be recovered.

Choices the sources left to the planner, taken here and not operator decisions:
- **One act names one consecutive run.** A worker receipt binds one `(expected_base, final_head)` interval whose tree difference must equal its paths (`tools/worker_terminal_record.py` `_writer_provenance`). `resolve_produced_commit` needs the capture's `observed_head` tree minus its `expected_base` tree to equal its entries. One capture can therefore stand only for one consecutive first-parent run of commits. A card delivered by two runs takes two acts and two captures, and `collection_card_coverage` already admits two receipts for one card when the earlier lands before the later's base.
- **The round's base is derived from Git, never typed.** It is the act's guide's adding commit while that guide has no committed verification. Otherwise it is the adding commit of the guide's verification-chain head, read with `round_close._progress_chain` as `progress` reads it. This is `report_preflight.attempt_base_commit`'s rule, applied before a report exists.
- **"Already recovered once in the same guide" means that a committed implementation report of the act's guide carries a deviation line for the card.** A committed act alone does not count, because a committed act cannot be corrected in place. A mistaken act that never reached a report must not lock its card out.
- **The staged gate's reader.** The check is one function in `tools/report_preflight.py`, called from `implementation_readiness_errors`, which covers draft preflight, publication and before-verifier readiness. A `corpus-sweep` test in `tests/test_report_content_contract.py` calls it too, so the staged gate refuses the report. This repeats the shape `ClaimResolutionBindingTests` already uses for deviation claims. With no act in the repository, the sweep is vacuous over today's corpus.
- **"The terminal" is the ledger `terminal_owner.collect` writes.** A `## Unadmitted writer` section appears only when resume's summary lists a recovered card, so every existing terminal ledger keeps its bytes and digests.
- **`progress` prints one header line, `**Unadmitted writer:**`, only when a recovered card exists.** The eleven-row table and the final `Card outcomes:` line stay as they are. A test reads that line as the display's last (`splitlines()[-1]`).
- **IMPL-4 leaves `references/review-cycle-phase-contract.py` byte-identical** unless its test proves the contract itself counts the recovery.
- **IMPL-9 also covers `list` and `prune`.** v44 `CR-01`'s Location names `roots = args.root or DEFAULT_ROOTS` "for `sweep`, `list` and `prune`". For `list` and `prune`, whose `--repo` repeats, the roots are the ordered union of each repository's default roots, with the legacy roots once.
- **IMPL-7 leaves `tests/test_wave_driver.py` out of its Scope.** v43 `CR-02` names it among the pins that "move with it", but its one pin is a regex search the new text still matches (planning probe).
- **IMPL-13 changes the recommended text, deliberately.** v46 `CR-01` recommends naming "appending the line `Evidence status: closed` to the run's STATE.md". `closed_state` requires that line in every state file a run carries (`STATE.md` and each `RESUME*.md`), so a run that holds a `RESUME*.md` would stay open under the literal text. The message names every state file instead. That is the route `_mark_closed` itself takes.

Source assumptions carried into cards:
- A-01 (the source's own): the consumer branch `claude/nop-figma-parity-20261102` still exists when the closing outcome runs. At planning its tip read `2dd7833fb0e44a3eb02bcdd52992534fec596e5e`, and the consumer is still committing to it. If it is unreadable, the consumer reading is recorded as `unavailable — claude/nop-figma-parity-20261102 unreadable`, and OP-01's fixture test remains its verdict.

Consumer reading (B-12; root 1's closing outcome owner). The closing outcome owner of `docs/audits/operator-findings-20261103-1143-unadmitted-writer-recovery.md` takes it, in its fresh protected session, after the closing verification-chain head exists. The consumer repository is only read. Every write lands in a disposable clone under this project's work root, which is never pushed. Run the commands below in order. `T` is the toolkit checkout at the closing head, `C` is the consumer repository, and `G` is the consumer guide.

1. Setup:
   - `export GIT_OPTIONAL_LOCKS=0`
   - `T=/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`
   - `C=/Users/botmateusz/workspaces/szallas-apps-master/szallasappsource`
   - `G=docs/impl-guides/operator-findings-20261102-1400-nop-figma-parity-impl-guide-20261102-1400.md`
   - `TIP=$(git -C "$C" rev-parse --verify 'claude/nop-figma-parity-20261102^{commit}')`. If this fails, record A-01's `unavailable` and stop.
2. Clone:
   - `K=$(python3 "$T/tools/evidence_retention.py" root clones c23-consumer --repo /Users/botmateusz/workspaces/claude/claude-skills)`
   - `git clone --quiet --shared --no-checkout "$C" "$K/szallas"`
   - `git -C "$K/szallas" checkout --quiet --detach "$TIP"`
3. Inside the clone only, write one act per recovered run into a new register `docs/audits/operator-decisions-<minute stamp>-unadmitted-writer-recovery.md`, then commit it there.
   - A run is the consecutive first-parent commits above `G`'s adding commit `6ab6954efc9d376d3e20ca98d1f2f15520f90161` whose subject ends in a bracket list naming exactly one of `IMPL-05`..`IMPL-14`.
   - Each act's Guide is `G`, Operator `Mateusz (B-12 reading, disposable clone)`, Status `approved`.
   - Under answer B, each run's undeclared paths go into `Adopted paths`, with the reason "a unit test the hand-launched writer added beside its card".
4. For each act: `python3 "$T/tools/round_evidence.py" capture --root "$K/szallas" --expected-base 6ab6954efc9d376d3e20ca98d1f2f15520f90161 --agent "<its agent>" --runtime codex --unadmitted "<register>#<act>"`.
5. Capture as the integration owner every other commit inside a wave's span, so that each wave's writer union is complete. These are the commits with no bracket list, a bracket list naming two cards, or a decision or ledger record.
   - Run the capture from a detached worktree of the clone at that span's last commit: `git -C "$K/szallas" worktree add --detach "$K/wt-<12 hex>" <commit>`, then `capture --root "$K/wt-<12 hex>" --expected-base <first parent of the span> --integration-owner orchestrator:integration-<12 hex>`.
   - Pass `--integration-path` and `--integration-repair` where `collect` asks for them.
6. For each wave N from 3 to 7: `python3 "$T/tools/round_evidence.py" collect --root "$K/szallas" --guide "$G" --wave N --capture <that wave's captures> --admitted-head <the span's last commit>`. Under answer B, add the adoption flags the captures printed.
7. Record:
   - `TIP`;
   - every command with its exit status;
   - per wave, the cards the collection's receipts carry, or the refusal verbatim;
   - the exit status of `git -C "$K/szallas" diff --quiet "$TIP" HEAD -- . ':(exclude)docs/audits/'`, which is 0 when no product byte changed;
   - that no writer was launched.

The planning-time derivation at tip `2dd7833fb0e4` (12-hex SHAs read from `git log --first-parent`) is the comparison base. The outcome owner re-derives it from the branch at outcome time.

| Wave | Recovered runs (card: commits) | Integration-owner spans | Last commit |
|---|---|---|---|
| 3 | `IMPL-05`: `8fbb916a8cbc` | `61182531ad2d` | `61182531ad2d` |
| 4 | `IMPL-08`: `673753c47c79`, `2d3c962028c3`; `IMPL-06`: `9a80fff8fde8`, `0d7db45dc65b`; `IMPL-07`: `d14d4ec82cda`, `5f06e7531060` | `c08709190975` | `c08709190975` |
| 5 | `IMPL-09`: `c301fe0c4898`; `IMPL-11`: `9f4a7bafc2aa` | `c3b6e62c02d9` | `c3b6e62c02d9` |
| 6 | `IMPL-10`: `6a4191b80947`; `IMPL-12`: `7912469f1030` | `4cfbdcf93941`, `dfcb4dc06e6b` | `dfcb4dc06e6b` |
| 7 | `IMPL-14`: `8833482825d1`; `IMPL-13`: `418b5c690530` | `c7ff9c401858`; `dd1e8d36ca45`, `d1301f105c7b` | `d1301f105c7b` |

The expected values are as follows. Under answer A, `UNADMITTED_WRITER_SCOPE` for the nine cards other than `IMPL-08`, and wave 4's collection still lacks `IMPL-06` and `IMPL-07`. Under answer B, every wave's collection carries its cards. A refusal is recorded verbatim and reported to the operator, and it never changes OP-01's verdict.

## Open at planning

- IMPL-2 waits for the operator's answer (`## Triage notes`, Operator question). The coordinator commits the answer as a decision row, then hands it to Agent 1 through `wave_driver.py prepare --decisions` as `{"IMPL-2": "<A or B, one line>"}`.
- The installed toolkit is the primary checkout's `main` at `60200a15dd4d9f0707b3f22c5ec46a77b0f0c747`, 16.11.1. It already carries the project work root, so this package's runs keep their records under the coordinator's evidence root (Execution plan).
- `tools/skill_payload_budget.py` prints a headroom warning for `impl-guide/SKILL.md` (47,675 B, 325 B under the 48,000 B target) and exits 0. The warning predates this guide, and no card grows that file.
- `CLAUDE.md`'s current-state lines, `version.txt` and `CHANGELOG.md` change at the release step, which is the operator's act, after `CLAUDE.md`'s readers run.
- The message to the session "NOP Figma parity 1:1" (the version and the exact command) is a release-step act. Nothing tells it the route exists before a release does.

Outside this guide's scope, and named so their absence is not read as completion:
- the 56 other refs `finding_guard.py open` lists at the planning base;
- the specification's out-of-scope list: admitting a launch after the fact, recovering uncommitted bytes, changing `landed`, and automatic detection that offers the route;
- every `## Priced and kept` row and every dropped recommendation of v43, v44, v45 and v46.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/operator-findings-20261103-1143-unadmitted-writer-recovery.md#OP-01` | operator's committed act → `round_evidence.py capture --unadmitted` → `collect` (`generate_round` → `collection_card_coverage`) → `wave_driver.py launch-verify` readiness (`report_preflight.verifier_readiness_errors` → `collection_reaches`) → an admitted verifier launch; IMPL-1, Agent 1 | `OP-01` reading; the consumer reading (`## Triage notes`) | Orchestrator integration owner; root 1's closing outcome owner for the consumer reading |
| `docs/audits/operator-findings-20261103-1143-unadmitted-writer-recovery.md#OP-02` | `capture --unadmitted` → its named refusals before any write; `round_evidence.py admitted-state` refusing the capture as a protected owner's record; IMPL-2, Agent 1 | `OP-02` reading | Orchestrator integration owner |
| `docs/audits/operator-findings-20261103-1143-unadmitted-writer-recovery.md#OP-03` | the implementation report's author → `## Deviations from plan` → `report_preflight.implementation_readiness_errors` (draft, publication, before-verifier) and the staged gate's report reader → `round_close.py progress` and `resume` → `terminal_owner.collect`'s ledger; IMPL-3, Agent 1 | `OP-03` reading | Orchestrator integration owner |
| `docs/audits/operator-findings-20261103-1143-unadmitted-writer-recovery.md#OP-04` | `round_close.py resume` → `resume_machine` → the phase contract's round accounting and card outcomes; IMPL-4, Agent 1 | `OP-04` reading | Orchestrator integration owner |
| `docs/audits/operator-findings-20261103-1143-unadmitted-writer-recovery.md#OP-05` | `collect` and before-verifier readiness → `collection_card_coverage`'s refusal; IMPL-5, Agent 1 | `OP-05` reading | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v43.md#CR-01` | `wave_driver.py prepare` and `round_evidence.py declare` → `delegated_routing.executor_choice_proof`; IMPL-6, Agent 2 | v43 `CR-01` reading | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v43.md#CR-02` | `wave_driver.py prepare`, `codex_wave.py`, `round_evidence.py declare` and a protected hunt → `inner_redispatch.admit` and `reserved_at`; IMPL-7, Agent 1 | v43 `CR-02` reading | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v43.md#CR-03` | `round_close.py progress` (and `observe --progress-render`) → `render_progress`; IMPL-8, Agent 1 | v43 `CR-03` reading | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v44.md#CR-01` | `/session-wrap-up` → `evidence_retention.py sweep --repo` (and `list`/`prune --repo`) → `main` and `sweep()`'s roots; IMPL-9, Agent 3 | v44 `CR-01` reading | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v44.md#CR-02` | `evidence_retention.py sweep --upstream` and `codex_wave.py close --prune --upstream` → `prune_writers` → `_is_ancestor`; IMPL-10, Agent 4 | v44 `CR-02` reading | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v45.md#CR-01` | `wave_driver.py close-round` → its delegated capture step's `WAVE_DRIVER_COMMIT` refusal; IMPL-11, Agent 5 | v45 `CR-01` reading | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v45.md#CR-02` | `tools/claude_models.py refresh`, run before `prepare`, `report-kit`, `launch-verify` and `launch-outcome` → `refresh`'s capture refusal; IMPL-12, Agent 6 | v45 `CR-02` reading | Orchestrator integration owner |
| `docs/audits/pragmatic-review-report-v46.md#CR-01` | `evidence_retention.py close` → its `cycle_complete` refusal; IMPL-13, Agent 3 | v46 `CR-01` reading | Orchestrator integration owner |

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| The unadmitted-writer act: one approved row of a table whose columns are Decision, Guide, Cards, Commits, Reason, Operator and Status (plus `Adopted paths` under IMPL-2's answer B), committed in a `docs/audits/operator-decisions-*.md` register (or its `docs/plumbrule/audits/` twin) and named `path#Decision` | IMPL-1 | `tools/round_evidence.py`, read through `tools/delegated_routing.py`'s table reader | IMPL-2, IMPL-3, IMPL-4, the consumer reading |
| The `unadmitted_writer` capture block, and the collection's `unadmitted_writer` key | IMPL-1 | `round_evidence.py capture` output; `generate_round`'s result | IMPL-2, IMPL-3 (the report's author copies it), IMPL-4 |
| The deviation line and its parser `unadmitted_writer_deviations` | IMPL-1 | `tools/round_evidence.py` | IMPL-2 (repeat check), IMPL-3 (report check and displays), IMPL-4 (test history) |

**Note:** Cards that CREATE patterns must be implemented BEFORE cards that USE them. The execution plan below reflects this.

The act, as a register carries it (the heading is the reader's convenience; the reader keys on the row's `Decision`):

```text
Unadmitted-writer act

| Decision | Guide | Cards | Commits | Reason | Operator | Status |
|---|---|---|---|---|---|---|
| UW-01 | docs/impl-guides/<guide>.md | IMPL-5 | <40-hex>, <40-hex> | <why no writer record exists> | Mateusz | approved |
```

`Cards` is a comma-separated card list, read as `delegated_routing.decision` reads one. `Commits` lists full 40-character lowercase SHAs, oldest first, separated by `, `, without backticks, each resolved through peeled `^{commit}`.

The capture block carries:
- `decision` (`path#id`) and `guide`;
- `cards` and `commits`;
- `round_base` (the derived base);
- `native_record` (the given path, or `none`) and `native_record_sha256` (its SHA-256, or `none`);
- `tier`, `model`, `effort` and `cost`, each the string `unknown`;
- under answer B, `adopted_paths`.

The deviation line is one line per recovered card in the implementation report's `## Deviations from plan`, exactly in this shape:

```text
unadmitted-writer: IMPL-5 — launch not admitted; decision `docs/audits/operator-decisions-YYYYMMDD-HHMM-<slug>.md#UW-01`; commits `<40-hex>`, `<40-hex>`; native record `<64-hex>`; tier unknown; model unknown; effort unknown; cost unknown
```

A capture without a record writes `native record none` in place of the backticked digest. A list marker (`- ` or `1. `) before `unadmitted-writer:` is admitted.

## Cards

### IMPL-1: `capture --unadmitted` turns an operator-decided, committed delivery into one ordinary capture that `collect` receipts

**Source:** `docs/audits/operator-findings-20261103-1143-unadmitted-writer-recovery.md#OP-01`
**Severity/Priority:** medium
**Workstream:** A — Unadmitted-writer recovery and round-close texts
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5897 tests in 2638.3s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `60200a15dd4d9f0707b3f22c5ec46a77b0f0c747` (the 16.11.1 release gate; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c22-wrapup-20261102/release-16.11.1-gate.log`, SHA-256 `4cf17f8dc88796e300b7ac09341864167cea2232862bbeb5d5ae99a21b922968`; the log names no commit, was written at 21:45 and the release commit landed at 21:45:38, changing only `CHANGELOG.md`, `CLAUDE.md` and `version.txt` over its parent); the planning base `d7179f7cecd3395f9e1aee9e4589ce2f7fabc8f9` differs from it only under `docs/`. Modules: `tests.test_round_evidence` 311.3 s, `tests.test_delivery_flow_e2e` 1017.2 s; the seconds figures are retained only to size the run.

#### Context

`tools/round_evidence.py` `collection_card_coverage` raises `missing card receipts: …` when a required card has no non-integration writer receipt. `collect` (`generate_round`) and before-verifier readiness (`report_preflight.verifier_readiness_errors` → `collection_reaches`) both reach it.

A card whose bytes are committed but whose writer left no record therefore has no capture:
- an ordinary `capture` refuses without a native terminal return (`worker capture requires agent, runtime and native return`);
- `--lost` requires a clean workspace at its expected base and writes no entries;
- `--integration-owner` supplies no card.

The source's E-05..E-07 record why no other exit works. A blocked verification and a re-delivery both re-run writers over bytes that are already there, and a re-delivery whose writers change nothing ends `blocked — no writer commit`.

The consumer case (E-04, reported, and read here only through Git): `IMPL-05`..`IMPL-14` of `szallasappsource`'s guide were launched with plain `codex exec` after `prepare` refused. Their bytes sit on `claude/nop-figma-parity-20261102` as per-card commits, interleaved with cross-card fix and ledger commits.

The receipt's shape decides the capture's. `tools/worker_terminal_record.py` `_writer_provenance` requires each receipt's `(expected_base, final_head)` tree difference to equal its `actual_changed_paths`. One capture can therefore stand for one consecutive first-parent run of commits, which is why one act names one run (`## Triage notes`).

#### Reading at guide time

`docs/audits/operator-findings-20261103-1143-unadmitted-writer-recovery.md#OP-01` — Read how: `python3 -m unittest tests.test_delivery_flow_e2e.DeliveryFlowE2ETests.test_an_unadmitted_writer_recovery_reaches_an_admitted_verifier_launch` — From the repository root. The observable is unittest's own result line, an exact structural reading.

Value at emission: `FAILED (errors=1)` at `db9ea6dd94b1786335f2fa775c1b45f19603a58d`; the test is absent

Re-run at the planning base `d7179f7c` in the planning clone: exit 1, `FAILED (errors=1)`, with `AttributeError: type object 'DeliveryFlowE2ETests' has no attribute 'test_an_unadmitted_writer_recovery_reaches_an_admitted_verifier_launch'`.

Planning readings this Context cites, run in the planning clone:
- `grep -n "missing card receipts" tools/round_evidence.py` prints line 4782, and `grep -n "before-verifier writer provenance" tools/report_preflight.py` prints line 1605, the readiness twin;
- the consumer's history, read with `git -C /Users/botmateusz/workspaces/szallas-apps-master/szallasappsource log --first-parent --reverse --format='%H %s' 6ab6954..claude/nop-figma-parity-20261102`, whose runs are tabled in `## Triage notes`.

#### What to do

1. Add `--unadmitted DECISION` (`path#Decision`) to `capture`, shaped like `--lost`:
   - it names its writer's `--agent` and `--runtime`, as `--lost` does;
   - it takes an optional `--record`, retained by path and SHA-256 and never read;
   - it cannot combine with `--lost` or `--integration-owner` (IMPL-2 names that refusal).
2. Read the act (`## New Patterns This Guide Introduces`) from a committed register at the capture root's `HEAD`:
   - Reuse `tools/delegated_routing.py` `_decision_row`'s table reading with the fields `Guide`, `Cards` and `Commits`, and name every failure `UNADMITTED_WRITER_ACT`.
   - Require the register's working bytes to equal its `HEAD` blob, so an uncommitted or edited register is never read.
   - Import that module; never edit `tools/delegated_routing.py`, which IMPL-6 owns.
3. Build the capture from Git alone, writing nothing:
   - `expected_base` is the first parent of the act's first commit, and `observed_head` is its last commit;
   - `produced_entries` are the tree difference between the two, read from the commits' trees (no `hash-object -w`);
   - `committed` is true and `terminal_state` is `complete`;
   - the owner names the decision and the agent, for example `unadmitted-writer:<Decision>:<agent>`, sanitised as `declared-loss:` is, so two acts for one agent never share an owner;
   - `workspace` and `worktree_list` are the capture root's, whose status must be clean, as every capture requires;
   - the `unadmitted_writer` block is added.
4. In `generate_round`, a snapshot carrying the block is an ordinary named writer:
   - it gets its agent's cards from the plan, and its receipt is built exactly as any committed capture's is;
   - a block whose `cards` differ from the agent's cards in the collected scope is refused by name;
   - the result gains `unadmitted_writer`, the list of the blocks, kept conditional as `integration_adoption` is, so a collection without one keeps its exact four-key result.
5. Add the deviation grammar to `tools/round_evidence.py`: one constant describing the line, and one parser, `unadmitted_writer_deviations(report_text)`, returning one record per line (card, decision, commits, native record digest or `none`). IMPL-2, IMPL-3 and IMPL-4 read it; this card gives it unit tests only.
6. Write unit tests in `tests/test_round_evidence.py`:
   - the capture's fields with and without `--record`;
   - the capture never admits a protected owner (`admitted_state` refuses it, as it refuses the declared-loss capture);
   - the repository's `git status --porcelain` and `git count-objects -v` read the same before and after;
   - `collect` counts the capture as its agent's cards' receipt and carries the block;
   - the parser reads a line, a list-marked line and a `native record none` line, and returns nothing for prose that mentions `unadmitted-writer` mid-sentence.
7. Write the e2e test `test_an_unadmitted_writer_recovery_reaches_an_admitted_verifier_launch` in `tests/test_delivery_flow_e2e.py`. Build it from the module's own helpers in `test_skipped_card`'s shape: a manual implementation report, `_include_report_commit`, and `launch_verify` with the collections. The flow:
   - commit a card's bytes outside `prepare`, with no writer launch, record or worktree for its agent;
   - commit an act naming that agent's cards and that commit;
   - capture it with `--unadmitted`, collect it, and write the report with the card's deviation line (so IMPL-3's check also passes it);
   - cover the act's own commit with an integration-owner capture, as `_include_report_commit` covers the report commit. That commit is a lifecycle commit above the card's and must be inside the writer union the readiness check rebuilds;
   - launch the verifier.

   For the negative control, capture the same card commit as the integration owner instead of with `--unadmitted`. The bytes are then inside the writer union, and only the card's receipt is missing, which is the consumer's state before a recovery.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `tools/round_evidence.py`, `tests/test_round_evidence.py`, `tests/test_delivery_flow_e2e.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `test_an_unadmitted_writer_recovery_reaches_an_admitted_verifier_launch` exists and passes, and it fails against the planning base. On the fixture it shows each of these in one flow:
  - `capture --unadmitted` exits 0, and its block names the act, the commit and `native_record` `none`;
  - `collect` exits 0, and its receipts attribute the recovered card to the unadmitted owner;
  - `launch_verify` returns `("ok", "launch-verify")`;
  - with the card's commit captured by the integration owner instead (What to do 7's negative control), the same launch refuses with `missing card receipts: <the card>`;
  - the fixture's writer stub is never invoked for the recovered card, and no writer record or worktree exists for its agent;
  - `git diff --quiet <the card's commit> HEAD -- src` exits 0 at the launch's head, so no product byte changed after the card's commit.
- [ ] The unit tests of What to do 6 exist and pass. With `--record` the block carries the record's resolved path and SHA-256; without it, both read `none`. Both captures refuse as a protected record in `admitted_state`.
- [ ] A collection without an unadmitted capture keeps its exact four-key result, `manifest`, `receipts`, `terminal_records` and `writers`. The existing test asserting it passes unchanged.
- [ ] `test_a_killed_codex_writer_is_captured_as_a_declared_loss`, `test_a_declared_loss_capture_covers_its_cards_with_a_bounded_shutdown_receipt` and `test_skipped_card` pass unchanged.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: `OP-01`'s reading, run from the toolkit repository root at the round's result commit under the published gate's interpreter, prints `OK`. The consumer reading (`## Triage notes`) is root 1's closing outcome observation, not this bullet's verdict.

#### Edge cases
- A capture never reads the working tree's product bytes. A card whose bytes are uncommitted stays ordinary capture or `--lost` (out of scope).
- A non-JSON or empty `--record` file is accepted and only digested, so its bytes never change admission.
- Two acts naming one agent's two runs yield two captures with different owners, and `collect` admits both receipts for that card, because the earlier run's head is an ancestor of the later run's base.
- A block naming a card its agent does not carry in the collected scope is refused by name, never re-attributed.

#### Test scenarios
- **Unit:** a fixture repository with a committed act and one commit captures to `expected_base` equal to that commit's parent and `produced_entries` equal to that commit's change; `git count-objects -v` reads the same before and after.
- **Integration:** the e2e flow above reaches `("ok", "launch-verify")` with the recovered card's receipt. With the same commit carried only by an integration-owner capture, it refuses `missing card receipts: <the card>`.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-2, IMPL-3, IMPL-4, IMPL-5

### IMPL-2: The recovery refuses by name, before writing anything, outside its act, its range, its scope and its role

**Source:** `docs/audits/operator-findings-20261103-1143-unadmitted-writer-recovery.md#OP-02`
**Severity/Priority:** medium
**Workstream:** A — Unadmitted-writer recovery and round-close texts
**Wave:** 1
**Reasoning tier:** standard
**Decision needed:** Does `capture --unadmitted` refuse every path outside the named cards' `#### Scope`, as B-03 is written (A), or may the act name extra paths, each with a reason, which the capture admits and `collect` adopts through its existing `--integration-path`/`--integration-repair` adoption (B, recommended)?
**Test baseline:** `Ran 5897 tests in 2638.3s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `60200a15dd4d9f0707b3f22c5ec46a77b0f0c747` (the 16.11.1 release gate; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c22-wrapup-20261102/release-16.11.1-gate.log`, SHA-256 `4cf17f8dc88796e300b7ac09341864167cea2232862bbeb5d5ae99a21b922968`); the planning base `d7179f7cecd3395f9e1aee9e4589ce2f7fabc8f9` differs from it only under `docs/`. Modules: `tests.test_round_evidence` 311.3 s; the seconds figure is retained only to size the run.

#### Context

B-02, B-03, B-13 and B-14 are the route's boundary. Only a committed operator row starts it. Git, never a claim, places its commits. One recovery is allowed per card per guide. It recovers writers only, never a protected verifier's or outcome owner's evidence. IMPL-1 builds the route; this card makes each boundary refuse by its own name before any object, file or output is written.

`round_evidence.py main` prints `round evidence blocked: <reason>` on stderr, prints nothing on stdout, and exits 1 for every refusal, so a refusal leaves no capture by construction once it precedes every write.

The operator question (`## Triage notes`) comes from running B-03's rule over the consumer's real history, which the planning reading below quotes.

#### Reading at guide time

`docs/audits/operator-findings-20261103-1143-unadmitted-writer-recovery.md#OP-02` — Read how: `python3 -m unittest tests.test_round_evidence.RoundEvidenceTests.test_an_unadmitted_recovery_refuses_outside_its_decision_range_scope_and_role` — From the repository root. The observable is unittest's own result line, an exact structural reading.

Value at emission: `FAILED (errors=1)` at `db9ea6dd94b1786335f2fa775c1b45f19603a58d`; the test is absent

Re-run at the planning base `d7179f7c` in the planning clone: exit 1, `FAILED (errors=1)`, with `AttributeError: type object 'RoundEvidenceTests' has no attribute 'test_an_unadmitted_recovery_refuses_outside_its_decision_range_scope_and_role'`.

Planning reading behind the operator question (a named manual observation: the planner ran it from the planning clone's root and read its output). It classifies each first-parent commit of the consumer branch above the consumer guide's adding commit `6ab6954efc9d376d3e20ca98d1f2f15520f90161` by its subject's trailing bracket list. For each commit naming exactly one of `IMPL-05`..`IMPL-14`, it prints the paths outside that card's `#### Scope`, read with this toolkit's own `card_sections`, `card_scope_paths` and `outside_ownership`:

```
python3 - /Users/botmateusz/workspaces/szallas-apps-master/szallasappsource <consumer guide bytes from git show claude/nop-figma-parity-20261102:docs/impl-guides/operator-findings-20261102-1400-nop-figma-parity-impl-guide-20261102-1400.md, saved to a scratch file> <<'EOF'
import re,subprocess,sys;sys.path.insert(0,'.')
from tools.round_evidence import card_sections,card_scope_paths,outside_ownership
C,g=sys.argv[1],open(sys.argv[2]).read();s=card_sections(g)
git=lambda *a:subprocess.run(['git','-C',C,*a],capture_output=True,text=True,check=True).stdout
for line in git('log','--first-parent','--reverse','--format=%H %s','6ab6954..claude/nop-figma-parity-20261102').splitlines():
    sha,subj=line.split(' ',1);tag=re.findall(r'\[([^\]]*)\]\s*$',subj)
    cards=[c.strip() for c in tag[0].split(',')] if tag else []
    if len(cards)==1 and cards[0] in {f'IMPL-{n:02d}' for n in range(5,15)}:
        paths=[p for p in git('diff-tree','--no-commit-id','--name-only','-r',sha).split('\n') if p]
        print(cards[0],sha[:12],outside_ownership(card_scope_paths(s['IMPL-%d'%int(cards[0][5:])]),paths))
EOF
```

At tip `2dd7833fb0e4` (2026-11-03), with `GIT_OPTIONAL_LOCKS=0`, it printed an empty list for `IMPL-08`'s `673753c47c79` and `2d3c962028c3`, and for each card's ledger commit. It printed one or more `app/test/*_test.dart` paths for the feature commit of every other card:
- `IMPL-05` `8fbb916a8cbc`: `['app/test/primary_button_ds_test.dart']`
- `IMPL-06` `9a80fff8fde8`: `['app/test/home_screen_test.dart', 'app/test/home_spacing_test.dart']`
- `IMPL-07` `d14d4ec82cda` and `IMPL-11` `9f4a7bafc2aa`: `['app/test/build_length_probe_test.dart']`
- `IMPL-09` `c301fe0c4898`: five paths
- `IMPL-10` `6a4191b80947`: `['app/test/booking_flow_test.dart', 'app/tool/arb_check.py']`
- `IMPL-12` `7912469f1030`: three paths
- `IMPL-13` `418b5c690530`: seven paths
- `IMPL-14` `8833482825d1`: three paths

The consumer cards' Scope declares `app/test/figma_parity/` but not those unit tests, which their own Test scenarios ask for.

#### What to do

1. Refuse each case below by its own name. Every refusal comes before any object, file or output is written: the command exits 1, prints nothing on stdout, and stderr reads `round evidence blocked: <NAME>: …`.
   - `UNADMITTED_WRITER_ACT`: no committed, approved, complete act row at `path#Decision`. That covers:
     - a register that is absent, untracked, or edited against its `HEAD` blob;
     - a register that is not an `operator-decisions-*.md` under the audit directory;
     - a missing or duplicate row, or one not `approved`;
     - a `Commits` cell holding a non-SHA or an unresolvable SHA;
     - a `Guide` cell that names no committed guide.
   - `UNADMITTED_WRITER_CARDS`: the act's `Cards` differ from `--agent`'s cards in the act's guide's execution plan, which includes another card, a missing card, and an agent the plan does not have.
   - `UNADMITTED_WRITER_RANGE`: any of these cases:
     - a named commit is not an ancestor of the capture root's `HEAD`;
     - a named commit is not strictly above the round's base Git derives (`## Triage notes`);
     - `--expected-base` differs from that base;
     - the named commits are not one consecutive first-parent run in order;
     - the run holds a merge commit.
   - `UNADMITTED_WRITER_SCOPE`: a named commit's diff touches a path outside the union of the act's cards' `#### Scope` `- Files:` and `- New files:` paths. Read the union with `card_sections` and `card_scope_paths`, and match an exact path or a `dir/` prefix as `outside_ownership` does. The refusal names the path and the commit.
   - `UNADMITTED_WRITER_REPEAT`: a committed implementation report of the act's guide already carries a deviation line for one of the act's cards. Read the guide's reports as `progress` reads them (`round_close._progress_chain`) with IMPL-1's parser.
   - `UNADMITTED_WRITER_ROLE`: any of these cases:
     - `--unadmitted` together with `--integration-owner` or `--lost`;
     - an `--agent` that is not a writer agent of the guide's plan, such as a protected verifier's or an outcome owner's name;
     - a named commit that adds or changes a verification report (`*-verify-report-*.md`), an outcome review (`outcome-review-*.md`) or a terminal ledger, even inside a card's Scope.
2. Apply the operator's answer to the Decision needed (`## Triage notes`), as `prepare --decisions` hands it:
   - **A:** `UNADMITTED_WRITER_SCOPE` refuses every path outside the Scope union, as step 1 states.
   - **B:** the act may carry an `Adopted paths` cell, `path=reason` entries separated by `; `, each reason nonempty. The capture admits exactly those paths beyond the Scope union, records them in the block as `adopted_paths`, and prints the matching `collect --integration-path <path> --integration-repair <path>=<reason>` flags on stderr after its JSON. A path neither in the Scope union nor adopted still refuses `UNADMITTED_WRITER_SCOPE`. A protected owner's evidence path is never adoptable, and refuses `UNADMITTED_WRITER_ROLE`.
3. Write `test_an_unadmitted_recovery_refuses_outside_its_decision_range_scope_and_role` with one `subTest` per case above.
   - Each case asserts exit 1, its name, empty stdout, and an unchanged `git status --porcelain` and `git count-objects -v`.
   - Add one positive control: the same fixture with a valid act captures with exit 0, so every refusal is shown to be caused by its own case.
   - Add one check of the protected boundary: the valid capture, handed to `round_evidence.py admitted-state` as a protected owner's record, is refused, as the declared-loss capture is.
   - Under B, add one case where an adopted path captures and one where an unadopted out-of-scope path still refuses.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `tools/round_evidence.py`, `tests/test_round_evidence.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `test_an_unadmitted_recovery_refuses_outside_its_decision_range_scope_and_role` exists and passes, and it fails against the planning base. It holds one case per refusal of What to do 1, each asserting its name, exit 1, empty stdout and unchanged repository state.
- [ ] The positive control in the same test captures with exit 0 from the same fixture with a valid act.
- [ ] The repeat case reads a committed implementation report of the act's guide that carries the card's deviation line. A second guide's report naming the same card id does not trigger it.
- [ ] Under answer B, the adopted path captures and is listed in `adopted_paths` and in the printed `collect` flags; an unadopted out-of-scope path still refuses `UNADMITTED_WRITER_SCOPE`. Under answer A, the act carries no `Adopted paths` cell, and a row that has one is refused `UNADMITTED_WRITER_ACT`.
- [ ] IMPL-1's tests pass unchanged.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: `OP-02`'s reading, run from the toolkit repository root at the round's result commit under the published gate's interpreter, prints `OK`.

#### Edge cases
- A register that is staged but not committed refuses `UNADMITTED_WRITER_ACT`. So does a committed register whose working copy was edited afterwards.
- An act for one guide never recovers a card of another guide. Its `Guide` cell selects the plan, the Scope union and the repeat check.
- Re-running one capture before any report carries its deviation is admitted. It prints the same JSON except `captured_at`.
- A commit equal to the derived base refuses `UNADMITTED_WRITER_RANGE`, because "above the base" is strict.

#### Test scenarios
- **Unit:** in a fixture repository whose committed act names `IMPL-1` and one commit touching `src/b.py` outside `IMPL-1`'s `src/a.py` Scope, `capture --unadmitted` exits 1 with `UNADMITTED_WRITER_SCOPE` naming `src/b.py` and the commit, and stdout is empty.
- **Integration:** a fixture guide with one implementation report carrying `IMPL-1`'s deviation line refuses a second act for `IMPL-1` with `UNADMITTED_WRITER_REPEAT`, while the same act against a second guide is admitted.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: nothing

### IMPL-3: The implementation report states the unadmitted writer, the staged gate refuses a report that does not, and `progress`, `resume` and the terminal print it

**Source:** `docs/audits/operator-findings-20261103-1143-unadmitted-writer-recovery.md#OP-03`
**Severity/Priority:** medium
**Workstream:** A — Unadmitted-writer recovery and round-close texts
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_report_content_contract.py`
**Test baseline:** `Ran 5897 tests in 2638.3s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `60200a15dd4d9f0707b3f22c5ec46a77b0f0c747` (the 16.11.1 release gate; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c22-wrapup-20261102/release-16.11.1-gate.log`, SHA-256 `4cf17f8dc88796e300b7ac09341864167cea2232862bbeb5d5ae99a21b922968`); the planning base `d7179f7cecd3395f9e1aee9e4589ce2f7fabc8f9` differs from it only under `docs/`. Modules: `tests.test_round_close` 328.2 s, `tests.test_report_content_contract` 599.6 s, `tests.test_terminal_owner` 962.0 s; the seconds figures are retained only to size the run.

#### Context

B-06 asks that the report never claim that the recovered launch was admitted. It carries one explicit deviation per recovered card, with tier, model, effort and cost `unknown`, and the readers print it. Five places read or render a report today, and none of them knows the deviation:
- `report_preflight.implementation_readiness_errors` runs "the consumer readers resume will apply" in draft preflight, `round_close.py report` publication and before-verifier readiness.
- The implementation role's staged gate runs `GateId.REPORT_READER` (`tests.test_report_content_contract`, `tests.test_report_content_contract_2`) among its readers, whose `ClaimResolutionBindingTests` already applies a deviation-claim reader as a `corpus-sweep` that the staged gate narrows to the staged report.
- `render_progress` writes a fixed header block, the eleven-row table, `Rounds detail:` and a final `Card outcomes:` line that `RoundCloseProgressTests` reads as `splitlines()[-1]`.
- `resume_machine` returns the `round-close-resume-v1` summary, and no test pins its key set.
- `terminal_owner.collect` writes the terminal ledger from resume's machine and summary, with conditional sections such as `## Operator gate evidence`.

#### Reading at guide time

`docs/audits/operator-findings-20261103-1143-unadmitted-writer-recovery.md#OP-03` — Read how: `python3 -m unittest tests.test_round_close.RoundCloseProgressTests.test_progress_resume_and_terminal_print_the_unadmitted_writer_deviation` — From the repository root. The observable is unittest's own result line, an exact structural reading.

Value at emission: `FAILED (errors=1)` at `db9ea6dd94b1786335f2fa775c1b45f19603a58d`; the test is absent

Re-run at the planning base `d7179f7c` in the planning clone: exit 1, `FAILED (errors=1)`, with `AttributeError: type object 'RoundCloseProgressTests' has no attribute 'test_progress_resume_and_terminal_print_the_unadmitted_writer_deviation'`.

Planning readings this Context cites: `grep -n 'GateId.REPORT_READER' references/finding_guard.py` lists it among the implementation role's gates. `grep -n 'splitlines()\[-1\]' tests/test_round_close.py` finds the last-line reader. `grep -rln '"round-close-resume-v1"' tests/` prints only `tests/test_evidence_retention.py`, which reads the schema and `cycle_complete`.

#### What to do

1. Add one reader, `report_preflight.unadmitted_writer_errors(text, *, root, artifact_path)`.
   - It finds the committed approved acts whose `Guide` is the report's Source guide and whose commits all lie inside this report's attempt, by ancestry: above `attempt_base_commit(text, root)` and at or below the report's `Result commit`.
   - For every card of those acts that the report attempts, it requires exactly one deviation line in `## Deviations from plan` that matches the act: the decision ref, the commits, a record digest or `none`, `launch not admitted`, and the four `unknown` words.
   - It refuses a deviation line that no such act backs, and one for a card the report does not attempt.
   - Each refusal names the exact line to add, or the line to remove.
   - For a report whose guide no committed act names, it reads nothing beyond the registers. It reads both artifact roots.
2. Call the reader from `implementation_readiness_errors`. Also call it from a new `corpus-sweep` test in `tests/test_report_content_contract.py` over committed and staged implementation reports, following `ClaimResolutionBindingTests`' shape, so the staged gate refuses a staged report. Add a `whole-tree` control that proves the reader fails on a fixture report missing its line.
3. Add one function in `round_close.py` that collects each recovered card's deviation line from the chain's committed implementation reports (IMPL-1's parser), and use it in three places:
   - `render_progress` adds `unadmitted_writer` to its JSON (`[]` when none). When at least one recovered card exists, it prints one header line, `**Unadmitted writer:** <each card's deviation line, '; '-joined>`, before the table. The eleven rows and the final `Card outcomes:` line stay unchanged.
   - `resume_machine`'s summary adds `unadmitted_writer`, a list of `{card, report, deviation}`, which is `[]` when none.
   - `terminal_owner.collect`'s ledger gains a `## Unadmitted writer` section listing each deviation line from resume's summary. One function renders the section, and the ledger omits it when the list is empty.
4. In `references/implementation-report-authorship.md`, right after the `--lost` paragraph, add at most three sentences. They name `capture --unadmitted` as a last resort under a committed operator act, and say that the report carries one deviation line per recovered card in the exact shape `## New Patterns This Guide Introduces` fixes, with tier, model, effort and cost `unknown`.
5. Write `test_progress_resume_and_terminal_print_the_unadmitted_writer_deviation` in `RoundCloseProgressTests`.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `tools/report_preflight.py`, `tools/round_close.py`, `tools/terminal_owner.py`, `tests/test_round_close.py`, `tests/test_report_content_contract.py`, `references/implementation-report-authorship.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `test_progress_resume_and_terminal_print_the_unadmitted_writer_deviation` exists and passes, and it fails against the planning base. The fixture chain holds a committed act and a round-1 implementation report that carries `IMPL-1`'s deviation line. Over it:
  - `render_progress`'s display carries the `**Unadmitted writer:**` line with that deviation, and its JSON `unadmitted_writer` names `IMPL-1`;
  - resume's summary `unadmitted_writer` names `IMPL-1` and the report;
  - the terminal section, rendered from that summary, prints the line;
  - the same report with the line removed is refused by `implementation_readiness_errors` with the message naming the missing line.
- [ ] The new `corpus-sweep` test in `tests/test_report_content_contract.py` passes over the repository's committed reports at the round's result commit. Its `whole-tree` control fails the reader on a fixture report missing its line.
- [ ] A chain with no act prints no `**Unadmitted writer:**` line and an empty `unadmitted_writer` in both JSON outputs. Existing `RoundCloseProgressTests` pass unchanged, the final-line reader among them.
- [ ] `tests.test_terminal_owner.TerminalOwnerTests` passes unchanged, so every terminal ledger without a recovered card keeps its bytes.
- [ ] `references/implementation-report-authorship.md` still carries the clause `` `round_evidence.py capture --lost <reason>` `` that `tests/test_runtime_execution_contract.py` reads, and the module's prose tests pass.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: `OP-03`'s reading, run from the toolkit repository root at the round's result commit under the published gate's interpreter, prints `OK`.

#### Edge cases
- An act whose commits lie below the report's attempt base, recovered in an earlier attempt, owes this report no line. A later repair report of the same guide passes without one.
- A deviation line for a card the report does not attempt is refused by name, never ignored.
- The phrase `unadmitted-writer` in other prose, such as a sentence that mentions it mid-line, creates no deviation and owes no act.
- A guide with reports under `docs/plumbrule/impl-guides/` is read as one under `docs/impl-guides/` is.

#### Test scenarios
- **Unit:** `unadmitted_writer_errors` over a report attempting `IMPL-1`, with a committed act inside its attempt, returns one error naming the exact missing line. Over the same report carrying that line, it returns `[]`.
- **Integration:** the OP-03 test drives `progress`, `resume` and the terminal section over one committed fixture history and finds the same deviation line in all three outputs.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: IMPL-4

### IMPL-4: A recovery spends no delivery round, and a recovered card closes by the ordinary verdict

**Source:** `docs/audits/operator-findings-20261103-1143-unadmitted-writer-recovery.md#OP-04`
**Severity/Priority:** medium
**Workstream:** A — Unadmitted-writer recovery and round-close texts
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5897 tests in 2638.3s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `60200a15dd4d9f0707b3f22c5ec46a77b0f0c747` (the 16.11.1 release gate; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c22-wrapup-20261102/release-16.11.1-gate.log`, SHA-256 `4cf17f8dc88796e300b7ac09341864167cea2232862bbeb5d5ae99a21b922968`); the planning base `d7179f7cecd3395f9e1aee9e4589ce2f7fabc8f9` differs from it only under `docs/`. Modules: `tests.test_round_close` 328.2 s; the seconds figure is retained only to size the run.

#### Context

The specification's decisions 1 and 2 ("1 nie, 2 verified") ask that a recovery spend no delivery round and that a recovered card close by the ordinary verdict. The verification that follows is the round's ordinary attempt. A passing card is `verified`, and a failing one `partial` or `failed`.

`resume_machine` derives completed rounds from each segment's implementation-and-verification links and the ledger's observations, and admits each attempt through the phase contract's `begin_implementation_attempt`. Neither reads writer admission. A recovered card that the round's own implementation report attempts is therefore an ordinary attempted card, and this card pins that.

The verifier's whole re-measurement needs no code. `impl-verify` measures every card's Definition of Done itself, and `references/protected-delivery-evidence.md` `## Whole-block evidence reuse` admits reuse only with complete writer terminal evidence, which a recovered card lacks, so its block reruns.

#### Reading at guide time

`docs/audits/operator-findings-20261103-1143-unadmitted-writer-recovery.md#OP-04` — Read how: `python3 -m unittest tests.test_round_close.RoundCloseResumeTests.test_an_unadmitted_recovery_spends_no_delivery_round_and_closes_verified` — From the repository root. The observable is unittest's own result line, an exact structural reading.

Value at emission: `FAILED (errors=1)` at `db9ea6dd94b1786335f2fa775c1b45f19603a58d`; the test is absent

Re-run at the planning base `d7179f7c` in the planning clone: exit 1, `FAILED (errors=1)`, with `AttributeError: type object 'RoundCloseResumeTests' has no attribute 'test_an_unadmitted_recovery_spends_no_delivery_round_and_closes_verified'`.

Planning readings this Context cites: `grep -n 'def begin_implementation_attempt' references/review-cycle-phase-contract.py` prints line 4962, whose checks are the round bound, phase, guide and card set. `grep -n '"spent_rounds": spent' tools/round_close.py` finds the summary's round count, derived from the linked rounds and the ledger.

#### What to do

1. Write `test_an_unadmitted_recovery_spends_no_delivery_round_and_closes_verified` in `RoundCloseResumeTests`, over a committed fixture history: a guide and its Goal package, a ledger, a committed act, and a round-1 implementation report that attempts `IMPL-1` with its deviation line, plus a fresh verification. It runs three cases:
   - When the verifier marks `IMPL-1` `verified`, resume reports `spent_rounds` 1 and `completed_current_rounds` 1, lists `IMPL-1` in `verified` and not in `dirty`, reports `next_attempt` 2 under a bound above 1, and names `IMPL-1` in `unadmitted_writer`.
   - The same history with the act and the deviation line removed (an ordinary writer) reads identical `spent_rounds`, `completed_current_rounds`, `verified` and `next_attempt`.
   - When the verifier marks `IMPL-1` `partial`, resume lists it in `dirty`, its next step is the ordinary same-guide repair selecting `IMPL-1`, and `spent_rounds` stays 1.
2. If the test exposes a refusal during replay, repair it at its call site in `tools/round_close.py`. An example is a reader rejecting a well-formed deviation line.
3. Change `references/review-cycle-phase-contract.py` only if the test proves that the contract itself counts the recovery. Otherwise leave it byte-identical. The implementation report names either outcome in its card row.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `tests/test_round_close.py`, `tools/round_close.py`, `references/review-cycle-phase-contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `test_an_unadmitted_recovery_spends_no_delivery_round_and_closes_verified` exists and passes, and it fails against the planning base. It shows each of the three cases of What to do 1 with the values stated there.
- [ ] `git diff --quiet d7179f7cecd3395f9e1aee9e4589ce2f7fabc8f9 <round result commit> -- references/review-cycle-phase-contract.py` exits 0. If it exits 1, the implementation report's `## Deviations from plan` names the contract change and the failing case that required it, and `references/review-cycle-phase-contract.py` keeps its published 85% coverage floor.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: `OP-04`'s reading, run from the toolkit repository root at the round's result commit under the published gate's interpreter, prints `OK`.

#### Edge cases
- A recovery adds no implementation report and no ledger observation of its own. The round's one implementation report attempts the recovered cards, and resume counts that report once.
- A recovered card that the verifier marks `failed` is repaired by an ordinary same-guide attempt that re-delivers it through a writer. IMPL-2's repeat refusal then forbids a second recovery in that guide.
- A report that supersedes the same attempt to add a forgotten deviation line is read as the same delivery round, as any same-attempt successor already is.

#### Test scenarios
- **Unit:** the summary of the recovered history and of the ordinary history agree on `spent_rounds`, `completed_current_rounds`, `verified` and `next_attempt`. Only `unadmitted_writer` differs.
- **Integration:** `round_close.py resume` over the `partial` case selects `IMPL-1` for the same-guide repair and never selects a recovery.

#### Dependencies
- Blocked by: IMPL-1, IMPL-3
- Blocks: nothing

### IMPL-5: `missing card receipts` names the ordinary routes first and the recovery last

**Source:** `docs/audits/operator-findings-20261103-1143-unadmitted-writer-recovery.md#OP-05`
**Severity/Priority:** low
**Workstream:** A — Unadmitted-writer recovery and round-close texts
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5897 tests in 2638.3s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `60200a15dd4d9f0707b3f22c5ec46a77b0f0c747` (the 16.11.1 release gate; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c22-wrapup-20261102/release-16.11.1-gate.log`, SHA-256 `4cf17f8dc88796e300b7ac09341864167cea2232862bbeb5d5ae99a21b922968`); the planning base `d7179f7cecd3395f9e1aee9e4589ce2f7fabc8f9` differs from it only under `docs/`. Modules: `tests.test_round_evidence` 311.3 s, `tests.test_report_preflight` 115.7 s; the seconds figures are retained only to size the run.

#### Context

`collection_card_coverage` raises `missing card receipts: <sorted cards>`, which names no route (E-05). Before-verifier readiness reports the same exception as `before-verifier writer provenance: <it>` (`tools/report_preflight.py` `verifier_readiness_errors`), so one string changes both texts. B-07 asks that the ordinary routes come first and the recovery last, as a last resort that needs an operator decision.

The pins were derived by running them with this card's text applied (planning probe, Reading below). `tests.test_report_preflight.VerifierReadinessTests.test_a_zero_padded_card_is_one_card_to_the_readiness_reader` compares the whole readiness error list, so it moves with this card. Three regex pins in `tests/test_round_evidence.py` and one `assertIn` in `tests/test_codex_thread.py` keep matching the unchanged prefix.

#### Reading at guide time

`docs/audits/operator-findings-20261103-1143-unadmitted-writer-recovery.md#OP-05` — Read how: `python3 -m unittest tests.test_round_evidence.RoundEvidenceTests.test_missing_card_receipts_names_the_ordinary_routes_before_the_recovery` — From the repository root. The observable is unittest's own result line, an exact structural reading.

Value at emission: `FAILED (errors=1)` at `db9ea6dd94b1786335f2fa775c1b45f19603a58d`; the test is absent

Re-run at the planning base `d7179f7c` in the planning clone: exit 1, `FAILED (errors=1)`, with `AttributeError: type object 'RoundEvidenceTests' has no attribute 'test_missing_card_receipts_names_the_ordinary_routes_before_the_recovery'`.

Planning probe (relation 3), run in the probe clone at the planning base. The probe appended `; capture each writer with round_evidence.py capture, declare a host-killed writer with capture --lost, or repair the card; only as a last resort, after a committed operator decision row naming the cards and commits, recover committed bytes with capture --unadmitted <decision path#row>` to the refusal, then ran each pin as `python3 -m unittest <test>`:
- `tests.test_report_preflight.VerifierReadinessTests.test_a_zero_padded_card_is_one_card_to_the_readiness_reader`: exit 1, `FAILED (failures=1)`;
- `tests.test_round_evidence.RoundEvidenceTests.test_declare_and_collect_admit_a_card_subset_of_a_wave`, `…test_a_padded_guide_selects_declares_and_collects_one_card_per_id`, `…test_round12_collection_cannot_cover_six_cards_with_one_card_writer` and `tests.test_codex_thread.CodexThreadTests.test_missing_card_evidence_refuses_before_any_verifier_transport`: each exit 0, `OK`.

#### What to do

1. Keep the prefix `missing card receipts: <sorted cards>` byte-identical. Append the routes in this order:
   - capture each writer's native return (`round_evidence.py capture`);
   - declare a host-killed writer (`capture --lost`);
   - repair the card;
   - then, as a last resort that needs a committed operator decision row naming the cards and commits, `capture --unadmitted <decision path#row>`.
2. Update the whole-list pin in `tests/test_report_preflight.py` to the new text.
3. Write `test_missing_card_receipts_names_the_ordinary_routes_before_the_recovery` in `RoundEvidenceTests`. It asserts:
   - the prefix;
   - that `capture`, `--lost` and `repair` each occur before `--unadmitted`;
   - that `last resort` and `operator decision` occur;
   - that the readiness twin, from `report_preflight.verifier_readiness_errors`, carries the same tail after its own prefix.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `tools/round_evidence.py`, `tests/test_round_evidence.py`, `tests/test_report_preflight.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `test_missing_card_receipts_names_the_ordinary_routes_before_the_recovery` exists and passes, and it fails against the planning base. It asserts every element of What to do 3.
- [ ] `tests.test_report_preflight.VerifierReadinessTests.test_a_zero_padded_card_is_one_card_to_the_readiness_reader` passes with its pin updated to the new text.
- [ ] The four prefix pins pass unchanged: `test_declare_and_collect_admit_a_card_subset_of_a_wave`, `test_a_padded_guide_selects_declares_and_collects_one_card_per_id` and `test_round12_collection_cannot_cover_six_cards_with_one_card_writer` in `RoundEvidenceTests`, and `tests.test_codex_thread.CodexThreadTests.test_missing_card_evidence_refuses_before_any_verifier_transport`.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: `OP-05`'s reading, run from the toolkit repository root at the round's result commit under the published gate's interpreter, prints `OK`.

#### Edge cases
- The integration-writer refusal `integration writer … cannot supply card receipts` keeps its text, because it is a different condition.
- `tools/wave_driver.py`'s handover sentence that ends "or launch-verify refuses missing card receipts." keeps its bytes. It names the refusal by its prefix, which is unchanged.
- The card list keeps its sorted, comma-joined order, so a pin that reads `missing card receipts: IMPL-108, IMPL-109, …` still matches.

#### Test scenarios
- **Unit:** `collection_card_coverage` over a collection lacking `IMPL-1` raises a message whose index of `--unadmitted` exceeds the indexes of `capture`, `--lost` and `repair`.
- **Integration:** `verifier_readiness_errors` over a readiness record lacking `IMPL-2` returns exactly one error that starts `before-verifier writer provenance: missing card receipts: IMPL-2;` and carries the same tail.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: nothing

### IMPL-6: An executor act's Delegation scope cell that is not exactly one of its two values is refused by naming the cell

**Source:** `docs/audits/pragmatic-review-report-v43.md#CR-01`
**Severity/Priority:** 💡 low
**Workstream:** B — Executor-scope refusal names the cell
**Wave:** 1
**Reasoning tier:** economy
**Test baseline:** `Ran 5897 tests in 2638.3s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `60200a15dd4d9f0707b3f22c5ec46a77b0f0c747` (the 16.11.1 release gate; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c22-wrapup-20261102/release-16.11.1-gate.log`, SHA-256 `4cf17f8dc88796e300b7ac09341864167cea2232862bbeb5d5ae99a21b922968`); the planning base `d7179f7cecd3395f9e1aee9e4589ce2f7fabc8f9` differs from it only under `docs/`. Modules: `tests.test_delegated_routing` 2.5 s; the seconds figure is retained only to size the run.

#### Context

`tools/delegated_routing.py` `executor_choice_proof` checks the act's Delegation scope with one `if`, which covers two conditions. The cell is neither `economy+standard` nor `all`, or the tier lies outside `economy+standard`. Both conditions raise `EXECUTOR_CHOICE_SCOPE: card tier is outside delegation scope`. The consumer's act `#EXEC-08` carried prose after `economy+standard` for a `standard` card, and the refusal blamed the tier. The exact two-value match stays, as v43's `## Priced and kept` keeps it. Only the cell condition's message changes.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v43.md#CR-01` — Read how: `python3 -m unittest tests.test_delegated_routing.DelegatedRoutingTests.test_a_scope_cell_with_prose_names_the_cell_it_read` — From the repository root. The observable is the exit status of a test the card writes over `executor_choice_proof`.

Value at emission: `FAILED (errors=1)` at `60200a15dd4d9f0707b3f22c5ec46a77b0f0c747`; the test is absent

Re-run at the planning base `d7179f7c` in the planning clone: exit 1, `FAILED (errors=1)`, with `AttributeError: type object 'DelegatedRoutingTests' has no attribute 'test_a_scope_cell_with_prose_names_the_cell_it_read'`. In the probe clone, with this card's split applied, `tests.test_delegated_routing.DelegatedRoutingTests.test_executor_act_cannot_export_judgment_or_expand_its_scope`, which reads the refusal by the regex `EXECUTOR_CHOICE_SCOPE`, ran `OK`.

#### What to do

1. Split the condition. When the cell is not exactly `economy+standard` or `all`, refuse with `EXECUTOR_CHOICE_SCOPE: Delegation scope cell must be exactly economy+standard or all; read '<cell>'`. When the cell is `economy+standard` and the tier lies outside it, keep `EXECUTOR_CHOICE_SCOPE: card tier is outside delegation scope`. Add no new check.
2. Write `test_a_scope_cell_with_prose_names_the_cell_it_read` in `DelegatedRoutingTests`.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `tools/delegated_routing.py`, `tests/test_delegated_routing.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `test_a_scope_cell_with_prose_names_the_cell_it_read` exists and passes, and it fails against the planning base. It shows three outcomes:
  - a cell `economy+standard — IMPL-05 … IMPL-21 of the first guide (all `standard`)` is refused with the message naming the cell it read, quoted;
  - a `standard` card under a cell of exactly `economy+standard` is admitted;
  - a `high` card under that cell keeps the tier message.
- [ ] `test_executor_act_cannot_export_judgment_or_expand_its_scope` passes unchanged.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v43 `CR-01`'s reading, run from the toolkit repository root at the round's result commit, prints `OK`.

#### Edge cases
- A cell of `all` admits every tier, as at the planning base.
- A cell differing only in case, such as `Economy+Standard`, is refused by the cell message, because the match stays exact.
- The `execution runtime differs` refusal still precedes the scope check, so a wrong runtime is named before a wrong cell.

#### Test scenarios
- **Unit:** `executor_choice_proof` over an act whose cell carries prose after `economy+standard` raises `RoutingRefusal` whose message ends with that cell quoted.
- **Integration:** the same call with the cell exactly `economy+standard` and a `standard` tier returns the proof's `delegation_scope` `economy+standard`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-7: The missing `execution_budget` refusal names the section that holds its request

**Source:** `docs/audits/pragmatic-review-report-v43.md#CR-02`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — Unadmitted-writer recovery and round-close texts
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5897 tests in 2638.3s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `60200a15dd4d9f0707b3f22c5ec46a77b0f0c747` (the 16.11.1 release gate; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c22-wrapup-20261102/release-16.11.1-gate.log`, SHA-256 `4cf17f8dc88796e300b7ac09341864167cea2232862bbeb5d5ae99a21b922968`); the planning base `d7179f7cecd3395f9e1aee9e4589ce2f7fabc8f9` differs from it only under `docs/`. Modules: `tests.test_inner_redispatch` 80.4 s, `tests.test_round_close` 328.2 s; the seconds figures are retained only to size the run.

#### Context

`tools/inner_redispatch.py` carries the refusal `INNER_REDISPATCH: launch needs exact execution_budget {record, feedback, kind, cycle, dispatch}` twice, in `admit` and in `reserved_at`. It names the request's fields but not where its literal example lives, `references/execution-cost-controls.md` `### Internal redispatch bound`. The consumer took the missing pointer as a missing producer and launched writers around the refusal. The refusal stays, and only its text gains the section.

The pins were derived by the planning probe (Reading below):
- `tests.test_round_close.LedgerInitTests.test_a_fresh_package_reaches_its_first_admitted_writer` compares the whole stderr line, so it moves with this card;
- four regex pins in `tests/test_inner_redispatch.py`, and `tests.test_wave_driver.VerifyInventoryInstructionRoutingTests.test_formal_verify_is_not_sent_to_the_budgeted_hunt_route`, keep matching. That is why `tests/test_wave_driver.py` stays out of this card's Scope (`## Triage notes`).

#### Reading at guide time

`docs/audits/pragmatic-review-report-v43.md#CR-02` — Read how: `python3 -m unittest tests.test_inner_redispatch.InnerRedispatchTests.test_a_missing_execution_budget_names_its_contract` — From the repository root. The observable is the exit status of a test the card writes over `inner_redispatch.admit`.

Value at emission: `FAILED (errors=1)` at `60200a15dd4d9f0707b3f22c5ec46a77b0f0c747`; the test is absent

Re-run at the planning base `d7179f7c` in the planning clone: exit 1, `FAILED (errors=1)`, with `AttributeError: type object 'InnerRedispatchTests' has no attribute 'test_a_missing_execution_budget_names_its_contract'`.

Planning probe (relation 3), run in the probe clone. The probe appended v43's recommended tail to both copies and ran each pin as `python3 -m unittest <test>`:
- `tests.test_round_close.LedgerInitTests.test_a_fresh_package_reaches_its_first_admitted_writer`: exit 1, `FAILED (failures=1)`;
- `tests.test_inner_redispatch.InnerRedispatchTests.test_declare_requires_context_and_does_not_accept_writer_as_hunt`, `…test_native_prepare_refuses_before_creating_run_directory`, `…test_codex_prepare_refuses_before_provisioning_or_models`, `…test_scoped_outcome_command_is_not_a_hunt_and_validates_its_refs` and `tests.test_wave_driver.VerifyInventoryInstructionRoutingTests.test_formal_verify_is_not_sent_to_the_budgeted_hunt_route`: each exit 0, `OK`.

`grep -n '^### Internal redispatch bound' references/execution-cost-controls.md` prints `6:### Internal redispatch bound`, and the section carries the literal request `{"record":"docs/cycle-state/<plan stem>-ledger-YYYYMMDD-HHMM.md","feedback":"initial","kind":"planned","cycle":0,"dispatch":"attempt1-wave1"}`.

#### What to do

1. End both copies with exactly v43's tail: `…; see references/execution-cost-controls.md ### Internal redispatch bound for the request (the ledger round_close.py ledger-init created; feedback initial on a wave's first attempt)`. Keep one string for the two call sites, so they cannot drift apart.
2. Update the whole-line pin in `tests/test_round_close.py` `LedgerInitTests`.
3. Write `test_a_missing_execution_budget_names_its_contract` in `InnerRedispatchTests`, with one `subTest` through `admit` and one through `reserved_at`.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `tools/inner_redispatch.py`, `tests/test_inner_redispatch.py`, `tests/test_round_close.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `test_a_missing_execution_budget_names_its_contract` exists and passes, and it fails against the planning base. Both call sites raise a message naming `references/execution-cost-controls.md` and `### Internal redispatch bound`.
- [ ] `tests.test_round_close.LedgerInitTests.test_a_fresh_package_reaches_its_first_admitted_writer` passes with its pin updated, and the four regex pins in `tests/test_inner_redispatch.py` pass unchanged.
- [ ] This card's commits change no byte of `tests/test_wave_driver.py`, and `tests.test_wave_driver.VerifyInventoryInstructionRoutingTests.test_formal_verify_is_not_sent_to_the_budgeted_hunt_route` passes at the round's result commit.
- [ ] At the round's result commit, `grep -n '^### Internal redispatch bound' references/execution-cost-controls.md` still prints `6:### Internal redispatch bound`. No card edits that file.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v43 `CR-02`'s reading, run from the toolkit repository root at the round's result commit under the published gate's interpreter, prints `OK`.

#### Edge cases
- The refusal fires for exactly the requests it refused at the planning base, a missing request and a wrong field set; only its text grows.
- The `abandons` key keeps being admitted beside the five fields, as at the planning base.

#### Test scenarios
- **Unit:** `inner_redispatch.admit` with `request=None` on a cycle guide raises `InnerRedispatchError` whose message names `### Internal redispatch bound`.
- **Integration:** `wave_driver.py prepare` for a fresh package without `--execution-budget` exits 2, and its stderr line names the section (the updated `LedgerInitTests` pin).

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-8: `progress` prints the toolkit's version, never the target repository's

**Source:** `docs/audits/pragmatic-review-report-v43.md#CR-03`
**Severity/Priority:** 💡 low
**Workstream:** A — Unadmitted-writer recovery and round-close texts
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5897 tests in 2638.3s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `60200a15dd4d9f0707b3f22c5ec46a77b0f0c747` (the 16.11.1 release gate; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c22-wrapup-20261102/release-16.11.1-gate.log`, SHA-256 `4cf17f8dc88796e300b7ac09341864167cea2232862bbeb5d5ae99a21b922968`); the planning base `d7179f7cecd3395f9e1aee9e4589ce2f7fabc8f9` differs from it only under `docs/`. Modules: `tests.test_round_close` 328.2 s; the seconds figure is retained only to size the run.

#### Context

`tools/round_close.py` `render_progress` reads `version_file = root / "version.txt"`, the target repository's file, beside the module's own `TOOLKIT_ROOT`. A consumer's `progress` therefore prints `**Toolkit version:** unavailable`. `references/version-display.md` says the version comes from the toolkit's own file and is "never a signal about the target project". Inside this repository both paths are one file, so no test noticed. `RoundCloseProgressTests.setUp` writes a fixture `version.txt` of `14.0.0` into the target root, and no test asserts the version line.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v43.md#CR-03` — Read how: `python3 -m unittest tests.test_round_close.RoundCloseProgressTests.test_progress_prints_the_toolkit_version_not_the_target_version` — From the repository root. The observable is the exit status of a test the card writes over `render_progress` on a fixture repository.

Value at emission: `FAILED (errors=1)` at `60200a15dd4d9f0707b3f22c5ec46a77b0f0c747`; the test is absent

Re-run at the planning base `d7179f7c` in the planning clone: exit 1, `FAILED (errors=1)`, with `AttributeError: type object 'RoundCloseProgressTests' has no attribute 'test_progress_prints_the_toolkit_version_not_the_target_version'`. `grep -n 'version' tests/test_round_close.py` prints only line 4727, the fixture write.

#### What to do

1. Read `TOOLKIT_ROOT / "version.txt"` in `render_progress`, and print `unavailable` only when that file is unreadable. Add no new lookup.
2. Write `test_progress_prints_the_toolkit_version_not_the_target_version` in `RoundCloseProgressTests`.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `tools/round_close.py`, `tests/test_round_close.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `test_progress_prints_the_toolkit_version_not_the_target_version` exists and passes, and it fails against the planning base. The display's `**Toolkit version:**` line equals the toolkit's own `version.txt`, as the test reads it from `TOOLKIT_ROOT`, in two fixtures: one whose target `version.txt` reads `14.0.0`, and one with no `version.txt`. It is never `14.0.0` and never `unavailable`.
- [ ] Existing `RoundCloseProgressTests` pass unchanged.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v43 `CR-03`'s reading, run from the toolkit repository root at the round's result commit under the published gate's interpreter, prints `OK`.

#### Edge cases
- A target repository's own `version.txt` is never read, whatever it holds.
- Inside this repository the printed version is unchanged, because both paths name one file.

#### Test scenarios
- **Unit:** `render_progress` over a fixture whose target `version.txt` reads `14.0.0` prints the toolkit version line, read from `TOOLKIT_ROOT`.
- **Integration:** `round_close.py progress --root <fixture without version.txt> --guide <its guide>` prints a `**Toolkit version:**` line that is not `unavailable`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-9: `sweep --repo X`, and `list` or `prune --repo X`, read X's work-root roots, not the working directory's

**Source:** `docs/audits/pragmatic-review-report-v44.md#CR-01`
**Severity/Priority:** ⚠️ med.
**Workstream:** C — Evidence-retention roots and close route
**Wave:** 1
**Reasoning tier:** economy
**Test baseline:** `Ran 5897 tests in 2638.3s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `60200a15dd4d9f0707b3f22c5ec46a77b0f0c747` (the 16.11.1 release gate; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c22-wrapup-20261102/release-16.11.1-gate.log`, SHA-256 `4cf17f8dc88796e300b7ac09341864167cea2232862bbeb5d5ae99a21b922968`); the planning base `d7179f7cecd3395f9e1aee9e4589ce2f7fabc8f9` differs from it only under `docs/`. Modules: `tests.test_evidence_retention` 49.4 s; the seconds figure is retained only to size the run.

#### Context

`tools/evidence_retention.py` computes `DEFAULT_ROOTS = _default_roots()` from `Path.cwd()` at import. `main` uses `args.root or DEFAULT_ROOTS` for `sweep`, `list` and `prune`, and `sweep()` falls back to `DEFAULT_ROOTS` too. A `sweep --repo X` run outside X therefore skips X's `.plumbrule/tmp.noindex/evidence` and `waves`, and sweeps only the legacy roots. `session-wrap-up/SKILL.md` documents `sweep --repo <primary checkout>` with no `cd`, and the reporting session worked around the defect with `cd X`. `_default_roots(repo)` already takes the repository.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v44.md#CR-01` — Read how: `python3 -m unittest tests.test_evidence_retention.EvidenceRetentionTests.test_sweep_without_root_reads_the_roots_of_its_repo_not_the_cwd` — From the repository root. The observable is the exit status of a test the card writes over the real CLI in a subprocess started outside the fixture repository.

Value at emission: `FAILED (errors=1)` at `31cca7e92b1488a9e87f5e80c8d77cd26baebbf1`; the test is absent

Re-run at the planning base `d7179f7c` in the planning clone: exit 1, `FAILED (errors=1)`, with `AttributeError: type object 'EvidenceRetentionTests' has no attribute 'test_sweep_without_root_reads_the_roots_of_its_repo_not_the_cwd'`.

#### What to do

1. Change the roots the CLI and `sweep()` read:
   - in `main`, `sweep` reads `args.root or _default_roots(args.repo)`;
   - `list` and `prune` read `args.root`, or else the ordered union of `_default_roots(repo)` for each `--repo`, with the legacy roots once;
   - `DEFAULT_ROOTS` applies only to a call with neither `--root` nor `--repo`;
   - `sweep()`'s fallback reads `_default_roots(repo)`.

   Add no new option.
2. Write `test_sweep_without_root_reads_the_roots_of_its_repo_not_the_cwd`. It runs the real CLI as a subprocess whose working directory lies outside the fixture repository, with `HOME` set to a temporary directory so the legacy roots are empty, and with the repository root filtered out of `PYTHONPATH`. It never passes `--apply`. Add one `list --repo` case beside it.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `tools/evidence_retention.py`, `tests/test_evidence_retention.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `test_sweep_without_root_reads_the_roots_of_its_repo_not_the_cwd` exists and passes, and it fails against the planning base. `sweep --repo <fixture>` without `--root`, started from a directory outside the fixture, prints `roots` that include `<fixture>/.plumbrule/tmp.noindex/evidence` and `<fixture>/.plumbrule/tmp.noindex/waves`.
- [ ] `list --repo <fixture>` without `--root`, from the same directory, reads the same two roots.
- [ ] A call with explicit `--root` reads exactly those roots, as at the planning base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v44 `CR-01`'s reading, run from the toolkit repository root at the round's result commit, prints `OK`.

#### Edge cases
- A `--repo` whose work root cannot be resolved still falls back to the legacy roots alone, as `_default_roots` does today.
- Two `--repo` values that resolve to one repository add its roots once.
- `sweep --repo X` run from inside X reads the same roots as before.

#### Test scenarios
- **Unit:** `evidence_retention.main(["sweep", "--repo", <fixture>])` with the working directory patched outside the fixture reads `_default_roots(<fixture>)`.
- **Integration:** the subprocess run of the real CLI from a temporary directory prints the fixture's work-root roots in its JSON `roots`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-10: A prune against an upstream ref that does not exist names `--upstream`

**Source:** `docs/audits/pragmatic-review-report-v44.md#CR-02`
**Severity/Priority:** 💡 low
**Workstream:** D — Prune names its upstream option
**Wave:** 1
**Reasoning tier:** economy
**Test baseline:** `Ran 5897 tests in 2638.3s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `60200a15dd4d9f0707b3f22c5ec46a77b0f0c747` (the 16.11.1 release gate; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c22-wrapup-20261102/release-16.11.1-gate.log`, SHA-256 `4cf17f8dc88796e300b7ac09341864167cea2232862bbeb5d5ae99a21b922968`); the planning base `d7179f7cecd3395f9e1aee9e4589ce2f7fabc8f9` differs from it only under `docs/`. Modules: `tests.test_codex_wave` 181.3 s; the seconds figure is retained only to size the run.

#### Context

`tools/codex_wave.py` `_is_ancestor` raises `CODEX_WAVE_PRUNE_ANCESTOR: git merge-base refused: <stderr>` when `git merge-base --is-ancestor` exits neither 0 nor 1. That happens, for example, when the default upstream `main` does not exist. Both callers of `prune_writers` take the option the message should name: `codex_wave.py close --prune --upstream` and `evidence_retention.py sweep --upstream`. The refusal stays, because a missing upstream must read neither as "unique, keep" nor as "merged, remove". No test pins its text.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v44.md#CR-02` — Read how: `python3 -m unittest tests.test_codex_wave.CodexWavePruneTests.test_a_missing_upstream_ref_names_the_upstream_option` — From the repository root. The observable is the exit status of a test the card writes over a fixture repository without `main`.

Value at emission: `FAILED (errors=1)` at `31cca7e92b1488a9e87f5e80c8d77cd26baebbf1`; the test is absent

Re-run at the planning base `d7179f7c` in the planning clone: exit 1, `FAILED (errors=1)`, with `AttributeError: type object 'CodexWavePruneTests' has no attribute 'test_a_missing_upstream_ref_names_the_upstream_option'`. `grep -rn 'CODEX_WAVE_PRUNE_ANCESTOR' tests/` prints nothing.

#### What to do

1. Append `; pass --upstream <the branch this repository's work merges into>` to that one message. The default and the check stay unchanged.
2. Write `test_a_missing_upstream_ref_names_the_upstream_option` in `CodexWavePruneTests`, over a fixture repository whose branch is not `main` and that holds a writer worktree to classify.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `tools/codex_wave.py`, `tests/test_codex_wave.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `test_a_missing_upstream_ref_names_the_upstream_option` exists and passes, and it fails against the planning base. `prune_writers` against the missing `main` raises `CodexWaveError` whose message starts `CODEX_WAVE_PRUNE_ANCESTOR:` and contains `pass --upstream`.
- [ ] `test_close_prune_still_refuses_every_other_close_argument` and `test_an_orphaned_worktree_wf_branch_is_pruned_by_the_same_rule` pass unchanged.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v44 `CR-02`'s reading, run from the toolkit repository root at the round's result commit, prints `OK`.

#### Edge cases
- Exit 1 from `git merge-base --is-ancestor` still reads as "not an ancestor" and raises nothing.
- The same prune with `--upstream` naming an existing branch classifies the worktree with no refusal.

#### Test scenarios
- **Unit:** `_is_ancestor` against a missing ref raises the message with `pass --upstream`.
- **Integration:** `prune_writers(root=<fixture>, upstream="main")` over a fixture with no `main` raises that message before removing anything, and the fixture's worktree list is unchanged.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-11: A delegated workspace left with uncommitted paths is named, with its three routes

**Source:** `docs/audits/pragmatic-review-report-v45.md#CR-01`
**Severity/Priority:** 💡 low
**Workstream:** E — Close-round names the delegated workspace
**Wave:** 1
**Reasoning tier:** economy
**Test baseline:** `Ran 5897 tests in 2638.3s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `60200a15dd4d9f0707b3f22c5ec46a77b0f0c747` (the 16.11.1 release gate; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c22-wrapup-20261102/release-16.11.1-gate.log`, SHA-256 `4cf17f8dc88796e300b7ac09341864167cea2232862bbeb5d5ae99a21b922968`); the planning base `d7179f7cecd3395f9e1aee9e4589ce2f7fabc8f9` differs from it only under `docs/`. Modules: `tests.test_wave_driver` 665.0 s; the seconds figure is retained only to size the run.

#### Context

`close-round`'s delegated capture step in `tools/wave_driver.py` refuses with `WAVE_DRIVER_COMMIT: {agent} produced uncommitted paths; close-round never commits delegated bytes`. The message names no workspace and no remedy, though the capture payload it reads already carries `workspace`. `round_evidence.py capture` reads `git status --porcelain=v1 -z --untracked-files=all` without `--ignored`, so a path the target repository ignores is never a produced path. The refusal itself stays.

`tests.test_wave_driver.DelegatedAndSiblingCloseTests.test_delegated_close_round_captures_codex_record_and_rejects_dirty_worktree` compares the step's whole detail, so it moves with this card (planning probe below).

#### Reading at guide time

`docs/audits/pragmatic-review-report-v45.md#CR-01` — Read how: `python3 -m unittest tests.test_wave_driver.DelegatedAndSiblingCloseTests.test_an_uncommitted_delegated_path_names_its_workspace_and_the_ignore_route` — From the repository root. The observable is the exit status of a test the card writes over `close-round` on the existing delegated fixture.

Value at emission: `FAILED (errors=1)` at `eef6cb190df097589992f2f1d99759eb29971b16`; the test is absent

Re-run at the planning base `d7179f7c` in the planning clone: exit 1, `FAILED (errors=1)`, with `AttributeError: type object 'DelegatedAndSiblingCloseTests' has no attribute 'test_an_uncommitted_delegated_path_names_its_workspace_and_the_ignore_route'`.

Planning probe (relation 3), run in the probe clone at the planning base. The probe appended v45's tail, with the workspace read from the payload, and ran `python3 -m unittest tests.test_wave_driver.DelegatedAndSiblingCloseTests.test_delegated_close_round_captures_codex_record_and_rejects_dirty_worktree`, which printed exit 1, `FAILED (failures=1)`.

#### What to do

1. End the message `…; close-round never commits delegated bytes: in <workspace>, commit them through the writer, remove them, or ignore them in the target repository (capture never counts an ignored path)`, reading `<workspace>` from the capture payload the step already holds. Add no new check.
2. Update the pinned detail in `test_delegated_close_round_captures_codex_record_and_rejects_dirty_worktree`.
3. Write `test_an_uncommitted_delegated_path_names_its_workspace_and_the_ignore_route` in `DelegatedAndSiblingCloseTests`, on the existing delegated fixture. Add one case where the same untracked path, ignored through the repository's `info/exclude`, passes the capture step.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `test_an_uncommitted_delegated_path_names_its_workspace_and_the_ignore_route` exists and passes, and it fails against the planning base. The refused step's detail names the writer workspace's path and the words `ignore them in the target repository`. With the path ignored through `info/exclude`, the capture step reports `ok`.
- [ ] `test_delegated_close_round_captures_codex_record_and_rejects_dirty_worktree` passes with its pin updated.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v45 `CR-01`'s reading, run from the toolkit repository root at the round's result commit, prints `OK`.

#### Edge cases
- `close-round` still never commits delegated bytes. The message adds routes, and the step stays a refusal.
- A capture payload without `workspace` prints the step's own workspace argument, so the message never prints `None`.

#### Test scenarios
- **Unit:** the refused step's detail starts with `WAVE_DRIVER_COMMIT: Agent 2 produced uncommitted paths; close-round never commits delegated bytes: in ` followed by the fixture worktree's path.
- **Integration:** the same `close-round` with the untracked file listed in `info/exclude` passes the capture step instead of `failed`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-12: `refresh`, when `claude` exited 0 but no fresh catalogue appeared, stops asking for another `refresh`

**Source:** `docs/audits/pragmatic-review-report-v45.md#CR-02`
**Severity/Priority:** 💡 low
**Workstream:** F — Model refresh refusal states what happened
**Wave:** 1
**Reasoning tier:** economy
**Test baseline:** `Ran 5897 tests in 2638.3s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `60200a15dd4d9f0707b3f22c5ec46a77b0f0c747` (the 16.11.1 release gate; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c22-wrapup-20261102/release-16.11.1-gate.log`, SHA-256 `4cf17f8dc88796e300b7ac09341864167cea2232862bbeb5d5ae99a21b922968`); the planning base `d7179f7cecd3395f9e1aee9e4589ce2f7fabc8f9` differs from it only under `docs/`. Modules: `tests.test_claude_models` 2.0 s; the seconds figure is retained only to size the run.

#### Context

`tools/claude_models.py` `refresh` raises one of three refusals:
- a timeout raises `CLAUDE_MODEL_REFRESH_TIMEOUT`;
- a nonzero exit raises `CLAUDE_MODEL_REFRESH_FAILED`;
- a zero exit followed by a failed `capture()` raises `CLAUDE_MODEL_REFRESH_CAPTURE_FAILED: {error}`, wrapping `capture()`'s `CLAUDE_MODEL_EVIDENCE_REQUIRED: no fresh cache; run python3 tools/claude_models.py refresh …`.

`refresh` thus tells its own caller to run `refresh`, and the operator read it as a timeout. The capture after the call and the 45 s default stay. No test pins the text.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v45.md#CR-02` — Read how: `python3 -m unittest tests.test_claude_models.ClaudeModelEvidenceRefreshTests.test_a_refresh_without_a_fresh_catalogue_does_not_ask_for_another_refresh` — From the repository root. The observable is the exit status of a test the card writes over `refresh` with a stubbed `claude`.

Value at emission: `FAILED (errors=1)` at `eef6cb190df097589992f2f1d99759eb29971b16`; the test is absent

Re-run at the planning base `d7179f7c` in the planning clone: exit 1, `FAILED (errors=1)`, with `AttributeError: type object 'ClaudeModelEvidenceRefreshTests' has no attribute 'test_a_refresh_without_a_fresh_catalogue_does_not_ask_for_another_refresh'`. `grep -rn 'CLAUDE_MODEL_REFRESH_CAPTURE_FAILED' tests/` prints nothing.

#### What to do

1. Replace the pass-through with one fixed message, `CLAUDE_MODEL_REFRESH_CAPTURE_FAILED: claude exited 0 but no fresh catalogue appeared under ~/.claude/cache/model-catalog; this is not a timeout, retry later`, chaining the original error as its cause (`from error`). The 45 s default stays.
2. Write `test_a_refresh_without_a_fresh_catalogue_does_not_ask_for_another_refresh` in `ClaudeModelEvidenceRefreshTests`, with a stubbed `claude` that exits 0 and writes no catalogue.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `tools/claude_models.py`, `tests/test_claude_models.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `test_a_refresh_without_a_fresh_catalogue_does_not_ask_for_another_refresh` exists and passes, and it fails against the planning base. The refusal equals the fixed message, contains neither `claude_models.py refresh` nor `run python3`, and its `__cause__` is the original `ModelRefusal`.
- [ ] A stubbed `claude` that exceeds the timeout still raises `CLAUDE_MODEL_REFRESH_TIMEOUT`, and one exiting nonzero still raises `CLAUDE_MODEL_REFRESH_FAILED`. The existing `ClaudeModelEvidenceRefreshTests` pass unchanged.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v45 `CR-02`'s reading, run from the toolkit repository root at the round's result commit, prints `OK`.

#### Edge cases
- `capture()`'s own refusal, outside `refresh`, keeps its `run python3 tools/claude_models.py refresh` hint, because there the hint is the remedy.
- A fresh catalogue that appears after a zero exit returns the capture, as at the planning base.

#### Test scenarios
- **Unit:** `refresh(timeout=1)` with `subprocess.run` stubbed to exit 0 and `capture()` refusing raises `ModelRefusal` equal to the fixed message.
- **Integration:** `claude_models.main(["refresh"])`, with `shutil.which` and `subprocess.run` patched to a `claude` that exits 0 and `capture` refusing, prints the fixed message on stderr and returns nonzero. Nothing reads the operator's own `~/.claude` cache.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-13: `close` without a complete cycle names the operator's hand-written close line

**Source:** `docs/audits/pragmatic-review-report-v46.md#CR-01`
**Severity/Priority:** 💡 low
**Workstream:** C — Evidence-retention roots and close route
**Wave:** 1
**Reasoning tier:** economy
**Test baseline:** `Ran 5897 tests in 2638.3s across 118 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `60200a15dd4d9f0707b3f22c5ec46a77b0f0c747` (the 16.11.1 release gate; log `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c22-wrapup-20261102/release-16.11.1-gate.log`, SHA-256 `4cf17f8dc88796e300b7ac09341864167cea2232862bbeb5d5ae99a21b922968`); the planning base `d7179f7cecd3395f9e1aee9e4589ce2f7fabc8f9` differs from it only under `docs/`. Modules: `tests.test_evidence_retention` 49.4 s; the seconds figure is retained only to size the run.

#### Context

`tools/evidence_retention.py` `close` refuses with `resume record does not report cycle_complete true`, which names no route. The operator route for a cycle that ended `BLOCKED`, by an operator decision or before 16.7.0 was decided in 16.7.0 (`docs/audits/operator-findings-20261023-2127-evidence-cleanup-marker-and-waves-root.md` C-01): the operator writes the closed marker by hand. Twice on 2026-11-03 an operator went around the tool instead.

What "the line" means in code:
- `CLOSED = "Evidence status: closed"`;
- `closed_state` requires that line in every state file a run carries (`STATE.md` and each `RESUME*.md`);
- `_mark_closed` appends it to each such file, or writes `STATE.md` with it when the run has none.

v46's literal text, "to the run's STATE.md", would leave a run that holds a `RESUME*.md` open, so the message names every state file (`## Triage notes`). The gate stays.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v46.md#CR-01` — Read how: `python3 -m unittest tests.test_evidence_retention.EvidenceRetentionTests.test_close_without_a_complete_cycle_names_the_operator_close_line` — From the repository root. The observable is the exit status of a test the card writes over the real CLI.

Value at emission: `FAILED (errors=1)` at `c6216e0a5da899d9b72685e34d7cced861236c38`; the test is absent

Re-run at the planning base `d7179f7c` in the planning clone: exit 1, `FAILED (errors=1)`, with `AttributeError: type object 'EvidenceRetentionTests' has no attribute 'test_close_without_a_complete_cycle_names_the_operator_close_line'`. `grep -n 'CLOSED = \|def closed_state\|def _mark_closed' tools/evidence_retention.py` prints lines 24, 234 and 705.

#### What to do

1. End the refusal `…; a cycle that ended BLOCKED, by an operator decision or before 16.7.0 is closed by the operator appending the line "Evidence status: closed" to each of the run's state files (STATE.md and every RESUME*.md; a run with none takes a STATE.md holding the line) (operator-findings-20261023-2127 C-01)`. Add no option, and leave the gate unchanged.
2. Write `test_close_without_a_complete_cycle_names_the_operator_close_line` over the real CLI.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

Before rewording any sentence, run `grep -rn` for it under `tests/`. A sentence that a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`.

#### Scope
- Files: `tools/evidence_retention.py`, `tests/test_evidence_retention.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `test_close_without_a_complete_cycle_names_the_operator_close_line` exists and passes, and it fails against the planning base. `close <run> --resume <a round-close-resume-v1 record with cycle_complete false> --repo <fixture>` exits 1, and stderr names `Evidence status: closed`, `STATE.md` and `RESUME*.md`. Every file under the run is byte-identical afterwards, and no `STATE.md` appears.
- [ ] A run whose two state files carry the line by hand reads closed (`closed_state` true), which shows that the message's route closes the run.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_falsifiable_card_contract`, `tests.test_finding_guard`, `tests.test_gate_reader_scope_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract` and `tests.test_runtime_execution_contract`. The list is derived from the live census of `GATE_COMMANDS` modules that declare `corpus-sweep` tests at the planning base.
- [ ] Existing tests pass, IMPL-9's among them; the integrated whole-tree run and quality gates pass at the round's result commit.
- [ ] Production effect: v46 `CR-01`'s reading, run from the toolkit repository root at the round's result commit, prints `OK`.

#### Edge cases
- A record whose schema is not `round-close-resume-v1` keeps its own refusal, which comes first.
- A record with `cycle_complete` true still closes the run and its waves runs, as at the planning base.

#### Test scenarios
- **Unit:** `close(run, resume, repo)` with `cycle_complete` false raises `RuntimeError` whose text contains `Evidence status: closed` and `RESUME*.md`, before any write.
- **Integration:** the real CLI over a fixture run holding `RESUME-16.11.0.md` refuses, and the same run, after the operator line is appended to `RESUME-16.11.0.md` and a `STATE.md` holding it is written, reads `closed_state` true.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

Wave 1 is the only wave, and every agent in it is delegated. Agents 1 to 6 run through the Claude Workflow delegated pipeline on Codex Luna (the newest release the live catalogue offers) at its strongest accepted effort, under `docs/audits/operator-decisions-20261103-1150-c23-cycle-delegation-and-admission.md#X-09`. Within Agent 1 the cards run IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-5, IMPL-7, IMPL-8. Within Agent 3 they run IMPL-9, IMPL-13. IMPL-2 needs the operator's answer to its `**Decision needed:**` before the wave is prepared. No commit lands between the wave's cut and its close.

### Guide execution wave 1 (parallel)
- Relation forced by: file ownership — Agent 1 is one agent because IMPL-1, IMPL-2 and IMPL-5 change `tools/round_evidence.py` and `tests/test_round_evidence.py`, IMPL-3, IMPL-4, IMPL-7 and IMPL-8 change `tests/test_round_close.py`, and IMPL-3, IMPL-4 and IMPL-8 change `tools/round_close.py`
- Relation forced by: file ownership — Agent 3 is one agent because IMPL-9 and IMPL-13 both change `tools/evidence_retention.py` and `tests/test_evidence_retention.py`
- Relation forced by: dependency — IMPL-2, IMPL-3 and IMPL-5 follow IMPL-1 inside Agent 1, because IMPL-1 creates the act reader, the capture block and the deviation grammar they read; IMPL-4 follows IMPL-1 and IMPL-3, because its test replays a report carrying IMPL-1's deviation through the resume IMPL-3 extends
- **Agent 1 — Workstream A: Unadmitted-writer recovery and round-close texts** — IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-5, IMPL-7, IMPL-8 — files: `tools/round_evidence.py`, `tests/test_round_evidence.py`, `tests/test_delivery_flow_e2e.py`, `tests/test_report_preflight.py`, `tools/report_preflight.py`, `tools/round_close.py`, `tools/terminal_owner.py`, `tests/test_round_close.py`, `tests/test_report_content_contract.py`, `references/implementation-report-authorship.md`, `references/review-cycle-phase-contract.py`, `tools/inner_redispatch.py`, `tests/test_inner_redispatch.py` — complexity: L — reasoning: standard
- **Agent 2 — Workstream B: Executor-scope refusal names the cell** — IMPL-6 — files: `tools/delegated_routing.py`, `tests/test_delegated_routing.py` — complexity: S — reasoning: economy
- **Agent 3 — Workstream C: Evidence-retention roots and close route** — IMPL-9, IMPL-13 — files: `tools/evidence_retention.py`, `tests/test_evidence_retention.py` — complexity: S — reasoning: economy
- **Agent 4 — Workstream D: Prune names its upstream option** — IMPL-10 — files: `tools/codex_wave.py`, `tests/test_codex_wave.py` — complexity: S — reasoning: economy
- **Agent 5 — Workstream E: Close-round names the delegated workspace** — IMPL-11 — files: `tools/wave_driver.py`, `tests/test_wave_driver.py` — complexity: S — reasoning: economy
- **Agent 6 — Workstream F: Model refresh refusal states what happened** — IMPL-12 — files: `tools/claude_models.py`, `tests/test_claude_models.py` — complexity: S — reasoning: economy

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 6 | 13 | L | standard, economy | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands: each card's own reading plus its own tests. Run a test class or method, or a fast module whole; never the whole suite, and never a module of several hundred seconds whole. Concretely:
- IMPL-1: the new `RoundEvidenceTests` methods, then `OP-01`'s reading (the one e2e method), then `tests.test_delivery_flow_e2e.DeliveryFlowE2ETests.test_skipped_card`.
- IMPL-2: `OP-02`'s reading, then IMPL-1's new methods.
- IMPL-3: `OP-03`'s reading; the new class in `tests.test_report_content_contract`; `tests.test_round_close.RoundCloseProgressTests`; `tests.test_terminal_owner.TerminalOwnerTests`; and the `tests.test_report_preflight` tests that call `implementation_readiness_errors`, by name.
- IMPL-4: `OP-04`'s reading, then `tests.test_round_close.RoundCloseResumeTests`.
- IMPL-5: `OP-05`'s reading, then the five pins its Reading names.
- IMPL-7: v43 `CR-02`'s reading, `tests.test_inner_redispatch`, `tests.test_round_close.LedgerInitTests.test_a_fresh_package_reaches_its_first_admitted_writer` and `tests.test_wave_driver.VerifyInventoryInstructionRoutingTests.test_formal_verify_is_not_sent_to_the_budgeted_hunt_route`.
- IMPL-8: v43 `CR-03`'s reading, then `tests.test_round_close.RoundCloseProgressTests`.
- IMPL-6: `tests.test_delegated_routing`, then v43 `CR-01`'s reading.
- IMPL-9 and IMPL-13: `tests.test_evidence_retention`, then each card's reading.
- IMPL-10: `tests.test_codex_wave.CodexWavePruneTests`, then v44 `CR-02`'s reading.
- IMPL-11: `tests.test_wave_driver.DelegatedAndSiblingCloseTests`, then v45 `CR-01`'s reading.
- IMPL-12: `tests.test_claude_models`, then v45 `CR-02`'s reading.

Run every reading once, serially, from a clean `git clone --shared` of the result under this project's work root, never in the primary checkout. Run them under the published gate's interpreter (`PYTHONPATH=/Users/botmateusz/.claude/skills-runtime/lib/python3.14/site-packages`, `VIRTUAL_ENV` unset).

Runs and integration:
- Records root. This package keeps its runs under the coordinator's evidence root `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103`. If it is absent, provision it with `python3 tools/evidence_retention.py root evidence c23-1612-20261103 --repo /Users/botmateusz/workspaces/claude/claude-skills`.
  - Every `prepare` and `close` passes `--records-root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c23-1612-20261103/records.noindex`.
  - Every delegated `prepare` passes `--executor-choice docs/audits/operator-decisions-20261103-1150-c23-cycle-delegation-and-admission.md#X-09 --cycle-invocation claude-code:42d256a2-f705-40ec-a846-7f6bfc36a6a5 --orchestrator-runtime claude-code`, and `--decisions` carrying IMPL-2's committed answer.
  - Run `tools/claude_models.py refresh` before `prepare`, `report-kit`, `launch-verify` and `launch-outcome`.
  - At this package's `cycle_complete`, its own `evidence_retention.py close` marks that root.
- Wave 1. The delegated run `c23-w1` is prepared with `--cards IMPL-1,IMPL-2,IMPL-3,IMPL-4,IMPL-5,IMPL-6,IMPL-7,IMPL-8,IMPL-9,IMPL-10,IMPL-11,IMPL-12,IMPL-13` and closed by `close-round 1 c23-w1 --final`. The final integration owner is `orchestrator:integration-final`.
- Context re-record. None is owed, because relation 3 derived no moved value. After the writers are integrated, the integration owner runs `python3 tools/context_budget_rerecord.py check --root .` once. If it prints anything other than `0 files changed`, that is a deviation, recorded and applied as its own commit with `apply --advance-provenance`.
- Whole-tree gate. The orchestrator runs the integrated whole-tree gate once, at the round's final integration commit, under the host lock, with `ASYSTENT_REPRO_ROOT=/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/asystent-frozen-9118d6c0` and `/usr/local/opt/node@22/bin` first on `PATH`.
- Before the verifier. No production reading is owed before the verifier. With no wave, gate or protected owner in flight, the protected verifier launches: `launch-verify --model opus --effort high`.
- Closing outcome. Root 1's closing outcome owner takes the consumer reading (`## Triage notes`) and records it in its report beside OP-01's verdict.
- Release step. `CLAUDE.md`'s current-state lines, `version.txt` (16.12.0) and `CHANGELOG.md` change at the release step, after `CLAUDE.md`'s readers run. Only once a release exists is the session "NOP Figma parity 1:1" sent the version and the exact command.

## Handoff
- Source: `docs/audits/operator-findings-20261103-1143-unadmitted-writer-recovery.md`, `docs/audits/pragmatic-review-report-v43.md`, `docs/audits/pragmatic-review-report-v44.md`, `docs/audits/pragmatic-review-report-v45.md`, `docs/audits/pragmatic-review-report-v46.md`
- Scope: `docs/audits/operator-findings-20261103-1143-unadmitted-writer-recovery.md#OP-01`, `docs/audits/operator-findings-20261103-1143-unadmitted-writer-recovery.md#OP-02`, `docs/audits/operator-findings-20261103-1143-unadmitted-writer-recovery.md#OP-03`, `docs/audits/operator-findings-20261103-1143-unadmitted-writer-recovery.md#OP-04`, `docs/audits/operator-findings-20261103-1143-unadmitted-writer-recovery.md#OP-05`, `docs/audits/pragmatic-review-report-v43.md#CR-01`, `docs/audits/pragmatic-review-report-v43.md#CR-02`, `docs/audits/pragmatic-review-report-v43.md#CR-03`, `docs/audits/pragmatic-review-report-v44.md#CR-01`, `docs/audits/pragmatic-review-report-v44.md#CR-02`, `docs/audits/pragmatic-review-report-v45.md#CR-01`, `docs/audits/pragmatic-review-report-v45.md#CR-02`, `docs/audits/pragmatic-review-report-v46.md#CR-01`
- State: `planned`
- Evidence: `uncommitted`; planned at `d7179f7cecd3395f9e1aee9e4589ce2f7fabc8f9` (its `tools/`, `references/` and `tests/` trees equal the baseline `60200a15dd4d9f0707b3f22c5ec46a77b0f0c747`)
- Next: `/start-impl docs/impl-guides/operator-findings-20261103-1143-unadmitted-writer-recovery-impl-guide-20261103-1155.md`
