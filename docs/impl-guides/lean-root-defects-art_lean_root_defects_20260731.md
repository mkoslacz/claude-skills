# Implementation Guide — Lean-root defects (code review v8)

- **Source:** `docs/audits/code-review-report-v8.md`
- **Generated:** 2026-07-31
- **Severity filter:** low
- **Toolkit version:** 4.0.0

## Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`; initiative `N/A`
- **Planning run / guide artifact:** `run_lean_root_plan_20260731` / `art_lean_root_defects_20260731`
- **Based on:** source artifact `art_code_review_v8_20260731` at digest `sha256:33d0527edf10c67fbd8abddb6286feb1ae90a79cd35672dc9718d277bcf42196`, producing run `run_code_review_v8_20260731`, exact ref set `[{repo_id: repo_claude_skills, component: toolkit, head: git:b135439435504a1935a71edcb1bb5c7fac4d5065, tree: git-tree:f818d5adb2d0230ba1c6a9c86657689da814f8cd, content_digest: sha256:fe83035dc19cad136452435f6adb8045cc886e463d15c0dc8783535e35e06f3d}]`; graph frontier `evt_34abea1fac9d388997074176`.
- **Cases:** `case_9e12a41ba2267f5108723c20`, `case_2ac682b7662ff5255ffe70a0`, `case_70f57735fc7ab85112f5c53b`, `case_170425e9b3198680a10fbacd` — each card below names exactly one; each workstream's attempt scope is the union of its cards' cases.
- **Authority:** this immutable plan is not an attempt, integration, verification, merge, deployment, or live proof.

## Semantic retrieval
- **Semantic summary:** The lean review-lineage root refuses every documented review ingress because the shared recipe stages its request inside the working tree that admission requires to be clean, and alongside it the CLI lets `OSError` escape its five-status contract and carries two load-bearing refusals in more than one copy each; planned from code review v8 over areas 3 and 7, with nothing implemented yet.
- **Delivery state:** planned — this guide is not implementation, verification, merge, or deployment evidence.
- **Source provenance:** `docs/audits/code-review-report-v8.md` at commit `b135439435504a1935a71edcb1bb5c7fac4d5065`
- **Retrieval terms:** clean-tree admission refusal, caller-written staging directory, GIT_TREE_DIRTY on ingress, CLI exit-status contract, OSError escaping main, divergent-frontier refusal duplication, lean lineage root

---

## Workstream A — Ingress staging conflict

**Attempt:** `attempt_lean_ingress_staging`
**Hypothesis ID:** hyp_4b838bbdec1e603e — sha256:4b838bbdec1e603e4acf015976af6c243293dd6cf18f41e007ff703803c86206
**Root cause digest:** sha256:3b5d45b16cef3bfa609b4e9984b38b40ad6505809ed56bca8d53e5cce0e74d18

**Hypothesis:** Ignoring the caller-written staging directory in git removes the only reason a documented ingress dirties the tree, so every recipe that stages there admits without a clean-tree refusal.

**Root cause:** The lean cutover deleted the 555 files it had tracked under .review-lineage/pending/ but never added an ignore rule, so staging that used to be tracked history became an untracked path that the new clean-tree admission counts as dirt.

### IMPL-1: Ignore the caller-written staging directory

**Source:** docs/audits/code-review-report-v8.md#1
**Case ID:** `case_9e12a41ba2267f5108723c20`
**Source artifact:** `art_code_review_v8_20260731` at `git:b135439435504a1935a71edcb1bb5c7fac4d5065`
**Severity/Priority:** ❌ critical
**Workstream:** A — Ingress staging conflict
**Model:** sonnet

#### Context
`references/review-ingress.md:109` tells every review producer to write its ingress request under `.review-lineage/pending/`, then run `ingest-review` on the next line. Since the step-2 lean cutover that command derives its ref set from the checkout and refuses a dirty tree. No `.gitignore` rule covers the directory, so the staging file is an untracked path and the admission refuses with `GIT_TREE_DIRTY:1`, exit 11, appending nothing. Reproduced on this repository at commit `b135439`.

`references/lineage-v4.md:108` already states the intent — the directory is "caller-written staging, never ledger state" — but nothing in the repository's git configuration reflected it. The predecessor root tracked 555 files there, which is why the conflict could not exist before the cutover deleted them.

