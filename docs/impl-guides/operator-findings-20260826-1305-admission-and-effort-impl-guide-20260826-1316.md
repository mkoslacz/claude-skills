# Implementation Guide — admission launch precondition and Codex effort floor

**Toolkit version:** 11.0.0
**Source:** `docs/audits/operator-findings-20260826-1305-admission-and-effort.md`
**Generated:** 2026-08-26 13:16:00
**Severity filter:** medium
**Start profile:** default

## Scope of this guide

Six cards. Five plan the `OP-nn` findings of the source report; `IMPL-6` plans
`docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251-verify-report-20260826-1231.md#IV-01`,
an emitted target finding from the v15 verification that the operator asked to carry into the same
delivery. That finding keeps its own identity and is bound by an additional `**Source:**` ref rather
than re-minted as an `OP-nn`.

**`IMPL-3` of the v15 guide is deliberately not here.** It is a `partial` card and
`references/review-lifecycle.md`'s dirty-route boundary keeps it on its own guide. Its route is a
selective repair, run separately and before or after this guide, never merged into it:

```text
/start-impl docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251.md IMPL-3 docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251-verify-report-20260826-1231.md
```

## Triage notes

Every finding admitted by the filter became a card; no rejection and no `landed` row is proposed, so
no `docs/audits/operator-decisions-*.md` accompanies this guide.

**Prior-cycle count per subject (Step 1.7).** No subject reaches an operator gate.

| Card | Subject | Prior cycles | What the search found |
|---|---|---|---|
| IMPL-1 | the operator-facing launch precondition for a verifier | 0 | `operator-findings-20260822-1643-default-optimization-admission.md` established the admission envelope and the receipt requirement, but no cycle has named the `impl-verify` wording that restates it. Measured today for the first time. |
| IMPL-2 | a blocked report naming its missing coordinate | 0 | `grep -n "by name\|missing coordinate\|whole-contract" docs/audits/operator-findings-20260825-0016-cutover-and-speed.md` returns nothing. Decision D9 lived only in `docs/specs/cutover-and-speed-20260824-2105.md:140` and never became a finding, so the cutover cycle changed the form without this subject ever being carded. |
| IMPL-3 | where a verifier reads launch/writer records per runtime | 0 | The route exists only in committed verification-report prose and in operator memory. No cycle has named its absence. |
| IMPL-4 | the `economy` row's Codex effort | **1 — and it is a deliberate reversal** | `docs/audits/operator-findings-20260803-1055.md#OP-02` is the cycle that *created* the `economy` tier and the calibration table, and it specified "Luna xhigh/medium for economy" on researched grounds ("Luna xhigh outperforms Opus 4.8 on the Artificial Analysis Coding Agent Index at ~¼ the cost"). This card reverses that specific choice at the operator's instruction. It is not a defect repair, and the guide says so rather than presenting it as one. |
| IMPL-5 | no commit between the last writer's terminal event and admission | 0 | The equality rule exists at `references/runtime-execution.md:155-158`; the operational consequence has never been stated or carded. Measured this session when a verification report's own commit violated it. |
| IMPL-6 | a guard for the gate block's Node-22 line | 0 | The line was added hours ago by `IMPL-2` of the v15 guide; `IV-01` is its first observation. |

**One consequence the operator has been told and has not resolved.** After `IMPL-4`, `economy` and
`standard` both resolve to Luna at `max` on the Codex route, so the tiers stop differing there. The
operator selected "raise economy", not "remove economy"; the removal question is recorded in
`docs/specs/admission-launch-and-luna-effort-20260826-1305.md` and no card assumes it.

---

### IMPL-1: Require a launched verifier where the operator reads it

