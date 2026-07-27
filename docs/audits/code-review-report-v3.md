# Code Review — Full Audit v3 (Delta)

## Audit metadata
- **Date:** 2026-07-27 09:10:00
- **Branch:** `main`
- **Commit:** `0d3d3d9` — feat: legal-review skill; conversion-review scores money only and gains artifact-maturity modes (working tree uncommitted beyond it)
- **Audited head:** `sha256:535dcf5439cd31e5438b92dbccd43fa47ce8004c9ba9f9d7fc5a800ab0f106ba`
- **Previous audit:** v2 from 2026-07-26 (head `sha256:8a1d389e…`)
- **Reviewer:** Claude (redo-code-review skill)
- **Toolkit version:** 1.14.0

## Reviewer independence — read this before the numbers

Two departures from how this skill is meant to run, both of which bias the
report in a knowable direction:

1. **Not a fresh session.** This ran in the same session that assessed the
   chain-lineage guide and then wrote the 1.14.0 routing fix. Prior context
   about the markdown layer is therefore in play.
2. **Findings 10–13 include my own work from minutes earlier.** The routing
   preflight's missing movement route and its test gap are defects in text this
   same session authored. They are reported because they are real, not because
   the audit rediscovered them independently — an independent reviewer might
   rank them differently, and nothing here should be read as an external check
   on that change.

The nine carried-over findings are unaffected: they live in `lineage/`, which is
byte-identical to v2, and four of them were re-demonstrated by executing the
tooling rather than by reading it.

Sequential review, not the parallel-agent strategy this skill prescribes for
>10 source files — agent use was not authorized in this session.

## Change Dashboard

### Severity breakdown

| Metric             | v2 | v3 | Delta | Trend |
|--------------------|----|----|-------|-------|
| Critical           | 3  | 3  | 0     | →     |
| Medium             | 5  | 7  | +2    | ↑     |
| Low                | 1  | 3  | +2    | ↑     |
| **Total findings** | 9  | 13 | +4    | ↑     |

### Overall trend

**Stable-to-degrading.** Nothing was fixed; the count grew. But the growth is
almost entirely audit depth and new documentation surface, not new broken code —
`lineage/` did not change at all between v2 and v3.

### Flow of statuses

| Status                | Count | Findings |
|-----------------------|-------|----------|
| Verified resolved     | 0     | no attempt, no verification event exists in the graph |
| Not observed          | 0     | — |
| Improved              | 0     | — |
| Persists              | 9     | CR-A01…CR-A09 — all nine, at the same locations |
| Worsened              | 0     | CR-A09 is arguably worse-worded but its severity is unchanged |
| Regression            | 0     | — |
| New (in new code)     | 2     | CR-A10 (attempts projection), CR-A11 (routing untested) |
| New (in old code)     | 2     | CR-A12 (attemptless integration untested), CR-A13 (`case_ids` constraint) |
| Removed w/code        | 0     | — |

### Additional metrics

| Metric                              | v2  | v3  | Delta |
|-------------------------------------|-----|-----|-------|
| Files in canonical snapshot         | —   | 126 | basis differs from v2's "46 analyzed"; not a comparable delta |
| Areas OK                            | 15  | 14  | -1    |
| Areas needing improvement           | 5   | 6   | +1    |
| Areas with problems                 | 4   | 4   | 0     |
| Tests passing                       | 68  | 68  | 0     |
| Branch coverage (changed files)     | N/A | N/A | quality tooling not configured |
| Mutation score                      | N/A | N/A | — |
| Fix rate (fixed / previous total)   | —   | 0%  | 0 of 9 |
| Regression rate                     | —   | n/a | nothing was ever resolved |
| New code defect rate (new-in-new)   | —   | 15% | 2 of 13 |
| Audit depth gain (new-in-old)       | —   | 15% | 2 of 13 |

---

## Summary

Nothing from v2 was fixed, and that is the correct expectation rather than a
disappointment: every v2 finding but one lives in `lineage/`, the work since v2
was deliberately markdown-only, and the guide driving it forbade touching that
code. The fix rate of 0% measures scope, not neglect.

What did change is that four of the nine are no longer inferences from reading
code — running the tooling to record this audit's own prerequisites exercised
them directly. CR-A01 was demonstrated by appending an integration event through
the generic writer; CR-A05 by supplying an unverified `document_ref`; CR-A07 by
having to restate `.git` and `.review-lineage` by hand; CR-A09 by discovering
that `impl-guide`'s prescribed order fails against the model.

