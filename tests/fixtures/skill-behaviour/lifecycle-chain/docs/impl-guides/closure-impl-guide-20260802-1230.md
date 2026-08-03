# Implementation Guide — behaviour fixture

**Source:** `docs/audits/code-review-20260802-1200.md`,
`docs/audits/ux-review-20260802-1210.md`, `docs/audits/vault-review-20260802-1220.md`

Every source finding from the three reports becomes exactly one card. The omission case in
`tests/test_skill_behaviour.py` deletes the last card and its Scope ref; the guard must then
report that finding as still open rather than as resolved.

### IMPL-01: Recompute the order total server side

**Source:** `docs/audits/code-review-20260802-1200.md#CR-01`

### IMPL-02: Give a failed payment a terminal state

**Source:** `docs/audits/code-review-20260802-1200.md#CR-02`

### IMPL-03: Name the payment failure and offer a recovery path

**Source:** `docs/audits/ux-review-20260802-1210.md#UX-01`

### IMPL-04: Require a provenance ref in the session-note contract

**Source:** `docs/audits/vault-review-20260802-1220.md#VAULT-01`

## Handoff
- Source: `docs/audits/code-review-20260802-1200.md`, `docs/audits/ux-review-20260802-1210.md`, `docs/audits/vault-review-20260802-1220.md`
- Scope: `docs/audits/code-review-20260802-1200.md#{CR-01,CR-02}`, `docs/audits/ux-review-20260802-1210.md#UX-01`, `docs/audits/vault-review-20260802-1220.md#VAULT-01`
- State: `planned`
- Evidence: `fixture; no commit`
- Next: `/start-impl docs/impl-guides/closure-impl-guide-20260802-1230.md`