#### What to do
1. Add an ignore rule for `.review-lineage/pending/` to `.gitignore`, in the existing block that already ignores the V4 graph locks, with a comment naming why (staging is not history, and an untracked staging file otherwise blocks the clean-tree admission).
2. Confirm the three sibling procedures that stage the same way are unblocked by the same rule and need no text change: `references/impl-guide-proposal.md:41`, `references/active-backlog-companion.md:19,35,36`, `references/impl-guide-active-backlog.md:40,42`.
3. Add a regression test asserting that a file written under `.review-lineage/pending/` leaves `git status --porcelain` empty in this repository — the property the ingress depends on, not the presence of a particular `.gitignore` line.

#### Scope
- Files: `.gitignore`, `tests/`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `.gitignore` ignores `.review-lineage/pending/`; `git check-ignore -v .review-lineage/pending/probe.json` names that rule
- [ ] **(record-required)** With a request staged under `.review-lineage/pending/`, `git status --porcelain` is empty — paste the command and its (empty) output
- [ ] A test asserts the staging directory does not dirty the tree, and fails if the ignore rule is removed
- [ ] No other tracked file under `.review-lineage/` becomes ignored by the new rule
- [ ] Existing tests pass
- [ ] Linting / CI passes

#### Edge cases
- The rule must not ignore `.review-lineage/v4/events/`, which **is** history and must stay tracked.
- `.review-lineage/cutover-20260731.json` must stay tracked.

#### Test scenarios
- **Unit:** write a probe file under `.review-lineage/pending/`, assert `git status --porcelain` is empty, remove it.
- **Integration:** assert `git check-ignore` does *not* match a path under `.review-lineage/v4/events/`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

## Workstream B — CLI status contract

**Attempt:** `attempt_lean_cli_status`
**Hypothesis ID:** hyp_811d1a6977e49c4a — sha256:811d1a6977e49c4ad2a1269919229a9f829705b8600bbb58aa050fa9738c3d59
**Root cause digest:** sha256:6bb75e9c3c7e0833d98bb96172996b578a58976baaee913207afb82b6bb06593

**Hypothesis:** Mapping OSError onto the unavailable status inside main() puts every present and future subcommand inside the status contract, because main() is the single seam every handler returns through.

**Root cause:** main() maps five exception families onto EXIT_BY_STATUS and OSError is not one of them, so any handler doing filesystem work outside a try escapes the contract entirely.

### IMPL-2: Bring OSError inside the CLI status contract

**Source:** docs/audits/code-review-report-v8.md#2
**Case ID:** `case_2ac682b7662ff5255ffe70a0`
**Source artifact:** `art_code_review_v8_20260731` at `git:b135439435504a1935a71edcb1bb5c7fac4d5065`
**Severity/Priority:** ⚠️ medium
**Workstream:** B — CLI status contract
**Model:** sonnet

#### Context
`main()` (`lineage/cli.py`, the `try` around the `SUBCOMMAND_HANDLERS` dispatch) converts `StaleGraphHead`, `LedgerError`, `GraphError`, `DigestError`, `GitHeadError` and `ValueError` into a JSON status plus an `EXIT_BY_STATUS` code. `OSError` is not in that list. `run_gc` calls `lstat`, `unlink` and `rmdir` with no `try`, so a permission error there produces a Python traceback on stderr, **nothing on stdout**, and exit `1` — a code outside the contract's five. Reproduced against a `pending/` directory with mode 500.

The same escape exists at the unguarded `mkdir`/`touch`/`glob`/`unlink` calls in `lineage/model.py` (`_append_event`, `_initialize_ledger`, `_write_event_file`, `_load_event_files`, `_abort_initialization`, `append_verification_batch`, `recover_initialization`, `recover_verification_batch`). Fixing only `run_gc` is the incomplete-fix trap this repository has recorded five times: the right seam is the one every handler returns through.

#### What to do
1. Add `OSError` to `main()`'s handled families, emitting the standard `{"status": "unavailable", "reasons": [...], "warnings": []}` shape with `EXIT_BY_STATUS["unavailable"]`. Give the reason a named code carrying context, in the style the package already uses (`GIT_TREE_DIRTY:<n>`, `ARTIFACT_UNREADABLE:<name>`), rather than the raw `str(exc)`.
2. Order the new clause so it cannot shadow an existing one — note that `LedgerError` and the other named families are not `OSError` subclasses, but confirm rather than assume.
3. Add a test that drives a real handler into an `OSError` (the `gc`-on-unwritable-directory reproduction is the cheapest) and asserts **both** the emitted status JSON and the exit code, not just that it does not crash.
4. Add an absence-style guard asserting no CLI invocation can return an exit code outside `EXIT_BY_STATUS.values()`.