**Source:** `docs/audits/operator-findings-20260826-1305-admission-and-effort.md#OP-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — verification contract
**Wave:** 1
**Reasoning tier:** high

#### Context
`impl-verify/SKILL.md:37` reads "**Run this skill in a fresh session**, never the implementation
session." `references/runtime-execution.md:167-168` requires "Launch the fresh verifier with explicit
model and effort selectors accepted by that launch call, and retain its launch receipt." A top-level
fresh session satisfies the first and violates the second, and the failure is silent until admission:
with zero launch calls there is no agent transcript, so `accepted_model`, `accepted_effort`,
`issued_at` and `no_history_run_id` have no source and the run emits `pre-admission-blocked-v1`.

That is not hypothetical. It happened in this repository on 2026-08-26 and cost one full verification
round plus a repair round whose code changed nothing.

#### Reading at guide time
- **Observable:** launch-requiring wording inside the skill's fresh-session section
- **Read how:** `sed -n '/^## FRESH SESSION REQUIREMENT/,/^## MUTATION/p' impl-verify/SKILL.md | grep -ci 'launch'`
- **Value at emission:** 0

#### What to do
1. Reword the fresh-session paragraph in `impl-verify/SKILL.md` so it requires a **launched**
   sub-agent carrying explicit model and effort selectors the launch call accepts, and says that an
   inline top-level session cannot satisfy it. Keep "never the implementation session".
2. **Pay for the bytes.** `impl-verify/SKILL.md` is 32,991 B against `TARGET_BYTES = 33,000` — 9 B of
   headroom — and `tools/skill_payload_budget.py:183` returns 1 on any over-target file without a
   reviewed exemption. Three candidate rewordings measured +88 B, +60 B and +44 B, so a trim is
   mandatory, not optional. Take it from prose that restates a rule owned elsewhere: `#### 2c. Tests`
   (2,450 B) and `## INVOCATION CONTRACT` (2,211 B) are the two largest candidates, and both restate
   material that `references/review-lifecycle.md` and `references/runtime-execution.md` own. Do not
   add a `TARGET_EXEMPTIONS` entry — `CLAUDE.md` records that trimming is the only remaining branch.
3. Add one assertion to the live-template suite in `tests/test_runtime_execution_contract.py` that the
   paragraph requires a launch and names a selector, and that a bare "fresh session" alone does not
   satisfy it.

Follow the pattern in: the existing live-template assertions in that same suite.

#### Scope
- Files: `impl-verify/SKILL.md`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The fresh-session paragraph requires a launched sub-agent with explicit model and effort selectors
- [ ] It states that an inline top-level session cannot satisfy the requirement
- [ ] `wc -c impl-verify/SKILL.md` is ≤ 33,000 and `python3 tools/skill_payload_budget.py` exits 0
- [ ] The trim is named in the implementation report, with the byte delta of both halves
- [ ] A test fails if the paragraph reverts to a bare "fresh session" with no launch wording
- [ ] That test is proven non-inert by a revert probe whose reddened set is recorded
- [ ] The full documented gate block passes

#### Edge cases
- Removing the launch wording from the paragraph reddens the new assertion, and restoring it makes the
  suite green again — the guard is two-sided, not presence-only.
- The trimmed prose is material owned by another file, so no rule is lost; the report names which file
  now carries each trimmed sentence.
- The file lands at or under 33,000 B, so the budget gate reports `ok` rather than `over-target`.

#### Test scenarios
- **Unit:** with the paragraph reverted to its current wording, the new assertion fails and names the
  missing launch requirement; with the new wording it passes.
- **Integration:** `python3 tools/skill_payload_budget.py` exits 0 and reports `impl-verify` as `ok`,
  not `exempt-over-target`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-2: Give the blocked form a channel for the missing coordinate

**Source:** `docs/audits/operator-findings-20260826-1305-admission-and-effort.md#OP-02`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — verification contract
**Wave:** 1
**Reasoning tier:** high

#### Context
`docs/specs/cutover-and-speed-20260824-2105.md:140` (decision D9) requires that a required key with no
harness-provided value be "recorded and blocked **by name** — the exact missing coordinate, never a
whole-contract 0% block". `grep -rn "never a whole-contract" docs/ references/ */SKILL.md` returns one
hit, in that spec: D9 never reached `references/runtime-execution.md`.

The shipped form makes compliance structurally impossible. `references/runtime-execution.md:183-186`
says "No other heading/prose"; `PRE_ADMISSION_BLOCKED_ALLOWED_H2` is a five-element frozenset;
`_pre_admission_moment_errors` rejects any `## Verification moment` line that is not `Commit` or the
`Protected admission` marker; card Evidence and Handoff `Next` are pinned to constants. A blocked
report therefore cannot say which coordinate was missing — as the one committed example shows.

