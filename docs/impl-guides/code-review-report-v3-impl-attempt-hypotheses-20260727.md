# Attempt Hypotheses — artifact_v3_plan_20260727

Immutable statements bound into `attempt_started` events by `hypothesis_digest`
and `root_cause_digest`. Each digest is `sha256` over the exact UTF-8 bytes of
the corresponding paragraph below, with no trailing newline.

An additional attempt against any of these cases must change the hypothesis or
the root cause. A newer code head or a narrower case scope does not clear
`BLIND_RETRY_REQUIRES_NEW_HYPOTHESIS`.

## Workstream A — ingress admission

- **Attempt:** `attempt_v3_wsa_20260727`
- **Cards:** IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-5
- **Cases:** `case_c68a0318943ba1f644159199`, `case_90ded47282637a0fc9000cb4`, `case_cbc040022b42b4ea238c4a39`, `case_fc74fd0276d61a22b0baf5e2`, `case_2190d1fac61ab01e3754eb7e`
- **Hypothesis ID:** `hyp_d6ea80c53b418e60`
- **`hypothesis_digest`:** `sha256:d6ea80c53b418e60bf91d7af5c386a1f96f115e82e3218c76a6bb667c9451435`
- **`root_cause_digest`:** `sha256:d367a58c6d9bb3a9f386f65b064ba79c9b8abbb866c2c32b6942b64ca53d0f8e`

**Hypothesis**

Carry every ingress check through to the write it authorizes: thread the preflight-validated frontier into the CAS append instead of re-reading heads, make root initialization plus review ingest one atomic admission that validates all case operations before any write, remove the implicit GENESIS frontier default from the ingress entry point, bind document_ref's repo key and revision to the admitted ref set through one canonical parser, and re-read raw source-report bytes immediately before a merge instead of trusting the recorded digest.

**Root cause**

lineage/ingress.py validates against values it then discards or re-derives. The frontier is re-read from disk after preflight proved one (:304); init_ledger runs before _prepare_case_operations so a rejected ingress leaves bootstrap events behind (:304-321); expected_graph_heads defaults to GENESIS at the entry point (:262) while the preflight beside it demands it explicitly; document_ref is syntax-checked (:178) with nothing binding its revision to the ref set being admitted; merge compares declared digests to recorded ones (:404-406) and never opens the files. Every one is the same shape: a check whose result never reaches the write it was meant to authorize.

## Workstream B — writer authority and CLI surface

- **Attempt:** `attempt_v3_wsb_20260727`
- **Cards:** IMPL-6, IMPL-7, IMPL-8
- **Cases:** `case_fcbca89741168f5c346e6e68`, `case_dd63e4b49cd1fd1df53548cf`, `case_e137031a220fc3c7afc7d366`
- **Hypothesis ID:** `hyp_67224a054d93bf37`
- **`hypothesis_digest`:** `sha256:67224a054d93bf37e70a2e697a90431dedba65b15827c7cd0c5289195933c2ec`
- **`root_cause_digest`:** `sha256:799b4425d12dcb207c1798ba087a9399dccee120fbd218689298d6d73a4fd28d`

**Hypothesis**

Make the write surface enforce the authority and atomicity its prose already claims: give every provenance-establishing event type a dedicated writer that verifies its external evidence immediately before the append and have the generic append refuse each one by name, permit an empty integration case_ids exactly when attempt_ids is empty so an attemptless movement need not name a case it did not repair, and make the snapshot manifest write atomic with structured failures.

**Root cause**

lineage/model.py's append_event rejects exactly one event type, verification_recorded (:2123-2124), so every other provenance-establishing event is hand-writable through the public append CLI with no external proof; model.py:1197-1198 forces an integration to name a case even when nothing was repaired, contradicting the CAS section's own warning against attributing a target ref to an unrelated fix; lineage/cli.py:205 writes the manifest with a direct write_text, so an invalid target raises a traceback instead of the structured status this CLI returns everywhere else. All three are the same defect class: a rule the module states but does not enforce, or enforces against itself.

## Workstream C — snapshot exclusions

- **Attempt:** `attempt_v3_wsc_20260727`
- **Cards:** IMPL-9
- **Cases:** `case_8649476f85e85e6bd722eb35`
- **Hypothesis ID:** `hyp_57805fb23268e36f`
- **`hypothesis_digest`:** `sha256:59ada16405421e39be8048d8d075e4a6e2f076a5b513c901dedda209f870f027`
- **`root_cause_digest`:** `sha256:791f66ff1ceb64c950f595a317932d55c6a35503430e2b460a04e72497816325`

**Hypothesis**

Always union validated caller exclusions with DEFAULT_EXCLUSIONS rather than replacing them, and add generated Python bytecode to the defaults.

**Root cause**

lineage/snapshot.py:56 reads `values = DEFAULT_EXCLUSIONS if exclusions is None else tuple(exclusions)`, so any caller that passes an exclusion silently drops the mandatory .git and .review-lineage protection. Every documented review flow passes --exclude docs/audits, so every one of them is affected.

## Workstream D — skill instruction order

- **Attempt:** `attempt_v3_wsd_20260727`
- **Cards:** IMPL-10
- **Cases:** `case_800bf52e2ea77617c8e0ac57`
- **Hypothesis ID:** `hyp_a4d63dbfca692481`
- **`hypothesis_digest`:** `sha256:328198a9d9168398ef516081d53112937a8eba3a58dec97c8b958b402bc5a788`
- **`root_cause_digest`:** `sha256:e703b066fed965d26057d5e88dda92dcb0b2897471972401a630f44e3f856df1`

**Hypothesis**

State the one artifact finalization order that actually executes -- preflight, finalize bytes, record run, register exact bytes on the next frontier, dependent events, lint/resolver postflight -- once in references/lineage-v4.md, and have all three pipeline skills quote it instead of restating three mutually inconsistent versions; add raw-byte binding to impl-verify's verification artifact.

**Root cause**

The order was never written down in one place, so each skill's local wording drifted independently: impl-guide/SKILL.md:162-166 registers the artifact before the run it resolves and cannot execute, start-impl/SKILL.md:521-525 hashes bytes before they are written, impl-verify/SKILL.md:186-189 orders correctly but never binds raw bytes. Three copies of a procedure with no single source is the root cause; the contradictions are its symptoms.