#### Scope
- Files: `lineage/cli.py`, `tests/`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `main()` maps `OSError` to `unavailable` / exit 12 with a named reason code
- [ ] **(record-required)** The `gc`-on-mode-500-directory reproduction now prints status JSON and exits 12 — paste the command, its stdout and its exit code
- [ ] A test asserts status **and** exit code for that reproduction (a test asserting only "no traceback" does not close this)
- [ ] A guard asserts every exit code the CLI can return is in `EXIT_BY_STATUS.values()`
- [ ] Existing tests pass
- [ ] Linting / CI passes

#### Edge cases
- `BrokenPipeError` is an `OSError`: a caller closing the pipe mid-`emit` now reports `unavailable` rather than a traceback. Acceptable and better than today; note it in the test names so the behaviour is deliberate.
- The named families must keep their current statuses — `stale` (11) and `unavailable` (12) must not collapse into one.

#### Test scenarios
- **Unit:** `run_gc` against a mode-500 `pending/` directory → status `unavailable`, exit 12, valid JSON on stdout.
- **Integration:** every registered subcommand returns a code in `EXIT_BY_STATUS.values()`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

## Workstream C — Restated refusals

**Attempt:** `attempt_lean_refusal_dedup`
**Hypothesis ID:** hyp_e4790c3a41b30425 — sha256:e4790c3a41b30425f4a382c7e01976b9cd0679740ec94b98c8f051fb6e3eb938
**Root cause digest:** sha256:9ce7a6240f192f208897f270db06b70fa12003e58d050e0efbac8c6740626d55

**Hypothesis:** Extracting each restated refusal into one helper makes the refusal a single definition, so no future edit can move one copy and leave the others behind.

**Root cause:** The divergent-frontier refusal and the clean-head read were each written out per call site instead of once, so the same load-bearing refusal exists as five and two independent copies.

### IMPL-3: One definition of the divergent-frontier refusal

**Source:** docs/audits/code-review-report-v8.md#3
**Case ID:** `case_70f57735fc7ab85112f5c53b`
**Source artifact:** `art_code_review_v8_20260731` at `git:b135439435504a1935a71edcb1bb5c7fac4d5065`
**Severity/Priority:** 💡 low
**Workstream:** C — Restated refusals
**Model:** sonnet

#### Context
`if len(graph.heads) != 1: return {...PARALLEL_GRAPH_HEADS_REQUIRE_RECONCILIATION...}` appears byte-identically at `lineage/ingress.py:363`, `lineage/ingress.py:1485`, `lineage/active_planning.py:508` and `lineage/projection.py:300`, with a fifth warnings-shaped variant at `lineage/linter.py:397`. `references/lineage-v4.md` promises this answer on every read path, so the copies must agree permanently.

#### What to do
1. Add one helper returning the canonical `ambiguous` refusal payload for a divergent frontier; place it where all four modules can import it downwards without a cycle (`schema.py` is below the rest; check the layering note in CLAUDE.md before choosing).
2. Replace the four identical sites with calls to it.
3. Compose the linter's warnings-carrying variant from the same helper rather than restating the dict.
4. Add a test asserting the literal `"PARALLEL_GRAPH_HEADS_REQUIRE_RECONCILIATION"` string appears in exactly one non-test module — an absence test across every module that could hold it, not a presence test where you edited.

#### Scope
- Files: `lineage/ingress.py`, `lineage/active_planning.py`, `lineage/projection.py`, `lineage/linter.py`, plus wherever the helper lands
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] One helper defines the refusal; all five sites use it
- [ ] The four previously-identical responses are byte-identical to what they returned before (compare the emitted JSON, not the source)
- [ ] **(record-required)** A grep for the literal reason string across `lineage/*.py` returns exactly one definition site — paste the command and its output
- [ ] A test fails if a second copy of the literal is reintroduced
- [ ] Module layering is unchanged: no module imports upwards
- [ ] Existing tests pass
- [ ] Linting / CI passes

#### Edge cases
- The linter returns the reason under `warnings`, the other four under `reasons`. The helper must not force them into one key.
- `lineage/model.py:1174` appends the same literal to `graph.errors` — a third shape. Decide explicitly whether it composes from the helper or is genuinely different, and say which in the commit body.

#### Test scenarios
- **Unit:** each of the five call sites still returns its exact previous payload for a two-head graph.
- **Integration:** `lint`, `project-cases` and `active-planning-set` on a two-head fixture all answer `ambiguous`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-4: One definition of the clean-head read

