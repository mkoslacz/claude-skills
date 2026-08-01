# `--active-backlog` — the detached total-routing companion

Read this only when the operator explicitly supplied `--active-backlog` to
`extended-code-review` or `redo-code-review`. Nothing here changes the ordinary
invocation: the report template, the read-only `## Open on the graph` section,
and ordinary source-only planning are untouched, and the normal run still ends
at the immutable report plus its detached ingress receipt.

`{producer}` below is the literal name of the invoking skill — the validator's
closed vocabulary is exactly `extended-code-review` and `redo-code-review`.

1. Require this review's ingress receipt **and** postflight `lint` to be
   `complete`. Read the receipt's exact `artifact_id`, `artifact_digest`,
   `review_run_id`, ingress `event_id`/digest, graph head, source ref set and
   `case_mapping`. The review Markdown is already immutable; never amend it with
   this later data.

2. At that post-ingress frontier, write
   `.review-lineage/pending/<artifact_id>.active-planning.request.json` using
   the normative `lineage-active-planning-set/v1` schema in
   `references/lineage-v4-ingress.md` (`## Active-planning set`). Set `producer`
   to `{producer}`, enumerate **every** current active case exactly once, and
   record for each row its source observation, measured target root (or explicit
   unavailability / external boundary), one disposition, and the required
   receipt. A local `current`/`stale` target carries its `measurement_ref_set`;
   do not claim a foreign target is current from this checkout, which stays
   unavailable until a fresh target review measures it. Resolve source, guide,
   attempt and ref facts from the command result — never by copying them forward
   from a prior report.

   Before writing anything under `.review-lineage/pending/`, apply the [shared
   graph-hosting staging rule](lineage-v4.md#consumer-staging) to the
   repository's `.gitignore`; it prevents the staging file from causing
   `GIT_TREE_DIRTY`.

3. Run the read-only validator into a pending result file:

   ```text
   python3 references/lineage-v4.py active-planning-set --root . \
     --request .review-lineage/pending/<artifact_id>.active-planning.request.json \
     > .review-lineage/pending/<artifact_id>.active-planning.result.json
   ```

   Read that exact JSON. Only if `status` is `complete`, copy its bytes without
   alteration to `docs/audits/active-planning-set-<artifact_id>.json`. A
   non-complete result is a failed detached projection, not a partial sidecar:
   preserve its diagnostic receipt under `.review-lineage/pending/`, leave the
   immutable report alone, and do not invoke `/impl-guide --active-backlog`.

4. The companion is an operational read-only projection — no graph authority, no
   registered source artifact, no guide source, no lifecycle writer. Pass its
   exact path only to `/impl-guide --active-backlog`; that later step revalidates
   the frontier and creates only source-bound guide partitions or explicit
   handoffs.
