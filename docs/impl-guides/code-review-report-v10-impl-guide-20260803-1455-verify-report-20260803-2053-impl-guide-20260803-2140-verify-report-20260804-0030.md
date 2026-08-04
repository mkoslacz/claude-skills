# Implementation Verification Report — the decision-row closure path, and two refs that outlived their work

## Verification moment
- **Date:** 2026-08-04 00:30:00
- **Branch:** `main`
- **Commit:** `57b231f` — chore: bump version to 5.9.0 [post-impl] (implementation commit `ab66266`, base `d68dbf6`)
- **Impl guide:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053-impl-guide-20260803-2140.md`
- **Implementation report:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053-impl-guide-20260803-2140-impl-report-20260803-2345.md`
- **Source reports:** `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053.md` (IV-01, IV-02); also cited by the guide: `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430-verify-report-20260803-1721.md` (IV-04), `docs/impl-guides/operator-findings-20260803-1724-impl-guide-20260803-1741-verify-report-20260803-2026.md` (IV-01)
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 5.9.0
- **Reasoning tier applied:** this verification ran at tier `high`, resolved to model **Opus 5** at
  effort **`xhigh`** — the first-listed combination in `references/runtime-execution.md`'s advisory
  calibration for `high`, so no named escalation reason is owed. The effort is **per-agent**,
  carried by the `Workflow` launch call, not inherited from the orchestrating session. The
  implementing tier, **read from the implementation report** rather than assumed: Guide B round 1
  (IMPL-1) `high` / Opus 5 / `xhigh` / per-agent; round 2 (IMPL-2) `standard` / Sonnet 5 / `xhigh` /
  per-agent; round 3 (IMPL-3) `standard` / Sonnet 5 / `xhigh` / per-agent; **IMPL-4 carries no row**
  — the report states it was executed directly by the orchestrating session at **Opus 5 / effort
  `max`**, an operator-stated live value, and records the absent `B R4` agent as a deviation. The
  floor rule (`references/runtime-execution.md`: a verification resolves at a tier at least as
  strong as the tier the card was implemented at, never `economy`) is satisfied — `high` ≥ `high`
  ≥ `standard`. One observation, not a defect: IMPL-4's executing pair (Opus 5 / `max`) is not a
  row in the advisory table, while the report's Summary says "no card resolved off-table"; the pair
  is disclosed two sentences earlier, so nothing is concealed, and `max` is stronger than the
  table's `xhigh`, so it is not a degradation either.
- **Session identity:** this verification ran as a **role-separated agent in a shared working
  directory** — the repository's sanctioned variant of "one fresh session each", not a separate
  session. Recorded as **attestation, not measurement**: no artifact can observe session identity.
  One hygiene note that *is* measurable and is recorded below under *Implementation cleanliness*:
  the scratchpad this agent was given is the same directory the implementing round used, and it
  still holds that round's measurement files. None of them was read as evidence; every figure in
  this report was re-derived from the repository.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 4 |
