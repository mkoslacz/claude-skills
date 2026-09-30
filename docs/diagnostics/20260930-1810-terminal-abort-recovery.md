# Recover one admitted terminal owner after a native abort

Baseline: `c2d4cb012776a6545e56cf4d87a5f5d6a74d3610`. This direct toolkit repair preserves
T-01/F-01 and does not introduce a new implementation attempt or close a consumer finding.

## Observed failure

Asystent's report correction succeeded at `30fad85930f3bd4a793a550256889e4f11f5967b`.
Its controller then supplied `--timeout 60` to a Codex terminal owner. This was an execution
deadline, not the detached caller wait used by the Claude route. The owned app-server closed;
native owner `01a0f2e8-0ed6-7843-836a-8e3e09316ba2` records one task start and
`turn_aborted/interrupted`, with no `task_complete`. The short deadline was an execution mistake.
The separate toolkit defect was an undifferentiated "has not completed" diagnosis and no public
bounded transition out of the admitted abort.

The later consumer HEAD `af5137e63a6d09b0c562bef336e56d88cd89da8d` only changes continuation
documentation. Moving that checkout backwards or rewriting the original admission is unnecessary.

## Change and invariants

- `terminal --status` reads the original native evidence before publication/HEAD checks. Native
  completion and an explicit single-turn abort are distinct. Pending is only a diagnostic when
  the recorded PID, executable/arguments and process birth match a live transport observation;
  absent or ambiguous liveness is unknown. Neither pending nor unknown permits recovery.
- `terminal --context NEW --recover-aborted OLD` validates the original context, transported call,
  historical toolkit route, exact native identity/turn, protected admission, payload and source
  bindings. Original files stay unchanged. Original calls can name the original toolkit checkout;
  this exception requires a verification call bound to that exact toolkit, not an arbitrary CLI.
- The same semantic terminal instruction and exact source inventory must reconstruct. All bound
  originals retain their committed bytes. A changed HEAD must descend from the original and may
  only change unbound `CLAUDE.md`, `docs/context/*.md` or `docs/handover/*.md`; current clean HEAD
  and current writer integration proof remain mandatory. Code, acceptance, budget/card or source
  drift refuses. The hosting orchestrator may be fresh; the aborted owner cannot host its own retry.
- One exclusive claim is written in the original protected evidence directory before launch.
  Claim and retained evidence hashes are rechecked at launch, admission and collection. The fresh
  context gets a new native owner and admission through the ordinary protected transport. Original
  output conflicts, duplicated recovery, continued/forked/delegated history and recovery of a
  replacement refuse. The reservation remains consumed after a failed replacement.
- Failed-run cost is bound into the replacement's envelope and immutable ledger. The ordinary
  receipt records both launches and the retry; its bytes/time remain the replacement's values.
  The prior native snapshot, with explicitly incomplete billing and unavailable money, is a separate
  cost breakdown. Projection verifies the embedded envelope hash and event accounting; removing the
  prior section while merely rebinding the ledger digest refuses. This is not a cryptographic
  signature against an actor fabricating an entirely new admission and receipt.

The ownership/admission fixtures cover actual subprocess timeout and closure, abort, one successful
replacement, completion before disconnect, live-pending and lost transport, dirty/current HEAD,
changed product/subject, wrong identity, malformed evidence, duplicated recovery, repeated abort,
and preserved BOUND 2/2 with IMPL-142 blocked. No paid model turn is needed for these tests.

## Validation and delivery boundary

Read-only validation of the retained real Asystent case authenticates its original admission and
the semantic equality of `30fad85` and `af5137e`. No recovery claim, new owner or consumer ledger
was created. Targeted and full gate logs live outside the repository under
`~/.local/share/plumbrule/delivery-evidence/toolkit-terminal-abort-recovery-20260930/`.
The toolkit is delivered through its ordinary staged dispatcher and mandatory local gate.
An account-free fake runtime is protocol evidence, not a completed live Asystent attestation.

The separate local memory failure was a missing `brain_memory_session_quality_python` config key.
The fallback Homebrew Python lacked PyYAML; the existing `~/.claude/skills-runtime/bin/python`
already had Python 3.14.5, PyYAML 6.0.3 and SafeLoader under `-I`. Only that documented config key
was added with a backup. No installation, hook rewrite, MCP enablement or global toolkit activation
occurred. The public doctor now runs real validation without an environment override; the old
17:30 note's missing `## Cel` is a separate content error and was not silently rewritten.

## Consumer continuation after independent review

1. Keep Asystent at its actual clean current HEAD; do not reset to `30fad85`. Independently check
   this candidate and register its scoped use prospectively using the consumer's existing rules.
   Do not alter historical pins or original terminal evidence.
2. Collect current writer/integration evidence through public `round_evidence.py capture/collect`.
   Retain original product writers; extend or replace the previous cumulative integration capture
   with one covering the actual current documentation. Do not merge overlapping integration ranges
   or hand-author receipts. Verify `admitted_probe` through the current HEAD before a paid owner.
3. Prepare a fresh external terminal context following the public contract. Preserve the same
   root, guide, verification, input ledger and outcomes. Set current `expected_base`, actual hosting
   owner, current collection paths and unused record/calls/output paths. Do not copy the old
   `protected_dispatch`, generated prompt, admission or recovery claim.
4. Run the exact public recovery route (outer tool waits may yield; the execution bound remains):

   ```bash
   python3 <checked-toolkit>/tools/round_close.py terminal \
     --context <fresh-current-terminal-context.json> \
     --recover-aborted /Users/botmateusz/.local/share/plumbrule/delivery-evidence/asystent-c2-metadata-recovery-20260930/terminal-context.json \
     --timeout 3600
   ```

5. Collect that fresh context after a completed return or unchanged staged-gate refusal. Confirm
   the immutable ledger, independent admission, extra failed cost, Goal handoff and clean checkout.
   If the replacement also aborts, preserve that evidence and stop; it cannot receive another retry.

Asystent remains 2/2 exhausted, IMPL-142 blocked, 15 open refs and sweep 77/78. This toolkit repair
does not publish its BOUND attestation, grant attempt 3, mark a card verified, close IV-01, activate
globally, push, enter beta, use real data or deploy.