**Source:** docs/audits/code-review-report-v8.md#4
**Case ID:** `case_170425e9b3198680a10fbacd`
**Source artifact:** `art_code_review_v8_20260731` at `git:b135439435504a1935a71edcb1bb5c7fac4d5065`
**Severity/Priority:** 💡 low
**Workstream:** C — Restated refusals
**Model:** sonnet

#### Context
`current_git_ref_set` (`lineage/git_head.py:73–77`) and `require_ref_set_matches_git` (`lineage/git_head.py:102–106`) both read `rev-parse HEAD`, `rev-parse HEAD^{tree}` and `status --porcelain`, and both raise `GIT_TREE_DIRTY:<n>`. Two copies, but of the write-time half of stale-head detection — one of the three invariants `docs/impl-guides/lineage-diet-plan-20260731.md` protects.

#### What to do
1. Extract a private helper in the same module that reads both SHAs and raises `GIT_TREE_DIRTY:<n>` on a dirty tree, returning the pair.
2. Call it from both public functions; leave their signatures, error strings and return shapes untouched.

#### Scope
- Files: `lineage/git_head.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] One helper performs the read and the dirty-tree refusal; both public functions call it
- [ ] `GIT_TREE_DIRTY:<n>` is raised from exactly one place, with the same `<n>` semantics (line count of `git status --porcelain`)
- [ ] Public signatures and error strings are unchanged
- [ ] Existing tests pass
- [ ] Linting / CI passes

#### Edge cases
- The dirty-tree count must stay the number of pending paths; do not switch to a boolean.

#### Test scenarios
- **Unit:** a dirty tree raises `GIT_TREE_DIRTY:<n>` from both entry points with the same `<n>`.
- **Integration:** an ingress against a dirty tree still refuses with the same reason string.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| Canonical divergent-frontier refusal helper | IMPL-3 | `lineage/` (module chosen by the layering rule) | IMPL-3 |

---

## Execution plan

### Round 1 (parallel)
- **Agent 1 — Workstream A: Ingress staging conflict** — IMPL-1 — files: `.gitignore`, `tests/` — complexity: S — model: sonnet
- **Agent 2 — Workstream B: CLI status contract** — IMPL-2 — files: `lineage/cli.py`, `tests/` — complexity: S — model: sonnet

### Round 2 (after Round 1)
- **Agent 3 — Workstream C: Restated refusals** — IMPL-3, IMPL-4 — requires: nothing, but sequenced second so the two blocking defects land first — complexity: M — model: sonnet

### Round 3 (sequential) — Integration
- Verify all changes together, run the full gate set, resolve conflicts

| Round | Agents | Cards | Complexity | Model | Dependencies |
|-------|--------|-------|------------|-------|--------------|
| 1     | 2 parallel | 2 | S | sonnet | none |
| 2     | 1 | 2 | M | sonnet | none (sequenced by priority) |
| 3     | 1 sequential | integration | S | opus | Rounds 1–2 |

---

## This planning run's own observations

Carried here because a `guide` cannot open a case
(`ARTIFACT_TYPE_CANNOT_OPEN_CASES:guide`). They belong in the findings table of
the next artifact this loop produces, or of a review scoped to the pipeline
surface this run exercised.

- **Workaround (this run):** the ingress request had to be staged **outside** the
  repository — under the session scratchpad rather than `.review-lineage/pending/` —
  because staging it where `references/review-ingress.md:109` says produced
  `GIT_TREE_DIRTY:1`. This is IMPL-1's case; recorded here as the route this run
  actually took.
- **Rule discovered from code:** persisting a graph write moves the code head
  past the head that write recorded. The review ingest pinned
  `git:b135439…`; committing the three event files it produced moved the
  checkout to `git:40c0aae…`, so `current_refs` is behind the working tree
  immediately after a successful ingress, with no work having happened in
  between. No document states this.
- **Invented convention:** this run chose `run_lean_root_plan_20260731` /
  `art_lean_root_defects_20260731` and the attempt IDs
  `attempt_lean_ingress_staging`, `attempt_lean_cli_status`,
  `attempt_lean_refusal_dedup`. No skill or contract states an ID format beyond
  the `run_*` / `art_*` / `attempt_*` prefixes, so the next run will invent a
  different scheme and the two will not be comparable.
- **Refusal reasoned about:** `ingest-review` returned `status: stale`,
  `GIT_TREE_DIRTY:1`, exit 11, `appended: false`. It reads as a stale-frontier
  problem but is a working-tree problem; the reason string is what
  distinguishes them, not the status.
