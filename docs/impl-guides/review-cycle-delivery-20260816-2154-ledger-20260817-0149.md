# Cycle ledger — delivery — production-repo readiness

**Toolkit version:** 8.1.1
**Cycle plan:** `docs/impl-guides/review-cycle-delivery-20260816-2154.md`
**Goal doc:** `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154-goal.md`
**First guide:** `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md`
**Written:** 2026-08-17 01:49:00
**Terminator:** **gate** — two operator gates fired; the run ends `BLOCKED` with the questions below.

## Iteration ledger

`Iter` is the `O(n)` observation, never the delivery-round counter.

| Iter | Delivery round | Phase | exact O(n) | exact left(n) | exact entered(n) | exact target subset | Current guide | Round cost | Progress | Gate | Terminator |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | — | plan | 231 refs at `bdd2892` | — | — | the 18 rows of the two roots at or above `medium` | `…-2154.md` | 1 guide session | — | none | — |
| 1 | 1 | verify (clean) | 213 refs at `38ff318` | 19 refs: `…-2146.md#{LCR-01,LCR-02,LCR-03,LCR-04,LCR-05,LCR-06,LCR-07,LCR-08,LCR-09,LCR-10,LCR-11,LCR-12}` and `code-review-report-v13.md#{CR-01,CR-02,CR-03,CR-04,CR-06,CR-08,CR-09}` | 1 ref: `…-2154-verify-report-20260817-0106.md#IV-01` | `code-review-report-v13.md#CR-05`, `…-0106.md#IV-01` | `…-2154.md` | 2 + 12 agents = 14 | 19 left, 1 entered | none | — |
| 2 | 1 | outcome (both roots) | 217 refs at `4de34d2` | none | 4 refs: `outcome-review-latest-changes-review-20260816-2146-20260817-0122.md#{EFF-01,EFF-02,EFF-03}` and `outcome-review-code-review-report-v13-20260817-0120.md#EFF-01` | unchanged plus the EFF branch | `…-2154.md` | 2 outcome sessions, 0 rounds | 0 left, 4 entered | none | — |
| 3 | 2 | verify (clean) | 216 refs at `deec58e` | 1 ref: `…-2154-verify-report-20260817-0106.md#IV-01` | none | `code-review-report-v13.md#CR-05` and the EFF branch | `…-0118.md` | 2 + 1 agent = 3 | 1 left, 0 entered | **CR-05 gate; EFF-branch gate** | **gate** |

Rounds consumed: **2 of 5.** Stall window never approached — `left(n)` was non-empty in two of
three observations, and the one empty observation was an outcome step, which consumes no round.

## Goal acceptance criteria, as measured at `deec58e`

| BC | Reading | Verdict |
|---|---|---|
| BC-1 — a guard run inside a foreign repository executes nothing that repository chose | the `CR-01` repro prints `not executed` (was `EXECUTED`) | met |
| BC-2 — a correct report cannot silently leave the graph | a five-field Handoff activates for `-`, `*` and `+` (was `-` only) | met |
| BC-3 — the mandated probe route runs the toolkit's own documented command | a bare `python3 -m unittest …` probe through `run-probes` returns `match … ran=1/1` (was `refused / baseline-uncollected`) | met |
| BC-4 — no probe failure path permanently wedges a repository | `audit --assert-clean` after the BC-3 run: 0 paths, 0 bytes, no violations; owner closeout clean; the reclaim and resilient-teardown paths carry their own tests | met |
| BC-5 — a fired terminator can never become `success` | `finish_outcome` carries 1 terminal guard (was 0); 2 replan arms now require `target_open_refs` to match (was 1) | met |
| BC-6 — distinct concurrent owners neither refuse nor tear down each other's work | `_path_metadata` distinguishes a vanished entry (1 occurrence, was 0); the post-allocation guard measures its own path; both covered by deterministic race tests | met |
| BC-7 — every measured module is floored and the type gate opens every `references/` module | 4 coverage floor lines (was 2); `mypy` opens 6 source files (was 4) | met |
| BC-8 — the binding instruction file states no fact its own tool contradicts | 0 stale byte figures (was 2); 0 unresolvable `test_*` names (was 1), now guarded by a derived assertion | met |

