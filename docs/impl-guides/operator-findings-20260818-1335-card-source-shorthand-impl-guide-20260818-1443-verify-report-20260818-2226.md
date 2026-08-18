# Implementation Verification Report

## Verification moment
- **Date:** 2026-08-18 22:26:31
- **Branch:** main
- **Commit:** `3cdd818ab72c57f3daac2abe4778a6c3ab14a990` — docs: record the round-2 repairs of both partial cards
- **Impl guide:** `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md`
- **Implementation report:** `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-impl-report-20260818-2204.md`
- **Goal doc:** `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260818-1443.md`
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-verify-report-20260818-2037.md`
- **Attempted cards:** `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#IMPL-03`
- **Source reports:** `docs/audits/operator-findings-20260818-1335-card-source-shorthand.md`, `docs/audits/operator-findings-20260817-2339-wave-dispatch-and-test-scoping.md`, `docs/audits/operator-findings-20260818-1310-report-cell-class.md`, `docs/audits/operator-findings-20260818-1510-duplicate-full-suite-runs.md`, `docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209-verify-report-20260818-0341.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 9.0.0
- **Reasoning tier applied:** verifier tier `high`, start profile `default`, model **Opus 5**. This
  session was launched without a per-agent effort value, so the effort half is recorded verbatim as
  `not stated`, named explicitly as off the launch API's own scale, and resolved to the strongest
  available option with that degradation stated; it is deliberately not folded into the model half,
  which resolves independently to **Opus 5**. Final implementing rung read from the implementation
  report under test: tier `standard`, profile `default` → model **Sonnet 5**, effort `xhigh`. The
  verifier rung is therefore at least as strong as the final implementing rung and is never
  `economy` (`references/runtime-execution.md`).
- **Managed-probe capacity evidence:** limits `--max-live-owners 2`, `--max-managed-bytes 4000000000`,
  `--min-free-bytes 4000000000`; conservative estimate `17,424,384` allocated bytes by the method
  `git ls-tree blob sizes rounded to filesystem allocation unit 4096, plus directory/.git overhead`,
  with `0` neutralized filters, `sparse checkout enabled=False` and `0` submodule entries; observed
  free bytes `14,092,861,440` before → `14,075,666,432` after; managed allocated bytes `0` before →
  `17,031,168` after allocation; live-owner concurrency `[]` before →
  `['verifier:impl-verify-20260818-2233']` during; `admitted: true`, no refusal.
- **Managed-probe owner closeout:** `verifier:impl-verify-20260818-2233` →
  `{"clean": true, "lease_absent": true, "path_absent": true, "proof_error": null, "registration_absent": true}`
  at `/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/codex-managed-probe-worktrees-v1/e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e/verifier-484edc58b51b374a172632c11b70850e`.
- **Source-integrity evidence:** measured before and after the probe batch, not asserted:
  `0` worktrees beyond the primary checkout (`git worktree list` piped to `tail -n +2` and `wc -l`),
  `0` `impl-save` tags (`git tag -l 'impl-save/*'` counted with `wc -l`),
  `0` `worktree-wf` branches (`git branch --list 'worktree-wf_*'` counted with `wc -l`),
  `49` refs (`git for-each-ref` counted with `wc -l`), `15158066` tracked bytes,
  local Git configuration digest `5e3c09aad0ccb0b678b69e6b36c920100a272f71`
  (`git config --local --list` digested with `shasum`), index digest
  `d6680e7267f70502b7a0d75cec100433ae754c54`, HEAD unmoved at
  `3cdd818ab72c57f3daac2abe4778a6c3ab14a990` (`git rev-parse HEAD`), and `git status --porcelain`
  carrying only this report. No local or shared Git administration, hook, or object store was
  modified.
- **Final post-join global audit:** `python3 /Users/botmateusz/.claude/skills/impl-verify/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills --assert-clean --json`
  → rc 0 with `"managed_path_count":0`, `"managed_registered_count":0`, `"allocated_bytes":0`,
  `"violations":[]`, `"duplicate_owners":[]`, `"private_object_stores":[]`,
  `"registry_path_divergence":[]`.

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 7 |
| ✅ Implemented | 7 (100%) — cumulative; 1 re-measured this pass, 6 carried from the prior committed head |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 43 |
| DoD points met | 43 (100%) |
| Tests required | 7 |
| Tests existing | 7 (100%) |
| Tests passing | Python 1024 / 1024; Node 306 / 306 executed (310 declared, 4 skipped) |
| Branch coverage (changed files) | `references/finding_guard.py` 93% (floor 91); `tools/*` 87% (floor 83); `references/scratch_workspace.py` 84% (floor 83); `references/review-cycle-phase-contract.py` 85% (floor 85) — all four rc 0 |
| Mutation score (changed files) | N/A — no mutation harness configured; non-inertness measured by four verifier probes |
| New findings (holistic audit) | 1 |

## Completion score: 100%

Calculate: (7 * 1.0 + 0 * 0.5) / (7 - 0) * 100 = 100%.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#IMPL-01` | not checked | verified at the prior committed head `…-verify-report-20260818-2037.md`; no file in its declared scope changed in `1b66985..3cdd818` |
| `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#IMPL-02` | not checked | verified at the prior committed head; no file in its declared scope changed in `1b66985..3cdd818` |
| `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#IMPL-03` | verified | `a72dbaf`; all three parts of the checkability criterion re-measured by breaking them, not by reading the tests — `VPROBE-01`, `VPROBE-02`, `VPROBE-03`, `VPROBE-04`, `VPROBE-05` |
| `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#IMPL-04` | not checked | verified at the prior committed head; no file in its declared scope changed in `1b66985..3cdd818` |
| `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#IMPL-05` | not checked | verified at the prior committed head; no file in its declared scope changed in `1b66985..3cdd818` |
| `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#IMPL-06` | not checked | verified at the prior committed head; no file in its declared scope changed in `1b66985..3cdd818` |
| `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#IMPL-07` | not checked | verified at the prior committed head; no file in its declared scope changed in `1b66985..3cdd818` |

Every `not checked` row is an abstention under the selective re-measurement rule, never a downgrade.
The full test suite, the full quality-gate block, and the holistic regression audit ran whole and
found no regression against any of them, so no `IV-nn` downgrade coverage is owed.

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-impl-report-20260818-2204.md`
- Previous verification-chain head: `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-verify-report-20260818-2037.md`
- New head: `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-verify-report-20260818-2226.md`
- Attempted set: `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#IMPL-03`
- Re-measured set: `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#IMPL-03` — the attempted set plus no previously verified card, because `git diff --name-only 1b66985..HEAD` touches only `tests/test_lightweight_contract.py`, `tests/test_probe_runner.py`, `tools/probe_runner.py` and five Markdown artifacts, and none of those files sits in another card's declared scope
- Cumulative verified set: `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04,IMPL-05,IMPL-06,IMPL-07}`

### Invocation-contract validation

| Gate | Measured |
|---|---|
| Implementation report committed | `3cdd818`, tracked |
| Its `Source:` and `## Handoff` name the exact guide | both name `…-impl-guide-20260818-1443.md` |
| Every `## Card results` ref belongs to that guide | one row, `…-1443.md#IMPL-03` |
| Five-value Goal tuple agrees byte-for-byte across guide, goal doc and implementation report | Goal doc, First guide, Parent cycle, floor `medium`, profile `default` — identical in all three |
| Attempted set explicit, no duplicates, inside the guide, equals the phase machine's repair selection | `{IMPL-03}` equals the prior head's repair set `{IMPL-03}` |
| Names the exact previous chain head, which verifies the same guide | `…-verify-report-20260818-2037.md`, same guide |
| Git ancestry proves the implementation-report commit is newer than the chain-head commit | `git merge-base --is-ancestor 307ac0d 3cdd818` rc 0 |

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `VPROBE-01` | `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#IMPL-03` | `references/committed-artifact-repair.md` | the whole file moved out of the tree, its citation in `references/review-lifecycle.md` left untouched | `python3 -m unittest tests.test_lightweight_contract` (hand-measured; a file removal is not expressible as a spec payload) | match | `test_every_reference_citation_inside_a_reference_resolves`, `test_committed_artifact_repair_quotes_match_the_guard` (ran=41/41) |
| `VPROBE-02` | `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#IMPL-03` | `references/finding_guard.py` | `f"{path}: committed lifecycle artifact is immutable; write a new file"` → `f"{path}: this artifact is frozen; open a ticket with the release manager"` | `python3 /Users/botmateusz/.claude/skills/impl-verify/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 3cdd818ab72c57f3daac2abe4778a6c3ab14a990 --owner verifier:impl-verify-20260818-2233 --spec verify-probe-spec-2233.json --max-live-owners 2 --max-managed-bytes 4000000000 --min-free-bytes 4000000000 --timeout 1800 --json` | mismatch | `test_a_fixed_name_still_deadlocks_every_role`, `test_committed_artifact_repair_quotes_match_the_guard` (ran=41/41; baseline measured) — the prediction was incomplete, not the guard; see the note below |
| `VPROBE-03` | `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#IMPL-03` | `references/finding_guard.py` | `f"{path}: committed lifecycle artifact is immutable; write a new file"` → `f"{path}: committed lifecycle artifact is immutable; open a ticket instead"` | `python3 /Users/botmateusz/.claude/skills/impl-verify/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 3cdd818ab72c57f3daac2abe4778a6c3ab14a990 --owner verifier:impl-verify-20260818-2233 --spec verify-probe-spec-2233.json --max-live-owners 2 --max-managed-bytes 4000000000 --min-free-bytes 4000000000 --timeout 1800 --json` | match | `test_committed_artifact_repair_quotes_match_the_guard` (ran=41/41; baseline inherited) |
| `VPROBE-04` | `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#IMPL-03` | `references/committed-artifact-repair.md` | `{path}: committed lifecycle artifact is immutable; write a new file` → `{path}: committed lifecycle artifact is immutable; open a ticket instead` | `python3 /Users/botmateusz/.claude/skills/impl-verify/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 3cdd818ab72c57f3daac2abe4778a6c3ab14a990 --owner verifier:impl-verify-20260818-2233 --spec verify-probe-spec-2233.json --max-live-owners 2 --max-managed-bytes 4000000000 --min-free-bytes 4000000000 --timeout 1800 --json` | match | `test_committed_artifact_repair_quotes_match_the_guard` (ran=41/41; baseline measured) |
| `VPROBE-05` | `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#IMPL-03` | `references/review-lifecycle.md` | the sentence `When it is itself the defect, see references/committed-artifact-repair.md.` → removed | `python3 -m unittest tests.test_lightweight_contract` (hand-measured; a targeted deletion inside a Markdown bullet was measured directly to keep the third DoD part on the same reader as the other two) | match | `test_every_reference_is_cited_by_an_active_instruction` (ran=41/41) |

**`VPROBE-02`'s `mismatch` is a defect in my prediction, not in the repair.** I predicted one test and
two reddened, because the payload also drops the literal string that
`tests/test_lightweight_contract.py`'s `test_a_fixed_name_still_deadlocks_every_role` reads. The
implementation report recorded the same payload as `match` because its command named the single test
method rather than the module, so the second test was never in its subject set. Both readings are
correct for their own command; mine is the wider one, and the card's own test reddened under both.
This is the `PROBE-B2` shape CLAUDE.md already records — a prediction naming only the guard under
test is incomplete when the mutation moves bytes a second guard reads.

**`VPROBE-03` and `VPROBE-04` are the two variants that matter, and they break the repair from
opposite sides.** `VPROBE-03` keeps the word `immutable` in the guard, so any selector that merely
locates a quote by that keyword still finds one; only the AST-derived template equality catches it.
`VPROBE-04` mutates the **reference** instead of the guard, again keeping `immutable`, so the
reference-side block selector still returns exactly one block and only the comparison can fail. Both
reddened. Neither side of the comparison is a hardcoded copy: mutating either one alone breaks
equality, which is what proves the two sides are genuinely coupled rather than separately pinned.

**`VPROBE-01` reproduces the exact gap the prior head measured.** At the prior head this same
mutation left the module green at 39/39 with an empty reddened set. At `3cdd818` it reddens two
tests out of 41. Every mutation was restored and every restore verified byte-exactly with `cmp`
against a pre-mutation copy; `git status --porcelain` and `git diff --stat` were both clean
afterwards, and the two managed-CLI probes never touched the source tree at all.

---

## Per-card verification

### IMPL-01 — Make the scope error name its cause ⏸️

**Status:** Not checked this pass. Verified at the prior committed chain head; neither
`references/finding_guard.py` nor `tests/test_finding_guard.py` changed in `1b66985..3cdd818`, so
the selective re-measurement rule abstains rather than re-walking it. The whole-tree regression
sweep below covers it.

---

### IMPL-02 — Teach the checker the abbreviated card-source ref, with named refusals ⏸️

**Status:** Not checked this pass, same reason — none of `references/finding_guard.py`,
`tests/test_finding_guard.py` or `references/review-lifecycle.md` changed since the prior head.

---

### IMPL-03 — State what a project does when the committed artifact is the defect ✅

**Status:** The one DoD line the prior head measured `partial` is now met in all three of its parts,
and each part was re-measured by breaking it rather than by reading the test that claims it.

**DoD checklist:**
- [x] The new reference states the case, what a project does, and what it must never do —
      `references/committed-artifact-repair.md` carries `## The case`,
      `## What immutability forecloses`, `## What a project does` and
      `## What a project must never do`, read in full
- [x] **The handling is checkable** — all three parts measured independently:
      - *exists* — **pinned**. `VPROBE-01`: moving the file out of the tree with its citation intact
        reddens `test_every_reference_citation_inside_a_reference_resolves` with
        `references/review-lifecycle.md cites references/committed-artifact-repair.md, which does
        not exist`, and errors `test_committed_artifact_repair_quotes_match_the_guard`. At the prior
        head the identical mutation reddened nothing at 39/39.
      - *is cited* — **pinned**. `VPROBE-05`: removing the pointer sentence from
        `references/review-lifecycle.md` reddens
        `test_every_reference_is_cited_by_an_active_instruction`.
      - *its named rule matches what the guard actually emits* — **pinned, and on both sides
        derived**. `VPROBE-02`, `VPROBE-03` and `VPROBE-04` each redden
        `test_committed_artifact_repair_quotes_match_the_guard`. At the prior head the equivalent
        mutation was a 248-test `green-control` with an empty reddened set. Read directly rather
        than taken from the report: the quotes are extracted from the reference by
        `TEXT_QUOTE_BLOCK`, the guard's templates are produced by walking `ast.JoinedStr` nodes in
        `references/finding_guard.py`'s own source, and the Handoff-Scope shape is compared against
        the string `_validate_scope` actually returns for a synthetic `Artifact`/`Card` pair. No
        expected message is typed out anywhere in the test.
- [x] `references/review-lifecycle.md` grows by ≤ 109 B — the repair's delta is **zero bytes**
      (`git diff --stat 1b66985..HEAD -- references/review-lifecycle.md references/committed-artifact-repair.md`
      is empty); the file is 18,972 B at HEAD against 18,890 B at the pre-round base `200da33`, so
      the whole round spent 82 B of the 109 B allowance
- [x] No fourth decision verb ships — `references/finding_guard.py` still reads
      `DECISION_WORDS = {"rejected", DISCHARGE_WORD, LANDED_WORD}`, and
      `references/review-lifecycle.md` names only `rejected`, `discharged` and `landed`
- [x] `python3 -m unittest tests.test_finding_guard tests.test_lightweight_contract tests.test_skill_behaviour`
      green — covered by the single staged whole-suite run recorded under `### Regressions`

**Tests:** Unit ✅ — two new tests, `test_every_reference_citation_inside_a_reference_resolves` and
`test_committed_artifact_repair_quotes_match_the_guard`, taking the module from 39 to 41. Both are
non-inert under five independent mutations.

**Edge cases:**
- ✅ A quote whose keyword survives the rewrite — `VPROBE-03` and `VPROBE-04` both keep `immutable`
  and still redden, so the block selector is not carrying the assertion alone.
- ✅ A mutation on the reference side rather than the guard side — `VPROBE-04`.
- ✅ A dangling citation with the pointer intact — `VPROBE-01`.

**Architecture:** ✅ The contract stayed off the mandatory invocation path in an on-demand reference,
the remedy CLAUDE.md ranks first, and the repair added no bytes to it.

**Notes:** The card's `#### Scope` named only the two reference files, and the repair edited
`tests/test_lightweight_contract.py`. The implementation report declares this openly. It is not a
finding: the card's own DoD demanded "a test pins that …", which no reference file can satisfy, so
a test module was required by the card's text even though its Scope list omitted it.

---

### IMPL-04 — Prevent a wave dispatched against a base its worktrees do not carry ⏸️

**Status:** Not checked this pass — none of `references/runtime-execution.md`,
`start-impl/SKILL.md` or `tests/test_runtime_execution_contract.py` changed since the prior head.

---

### IMPL-05 — Derive the report's measurable cells as a set, and fail closed on an unclassified one ⏸️

**Status:** Not checked this pass — neither `start-impl/SKILL.md` nor
`tests/test_report_content_contract.py` changed since the prior head.

---

### IMPL-06 — Close the residue guard's own edge case ⏸️

**Status:** Not checked this pass — `tests/test_report_content_contract.py` is unchanged since the
prior head.

---

### IMPL-07 — Run the gate block once, with the round's artifacts already staged ⏸️

**Status:** Not checked this pass — neither `start-impl/SKILL.md` nor `impl-verify/SKILL.md`
changed since the prior head. This verification followed the shipped rule: the documented block ran
once, with this report staged.

---

## Holistic audit

### Consistency across cards — ✅

The repair is confined to `tests/test_lightweight_contract.py` and adds no shared helper any other
card's module imports. Both new tests read live artifacts rather than fixtures, so they cannot
desynchronize from what `IMPL-02` and `IMPL-04` shipped.

One consistency check worth naming because it could have gone wrong: `IMPL-02` owns
`references/finding_guard.py`'s ref grammar and `IMPL-03`'s repair now reads that same module's
source through `ast`. A future edit to the immutability message is now a two-file change. That is
the intended coupling, not a conflict — the test's failure message says so by name.

### Regressions — ✅

Both documented gate blocks ran whole, **once**, with this report staged (`git add` before the run,
so `git ls-files` sees it and the content-level gates read it), Node 22 (`v22.22.3` from
`/usr/local/opt/node@22/bin`) first on `PATH` for both blocks, and each Node invocation wrapped in
`timeout 900`. Every command returned rc 0 on the staged run, so the unstage-and-re-run failure path
was not entered.

| Gate | Result |
|---|---|
| `python3 -m coverage run --branch -m unittest discover -s tests -t .` | `Ran 1024 tests in 651.133s`, `OK`, rc 0 |
| four `python3 -m coverage report` floors | 93% (floor 91), 87% (83), 84% (83), 85% (85) — all rc 0 |
| `python3 references/finding_guard.py check --root . --base HEAD` | `finding guard: ok (606 findings, 353 cards, 171 open); compared 597 of 597 artifacts against the base`, rc 0 |
| `python3 tools/skill_payload_budget.py` | rc 0 |
| `python3 -m ruff format --check .` / `python3 -m ruff check .` / `python3 -m mypy` / `shellcheck --severity=error` | rc 0 each |
| `npm ci`, `npm audit` evidence via `node quality/check-npm-audit.js` | audit exit status 0, checker rc 0 |
| `timeout 900 npm run test` | `310 tests`, `306 pass`, `0 fail`, `4 skipped`, rc 0 |
| `timeout 900 npm run test:coverage` / `format:check` / `lint` | rc 0 each |

The guard's 606 findings against the 604 the implementation report recorded is the expected growth:
that report's audit ran before `7adbfca` and `3cdd818` added their own artifacts, and this report
itself contributes `IV-01`. The open count moves by exactly the one finding this report emits.

No card an earlier committed report marked `verified` regressed, so no `IV-nn` downgrade coverage is
owed. **The only edit made to this report after the staged run** was filling the measured gate
values into this table and this paragraph — no cell any content-level gate reads was touched, so the
staged run remains the measurement state.

**Concurrent-session note — this working tree is shared, and it changed under me.**
`git status --porcelain` was empty when this verification started and carried only this report and
its untracked probe spec through the gate blocks. After the blocks finished, a second session's
artifact appeared **staged** in the same index:
`docs/impl-guides/operator-findings-20260818-1749-probe-baseline-per-batch-impl-guide-20260818-1752-verify-report-20260818-2233.md`,
in state `AM`. It is not mine and I left it exactly as found — this report was committed with an
explicit pathspec so the other session's staged work was neither committed nor unstaged. Two
consequences a reader should carry: the index digest recorded in `## Verification moment` describes
the pre-run state and no longer matches, and the `606 findings / 597 artifacts` the guard reported
above was measured with that foreign artifact present in `git ls-files`. The guard was green either
way, and nothing in the per-card measurement depends on it.

### Missed aspects — ⚠️

- **The prior head's `IV-01` is still open and still true on disk.** `CLAUDE.md:212` still reads
  "stage the report (`git add`) and re-run the full test suite with it staged before it is
  committed", and still attributes that rule to `start-impl/SKILL.md` and `impl-verify/SKILL.md`,
  which no longer say it (`grep -c 're-run the full test suite'` reads 0 in both). Read from disk at
  the commit under test, not from the injected copy. This is existing lineage
  (`…-verify-report-20260818-2037.md#IV-01`), not new, so it is recorded here rather than re-emitted
  under a second identity.
- The implementation report's `## Warnings` raises a real defect that no card covers. I measured it
  independently and it is emitted below as `IV-01`.

### Implementation cleanliness — ✅

No debug code, no commented-out block, no TODO added. The new tests carry docstrings that name the
measured failure each exists to close, which is the module's established style. The 147-line
addition is documentation-heavy by design and the comment block above it states the measured
`green_control` it replaces.

One inaccuracy in the implementation report, recorded because a later reader would waste time on it
and not as a finding against the tree: its `## Warnings` attributes the `\|` escape rule to
`references/review-lifecycle.md`. That file does not carry it. The rule lives at
`start-impl/SKILL.md:443` and `impl-verify/SKILL.md:355`. The defect the warning describes is real;
only its cited location is wrong.

### Quality metrics — ✅

Recorded in the Dashboard. Coverage was read from the single staged whole-suite run rather than from
a second pass, per the shipped single-run rule. No mutation harness is configured; non-inertness was
measured by the five probes above instead.

### Security & performance of new code — ✅

The repair is test-only. `_fstring_templates` parses `references/finding_guard.py` with `ast` rather
than executing it, which is the safer of the two ways to read a message out of source. Both new
tests are bounded sweeps over `references/*.md` with no network, no subprocess and no unbounded
recursion.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Rule no code honours | ⚠️ med. | holistic | `references/finding_guard.py:548`; rule stated at `start-impl/SKILL.md:443` and `impl-verify/SKILL.md:355` | Both skills tell authors that a literal pipe inside a lifecycle-table cell is escaped as backslash-pipe "so it does not split the row". `_cells` splits on a bare pipe and never unescapes, so a row that follows the documented rule gains a column. Measured end to end on an `## Expected effects` row whose `Read how` cell holds a shell pipeline: the guard parsed **5** cells where the table declares 4, truncated `Read how` at the escape, promoted the pipeline's tail into `Value at emission`, discarded the real value `219`, appended the ref to `artifact.effects`, and returned **zero errors**. It is silent acceptance of a corrupted row, in the exact cell `outcome-review` re-reads, and the same class this cycle exists to close. The implementation report hit a loud instance of it this round and worked around it with an HTML entity. | Either teach `_cells` the escape the two skills promise — split on unescaped pipes only, then unescape the backslash-pipe pairs in each cell — or delete the promise from both skills and say plainly that a literal pipe must be written as the entity `&#124;`. Pin whichever is chosen with a test that feeds an escaped pipe through `_cells` and asserts the column count, and with an end-to-end `## Expected effects` row asserting that `Read how` and `Value at emission` survive intact. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-verify-report-20260818-2226.md#IV-01` | the number of cells `references/finding_guard.py`'s `_cells` returns for a four-column lifecycle row whose third cell carries one escaped pipe, and whether the row's fourth value survives | From the repository root run `python3 -c "import sys; sys.path.insert(0, '.'); from tests.support import load_guard; G = load_guard('iv01'); row = chr(124).join(['', ' a ', ' b ', r' cmd \\' + chr(124) + ' more ', ' 219 ', '']); print('cells=', len(G._cells(row)), 'last=', repr(G._cells(row)[-1]))"` and record both printed values. A correct reader prints `cells= 4` with `last= '219'`. | `cells= 5 last= '219'` with the third cell truncated at the escaped pipe — recorded together with the end-to-end reading below |

## Recommendation

- ✅ **Implementation complete** — the cumulative verified set covers all seven target cards, the
  repair set from the prior head is empty, and both documented gate blocks are green.
- ⚠️ **New target IV planning required** — this report emitted `IV-01`. In-package, run
  `/impl-guide docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-verify-report-20260818-2226.md medium`,
  preserving the package floor `medium` and start profile `default`.

The guide itself is closed; `IV-01` is new lineage and never routes through selective repair. The
prior head's `IV-01` remains open under its own identity and is planning input in its own right.

## Suggested CLAUDE.md Updates

### Known Issues Updates

- ADD: `references/finding_guard.py`'s `_cells` does not honour the `\|` escape that
  `start-impl/SKILL.md` and `impl-verify/SKILL.md` promise. Until `IV-01` is closed, write a literal
  pipe inside a lifecycle-table cell as `&#124;`, not as `\|` — the escaped form is silently
  accepted with the row's columns shifted.
- KEEP: the prior head's `IV-01` — `CLAUDE.md`'s report-staging bullet still mandates a re-run
  neither skill mandates.

### Pattern Clarifications

- The report-staging bullet under `## Conventions` should state the shipped single-run rule; that is
  the prior head's `IV-01` and is unchanged by this round.

### New Patterns to Document

- **Pin a quote against the thing it quotes, from both sides derived.** The `IMPL-03` repair extracts
  the quoted message from the reference by regex and the candidate messages from
  `references/finding_guard.py`'s own `ast.JoinedStr` nodes, then compares. Mutating either side
  alone fails, which is what distinguishes a coupled pair from two independent hardcoded copies —
  and it is measurable, as `VPROBE-03` (guard side) and `VPROBE-04` (reference side) show.
- **A file-removal probe cannot be a spec payload.** The managed runner replaces bytes; it cannot
  make a path absent. Measure that class by hand, restore, and `cmp` the restore — and say in the
  report that the runner could not express it.

## Next step

Run `/impl-guide docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-verify-report-20260818-2226.md medium`
in-package to plan `IV-01`, preserving floor `medium` and start profile `default`.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md`, `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-impl-report-20260818-2204.md`, `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-verify-report-20260818-2037.md`
- Scope: `docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443.md#{IMPL-01,IMPL-02,IMPL-03,IMPL-04,IMPL-05,IMPL-06,IMPL-07}`, IV-01
- State: `verified`
- Evidence: `3cdd818ab72c57f3daac2abe4778a6c3ab14a990`; Python `Ran 1024 tests`, `OK`; Node `310 tests / 306 pass / 0 fail / 4 skipped` under `timeout 900`; four coverage floors rc 0 (93% / 87% / 84% / 85%); `python3 references/finding_guard.py check --root . --base HEAD` ok; five verifier probes, four `match` and one `mismatch` whose miss is a named prediction gap rather than a guard gap
- Next: `/impl-guide docs/impl-guides/operator-findings-20260818-1335-card-source-shorthand-impl-guide-20260818-1443-verify-report-20260818-2226.md medium`
