# Implementation guide — B-17 guardian idle wait, self-evidenced chain shape and pre-verify progress

**Toolkit version:** 16.12.95
**Source:** `docs/audits/operator-findings-20261219-0818-b17-guardian-wait-chain-shape-and-progress.md`
**Generated:** 2026-12-19 08:28:00 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828-goal.md`
**First guide:** `docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261219-0820.md`
**Acceptance sweep:** none

## Triage notes

All three source rows are open and unplanned at `cfe940c36d891333d9c2b4c732fc2c32a45dc5b8`. The planning base differs from the source's measured commit `bfdcd8d6` only by the source report itself. The full source was read. Each `## Expected effects` command was replayed from the toolkit root and reproduced its stated baseline: OP-01 `False False`, OP-02 `False True`, OP-03 `False False`, all exit 0. The operator decided every item; no card waits on a decision and no finding is proposed for rejection or `landed`.

| Finding | Disposition | Tier rationale |
|---|---|---|
| OP-01, medium | IMPL-1 raises the guardian idle-wait window to 300 s and aligns its reference. | Standard, packed with IMPL-2 by shared file ownership. The constant and doc line are fixed by the operator; the wait-loop tests and the tool-timeout wording leave modest judgment. |
| OP-02, medium | IMPL-2 derives the Option A/B exemption from the report's own Findings table and removes the mirror registry. | Standard. The rule's accepted and refused shapes are fixed below; the executor chooses the reader reuse and test layout. |
| OP-03, medium | IMPL-3 renders a pre-verify-stopped round as `stopped` in `progress`. | Standard. Mechanism, rows and outputs are fixed by the source; the executor reads the act text through existing helpers. |

Planner-derived requirements, each traced to the source's own text and kept narrow:

- IMPL-1: the source justifies 300 s as "safely below" the runtime tool timeouts. A Claude Code foreground command defaults to a 120 s tool timeout, so the guardian's loop instruction must give the wait a tool timeout longer than the wait. Otherwise the runtime ends it first and the 10x reduction does not occur.
- IMPL-2: no file outside `docs/` defines the `**Chain shape:**` declaration that v171 and v172 wrote. That is the alignment `toolkit-repair/SKILL.md` needs so a future Option A/B report self-evidences. Its step 6 names the declaration once.
- IMPL-3: the source's own reading seeds an act in a bulleted `### RESUME-01 — …` / `- **Label:**` form that `tools/global_gate_resumption.py::read` refuses. Validation needs `**Kind:**`, an exact `## RESUME-01` heading, commits and a terminal ledger. The display therefore reads the act's two fields in a closed set of shapes, never through the admission validator. `progress-status/SKILL.md` publishes the round vocabulary `done | running | planned`, so it gains `stopped` in step 9 and its template line.

### Lineage and attempts

- OP-01 (guardian idle wait): `RECEIVE_SECONDS = 30` shipped with the guardian wrapper. No earlier guide carded the wait window. Zero attempted cycles and no paperwork cycle; no ratification is pending.
- OP-02 (chain-shape exemption): `NO_CHAIN_SHAPE` and its mirror grew by hand under G-411, G-435, G-444, G-456, G-457 and G-458. Each release added a reason, and none carded the self-evidence rule. Zero attempted cycles. Each of those cycles changed a test file, so no paperwork run exists.
- OP-03 (R17 progress display): `docs/audits/pragmatic-review-report-v171.md#CR-01` repaired `stage-row` for a pre-verify resumption and closed `landed` (G-457). It did not touch `_render_progress_body`. Zero attempted cycles on this subject.
- Context budget, measured: `references/guardian-mode.md` is reached only by `review-cycle` (211,774 B, delivery family). That is below the recorded family maximum (`impl-verify` 240,368 B against a 266,000 B ceiling). Neither it nor `progress-status/SKILL.md` or `toolkit-repair/SKILL.md` is on the mandated delivery chain (`impl-guide`, `start-impl`, `impl-verify`, `outcome-review`). The probe ran in a scratch clone of `cfe940c3`: `guardian-mode.md` +1 B and `progress-status/SKILL.md` +10 B, then `python3 -m unittest tests.test_skill_behaviour tests.test_toolkit_repair_contract tests.test_guardian_host`. It ran 344 tests, exit 0, and the family-maximum and mandated-round re-measurements passed. No recorded context figure moves for these edits. If one moves at integration anyway, `context_budget_rerecord.py apply --advance-provenance` is the integration writer's step (`impl-guide/SKILL.md` Step 4).
- Whole-tree baseline: 7,468 tests across 195 modules, `python3 tools/concurrent_test_run.py` (depth `full`) at `bfdcd8d6ae0d3458ad155abd446e67240d132277`, every module exit 0. Read from that runner's own per-module records in `~/.local/state/plumbrule/gate-timings.jsonl` (run of 2026-12-18T20:53Z, 195 records). `cfe940c3` adds only the source report. The figure sizes the run only; report the new count, command, commit, exit status and failing records separately.

### Boundaries for every card