#### Reading at guide time
- **Observable:** field matchers the blocked `## Verification moment` accepts, derived from the guard's own source
- **Read how:** `python3 -c "import sys,inspect;sys.path.insert(0,'.');import tests.test_report_content_contract as m;print(inspect.getsource(m._pre_admission_moment_errors).count('.match(line) is None'))"`
- **Value at emission:** 2

#### What to do
1. Add exactly one permitted `## Verification moment` field to the blocked disposition in
   `references/runtime-execution.md` and to the mirrored form in `impl-verify/SKILL.md`, naming the
   missing admission coordinate.
2. Teach `_pre_admission_moment_errors` to accept it, and require it: present, non-blank, and one of
   the contract's own receipt or top-level key names — derive that set from the contract rather than
   listing it.
3. **Do not deadlock the immutability guard.** The one already-committed blocked report
   (`docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251-verify-report-20260826-0814.md`)
   will not carry the new field and cannot be edited. Derive the guard's subject set against a
   boundary commit exactly as `NamedModelInReportsTests` does with `TIER_RULE_COMMIT`. Do not add that
   report as a named exception — `CLAUDE.md` records that a listed waiver is one of the four ways this
   family of guard goes inert.

Follow the pattern in: `NamedModelInReportsTests` in `tests/test_report_content_contract.py`.

#### Scope
- Files: `references/runtime-execution.md`, `impl-verify/SKILL.md`, `tests/test_report_content_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] A blocked report can name the missing coordinate in `## Verification moment`, and the contract says so in both places
- [ ] A blocked report emitted after the boundary commit that omits the field is refused by the guard
- [ ] The pre-boundary committed blocked report still passes, with the exclusion derived from ancestry rather than from a path list
- [ ] `python3 tools/skill_payload_budget.py` exits 0 after the `impl-verify/SKILL.md` edit
- [ ] A revert probe proves the new requirement non-inert; its reddened set is recorded
- [ ] The full documented gate block passes

#### Edge cases
- The existing committed blocked report validates unchanged, because the requirement applies only from
  the boundary commit forward.
- A post-boundary blocked report naming a coordinate outside the contract's own key set is refused,
  so the field cannot become free-text prose.
- A blank value is refused, so the field cannot be satisfied by its own presence.
- `impl-verify/SKILL.md` gains bytes here as well as in IMPL-1; the two must be budgeted together.

#### Test scenarios
- **Unit:** a synthetic post-boundary blocked report without the field is refused and the error names
  the field; the same report with a valid coordinate passes.
- **Unit:** the committed `-0814` report continues to validate, and moving the boundary commit forward
  makes it fail — proving the exclusion is ancestry-derived, not a hardcoded pass.
- **Integration:** `tests.test_report_content_contract` is green with the report corpus staged.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-3: Document the runtime-neutral launch and writer record map

**Source:** `docs/audits/operator-findings-20260826-1305-admission-and-effort.md#OP-03`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — verification contract
**Wave:** 1
**Reasoning tier:** high

#### Context
The admission contract requires a launch receipt and a per-writer terminal record, and never says
where either lives. The route exists only in committed verification-report prose and in operator
memory, so every verifier re-derives it or blocks. Both locations were measured this session and they
differ per runtime.

#### Reading at guide time
- **Observable:** record-location tokens inside the direct protected-admission record section
- **Read how:** `sed -n '/^### Direct protected-admission record/,/^## Step/p' references/runtime-execution.md | grep -cEi 'rollout|agent-<|\.jsonl'`
- **Value at emission:** 0

#### What to do
1. Add one short **dated** table inside `### Direct protected-admission record` giving, per runtime,
   where the launch receipt and the writer terminal record live and which fields carry the contract's
   values. Measured today: Claude Code —
   `~/.claude/projects/<slug>/subagents/workflows/<runId>/agent-<id>.jsonl` (`message.model`,
   assistant-record `effort`, `agentId`, first-record `timestamp`), main session
   `~/.claude/projects/<slug>/<sessionId>.jsonl`. Codex —
   `$CODEX_HOME/sessions/<YYYY>/<MM>/<DD>/rollout-*-<threadId>.jsonl` (`session_meta.id`,
   `turn_context.model`, `turn_context.effort`, terminal `event_msg`/`task_complete`, with
   `turn_aborted` marking a writer that did not complete).
2. Date it and give it the same staleness rule the advisory calibration carries: the runtime's own
   records win, and the table is revisited when a harness changes.