The four new findings share one shape with two already in Known Issues: **the
graph records data that no read-only command projects back out.** Attempts per
case now joins the ingress `Match` verdict and first-observed. Three instances
is a pattern, and it is the cheapest high-value code card available.

The largest risk is not in the list. Nine cases have stood open across two
audits with **zero attempts** ever recorded, and the ledger's first attempt-like
event is this audit's own movement record.

## Findings (sorted by severity)

| # | Area | Severity | Status | Location | Problem | Recommendation |
|---|------|----------|--------|----------|---------|----------------|
| 1 | 5 Security / 21 Output validation | ❌ crit. | Persists | `lineage/model.py:2123-2124`, `lineage/cli.py:212-214` | Generic `append` still blocks only `verification_recorded`. Every other privileged event — `project_registered`, `repository_registered`, `review_ingested`, `review_merged`, `artifact_registered`, `integration_recorded` — is hand-writable. **Demonstrated this run:** the movement record's `run_recorded` and `integration_recorded` were both written through the generic writer. | Reserve each provenance-establishing event for a dedicated writer, as `impl-verify-record` already is. Add a rejection test per event type. |
| 2 | 14 Concurrency | ❌ crit. | Persists | `lineage/ingress.py:300-313` | `root_review_preflight` validates the caller's frontier, then `graph_heads(root)` is re-read and the append proceeds against whatever is current. An event landing in between is silently accepted instead of returning `stale`. | Carry the preflight-validated frontier into the CAS append; make init + ingest one locked transaction. Add a deterministic race test. |
| 3 | 15 Data integrity | ❌ crit. | Persists | `lineage/ingress.py:304-321` | `init_ledger()` runs before `_prepare_case_operations()` validates the findings. A malformed finding list returns `appended: false` while leaving `project_registered` and `repository_registered` behind. | Validate every case operation before any write, or journal init + receipt atomically. Assert malformed input leaves `GENESIS`. |
| 4 | 15 Data integrity | ⚠️ med. | Persists | `lineage/ingress.py:262`, `lineage/cli.py:242` | `expected_graph_heads` still defaults to `GENESIS` in the public `ingest_review` signature, and the CLI supplies `request.get("expected_graph_heads", "GENESIS")`. The preflight requires it (`:179-183`); the ingest entry point does not. | Require an explicit non-empty frontier at every entry point; add a no-write test for the omitted field. |
| 5 | 5 Security / 15 Data integrity | ⚠️ med. | Persists | `lineage/ingress.py:178`, `:515` | `document_ref` is only syntax-checked; nothing binds its embedded revision to the admitted ref set. **Demonstrated this run:** the movement receipt's `document_ref` names `@sha256:535dcf…` and no check compared it to anything. | One canonical locator parser; require the locator's repo and revision to equal the admitted source ref. |
| 6 | 5 Security / 21 Output validation | ⚠️ med. | Persists | `lineage/ingress.py:404-406`, `:561-566` | Merge verifies source digests already recorded in the graph but never re-reads the raw local bytes of the source reports. A changed report merges under its old declared digest. | Require a source-artifact file map and verify each immediately before merge; add tampering-to-merge-blocked E2E coverage. |
| 7 | 7 Error handling / 15 Data integrity | ⚠️ med. | Persists | `lineage/snapshot.py:56` | `values = DEFAULT_EXCLUSIONS if exclusions is None else tuple(exclusions)` — caller exclusions **replace** the mandatory `.git` / `.review-lineage` defaults. **Demonstrated this run:** both had to be restated by hand to snapshot with `docs/` excluded. | Union caller exclusions with the immutable defaults. Add a CLI E2E that writes report output and still verifies. |
| 8 | 20 Routing / 9 Maintainability | ⚠️ med. | Persists | `impl-guide/SKILL.md:162-166`, `start-impl/SKILL.md:521-525`, `impl-verify/SKILL.md:186-189` | Artifact finalization order is still contradictory, and `impl-guide`'s wording is now actively wrong: it prescribes `register-artifact` **then** `run_recorded`, but `_apply_artifact` resolves `run_id` and would fail. `start-impl` still requires the artifact digest "before writing any summary" — before the bytes exist. `impl-verify` names a digest but never binds raw bytes. **The executable order, confirmed by running it this session, is: run → register-artifact → dependent event.** | State that one order in all three skills verbatim, and add an executable docs/CLI contract test. |
| 9 | 20 Routing / 12 Observability | ⚠️ med. | New (new code) | `impl-verify/SKILL.md:429-431`, `lineage/resolver.py`, `lineage/cli.py` | The `Attempts` column instructs reading `cases[case_id]["attempts"]` "from the graph projection", but no CLI command or resolver response returns it — `lint` gives aggregate counts only, `resolve` gives `case_ids`. The author would have to parse event files or import `lineage.model` directly. Third instance of one defect: `Match` and first-observed are already in Known Issues for the same reason. | Add one read-only projection command (e.g. `project-cases`) returning per-case attempts, earliest observation and last ingress `match`. It closes three documented gaps at once. |
| 10 | 4 Tests & coverage | ⚠️ med. | New (new code) | `references/lineage-v4.md:197-330`, `tests/` | The routing preflight — ~130 lines of contract wired by name into nine skills, and 1.14.0's headline change — has no test coverage at all, while much smaller statements (ingress headings, merge phrasing) are pinned by exact-string assertions. `grep -rln 'Routing preflight\|Out-of-pipeline\|STALE_CODE_HEAD' tests/` returns nothing. | Pin the routing table's states and the movement section's name the same way the ingress headings are pinned, and assert every skill's carve-out line exists. |
| 11 | 4 Tests & coverage | 💡 low | New (old code) | `lineage/model.py:1153`, `:1202`, `tests/` | The attemptless integration path — `attempt_ids: []`, case-scope check skipped — has no test, yet it is now the documented route for out-of-pipeline movement and was exercised for real this session. The branch existed at v2 and went unflagged. | Add an E2E: attemptless `manual_hotfix` advances `current_refs`, unblocks a re-review, and closes nothing. |
| 12 | 15 Data integrity | 💡 low | New (old code) | `lineage/model.py:1197-1198`, `references/lineage-v4.md` | `integration.case_ids` must be non-empty even when `attempt_ids` is empty and nothing was repaired, so a pure movement record has to name cases it did not fix — while the contract's CAS section warns against attributing a target ref to an unrelated fix. The two rules pull against each other. | Allow an empty `case_ids` when `attempt_ids` is empty; until then the prose workaround (narrowest touched case + "movement, not repair" in `reason`) stands. |
| 13 | 7 Error handling | 💡 low | Persists | `lineage/cli.py:205` | Snapshot output is written directly by `write_text`. An invalid target raises an unstructured traceback and a partial write is possible. | Write a temp manifest and atomically replace; convert `OSError` to a structured result and test it. |