Work only in `/Users/botmateusz/workspaces/claude/claude-skills-b17` on `claude/b17-guardian-wait-chain-shape-and-progress-20261219`. No merge, push, tag, `./install.sh`, `version.txt` or `CHANGELOG.md` change, and no change to a live guardian session, inbox or consumer repository. Preserve the 1-second inbox arrival check, immediate wake and caller/binding revalidation, and the exact `receive --wait` CLI. Preserve every `CHAIN_MATRIX` invariant (`G-435-Q1`, `G-444-D6`) and the `resume`/`stage-row` semantics. At integration, orchestration code stays `<= 4,420,000 B` (`python3 tools/skill_payload_budget.py`, 4,376,839 B at the base) and every `SKILL.md <= 48,000 B`. No test, assertion or coverage floor is weakened.

## Cards

### IMPL-1: Raise the guardian idle-wait window to five minutes

**Source:** `docs/audits/operator-findings-20261219-0818-b17-guardian-wait-chain-shape-and-progress.md#OP-01`
**Severity/Priority:** medium
**Workstream:** A — guardian wait and chain-shape exemption
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md` declares no running application
**Test baseline:** 7,468 tests across 195 modules, `python3 tools/concurrent_test_run.py` at `bfdcd8d6ae0d3458ad155abd446e67240d132277`, exit 0. Timings unmeasured.

#### Context

`tools/guardian_host.py::_receive` sets its deadline from `RECEIVE_SECONDS = 30`. Its inner loop sleeps at most 1 s and breaks as soon as the inbox directory's `st_mtime_ns` changes. On wake it revalidates the caller and binding before a new claim. Every empty timeout returns empty stdout, so an idle guardian LLM takes a fresh turn every 30 s. `references/guardian-mode.md` documents "up to 30 seconds of idle waiting" in its command table. Its loop paragraph tells both runtimes to run `receive --wait` in the foreground and repeat after each reply or empty timeout. `tests/test_guardian_host.py::test_idle_receive_times_out_and_rechecks_after_waking` patches the constant to 0 and covers one wake; nothing pins the value.

#### Reading at guide time

`docs/audits/operator-findings-20261219-0818-b17-guardian-wait-chain-shape-and-progress.md#OP-01` — Read how: `python3 -c "import pathlib as P,sys;sys.path.insert(0,'.');from tools import guardian_host as G;from markdown_it import MarkdownIt;t=P.Path('references/guardian-mode.md').read_text(encoding='utf-8');rows=[tok.content.split() for tok in MarkdownIt().parse(t) if tok.type=='inline'];w=[r for r in rows if {'300','seconds'}.issubset(r) or {'5','minutes'}.issubset(r)];print(G.RECEIVE_SECONDS>=300,bool(w))"` — from the toolkit root

Value at emission: `False False` at `bfdcd8d6`; target: `True True`

Planning replay at `cfe940c3` printed `False False` and exited 0.

#### What to do

1. Set `RECEIVE_SECONDS = 300` in `tools/guardian_host.py` (operator decision). Change nothing else in `_receive`: the 1 s sleep bound, the mtime break, the lock release and the caller/binding revalidation stay byte-identical. The `receive --wait` argument handling stays as is.
2. In `references/guardian-mode.md` change the `receive --wait` table row to document "up to 300 seconds (5 minutes) of idle waiting" or "up to 300 seconds of idle waiting". In the loop paragraph, tell the guardian in one short clause to grant that foreground wait a tool timeout longer than 300 seconds, so the runtime never ends the wait first. Name no vendor model and keep the file concise.
3. In `tests/test_guardian_host.py` pin `RECEIVE_SECONDS == 300`. Show that an arrival before the deadline wakes the wait after its first 1 s tick, never at the deadline. An idle wait with an elapsed deadline returns empty output. A caller or binding that changed while waiting is refused on wake. Use the module's existing `time.sleep` / `time.monotonic` patching, never a real 300 s wait.

Reuse: `_receive`, `_claim`, `observe_caller`, `_host` and the `SharedGuardianTests` fixture (`attach`, `invoke`, `pane`) already exist. `grep -n RECEIVE_SECONDS` hits only `tools/guardian_host.py` and one test patch.

#### Scope

- Files: `tools/guardian_host.py`, `references/guardian-mode.md`, `tests/test_guardian_host.py`, `tests/test_toolkit_repair_contract.py`
- New files: none
- Dependencies: none added

`tests/test_toolkit_repair_contract.py` asserts `references/guardian-mode.md` bytes (`GUARDIAN_PATH`). It is in scope so that reader stays green. Edit it only if one of its pinned clauses must move with the doc line, which the planned change does not require.

#### Definition of Done

