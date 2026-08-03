# Implementation Guide — closing the four findings of the 1721 verification

**Source report:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-verify-report-20260803-1721.md` (IV-01..IV-04)

**Also cited:** `docs/audits/code-review-report-v10.md` (CR-33, reopened by the `partial` outcome on IMPL-6)

**Generated:** 2026-08-03 17:40
**Severity filter:** `low` — every finding triaged, none excluded by severity.
**Toolkit version:** 5.7.0
**Base commit:** `4a32a0b`

## Scope of this guide

`python3 references/finding_guard.py open --root .` at `4a32a0b` returns **12 open refs**:

| Ref | State | This guide |
|---|---|---|
| `docs/audits/code-review-report-v10.md#CR-33` | verification open | **card** (IMPL-1) |
| `…-1721.md#IV-01` | unplanned | **card** (IMPL-1) |
| `…-1721.md#IV-02` | unplanned | **card** (IMPL-2) |
| `…-1721.md#IV-03` | unplanned | **card** (IMPL-3) |
| `…-1721.md#IV-04` | unplanned | **stays open** — operator instruction, not a card (reasoning below) |
| `docs/audits/operator-findings-20260803-1724.md#OP-01` | unplanned | **out of scope** — its own guide run |
| `operator-findings-20260803-1435.md#OP-01`, `#OP-02` | not verified | closed by the IV-04 verification runs |
| `operator-findings-20260803-1440.md#OP-01`, `#OP-02` | not verified | closed by the IV-04 verification runs |
| `operator-findings-20260803-1448.md#OP-01` | not verified | closed by the IV-04 verification runs |
| `operator-findings-20260803-1454.md#OP-01` | not verified | closed by the IV-04 verification runs |

Three cards, two files each, one round. The round is deliberately small.

**IMPL-1 cites two refs on purpose.** The `partial` outcome on `IMPL-6` reopened
`docs/audits/code-review-report-v10.md#CR-33` — the derivation lists it as `verification open`, not
closed. `IV-01` is the *measurement* of why the guard is vacuous; `CR-33` is the *original* finding
the guard was supposed to protect. A card citing only `IV-01` would close the measurement and leave
`CR-33` open forever, because a later verification can only close what a card claims. Both refs are
in Handoff Scope.

**Identifier collisions matter here.** `IV-01` exists in three different verification reports and
`OP-01` in six different operator reports. Every `**Source:**` line and the Handoff Scope carry the
full `path#ID`.

**Two follow-ups from the source report need no card.** Both "Suggested CLAUDE.md Updates" in
`…-1721.md` are already applied at `4a32a0b`: the anchored-fixture gotcha is at `CLAUDE.md:203-209`
and the `vault-review` 21 B note at `CLAUDE.md:136-137`. Do not redo them.

---

## Triage

Every finding above the filter was judged on its own; none was swept.

| Finding | Verdict | Reasoning |
|---|---|---|
| IV-01 vacuous guard (⚠️ med.) | **card** (IMPL-1) | The only finding of real weight in the round. The production behaviour is correct and verified; what is missing is the guard that keeps it correct. This is the third recorded instance of the class `CLAUDE.md` already names, and the previous card's own DoD bullet said "reverting reddens the new test" — it was checked off without being executed. The fix is the fixture and the probe, not the behaviour. |
| IV-02 silent skip (💡 low) | **card** (IMPL-2) | A gate that exits 0 while wedged is the exact failure mode the same file's `--root` validation exists to prevent. The documented gate command passes `--base HEAD` and does fail correctly, which is why it is low — but "the documented invocation happens to avoid it" is not a guard. |
| IV-03 test under-assertion (💡 low) | **card** (IMPL-3) | The error message's whole value is that it names the timed-out subcommand; nothing asserts that it does. Cheap to close, and IMPL-2 needs a CLI-level harness anyway. |
| IV-04 unverified scope (💡 low) | **no card — recorded operator instruction; stays open** | Reasoning below. Not a rejection: the work must happen, just not by this guide's executor. |

### Why IV-04 does not become a card

IV-04 asks for three `/impl-verify` runs on `…-1441.md`, `…-1449.md` and `…-1455.md`. Three
independent reasons say a card is the wrong container, and each one is decisive on its own:

1. **A card would make one skill invoke another.** Cards are executed by `/start-impl`. A card
   reading "run `/impl-verify` on three guides" makes `start-impl` call `impl-verify` — precisely
   what this repository's own rule forbids: *review → plan → implementation → verification is
   user-driven; skills do not auto-invoke one another*.
2. **Independence is the deliverable, and a card destroys it.** `impl-verify`'s value comes entirely
   from a fresh session carrying no implementation context. An agent spawned inside a `start-impl`
   round carries that round's context by construction, so its verdict would not be independent.
3. **The DoD would be self-satisfying.** The only DoD a card could carry is "three verification
   reports exist" — which the executing agent satisfies by writing them itself. IV-04's subject is
   that `IMPL-33` shipped the lifecycle's first closure outside an independent `verified` outcome
   and is currently **self-attested**. A card would reproduce that defect one level down, in the
   artifact meant to cure it.

**Consequence, stated rather than hidden.** With no card bound to it, `…-1721.md#IV-04` stays
`unplanned` in the derived graph and `finding_guard.py open` will keep listing it. That is the
intended behaviour, not an oversight: the graph should keep asking until an independent verification
exists. It is also *not* closed by a `## Finding decisions` row — a decision row records a finding
the operator decided **against**, and nobody has decided against this one.

**Operator instruction (run outside this guide, one fresh session each, in this order):**

```bash
/impl-verify docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455.md
```

```bash
/impl-verify docs/impl-guides/code-review-report-v10-impl-guide-20260803-1449.md
```

```bash
/impl-verify docs/impl-guides/code-review-report-v10-impl-guide-20260803-1441.md
```

`…-1455.md` goes first: `IMPL-33` introduced the closure mechanism and `IMPL-35` used it the same
day to close five findings — the proof of the mechanism should land ahead of the evidence that
depends on it. All three guides share one implementation report,
`…-1430-impl-report-20260803-1531.md`; each run should read that report for its own cards only.
These three runs are what closes the six `not verified` refs in the scope table above.

---

## Workstream A — Frontmatter-boundary guard

### IMPL-1: Make the frontmatter-boundary fixture actually exercise the rule

**Source:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-verify-report-20260803-1721.md#IV-01`
**Source:** `docs/audits/code-review-report-v10.md#CR-33`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — Frontmatter-boundary guard
**Reasoning tier:** standard

#### Context

`IMPL-6` shipped the correct production change: `doctor.sh:190` and `doctor.sh:210` now read
`frontmatter_block "$note" | grep -Eq "$pattern"`, so a required field is validated inside the
frontmatter block only. That behaviour is verified and **must not be touched by this card.**

What failed is the guard. The required pattern is anchored — `^outcome: (done|partial|abandoned)$`
at `doctor.sh:132`. The fixture's body line is a Markdown list item:

```text
tests/fixtures/brain-memory/contract3-vault/AI/Sessions/2026-07-25-1600-claude-field-in-body.md:32
- outcome: done — to nie powinno spowodować PASSu w walidacji
```

That line matches **neither** the pre-fix whole-file grep nor the post-fix frontmatter-scoped one,
because of the leading `- ` and the trailing prose. The note therefore fails for the trivial reason
that `outcome:` is genuinely absent from its frontmatter — in both worlds. Measured in the
verification: restoring `grep -Eq "$pattern" "$note"` at both call sites left the suite at
`Ran 202 tests … OK`.

The failed DoD bullet already existed and read "Reverting the change reddens the new negative test".
It was checked off without being executed. This card is the same bullet with the measurement made
mandatory.

#### What to do

1. Rewrite line 32 of the fixture so the body line **actually matches** the anchored pattern: a
   column-0 `outcome: done`, with nothing before it and nothing after it on that line. Move the
   Polish explanation to its own line so the fixture still explains itself.
2. Keep the note's frontmatter free of `outcome:` — that asymmetry is the whole fixture.
3. **Check the fixture against the pattern before running any test.** Two measurements, both
   recorded: `grep -Eq '^outcome: (done|partial|abandoned)$'` over the whole note must now
   **succeed**, and `frontmatter_block` on the same note must emit **no** `outcome:` line. Skipping
   this step is exactly how the vacuous guard shipped.