## Verified resolved since v2

None. The graph holds no verification event and no attempt, so no case is
eligible. Absence of a finding in this audit would not have been proof of a fix
either — only `/impl-verify` on a real attempt can produce that.

## Details per area

**1 Code Quality** — ⚠️ `lineage/` is disciplined, with named errors and
docstrings that state intent. The markdown layer grew ~800 lines this cycle; the
routing preflight is the densest prose in the repo and now carries three
overlapping "declined route" concepts (graphless, detached legacy, movement).
Watch for a fourth.

**2 Architecture** — ✅ The separation of artifact/run from case/observation/
attempt remains the design's strongest decision, and the movement route slotted
in without touching it: a ref-only event, no new authority.

**3 Duplication** — ✅ The one-procedure-invoked-by-name pattern held under
pressure this cycle. Adding the movement route required editing nine skills, but
each got one pointer line, not a copy.

**4 Tests & Coverage** — ❌ 68/68 pass, and the suite genuinely pins contract
prose. But coverage is allocated by history, not by risk: the ingress headings
are pinned while the routing preflight, the movement route and the attemptless
integration branch are not. Findings 10 and 11.

**5 Security** — ❌ Unchanged from v2. The trust model is the provenance
boundary, and findings 1, 5 and 6 all still permit misattributed authority.

**6 Performance** — ✅ Full re-projection on every resolve is O(events); at 8
events it is irrelevant and the design documents the choice.

**7 Error Handling** — ⚠️ Resolver statuses are deterministic and exit codes are
honest. Finding 13 is the remaining rough edge.

**8 Defensive Coding** — ✅ No unbounded retry, recursion or growth evidenced.

**9 Readability** — ⚠️ `lineage/model.py` is past 2000 lines with `_apply_*`
methods of 80+ lines each; `_apply_integration` is the worst. Not a defect, but
it is where the next bug will hide.

**10 Configuration** — ✅ No configuration surface beyond snapshot exclusions,
which is finding 7.

**11 DevOps** — ✅ Versioning policy followed: 1.14.0 bumped with a full
changelog entry.

**12 Observability** — ⚠️ Finding 9. The graph is a recording instrument with no
readout.

**13 Dependencies** — ✅ Standard library only. Unchanged.

**14 Concurrency** — ❌ Finding 2. The CAS design is sound; the ingress path
does not honour it.

**15 Data Integrity** — ❌ Findings 3, 4, 5, 12.