- [ ] reading: `python3 -c "import pathlib as P,sys;sys.path.insert(0,'.');from tools import guardian_host as G;from markdown_it import MarkdownIt;t=P.Path('references/guardian-mode.md').read_text(encoding='utf-8');rows=[tok.content.split() for tok in MarkdownIt().parse(t) if tok.type=='inline'];w=[r for r in rows if {'300','seconds'}.issubset(r) or {'5','minutes'}.issubset(r)];print(G.RECEIVE_SECONDS>=300,bool(w))"` prints `True True`.
- [ ] judgment: `RECEIVE_SECONDS == 300` is pinned by a test. With the same arrival injected on the first 1 s tick, the wait returns that message after exactly one sleep call, so it never waits out the deadline. With the deadline elapsed and no arrival, `receive --wait` prints nothing and exits 0. With the caller's pane or binding changed during the wait, the wake refuses with "guardian changed while receiving".
- [ ] judgment: `receive --wait` accepts exactly the arguments it accepted before. `receive --wait 100` and a non-guardian caller still refuse, as `test_guardian_host.py` pins today.
- [ ] judgment: `references/guardian-mode.md`'s loop instruction asks for a foreground tool timeout above 300 seconds. The wrapper prompt's live SHA-256 of the file and every assertion in `tests.test_toolkit_repair_contract` and `tests.test_guardian_register` pass.
- [ ] judgment: Pass `tests.test_guardian_host`, `tests.test_guardian_register`, `tests.test_toolkit_repair_contract`, `tests.test_install_contract` and `tests.test_skill_behaviour`. Pass the live corpus checks in `tests.test_gate_reader_scope_contract`, `tests.test_review_cycle_change_brief_contract` and `tests.test_lightweight_contract`, plus the complete local block at integration.

#### Edge cases

- An arrival during the wait wakes it within one 1 s tick whatever the remaining deadline is; a test that sleeps 300 s or more is a defect of the test.
- Empty stdout on timeout keeps the guardian's repeat-the-wait rule unchanged; the timeout never prints a sentinel.
- A guardian that loses its identity mid-wait stops on wake exactly as at 30 s; raising the window adds no unchecked claim.

#### Test scenarios

- **Unit:** Patch `time.sleep` to publish a report on its first call and count the calls. One call followed by the claimed message passes; reaching the deadline fails. Patch `time.monotonic` past the deadline with no arrival and assert empty output.
- **Integration:** Agent 1 reruns OP-01 and `tests.test_guardian_host`, then reads the wrapper's guardian prompt for a 64-hex digest equal to the edited file's SHA-256.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-2: Self-evidence the Option A/B chain-shape exemption from the report's Findings table

**Source:** `docs/audits/operator-findings-20261219-0818-b17-guardian-wait-chain-shape-and-progress.md#OP-02`
**Severity/Priority:** medium
**Workstream:** A — guardian wait and chain-shape exemption
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md` declares no running application
**Test baseline:** 7,468 tests across 195 modules, `python3 tools/concurrent_test_run.py` at `bfdcd8d6ae0d3458ad155abd446e67240d132277`, exit 0. Timings unmeasured.

#### Context

`tests/test_consumer_chain_e2e.py::unshaped_consumer_reports` flags each consumer report linked from one release's `CHANGELOG.md` section. A report escapes only with a `legacy`+`new` terminal `CHAIN_MATRIX` pair or a non-blank reason in `NO_CHAIN_SHAPE`. That reason applies only when the identity is also in `NO_CHAIN_SHAPE_REPORTS`, a frozenset mirror of the dict's 13 keys. `toolkit-repair/SKILL.md` step 6 already says an Option A/B fix needs only a fast unit test and no `CHAIN_MATRIX` cell. Both `docs/audits/pragmatic-review-report-v171.md` and `docs/audits/pragmatic-review-report-v172.md` declare `**Chain shape:** option A` in their single Findings row, yet each release still added a hand-written reason. Two tests pin the mirror: `test_frozen_no_chain_shape_keys_match_the_ten_existing_reasons` and `test_reason_under_an_eleventh_report_does_not_apply`. `test_newest_release_section_is_shaped` reads the newest section, 16.12.95, which links v172.

#### Reading at guide time

`docs/audits/operator-findings-20261219-0818-b17-guardian-wait-chain-shape-and-progress.md#OP-02` — Read how: `python3 -c "import pathlib as P,sys,tempfile;sys.path.insert(0,'.');import tests.test_consumer_chain_e2e as M;b=chr(124);d1=P.Path(tempfile.mkdtemp());(d1/'docs/audits').mkdir(parents=True);(d1/'CHANGELOG.md').write_text('## [1.0.0]\n\n[r](docs/audits/pragmatic-review-report-v999.md)\n');(d1/'docs/audits/pragmatic-review-report-v999.md').write_text(f'# Pragmatic Review — v999\n\n## Review moment\n- **Scope:** consumer defect\n\n## Summary\n- Deleted false refusal.\n\n## Findings\n{b} ID {b} Area {b} Severity {b} Location {b} Price {b} Breaks if removed {b} Recorded justification {b} Proposed subtraction {b}\n{b}---{b}---{b}---{b}---{b}---{b}---{b}---{b}---{b}\n{b} CR-01 {b} 1 {b} med {b} x {b} y {b} Nothing {b} z {b} **(A) Delete the check: this one.** **Chain shape:** option A, so toolkit-repair step 6 asks only for a fast unit test, no CHAIN_MATRIX cell. {b}\n');d2=P.Path(tempfile.mkdtemp());(d2/'docs/audits').mkdir(parents=True);(d2/'CHANGELOG.md').write_text('## [1.0.0]\n\n[r](docs/audits/pragmatic-review-report-v998.md)\n');(d2/'docs/audits/pragmatic-review-report-v998.md').write_text('# Pragmatic Review — v998\n\n## Review moment\n- **Scope:** consumer chain defect\n\n## Summary\n- Preserves hard refusal.\n');print(M.unshaped_consumer_reports(d1,'1.0.0',())==[],M.unshaped_consumer_reports(d2,'1.0.0',())==['docs/audits/pragmatic-review-report-v998.md'])"` — from the toolkit root