4. Pin the positive direction by name. Today it is only inherited from
   `test_valid_post_cutover_v3_note_passes`, which asserts "this valid note passes" generally.
   Prefer an explicit test against the existing `2026-07-25-1000-claude-poprawna-v3.md`, which
   already carries `outcome: done` in frontmatter: assert both that its frontmatter carries the
   field and that it draws no linter output. A new fixture note is allowed if you can say why the
   existing one is insufficient — it must be post-cutover (`2026-07-24-1720`) or it is never
   validated at all, and it must not disturb the failing-set assertion.
5. Run the revert probe and record its exact result (see DoD).

Follow the test style already in `tests/test_brain_memory_contract.py` — `assert_failed_with` and
`assert_unmentioned` are the two idioms in use.

#### Scope

- Files: `tests/fixtures/brain-memory/contract3-vault/AI/Sessions/2026-07-25-1600-claude-field-in-body.md`,
  `tests/test_brain_memory_contract.py`
- New files: one sibling fixture note, only if step 4's alternative is justified
- Dependencies: none

#### Definition of Done

- [ ] `grep -Eq '^outcome: (done|partial|abandoned)$'` over the whole fixture note **succeeds**, and
      `frontmatter_block` on that note emits no `outcome:` line — both measured and recorded in the
      implementation report
- [ ] **Revert probe, executed and recorded.** Restoring `grep -Eq "$pattern" "$note"` at
      `doctor.sh:190` and `doctor.sh:210` reddens
      `test_required_field_in_body_but_not_frontmatter_fails`. Record the **exact set** of reddened
      tests and the failure count — a claim without the recorded set does not satisfy this bullet
- [ ] Every test reddened by that probe is traceable to this fixture, and none sits outside
      `tests/test_brain_memory_contract.py`
- [ ] The positive-direction test is falsifiable: name one concrete mutation of `frontmatter_block`
      that reddens it, and run it
- [ ] `brain-memory/setup/doctor.sh` is byte-identical to `4a32a0b` at the end of the card
- [ ] Full Python suite green (202+ tests); ShellCheck clean; `ruff format --check .` and
      `ruff check .` green

#### Edge cases

- **Expect a two-test blast radius, and do not "fix" it.** Under the revert the note passes
  completely, so it also leaves the expected failing set in
  `test_contract3_vault_exits_non_zero_and_reads_the_manifest_version`. Both reddened tests are the
  same fixture's guard expressed twice — that is the guard working. Relaxing the set assertion to
  reach a count of one is the wrong move; if you measure something other than these two, say so.
- The rewritten body line sits below the closing `---`, so it can never satisfy the
  frontmatter-scoped grep. Confirm that rather than assume it.
- Keep the Polish prose in the fixture; the repository-language rule covers instructions and
  repository-facing artifacts, and this note is fixture data whose Polish is the point.

#### Test scenarios

- **Unit:** `test_required_field_in_body_but_not_frontmatter_fails` still reports a `FAIL` for
  `2026-07-25-1600` containing `brak lub niepoprawne pole`; the new positive test asserts the
  frontmatter-carrying note draws no linter output.
- **Integration:** the revert probe over the full Python suite, restored afterwards.

#### Dependencies

- Blocked by: none
- Blocks: nothing

---

## Workstream B — Git-timeout visibility

### IMPL-2: A wedged git must fail a bare `check`, not warn and pass

**Source:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-verify-report-20260803-1721.md#IV-02`
**Severity/Priority:** 💡 low
**Workstream:** B — Git-timeout visibility
**Reasoning tier:** standard

#### Context

`_git` (`references/finding_guard.py:567-582`) returns a `str` on `TimeoutExpired` so the error can
travel through the normal channel. `_default_base` (`:585-598`) collapses that string into `None`,
which is the same value it returns for "not a Git work tree". `main` (`:867-874`) then prints
`warning: no Git HEAD to compare with; the immutability and Handoff guards were skipped` and exits
**0**. Probed in the verification: `check` with every git call wedged printed
`ok (1 findings, 0 cards, 1 open)` and exited 0.