**16 File Size** — ⚠️ `model.py` 2100+ lines, `conversion-review/SKILL.md` and
`references/lineage-v4.md` both very large. Splitting the reference would break
the by-name invocation that just proved its worth; leave it.

**17 Quality Feedback Loop** — ⚠️ One command, no coverage or mutation tooling.
For a repo whose product is largely prose, the contract tests are the real gate
and they are unevenly aimed (finding 10).

**18 Prompt Quality** — ✅ Skills state procedures with checkable outputs.

**19 Context Management** — ✅ The portability rule (CLAUDE.md vs memory vs
vault) is applied consistently.

**20 Routing & Orchestration** — ⚠️ Materially better than v2: the routing
preflight closed the "refusal without a route" hole, and this cycle closed the
movement hole inside it. Findings 8 and 9 remain.

**21 Output Parsing & Validation** — ❌ Findings 1 and 6.

**22 LLM Costs** — ✅ Parallel-agent clustering is specified where it pays.

**23 Evaluation** — ⚠️ No eval harness for skill behaviour; the contract tests
are the proxy.

**24 Output Language** — ✅ English instructions, Polish operator prompts, as
documented.

## Quick wins

1. Union snapshot exclusions with the defaults — finding 7, a one-line change
   plus a test, and it removes a footgun every review flow steps on.
2. Require an explicit `expected_graph_heads` at the ingest entry point —
   finding 4, deletes a default that contradicts the preflight beside it.
3. Fix `impl-guide`'s finalization sentence to run → register — finding 8's
   cheapest third; the order is already proven executable.
4. Atomic snapshot write — finding 13.

## Strategic recommendations

**One read-only projection command.** Finding 9 plus two Known Issues plus the
dropped IMPL-18 column are all the same missing thing. `project-cases` returning
per-case attempts, earliest observation and last `match` would close four
documented gaps with one addition, and it is the only item here that unblocks
work already planned and abandoned.

**Narrow the generic writer.** Finding 1 is the audit's oldest critical and the
one whose exploit is a typo, not an attack. `impl-verify-record` already shows
the shape.

**Aim the contract tests at the contract's load-bearing parts,** not at the
parts that happened to be written when the tests were.

## Tech debt

- `lineage/model.py` will need splitting before the next feature lands in it.
- Three "declined route" concepts now coexist in the routing preflight; a fourth
  will make it unreadable.
- Nine cases, two audits, zero attempts. If the next cycle also ends with no
  attempt, the graph is documentation rather than a control.

## Audit statistics

- Files in canonical snapshot: 126 (`.git`, `.review-lineage`, `docs/audits`,
  `docs/impl-guides` excluded — the same exclusion set v2 used, for comparability)
- Areas reviewed: 24 · OK 14 · needs improvement 6 · problems 4
- Tests: 68/68 passing · `./install.sh` clean · `lint` complete
- `lineage/` unchanged from v2: `git diff --stat -- lineage/` empty
- Four v2 findings re-demonstrated by execution rather than reading

## Suggested CLAUDE.md Updates

### Known Issues Updates

**ADD** (persists at ≥ medium across two audits):
- Generic `append` still writes every privileged event except verification
  closure — critical, two audits open
- Ingress appends against re-read heads rather than the preflight-validated
  frontier — critical, two audits open
- `init_ledger` runs before finding validation, so malformed input leaves
  bootstrap events — critical, two audits open
- Artifact finalization order contradictory across the three pipeline skills;
  `impl-guide`'s version is not executable — medium, two audits open

**ALREADY RECORDED, now confirmed as one pattern:** the `Match` verdict,
first-observed and attempts-per-case gaps are three faces of a single missing
read-only projection command.

**RESOLVE:** none.

### Conventions That Worked

- **One procedure invoked by name, never restated.** Adding the movement route
  touched nine skills and stayed consistent because none of them owns a copy.
- **Immutable per-run artifacts.** Nothing had to be overwritten this cycle.

### Conventions That Were Ignored

- **"Every identifier one skill names is written by another."** Finding 9 is a
  fresh violation introduced in the same release that restated the rule.

### New Patterns to Document

- **A review pins the head; it never advances it.** Already added to Project
  Intelligence this session, alongside the movement route.

## Suggested Memory Updates

### feedback
- **Demonstrating a finding beats re-reading it.** Four v2 findings were
  confirmed this cycle not by inspecting code but by the audit's own setup
  tripping over them. **Why:** an executed path is evidence; a read path is an
  inference. **How to apply:** when a review must run tooling anyway, record
  what the tooling did as evidence rather than re-deriving it from source.