Value at emission: `False True` at `bfdcd8d6`; target: `True True`

Planning replay at `cfe940c3` printed `False True` and exited 0.

#### What to do

1. In `unshaped_consumer_reports`, treat a consumer report as self-evidenced Option A/B when its own `## Findings` table has at least one data row and every data row declares `**Chain shape:** option A` or `**Chain shape:** option B`. Read the table from reader-visible lines, so HTML comments and strikethrough never count. Such a report needs no cell and no reason. Every other consumer report keeps today's rule: no terminal `legacy`+`new` pair and no legacy reason means unshaped.
2. Delete `NO_CHAIN_SHAPE_REPORTS`. Keep `NO_CHAIN_SHAPE` as the single frozen historical table of the 11 pre-rule reasons (v151–v170) and drop the v171 and v172 entries, which the rule now self-evidences. Make adding a twelfth entry fail a named test, so the table cannot grow back by hand. A blank reason under a legacy key still leaves its report unshaped.
3. Replace the two mirror tests with tests that pin the frozen key set, the self-evidenced acceptance and each refused shape listed in the DoD. Keep `test_newest_release_section_is_shaped` and the historical-version assertions green unchanged.
4. In `toolkit-repair/SKILL.md` step 6, add one clause: the scoped pragmatic report's finding declares `**Chain shape:** option A` or `option B`, which the release check reads in place of a `NO_CHAIN_SHAPE` reason. Every clause `tests/test_toolkit_repair_contract.py` pins for "the fix" stays, including "no `NO_CHAIN_SHAPE` exemption" for chain-preserving fixes.

Reuse: `references/finding_guard.py`'s `_visible_lines`, `_finding_sections` and `_cells` already read a report's visible `## Findings` rows. `tests/test_falsifiable_card_contract.py` imports `references.finding_guard`. `grep -rn "Chain shape" --include=*.py` outside `docs/` returns none.

#### Scope

- Files: `tests/test_consumer_chain_e2e.py`, `toolkit-repair/SKILL.md`, `tests/test_toolkit_repair_contract.py`
- New files: none
- Dependencies: none added

`tests/test_toolkit_repair_contract.py` asserts `toolkit-repair/SKILL.md` bytes. Edit it only to pin the new step-6 clause beside the existing ones.

#### Definition of Done

- [ ] reading: `python3 -c "import pathlib as P,sys,tempfile;sys.path.insert(0,'.');import tests.test_consumer_chain_e2e as M;b=chr(124);d1=P.Path(tempfile.mkdtemp());(d1/'docs/audits').mkdir(parents=True);(d1/'CHANGELOG.md').write_text('## [1.0.0]\n\n[r](docs/audits/pragmatic-review-report-v999.md)\n');(d1/'docs/audits/pragmatic-review-report-v999.md').write_text(f'# Pragmatic Review — v999\n\n## Review moment\n- **Scope:** consumer defect\n\n## Summary\n- Deleted false refusal.\n\n## Findings\n{b} ID {b} Area {b} Severity {b} Location {b} Price {b} Breaks if removed {b} Recorded justification {b} Proposed subtraction {b}\n{b}---{b}---{b}---{b}---{b}---{b}---{b}---{b}---{b}\n{b} CR-01 {b} 1 {b} med {b} x {b} y {b} Nothing {b} z {b} **(A) Delete the check: this one.** **Chain shape:** option A, so toolkit-repair step 6 asks only for a fast unit test, no CHAIN_MATRIX cell. {b}\n');d2=P.Path(tempfile.mkdtemp());(d2/'docs/audits').mkdir(parents=True);(d2/'CHANGELOG.md').write_text('## [1.0.0]\n\n[r](docs/audits/pragmatic-review-report-v998.md)\n');(d2/'docs/audits/pragmatic-review-report-v998.md').write_text('# Pragmatic Review — v998\n\n## Review moment\n- **Scope:** consumer chain defect\n\n## Summary\n- Preserves hard refusal.\n');print(M.unshaped_consumer_reports(d1,'1.0.0',())==[],M.unshaped_consumer_reports(d2,'1.0.0',())==['docs/audits/pragmatic-review-report-v998.md'])"` prints `True True`.
- [ ] judgment: Supported shapes: a consumer report whose visible `## Findings` table has one or more data rows. Each row carries `**Chain shape:** option A` or `**Chain shape:** option B`, followed by a comma, full stop, space or the cell's end. A single row and two rows mixing A and B are both admitted. Pin each with a positive fixture and a negative neighbour.
- [ ] judgment: Out-of-scope shapes stay unshaped without a cell: no `## Findings` table, a table where one row lacks the declaration, `option C`, `options A/B`, `option AB`, and "option A" without the bold label. So do the declaration placed only in `## Summary`, `## Expected effects` or another section's table, and the declaration inside an HTML comment or strikethrough. Each is a named failing case. A self-evidenced report under the newest release also passes when the cell set is empty.
- [ ] judgment: `NO_CHAIN_SHAPE_REPORTS` no longer exists. `NO_CHAIN_SHAPE`'s key set equals exactly the 11 legacy identities and a twelfth key reddens a named test. `docs/audits/pragmatic-review-report-v171.md` and `docs/audits/pragmatic-review-report-v172.md` are not hardcoded and still pass `test_newest_release_section_is_shaped` and the 16.12.94 section through the rule.
- [ ] judgment: `toolkit-repair/SKILL.md` stays `<= 48,000 B`, names the declaration in step 6 and keeps every pinned "the fix" clause. Pass `tests.test_consumer_chain_e2e` and `tests.test_toolkit_repair_contract`, the live corpus checks in `tests.test_gate_reader_scope_contract`, `tests.test_review_cycle_change_brief_contract` and `tests.test_lightweight_contract`, plus the complete local block at integration.