3. Pin it with an assertion in `tests/test_runtime_execution_contract.py` that both runtimes are named
   with a record location, and that **no vendor-model slug appears** in the new text — the existing
   sweep confines vendor names to the dated advisory table, and `tests/contract_support.py` puts
   `luna` in `VENDOR_MODEL_NAMES`.

#### Scope
- Files: `references/runtime-execution.md`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] Both runtimes are named with their launch-receipt and writer-terminal record locations
- [ ] The table carries a measurement date and a staleness rule
- [ ] No vendor-model slug appears in the new text, and the existing vendor sweep still passes
- [ ] A test fails if either runtime's row is removed
- [ ] The binding per-invocation context-budget family is re-measured after the edit and still fits
- [ ] The full documented gate block passes

#### Edge cases
- Deleting either runtime row reddens the new assertion, so the map cannot silently lose a runtime.
- Writing a model slug into the new table reddens the existing vendor sweep, so the map cannot become
  a second calibration table.
- The file grows; the binding family headroom was 13,888 B for `review` at guide time, and the report
  records the re-measured value rather than assuming it still fits.

#### Test scenarios
- **Unit:** removing the Codex row fails the new assertion naming Codex; restoring it passes.
- **Unit:** inserting `gpt-5.6-luna` into the new section reddens the vendor sweep.
- **Integration:** `tests.test_runtime_execution_contract` green, and the live context-budget
  re-measure command from `CLAUDE.md` reports a non-negative headroom.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-4: Raise the economy row's Codex effort to Luna's strongest

**Source:** `docs/audits/operator-findings-20260826-1305-admission-and-effort.md#OP-04`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — verification contract
**Wave:** 1
**Reasoning tier:** high

#### Context
The advisory calibration's `economy` row, GPT column, reads "Luna at `xhigh`/`medium`", so an
`economy` card runs Luna below the `max` the runtime accepts. The operator has decided `economy` Luna
should run at `max`.

**This reverses a deliberate prior decision, and the card says so.**
`docs/audits/operator-findings-20260803-1055.md#OP-02` is the cycle that created the `economy` tier
and specified that exact cell on researched cost/benefit grounds. This is an operator instruction, not
a defect repair. After it, `economy` and `standard` resolve identically on the Codex route; whether
`economy` should then survive there is an open question the operator has not answered, and this card
must not answer it.

#### Reading at guide time
- **Observable:** effort tokens below `max` in the advisory calibration's `economy` row, GPT column
- **Read how:** `python3 -c "import pathlib;t=pathlib.Path('references/runtime-execution.md').read_text();row=[l for l in t.splitlines() if l.startswith('| \`economy\`')][0];cell=row.split('|')[3];print(sum(cell.count(k) for k in ('\`low\`','\`medium\`','\`high\`','\`xhigh\`')))"`
- **Value at emission:** 2

#### What to do
1. Change only the GPT column of the `economy` row so Luna resolves at its strongest accepted effort.
   Prefer the same runtime-neutral phrasing the `standard` row already uses over writing a literal
   effort token, so live enumeration keeps winning and the cell cannot go stale.
2. Leave the `standard` row untouched. It already reads "Luna at its strongest accepted effort" and
   `tests/test_runtime_execution_contract.py:3462-3470` pins it.
3. Leave the Claude column of the `economy` row untouched — Haiku 4.5 takes no `effort` parameter and
   sending one errors.
4. Record in the implementation report that this reverses `operator-findings-20260803-1055.md#OP-02`'s
   researched choice, and that `economy` and `standard` now coincide on the Codex route.

#### Scope
- Files: `references/runtime-execution.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The `economy` row's GPT column no longer resolves Luna below its strongest accepted effort
- [ ] The `standard` row is byte-unchanged and `tests/test_runtime_execution_contract.py:3462-3470` passes
- [ ] The `economy` row's Claude column is byte-unchanged
- [ ] The implementation report names the prior decision this reverses and the tier collapse it causes
- [ ] The full documented gate block passes

#### Edge cases
- The `standard` row assertion passes unchanged, so the edit is provably confined to the economy row.
- The Claude economy cell still records that Haiku takes no `effort` parameter, so a reader cannot
  infer that every economy model now accepts one.
- A literal effort token in the new cell would go stale the moment the vendor changes Luna's ceiling;
  runtime-neutral phrasing does not.

#### Test scenarios
- **Unit:** the `standard`-row binding assertion passes before and after; a deliberate edit to the
  standard row reddens it, proving the assertion is live and the economy edit did not touch it.
- **Integration:** `tests.test_runtime_execution_contract` green.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-5: State the no-intervening-commit rule for admission

**Source:** `docs/audits/operator-findings-20260826-1305-admission-and-effort.md#OP-05`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — verification contract
**Wave:** 1
**Reasoning tier:** high