| ✅ Implemented | 3 (75%) |
| ⚠️ Partial | 1 (25%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 29 |
| DoD points met | 27 (93%) |
| Tests required | 5 |
| Tests existing | 5 (100%) |
| Tests passing | 247 / 247 |
| Branch coverage (changed files) | 93% (`references/finding_guard.py`, floor 82) |
| Mutation score (changed files) | N/A — no mutation tool configured |
| New findings (holistic audit) | 2 |

## Completion score: 87.5%

(3 × 1.0 + 1 × 0.5) / (4 − 0) × 100 = 87.5%.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053-impl-guide-20260803-2140.md#IMPL-1` | verified | `ab66266`; revert probe re-executed here: removing the path check reddens exactly `test_a_decision_section_outside_docs_audits_is_refused_by_path` + `test_a_refused_decision_section_leaves_its_finding_open` (blast radius 2, one per half); widening it to refuse everywhere reddens the `docs/audits/` control `test_a_decision_section_under_docs_audits_closes_its_finding` + 13 more, so the accepting half can fail too |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053-impl-guide-20260803-2140.md#IMPL-2` | verified | `ab66266`; all five shipped rows in `docs/audits/operator-decisions-20260803-1512.md` re-read by me against the rewritten rule and satisfied unedited (file absent from `git diff d68dbf6..HEAD`); deleting the carve-out sentence reddens exactly `test_confirmed_by_states_its_own_carve_out`; `+880 B` (10,024 → 10,904) inside `review`'s 2,801 B headroom, re-measured with `invocation_bytes()` |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053-impl-guide-20260803-2140.md#IMPL-3` | verified | `ab66266`; provenance gate re-derived independently — `git merge-base --is-ancestor cbe1808 HEAD` exits 0 and the three reports are `cbe1808`'s own added files; the closure differential against a pristine `git archive cbe1808` is **exactly** the six predicted refs (9/98 → 8/91, by `comm -23`); the live-tree non-reproduction (8 `missing source finding` errors, exit 1) reproduces too; card coverage `{IMPL-28..31}`, `{IMPL-32}`, `{IMPL-33..35}` = 8 cards, all `verified` |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053-impl-guide-20260803-2140.md#IMPL-4` | partial | `ab66266`; the gate block is green — I ran all nine commands myself — and the three `CLAUDE.md` facts, the byte delta, and the untouched `CHANGELOG.md`/`version.txt` all check out. The DoD's "Full gate block green; **Node block status stated**" is not discharged in this report: it never names the Node block, `npm`, `shellcheck`, `tools/skill_payload_budget.py`, or `design-prototype/` (grep count 0), and the pointer that would carry a reader to the shared record resolves to no section in that file — see IV-01, IV-02 |

Use exactly one row per guide card. Allowed outcomes: `verified`, `partial`, `failed`,
`not checked`, `blocked`. Detailed sections below explain the rows; they do not replace them.

No earlier committed verification covers any card in this guide — confirmed, not assumed:
`grep -rln "verify-report-20260803-2053-impl-guide-20260803-2140.md#IMPL-" docs/` returns only the
implementation report. The `partial` above is therefore a first outcome, not a downgrade of a
committed `verified`, so `references/review-lifecycle.md`'s downgrade rule does not bind here. IV-01
is emitted anyway, because the open work has to travel forward.

---

## Per-card verification

### IMPL-1 — Enforce the decision report's location instead of merely stating it ✅

**Status:** the refusal is real, two-sided, and fence-aware; every DoD bullet re-measured here.

**DoD checklist:**
- [x] A `## Finding decisions` section outside `docs/audits/` produces an error naming the path —
      `references/finding_guard.py:351-358`; measured message text matches the report's quotation
      byte for byte, and `check` exits 1 with the path on stderr
- [x] The identical table under `docs/audits/` still passes and still closes its finding —
      `test_a_decision_section_under_docs_audits_closes_its_finding`, and I proved this half can
      fail (see *Edge cases*)
- [x] A refused table leaves its finding **open** — asserted in
      `test_a_refused_decision_section_leaves_its_finding_open` (`analysis.decided == set()` and the
      ref still in `open_refs`), not assumed
- [x] The contract text no longer claims enforcement it does not have for this rule —
      `references/review-lifecycle.md:77-78` now reads "the checker refuses the section elsewhere"
- [x] `python3 references/finding_guard.py check --root . --base HEAD` passes on the live tree —
      `finding guard: ok (103 findings, 107 cards, 14 open)`; committed corpus unaffected. I
      re-measured the count of artifacts carrying the section myself: **exactly one**,
      `docs/audits/operator-decisions-20260803-1512.md`, already in the right place
      (`grep -rn '^## Finding decisions' docs/ references/` returns that file plus
      `references/review-lifecycle.md`, which discovery never scans)
- [x] Revert probe with its exact reddened set — reproduced independently, below
- [x] Branch coverage of `references/finding_guard.py` at 93% against the 82% floor
- [x] `mypy` green (3 source files), `ruff format --check .` (100 files) and `ruff check .` green,
      full suite 247/247

**Tests:** unit 4/4 exist and pass (accepted, refused, still-open, fenced example); integration —
`check --root . --base HEAD` on the live repository, plus `--base d68dbf6` and `--base cbe1808`,
all `ok`.

**Probes I executed myself, with the exact reddened set each time** (scratch copy of `HEAD` under
the session scratchpad; the repository was never modified; each probe restored before the next, and
the restored tree re-verified at 247/247 OK):

| Probe | What I changed | Reddened set (measured) | Verdict |
|---|---|---|---|
| A — the DoD's own probe | deleted the four-line path refusal from `_parse_decisions` | `test_a_decision_section_outside_docs_audits_is_refused_by_path`, `test_a_refused_decision_section_leaves_its_finding_open` | **blast radius 2 — one test per half**, exactly what the DoD demanded |
| B — can the accepting half fail? | widened the guard to `if DECISION_HEADING in lines:` so it refuses everywhere | `test_a_decision_section_under_docs_audits_closes_its_finding` + 13 further decision tests | **the control reddens** — the refusal is not a check that cannot be wrong |
| C — is the fenced fixture live? | passed raw (non fence-stripped) lines to `_parse_decisions` | `test_a_quoted_decision_section_outside_docs_audits_is_not_refused`, `test_a_quoted_decision_row_closes_nothing` | **the quoted fixture is a live case**, not merely shaped like one |

Probe A reproduces the implementation report's `PROBE-IMPL-1-EXEC` result exactly. Probes B and C
are mine; the round specified neither, and they are what turn "the refusal fires" into "the refusal
fires *only* where it should".

**Edge cases:**
- ✅ Fenced example does not fire the refusal — confirmed by **two independent mechanisms**, not
  one. First, `_parse_decisions` receives `_visible_lines(...)` (`references/finding_guard.py:523`),
  so a quoted heading is invisible to it; probe C shows the covering fixture `QUOTED_DECISION`
  really exercises this — it carries the heading *inside* a fence and reddens the moment
  fence-stripping is removed. Second, `references/review-lifecycle.md` — the file whose own quoted
  example the DoD names — is never scanned at all: `_discover` walks only `root/docs/audits` and
  `root/docs/impl-guides` (`references/finding_guard.py:558`). The contract file's *unfenced*
  heading at line 74 is therefore out of reach by construction, which is a stronger guarantee than
  fencing and is worth stating because it is not what the DoD bullet was pointing at.
- ✅ Exact-line matching — `DECISION_HEADING in lines` is list membership on whole lines, the same
  equality `_section` uses (`:137`), so `### Finding decisions` and a trailing-space variant are
  both non-matches in *both* the refusal and the parser. Consistent: neither registers a decision,
  so the finding stays open — the safe direction.
- ✅ No hardcoded absolute path — the prefix is tested against `artifact.path`, which
  `parse_artifact` sets to `path.relative_to(root).as_posix()` (`:512`), so a decision report in a
  vault or a sibling repository is judged against that root's own `docs/audits/`. The prefix
  carries its trailing slash, so a sibling `docs/audits-old/` would be refused rather than
  silently accepted.
- ✅ Text delta measured — see IMPL-2, which owns the same file's budget bullet.

**Architecture:** ✅ the refusal is four lines inside the existing `_parse_decisions`, in the same
error channel as every other lifecycle error, with the two literals hoisted to module constants
(`DECISION_HEADING`, `DECISION_ROOT`). No new mechanism, no warning tier, no state.

---

### IMPL-2 — `Confirmed by` stops claiming an enforcement it never had ✅

**Status:** the contract now describes what the checker does, and the shipped corpus passes the
rewritten rule without a byte of editing — which I established by reading the rows, not by trusting
the claim.

**DoD checklist:**
- [x] `Confirmed by` names the operator and points at the containing report for the conversation —
      `references/review-lifecycle.md:91-96`; the contract's own example row also dropped its
      `, session 2026-08-03` half
- [x] The carve-out sentence is present, in the same register `Revisit when` uses — "No checker
      reads this cell's content, so that rule is yours, like `Revisit when` below — it only
      enforces that the cell is filled."
- [x] The blanket enforcement claim is replaced by an accurate split naming both sides —
      `:108-112`: checker side = location, ref shape, five-cell and `rejected`-vocabulary presence,
      no-override-of-a-planned-card, plus the shared duplicate/dangling/Handoff rules; author side =
      `Confirmed by` content and `Revisit when` content
- [x] **All five shipped decision rows satisfy the rewritten rule without being edited** — I opened
      `docs/audits/operator-decisions-20260803-1512.md` and judged each row myself. All five
      (`CR-27`, `CR-30`, `CR-35`, `CR-41`, `CR-43`) carry `Mateusz Koślacz, 2026-08-03` in
      `Confirmed by`. The rewritten rule asks the cell to *name the operator*; each does. The
      trailing date is now surplus rather than a failed attempt at a conversation identity — the
      rule says the cell "need not restate" it, which is permissive, not prohibitive. Under the old
      wording all five failed (a date resolves to no conversation); under the new wording all five
      pass. The corpus gate holds. The file is **absent from `git diff --name-only d68dbf6..HEAD`**,
      so its immutability was not touched
- [x] `_parse_decisions`' field check is unchanged — read from the diff: the `DECISION_FIELDS` loop
      and its non-emptiness error are byte-identical; the only code change in this guide's scope is
      IMPL-1's location refusal
- [x] Revert probe executed and recorded — see below
- [x] Byte delta recorded and inside `review`'s headroom — see below
- [x] Full suite green; ruff and mypy green

**Probe I executed myself:** deleting the carve-out sentence from
`references/review-lifecycle.md` reddens **exactly** `test_confirmed_by_states_its_own_carve_out`
and nothing else (1/247). Reproduces `PROBE-IMPL-2-1`. The assertion is not vacuous: it reads the
live `references/review-lifecycle.md` through a whitespace-normalizing join and asserts a specific
sentence, so it has a real subject and a real way to fail — no constant to empty, no fixture to
mis-shape.

**Budget, re-measured by me rather than read from the report:**

| | bytes |
|---|---|
| `references/review-lifecycle.md` at `d68dbf6` | 10,024 |
| `references/review-lifecycle.md` at `ab66266` | 10,904 |
| delta | **+880 B** |
| `review` family maximum (`extended-code-review`) live via `invocation_bytes()` | 54,079 |
| `review` ceiling | 56,000 |
| headroom before the round | 2,801 B |
| headroom after | 1,921 B |

+880 B fits inside the 2,801 B the guide's Boundary named, and `review`'s ceiling was **not**
re-floated. The guide's own condition — stop and report if the addition would exceed the family
headroom — never triggered.

**Edge cases:**
- ✅ A decision confirmed outside a report-producing session — the rewritten rule admits it on the
  `## Expected effects` bar, "reproducibility, not automation", reusing that phrasing rather than
  inventing a second standard, exactly as the card asked
- ✅ The requirement that the cell be filled was not deleted — `DECISION_FIELDS` still refuses an
  empty `confirmed by`, and `test_rejects_a_decision_row_missing_an_attributed_field` still covers
  it (it is one of the 14 tests probe B reddened, so it has a live subject)

---

### IMPL-3 — Bind IV-04 to the verification that discharged it ✅

**Status:** a record-only card whose whole deliverable is text, judged against its provenance gate
literally, with both halves of its contested measurement re-derived here from scratch.

**The provenance gate, applied literally.** The gate forbids a DoD bullet the executor could
satisfy by writing it: *"A bullet reading 'three verification reports exist' fails this gate and the
card must be refused if it is written that way."* The report is not written that way. Its evidence
is Git history and a corpus derivation:

- `git merge-base --is-ancestor cbe1808 HEAD` → exit 0 (I ran it).
- `git log --oneline --diff-filter=A --name-only cbe1808 -1` shows the three verify reports are
  `cbe1808`'s **own added files**, not merely reachable from it (I ran it; output matches the
  report's quotation exactly). That is strictly stronger than the bullet asked for and is
  unforgeable by an executor working after `cbe1808`.

Nothing in the report's IMPL-3 section rests on the executor's say-so. **The card is not refused.**

**DoD checklist:**
- [x] `git merge-base --is-ancestor cbe1808 HEAD` succeeds — reproduced
- [x] **The closure differential is recorded and is set-exact** — reproduced independently against
      two pristine `git archive cbe1808` checkouts (one with the three reports, one without),
      compared by `comm -23` of the sorted ref columns rather than by eye:

      ```text
      with the three reports:    open findings: 9 / 98
      without the three reports: open findings: 8 / 91

      closed by adding them (exactly six):
        docs/audits/operator-findings-20260803-1435.md#OP-01
        docs/audits/operator-findings-20260803-1435.md#OP-02
        docs/audits/operator-findings-20260803-1440.md#OP-01
        docs/audits/operator-findings-20260803-1440.md#OP-02
        docs/audits/operator-findings-20260803-1448.md#OP-01
        docs/audits/operator-findings-20260803-1454.md#OP-01

      newly open because the reports exist (their own IV-01..IV-07): 7
      unaffected in both: …-1721.md#IV-04 and …-2026.md#IV-01
      ```

      Six refs, and they are the six the DoD names — same reports, same IDs, no substitutions.
      8 − 6 + 7 = 9 reconciles the two counts.
- [x] Card coverage recorded — I re-derived it through `parse_artifact` rather than by grep:
      the 1441 report verifies `{IMPL-28, IMPL-29, IMPL-30, IMPL-31}`, the 1449 report `{IMPL-32}`,
      the 1455 report `{IMPL-33, IMPL-34, IMPL-35}`; every value `verified`. The guides' own card
      sets (`grep '^### IMPL-[0-9]*:'`) are the same three sets. Eight cards, no gaps, no strays
- [~] `python3 references/finding_guard.py open --root .` no longer lists `…-1721.md#IV-04` —
      **not met by the implementation report alone, and the report says so first.** Measured on the
      live tree at `57b231f` before this file existed: the ref is present, state `not verified`,
      evidenced by the implementation report. See *The DoD bullet and this report* below
- [x] The implementation report states plainly that this card changed no source file and why that
      is correct rather than an omission — it does, twice (card section and *Deviations*), and
      `git diff d68dbf6..ab66266` confirms no source file is attributable to IMPL-3
- [x] Full suite green — 247/247

**Is the reported non-reproduction honest, or a measurement retro-fitted to pass?** Honest, and I
tested both halves rather than taking either on trust:

- The **live-tree** failure reproduces exactly. On a clean `git archive HEAD` checkout with the
  three reports deleted, `open` prints **no table**, exits **1**, and emits **8**
  `missing source finding` errors — the same eight, from the same eight cards, as the report lists.
  The cause is structural and independent of the executor: the two 2140 guides cite those reports'
  `IV-01`/`IV-02`/`IV-04` as `**Source:**`, and those guides did not exist when the DoD's six-ref
  prediction was written.
- The **base-commit** measurement is the one the card's own provenance gate mandates ("every DoD
  bullet must read artifacts the guide's base commit already contains"), so measuring at `cbe1808`
  is the gate's instruction, not a convenient venue — and there it is set-exact with **no
  adjustment to the expected set**. The card's edge case ("if the differential does not reproduce
  set-exactly, do not adjust the expected set — report the difference") was obeyed to the letter:
  the six refs stand as written and the divergence is reported as a divergence.

A measurement retro-fitted to pass would have quietly moved the venue and said nothing. This one
names both venues, gives the failing one first, and explains why the premise aged.

**The DoD bullet and this report.** The implementation report states that its own DoD bullet 4 is
imprecise, that an implementation report alone can only move a finding from `not attempted` to
`not verified`, and that full closure needs a later independent verification. **I tested that
mechanism in a scratch copy rather than reasoning about it**, by writing verification reports with
different outcome combinations against a clean `HEAD` checkout:

| `## Card verification` outcomes (IMPL-1..4) | open count | `…-1721.md#IV-04` | `…-2053.md#IV-01`, `#IV-02` |
|---|---|---|---|
| live tree, no verification report | 14 | open (`not verified`) | open |
| `verified, verified, verified, verified` | 11 | **closed** | **closed** |
| `verified, verified, partial, verified` | 12 | open (`verification open`) | closed |
| `partial, partial, verified, partial` | 13 | **closed** | open |
| `verified, verified, verified, partial` | 12 | **closed** | open |

So: **this report closes `…-1721.md#IV-04`**, because it records IMPL-3 as `verified`. Two
refinements the measurement adds to the implementation report's account, neither of them a defect:
closure is per **citing card**, so IV-04 needs only IMPL-3 — "all four as verified" is true for the
guide's *whole* scope but stricter than IV-04 alone requires; and a finding cited by two cards needs
**both** verified, which is why `…-2053.md#IV-01` (cited by IMPL-1 *and* IMPL-4) stays open under
this report's `partial` on IMPL-4. Confirmed against the live tree after writing — see *Post-write
confirmation*.

**Edge cases:**
- ✅ "One fresh session each" recorded as attestation, not measurement — the report says exactly
  that and claims nothing stronger. I can confirm the three reports each contain the attestation;
  I cannot confirm session identity, and neither could they
- ✅ The ad-hoc `## Integrator probe execution` heading is noted and left unfixed, as the card
  required. I re-ran the check: the heading appears in three committed reports and in no `SKILL.md`
  or `references/` file
- ✅ The expected set was not adjusted — the decisive edge case, and it held

---

### IMPL-4 — Round integration ⚠️

**Status:** the integration substance is green — I re-ran every gate myself — but one DoD bullet's
stated obligation is not discharged in the artifact the card produced.

**DoD checklist:**
- [x] `python3 references/finding_guard.py check --root . --base HEAD` passes — `ok (103 findings,
      107 cards, 14 open)`. Also `--base d68dbf6` and `--base cbe1808`: both `ok`, so the round
      rewrote no committed artifact. (The report's Handoff defers this result as "recorded
      separately after this file was written"; that is a genuine ordering constraint — a check that
      validates the file cannot report from inside it — and I do not count it against the card.)
- [x] Every card's probes executed by the integrator with exact reddened sets recorded — the shared
      ledger carries `PROBE-IMPL-1-EXEC` and `PROBE-IMPL-2-1` with named reddened sets, and the two
      unexecutable drafts are reported as **NOT EXECUTABLE AS SPECIFIED** rather than rounded to a
      pass. Both executed probes reproduce under my own independent re-execution
- [x] `CLAUDE.md` records the three facts — measured in `git diff d68dbf6..ab66266 -- CLAUDE.md`:
      the location rule is now checked (Gotchas, with the measured before-the-fix behaviour), the
      `Confirmed by` conversation identity lives in the containing report (Current state), and the
      checker/author enforcement split is in that same bullet
- [x] `references/review-lifecycle.md`'s delta measured against `review`'s 2,801 B and stated —
      +880 B, stated, and independently confirmed at 54,079 B live against the 56,000 B ceiling.
      `tests/fixtures/skill-behaviour/context-budget.json` **was** re-recorded in this commit, but
      its own `measured_at_commit` and every touched `rationale` attribute the re-record to the
      concurrent guide's IMPL-9 by name; `review`'s ceiling is unchanged and only `delivery`'s was
      re-floored. This guide's Boundary condition ("does not write `context-budget.json`") holds
- [x] `CHANGELOG.md` and `version.txt` untouched — absent from `git diff --name-only
      d68dbf6..ab66266`; both move only in the separate `57b231f` post-impl bump, as the Boundary
      allowed
- [ ] **Full gate block green; Node block status stated** — the first half is met and I verified it
      independently (all nine commands, below). The second half is **not met in this report**: it
      contains no occurrence of "Node", `npm`, `shellcheck`, `tools/skill_payload_budget.py`, or
      `design-prototype/` (measured: grep count 0). Four of the gate block's commands are therefore
      unrecorded here, and the Node block — the one the card singled out for an explicit status —
      is unmentioned. The status does exist for the round, in the sibling implementation report's
      Handoff Evidence ("Node block not required (no path under `design-prototype/` changed this
      round)"), but this report's only pointer toward that shared record is broken (IV-02). See
      IV-01
- [x] The report states whether the operator confirmed the proposed rejection, and that
      `…-2026.md#IV-01` remains open by design — it does, in *Follow-up*, and the tree agrees

**The gate block, run by me on the live tree at `57b231f`:**

| Command | Result |
|---|---|
| `coverage run --branch -m unittest discover -s tests -t .` | `Ran 247 tests … OK` |
| `coverage report --include='references/finding_guard.py' --fail-under=82` | 93%, exit 0 |
| `coverage report --include='tools/*' --fail-under=47` | 95%, exit 0 |
| `finding_guard.py check --root . --base HEAD` | `ok (103 findings, 107 cards, 14 open)` |
| `tools/skill_payload_budget.py` | exit 0; sole exemption `design-prototype` at 39,579 B, not stale |
| `ruff format --check .` | 100 files already formatted |
| `ruff check .` | All checks passed |
| `mypy` | Success, 3 source files |
| `shellcheck --severity=error` over `git ls-files '*.sh'` | clean |
| Node block (`design-prototype/tools`) | **not required** — `git diff --name-only d68dbf6..HEAD` touches no path under `design-prototype/` |

**Notes:** the guide's execution plan named a dedicated "Agent 4" for this card and the
orchestrating session ran it directly instead. The report records that as a deviation with its
reasoning and mirrors how the concurrent guide handled the same shape. That is disclosure, not a
defect, and it does not affect the outcome above. The missing `### IMPL-4` detail section is
likewise not a template violation — `start-impl/SKILL.md:331` makes per-card notes optional ("when
useful"); the `## Card results` row the lifecycle actually requires is present.

---

## Holistic audit

### Consistency across cards — ✅

IMPL-1 and IMPL-2 both write `references/review-lifecycle.md` and were sequenced, not merged; the
resulting text is coherent — IMPL-1's "the checker refuses the section elsewhere" and IMPL-2's
enforcement split name the same rule from both ends, and the split lists the location rule on the
checker's side, which is only true because IMPL-1 landed first. The two guides that shared this
commit have disjoint file sets apart from `CLAUDE.md`, whose diff carries both guides' bullets in
non-overlapping sections. Guide B's Boundary said the concurrent guide would defer its `CLAUDE.md`
writes "to the shared post-impl commit"; in fact both guides' bullets landed together in the
implementation commit `ab66266` and only `CHANGELOG.md`/`version.txt` moved in `57b231f`. No rule
is broken by that — nothing was lost or duplicated — and it is recorded here only so the next
reader is not surprised by a Boundary sentence the commit graph reads differently.

### Regressions — ✅

247/247 green (3 skips, all pre-existing). All nine gate commands green. No committed lifecycle
artifact was rewritten: `check` is `ok` against `HEAD`, `d68dbf6`, and `cbe1808`. The five tests
this guide added are all live — each one reddens under a probe I ran.

### Missed aspects — ✅

The guide's fourth scope ref, `…-2026.md#IV-01`, was deliberately not carded: it is a proposed
operator rejection. **I confirmed the executor did not write one unprompted.** `git diff
--name-status d68dbf6..HEAD -- docs/audits/` adds exactly one file,
`docs/audits/operator-findings-20260803-2345.md`, which is an `OP-01` findings report and contains
no `## Finding decisions` section; the round's diff adds no such heading anywhere (`git diff
d68dbf6..HEAD | grep '^+## Finding decisions'` → no match); `docs/audits/operator-decisions-20260803-1512.md`
remains the only decision report and is untouched. `open` lists `…-2026.md#IV-01` as
`unplanned | no guide` — open by design, exactly as the guide predicted. This is the mechanism
working, and it is also the round's cleanest demonstration that a skill proposes rejections and
never writes one.

Two source-report intents I checked beyond the cards: IV-01 asked that the location stop reading as
enforced while not being enforced — it is now enforced, so the finding's intent is met rather than
merely its letter; IV-02 asked that `Confirmed by` stop over-claiming — the fix moved the contract
rather than the checker, which the source report itself argued for, and the shipped corpus now
passes its own rule.

### Implementation cleanliness — ⚠️

No debug code, no commented-out code, no TODOs added; documentation (`CLAUDE.md`,
`references/review-lifecycle.md`) updated in the same commit as the behaviour. Two blemishes, both
in the reporting rather than the code: the broken internal cross-reference (IV-02), and the
unrecorded half of the gate block (IV-01).

One hygiene observation about this round's *process*, not its output: the scratchpad handed to this
verifier is the same directory the implementing round used, and still contains that round's
`integrator-measurements.md`, `probes.json`, `probe-ledger.md`, and its own scratch checkouts. A
verifier that reused those files would be measuring the implementer's arithmetic instead of the
repository. I did not read them as evidence — every number in this report was re-derived from the
repository, and I noticed the sharing only because a pre-existing scratch directory silently
polluted one of my own probe runs (an unrelated `SCRATCH-verify-report.md` left in place turned a
mechanism probe into an error; I re-ran it in a fresh directory). Worth knowing before the next
role-separated round; not a finding against this guide.

### Quality metrics — ✅

`references/finding_guard.py` branch coverage 93% against the 82% floor (unchanged by this round's
+28 lines, which are covered by the four new tests); `tools/*` 95% against 47. No mutation tool is
configured, so the DoD's revert probes are the substitute — and this round's probes are real, which
I established by running them rather than reading them.

### Security & performance of new code — ✅

The only behaviour change is a constant-prefix comparison on a repository-relative path plus one
list membership test per artifact — no new I/O, no new input source, no unbounded work. The refusal
returns before parsing, so a misplaced section can never double as the closure it refuses; the
Handoff-scope validator then also disagrees with such a report, so the failure is loud twice over.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | DoD gap | 💡 low | IMPL-4 | `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053-impl-guide-20260803-2140-impl-report-20260803-2345.md` | IMPL-4's DoD requires "Full gate block green; **Node block status stated**". The report never names the Node block, `npm`, `shellcheck`, `tools/skill_payload_budget.py`, or `design-prototype/`, so four of the gate block's ten commands and the explicitly-required Node status are unrecorded in the artifact the card produced. The substance is green (verified independently) and the status exists for the round in the sibling report's Handoff Evidence, so this is a reporting gap, not a skipped gate — but the report is immutable, so it cannot be repaired in place. | In the next lifecycle artifact that touches this round, record the round's full gate-block result including the Node block's status and the reason it was not required (no path under `design-prototype/` changed). Separately, consider giving the implementation-report template an explicit gate-block line so the obligation is not carried by a card's prose alone. |
| IV-02 | Dangling cross-reference | 💡 low | IMPL-4 | `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053-impl-guide-20260803-2140-impl-report-20260803-2345.md` (Summary, tier table note) | The report says "see *Verification performed by the integrator* below", but no such section exists in that file; the section lives in the concurrent guide's implementation report. A reader following the pointer finds nothing, and it is precisely the pointer that would otherwise carry them to the shared integration record IV-01 is about. | When two guides share one integration pass, cite the sibling report **by path** rather than by "below". A follow-up artifact should state where this round's shared integration record actually lives. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053-impl-guide-20260803-2140-verify-report-20260804-0030.md#IV-01` | a committed artifact under `docs/impl-guides/` that names this guide's IMPL-4 **and** states the round's Node-block status | `grep -rl "design-prototype" docs/impl-guides/*2140*.md` and read the match for a Node-block status | no such artifact exists — 0 matches across every `…-2140…` guide, implementation report, and verification report |
| `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053-impl-guide-20260803-2140-verify-report-20260804-0030.md#IV-02` | whether the phrase "Verification performed by the integrator" resolves to a heading in the report that points at it | in `…-impl-guide-20260803-2140-impl-report-20260803-2345.md`, count whitespace-normalized occurrences of "Verification performed by the integrator* below" against `^## Verification performed by the integrator$` heading matches | 1 in-text pointer, 0 heading matches in that file (the heading exists only in `operator-findings-20260803-2125-impl-guide-20260803-2140-impl-report-20260803-2345.md:272`) |

A finding with no admissible expected effect is a defect of the finding, per
`references/review-lifecycle.md`.

Here the Observable is the regression's own symptom — what the `IV-nn` row reports broke — not the
originating card's Definition of Done, which `## Card verification` already covers.

## Post-write confirmation

Run after this file was written, on the live tree, and matching the scratch-copy prediction exactly:

- `python3 references/finding_guard.py check --root . --base HEAD` →
  `finding guard: ok (105 findings, 107 cards, 14 open)`, exit 0.
- `python3 references/finding_guard.py open --root .` → `open findings: 14 / 105`, up from
  `14 / 103` before this file existed: two findings closed and two emitted.
  - `…-1721.md#IV-04` — **no longer listed.** Closed by this report's `verified` on IMPL-3, which
    is the closure the whole round was aiming at.
  - `…-2053.md#IV-02` — **no longer listed.** Closed by `verified` on IMPL-2.
  - `…-2053.md#IV-01` — still listed, state `verification open`, evidence
    `…-0030.md:partial, …-0030.md:verified`. It is cited by IMPL-1 *and* IMPL-4, and IMPL-4 is
    `partial`, so the optimistic union does not reach it. Predicted before writing, confirmed after.
  - `…-2026.md#IV-01` — still `unplanned | no guide`. Open by design; only an operator-confirmed
    decision row closes it, and none was written.
  - This report's own `IV-01` and `IV-02` are now listed as `unplanned | no guide`.

Not committed by this agent: the run that produced this report was explicitly barred from
`git commit`/`add`. The check above passed against `HEAD` with the file present in the worktree; the
handoff becomes durable when the operator commits it.

## Recommendation

⚠️ **Requires fixes** — 2 findings to address, both 💡 low and both about what a committed report
records rather than about the code. Three of four cards are independently verified with their own
probes re-executed here; the fourth is `partial` on one DoD bullet whose substance I confirmed
green. Run `/impl-guide docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053-impl-guide-20260803-2140-verify-report-20260804-0030.md`
if the two low findings are worth a round; an operator `rejected` decision row is the other
legitimate closure, and — as this very round demonstrated — only the operator may write it.

## Suggested CLAUDE.md Updates

### Known Issues Updates
None. No card failed and no regression was found.

### Pattern Clarifications
- **Quality gates:** the gate block's Node section has no recorded home in the implementation-report
  template, so the obligation to state its status currently rides on individual card DoDs. Two
  reports in one round handled it differently; one stated it, one did not.

### New Patterns to Document
- **Concurrent guides sharing one integration pass** now have a demonstrated failure mode: the
  shared record lands in one report and the other points at it with "below". Cite the sibling report
  by path.

## Suggested Memory Updates

None. Nothing personal or preference-shaped surfaced; the two findings are artifact defects.

## Next step

To generate a fix plan from these findings, run:
`/impl-guide docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053-impl-guide-20260803-2140-verify-report-20260804-0030.md`

## Handoff
- Source: `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053-impl-guide-20260803-2140.md`, `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053-impl-guide-20260803-2140-impl-report-20260803-2345.md`
- Scope: `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053-impl-guide-20260803-2140.md#{IMPL-1,IMPL-2,IMPL-3,IMPL-4}`, IV-01, IV-02
- State: `partial`
- Evidence: `57b231f (impl commit ab66266, base d68dbf6); 247/247 python3 -m unittest discover -s tests -t .; all nine CLAUDE.md gate commands green, Node block not required (no design-prototype/ path changed); finding_guard.py check ok against HEAD, d68dbf6 and cbe1808; probe A (delete the path check) reddens exactly test_a_decision_section_outside_docs_audits_is_refused_by_path + test_a_refused_decision_section_leaves_its_finding_open; probe B (refuse everywhere) reddens the docs/audits control test_a_decision_section_under_docs_audits_closes_its_finding + 13; probe C (raw lines) reddens test_a_quoted_decision_section_outside_docs_audits_is_not_refused; probe D (delete the carve-out) reddens exactly test_confirmed_by_states_its_own_carve_out; IV-04 closure differential exactly six refs against a pristine git archive cbe1808 (9/98 -> 8/91 via comm -23) and 8 missing-source-finding errors with exit 1 on the live tree; five shipped decision rows re-read and satisfied unedited; review-lifecycle.md +880 B, review family 54,079 B against a 56,000 B ceiling`
- Next: `/impl-guide docs/impl-guides/code-review-report-v10-impl-guide-20260803-1455-verify-report-20260803-2053-impl-guide-20260803-2140-verify-report-20260804-0030.md`