#### Edge cases

- A chain-preserving consumer report without a cell is flagged whether or not it also names "option A" in prose outside its Findings table.
- A report with both a terminal pair and the declaration passes once and is never double-counted; a report linked twice in one section is flagged at most once.
- A non-consumer report (no consumer label in its review moment) is never flagged, with or without the declaration.

#### Test scenarios

- **Unit:** A synthetic repository whose report carries one `option A` row returns `[]`. The same report with a second row lacking the declaration returns that report's path. Repeat for `option C`, a Summary-only declaration and an HTML-commented one.
- **Integration:** Agent 1 runs OP-02 and `unshaped_consumer_reports(ROOT, version, CHAIN_MATRIX)` for 16.12.95, 16.12.94 and 16.12.51 at the integrated tree, then compares the results with the base.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-3: Render a pre-verify-stopped round as stopped in progress

**Source:** `docs/audits/operator-findings-20261219-0818-b17-guardian-wait-chain-shape-and-progress.md#OP-03`
**Severity/Priority:** medium
**Workstream:** B — progress pre-verify stop display
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md` declares no running application
**Test baseline:** 7,468 tests across 195 modules, `python3 tools/concurrent_test_run.py` at `bfdcd8d6ae0d3458ad155abd446e67240d132277`, exit 0. Timings unmeasured.

#### Context

`tools/round_close.py::_render_progress_body` marks an implementation report completed when a chain verification names it. It sets `running = 1` whenever fewer reports are completed than exist. `Rounds detail:` prints every uncompleted report as `running`. A pre-verify Global-gate resumption leaves the stopped report unverified by construction. On the source fixture, `progress` prints `1 done / 1 running`, `round 1: running`, repair round `2 of 5` with `1` of `2` done, and ELI5 "a verification is owed", although round 2 verified every card. The later implementation report carries `**Global-gate resumption:** \`<act>#RESUME-nn\``. `tools/global_gate_resumption.py::reference` reads that one line. The act's section names `Latest implementation` and, for a pre-verify stop, no `Blocked verification` or exactly `none — pre-verify stop`.

#### Reading at guide time

`docs/audits/operator-findings-20261219-0818-b17-guardian-wait-chain-shape-and-progress.md#OP-03` — Read how: `python3 -c "import pathlib as P,subprocess as S,sys,tempfile;sys.path.insert(0,'.');from tools import round_close as R;b,q=chr(124),chr(96);d=P.Path(tempfile.mkdtemp());S.run(['git','init','-q'],cwd=d,check=True);S.run(['git','config','user.email','t@e'],cwd=d,check=True);S.run(['git','config','user.name','t'],cwd=d,check=True);(d/'docs/audits').mkdir(parents=True);(d/'docs/impl-guides').mkdir(parents=True);src='docs/audits/review.md';g='docs/impl-guides/x-impl-guide-20260101-0900.md';i1='docs/impl-guides/x-impl-guide-20260101-0900-impl-report-20260101-1000.md';i2='docs/impl-guides/x-impl-guide-20260101-0900-impl-report-20260101-1100.md';v2='docs/impl-guides/x-impl-guide-20260101-0900-verify-report-20260101-1200.md';act='docs/audits/operator-decisions-20260101-1030-x.md';(d/src).write_text(f'# Operator findings\n\n## Findings\n\n{b} ID {b} Severity {b} Area {b} Finding {b}\n{b}---{b}---{b}---{b}---{b}\n{b} OP-01 {b} low {b} x {b} y {b}\n\n## Handoff\n- Source: {q}operator{q}\n- Scope: {q}OP-01{q}\n- State: {q}reviewed{q}\n- Evidence: {q}abc{q}\n- Next: {q}/impl-guide{q}\n');(d/g).write_text(f'# Guide\n\n### IMPL-01: First\n\n**Wave:** 1\n**Source:** {q}{src}#OP-01{q}\n\n## Handoff\n- Source: {q}{src}{q}\n- Scope: {q}{src}#OP-01{q}\n- State: {q}planned{q}\n- Evidence: {q}abc{q}\n- Next: {q}/start-impl {g}{q}\n');(d/i1).write_text(f'# Impl 1\n\n**Delivery round:** 1 of 5\n**Source:** {q}{g}{q}, {q}none{q}\n\n## Card results\n{b} Card {b} Outcome {b} Evidence {b}\n{b}---{b}---{b}---{b}\n{b} {q}{g}#IMPL-01{q} {b} implemented {b} abc {b}\n\n## Handoff\n- Source: {q}{g}{q}\n- Scope: {q}{g}#IMPL-01{q}\n- State: {q}implemented{q}\n- Evidence: {q}abc{q}\n- Next: {q}/impl-verify {g} {i1}{q}\n');(d/act).write_text(f'# Decisions\n\n### RESUME-01 — pre-verify resumption\n\n- **Schema:** {q}global-gate-resumption-v1{q}\n- **Guide:** {q}{g}{q}\n- **Latest implementation:** {q}{i1}{q}\n- **Blocked verification:** none — pre-verify stop\n- **Failed global checks:** {q}quality gates{q}\n');(d/i2).write_text(f'# Impl 2\n\n**Delivery round:** 2 of 5\n**Source:** {q}{g}{q}, {q}none{q}\n**Global-gate resumption:** {q}{act}#RESUME-01{q}\n\n## Card results\n{b} Card {b} Outcome {b} Evidence {b}\n{b}---{b}---{b}---{b}\n{b} {q}{g}#IMPL-01{q} {b} implemented {b} def {b}\n\n## Handoff\n- Source: {q}{g}{q}\n- Scope: {q}{g}#IMPL-01{q}\n- State: {q}implemented{q}\n- Evidence: {q}def{q}\n- Next: {q}/impl-verify {g} {i2}{q}\n');(d/v2).write_text(f'# Verify 2\n\n**Delivery round:** 2 of 5\n**Source:** {q}{g}{q}, {q}{i2}{q}, {q}none{q}\n**Previous verification-chain head:** {q}none{q}\n**Global-gate resumption:** {q}{act}#RESUME-01{q}\n\n## Card verification\n{b} Card {b} Status {b} Notes {b}\n{b}---{b}---{b}---{b}\n{b} {q}{g}#IMPL-01{q} {b} verified {b} ok {b}\n\n## Handoff\n- Source: {q}{g}{q}, {q}{i2}{q}\n- Scope: {q}{g}#IMPL-01{q}\n- State: {q}verified{q}\n- Evidence: {q}def{q}\n- Next: {q}done{q}\n');S.run(['git','add','.'],cwd=d,check=True);S.run(['git','commit','-qm','seed'],cwd=d,check=True);out=R.render_progress(d,g);rows={r['level']:r for r in out['rows']};print(rows['rounds']['position']=='1 done / 0 running / unavailable planned',out['eli5']=='**ELI5:** wave 1 of 1, 1 of 1 cards independently verified; 1 attempted; no round is running')"` — from the toolkit root

