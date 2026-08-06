# Outcome Review — operator-findings-20260806-1300

## Review moment
- **Date:** 2026-08-06 20:06:00
- **Branch:** main
- **Commit:** `d73d5b600df93ba91a78921fe5c4f77e178bfc67` — *docs: independent verification of the Scope B guide — 9 verified, 4 partial, 85% [IV-01..IV-07]*
- **Source report:** `docs/audits/operator-findings-20260806-1300.md`
- **Closing report:** `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948.md`
- **Guide:** `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517.md`
- **Findings:** 3 in source — 1 measured, 2 excluded (still open: 2)
- **Reviewer:** Claude (outcome-review skill)
- **Toolkit version:** 6.1.0

The tree was clean at this commit apart from a sibling `outcome-review` round's own staged report
(`docs/audits/outcome-review-operator-findings-20260806-1433-20260806-2003.md`), which measures a
different source report and touches nothing this one reads.

## Measurements

| Finding | Class | Observable | Value at emission | Value now | Read how |
|---|---|---|---|---|---|
| `docs/audits/operator-findings-20260806-1300.md#OP-01` | `achieved` | whether `design-prototype/SKILL.md` names the inline-discussion module on any invocation path, and the family headroom that constrains saying so | `0` mentions; headroom `24 B` of `51,000 B` | `1` mention, on the mandatory path; headroom `1,119 B` of `51,000 B` | `grep -c "proto-discussion" design-prototype/SKILL.md`, then the live `invocation_bytes('design-prototype')` against the recorded ceiling |

This table is **not** parsed by the lossless checker and mints no identity. It carries one measured
finding this round, classified `achieved`, which is the one class with nothing to carry forward.

### The readings, verbatim

Both halves of the observable were re-read at `d73d5b6` with the commands the source report's
`## Expected effects` row names, and with nothing taken from the guide, the implementation report or
the closing report.

**Half one — is the module named at all.**

```
$ grep -c "proto-discussion" design-prototype/SKILL.md
1

$ grep -n "proto-discussion" design-prototype/SKILL.md
362:module (`proto-discussion.js`) the first two mount, and the comment overview.
```

The mention sits inside PHASE 7's review-hub passage (`design-prototype/SKILL.md:358-362`), which
names `changelog.html`, `usecases.html` and `comments.html` as opt-in, and points at
`references/design-prototype-review-pages.md` for "their whole contract: the shared chrome, the
`file://` notice, the inline-discussion module (`proto-discussion.js`) the first two mount, and the
comment overview."

The observable says *on any invocation path*, so the location matters and was measured rather than
assumed. `SKILL.md` is itself an invocation file:

```
$ python3 -c "import sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import invocation_files;[print(' ',f) for f in invocation_files('design-prototype')]"
  …/design-prototype/SKILL.md
  …/references/repo-language-policy.md
  …/references/untrusted-content.md
  …/references/version-display.md
```

So every invocation of this skill now reads the sentence that names the module; what is conditional
is whether the reader follows the citation, not whether the reader meets it. The cited reference is
tracked and reachable — `git ls-files references/design-prototype-review-pages.md` returns the path,
`wc -c` returns 10,922 B — and it carries the module's own facts (`:42` the two files, `:65-66`
`mount(layer)` sweeping `[data-c]`, `:80-88` `data-c` taken from the data because the pages are
regenerated, `:59`/`:69` the layer started `overview: true` beside it).

**Half two — the headroom that constrained saying so.**

```
$ python3 -c "import sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import invocation_bytes, load_fixture;b=load_fixture('context-budget.json')['families']['design'];print(b['ceiling_bytes'], b['measured_max_bytes'], invocation_bytes('design-prototype'))"
51000 49881 49881
```

Ceiling `51,000 B`, live `49,881 B`, headroom **1,119 B** — 46× the 24 B the finding recorded, with
the recorded fixture maximum equal to the live measure. The ceiling itself did **not** move.

