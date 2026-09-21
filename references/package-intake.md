# Package intake and metadata correction

Before authoring, run `round_close.py package-preflight --facts <ephemeral-facts.json>` from the
resolved toolkit for identity-only validation. Before emission/activation, repeat with `--root
<repo> --ledger <ledger> --stages <stage-table>` for the complete editable package. Both reuse
replay's typed contract. Goal and parent record the selected positive `**Round bound:**`; an
explicit unlimited request is unsupported and must be resolved before authoring, never replaced
by 5 or a huge number. A refusal leaves a draft, not permission to bypass replay.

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