Value at emission: `False False` at `bfdcd8d6`; target: `True True`

Planning replay at `cfe940c3` printed `False False` and exited 0. The reading drives `tools/round_close.py::render_progress`. Its display read `rounds 1 done / 1 running / unavailable planned` and `Rounds detail: round 1: running — …-1000; round 2: done — …-1100`.

#### What to do

1. In `_render_progress_body`, derive the stopped set from the chain's implementation reports. A report is stopped when a later chain implementation report cites a `**Global-gate resumption:**` act whose section names that report as `Latest implementation` while `Blocked verification` is absent or `none — pre-verify stop`, and no chain verification names the report. Read the act through the renderer's own artifact reader and reader-visible lines. Never call the admission validator `global_gate_resumption.read` and never raise out of `progress`. A malformed citation or an unreadable act leaves today's rendering.
2. Make `running` count only uncompleted reports outside the stopped set. Print stopped reports as `round {n}: stopped — {stem}` in `Rounds detail:`. In the `repair round` row, exclude stopped reports from the `Of` count while the position keeps the newest report's `**Delivery round:**` value, because a stopped round still spent its budget. ELI5 then reads "no round is running" when nothing is running.
3. Keep `completed_current_rounds`, `spent_rounds`, `round_bound` and `next_attempt` unchanged. Leave `resume`, `stage-row` and `global_gate_resumption.read` untouched.
4. In `progress-status/SKILL.md`, add `stopped` to step 9's round vocabulary in one clause (a report a later report's pre-verify resumption act names) and to the template's `Rounds detail:` line.
5. Add the two source regressions in `tests/test_round_close.py` beside `RoundCloseProgressTests`. The completed resumed cycle gives `0 running`, "no round is running" and "round 1: stopped". The in-progress one, before round 2's verification, gives `1 running` and "a verification is owed".

Reuse: `global_gate_resumption.reference`, `report_preflight._visible`, `_progress_chain`, `_named_attempts`, `canonical_ref`, `lifecycle_paths.read_artifact` and `DELIVERY_ROUND_FIELD` exist. No progress code reads a resumption act today (`grep -n global_gate_resumption tools/round_close.py` hits only the admission paths).

#### Scope

- Files: `tools/round_close.py`, `tests/test_round_close.py`, `tests/test_round_close_2.py`, `progress-status/SKILL.md`, `tests/test_continuous_mode_contract.py`, `tests/test_artifact_roots.py`
- New files: none
- Dependencies: none added

`tests/test_round_close_2.py` is the `_2` shard of `tests/test_round_close.py` and travels with it. `tests/test_continuous_mode_contract.py` and `tests/test_artifact_roots.py` assert `progress-status/SKILL.md` bytes. They are in scope to stay green and are edited only if a pinned template expectation must move with the new vocabulary.

#### Definition of Done