That last fact is the part of this reading worth stating plainly, because `OP-01` left the choice
open: *"The answer is structural (an on-demand `references/` file the phase cites …) or an argued
ceiling, and the choice is the card's to make and state."* The structural route is the one that was
taken, so the headroom was bought rather than granted, and the finding's constraint is genuinely
relieved rather than redefined. `python3 tools/skill_payload_budget.py` exits 0 at this commit.

**Direction of both halves.** `0 → 1` mention and `24 B → 1,119 B` headroom are both movements in the
direction the expected effect named, so the class is `achieved` and no `EFF-nn` row is owed.

### What this round did not measure, and why it is not a hedge

`design-prototype/SKILL.md`'s per-file `TARGET_EXEMPTIONS` figure is stale (recorded 39,579 B, live
42,926 B) and the closing report already raised it as `IV-06`. It is a different observable from the
one `OP-01` states — the family invocation measure, not the per-file target — so re-scoring it here
would be auditing something the finding was not about, which this skill's boundary excludes.

## Excluded from measurement

| Finding | Reason | Evidence |
|---|---|---|
| `docs/audits/operator-findings-20260806-1300.md#OP-02` | still open | `finding_guard.py open` → `verification open`, evidence cell `…-verify-report-20260806-1948.md:partial` (`IMPL-2`) |
| `docs/audits/operator-findings-20260806-1300.md#OP-03` | still open | `finding_guard.py open` → `verification open`, evidence cell `…-verify-report-20260806-1948.md:partial` (`IMPL-3`) |

```
$ python3 references/finding_guard.py open --root .
| verification open | `docs/audits/operator-findings-20260806-1300.md#OP-02` | docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948.md:partial |
| verification open | `docs/audits/operator-findings-20260806-1300.md#OP-03` | docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948.md:partial |
```

Both are `partial` at the lifecycle level, so the work travels forward there and re-measuring it now
would pre-empt the round that re-attempts `IMPL-2`'s ninth probe prediction (`IV-01`) and `IMPL-3`'s
half-A payload (`IV-03`). Neither exclusion is a judgement about the tree: the closing report's own
`VP-18` and `VP-01` show both mechanisms guarded — what is unmet is each card's record, and that is
the lifecycle's business, not this pass's.

**Reconciliation.** 3 findings in `docs/audits/operator-findings-20260806-1300.md`; 1 measured
(`OP-01`); 2 excluded (`OP-02`, `OP-03`, both "still open"). 1 + 2 = 3, so no finding of the source
report is unaccounted for.

## Findings

| ID | Class | Severity | Closed finding | Card | Problem | Recommendation |
|----|-------|----------|----------------|------|---------|----------------|

None. The measurable set was non-empty and its one member classified `achieved`, so nothing carries
forward. This is the "every observable moved" case of this skill's `## Empty runs` section, and it is
the opposite of the "eligible set was empty" case: no measurement is owed, so no deferral row is
emitted and `Scope` is legitimately `none`.

Nothing here closes, reopens or re-scores anything. `OP-01` was already closed by an independent
`verified` outcome on `IMPL-1`; `OP-02` and `OP-03` stay exactly as open as `finding_guard.py open`
reports them, and the four `partial` outcomes and seven `IV-nn` findings of the closing report are
untouched.

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|

None — no findings were emitted this round, so there is nothing to give an expected effect to.

## Next step

None. `OP-01`'s effect landed and is recorded above. Re-run this skill against the same two reports
once `OP-02` and `OP-03` leave `finding_guard.py open`'s list, so their effects get the same reading.

## Handoff
- Source: `docs/audits/operator-findings-20260806-1300.md`, `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948.md`
- Scope: none
- State: `reviewed`
- Evidence: `measured at d73d5b6; grep -c "proto-discussion" design-prototype/SKILL.md = 1 (0 at emission); invocation_bytes('design-prototype') = 49,881 B against an unchanged 51,000 B ceiling, headroom 1,119 B (24 B at emission); invocation_files('design-prototype') confirms SKILL.md is on the mandatory path; python3 tools/skill_payload_budget.py exit 0; python3 references/finding_guard.py open --root . lists OP-02 and OP-03 as verification open and does not list OP-01`
- Next: `none`