The `--root` validation twelve lines above (`:857-863`) exists for exactly this reason — a broken
gate must not read as a clean one.

#### What to do

1. Make `_default_base` distinguish a timeout from an absent work tree, and route the timeout to
   `main` as an error. Keep the warning path reserved for the case it was written for: genuinely no
   HEAD (no work tree, or a work tree before its first commit).
2. `main` prints `ERROR: git rev-parse timed out (60s)` to stderr and returns 1.
3. Add the in-process CLI harness the assertions need: drive `main()` under a patched
   `subprocess.run`, capturing stderr and the returned int. **`run_guard` will not work here** — it
   launches `finding_guard.py` as a subprocess (`tests/test_finding_guard.py:500-512`), so a
   `patch.object(GUARD.subprocess, "run", …)` in the test process never reaches it. Patch `sys.argv`
   and call `GUARD.main()` instead. IMPL-3 extends the same harness.

Follow the pattern in `_changed_paths` (`:625-660`), which already returns `(value, errors)` and
routes a `_git` timeout string into the error list.

#### Scope

- Files: `references/finding_guard.py`, `tests/test_finding_guard.py`, `CLAUDE.md`
- Dependencies: none

#### Definition of Done

- [ ] A bare `check` with `rev-parse` wedged prints an error naming the timed-out subcommand and
      exits **1**, asserted through the CLI harness
- [ ] A genuinely non-Git root still prints the existing warning and exits 0, covered by a test —
      the warn path is preserved, not replaced
- [ ] Branch coverage of `references/finding_guard.py` stays at or above the 82 floor (84 today; a
      new uncovered branch eats the margin)
- [ ] `python3 -m mypy` green under `strict = true` with no new `ignore` — whatever return shape you
      pick must be strict-clean
- [ ] Full Python suite green; `ruff format --check .` and `ruff check .` green
- [ ] `CLAUDE.md`'s `check --base` gotcha (line 178-181) names the third case: a timeout is an error,
      not "no HEAD"

#### Edge cases

- The second `_git` call in `_default_base` (`rev-parse --verify --quiet HEAD`) can time out too;
  both call sites need the same treatment.
- A non-zero `returncode` from a real git is still "no HEAD", not an error — do not fold the two.

#### Test scenarios

- **Unit:** `_default_base` under a patched `subprocess.run` that raises `TimeoutExpired` for
  `rev-parse`, and separately under a real non-Git temp dir.
- **Integration:** the CLI harness — bare `check`, git wedged, assert exit 1 and the error text
  naming `rev-parse`.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-3

---

### IMPL-3: Assert the timeout message's subcommand and its exit code

**Source:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-verify-report-20260803-1721.md#IV-03`
**Severity/Priority:** 💡 low
**Workstream:** B — Git-timeout visibility
**Reasoning tier:** standard

#### Context

`test_handles_git_subprocess_timeout` (`tests/test_finding_guard.py:1548-1575`) asserts only
`any("timed out" in error …)` against `guard_changes`. `IMPL-2`'s original Test-scenarios line asked
for "message and exit code" and its DoD named the subcommand; neither is asserted. The message could
drop the subcommand name — which is the entire reason the timeout is routed through the error
channel rather than raised — and the test would stay green.

The source finding's recommendation names `run_guard(root, "check", "--base", "HEAD")` "under the
patch". That shape does not work, for the reason given in IMPL-2 step 3. Use the in-process harness
IMPL-2 introduces; if you land on something cleaner, record it as a deviation with the measurement
that made you choose it.

#### What to do

1. Assert the exact substring `git diff timed out`, not the bare `timed out`.
2. Drive the `--base HEAD` shape through the same in-process harness and assert exit code 1.
3. Let one harness cover both invocation shapes — bare `check` with `rev-parse` wedged (IMPL-2) and
   `check --base HEAD` with `diff` wedged (this card).

#### Scope

- Files: `tests/test_finding_guard.py`
- Dependencies: none

#### Definition of Done

- [ ] The assertion names the subcommand: changing `_git`'s message to a subcommand-less string
      reddens this test. **Probe it and record the result** — a message mutation that leaves the
      suite green means the assertion is still vacuous
