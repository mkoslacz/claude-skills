# Portable admission provenance, Codex tier calibration and hunt surfaces

Branch `repair/cycle-bootstrap-gates-routing`, continuing from `c242e45`. The hunt-surface repair is
`da50803`; this record covers it and the commit that carries the other two repairs. Codex's
recheck evidence is outside the repository, in
`~/.local/share/plumbrule/delivery-evidence/toolkit-c242e45-recheck/`, and is quoted here, not
reproduced.

## 1. A committed admission is read as history, not re-admitted

**Measured failure.** A `git clone --no-local` of `c242e45`, with no alternates, fails
`tests.test_report_content_contract_2.DirectProtectedAdmissionInVerificationReportsTests`
(18 tests, 10 failures, 298.7 s). Nine committed verification reports name 24 writer `final_head`
commits. Those are agent-worktree heads that no ref keeps. The historical read re-ran
`protected_runtime_record.validate_record` → `worker_terminal_record.validate_writer_provenance` →
`_commit_tree(final_head)`.

The same strict validator served every production reader of committed history:
- `round_close._guide_links`, which serves resume, repair-preflight and the terminal owner;
- reader-evidence reuse;
- measurement corrections;
- committed historical attestations;
- closing outcomes;
- terminal ledger projection.

The defect predates `60f3bed`. An earlier local fetch of five pruned objects (2026-09-29 ≈01:50,
`toolkit-c242e45-handover/`) only recovered evidence. It fixed no clone and no later `gc`, and
nothing depends on it any more.

**Rule.** `tools/worker_terminal_record.py` `CommittedReport(path, data, at)` is a reader's claim,
and `committed_report_errors` either proves it from Git or names why not.

What the claim requires:
- The parsed bytes are the one `100644` blob at that path in the commit `at` resolves to.
- The path was added exactly once (`--full-history --no-renames --diff-filter=A`) with those bytes,
  and they have not changed since.
- The blob occurs in no other commit (`--find-object`, `--root`, `--diff-merges=remerge`, so also
  not in a merge commit that created it itself), so the report was not rewritten, copied or moved.
- The report carries the record's canonical JSON.
- The repository has no shallow boundary and no grafts file. That is local history-shaping state
  that no clone of the commit carries. Replace objects are already excluded by
  `--no-replace-objects`.

When the claim is proven:
- Checks that stay:
  - every receipt field (schema, terminal state, closeout, collector status, cards, paths);
  - every base tree and base→admitted ancestry;
  - the common origin and the exact base→admitted union;
  - rows without receipts and the dispatch binding.
- Heads re-read: a writer head reachable from the proven commit is re-read (tree, ancestry, exact
  paths, produced blobs).
- Heads recorded, not re-read: an isolated head is recorded, and blob attribution skips its paths.

An unproven claim gets the strict check, and its error names the reason.

This context never makes an admission fresh. It relies on the strict check the report passed when
it was published, which the staged gate runs over a staged-new or staged-modified report because
such a report cannot prove the claim.

| Reader | Mode |
|---|---|
| test corpus reader; `round_close._guide_links`; `reader_dependencies`; `durable_projection` (at its explicit commit); `round_evidence` measurement corrections; committed `reader_adjudications` attestation; `terminal_owner` | committed-report claim |
| `report_preflight` drafts, publication and envelope binding; `produce_record`; CLI `--validate`; `round_evidence` generate, collect and readiness; `collect_receipts` | strict, no claim |

The contract paragraph is in `references/report-draft-preflight.md`, under "Committed admissions
read as history".

## 2. A contract-derived Codex tier collapse passes only with bound evidence

**Measured failure.** The Asystent successor wave 2 is IMPL-135 `standard` (Agent 2) and IMPL-134
and IMPL-136 `economy` (Agent 3). Both were launched through `codex_wave` (app-server) at
`gpt-6-luna/max`, which the contract's GPT-6 column resolves for both tiers. `tier_honouring check`
exits 1 with two mismatches: "the plan's tiers collapse". Its only exemptions were:
- a native `codex-native-binding-v1` calibration;
- an `operator pair:` reason prefix, which was forgeable.

**Evidence now recorded.**
- `codex_wave` builds each agent's `codex-launch-calibration-v1` object: tier, profile, model,
  effort, the contract's Git blob and the catalogue's sha256.
- It appends `Launch calibration SHA256: sha256:<digest of its canonical JSON>` after the brief,
  outside the pinned `full-prefix`. The line therefore travels in the launched prompt, which Codex
  writes into the rollout.
- `round_evidence.declare` writes the identical object, and admits the binding only when it binds
  exactly that object.

**Reader** (`launch_preconditions.verify_codex_launch_calibration`, reached through
`tier_honouring.compare`). It runs only for rows that collide across tiers.

