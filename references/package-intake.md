# Package intake and metadata correction

Before authoring, run `round_close.py package-preflight --facts <ephemeral-facts.json>` from the
resolved toolkit for identity-only validation. Before emission/activation, repeat with `--root
<repo> --ledger <ledger> --stages <stage-table>` for the complete editable package. Both reuse
replay's typed contract. Goal and parent record the selected positive `**Round bound:**`; an
explicit unlimited request is unsupported and must be resolved before authoring, never replaced
by 5 or a huge number. A refusal leaves a draft, not permission to bypass replay.

**Live ledger.** A new cycle has no ledger, and every writer admission, replay, resume and the
terminal owner read one. Once, before emission, run
`round_close.py ledger-init --root <repo> --facts <facts.json>` over the draft package. It writes
`docs/cycle-state/{plan stem}-ledger-YYYYMMDD-HHMM.md` with its `-stages-` table, records `O(0)`
through `observe`, runs the complete check above over them, stages exactly its outputs and
commits nothing; commit them with the package. A metadata successor adds
`--cost-predecessor <old ledger>@<full sha>`, which writes the Cost predecessor pair below and
carries its spent rounds into `O(0)`. It refuses a standalone Goal, a replan guide (the cycle's
ledger continues), a second record for the same `**Cycle plan:**` whether committed, staged or
untracked, and any record once delivery reports exist; a refusal removes only its own files.
Never re-initialize to regain budget: resume uses `round_close.py resume`. The live ledger stays
the terminal owner's input; its `docs/impl-guides/` terminal ledger is a separate immutable output.

`facts.json.target_findings` must equal the union of the final guide cards' `Source` refs, and
`facts.json.pointers.target_open_refs` must be a subset of `target_findings`. An uncarded open
finding stays only in `global_open_set` until its decision-register row assigns it; it is not added
to either target field before then. `global_open_set` is a `pointers` key too, beside
`target_open_refs`; `target_findings` is top-level.

**Budget amendment.** The bound `N` is fixed for a run, and only the operator's explicit approval
changes it; no driver, agent, stall or default raises it. One committed change replaces the positive
integer of the whole `**Round bound:** N` line in the Goal and in its parent plan with the same new
value and changes no other Goal byte (`references/historical-reader-adjudication.md` step 4). It
keeps any `**Budget state:**` at `approved` and records the provenance in the parent plan's
`**Budget decision:**` and the decision register. `round_close.py resume` then reads the committed
bound. The package identity, spent rounds, verified and dirty cards, open IVs and earlier decisions
carry over unchanged. A bound below the `n` any verification recorded in `Delivery round: i of n`
refuses, so an amendment never lowers the bound below an earlier recorded one. A Goal or plan that
carries a complete `## Handoff` is immutable to `finding_guard.py check` and cannot be amended in
place. A submitted Goal condition fixes the numeric `N` and `N + 1` as text, so emit it again from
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

This package-successor route does not supersede ledger observations. An observation's missing
target metadata uses the separate, evidence-bound correction procedure in
`references/prototype-delivery-phase-machine.md`; it preserves the original package, rows,
snapshots and spent attempts. Appending a second ordinary observation as a correction still
counts toward STALL and is not that procedure.