- [ ] Exit code 1 is asserted at the CLI level for both invocation shapes
- [ ] `run_guard`'s subprocess shape is left alone, or the change is recorded as a deviation with
      its reason
- [ ] Full Python suite green; branch coverage floors held; ruff and mypy green

#### Edge cases

- The patch must let non-git `subprocess.run` calls through — the existing `slow_git` closure
  already does this and is the right starting point.
- Running `main()` in-process mutates `sys.argv`; restore it, and do not let one test's patched
  module state leak into another (`tests/support.py` documents why each suite loads its own guard
  module).

#### Test scenarios

- **Unit:** `guard_changes` with `diff` wedged → an error containing `git diff timed out`.
- **Integration:** the CLI harness — `check --base HEAD`, `diff` wedged, assert exit 1 and the
  message.

#### Dependencies

- Blocked by: IMPL-2 (shares the harness and the error path)
- Blocks: nothing

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| In-process CLI harness — drives `main()` under a patched `subprocess.run` so exit codes enter the test contract | IMPL-2 | `tests/test_finding_guard.py` | IMPL-2, IMPL-3 |

This is the first test in the suite that runs the guard's `main()` in-process; every existing CLI
test shells out through `run_guard`. Both shapes stay — `run_guard` remains the right tool wherever
a real subprocess is what is being tested.

---

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`.
Rounds are composed by tier — one tier per round — then split by file ownership inside each round.
Each agent below owns exactly the files listed for it; no path is owned by two agents, and no agent
line carries a tier range.

Every card is `standard`, so there is one implementation round with two parallel agents.
`IMPL-1` is `standard` rather than `economy` on merit: its predecessor `IMPL-6` ran at `economy`
with a DoD bullet identical in substance to this card's revert probe, and the bullet was satisfied
by assertion instead of by measurement. The judgment this card needs — reading a two-test blast
radius as the guard working rather than as a test to relax — is the thing `economy` is defined not
to carry. `IMPL-3` is `standard` rather than `economy` because it is written against the error path
`IMPL-2` creates and shares its harness; it is not independently mechanical. No mixed bundle exists,
so no uplift is paid and no round-boundary cost is incurred.

### Round 1 — `standard` (parallel)

- **Agent 1 — Workstream A: Frontmatter-boundary guard** — IMPL-1 — files:
  `tests/fixtures/brain-memory/contract3-vault/AI/Sessions/*`, `tests/test_brain_memory_contract.py`
  — complexity: S — reasoning: standard
- **Agent 2 — Workstream B: Git-timeout visibility** — IMPL-2, IMPL-3 (in that order) — files:
  `references/finding_guard.py`, `tests/test_finding_guard.py`, `CLAUDE.md` — complexity: S —
  reasoning: standard

The two file sets are disjoint. Agent 1 must read `brain-memory/setup/doctor.sh` and temporarily
revert it for the probe, but ends the card with that file byte-identical to `4a32a0b`; no other
agent touches it.

### Round 2 (sequential) — Integration

- Full gate block from `CLAUDE.md`, nothing skipped: Python suite with branch coverage, both floors,
  `finding_guard.py check --root . --base HEAD`, payload budget, ruff format/check, mypy,
  ShellCheck, and the Node gates.
- Confirm `doctor.sh` is unchanged against `4a32a0b`.
- Commit the round.

| Round | Agents | Cards | Complexity | Reasoning | Dependencies |
|-------|--------|-------|------------|-----------|--------------|
| 1 | 2 | IMPL-1, IMPL-2, IMPL-3 | S | standard | none |
| 2 | 1 sequential | integration | S | standard | Round 1 |

## Handoff
- Source: `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-verify-report-20260803-1721.md`
- Scope: `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-verify-report-20260803-1721.md#IV-01`, `docs/audits/code-review-report-v10.md#CR-33`, `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-verify-report-20260803-1721.md#IV-02`, `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-verify-report-20260803-1721.md#IV-03`
- State: `planned`
- Evidence: `uncommitted; base 4a32a0b; open refs re-derived with finding_guard.py open --root . (12 open)`
- Next: `/start-impl docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-verify-report-20260803-1721-impl-guide-20260803-1740.md`
