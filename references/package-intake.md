# Package intake and metadata correction

`round_close.py open-cycle` opens a new cycle (`references/execution-cost-controls.md` →
`## Pre-close sequence`). The planner writes the first guide and a Goal draft: `# Goal — <name>` with
`## Goal`, `## Business acceptance criteria` and `## Scope`. The command reads every other value from
the guide and the repository; a value without a source refuses the package. Goal and plan record the
selected positive `**Round bound:**`; an explicit unlimited request is unsupported and must be resolved
before authoring, never replaced by 5 or a huge number.

**Live ledger.** Writer admission, cost-only replay and resume read
`docs/cycle-state/{plan stem}-ledger-YYYYMMDD-HHMM.md`. `open-cycle` creates it once with its
`-stages-` table and refuses a replan guide (the cycle's ledger continues) and any record once delivery
reports exist. Never re-initialize to regain budget. Read the current guide and head with
`round_close.py resume` and the existing live ledger.

**Facts by hand.** Only a metadata successor or a legacy package writes `<facts.json>`, for
`round_close.py ledger-init --root <repo> --facts <facts.json> --cost-predecessor <old ledger>@<full sha>`,
which stages the successor's ledger with its spent rounds and commits nothing. Both `replay` and
`package-preflight` take `--facts --ledger --stages`; preflight also requires `--root`.

```json
{
  "pointers": {
    "root_sources": ["docs/audits/<source>.md"],
    "work_source": "docs/audits/<source>.md",
    "closure_guide": "docs/impl-guides/<first-guide>.md",
    "current_guide": "docs/impl-guides/<first-guide>.md",
    "severity_floor": "medium",
    "round_bound": 50,
    "target_open_refs": ["docs/audits/<source>.md#OP-01"],
    "global_open_set": ["docs/audits/<source>.md#OP-01"]
  },
  "terminal_context": {
    "goal_doc": "docs/impl-guides/<first-guide>-goal.md",
    "goal_sha256": "<64 lowercase hex characters: the SHA-256 of the goal doc's bytes>",
    "first_guide": "docs/impl-guides/<first-guide>.md",
    "parent_cycle": "docs/impl-guides/<cycle-plan>.md",
    "entry_guide": "docs/impl-guides/<first-guide>.md",
    "severity_floor": "medium",
    "start_profile": "default",
    "business_criterion_ids": ["BC-1"]
  },
  "target_cards": ["docs/impl-guides/<first-guide>.md#IMPL-1"],
  "target_findings": ["docs/audits/<source>.md#OP-01"],
  "attempted_cards": ["docs/impl-guides/<first-guide>.md#IMPL-1"]
}
```

`facts.json.target_findings` must equal the union of the final guide cards' `Source` refs, and
`facts.json.pointers.target_open_refs` must be a subset of `target_findings`. An uncarded open
finding stays only in `global_open_set` until its decision-register row assigns it.

**Budget amendment.** The bound `N` is fixed for a run, and only the operator's explicit approval
changes it; no driver, agent, stall or default raises it. The package identity, spent rounds, verified
and dirty cards, open IVs and earlier decisions carry over unchanged. A bound below the `n` any
verification recorded in `Delivery round: i of n` refuses, so an amendment never lowers the bound
below an earlier recorded one.

For an immutable Goal or plan (including a complete `## Handoff`), leave both files untouched.
Commit one visible approval per file under `docs/audits/operator-decisions-*.md` or
`docs/cycle-state/*decisions*.md`. Use one line per field, binding the original package exactly.

```markdown
**Status:** approved
**Goal doc:** `<Goal path>`
**First guide:** `<first guide path>`
**Cycle plan:** `<parent cycle path>`
**New round bound:** 10
**New stall window:** 3
```

Use positive decimal integers. Each new bound must strictly increase the preceding effective
bound. The optional stall window must be at least 2 and cannot decrease. Omit it to keep the
preceding value. Pass each committed path with `--budget-amendment` in order to both
`round_close.py resume` and `round_close.py observe` when supplying explicit approvals. Pass
the same ordered paths to `wave_driver.py launch-outcome`,
`round_evidence.py declare` and `plan-admission` as `--budget-amendment`, and to each wave CLI's
`--execution-budget` request as `budget_amendments`. The original Goal and plan
must still agree. Reissue the submitted Goal condition using the effective `N` and `N + 1`. `observe`
records the effective bound in the ledger's `Round bound` column, so a reader takes it from the newest row.

For legacy editable packages only, one committed change replaces the positive
integer of the whole `**Round bound:** N` line in the Goal and in its parent plan with the same new
value and changes no other Goal byte (`references/historical-reader-adjudication.md` step 4). It
keeps any `**Budget state:**` at `approved` and records the provenance in the parent plan's
`**Budget decision:**` and the decision register. `round_close.py resume` then reads the committed
bound. A submitted Goal condition fixes the numeric `N` and `N + 1` as text, so emit it again from
the amended Goal before the next attempt. The stall window `K` (default 2) is amended the same way: one `**Stall window:** K` line, an
integer of at least 2, equal in the Goal and its parent plan, which `round_close.py resume` reads, so a
raised `K` lifts a stall stop as a raised bound lifts BOUND; the plan's Termination row only displays it.

For an attempted package's metadata correction, preserve history, source bytes, BCs, floor and
profile. The successor Goal's `**Migration predecessor:**` names the exact old Goal, first guide
and parent paths. Its ledger's `**Cost predecessor:**` names the exact old ledger at its full
commit, with `**Predecessor SHA-256:**`. Preflight verifies that history and retains all attempts;
the predecessor binds the initial cost row permanently, while successor attempts increment it. No
verification head, card outcomes, IVs or global-check verdicts transfer. Pending budget stays a
draft. After approval and commit, actual `round_close.py replay` must pass before the first launch
of the new package. This is historical cost bootstrap only. Once current delivery reports exist,
use `round_close.py resume --root <repo> --guide <guide> --verification <exact-head> --ledger
<absolute-ledger-path>` as described in `references/continuous-mode.md`; the accepted current chain,
verified cards and spent rounds must survive. Never rerun bootstrap to repair active-cycle metadata.