All eight business acceptance criteria read satisfied.

## Severity floor

`medium`. Every ref of both root reports at or above the floor is closed **except**
`docs/audits/code-review-report-v13.md#CR-05`, which the cycle plan recorded from the start as an
operator act outside every card's reach. The ten `low` rows of the two roots remain open by design;
this cycle never chased zero.

## Gates fired — the loop stops and asks

### Gate 1 — `docs/audits/code-review-report-v13.md#CR-05`, decision-needed

All 28 recorded GitHub Actions runs failed in 0 s creating zero jobs, so the workflow has never
executed anywhere. The remediation is an account-level act no card can perform: run
`gh auth refresh -h github.com -s user` and decide on Actions billing for this private repository.

**The question:** resolve the account-level cause and re-derive the root cause in `CLAUDE.md`, or
confirm the toolkit ships with local execution as its only real gate?

Until it is answered, `CLAUDE.md`'s standing warning holds and is now more load-bearing than before:
this round added four coverage floors and two Node gates to a workflow that has never run, so green
local gates remain the only signal.

### Gate 2 — the `EFF` branch, scope decision

Outcome review emitted four effect findings, three of them `medium`:

| Ref | Subject |
|---|---|
| `outcome-review-latest-changes-review-20260816-2146-20260817-0122.md#EFF-01` | `LCR-01`'s observable reads a host toolchain property, unfalsifiable by construction |
| `outcome-review-latest-changes-review-20260816-2146-20260817-0122.md#EFF-02` | `LCR-05`/`LCR-08`/`LCR-09` used absolute line ranges into a file the same round edited; two returned values byte-identical to emission while watching unrelated code |
| `outcome-review-latest-changes-review-20260816-2146-20260817-0122.md#EFF-03` | `LCR-12`'s reader pins one spelling of a call rather than the behaviour |
| `outcome-review-code-review-report-v13-20260817-0120.md#EFF-01` | `CR-08`'s observable reads the instance the card forbids changing |

Every one is a defect of an **expected-effect row this cycle authored**, not of an implementation.
Outcome review found **no class A and no class B**: not one finding conformed to its card while
leaving a readable observable unmoved.

**The question:** spend delivery round 3 correcting these effect rows, or leave the branch open?

The loop does not decide this, and there is a recorded reason to ask rather than proceed.
`impl-guide` Step 1.7's third arm names exactly this shape — a cycle that would change only this
lineage's own reports — and `CLAUDE.md` records what it cost the last time: a lineage that spent six
rounds on the accuracy of its own reports, plus machinery to police that accuracy which shipped two
defects of its own before being deleted. The corrective work here is real but narrow: the fixes it
would re-observe are already independently verified and independently probed.

## What the cycle delivered

Commits `8fd689f`…`deec58e`, seven in all:

- 20 cards across two guides, every one independently `verified`.
- 874 → 903 Python tests; 305 Node tests; both documented gate blocks green, run whole over the
  combined tree rather than per card.
- Coverage floors 2 → 4 modules; strict `mypy` 4 → 6 source files.
- Four cross-card collisions found and repaired at the integration boundary, each recorded with its
  reasoning in `…-2154-impl-report-20260817-0035.md`.
- 16 managed revert probes plus 5 hand-measured mutations during verification; no inert test found.

## Lesson worth carrying forward

**An expected-effect observable must not be pinned to an absolute line range in a file the fix will
edit.** `EFF-02` is the measured case: three rows used `sed -n <start>,<end>p` into
`references/scratch_workspace.py`, the round's own edits moved the code, and two of the three then
returned a value byte-identical to the one recorded at emission — while watching unrelated lines.
That is a false negative that reads exactly like "the fix did not land". Anchor on a symbol, a
derived count, or an executable behaviour instead.