- [ ] reading: `python3 -c "import pathlib as P,subprocess as S,sys,tempfile;sys.path.insert(0,'.');from tools import round_close as R;b,q=chr(124),chr(96);d=P.Path(tempfile.mkdtemp());S.run(['git','init','-q'],cwd=d,check=True);S.run(['git','config','user.email','t@e'],cwd=d,check=True);S.run(['git','config','user.name','t'],cwd=d,check=True);(d/'docs/audits').mkdir(parents=True);(d/'docs/impl-guides').mkdir(parents=True);src='docs/audits/review.md';g='docs/impl-guides/x-impl-guide-20260101-0900.md';i1='docs/impl-guides/x-impl-guide-20260101-0900-impl-report-20260101-1000.md';i2='docs/impl-guides/x-impl-guide-20260101-0900-impl-report-20260101-1100.md';v2='docs/impl-guides/x-impl-guide-20260101-0900-verify-report-20260101-1200.md';act='docs/audits/operator-decisions-20260101-1030-x.md';(d/src).write_text(f'# Operator findings\n\n## Findings\n\n{b} ID {b} Severity {b} Area {b} Finding {b}\n{b}---{b}---{b}---{b}---{b}\n{b} OP-01 {b} low {b} x {b} y {b}\n\n## Handoff\n- Source: {q}operator{q}\n- Scope: {q}OP-01{q}\n- State: {q}reviewed{q}\n- Evidence: {q}abc{q}\n- Next: {q}/impl-guide{q}\n');(d/g).write_text(f'# Guide\n\n### IMPL-01: First\n\n**Wave:** 1\n**Source:** {q}{src}#OP-01{q}\n\n## Handoff\n- Source: {q}{src}{q}\n- Scope: {q}{src}#OP-01{q}\n- State: {q}planned{q}\n- Evidence: {q}abc{q}\n- Next: {q}/start-impl {g}{q}\n');(d/i1).write_text(f'# Impl 1\n\n**Delivery round:** 1 of 5\n**Source:** {q}{g}{q}, {q}none{q}\n\n## Card results\n{b} Card {b} Outcome {b} Evidence {b}\n{b}---{b}---{b}---{b}\n{b} {q}{g}#IMPL-01{q} {b} implemented {b} abc {b}\n\n## Handoff\n- Source: {q}{g}{q}\n- Scope: {q}{g}#IMPL-01{q}\n- State: {q}implemented{q}\n- Evidence: {q}abc{q}\n- Next: {q}/impl-verify {g} {i1}{q}\n');(d/act).write_text(f'# Decisions\n\n### RESUME-01 — pre-verify resumption\n\n- **Schema:** {q}global-gate-resumption-v1{q}\n- **Guide:** {q}{g}{q}\n- **Latest implementation:** {q}{i1}{q}\n- **Blocked verification:** none — pre-verify stop\n- **Failed global checks:** {q}quality gates{q}\n');(d/i2).write_text(f'# Impl 2\n\n**Delivery round:** 2 of 5\n**Source:** {q}{g}{q}, {q}none{q}\n**Global-gate resumption:** {q}{act}#RESUME-01{q}\n\n## Card results\n{b} Card {b} Outcome {b} Evidence {b}\n{b}---{b}---{b}---{b}\n{b} {q}{g}#IMPL-01{q} {b} implemented {b} def {b}\n\n## Handoff\n- Source: {q}{g}{q}\n- Scope: {q}{g}#IMPL-01{q}\n- State: {q}implemented{q}\n- Evidence: {q}def{q}\n- Next: {q}/impl-verify {g} {i2}{q}\n');(d/v2).write_text(f'# Verify 2\n\n**Delivery round:** 2 of 5\n**Source:** {q}{g}{q}, {q}{i2}{q}, {q}none{q}\n**Previous verification-chain head:** {q}none{q}\n**Global-gate resumption:** {q}{act}#RESUME-01{q}\n\n## Card verification\n{b} Card {b} Status {b} Notes {b}\n{b}---{b}---{b}---{b}\n{b} {q}{g}#IMPL-01{q} {b} verified {b} ok {b}\n\n## Handoff\n- Source: {q}{g}{q}, {q}{i2}{q}\n- Scope: {q}{g}#IMPL-01{q}\n- State: {q}verified{q}\n- Evidence: {q}def{q}\n- Next: {q}done{q}\n');S.run(['git','add','.'],cwd=d,check=True);S.run(['git','commit','-qm','seed'],cwd=d,check=True);out=R.render_progress(d,g);rows={r['level']:r for r in out['rows']};print(rows['rounds']['position']=='1 done / 0 running / unavailable planned',out['eli5']=='**ELI5:** wave 1 of 1, 1 of 1 cards independently verified; 1 attempted; no round is running')"` prints `True True`.
- [ ] judgment: Supported act shapes, each pinned with a positive fixture and a negative neighbour. One is the canonical section `## RESUME-nn` with `**Latest implementation:** \`path\``. The other is the bulleted section `### RESUME-nn — title` with `- **Latest implementation:** \`path\``. For both, `Blocked verification` is absent, `none — pre-verify stop` or the same value backticked. Out-of-scope shapes leave the report's state as today: other heading levels, an unbackticked path, a duplicated field, a missing or second section for the cited ID, and a `Blocked verification` naming a report. So do lines hidden by an HTML comment or strikethrough, an act cited only by a verification report, and one cited by the stopped report itself.
- [ ] judgment: On the completed resumed fixture the rounds row reads `1 done / 0 running / unavailable planned`, `Rounds detail:` reads `round 1: stopped — …` then `round 2: done — …`, and the repair-round row reads position `2 of 5` with `1` of `1`. Before round 2's verification, the rounds row reads `0 done / 1 running`, ELI5 ends "a verification is owed" and round 1 still reads `stopped`.
- [ ] judgment: A chain with no resumption act renders byte-identically to the base for every existing progress test. An ordinary unverified newest report still reads `running` and "a verification is owed". `spent_rounds` and `next_attempt` equal the base values on both resumed fixtures.
- [ ] judgment: `progress-status/SKILL.md` names `stopped` in step 9 and its template line. Pass `tests.test_round_close`, `tests.test_round_close_2`, `tests.test_round_close_outcome_resume`, `tests.test_global_gate_resumption`, `tests.test_continuous_mode_contract`, `tests.test_artifact_roots` and `tests.test_skill_behaviour`. Pass the live corpus checks in `tests.test_gate_reader_scope_contract`, `tests.test_review_cycle_change_brief_contract` and `tests.test_lightweight_contract`, plus the complete local block at integration.

