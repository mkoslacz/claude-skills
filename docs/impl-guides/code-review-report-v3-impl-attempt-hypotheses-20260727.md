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

## Round 2

## Workstream E — case projection

- **Attempt:** `attempt_v3_wse_20260727`
- **Cards:** IMPL-11
- **Cases:** `case_373ae0f84de280040b83386e`
- **Hypothesis ID:** `hyp_ddd12a8bb86d36a7`
- **`hypothesis_digest`:** `sha256:ddd12a8bb86d36a70bf65cc2f4c698e0bc8fd4562deb67cac055c9a45199e2cc`
- **`root_cause_digest`:** `sha256:1ce45e8ba8be7b38d69ce4a2a286de1d10db7f45c7257dcdaed23cafb0f60202`

**Hypothesis**

Add a read-only projection module and one `project-cases` CLI subcommand that returns, per case, the current outcome, the attempt count, the attempt list with hypothesis ID, hypothesis digest, root-cause digest and evidence state, the earliest observation with its artifact/run/ref, and the most recent ingress match verdict; then wire the four blocked report columns to that command as their stated source. It appends nothing and takes no writer lock.

**Root cause**

The graph already records all three values -- attempts per case at lineage/model.py:1054, the earliest observation, and the ingress match verdict -- and nothing projects any of them back out. `lint` returns aggregate counts and `resolve` returns case_ids. Four documented report columns are therefore unfillable at once: impl-verify's Attempts column and its three-attempt scoping escalation, the first-observed column in the redo-code-review, ux-review and conversion-review delta reports, and the saved-report Match verdict, which ingest-review returns only after the artifact is hashed so it can never reach a file. IMPL-18 of the previous guide was dropped for exactly this reason. The missing thing is one read-only projection command, not four per-consumer workarounds.

## Workstream F — contract tests

- **Attempt:** `attempt_v3_wsf_20260727`
- **Cards:** IMPL-12, IMPL-13
- **Cases:** `case_0ffc4d4065ef030abdf3e65b`, `case_2646a34f54ab730a65e91c82`
- **Hypothesis ID:** `hyp_c9c40795f74074c0`
- **`hypothesis_digest`:** `sha256:c9c40795f74074c0146af8adc9a82a96f69ddac8f5689d15ce1b2ef4f0add9cc`
- **`root_cause_digest`:** `sha256:91772031a4340f1bdd434ec3976e643bf2c3dfeaf62725f794d45a0febd54306`

**Hypothesis**

Pin by exact-string assertion the two contract surfaces that carry the most weight and have no coverage: the routing preflight's detected states and their actions, the out-of-pipeline movement section by name with its one-head/several-heads/any-other-stale distinction, each of the nine graph-touching skills asserted individually for both its routing invocation and its STALE_CODE_HEAD carve-out line, and no skill restating the procedure instead of pointing at it. Add an end-to-end test of the attemptless integration path: lagging current_refs, an attemptless manual_hotfix with its integration run and receipt, current_refs advancing, a previously stale re-review preflight returning complete, and no case outcome changed and no attempt created.

**Root cause**

Coverage was allocated by when the tests were written rather than by what carries weight. The ingress headings and the merge phrasing are pinned by exact-string assertions, while the routing preflight -- about 130 lines wired by name into nine skills and the headline change of 1.14.0 -- has none, and `grep -rln 'Routing preflight|Out-of-pipeline|STALE_CODE_HEAD' tests/` returns nothing. The attemptless integration branch at lineage/model.py:1153 and :1202 is the documented and only route back onto the graph after out-of-pipeline work, was exercised for real twice during this project, existed at v2, and is untested.

## Round 3

## Workstream G — deferred cross-file integration

- **Attempt:** `attempt_v3_wsg_20260727`
- **Cards:** deferred DoD items of IMPL-3, IMPL-4, IMPL-5, IMPL-6, IMPL-7, IMPL-9, IMPL-11
- **Cases:** `case_2190d1fac61ab01e3754eb7e`, `case_373ae0f84de280040b83386e`, `case_8649476f85e85e6bd722eb35`, `case_cbc040022b42b4ea238c4a39`, `case_dd63e4b49cd1fd1df53548cf`, `case_fc74fd0276d61a22b0baf5e2`, `case_fcbca89741168f5c346e6e68`
- **Hypothesis ID:** `hyp_419db5fd36bd8d08`
- **`hypothesis_digest`:** `sha256:419db5fd36bd8d08dee92223ae793252fb3fdb873076faa4f2a73b5999ea3f06`
- **`root_cause_digest`:** `sha256:0d37d53a4baf7d10371a3b33a6a6d79434114fa7d417e667d0efead574c8fad4`

**Hypothesis**

Apply the cross-file changes each Round 1 and Round 2 workstream was fenced out of by file ownership, in one sequential pass: bind the reference's locator, merge-source-bytes, explicit-frontier, snapshot-exclusion, writer-authority and movement paragraphs to the code that now exists; give the generic writer's new refusal, the record-integration route and the project-cases read path their instructions in the skills that must call them; and re-export the new public names. A DoD checkbox left unticked because its file belonged to another agent is not a smaller obligation than one left unticked because the code was hard.

**Root cause**

The round was parallelized by exclusive file ownership, which is what kept four and then two agents from colliding, but every card whose behaviour is described in a file another workstream owned could only report the required text instead of writing it. references/lineage-v4.md alone was named by four cards across both rounds. The result is a tree where the code is correct and the documents that define it still describe the code that was replaced -- including the movement procedure that this very run executed twice, which now instructs a command the writer refuses.