Launch identity, all checked against the rollout the manifest binds:
- `cwd` equals `--cd`;
- the prompt is byte-equal to `--prompt`;
- there is exactly one turn, equal to the manifest's `turnId` when the manifest records one
  (`codex_wave`'s does; a direct `codex_thread` record does not);
- every `turn_context` carries the declared pair;
- the first event is after `declared_at`;
- `git.commit_hash` equals the calls base.

Binding to the plan and the wave:
- the declaration's guide is the checked guide;
- the plan's cards equal the calls entry;
- the calls argv equals the declaration argv.

Contract candidates are the toolkit commits whose worker protocol hashes to the digest in the
rollout prompt, **committed no later than the rollout's first event**.

How the contract is chosen:
- **Prompt-bound calibration:** its contract must be a candidate and is the only one resolved. The
  catalogue must hash to the prompt-bound digest.
- **Any other entry**, including a typed object the prompt does not bind and the pre-change Asystent
  records: every candidate contract must resolve the tier to the same pair.

The re-resolved pair must equal both the declared pair and the launched pair.

Refusals:
- Every failure is a named `calibration refused: …` note.
- Malformed, undecodable or too deeply nested evidence is a named refusal in the calibration and
  operator-pair readers and in the declaration, label and native-record readers they share.
- An `operator pair:` reason never exempts a Codex row. On a Claude row it exempts only when the
  launch call in `calls.json` carries the same reason and pair.

**Real evidence.** A read-only copy of the Asystent records, the real guide and the rollouts under
`~/.codex/sessions` give `tier_honouring check --json` exit 0, with both rows `agree`. The note on
each row reads `calibrated (legacy: catalogue not digest-bound; contract by protocol-digest unanimity
over 22 commits/6 contracts up to the launch)`.

The gap that note states is real. Those records carry no catalogue digest and no contract binding,
so the effort half ("max is Luna's strongest") rests on a catalogue whose only bound is
mtime ≤ `declared_at`.

**Routes.**
- **Native:** `codex_native` is unchanged. A public regression drives an equal economy/standard
  pair to `agree`, and a forged declaration to refusal.
- **Direct `tools/codex_thread.py` writer launch:** it now retains the record its launch context
  names, the same `{threadId, path, status, children}` manifest that `codex_wave` writes. It uses
  exclusive create, creates the directory first, and refuses before dispatch if the record exists.
  `record_launch` declares one agent per declaration, so a tier check on this route never compares
  two tiers. This boundary predates the repair.
- **`tools/codex exec`:** refused by the reader. The route has no rollout-bound record.

## 3. Hunt brief surfaces (`da50803`)

`validate_hunt_brief` refused one agent's own nested entries (`src`, `src/parser.py`) as a shared
surface. Overlap is now refused only between different owners, and a repeated agent name is refused
first.

## Independent review

A bounded three-lens review ran over the combined patch, with each finding verified by a separate
skeptic. It confirmed nine findings. All nine are fixed; eight have a regression that fails with its
fix reverted, and the docstring correction has none:

| Lens | Finding | Fix |
|---|---|---|
| Provenance | A report re-added through a merge bypassed rule (e) | `--full-history` |
| Provenance | A shallow clone or a grafts file established a rewritten report | Refused |
| Provenance | `log.showRoot=false` hid a root-commit copy | `--root` |
| Tier | The declaration's editable `contract_blob` chose the contract | Prompt binding |
| Tier | A catalogue digest recomputed after the fact passed | Prompt binding |
| Tier | Candidates were not bounded in time | Rollout first event |
| Integration | A missing record directory reported a paid turn as blocked | Directory created before dispatch |
| Integration | Malformed evidence produced a traceback | Named refusal |
| Integration | The `tier_honouring` docstring disagreed with the code | Docstring corrected |

One further claim was refuted: that refusing a pre-existing record before dispatch broke a
documented redirect pattern.

A confirmatory re-run of the original reproductions against the fixed tree closed all nine and found
two more fail-closed defects, both fixed with revert-checked regressions:
- a copy of a report whose original a merge commit itself created was accepted (now
  `--diff-merges=remerge --no-patch`);
- JSON nested too deeply in a catalogue, `calls.json`, a declaration or a record raised
  `RecursionError`, and a non-UTF-8 `calls.json` crashed the operator-pair reader.

## Trust boundaries that remain

- The committed-report context trusts that the report passed the strict check when it was
  published. A report committed around the staged gate with invented, unreachable writer heads
  would have those heads recorded, not re-read. Its claimed paths are still bound to the real
  base→admitted diff.
- The rollout is the runtime-written anchor, but it is an unsigned local file the reader opens at
  the path the manifest names. Rewriting the rollout, the record, the declaration and `calls.json`
  together can still forge a calibration. The native route shares this trust.
- The candidate time bound compares with toolkit committer dates, which a commit's author sets. A
  rebase that pushed a disagreeing pre-launch commit past the launch could admit wrongly. The toolkit
  history shows none today.

## Not measured live

No paid launch was made. Neither a Codex wave with the new prompt binding nor a hunt with a brief
has run on a real runtime. The Asystent reading is of its existing records only.