#### Edge cases

- A stopped report that a later verification does name counts as `done`, never `stopped`: verification wins.
- Two resumption acts naming two different stopped reports mark both stopped; one act cited twice marks its report once.
- A malformed `**Global-gate resumption:**` line in a later report leaves `progress` exiting 0 with today's rendering rather than raising.

#### Test scenarios

- **Unit:** Seed the source fixture's commit, render, and assert the rounds row, ELI5 and `Rounds detail:` strings exactly. Then remove the `**Global-gate resumption:**` line from the later report and assert round 1 renders `running` again.
- **Integration:** Agent 2 runs OP-03 and `round_close.py progress` on the in-progress fixture. It compares `spent_rounds`, `next_attempt` and the display with the base renderer's output on a chain without an act.

#### Dependencies

- Blocked by: none
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. The two agents run in parallel, so each needs an isolated workspace or a serialized shared directory with before/after snapshots; parallel shared execution without attribution is refused before launch. Compose by ownership and dependencies first; split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

### Guide execution wave 1 (parallel)

- Relation forced by: file ownership — IMPL-1 and IMPL-2 share `tests/test_toolkit_repair_contract.py`, which asserts both `references/guardian-mode.md` and `toolkit-repair/SKILL.md`, so Agent 1 runs IMPL-1 then IMPL-2. IMPL-3 owns disjoint paths. No card records a measurement over a sibling's bytes; each byte bound in a DoD reads that card's own file. No card extends a sibling-created artifact or depends on a removal. No card moves a recorded value: the context-budget probe above moved none. The three acceptance claims can hold together.
- **Agent 1 — Workstream A: guardian wait and chain-shape exemption** — IMPL-1, IMPL-2 — files: `tools/guardian_host.py`, `references/guardian-mode.md`, `tests/test_guardian_host.py`, `tests/test_toolkit_repair_contract.py`, `tests/test_consumer_chain_e2e.py`, `toolkit-repair/SKILL.md` — complexity: S — reasoning: standard
- **Agent 2 — Workstream B: progress pre-verify stop display** — IMPL-3 — files: `tools/round_close.py`, `tests/test_round_close.py`, `tests/test_round_close_2.py`, `progress-status/SKILL.md`, `tests/test_continuous_mode_contract.py`, `tests/test_artifact_roots.py` — complexity: M — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 3 | M | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-b17` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

The lanes follow `references/gate-depth.md` and the published local block. Project commands require the ordinary invocation opt-in. The coordinator checks each writer's path ownership, reruns the three readings on the joined tree and requires three `True True` results. It runs the full published local block in `CLAUDE.md` once, at final integration: tests with coverage floors, lossless check, payload budget (orchestration code `<= 4,420,000 B`, every `SKILL.md <= 48,000 B`), formatting, lint, typing and shell checks. It requires every stage green, no test-count drop below the recorded baseline and no weakened assertion.

After implementation evidence is committed, bind fresh same-HEAD host gate evidence before protected independent verification. Follow `references/full-measurements.md`. The independent owner checks the guardian wait loop, the chain-shape rule's refused shapes and the progress fixtures directly. No fixture result proves a live guardian session, a release or a consumer repository change.

## Handoff

- Source: `docs/audits/operator-findings-20261219-0818-b17-guardian-wait-chain-shape-and-progress.md`
- Scope: `docs/audits/operator-findings-20261219-0818-b17-guardian-wait-chain-shape-and-progress.md#OP-01`, `docs/audits/operator-findings-20261219-0818-b17-guardian-wait-chain-shape-and-progress.md#OP-02`, `docs/audits/operator-findings-20261219-0818-b17-guardian-wait-chain-shape-and-progress.md#OP-03`
- State: `planned`
- Evidence: `uncommitted` at planning base `cfe940c36d891333d9c2b4c732fc2c32a45dc5b8`. All three source readings reproduced their stated baselines.
- Next: `/start-impl docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828.md`