#### Context
`references/runtime-execution.md:155-158` requires every `admitted_writer_rows[].final_head` to equal
the receipt `expected_base` and the verifier's admitted HEAD. The operational consequence — that no
commit may land between the last writer's terminal event and admission — is nowhere stated, so it is
discovered by violating it. Measured this session: a verification report's own commit moved HEAD past
the writer head, and the round needed a repair whose code changed nothing.

#### Reading at guide time
- **Observable:** sentences in the admission section constraining commits between the last writer and admission
- **Read how:** `sed -n '/^## Protected independent admission/,/^## Step/p' references/runtime-execution.md | grep -ci 'intervening|between the last writer|no commit'`
- **Value at emission:** 0

#### What to do
1. State the rule in the admission section of `references/runtime-execution.md`: after the writer
   barrier and before admission, no commit may land, because any commit becomes the admitted HEAD and
   no writer row can then satisfy the equality. Name the recovery — a fresh implementation report from
   a writer restores an implementation writer as the terminal producer of the head.
2. Add an assertion in `tests/test_runtime_execution_contract.py` that the admission section carries
   the rule, in the same shape the suite's other section assertions use.

#### Scope
- Files: `references/runtime-execution.md`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] The admission section states that no commit may land between the writer barrier and admission
- [ ] It names the recovery when one has landed
- [ ] A test fails if the rule is removed, and a revert probe records the reddened set
- [ ] The full documented gate block passes

#### Edge cases
- Removing the sentence reddens the new assertion, so the rule cannot be dropped silently.
- The rule constrains commits, not reads: a verifier may still run gates that write nothing.
- The stated recovery is a fresh implementation report from a writer, not an edit of a committed one.

#### Test scenarios
- **Unit:** deleting the rule sentence reddens exactly the new assertion; restoring it passes.
- **Integration:** `tests.test_runtime_execution_contract` green.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-6: Guard the gate block's Node-22 precondition line

**Source:** `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251-verify-report-20260826-1231.md#IV-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** B — gate-block guard
**Wave:** 1
**Reasoning tier:** standard

#### Context
The v15 round added `# Node 22 must be on PATH: this suite shells out to node and refuses any other
major.` to the documented gate block. Its three sibling comment lines each have a named module
constant, a presence assertion inside `assert_documented_gate_contract`, and a removal row in
`test_documented_gate_contract_reddens_provenance_and_runtime_regressions`. The new line has none of
the three.

`test_every_documented_gate_block_copy_is_identical` only requires the three copies to **agree**, so
deleting the line from all three keeps every gate green and silently restores `CR-03`. Measured by the
verifier: deleting it from `CLAUDE.md` alone reddens one test; deleting it from all three reddens
nothing.

#### Reading at guide time
- **Observable:** guards on the runner Node-22 line in the version-consistency suite
- **Read how:** `grep -c 'refuses any other major' tests/test_version_consistency.py`
- **Value at emission:** 0

#### What to do
1. Add a module-level constant holding the exact line, beside the existing sibling constants.
2. Assert its presence in `assert_documented_gate_contract`, alongside `CONCURRENT_RUNNER_DISCLOSURE`.
3. Add a removal row to the mutation tuple in
   `test_documented_gate_contract_reddens_provenance_and_runtime_regressions`, so deleting the line
   from every copy reddens a test.

Follow the pattern in: the three sibling comment lines already treated that way in the same file. No
production change is required.

#### Scope
- Files: `tests/test_version_consistency.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] A module constant holds the exact Node-22 line
- [ ] `assert_documented_gate_contract` asserts its presence
- [ ] The mutation tuple carries a removal row for it
- [ ] Deleting the line from **all three** copies now reddens at least one test — measured, not assumed
- [ ] `tests.test_version_consistency` is green with the line present
- [ ] The full documented gate block passes

#### Edge cases
- Deleting the line from all three copies reddens a test, which is the defect this card closes and the
  one measurement that proves it closed.
- Deleting it from one copy still reddens the byte-identity test, so the existing guard is not weakened.
- The constant holds the exact line, so a reworded line reddens rather than passing by substring luck.

#### Test scenarios
- **Unit:** with the line removed from all three copies, the suite fails and names the missing
  precondition; with it present, green.
- **Integration:** `tests.test_version_consistency` green, and the byte-identity assertion still fails
  on a single-copy deletion.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| Boundary-commit-derived subject set for a blocked-report field | IMPL-2 | `tests/test_report_content_contract.py` | IMPL-2 |
| Dated runtime record map for admission evidence | IMPL-3 | `references/runtime-execution.md` | IMPL-3 |

Neither is consumed by another card here, so no card ordering follows from them.

---

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`. The
active launch call carries per-agent model and reasoning-effort selectors, so tier and start profile
stay per-agent and create no tier-only wave boundary. Composition is by file ownership first:
`IMPL-1`..`IMPL-5` all write `references/runtime-execution.md` or `impl-verify/SKILL.md` — two files
shared across five cards — so they are one workstream and one agent, ordered internally. `IMPL-6`
owns a disjoint test module and runs beside them.

All waves sit inside this guide's initial `/start-impl` attempt; no wave alone consumes or increments
`delivery_round`. That attempt's fresh independent verify completes one round. No agent line carries a
tier range or a mixed start profile.

**Byte budget is a cross-card constraint inside Workstream A.** `IMPL-1` and `IMPL-2` both add text to
`impl-verify/SKILL.md`, which has 9 B of headroom. The agent budgets both edits together and takes one
trim large enough for the pair, rather than trimming twice.

**Launch note.** An isolated agent worktree is cut from `origin/main`, not local `HEAD`, and this
guide is committed locally and unpushed, so an agent will find its base stale by construction. Give
each agent the authorised recovery verbatim: a **clean** tree whose `HEAD` is an **ancestor** of the
expected base runs `git merge --ff-only <expected base>`, reports the new `HEAD`, and **proceeds**;
only a **divergent or dirty** tree stops. Tell them the mismatch is expected.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: verification contract** — IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-5 — files: `references/runtime-execution.md`, `impl-verify/SKILL.md`, `tests/test_runtime_execution_contract.py`, `tests/test_report_content_contract.py` — complexity: L — reasoning: high
- **Agent 2 — Workstream B: gate-block guard** — IMPL-6 — files: `tests/test_version_consistency.py` — complexity: S — reasoning: standard

Every wave is single-tier per agent, so no mixed-bundle line is owed.

### Guide execution wave 2 (sequential) — Integration
- Verify all changes together and resolve conflicts.
- **Run both language gate blocks, not one.** The Python and Node suites read each other's files.
- Select Node 22 on `PATH` first (`/usr/local/opt/node@22/bin` on this host); the Python suite refuses
  any other major.
- Run the block as `CLAUDE.md` currently spells it, not from memory, and read each gate's own exit
  code — not a neighbouring command's, and not a variable captured through a pipe.
- Re-run the live context-budget derivation for every mandatory-path file the round edited.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies |
|-------|--------|-------|------------|-----------|---------------|--------------|
| 1     | 2 | IMPL-1..IMPL-6 | L | high (Agent 1), standard (Agent 2) | default | none |
| 2     | 1 sequential | integration | M | high | default | wave 1 |

## Handoff
- Source: `docs/audits/operator-findings-20260826-1305-admission-and-effort.md`
- Scope: `docs/audits/operator-findings-20260826-1305-admission-and-effort.md#OP-01`, `docs/audits/operator-findings-20260826-1305-admission-and-effort.md#OP-02`, `docs/audits/operator-findings-20260826-1305-admission-and-effort.md#OP-03`, `docs/audits/operator-findings-20260826-1305-admission-and-effort.md#OP-04`, `docs/audits/operator-findings-20260826-1305-admission-and-effort.md#OP-05`, `docs/impl-guides/code-review-report-v15-impl-guide-20260825-2251-verify-report-20260826-1231.md#IV-01`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/operator-findings-20260826-1305-admission-and-effort-impl-guide-20260826-1316.md`
