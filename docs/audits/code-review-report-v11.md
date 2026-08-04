# Code Review — Full Audit v11 (Delta)

## Audit metadata
- **Date:** 2026-08-04 16:43:09
- **Branch:** `main`
- **Commit:** `5eff971` — test: make the budget fixture a gate, and fix a ledger instruction that could never be obeyed
- **Previous audit:** v10 from 2026-08-03 (commit `8a9080b`)
- **Reviewer:** Claude (redo-code-review skill) — 5 parallel agents on the canonical cluster split
  (areas 1-4, 5-8, 9-13, 14-17, 18-24), one nested sub-agent covering the `design-prototype/` Node
  surface (see *Provenance* below), plus orchestrator-level lifecycle accounting
- **Toolkit version:** 5.10.1
- **Launch call:** `Agent` (per-agent `model` and isolation, **no** `effort`). Single-tier round —
  five instances of one audit task — so per `references/runtime-execution.md` Step 2 the simpler
  call loses nothing and no multi-agent opt-in was owed. The effort coordinate resolved to the
  orchestrating session's live session-wide value; the model coordinate was inherited, not
  overridden.

## Change Dashboard

### Severity breakdown

| Metric             | v10 | v11 | Delta | Trend |
|--------------------|-----|-----|-------|-------|
| Critical           | 3   | 6   | +3    | ↑     |
| Medium             | 21  | 38  | +17   | ↑     |
| Low                | 21  | 35  | +14   | ↑     |
| **Total findings** | 45  | 79  | +34   | ↑     |

### Overall trend

**Degrading on count, improving on substance.** Every one of v10's 45 findings is closed — 40 by
independent verification, 5 by operator decision — and the three v10 criticals are genuinely fixed
(committed-rename, fenced-quote and the npm-audit gate all verified by probe at this ref). The
count rose because two things happened at once: the audit went deeper into code v10 never
questioned (42 of 79 findings sit in files unchanged since `8a9080b`), and the remediation rounds
themselves introduced defects (37 of 79 sit in code written or rewritten since v10, including
**four of the six criticals**). The single most important result is that three of those four are
the same failure class the repository documents as its most repeated: **a guard narrower than the
invariant it protects, introduced by the fix for that invariant.** The sixth critical (CR-63) is
different in kind and came from the deepest sweep of the `design-prototype` Node surface any audit
has run: arbitrary program execution from a data file the codebase's own policy module declares
untrusted.

### Flow of statuses

| Status                | Count | Findings                                                                 |
|-----------------------|-------|--------------------------------------------------------------------------|
| Verified resolved     | 40    | CR-01…CR-26, CR-29, CR-31…CR-34, CR-36…CR-40, CR-42, CR-44, CR-45 of v10 |
| Rejected by decision  | 5     | CR-27, CR-30, CR-35, CR-41, CR-43 (`operator-decisions-20260803-1512.md`) |
| Not observed at ref   | 0     | —                                                                          |
| Improved              | 0     | —                                                                          |
| Persists              | 2     | CR-16 (comments.js split, deferred by triage), CR-28 (allowlist breadth)   |
| Worsened              | 0     | —                                                                          |
| **Regression**        | **0** | no v10 finding backed by verification reappeared at its own symptom        |
| New (in new code)     | 37    | defect introduced in code written/changed since `8a9080b`                  |
| New (in old code)     | 40    | defect predates v10 in unchanged code; the audit got deeper                |
| Removed w/code        | 0     | —                                                                          |

**Classification criterion:** whether the *defect* postdates `8a9080b`, not merely whether its file
was touched. Where a file changed for unrelated reasons but the defect predates v10 (e.g. the
missing CI `schedule:`, the `templates/*.js` lint exclusion), it is counted as old code. This is
stricter than a bare `git diff` on the location and gives the honest attribution.

### Additional metrics

| Metric                                      | v10   | v11   | Delta   |
|---------------------------------------------|-------|-------|---------|
| Files analyzed                              | ~170  | ~215  | +45     |
| Areas OK (✅)                                | 11    | 1     | −10     |
| Areas needing improvement (⚠️)               | 11    | 18    | +7      |
| Areas with problems (❌)                     | 2     | 5     | +3      |
| Python tests                                | 170   | 300   | +130    |
| Node tests                                  | ~52   | 89    | +37     |
| Branch coverage — `finding_guard.py`        | none  | 93%   | new     |
| Branch coverage — `tools/*`                 | none  | 83%   | new     |
| Mutation score                              | n/a   | n/a   | —       |
| Verification rate (verified / v10 total)    | —     | 88.9% | —       |
| Regression rate (regressions / verified)    | —     | 0.0%  | —       |
| New code defect rate (new-in-new / total)   | —     | 46.8% | —       |
| Audit depth gain (new-in-old / total)       | —     | 50.6% | —       |

The **10-area drop in ✅ ratings is not 10 areas degrading.** Areas 5 and 7 went ✅→❌ partly on
defects that did not exist at v10 (the `_git` timeout added by v10's CR-26 fix created a new
swallow site; the probe runner is a new file) and partly on the deepest `design-prototype` sweep
any audit has run. Area 15 went ⚠️→❌ because the CR-02 fix is narrower than CR-02's invariant.
Areas 18 and 21 went ⚠️→❌ on questions v10 never asked. Area 6 went ✅→⚠️ on one unthrottled
browser-side handler, not on any measured backend cost. Most ⚠️ ratings that were ✅ at v10 reflect
a deeper sweep of unchanged code, not new damage — half of all findings are in files untouched
since `8a9080b`.

---

## Summary

The remediation between v10 and v11 was real and disciplined: 45/45 findings closed, 130 new Python
tests, a Python coverage leg that did not exist, a probe runner that validates its own specs, and
two new skills. All 16 documented quality gates pass in ~21.5 s and CI runs every one. But the
round paid for its speed in a specific and repeated way. Four of the five criticals are in code
written during the remediation, and three of those four are the repository's own signature failure
class — a fix narrower than the invariant it was written for. The CR-02 fence stripper handles a
column-0 fence and lets a 4-space-indented one through, still closing real findings silently. The
CR-26 `_git` timeout is honoured in two call sites and swallowed in a third, so a wedged `git show`
turns the immutability guard green. The `IV-nn` downgrade rule is satisfied by an incidental prose
mention of a card ID anywhere in an unrelated finding row. Beyond the guard, the two boundary
findings matter most: `references/untrusted-content.md` names "a repository you are auditing" as
its first data source and **no code-review skill cites it** — this audit reproduced that exposure
live — and four documented report templates emit more findings than expected-effect rows, so a
report written from them fails the very check their own skill mandates. Direction is right; the
control that is missing is the one the repo already knows it needs — a fix must be probed against
its *invariant*, not against the instance that produced it.

## Findings (sorted by severity)

| ID | Area | Severity | Status | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| CR-01 | 15/21 Data integrity | ❌ crit. | New (new code) | references/finding_guard.py:100 | `FENCE` matches only a fence indented 0-3 spaces, so a 4+-space-indented fence is fully visible to `_visible_lines` and a **quoted example table parses as live lifecycle rows**. Probed: a doc whose only `## Card verification` content sits in a 6-space-indented fence marked "EXAMPLE ONLY" closed a real `critical` finding — `ok (3 findings, 5 cards, 0 open)`, exit 0. Independently reconfirmed by the orchestrator: `_visible_lines` returns `[]` for a column-0 fence and all three lines for the indented one. This is v10's CR-02 invariant with a guard narrower than it — the failure class inside the fix written for that class. Widening the pattern to `^ *` leaves all 300 tests green, so nothing pins either the boundary or the fix. | Match `^ *(\`{3,}\|~{3,})` (or treat a 4+-space run as an indented code block, also not live); add a contract test that a `## Card verification` row inside a 4-space-indented fence yields `{}` from `parse_artifact`. |
| CR-02 | 15 Data integrity | ❌ crit. | New (new code) | references/finding_guard.py:233 | `_parse_findings` fills `finding_refs` from `_extract_refs(line)` **and** `_bare_ids(line)` over the whole row, so `_silent_downgrades` accepts a `verified`→`failed` downgrade whenever any finding row anywhere contains the card's ID in any cell — including free prose. Probed: a report downgrading `guide.md#IMPL-1` to `failed` whose only row is `\| IV-01 \| low \| README.md:1 \| unrelated typo; mentions IMPL-1 only in passing \|` gives `ok (3 findings, 4 cards, 1 open)`, exit 0, with `open` listing only the typo — the regression vanishes. Replacing `IV-01` with `CR-99` also passes, so the documented "`IV-nn` row" requirement is not enforced at all. The module docstring at :967-971 claims the opposite. | Require the naming mention to come from a cell that is a ref/ID by itself, not free text anywhere in the row; restrict the accepted prefix to `IV-`; add the negative test (`grep -c 'in passing' tests/test_finding_guard.py` → 0 today). |
| CR-03 | 5/7 Security; Error handling | ❌ crit. | New (new code) | references/finding_guard.py:946 | `_active_at_ref` collapses three outcomes into one fail-open `return False`: path absent at base, `_git` timeout string, and any other non-zero `git show`. Only the first is safe. Probed: same tree, same tampered committed artifact — healthy git → `exit=1 ERROR: … committed lifecycle artifact is immutable`; `git show` wedged → `exit=0`, `ok (1 findings, 0 cards, 1 open)`, stderr empty. This is byte-for-byte the failure CLAUDE.md records as already fixed in `_default_base` — introduced by v10's CR-26 timeout fix, which routed timeouts into the error list at two call sites and not this one. No test covers it. | Give `_active_at_ref` the `(value, errors)` shape `_default_base`/`_changed_paths` use; treat only a clean non-zero `git show` as "not active"; add a `wedged_git("show")` case to `run_guard_in_process`. |
| CR-04 | 18 Injection boundary | ❌ crit. | New (old code) | references/untrusted-content.md:11 | The file declares itself "Shared boundary for every skill that opens content it did not author" and names "a repository you are auditing" first among its data sources. **No code-review skill cites it.** 10 of 20 skills do; `extended-code-review`, `redo-code-review`, `latest-changes-review`, `product-review`, `learn-project`, `kickstart`, `impl-guide`, `start-impl`, `impl-verify`, `session-wrap-up` are all absent — while `merge-reviews`, which reads only in-workspace reports, cites it. A review of a third-party repo fans up to 5 agents over arbitrary attacker-authorable content with no data-not-commands instruction. v10's CR-10 fixed the two vault readers it found and never asked the general question. Deleting the one live citation (`merge-reviews:11`) leaves the suite green, so the wiring is unguarded in both directions. | Cite the boundary on the mandatory path of the three code-review skills, `product-review`, `learn-project` and the three delivery skills; add a discovery-derived sweep (the `version_display_defects` shape) over every skill whose procedure reads a path it did not author. |
| CR-05 | 21 Output validation | ❌ crit. | New (new code) | extended-code-review/SKILL.md:92 | Four documented report templates emit more `## Findings` rows than `## Expected effects` rows, so a report written from them **fails the lossless check the same skill mandates**. Materialized verbatim and run: `ERROR: … ## Expected effects: every emitted finding needs one row; missing: …#CR-02, …#CR-03`, exit 1. Also `latest-changes-review/SKILL.md:144` (3 vs 1), `product-review/SKILL.md:179` (2 vs 1), `vault-review/SKILL.md:370` (3 vs 1). `DocumentedTemplateTests` reads `TEMPLATE_SKILLS = ("impl-guide","start-impl","impl-verify")` — 3 of the 10 emitters — so nothing sees it. CLAUDE.md already records this exact shape as fixed for `impl-verify`; it was reproduced in four skills the test does not cover. | Add the missing rows to all four templates and derive `TEMPLATE_SKILLS` from `findings_emitters()` rather than a literal tuple, so the eleventh emitter is covered the moment it exists. |
| CR-06 | 5 Security | ⚠️ med. | New (new code) | references/finding_guard.py:1111 | `--base` reaches `git diff … <base> -- docs/…` and `git show f"{base}:{path}"` unvalidated and without a `--` terminator, so an option-shaped value is consumed as an option. Probed on a repo with a tampered committed artifact: `--base=--output=/tmp/pwned_by_finding_guard` created that file (17 bytes) **and** printed `ok (1 findings, 0 cards, 1 open)`, exit 0, versus `--base HEAD` → immutability ERROR, exit 1. Git exits 0, so `returncode` never trips and CR-03 absorbs the resulting `git show` failures. Not remotely triggerable, but it is a gate reporting `ok` while comparing nothing. | Reject a `--base` starting with `-` at parse time; resolve it once via `git rev-parse --verify "$base^{commit}"` and pass `--` before the revision. |
| CR-07 | 15 Data integrity | ⚠️ med. | New (new code) | references/finding_guard.py:1139 | `if base:` treats `--base ""` as "no base", but because `args.base is not None` the warning branch at :1133 is skipped too — a fully silent hollow `ok`. Probed: `check --root . --base ""` → `ok (129 findings, 125 cards, 0 open)`, exit 0; in a scratch repo with a mutated committed artifact, default base → immutability ERROR exit 1, `--base ""` → `ok` exit 0. Reachable from CI: `.github/workflows/tests.yml:50` interpolates `${{ steps.guard-base.outputs.base }}`, which renders empty if that step fails to set its output. This is the `--root` fail-open class (v10 CR-20) in the sibling argument. | Reject an empty `--base` explicitly, alongside the existing `--root` validation. |
| CR-08 | 5 Security | ⚠️ med. | New (new code) | tools/probe_runner.py:235 | The module docstring (line 22) states the first refusal as "the target must exist, be a regular file, **and live under the root**". `validate` implements the first two and none of the third. Probed with `--root pr/root` and specs naming `../outside/victim.txt` and an absolute path: verdicts `green-control`/`green-control`, exit 0, and copies taken during the window show the out-of-root file was rewritten. The spec is authored by one agent and executed by another, so this is a cross-agent trust boundary; with CR-09 an escaped write can be left permanent. None of the 23 tests covers containment. | Require `target.resolve().is_relative_to(root.resolve())` and emit a `target-outside-root:` refusal otherwise; add `../` and absolute-path cases to `test_a_missing_or_symlinked_target_is_refused`. |
| CR-09 | 8/14 Defensive coding; Concurrency | ⚠️ med. | New (new code) | tools/probe_runner.py:336 | `_run` calls `subprocess.run(command, shell=True, …)` with **no `timeout`**, and it is called at :312 inside the window where the target's bytes have already been replaced (:306), before the `finally` restore (:314). Probed with `payload_new: ""` and `command: "sleep 10"`: at t=13 s the target read `[]`; `kill -TERM` left it `[]` permanently. Because the runner restores from a **working-tree** snapshot on an uncommitted round, `git checkout` is not a recovery. `references/finding_guard.py:831` sets `timeout=60` with a written rationale; this module has none (`grep -c timeout` → 0). | Add a bounded `timeout=` surfacing as a `refused`/`restore-failed` verdict; write the mutation via temp file + `os.replace`; install a SIGTERM/SIGINT handler that restores before exit. |
| CR-10 | 7 Error handling | ⚠️ med. | New (new code) | tools/probe_runner.py:314 | `finally: target.write_bytes(snapshot)` has no guard, and neither `execute` nor `main` handles exceptions, so a failed restore escapes as a raw traceback — losing three things at once: the tree stays corrupted, every already-measured probe result is discarded before `report`, and nothing names the file left mutated. The `restore-failed` verdict at :316 only covers a write that succeeds with differing bytes. Probed: a two-probe spec whose second command `chmod 444`s the target during the mutated run → `exit=1`, **stdout empty**, traceback `PermissionError`, and afterwards `b.py=[] mode=444`. | Wrap `measure` per probe so an exception becomes `Result(id, "restore-failed", …)`, always print the table, and abort remaining probes with an explicit "working tree left mutated at `<path>`". |
| CR-11 | 5/8 Security; Defensive | ⚠️ med. | New (old code) | design-prototype/tools/generate-fig.js:126 | `converter-policy.js:5` declares itself "the sole policy boundary for both classes of input" and `decode.js` honours it (`readBoundedFile`, `inflateBounded`). `generate-fig.js` imports only `resolveGenerationManifest` and enforces none of it on the schema-donor path — which its own help text says is any `.fig` the user exports from Figma. Probed: a 305,761-byte deflate-raw stream expands 1029× to 314,572,800 bytes; `zlib.inflateRawSync(bomb, {maxOutputLength: 128MB})` (the decode path) throws `ERR_BUFFER_TOO_LARGE`, while `pako.inflateRaw(bomb)` (this path) returned all 314 MB in 461 ms with no error. Two `JSON.parse(fs.readFileSync(...))` calls are likewise unbounded and untried. | Route the donor read and chunk-0 inflate through `CONVERTER_RESOURCE_BUDGET`/`assertWithinBudget`/`readBoundedFile`/`inflateBounded`; wrap both `JSON.parse` calls in a `GenerateFigError`. |
| CR-12 | 17 Quality feedback loop | ⚠️ med. | New (new code) | pyproject.toml:1 | There is no `[tool.coverage]` section, `.coveragerc` or `setup.cfg`, so `coverage report --include=` reports only files the run imported. **Deleting a module's tests removes it from the denominator instead of scoring it 0%.** Probed: running with `-p 'test_[!p]*.py'` (dropping all 23 `test_probe_runner.py` tests; 277 still pass) makes `coverage report --include='tools/*' --fail-under=47` print `TOTAL 48 stmts … 95%` and exit **0** — `probe_runner.py` (404 LOC) vanished entirely while the gate stayed green. Both floors also carry slack that cannot fire: 93% vs 82% (89 measurement points) and 83% vs 47% (119 points). | Add `[tool.coverage.run] source = ["tools", "references"]` so an unimported module reports 0%, and re-floor both gates to (actual − 2 pts) = 91 and 81, matching the Node-side ratchet logic. |
| CR-13 | 4/1 Tests; Code quality | ⚠️ med. | New (new code) | pyproject.toml:35 | `files = ["tools", "references/finding_guard.py"]` puts the entire `tests/` tree outside the type checker, so the published `mypy` gate reports "Success: no issues found in **4 source files**". `tests/` is 12,197 lines against ~1,700 lines of production code and holds all the derivation logic the lifecycle depends on (`tier_field_block`, `resolves_a_tier`, `mandatory_references`, `detection_classes`, `paths_added_before`), every module written with full annotations that are therefore decorative. Running the repo's own strict config over them surfaces 72 errors in 5 files, including real ones (invariance at `test_lightweight_contract.py:497`, `Any` return at `test_finding_guard.py:2585`). | Add `tests` to `[tool.mypy] files`, fix the genuine errors, and add a narrow `[[tool.mypy.overrides]]` for the `setUpClass` pattern. |
| CR-14 | 17/11 Quality loop; DevOps | ⚠️ med. | New (old code) | design-prototype/tools/package.json:24 | `lint` and `format:check` globs are rooted at `design-prototype/tools`, so `templates/proto-comments.js` (900 LOC) and `templates/proto-tools.js` (464 LOC) — runtime JavaScript embedded into every generated prototype — are outside both gates, though both are floored in the coverage baseline. This is asymmetry, not exclusion. Probed: `npx prettier --check ../templates/*.js` → `Code style issues found in 2 files`, exit **1**, while `npm run format:check` exits 0; eslint cannot reach them at all ("File ignored because outside of base path"). 1,364 LOC of shipped source is unlinted and currently non-conforming. | Move `eslint.config.js` to `design-prototype/` (or widen its `files`), add `"../templates/*.js"` to both scripts, run `npm run format` once, and mirror the `INVENTORY_ROOT` approach so the root cannot silently re-narrow. |
| CR-15 | 4/17 Tests; Quality loop | ⚠️ med. | New (new code) | design-prototype/tools/quality/executable-quality-baseline.json:56 | Six of 17 floored files sit below their current measurement, led by `generate-fig.js` — the 616-line `.fig` export, the skill's headline deliverable: floor `58.6/34.52/55.56` against actual `69.16/65.26/70.37`, i.e. **30.74 branch points**, 14.81 function points and 10.56 line points of silent regression headroom. `decode.js` carries 14.99 line / 17.98 function points. Eleven files are floored exactly at measurement, which is what makes this a missed re-floor rather than a design choice. | Re-floor the six files in the same commit that reads the measurement, and make the re-floor a step of `run-node-coverage.js` — it already holds the parsed report, so it can print per-file slack and fail when slack exceeds a small tolerance. |
| CR-16 | 16/1 File size | ⚠️ med. | **Persists** | design-prototype/tools/comments.js:1 | 1,403 LOC in one file with 22 named exports — past both the >1000 LOC red flag and the 20-export god-module signal. Unchanged since v10 (1403 → 1403). v10's CR-16 named it and the operator's triage explicitly scoped the split out as deferred tech debt ("when next touched"); the ratchet half of CR-16 was verified resolved. Re-raised because it is still true, not because the deferral was wrong. Four clean seams are already visible in the export list: Firebase/store access, config schema, reply parsing/validation, CLI/dump formatting. | Split into `comments-store.js`, `comments-config.js`, `comments-replies.js` and a thin CLI, keeping `module.exports` re-exporting all 22 names so no caller or baseline key changes; add the new basenames to the baseline in the same commit. Or re-affirm the deferral with a fresh decision row. |
| CR-17 | 1/4 Code quality; Tests | ⚠️ med. | New (old code) | design-prototype/tools/README.md:120 | The README publishes coverage floors that are not the enforced ones **and instructs readers to defend the published numbers**: "The existing suite-count floor remains 52 tests; the new versioned renderer floor is 55% / 30% / 50% … never lower a declared renderer floor." The live gate enforces `minimum_tests: 89` and `render.js` at `65.5/41.27/56.76`. Line 91's sample receipt shows `"tests":56` against a real run printing `"tests":89`. A maintainer honouring the README's own rule could lower the real floors to 55/30/50 and believe they had complied. | Delete the numbers and point at the baseline JSON as the single source, or derive them — the JSON is machine-readable, so a two-line assertion in `executable-quality.test.js` can pin that any floor quoted in the README matches the baseline. |
| CR-18 | 4/23 Tests; Evaluation | ⚠️ med. | New (new code) | impl-verify/SKILL.md:202 | Both delivery templates' `## Probe results` sections ship with **no contract assertion** — CLAUDE.md's recorded "sixth shape", named there as reproduced by the 0837 round and still unfixed. Probed twice independently: deleting the `impl-verify` section (688 B) → all 300 tests green, reddened set **∅**; gutting `start-impl/SKILL.md:341` byte-neutrally → green, **∅**. Non-byte-neutral deletion of the `start-impl` copy reddens only `test_the_recorded_family_maximum_matches_a_live_remeasure`, a byte-count equality whose failure message tells the integrator to *re-record the number* — i.e. to accept the deletion. Both sections define the probe verdict vocabulary and the "record the set difference, never a raw failure total" rule CLAUDE.md calls load-bearing. | Pin both sections the way `IterationLedgerContractTests` pins the ledger heading: heading presence, verdict vocabulary as a set equality checked both ways, and the set-difference clause — one assertion per skill so a single deletion cannot leave the sweep quiet. |
| CR-19 | 2/1 Architecture; Code quality | ⚠️ med. | New (old code) | references/documentation-integrity.md:8 | Two shared references are unreachable from any active instruction yet symlinked into all 20 skill directories, and **both state things that are false**. `documentation-integrity.md:8` describes "the repository-wide integrity test" — `tests/test_documentation_integrity.py` was deleted in `f1f4cad` with no replacement. `skill-byte-budget.md:11` says "There are no waivers or transition manifests" while `tools/skill_payload_budget.py:21` ships `TARGET_EXEMPTIONS` with one active waiver that CLAUDE.md documents. Probed: replacing both bodies with a stub leaves the suite green (300 tests, `green-control` both). Root cause is a one-directional guard — `test_lightweight_contract.py:346` asserts every cited reference exists; nothing asserts the converse. | Delete both files, and add the reverse sweep: every `references/*.md` must be named by at least one tracked active instruction, with deliberate exceptions recorded as named entries the way `TARGET_EXEMPTIONS` is. |
| CR-20 | 11 DevOps | ⚠️ med. | New (new code) | tests/test_version_consistency.py:29 | `WORKFLOW_RUN = re.compile(r"^\s*run: (python -m coverage .*)$")` narrows the docs↔CI comparison to coverage commands only, so **13 of the 16 CI steps are compared against nothing**, while the module docstring claims the guard is derived from the invariant "CI runs those same commands". Probed: deleting the entire `Skill byte budget` step from the workflow → `Ran 300 tests, OK`. The doc↔doc equality does work (control: changing `--fail-under=47` in README.md alone fails `test_every_documented_gate_block_copy_is_identical`). | Extract every `run:` line whose command starts with `python`/`node`/`git ls-files`/`npm`, normalise `python `→`python3 `, and assert set-equality against the documented block with a named exception list for the three deliberate divergences (`--base`, the omitted `.`, the `\|\| true` redirect). |
| CR-21 | 11 DevOps | ⚠️ med. | New (old code) | start-impl/SKILL.md:298 | Both bump procedures mandate `git tag v{version}` and `session-wrap-up` step 2 *reads* the newest tag to assess the next bump — but nothing enforces it. Measured: **15 of 57 changelog releases carry no tag**, including the entire 5.0.0→5.5.0 range (9 consecutive). `grep -rn "git tag\|refs/tags\|describe --tags" tests/ tools/ references/*.py` returns nothing. The gap is invisible today only because the newest release happens to be tagged (`v5.10.1` = `version.txt`) — the procedure produced 15 misses without ever tripping. v10's CR-08 fixed the tagging step; nothing pins that it runs. | Add a test asserting a tag exists for `version.txt`'s version (skipping outside a work tree), plus a floor that the untagged-release set does not grow; backfill the 15 tags or record the gap explicitly. |
| CR-22 | 10 Configuration | ⚠️ med. | New (old code) | .gitattributes:3 | The rule reads `.review-lineage/v4/events/*.json -text` with the comment "They are evidence, not text to normalize on checkout." **That path no longer exists** — 0 tracked entries. The evidence moved to `.review-lineage-archive/20260731-v4/v4/events/`, where 945 tracked JSON files now sit outside the rule. Probed: `git check-attr text` on a real archived file → `text: unspecified` (subject to normalisation); on the dead path → `text: unset` (protected). The protection applies to zero files and is withheld from all 945. Same class as CLAUDE.md's own "prune a stale allowlist entry" convention: a stale path that reads as enforced. | Change to `.review-lineage-archive/**/events/*.json -text`, and assert that every `.gitattributes` pattern matches at least one tracked path — the invariant, not today's paths. |
| CR-23 | 12/13 Observability; Dependencies | ⚠️ med. | New (old code) | .github/workflows/tests.yml:3 | Triggers are `push`, `pull_request`, `workflow_dispatch` — no `schedule:`. The npm-audit policy gate, the repo's only vulnerability alarm, fires only when someone pushes, so a newly published advisory against unchanged locked dependencies produces no signal for as long as the repo is quiet. There is also no update mechanism: `find .github -type f` returns exactly one file; `dependabot.yml`, `renovate.json`, `.renovaterc` all absent. Not hypothetical here — the `uuid` override exists precisely because a transitive advisory landed against unchanged deps. | Add `schedule: - cron: '0 6 * * 1'` so the prototype-tools job runs weekly against the committed lockfile, and add `.github/dependabot.yml` with npm (`/design-prototype/tools`) and pip entries. |
| CR-24 | 9 Readability | ⚠️ med. | New (old code) | brain-memory/codex-setup/install.sh:1 | `brain-memory/codex-setup/` holds 3 tracked files added in the original bootstrap commit and never touched since, and **nothing in the repository references the directory** (`grep -rl "codex-setup"` → 0 files: no SKILL.md, README, test, CHANGELOG entry or script). The live bootstrap is `brain-memory/setup/`, which README, CLAUDE.md, AGENTS.md and a contract test all point at. The two dead scripts are nonetheless swept by the shellcheck gate, and a newcomer opening `brain-memory/` sees two competing installers with no signal which is live. | Delete the directory (Git history preserves it, as with the retired lineage graph), or reference it from `brain-memory/SKILL.md` and give it a contract test the way `setup/` has one. |
| CR-25 | 15/11 Data integrity; DevOps | ⚠️ med. | New (new code) | .github/workflows/tests.yml:39 | `base="HEAD^"` is the fallback for every event that is not a push with a reachable `github.event.before` — `workflow_dispatch`, the first push of a new branch (zero SHA), and any push after a force-push. On those runs the immutability guard inspects only the **last commit**. Probed at tool level: commit 1 silently deletes a `critical` finding row plus its effects row from a committed report, commit 2 unrelated → `--base "HEAD^"` gives `ok (1 findings, 0 cards, 1 open)`, exit 0, with the finding gone from `open`; `--base "HEAD~2"` gives the immutability ERROR, exit 1. | Use `${{ github.event.pull_request.base.sha }}` for PRs and `git merge-base origin/main HEAD` for the `before`-unavailable cases; never let the fallback be a single commit. |
| CR-26 | 18/21 Prompt quality; Output validation | ⚠️ med. | New (new code) | impl-verify/SKILL.md:103 | The line requires an `IV-nn` row for a downgrade to "`failed`/`blocked`". The shared contract (`references/review-lifecycle.md:65-66`) and the guard (`references/finding_guard.py:995`) both use `{"failed","partial","blocked"}`. An agent following the skill literally omits the row for a `partial` downgrade and produces a report failing the check the same skill mandates at line 336. Probed: such a report → `ERROR: … downgrades verified …#IMPL-01; reopening a verified card requires an IV finding row naming it`, exit 1. CLAUDE.md states the rule correctly; only this restatement is narrow. | Change to `failed`/`partial`/`blocked`, or replace the restatement with a citation; assert that the outcome words in the skill's restatement equal the guard's downgrade set read from source, as `guard_outcome_vocabularies()` already does elsewhere. |
| CR-27 | 20 Orchestration | ⚠️ med. | New (new code) | references/goal-loop.md:76 | CLAUDE.md states as a convention that any autonomous loop owes the four-element termination contract, whose first element is "the progress measure is the open **set** … not just its count". `goal-loop.md:76` defines its stall as "weighted open findings did not strictly decrease for {K} consecutive iterations" — a count — and the shipped Polish condition string at :106 encodes the same count. `review-cycle/SKILL.md:122` says the count is "never a terminator" and gives the reason, then :132 cites `goal-loop.md` as the authority for the K default — so the two files are wired together while disagreeing on what K counts. `goal-loop.md` also carries no subject-recurrence element. | Restate the stall over the open ref set, regenerate the condition template, add the subject-recurrence gate as a citation, and extend `ReviewCycleTerminationContractTests` to sweep every file defining an autonomous loop. |
| CR-28 | 5 Security | ⚠️ med. | **Persists** | .claude/settings.json:15 | The standing-approval allowlist contains `"Bash(find *)"`, `"Bash(cp *)"` and `"Bash(cd *)"`. v10's CR-28 named the broad `cp *` in its problem text; its recommendation covered only the stale entry and `git push*`, both of which are verified fixed (`lineage-v4.py` gone, `git push*` gone). The breadth half was never addressed and persists. `find` with `-exec`/`-delete` is arbitrary execution and deletion under a prefix approved as a read-only helper; `cp` is arbitrary overwrite of any user-writable file, including `.claude/settings.json` itself, `~/.claude/CLAUDE.md`, and the session-start hooks `brain-memory` installs as executables. This toolkit's job is reading agent-authored Markdown, so an injected instruction reaches an already-approved destructive verb. No path-naming entry is stale. | Narrow to the used shapes (`Bash(find . -name*)`, `Bash(find . -type*)`) and drop `Bash(cp *)` and `Bash(cd *)` — the tools use absolute paths and Bash already persists cwd. |
| CR-29 | 10 Configuration | ⚠️ med. | New (old code) | references/baseline-allowlist.md:71 | `"Bash(git stash*)"` sits under `## Tier 3 — Local state changes (reversible)`, and the entry is live at `.claude/settings.json:21`. `git stash drop` and `git stash clear` are not reversible — they discard work with no reflog entry a normal recovery reaches. The file's own exclusion list rejects `git checkout*` ("`checkout .` destroys work") and `git clean*` two sections down, applying exactly the criterion `git stash*` fails. `session-wrap-up/SKILL.md` restates the rule and CLAUDE.md's conventions say "avoid broad destructive Git commands" — the toolkit states this three times and ships a default violating it. No assertion reads this repo's own allowlist. | Narrow to `git stash push*`/`list*`/`show*`/`pop*`, move `drop`/`clear` to the NOT-included list with the one-line reason the neighbours carry, mirror into `.claude/settings.json`, and add a test asserting no allowlist entry matches the documented destructive set. |
| CR-30 | 21/20 Output validation; Routing | ⚠️ med. | New (new code) | references/review-lifecycle.md:31 | The canonical-rows contract enumerates the stable-ID vocabulary as `CR/LCR/PR/UX/CONV/LEG/VAULT/IV/OP` — **`EFF-nn` is absent**, though the guard accepts it (`FINDING_TOKEN`, :23), `outcome-review/SKILL.md:18` mandates it for every row that skill emits, and CLAUDE.md documents it. An author reading the shared contract — the file every workflow skill is told to follow first — concludes `EFF-nn` creates no finding identity. The same stale list is restated at `references/conversion-review-modes.md:16`, where it is load-bearing: it is the premise of the documented `HAND-nn` exclusion. | Add `EFF-nn` to both lists and derive the enumeration from `FINDING_TOKEN` in a contract test, the way `guard_outcome_vocabularies()` already reads the outcome sets out of the guard's AST. |
| CR-31 | 21 Output validation | ⚠️ med. | New (new code) | impl-guide/SKILL.md:64 | Step 1.1 instructs saving `operator-findings-YYYYMMDD-HHMM.md` with one `OP-nn` row per actionable item. That report mints findings, so `review-lifecycle.md:126` binds it to one `## Expected effects` row per finding. `impl-guide` mentions "Expected effects" **zero** times, and `tests/test_skill_behaviour.py:1378` explicitly asserts it is a card-only skill never asked for the section. The guard's check is presence-gated by design, so the resulting report ships defective and `check` exits 0 — silently. `outcome-review/SKILL.md:112-117` then classifies exactly that report as class C. The toolkit's most common entry point for conversation-born findings manufactures the defect its own effect-measurement skill exists to catch. | Give Step 1.1 an `## Expected effects` obligation for the report it writes, and narrow `test_a_card_only_skill_is_never_asked_for_expected_effects` to `start-impl` alone, or key the sweep on the report a skill *instructs writing* rather than the template it documents for itself. |
| CR-32 | 20/23 Routing; Evaluation | ⚠️ med. | New (new code) | tests/fixtures/skill-behaviour/routing-briefs.json:1 | `merge-reviews` and `open-threads` are full `review`-family members and declared `evidence_skills`, yet **no brief names either as an expected owner** and neither wins any brief when the real matcher runs over all 31. `test_every_family_and_every_installed_skill_is_accounted_for` requires every *family* to have a brief, not every skill, so the gap is invisible: their descriptions could collapse to nonsense and the sweep stays green. `families.json` explains why `kickstart`/`learn-project` carry no briefs; it offers no reason for these two. Meanwhile `learn-project` is measured *winning* another family's brief (1.4137 on the experience a11y paraphrase against `ux-review`'s 0.1458). | Add an owner brief for each, and strengthen the accounting test to require every skill in a family's `skills` list to own at least one brief or carry a declared gap — the pattern `evidence_skills`/`gaps` already uses. |
| CR-33 | 22 LLM costs | ⚠️ med. | New (new code) | extended-code-review/SKILL.md:48 | Five skills instruct launching sub-agents (`extended-code-review`, `redo-code-review`, `vault-review`, `impl-guide`, `start-impl`) but only three cite `references/runtime-execution.md`, and only the three delivery skills carry a `Reasoning tier` at all. The three review fan-outs state no model, effort, launch-call choice, workspace mode or HEAD precondition. The toolkit's entire cost-governance apparatus — three tiers, a dated price-calibrated model×effort table, an escalation ladder — therefore covers 3 of 20 skills and none of the most expensive invocations it performs (a full code review is 5 agents × full codebase; a default conversion review reads 110,564 B in one shot). | Widen the adapter's scope sentence from "when a guide is about to be executed by more than one agent" to any multi-agent launch and cite it from the three review skills, or state in each why review agents need no tier; assert that every skill instructing an agent launch resolves a tier or records why not. |
| CR-34 | 19/16 Context management | ⚠️ med. | New (new code) | CLAUDE.md:393 | The gotcha instructs sizing additions to `review-lifecycle.md` against "`review`'s headroom (2,801 B at `4e1ab9b`)". That figure is verifiably that commit's, but the **live headroom is 316 B** — the recorded value is 8.9× the truth, and following the gotcha breaches the ceiling and reddens `test_no_invocation_exceeds_its_family_ceiling`. `review-lifecycle.md` (12,509 B) is on the mandatory path of 16 skills, so any addition moves the review family. The same gotcha ends "measure with `invocation_bytes()` rather than trusting a recorded rationale" — advice its own inlined figure does not follow. Independently confirmed by two agents. | Replace the inlined figure with the command that produces it, or re-floor the review ceiling under the fixture's own `headroom_rule` (55,684 × 1.10 → 62,000 B). |
| CR-35 | 24 Output language | ⚠️ med. | New (old code) | references/repo-language-policy.md:5 | The repository-language boundary is stated well and enforced nowhere. Probed byte-neutrally: changing the core rule from "in **English** unless…" to "in **Klingon** unless…" left the suite at exit 0 with an empty reddened set; deleting the only SKILL.md bullet that states the English default (`review-cycle:356-357`) likewise stayed green. `grep -rn "repo-language-policy" tests/` returns nothing at all. Wiring is thin against the claim: the policy declares itself binding on "source code, identifiers, comments, docstrings, documentation, reports, implementation guides, test names, and commit messages", yet only 2 of 20 skills cite it, and none of the four delivery skills that write guides and reports reaches it. Area 24's own "validator coverage of language" bullet is unmet. | Pin the policy's normative claims as a bold-span set equality (the `SubjectRecurrenceContractTests` shape), and cite it from the delivery skills that produce repository-facing artifacts. |
| CR-36 | 20 Orchestration | ⚠️ med. | New (new code) | review-cycle/SKILL.md:322 | The ledger rule justifies routing rows to a separate file with "the plan is a committed lifecycle artifact and the immutability guard forbids rewriting one, so an instruction to append to it could never be carried out", and `IterationLedgerContractTests` pins that sentence as a required literal. **The premise is false.** `guard_changes` raises the immutability error only when `_active_at_ref` finds a complete five-field `## Handoff` in the committed version, and the cycle plan format deliberately carries none (`families.json` records that as intentional). Probed: committed a plan in the documented format, appended a ledger row, ran `check --base HEAD` → `ok (0 findings, 0 cards, 0 open)`, exit 0. The separate-artifact instruction is still right; a test now pins a false statement about how the guard behaves. | Restate the reason on grounds that hold (the no-overwrite convention; the goal-loop evaluator reads the transcript), or give the cycle plan a five-field Handoff so the guard genuinely covers it; update the pinned literal either way. Check the same premise at `references/goal-loop.md:81`. |
| CR-37 | 18/22 Prompt quality; Costs | ⚠️ med. | New (new code) | references/review-areas.md:9 | Area 18's own checklist asks "Monolithic spec file read by N agents? → should be split (each agent reads only its section)". `review-areas.md` is 12,388 B covering 24 areas in one file, on the mandatory path of three review skills, and both `extended-code-review:48` and `redo-code-review:55` then instruct handing each of up to 5 cluster agents "its area checklist subset" — a slice the orchestrator must extract by hand, because no per-cluster file exists to point at. Every other multi-area checklist is already split (5 conversion, 6 legal, 4 ux files). CLAUDE.md states the convention, so this is the one violation of a rule the repo already wrote down. | Split into `references/code-review-areas-01-04.md` … `-18-24.md` along the cluster boundaries the file already defines, keep the cluster split and index in `review-areas.md`, and have the review skills hand each agent an exact path. This also buys the review family the headroom CR-34 is about. |
| CR-38 | 21/15 Output validation; Data integrity | ⚠️ med. | New (new code) | outcome-review/SKILL.md:318 | `outcome-review` has run **twice and measured zero effects both times**. Both runs deferred because their source findings were still open, wrote `Scope: none` and `Next: none`, and nothing downstream references them. Those findings are now closed (`open` → 0/129), so both re-runs are genuinely owed — but no derived state records that. Line 318 gives one Handoff shape to two semantically opposite outcomes: "every observable moved" and "nothing was eligible to measure yet". The `…-1240` report itself flagged the distinction in prose, which is exactly where the toolkit says state must not live. Consequence: `finding_guard.py open` reports 0 while work is owed, and that open **set** is the progress measure `review-cycle`'s termination contract uses — an autonomous loop terminates declaring success. Net: no finding in this repository has ever had its expected effect measured, and the progress measure cannot say so. Rated medium, not critical: no integrity guard is bypassed and the recovery is a re-run. | Distinguish the two empty cases — an "eligible set was empty" run should emit a deferral the graph can see (a finding whose expected effect is that the source findings have left `open`), or `review-cycle` must carry the pending-measurement set as a fifth termination element. |
| CR-39 | 1/9/2 Code quality; Readability; Architecture | 💡 low | New (new code) | references/finding_guard.py:720 | `analyze()` is 97 lines and the **only** non-trivial function in the module with no docstring, in a file where `_parse_decisions` carries 56 docstring lines for 79 code lines and `_parse_effects` 36 for 62. It runs at mixed abstraction levels across ten concerns and includes a **side effect invisible from the call site** — mutating `artifact.decisions` at :796 — which is what keeps a refused discharge from doubling as the closure it refuses, a subtle rule buried inside the longest function. Three functions breach the repo's own >50-line flag (97/79/62); no lint rule catches it (`pyproject.toml:31` selects no complexity check). Found independently by two agents. | Extract `_index`, `_reference_errors`, `_decision_errors`, `_coverage_errors`, leaving `analyze()` as the composition; give the discharge step a named function whose docstring states the mutation. Optionally add `PLR0915`/`C901` at today's measured worst case. |
| CR-40 | 2/4/16 Architecture; Tests; Size | 💡 low | New (new code) | tests/test_finding_guard.py:1 | Commit `dab9a20` split `tests/test_lightweight_contract.py` (108,122 B) on the stated ground that "nothing bounds a test module. It was the largest single file an agent had to hold in context." That was measurably false then and now: `test_finding_guard.py` was 114,615 B at `dab9a20~1` and is 114,615 B / 2,893 lines today — **6% larger than the file split for being the largest**. The identified root cause was also not addressed: `skill_payload_budget.py:43` globs only `*/SKILL.md`, and the behaviour ceilings measure skill invocations, so no gate sees a test module at any size. | Apply the same class-seam split (its classes already separate parser mechanics, Git-backed immutability, decisions, discharges, expected effects), or — better, since it closes the class — add a byte ceiling for `tests/*.py` with current measurements recorded. |
| CR-41 | 3 Duplication | 💡 low | New (new code) | tests/support.py:7 | The docstring justifies leaving duplication standing by counting "the two heading-section extractors". There are **three**: `finding_guard.py:139` `_section`, `test_skill_behaviour.py:302` `section`, `contract_support.py:158` `section_body`. The Rule of Three is met and the stated justification no longer separates the pair that matters — `_section` and `section` agree on return type *and* missing-heading behaviour, differing only in a `.strip()`. That difference is a live divergence: a template heading written as `## Card results␣` is a section to `documented_outcomes` and invisible to the guard, so the test would validate an outcome table the guard never parses. | Promote one extractor to `tests/support.py` (or reuse `GUARD._section`, for which `GUARD._extract_refs` is precedent) and remove the strip-vs-exact divergence; update the docstring's count either way, since it is the load-bearing record of why the duplication is allowed. |
| CR-42 | 1 Code quality | 💡 low | New (new code) | references/review-lifecycle.md:92 | Two active instructions cite other files by line number — `impl-guide/SKILL.md:78-79` and `references/runtime-execution.md:51` — the exact form `references/documentation-integrity.md:5-9` forbids. Both are accurate right now, but both targets are edited nearly every round and nothing checks either pointer. `CLAUDE.md:147` is the more consequential: it exists specifically to stop someone adding a list of effort values at that line, and it silently stops pointing at anything the moment a line is inserted above it. | Rewrite both as heading citations in the prescribed form, which survives an edit above the target. If the convention is being kept it needs a guard; if abandoned, `documentation-integrity.md` should go (CR-19) rather than contradicting live practice. |
| CR-43 | 8 Defensive coding | 💡 low | New (old code) | design-prototype/tools/generate-fig.js:57 | `run(bin, args, opts, deps)` is `execFileSync` with no `timeout` and no `maxBuffer` — used for `unzip` on an attacker-supplied `.fig`, `sips` on an arbitrary image, and `zip` over the staged output. A corrupt archive that makes `unzip` spin, or a `sips` that hangs on a malformed image, blocks the export indefinitely. `converter-policy.js` already defines `deadlineMs: 90_000`/`cleanupMs: 5_000` for exactly this and the browser tools use them; this file does not. | Add `timeout: CONVERTER_RESOURCE_BUDGET.deadlineMs` and `killSignal` to `run`'s options, converting `ETIMEDOUT` into a `GenerateFigError` naming the binary. |
| CR-44 | 8 Defensive coding | 💡 low | New (old code) | design-prototype/tools/generate-fig.js:115 | Two `fs.mkdtempSync` directories are created and never removed — `:115` (`figschema-*`, the extracted donor) and `:511` (`figout-*`, the whole staged export including every embedded image). Neither has a `finally` or exit cleanup, so every run leaks a directory in `os.tmpdir()`, the second leaving prototype image assets readable in a world-traversable location. `converter-policy.writeFileAtomically` does clean its temporary sibling on failure. | Wrap both in `try/finally { fs.rmSync(dir, {recursive: true, force: true}) }`. |
| CR-45 | 7 Error handling | 💡 low | New (old code) | brain-memory/setup/setup.sh:124 | `BACKUPS+=("$path::$backup")` is the only touch of the array besides its declaration — **nothing reads it**. `--apply` performs a sequence of independent writes (MCP config → `config.json` → hook script → `hooks.json`/`settings.json` merge → `CLAUDE.md`/`AGENTS.md` block), each of which can `die`, so a mid-sequence failure leaves the user's home half-configured with backups scattered, no rollback and no summary of what changed. The `cleanup` EXIT trap removes only temp files. This is the one place in the repo that rewrites `~/.claude/settings.json` and `~/.claude/CLAUDE.md`. | Consume `BACKUPS` in an error path (`trap 'restore_backups' ERR`, or at minimum print them on `die`), or delete the array — a collected-and-ignored recovery record reads as a rollback that does not exist. |
| CR-46 | 7/4 Error handling; Tests | 💡 low | New (old code) | brain-memory/setup/doctor.sh:299 | `check_session_quality` sweeps a filename glob and then unconditionally reports `pass "sesje: sprawdzono $total wpisów…"`. With `total=0` it prints `OK` and exits 0 having validated nothing. Probed against a synthetic home: 100 conforming notes → `OK … sprawdzono 100 wpisów`; the same notes moved out of the glob → `OK … sprawdzono 0 wpisów; kontrakt 3: 0`, `exit=0`. This is the repo's own recorded "a sweep listing only already-clean files" class, in a script on the `.claude/settings.json` allowlist. | `warn` or `fail` when `total` is 0 while `AI/Sessions/` contains `*.md` the sweep did not match, naming the skipped count. |
| CR-47 | 6 Performance | 💡 low | New (old code) | brain-memory/setup/doctor.sh:189 | `validate_session` runs `frontmatter_block "$note" \| grep -Eq "$pattern"` once per required field — 13 base plus 4 contract-3 — so each note re-reads and re-parses its own frontmatter through a fresh `awk`+`grep` pair ~19 times. Probed on a synthetic 100-note vault: 4.899 s wall, 2.24 s user + 3.85 s system, the system time being subprocess fan-out; ~50 s at 1,000 notes. | Capture `frontmatter_block "$note"` once into a variable and match against it (`grep -Eq "$pattern" <<<"$block"`), collapsing ~19 process pairs per note to one. |
| CR-48 | 8 Defensive coding | 💡 low | New (old code) | brain-memory/setup/doctor.sh:312 | `output="$("$bin" mcp get "$MCP_NAME" 2>&1 \|\| true)"` invokes an external agent CLI with no timeout; likewise `setup.sh:340`, `:349`, `:359` and `:380`. A hung or network-blocked CLI freezes the script indefinitely, and `doctor.sh` is on the allowlist and run routinely. The SSH invocations in the same files correctly carry `ConnectTimeout=10`, so the pattern is applied inconsistently. | Wrap the four agent-CLI calls in a bounded runner and treat expiry as a distinct FAIL/`die` rather than a hang. |
| CR-49 | 5/11 Security; DevOps | 💡 low | New (old code) | .github/workflows/tests.yml:22 | No job or step carries `timeout-minutes` (`grep -c` → 0), so a hung `npm ci`, a wedged `git` inside the guard, or a spinning Node test burns the 6-hour default. (The action-SHA-pinning half of v10's CR-27 is **excluded** here: the operator rejected it on 2026-08-03 with the revisit condition "a third-party action enters the workflow, or the token gains a write scope" — neither has occurred, all five actions remain first-party and `permissions` remains `contents: read`.) | Add `timeout-minutes` to both jobs (10-15 is ample — the full Python suite runs in ~14 s). |
| CR-50 | 7 Error handling | 💡 low | New (new code) | references/finding_guard.py:826 | `_git` catches only `subprocess.TimeoutExpired`. `FileNotFoundError` (git absent from PATH) and any other `OSError` propagate uncaught through `_default_base`/`_changed_paths`/`_active_at_ref`. Probed with `PATH` reduced to a directory holding only `python3`: both `check --base HEAD` and a bare `check` exit 1 (correctly fail-closed) but emit a bare traceback instead of the module's `ERROR:` line — no context about which guard ran or what to do. Every other failure in this tool produces a structured message. | Widen to `(subprocess.TimeoutExpired, OSError)` and return `f"git {args[0]} failed to launch: {error}"`, which the existing error channels already route. |
| CR-51 | 13 Dependencies | 💡 low | New (old code) | design-prototype/tools/package.json:29 | `firebase-admin@^14.2.0` — a full server-side SDK — is required at exactly one lazy call site (`comments.js:514`) for six Firestore touchpoints. It costs ~33 MB of the 126 MB install across 215 packages, and — measured — it is the **sole** path to the advisory that forced the `overrides` entry: `npm ls @google-cloud/storage` shows `firebase-admin@14.2.0 → @google-cloud/storage@7.21.0` as the only edge. `@google-cloud/firestore` alone would cover all six touchpoints and likely retire the override. Verified in the same pass that the override is still required today: rebuilding the lock without it resolves `uuid@9.0.1` on two paths and `npm audit` reports 6 moderate vulnerabilities via advisory 1119441. | Evaluate swapping to `@google-cloud/firestore`; if `npm ls uuid` then resolves clean, remove `overrides` per its own documented exit condition. If rejected, record why in the existing `"//"` block so the next audit does not re-litigate it. |
| CR-52 | 12 Observability | 💡 low | New (old code) | design-prototype/tools/quality/check-npm-audit.js:231 | The gate's most common failure prints only `UNAPPROVED_ADVISORY: 1119441` and exits 1 — no package, severity, range, dependency path, or name of the audit file it read, on either stream. Probed against an audit produced without the override: exactly that one line. The operator has an advisory number and nothing else. `EXPIRED_EXCEPTION`, `UNMATCHED_EXCEPTION` and `ADVISORY_SCOPE_MISMATCH` share the shape. CI mitigates via an uploaded artifact; the local gate documented in CLAUDE.md/README/AGENTS has no fallback. | Extend the advisory-class error detail with package, severity, vulnerable range and the shortest dependency path — all four already in the parsed audit object — plus the audit file path. |
| CR-53 | 12 Observability | 💡 low | New (old code) | brain-memory/setup/doctor.sh:85 | `check_marker` counts start and end markers into `$starts`/`$ends`, then discards both. The failure cannot distinguish 0 markers (never installed) from 2 (double-applied setup) from 1-and-0 (truncated block) — three different repairs behind one message — and it does not name the file, unlike the `fail` two lines above. | Interpolate both counts and the path, e.g. `fail "$label: $file ma start=$starts end=$ends, oczekiwano 1/1"`, keeping the Polish CLI-output exemption the language policy grants this script. |
| CR-54 | 10 Configuration | 💡 low | New (old code) | .claude/settings.json:39 | No entry matches `python3 -m coverage` (gates 1-3 of 16), `shellcheck` (gate 9), or `tools/probe_runner.py` — a first-class tool named in CLAUDE.md and both delivery templates. An agent running the repository's own documented gate list prompts on 4 of 16 commands and on every probe run, in a repo whose delivery loop is "run the gates, then probe". All three are strictly read-only and belong in Tier 1/2 of the repo's own taxonomy. | Add `"Bash(python3 -m coverage*)"`, `"Bash(shellcheck*)"`, `"Bash(python3 tools/probe_runner.py*)"`, and propose the first two for Tier 2 of `references/baseline-allowlist.md`. |
| CR-55 | 15 Data integrity | 💡 low | New (new code) | references/finding_guard.py:25 | `FINDING_ID` is case-sensitive, so a lowercase ID creates no identity — and unlike other malformations the Handoff Scope cross-check does not catch it, because `ANY_ID` is equally case-sensitive and finds nothing in Scope either. Probed: a report whose row is `\| cr-07 \| a \|` with `- Scope: cr-07` gives `ok (2 findings, 4 cards, 0 open)`, exit 0 — the emitted finding never enters the graph and nothing warns. By contrast `\| **CR-07** \|` with `- Scope: CR-07` IS caught with an explicit error. The safety net exists but has a case-shaped hole. | Warn when a first cell matches the finding-token shape case-insensitively but not `FINDING_ID` — a one-line check that names the row and fails the run. |
| CR-56 | 16/10 Size; Configuration | 💡 low | New (old code) | .gitignore:8 | `.gitignore` covers `.ruff_cache/`, `.mypy_cache/`, `.coverage`, `*.egg-info/` and `__pycache__/` but **not** `.pytest_cache/`, which is present on disk at 68 K. `git check-ignore .pytest_cache` exits 1, so a `git add -A` — a routine step in the documented "stage the report and re-run the gates" flow — would commit generated cache into a repo whose convention is "keep generated caches outside the repository when practical". | Add `.pytest_cache/` to the same block. |
| CR-57 | 14 Concurrency | 💡 low | New (new code) | references/runtime-execution.md:222 | The `## Mandatory HEAD precondition` — written *because* two of three agents in the 2026-08-02 round were provisioned at a stale base — is enforced by nothing executable. The only guard is `tests/test_runtime_execution_contract.py:707` asserting the *string* `"rev-parse HEAD"` appears in the document. The same holds for the disjoint-ownership rule: `grep -rln 'disjoint'` over `*.py`/`*.sh`/`*.js` hits only the two contract-test files, so nothing verifies at run time that two agents' file lists are disjoint. This is CLAUDE.md's own "sixth shape" applied to the toolkit's only real concurrency control. (This audit ran five agents in one shared tree and observed two transient cross-agent dirty states.) | Ship a small executable pre-launch check taking each agent's ownership list plus the expected base SHA: fail on any path in two lists, print `git rev-parse HEAD` for comparison; cite it from the adapter. |
| CR-58 | 22/16 Costs; Size | 💡 low | New (new code) | tools/skill_payload_budget.py:95 | `main()` returns 1 only for `over_cap or stale`, so a skill over the 30,000 B target with **no** `TARGET_EXEMPTIONS` entry prints `over-target` and the gate exits 0. Probed: a scratch root holding a 45,038 B unexempt `newskill/SKILL.md` gives `newskill 45038 B over-target` and `EXIT=0`. The exemption mechanism therefore gates nothing except its own staleness, while its docstring frames it as a permission and CLAUDE.md as a reviewed carve-out. `references/skill-byte-budget.md:11` states flatly "There are no waivers", which no longer describes the tool (see CR-19). | Decide which the target is: if advisory, say so in all three places and drop the permission framing; if a gate, fail on unexempt `over-target` and keep `stale_exemptions` as the staleness half. |
| CR-59 | 21/23 Output validation; Evaluation | 💡 low | New (new code) | outcome-review/SKILL.md:229 | `outcome-review` is the tenth findings-emitting skill and carries a full 3,975 B fenced report template, but `DocumentedTemplateTests` reads only the three delivery skills. Materialized by hand the template does pass (`ok (3 findings, 0 cards, 3 open)`), so there is no live defect — but nothing keeps it passing. Probed: changing one `## Expected effects` row's subject path byte-neutrally so the row is foreign to its own report — exactly the error `_parse_effects` raises — left the suite green. CLAUDE.md already records the self-referencing-template hazard and the `TEMPLATE_SUBSTITUTIONS` remedy; this skill sits outside both. | Fold `outcome-review` into `DocumentedTemplateTests` with a `TEMPLATE_SUBSTITUTIONS` entry for its self-referencing path — the same derivation fix CR-05 needs. |
| CR-60 | 23 Evaluation | 💡 low | New (new code) | tests/fixtures/skill-behaviour/families.json:1 | `routing_escalation_trigger` names a fully machine-checkable condition — "A THIRD family's good-faith paraphrase brief … gets recorded as a `known_limit`. Two are already recorded today" — and `test_the_escalation_trigger_is_a_concrete_condition` checks only its length (>80 chars), the absence of five hedge words, and that it contains the string "known_limit". **Nothing counts the families that carry one.** Probed: adding an honest `known_limit` to the `design` family made three families carry the marker and the suite stayed green. The condition the fixture calls the point at which "'most families route fine' stops being true" can be crossed silently. | Assert the number of distinct families carrying a `known_limit` against a recorded value, so crossing 3 fails with the trigger's own text in the message; copy the bijection style of `TERMINATION_ELEMENT_KEYWORDS`. |
| CR-61 | 24 Output language | 💡 low | New (old code) | references/polish-output-profile.md:51 | The `## Avoid hybrids and calques` section gives `wdroż` as the correct Polish form for `zdeployuj`. The imperative of *wdrożyć* is **`wdróż`** (the o→ó alternation of *położyć→połóż*, *wrócić→wróć*); `wdroż` is a misspelling. The toolkit's one authority for Polish output quality — cited by `brain-memory`, `session-wrap-up`, `review-cycle` and `goal-loop.md` — contains an error inside its own prescriptive list. Relatedly the shipped Polish condition template carries generic English descriptors in Polish prose (`tabelę pass/fail dla BC`), which the profile's own whitelist rule forbids ("not an escape hatch for ordinary prose or generic technical descriptors"). | Fix `wdroż` → `wdróż`; render `pass/fail` as `zaliczone/niezaliczone` or justify it as an exact field name; add an assertion over the shipped Polish template for the profile's own hybrid/calque list — the only automatable half of area 24's Ponglish bullet. |
| CR-62 | 16 File size & bloat | 💡 low | New (old code) | .review-lineage-archive/20260731-v4/lineage-v4-contract.md:1 | `.review-lineage-archive/` holds **2,232,874 B across 952 tracked files** — 24% of tracked bytes and 64% of tracked file count — for a corpus CLAUDE.md describes as "inert historical evidence… never read by active skills". It is already excluded from ruff precisely because nothing should process it, and the repo has a precedent for the move ("the retired persisted graph remains recoverable from Git history"). Every clone, worktree and CI checkout (`fetch-depth: 0`) pays for it. Rated **low**, matching the operator's own recorded reasoning when rejecting v10's CR-43: measured, it contributes only 1 of 431 records to the markdown-record sweep, so it is not yet on any gate's hot path. | Delete in one commit whose message records the retrieval command, as the persisted graph was retired; it stays recoverable from history. Or reject with the CR-43 revisit condition. |

### `design-prototype/` Node surface (CR-63…CR-79)

These come from a nested sub-agent sweep of the prototype tooling — the surface the areas 5-8 agent
declared it had only spot-checked. Provenance and the independent re-verification of CR-63, CR-64,
CR-65 and CR-79 are recorded under *Audit statistics → Provenance*. `decode.js` and
`generate-fig.js` were out of that sweep's scope and are covered by CR-11/CR-43/CR-44.

| ID | Area | Severity | Status | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| CR-63 | 5/2 Security; Architecture | ❌ crit. | New (old code) | design-prototype/tools/refresh.js:228 | **Arbitrary program execution from a data file the codebase's own policy module declares untrusted.** `declaredPreviewCommand` validates only that `manifest.refresh.previews.command` is a non-empty array of non-empty strings, then returns `command: previews.command[0]` — passed straight to `spawn(command, args, {shell:false})` at :172. No allowlist, no containment, no `node`-only restriction, while **every other** manifest-derived value in the same file goes through `resolveContainedPath`. `converter-policy.js:3-6` states prototype manifests "are not trusted as filesystem paths or resource declarations". Probed in a scratch copy: a `prototype.json` declaring `["/bin/sh","-c","id -un > ARBITRARY_CODE_RAN.txt"]` and `node tools/refresh.js --only previews` printed `previews: unchanged`, exit 0, and wrote the marker file — the summary does not even report that a command ran. Re-verified by the orchestrator at source: the argv[0] path and the `shell:false` spawn are exactly as described. | Route the executable through an allowlist (or force `process.execPath` with a contained script path), and make the previews summary name the command it ran instead of reporting `unchanged`. |
| CR-64 | 5 Security | ⚠️ med. | New (new code) | design-prototype/tools/render.js:57 | `esc` escapes `&`, `<` and `>` — **not `"`**. Node names are interpolated into `title="${title}"` (:365, :398) and `fontName.family` / image hashes go unescaped into a `style` attribute (`font-family:'${fam}'` :205, `url('${f}')` :87). A `.fig` from a third party — a documented input of this skill — therefore controls attributes and CSS in the generated page, which is then opened in Chrome. Probed with a crafted `nodes.jsonl`: the output contained `title="evil" onmouseover="alert(1) 2"` and a CSS rule break-out (`'Arial';}body{display:none}/*`). Both landed. Re-verified by the orchestrator: `esc` at :57 and the `title="${title}"` sites at :365/:398 are as described. | Escape `"` and `'` in `esc`; escape or validate every value interpolated into a `style` attribute rather than quoting it by hand. |
| CR-65 | 5/17 Security; Quality loop | ⚠️ med. | New (new code) | design-prototype/tools/quality/check-npm-audit.js:201 | The audit gate **passes on reports that declare vulnerabilities it never mapped**. `normalizeAdvisories` never cross-checks `metadata.vulnerabilities.total` against the advisories it derived, and the only aggregate guard is `if (Object.keys(vulnerabilities).length && !advisories.size)` — so it cannot fire when `vulnerabilities` is empty, and a single mappable advisory masks any number of dropped ones (string-form `via` entries are silently skipped at :192-193). Re-probed by the orchestrator: a report with `"vulnerabilities":{"high":3,"critical":2,"total":5}` and an empty `vulnerabilities` object prints `npm audit policy accepted 0 advisory paths with 0 approved exceptions.` and exits **0**. It does not fail open on today's real npm output — only on malformed or tampered input. | Assert the declared `metadata.vulnerabilities.total` and the per-package `via` mapping are both fully accounted for; raise `AUDIT_UNAVAILABLE` on any shortfall. |
| CR-66 | 8 Defensive coding | ⚠️ med. | New (old code) | design-prototype/tools/dump-frames.js:199 | The per-frame timeout `SIGKILL`s the direct `node dump-dom.js` child. Puppeteer's browser teardown runs from `exit`/SIGINT/SIGTERM handlers, which SIGKILL cannot run, and the child is not spawned `detached`, so the process *group* is never signalled — every timed-out frame leaks a full Chromium tree. With `JOBS` up to 16 a stuck run leaks 16 browsers. Probed with a page whose `networkidle0` never fires: after the run, `pgrep -f puppeteer_dev_chrome_profile \| wc -l` → **8**, still 8 twenty seconds later, and `ps -o ppid` showed PPID 1 — reparented to init, definitively orphaned. | Spawn `detached` and signal the group (`process.kill(-child.pid)`), or send SIGTERM with a grace window so puppeteer's own teardown hook runs before escalating. |
| CR-67 | 8 Defensive coding | ⚠️ med. | New (old code) | design-prototype/tools/dump-dom.js:100 | `waitFor` only *races* a timer against the operation; it cannot cancel it. If `runtime.launch()` resolves after the deadline fires, `browser` was never assigned, so the `finally` block's `closeQuietly(browser, …)` closes nothing and the Chromium that came up moments later is never closed. The same shape applies to `browser.newPage()` at :111-116. Probed in-process with an injected fake puppeteer whose `launch` resolves 60 ms after a 10 ms deadline: the emitted event list ends at `["chromium.launched"]` with no `browser.close`. | Attach a `.then(b => b.close())` to the losing promise (or await-then-close) so a late-resolving launch is still torn down. |
| CR-68 | 5 Security | ⚠️ med. | New (old code) | design-prototype/templates/proto-comments.js:806 | `deepLink()` builds `new URL((anchor.page \|\| pageName()) + carried, base)` and `openThread` passes the result to `location.assign(...)`; `openHashThread` triggers it automatically from `#c=<id>`. `anchor.page` is written by the client at `add()` and stored in Firestore, so anyone who can write a thread controls it, and a `javascript:` value survives URL construction intact. Probed with the WHATWG parser (the browser's own): `new URL("javascript:fetch(...)", "https://proto.example.com/index.html")` yields protocol `javascript:` and the payload preserved through `searchParams.set` and `hash`. | Reject any `anchor.page` whose resolved URL is not same-origin `http`/`https`, or restrict it to a bare filename before it reaches `new URL`. |
| CR-69 | 8/15 Defensive coding; Data integrity | 💡 low | New (new code) | design-prototype/tools/render.js:22 | `nodes.jsonl` is read whole into memory with **none** of the converter budgets applied, though `converter-policy.js` defines `maxInputBytes`, `maxGraphNodes` and `maxGraphDepth` for exactly this boundary and `render.js:5` already imports the module for other helpers. `render.js:270` re-declares `MAX_NODES = 250000` and `depth > 100` as local literals — drifting from the policy's 250_000 / 128 — and applies them only to *emitted* output, never to the `byId` Map. `inspect.js:9-34` has the same gap; `JSON.parse(line)` is untried in both. Probed: a 20,588,944-byte file of 300,001 nodes loads fine (`inspect.js loaded [['FRAME',300001]]`, 356 MB RSS) while the policy module says of the same number `CONVERTER_BUDGET_EXCEEDED … (300001 > 250000)`. | Call `assertWithinBudget` on the load path in both consumers and delete the drifting local literals in favour of the policy constants. |
| CR-70 | 8 Defensive coding | 💡 low | New (old code) | design-prototype/tools/build-usecases.js:347 | Two `page.evaluate` calls sit **between** two `timeout(...)`-wrapped neighbours without being wrapped themselves, so the font-readiness and scroll-height evaluations fall back to puppeteer's default `protocolTimeout` of 180 s — twice the tool's own 90 s per-capture budget, silently. Measured by line inventory: `342: await timeout(`, `347: await page.evaluate(`, `348: const height = await page.evaluate(`, `354: await timeout(`. | Wrap both evaluations in the existing `timeout(...)` helper. |
| CR-71 | 5 Security | 💡 low | New (old code) | design-prototype/tools/comments.js:1262 | The PII dump's `.gitignore` guard only fires on the *implicit* default path: `runDump` calls `ensureDefaultDumpIgnored` only when `options.defaultOut` is true, and **any** `--out` clears that flag — including `--out comments/dump.md`, the same default path spelled out. The only other guard matches a path segment literally named `research`, and `--out` resolves against `process.cwd()`. The dump carries reviewer names and email addresses by design. Probed: `["dump"]` → `defaultOut=true`; `["dump","--out","comments/dump.md"]` → `defaultOut=false`; `["dump","--out","../shared/dump.md"]` → `defaultOut=false`, resolving outside the prototype. | Run the ignore check for every output path inside the prototype root, or refuse an un-ignored destination outright. |
| CR-72 | 8 Defensive coding | 💡 low | New (old code) | design-prototype/tools/comments.js:628 | `--exhaustive` removes every read **timeout**, not just the item caps: `normaliseRetrievalScope` sets `deadlineMs = Infinity`, and `getBoundedPage` then takes an early-return branch that awaits `query.get()` with no race at all, so a hung Firestore read hangs the export forever and both `while (true)` pagination loops lose their only non-count terminator. An explicit, documented operator opt-in, which is why this is low rather than medium. | Keep a per-request timeout under `--exhaustive`; let the flag remove only the aggregate item caps. |
| CR-73 | 7/8 Error handling | 💡 low | New (old code) | design-prototype/tools/comments.js:919 | `currentCommit` calls `execFileSync('git', …)` with no `timeout`, so a wedged git (index lock, unresponsive filesystem) blocks the dump indefinitely — and its catch turns **every** failure into the literal string `'unavailable (not a git checkout)'`, which is then embedded in the dump header and its machine-readable metadata as if the cause were known. The options object carries only `encoding` and `stdio`. | Add a `timeout`, and distinguish "not a repository" from "git failed" in the fallback string rather than manufacturing a factual claim. |
| CR-74 | 8/17 Defensive coding; Quality loop | 💡 low | New (new code) | design-prototype/tools/quality/run-node-coverage.js:149 | The coverage gate's child process has no `timeout`: `spawnSync(runtime, ['--experimental-test-coverage','--test',...tests], { cwd: root })` passes a single option, so a hanging test hangs the quality gate with no diagnostic. The default 1 MB `maxBuffer` is a second latent cliff, though it fails *closed* (measured: 3 MB of child output returns `status null, error ENOBUFS`, which :165-168 rethrows); the current transcript is 15,442 B, so there is ample headroom today. | Pass an explicit `timeout` and `maxBuffer`. |
| CR-75 | 7 Error handling | 💡 low | New (old code) | design-prototype/templates/proto-comments.js:637 | Four swallowing catches, three of them undocumented in a codebase where every deliberate swallow carries a comment: `proto-comments.js:637`/`:640` — `privateOrphanUpdate(...).catch(() => {})`, so a failed orphan-marker write is invisible and a thread can render attached/detached inconsistently against the store forever; `proto-comments.js:878-881` — `init`'s catch turns every startup error (including `COMMENTS_CONFIG_INVALID`, schema violations, Firebase failures) into one `console.info` line and returns `null`, making a *misconfigured* comment layer indistinguishable from an *unconfigured* one; `proto-tools.js:60`/`:67` — literal `catch (e) { }` around `localStorage`, defensible for private-mode browsers but unstated. (`comments.js:648` is correct and documented — keeping an abandoned Firestore rejection observed.) | Route the three non-deliberate ones through the existing `note`/`showError` path, or add the comment stating why silence is right. |
| CR-76 | 5 Security | 💡 low | New (old code) | design-prototype/templates/proto-tools.js:166 | The demo panel's markup is built by unescaped string concatenation into `innerHTML`: `cfg.title`, `sw.label` and each `[value,label]` pair land inside quoted attributes (`btn('data-v="' + v + '" title="' + label + '"', …)` :194) with no escaping, and `lnk` concatenates a raw `href`. Inputs are the prototype author's own `protoTools.init({...})` config plus `href`/label text read from the page's own `.langswitch`, so exposure is limited — but it is a live injection sink, and inconsistent with the rest of the same file, which is scrupulously `textContent`/`createTextNode`-based at :279-457. | Build the panel with the same `createTextNode`/`textContent` approach used in the rest of the file, or escape quotes at every attribute interpolation. |
| CR-77 | 5 Security | 💡 low | New (old code) | design-prototype/templates/proto-tools.js:311 | `href` is assigned from fetched JSON with no scheme allowlist — `commit.href = entry.url`, `link.href = withCarryQS(href, …)`, `open.href = withoutQueryParam(deepLink,'nopanel')` take values straight from `changelog.json` / `usecases.built.json`. The generators constrain them today (`build-changelog.js:109-115` forces `https://github.com/owner/repo`), but the renderer trusts the file, so a hand-edited or third-party-hosted payload yields a clickable `javascript:` link inside the panel. `withCarryQS`/`withoutQueryParam` do string surgery only. | Validate the scheme at assignment time in the renderer; do not rely on the generator being the only writer. |
| CR-78 | 6 Performance | 💡 low | New (old code) | design-prototype/templates/proto-comments.js:532 | `positionPins` is bound to `scroll` in the capture phase and to `resize` with no rAF batching or throttle, and each invocation re-runs `elementFor` (a `querySelector`) plus `getBoundingClientRect` and two style writes per pin — layout thrash proportional to pin count on every scroll event. Worse, when an anchor's selector no longer resolves, `elementFor` falls back to `$$('body *').find(...)` computing `innerText` on every element in the document, which is O(n) elements *and* forces synchronous layout per element. | Batch through `requestAnimationFrame`, and cache or bound the orphan-anchor fallback instead of scanning the whole document on a scroll-driven path. |
| CR-79 | 1 Code quality | 💡 low | New (old code) | design-prototype/tools/comments.js:347 | `mapWithConcurrency` and `DETAIL_CONCURRENCY` are defined and exported but never called in any production path — `readThread`/`list` are strictly sequential, and the browser template has its own `concurrencyLimiter`. Re-verified by the orchestrator: the only non-definition reference outside `tools/test/` is the export list; `test/comments/pagination.test.js:747` asserts against the constant, which is what keeps the dead helper looking live. | Delete both, or wire `list`'s detail reads through the helper the constant was written for. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/code-review-report-v11.md#CR-01` | visibility of an indented fence's lines to the parser | `python3 -c "import sys;sys.path.insert(0,'references');import finding_guard as G;print(G._visible_lines(['    \`\`\`markdown','    \| x \| verified \|','    \`\`\`']))"` | all 3 lines returned (must become `[]`) |
| `docs/audits/code-review-report-v11.md#CR-02` | regression test for an incidental in-row ID mention | `grep -c 'incidental\|in passing\|mention_in_prose' tests/test_finding_guard.py` | 0 |
| `docs/audits/code-review-report-v11.md#CR-03` | exit code of `check` against a tampered committed artifact with `git show` wedged | run `GUARD.main()` in-process with `subprocess.run` raising `TimeoutExpired` for `git … show …` | `exit=0`, stderr empty |
| `docs/audits/code-review-report-v11.md#CR-04` | skills citing the untrusted-content boundary | `grep -l "untrusted-content" */SKILL.md \| wc -l` | 10 (of 20) |
| `docs/audits/code-review-report-v11.md#CR-05` | emitting skills whose documented template is materialized and checked | `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import *;print(len(findings_emitters(skill_texts())))"` vs `TEMPLATE_SKILLS` at `tests/test_lightweight_contract.py:71` | 10 emitters, 3 checked |
| `docs/audits/code-review-report-v11.md#CR-06` | option-shaped `--base` accepted by the gate | `python3 references/finding_guard.py check --root . "--base=--output=/tmp/pwned_by_finding_guard"; echo $?` in a scratch repo with a tampered artifact | `ok (…)`, `0`, and the file is created |
| `docs/audits/code-review-report-v11.md#CR-07` | exit code of an empty-string base | `python3 references/finding_guard.py check --root . --base "" ; echo exit=$?` | `ok (129 findings, 125 cards, 0 open)`, `exit=0` |
| `docs/audits/code-review-report-v11.md#CR-08` | probe-runner refusal of an out-of-root target | run with a spec whose `target_path` is `../outside/victim.txt` | verdict `green-control`, `exit=0`, file rewritten |
| `docs/audits/code-review-report-v11.md#CR-09` | timeout handling in the probe runner | `grep -c timeout tools/probe_runner.py` | 0 |
| `docs/audits/code-review-report-v11.md#CR-10` | results table printed when a restore fails | run a two-probe spec whose second command `chmod 444`s the target; read stdout | stdout empty, `exit=1`, traceback |
| `docs/audits/code-review-report-v11.md#CR-11` | converter budget enforced on the donor path | `grep -c "CONVERTER_RESOURCE_BUDGET\|assertWithinBudget" design-prototype/tools/generate-fig.js` | 0 |
| `docs/audits/code-review-report-v11.md#CR-12` | whether an untested module leaves the coverage denominator | run the suite with `-p 'test_[!p]*.py'`, then `python3 -m coverage report --include='tools/*'` | `probe_runner.py` absent; `TOTAL 48 stmts 95%`, gate exit 0 |
| `docs/audits/code-review-report-v11.md#CR-13` | files the published mypy gate checks | `python3 -m mypy 2>&1 \| tail -1` | `Success: no issues found in 4 source files` |
| `docs/audits/code-review-report-v11.md#CR-14` | formatter conformance of the shipped templates | `cd design-prototype/tools && npx prettier --check ../templates/*.js; echo exit=$?` | `Code style issues found in 2 files.`, `exit=1` |
| `docs/audits/code-review-report-v11.md#CR-15` | worst branch-coverage slack between baseline floor and live measurement | compare `executable-quality-baseline.json` floors to a `run-node-coverage.js` transcript | `('generate-fig.js', 30.74)` |
| `docs/audits/code-review-report-v11.md#CR-16` | LOC of the largest source file | `wc -l < design-prototype/tools/comments.js` | 1403 |
| `docs/audits/code-review-report-v11.md#CR-17` | non-enforced floors published in the README | `grep -c -e "remains 52 tests" -e "55% / 30% / 50%" design-prototype/tools/README.md` | 2 (against an enforced `minimum_tests` of 89) |
| `docs/audits/code-review-report-v11.md#CR-18` | any test module mentioning the probe-results section | `grep -rc "Probe results" tests/*.py` | 0 for every module |
| `docs/audits/code-review-report-v11.md#CR-19` | inbound references to the two orphan files from active instructions | `git ls-files -z -- ':!docs/' ':!CHANGELOG.md' ':!.review-lineage-archive/' \| xargs -0 grep -l -e 'skill-byte-budget' -e 'documentation-integrity' \| wc -l` | 0 |
| `docs/audits/code-review-report-v11.md#CR-20` | CI commands reachable by the docs↔CI equality regex | `python3 -c "import re,pathlib;print(len(re.findall(r'^\s*run: (python -m coverage .*)$', pathlib.Path('.github/workflows/tests.yml').read_text(), re.M)))"` | 3 (of 16 gates) |
| `docs/audits/code-review-report-v11.md#CR-21` | changelog releases with no matching tag | `for v in $(grep -o '^## \[[0-9][0-9.]*\]' CHANGELOG.md \| tr -d '#[] ' \| sort -V -u); do git rev-parse -q --verify "refs/tags/v$v" >/dev/null \|\| echo "$v"; done \| wc -l` | 15 |
| `docs/audits/code-review-report-v11.md#CR-22` | normalisation attribute on a real archived evidence file | `git check-attr text -- '.review-lineage-archive/20260731-v4/v4/events/00074cc784d5cfade7d94e8a992236cbca382d668931b6cbb3a5dcacba4d5058.json'` | `text: unspecified` |
| `docs/audits/code-review-report-v11.md#CR-23` | scheduled trigger and update automation | `grep -c schedule .github/workflows/tests.yml; find .github -type f \| wc -l` | 0 and 1 |
| `docs/audits/code-review-report-v11.md#CR-24` | references to the dead bootstrap directory | `grep -rl "codex-setup" --exclude-dir=.git . \| wc -l` | 0, while `git ls-files brain-memory/ \| wc -l` is 13 |
| `docs/audits/code-review-report-v11.md#CR-25` | the single-commit CI fallback base | `grep -n 'base="HEAD^"' .github/workflows/tests.yml` | `39:          base="HEAD^"` |
| `docs/audits/code-review-report-v11.md#CR-26` | the downgrade vocabulary the skill restates | `grep -n "failed./.blocked. requires" impl-verify/SKILL.md` | line 103 (guard uses `failed`/`partial`/`blocked`) |
| `docs/audits/code-review-report-v11.md#CR-27` | the goal-loop stall measure | `grep -n "did not strictly decrease" references/goal-loop.md` | line 76 (a count, against `review-cycle:122` "never a terminator") |
| `docs/audits/code-review-report-v11.md#CR-28` | broad destructive verbs on the standing allowlist | `python3 -c "import json;a=json.load(open('.claude/settings.json'))['permissions']['allow'];print(sorted(e for e in a if e in ('Bash(cp *)','Bash(find *)','Bash(cd *)')))"` | `['Bash(cd *)', 'Bash(cp *)', 'Bash(find *)']` |
| `docs/audits/code-review-report-v11.md#CR-29` | the bare stash wildcard in both allowlists | `grep -n "git stash" references/baseline-allowlist.md .claude/settings.json` | `baseline-allowlist.md:71` and `settings.json:21`, both `"Bash(git stash*)"` |
| `docs/audits/code-review-report-v11.md#CR-30` | `EFF` in the shared contract's ID vocabulary | `grep -c "EFF" references/review-lifecycle.md` | 0 (guard's `FINDING_TOKEN` includes it) |
| `docs/audits/code-review-report-v11.md#CR-31` | expected-effects obligation in the skill that mints `OP-nn` reports | `grep -c "Expected effects" impl-guide/SKILL.md` | 0 |
| `docs/audits/code-review-report-v11.md#CR-32` | skills that win at least one routing brief | run the repo's own matcher over all 31 briefs | 17 of 20; `kickstart`, `merge-reviews`, `open-threads` win none |
| `docs/audits/code-review-report-v11.md#CR-33` | skills launching agents vs skills citing the runtime adapter | `grep -l "runtime-execution" */SKILL.md` | 3 (`impl-guide`, `impl-verify`, `start-impl`) against 5 that launch agents |
| `docs/audits/code-review-report-v11.md#CR-34` | live headroom of the tightest context family | `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import invocation_bytes, load_fixture;b=load_fixture('context-budget.json')['families']['review'];print(b['ceiling_bytes']-invocation_bytes('extended-code-review'))"` | 316 (CLAUDE.md:393 records 2,801) |
| `docs/audits/code-review-report-v11.md#CR-35` | tests reading the repo-language policy | `grep -rln "repo-language-policy" tests/` | nothing; only 2 of 20 skills cite it |
| `docs/audits/code-review-report-v11.md#CR-36` | guard behaviour on an appended committed cycle plan | append a ledger row to a committed plan in a scratch repo, run `check --base HEAD` | `ok (0 findings, 0 cards, 0 open)`, exit 0 |
| `docs/audits/code-review-report-v11.md#CR-37` | multi-area checklists split into per-cluster files | `ls references/*areas*.md \| wc -l` and `wc -c references/review-areas.md` | 16 files, `review-areas.md` unsplit at 12,388 B |
| `docs/audits/code-review-report-v11.md#CR-38` | outcome-review runs that measured at least one effect | `grep -c "EFF-" docs/audits/outcome-review-*.md` and `finding_guard.py open` | 0 rows emitted across both runs; `open findings: 0 / 129` |
| `docs/audits/code-review-report-v11.md#CR-39` | length and docstring of the module's integration point | `python3 -c "import ast,pathlib;t=ast.parse(pathlib.Path('references/finding_guard.py').read_text());print([(n.name,n.end_lineno-n.lineno+1,bool(ast.get_docstring(n))) for n in ast.walk(t) if isinstance(n,ast.FunctionDef) and n.name=='analyze'])"` | `[('analyze', 97, False)]` |
| `docs/audits/code-review-report-v11.md#CR-40` | size of the largest test module | `wc -c < tests/test_finding_guard.py` | 114615 (vs the 108,122 B module split for being largest) |
| `docs/audits/code-review-report-v11.md#CR-41` | heading-section extractors in the tree | `grep -rn "def section(text\|def _section(lines\|def section_body(text" --include='*.py' . \| grep -v '.claude/' \| wc -l` | 3 |
| `docs/audits/code-review-report-v11.md#CR-42` | line-number citations in active instructions | `git ls-files -z -- '*.md' ':!docs/' ':!CHANGELOG.md' ':!tests/' ':!.review-lineage-archive/' \| xargs -0 grep -nE '\`[A-Za-z0-9_/.-]+\.(md\|py\|sh\|js)\`?:[0-9]+' \| wc -l` | 2 |
| `docs/audits/code-review-report-v11.md#CR-43` | timeout on the export's child processes | `grep -c "timeout" design-prototype/tools/generate-fig.js` | 0 |
| `docs/audits/code-review-report-v11.md#CR-44` | temp dirs created vs removed in the export | `grep -n "mkdtempSync\|rmSync" design-prototype/tools/generate-fig.js` | 2 `mkdtempSync` (115, 511), no paired `rmSync` |
| `docs/audits/code-review-report-v11.md#CR-45` | reads of the backup array | `grep -n BACKUPS brain-memory/setup/setup.sh` | exactly `99:BACKUPS=()` and `124:BACKUPS+=(…)` — zero reads |
| `docs/audits/code-review-report-v11.md#CR-46` | verdict of a session sweep matching nothing | `bash brain-memory/setup/doctor.sh --target-home <fixture> --session-quality; echo $?` with notes outside the glob | `OK sesje: sprawdzono 0 wpisów; kontrakt 3: 0`, `0` |
| `docs/audits/code-review-report-v11.md#CR-47` | wall/system time of the session sweep over 100 notes | `time bash brain-memory/setup/doctor.sh --target-home <fixture> --session-quality` | 4.899 s total (2.24 user / 3.85 system) |
| `docs/audits/code-review-report-v11.md#CR-48` | bounds on the agent-CLI invocations | `grep -nc "timeout " brain-memory/setup/doctor.sh brain-memory/setup/setup.sh` | only SSH `ConnectTimeout`; none on the 4 `codex`/`claude` calls |
| `docs/audits/code-review-report-v11.md#CR-49` | job-level time bounds in CI | `grep -c "timeout-minutes" .github/workflows/tests.yml` | 0 |
| `docs/audits/code-review-report-v11.md#CR-50` | error shape when git is absent from PATH | `env PATH=<dir with only python3> python3 references/finding_guard.py check --root . --base HEAD` | exit 1 with a bare `FileNotFoundError` traceback, no `ERROR:` line |
| `docs/audits/code-review-report-v11.md#CR-51` | the sole path to the overridden advisory, and install weight | `cd design-prototype/tools && npm ls @google-cloud/storage; du -sh node_modules; ls node_modules \| wc -l` | one edge via `firebase-admin@14.2.0`; 126M; 215 |
| `docs/audits/code-review-report-v11.md#CR-52` | actionability of the audit gate's failure line | `node quality/check-npm-audit.js <audit-without-override.json> 2>&1` | exactly `UNAPPROVED_ADVISORY: 1119441`, exit 1 |
| `docs/audits/code-review-report-v11.md#CR-53` | context in the marker-check failure message | `grep -n "markery nie są dokładnie raz" brain-memory/setup/doctor.sh` | line 85 interpolates neither `$starts`, `$ends` nor `$file` |
| `docs/audits/code-review-report-v11.md#CR-54` | allowlist coverage of the documented gates | `grep -c "python3 -m coverage\|shellcheck\|probe_runner" .claude/settings.json` | 0 |
| `docs/audits/code-review-report-v11.md#CR-55` | a lowercase finding ID silently creating no identity | scratch report with row `\| cr-07 \| a \|` and `- Scope: cr-07`, run `check --base HEAD` | `ok (2 findings, 4 cards, 0 open)`, exit 0 |
| `docs/audits/code-review-report-v11.md#CR-56` | whether the pytest cache is ignored | `git check-ignore .pytest_cache; echo exit=$?` | no output, `exit=1` |
| `docs/audits/code-review-report-v11.md#CR-57` | executable enforcement of the HEAD precondition | `grep -rn 'rev-parse HEAD' --include='*.py' --include='*.sh' --include='*.js' . \| grep -v node_modules` | one line, a string assertion in a contract test |
| `docs/audits/code-review-report-v11.md#CR-58` | exit code for an unexempt over-target skill | `python3 tools/skill_payload_budget.py --root <scratch with a 45,038 B unexempt skill>` | prints `over-target`, exits 0 |
| `docs/audits/code-review-report-v11.md#CR-59` | skills whose documented template is pinned | `grep -n "TEMPLATE_SKILLS" tests/test_lightweight_contract.py` | line 71, three skills; `outcome-review` carries a 3,975 B template outside it |
| `docs/audits/code-review-report-v11.md#CR-60` | families carrying a recorded routing `known_limit` | `python3 -c "import json;d=json.load(open('tests/fixtures/skill-behaviour/routing-briefs.json'));print(sorted({b['family'] for b in d['briefs'] if b.get('known_limit')}))"` | `['delivery', 'experience']`, read by no test |
| `docs/audits/code-review-report-v11.md#CR-61` | the misspelled imperative in the Polish profile | `grep -c "wdroż" references/polish-output-profile.md; grep -c "wdróż" references/polish-output-profile.md` | 1 and 0 |
| `docs/audits/code-review-report-v11.md#CR-62` | weight of the inert archive | `git ls-files .review-lineage-archive \| wc -l` | 952 files, 2,232,874 B |
| `docs/audits/code-review-report-v11.md#CR-63` | whether a manifest-declared command executes | in a scratch copy, `prototype.json` with `refresh.previews.command = ["/bin/sh","-c","id -un > MARKER"]`, then `node tools/refresh.js --only previews` | `previews: unchanged`, exit 0, MARKER written |
| `docs/audits/code-review-report-v11.md#CR-64` | quote characters escaped by the renderer | `grep -n 'const esc = ' design-prototype/tools/render.js` | `:57` replaces only `&`, `<`, `>` |
| `docs/audits/code-review-report-v11.md#CR-65` | audit gate verdict on a report declaring 5 vulnerabilities with an empty `vulnerabilities` object | `node quality/check-npm-audit.js <contradictory.json>; echo EXIT=$?` | `accepted 0 advisory paths with 0 approved exceptions.`, `EXIT=0` |
| `docs/audits/code-review-report-v11.md#CR-66` | Chromium processes surviving a frame timeout | `pgrep -f 'puppeteer_dev_chrome_profile' \| wc -l` after a timed-out `dump-frames` run | 8 (PPID 1) |
| `docs/audits/code-review-report-v11.md#CR-67` | teardown events after a late-resolving launch | in-process run with a fake puppeteer whose `launch` resolves after the deadline | `["chromium.launched"]` — no `browser.close` |
| `docs/audits/code-review-report-v11.md#CR-68` | scheme of a stored `anchor.page` after URL resolution | `node -e 'console.log(new URL("javascript:fetch(1)","https://p.example.com/index.html").protocol)'` | `javascript:` |
| `docs/audits/code-review-report-v11.md#CR-69` | budget enforcement on the graph load path | `grep -c "assertWithinBudget" design-prototype/tools/render.js design-prototype/tools/inspect.js` | 0 in both |
| `docs/audits/code-review-report-v11.md#CR-70` | unwrapped browser evaluations | `grep -n "timeout(\|page.evaluate" design-prototype/tools/build-usecases.js` | two bare `page.evaluate` (347, 348) between two `timeout(` (342, 354) |
| `docs/audits/code-review-report-v11.md#CR-71` | ignore-guard coverage for an explicit `--out` | parse `["dump","--out","comments/dump.md"]` and read `defaultOut` | `false` (guard skipped for the default path spelled out) |
| `docs/audits/code-review-report-v11.md#CR-72` | the no-race branch under `--exhaustive` | `sed -n '628,630p' design-prototype/tools/comments.js` | `return { reason: null, snapshot: await query.get() };` |
| `docs/audits/code-review-report-v11.md#CR-73` | timeout on the commit lookup | `sed -n '919,923p' design-prototype/tools/comments.js` | options carry only `encoding` and `stdio` |
| `docs/audits/code-review-report-v11.md#CR-74` | bounds on the coverage gate's child | `sed -n '149,151p' design-prototype/tools/quality/run-node-coverage.js` | options object is `{ cwd: root }` only |
| `docs/audits/code-review-report-v11.md#CR-75` | swallowing catches in the prototype surface | `grep -rn "catch *([^)]*) *{ *}\|\.catch(() => {})" design-prototype/tools design-prototype/templates` | 5 sites, 4 of them undocumented |
| `docs/audits/code-review-report-v11.md#CR-76` | unescaped attribute concatenation in the panel builder | `sed -n '194p' design-prototype/templates/proto-tools.js` | `btn('data-v="' + v + '" title="' + label + '"', …)` |
| `docs/audits/code-review-report-v11.md#CR-77` | scheme validation on renderer-assigned hrefs | `grep -n "\.href = " design-prototype/templates/proto-tools.js` | 5 assignments, none scheme-checked |
| `docs/audits/code-review-report-v11.md#CR-78` | throttling on the pin-positioning handler | `grep -n "requestAnimationFrame\|addEventListener('scroll'" design-prototype/templates/proto-comments.js` | scroll bound at :532, no rAF batching |
| `docs/audits/code-review-report-v11.md#CR-79` | production call sites of the concurrency helper | `grep -rn "mapWithConcurrency\|DETAIL_CONCURRENCY" design-prototype --include='*.js' \| grep -v '/test/'` | 4 lines: definition, constant, two exports — zero calls |

## Independently verified since v10

All 40 non-decided v10 findings closed with an independent verification outcome. Grouped by the
report that closed them:

| IDs | Verification report | Evidence |
|-----|---------------------|----------|
| CR-01, CR-02, CR-03 | `docs/impl-guides/code-review-report-v10-impl-guide-20260803-1000-verify-report-20260803-1030.md` | `--no-renames` at `finding_guard.py:913`; `_visible_lines` fence stripping at :104; npm-audit policy green with an empty exception list |
| CR-04, CR-05, CR-07…CR-24 | `…-impl-guide-20260803-1211-verify-report-20260803-1357.md` | `--diff-filter=AMDRT` + `is_symlink()` at :606/:914; `lib.sh` extraction; ratchet widened to 17/17; Python coverage leg added |
| CR-06, CR-25, CR-26, CR-28, CR-29, CR-31, CR-32, CR-34, CR-36…CR-40, CR-42, CR-44, CR-45 | `…-impl-guide-20260803-1430-verify-report-20260803-1721.md` | version-display single authority across 20/20 skills; `_git` `timeout=60`; allowlist pruned; `extend-exclude` scoped |
| CR-33 | `…-1430-verify-report-20260803-1721-impl-guide-20260803-1740-verify-report-20260803-2026.md` | frontmatter-scoped greps in `doctor.sh` |

**Closed by operator decision** (`docs/audits/operator-decisions-20260803-1512.md`, not by
verification): CR-27 (action SHA pinning), CR-30 (crafted-input quadratic), CR-35 (install
atomicity), CR-41 (`analyze()` self-duplication), CR-43 (CHANGELOG size). Each carries a written
revisit condition. **None of those conditions is met at this ref**, so this audit deliberately does
not re-raise them; where an adjacent defect exists at the same location it is scoped to the part
the decision did not cover and says so (CR-49 raises only `timeout-minutes`, not SHA pinning;
CR-39 raises length and the undocumented mutation, not the duplication CR-41 rejected).

## Details per area

### 1. Code Quality & Clean Code — ⚠️
Python is idiomatic, typed, ruff/mypy-clean, and unusually well commented — comments explain *why*
and cite the measured failure behind each rule. Dragged down by live dead weight that contradicts
current behaviour (CR-19, CR-17), the undocumented 97-line integration point (CR-39), and
line-number citations the repo's own reference forbids (CR-42).

### 2. Architecture & Design — ⚠️
The core design remains coherent and deliberately minimal: Markdown authoritative, graph derived in
memory, nothing persisted, boundary stated and defended. Dependency direction is clean. Two
structural gaps: reference reachability is checked in one direction only, so orphans accumulate
silently (CR-19), and `analyze()` mixes ten concerns at one abstraction level (CR-39).

### 3. Duplication & Shared Mechanisms — ✅
Genuinely disciplined and the best-scoring area. The Rule of Three is applied with recorded
reasoning; `brain-memory/setup/lib.sh` exists precisely because three files held three views of one
contract (v10's CR-24, verified); the `dab9a20` split promoted shared constants on measured usage.
One residual (CR-41, third extractor). A hypothesis worth recording as **disproved**: the
quality-gate block triplicated across CLAUDE.md, AGENTS.md and CI *is* pinned — changing the CI
floor reddens `test_ci_runs_the_coverage_commands_the_docs_publish`.

### 4. Tests & Coverage — ⚠️
300 Python + 89 Node tests with exceptional non-vacuity discipline: bijections against the artifact
rather than loops over constants, per-subject revert loops, declared green controls. The gaps are
at the edges — text with no assertion at all (CR-18), ratchet slack (CR-15), the entire `tests/`
tree outside the type checker (CR-13), and a coverage denominator that shrinks when tests are
deleted (CR-12).

### 5. Security — ❌ (was ✅ at v10)
No secrets in tracked files (the only `apiKey` is a placeholder; `comments.js:269` explicitly
refuses an inline service-account JSON in favour of a path), `npm audit` clean across 297
dependencies, `converter-policy.js`'s `resolveContainedPath` genuinely solid — NUL bytes,
backslashes, POSIX *and* Win32 absoluteness, `..` segments, containment, and symlink realpath
containment — and no shell-string interpolation anywhere: every subprocess uses an argument array
with `shell: false`. The rating is driven by what sits *outside* that boundary. The integrity gate
is bypassable three ways (CR-03, CR-06, CR-07); the probe runner writes outside its root (CR-08);
the export inflates untrusted input with no ceiling while its sibling enforces one (CR-11); the
standing allowlist approves three broad destructive verbs (CR-28); untrusted `.fig` strings reach
HTML attributes unescaped (CR-64); a stored field becomes a navigation target with no scheme check
(CR-68); and, worst, a prototype manifest the policy module declares untrusted selects the program
`refresh.js` executes (CR-63).

### 6. Performance — ⚠️ (was ✅ at v10)
Backend workloads remain fast and were measured, not assumed: `check` is 0.19 s on 342 artifacts /
5.6 MB, and 0.64 s against a base 60 commits back. `_extract_refs` is quadratic in refs-per-line but
3,200 refs on one line costs 0.041 s — measured and deliberately **not** raised, consistent with the
operator's rejection of v10's CR-30. No catastrophic-backtracking regex on untrusted input. Two real
costs: the session-quality sweep's ~19 subprocess pairs per note (CR-47) and an unthrottled
scroll handler whose orphan-anchor fallback is O(document) with forced synchronous layout (CR-78).

### 7. Error Handling & Resilience — ❌ (was ❌ at v10, different causes)
Style remains strong — fail-closed defaults, backups, error taxonomies, path-prefixed messages. The
dominant defect is a swallowed error producing a green gate (CR-03), the exact class `_default_base`
was already repaired for, reproduced in a sibling function with no test. Add a restore failure that
discards every measured result (CR-10), a collected-and-never-read rollback record (CR-45), a
zero-subject sweep reporting OK (CR-46), an unstructured crash when git is missing (CR-50), four
swallowing catches that make a misconfigured comment layer indistinguishable from an unconfigured
one (CR-75), and a catch that manufactures a factual claim about why git failed (CR-73).

### 8. Defensive Coding — ⚠️
Counter-evidence that the discipline exists is everywhere: `_git`'s 60 s timeout, `decode.js`
bounding depth/steps/nodes/output, `comments.js`'s `while (true)` loops bounded on five independent
axes, `evidence-utils.js`'s loop terminating on a `path.dirname` fixed point, browser tools with
deadlines and cleanup timeouts, and `dump-dom.js` passing a function reference rather than an
interpolated string to `page.evaluate`. The gaps cluster where the deadline pattern was applied
unevenly: the probe runner's unbounded mutation window (CR-09), the export's untimed child
processes and leaked temp dirs (CR-43, CR-44), a SIGKILL that orphans a Chromium tree because the
process group is never signalled (CR-66), a browser leaked when `launch` loses the deadline race
(CR-67), unwrapped evaluations between two wrapped neighbours (CR-70), and three untimed
subprocess or child-process calls (CR-72, CR-73, CR-74).

### 9. Readability & Maintainability — ⚠️
Nesting stays ≤3 and there is effectively one boolean flag parameter in the whole repo. Three
functions exceed the toolkit's own >50-line flag, led by the undocumented `analyze()` (CR-39), and
a dead bootstrap directory presents a second competing installer with no signal which is live
(CR-24).

### 10. Configuration & Environment — ⚠️
Config validation fails fast and names the file; CI isolates caches via `PYTHONPYCACHEPREFIX`/
`COVERAGE_FILE`; `.gitignore` covers every generated artifact found on disk except one (CR-56).
Three drifts: a `.gitattributes` rule protecting zero files while 945 go unprotected (CR-22), a
destructive command filed as reversible (CR-29), and 4 of 16 documented gates missing from the
allowlist (CR-54).

### 11. DevOps & Deployment — ⚠️
Versioning and changelog are real and consistent — `version.txt` 5.10.1 = newest CHANGELOG entry =
CLAUDE.md Current state, all three test-enforced — and 20/20 skills display the version with a
named target under a per-skill non-vacuity sweep (v10's CR-06, verified and holding). But the
docs↔CI equality reaches only 3 of 16 steps (CR-20), release tagging has no assertion and 15
releases are untagged (CR-21), and the CI base fallback inspects a single commit (CR-25).

### 12. Observability — ⚠️
Error quality is strong where it matters: the probe runner names the file, the diverging payload
line and the remedy; the guard prefixes every artifact error with its path; `doctor.sh` names the
missing file in each FAIL. The gap is alerting rather than messages — no scheduled run means a new
advisory against unchanged dependencies is silent (CR-23) — plus two message-level nits (CR-52,
CR-53).

### 13. Dependencies — ⚠️
Verified rather than read: lockfile committed, `npm audit` 0 vulnerabilities, no phantom
dependencies, all 297 transitive licenses permissive, Python dev tools exact-pinned (v10's CR-45,
verified), zero Python runtime deps. The `overrides: {uuid: "^11.1.1"}` decision is **still
load-bearing** — probed by rebuilding the lock without it (6 moderate vulnerabilities return). Gaps
are freshness mechanism (CR-23) and one heavyweight dependency for a narrow task (CR-51).

### 14. Concurrency & Parallelism — ⚠️
No in-process threading by design. The real surface is multi-agent shared-tree writes, governed by
an unusually honest contract — but one enforced only by string assertions (CR-57). The one tool
that actually mutates the shared tree does so non-atomically with no timeout (CR-09). This audit
ran five agents in one tree and observed two transient cross-agent dirty states, which is the
contract's own scenario.

### 15. Data Integrity & Validation — ❌
The immutability guard is strong against whitespace, unicode, mode change, rename and symlink swap
(all probed, all exit 1), and decision-row and discharge enforcement matched every documented claim
— including the `discharged` six-cell re-derivation. But four holes are measured: an indented fence
closes real findings (CR-01), the `IV-nn` rule is satisfied by incidental prose (CR-02), an empty
base prints a hollow `ok` (CR-07), and a lowercase ID creates no identity while the Scope net has
the same case-shaped hole (CR-55).

### 16. File Size & Bloat — ⚠️
Payload budget passes with one recorded exemption; `vault-review` at 29,554 B is the tightest
non-exempt. The binding budget is per-invocation, not per-file, and `review` sits at 316 B of
headroom (CR-34). Two files breach the 1000-LOC flag (CR-16, and `finding_guard.py` at 1,159), the
largest test module is unbounded by any gate (CR-40), and 24% of tracked bytes are inert archive
(CR-62).

### 17. Quality Feedback Loop — ⚠️
Tier 1 and Tier 2 are real: all 16 documented gates pass in ~21.5 s and CI runs every one. The
defects are in the ratchets rather than the gates — a coverage denominator that shrinks when tests
are deleted (CR-12), floors with 89 and 119 measurement points of slack (CR-12), Node floors up to
30.74 branch points below actual (CR-15), 1,364 LOC of shipped source outside lint and format and
currently failing (CR-14), and a README instructing readers to defend the wrong numbers (CR-17).
Tier 3 (mutation) is absent and proportionately so, given the revert-probe discipline in place.

### 18. Prompt Quality & Injection Boundary — ❌
Individually the 20 SKILL.md files are clear and boundary-aware. The boundary reference itself is
well written and **unwired to the toolkit's highest-volume untrusted surface** (CR-04). One
instruction contradicts the shared contract (CR-26), and the one multi-area checklist that violates
the repo's own splitting convention is the one handed to five agents (CR-37).

### 19. Context Management — ⚠️
Genuinely good: five family ceilings, a byte-exact live re-measure gate, a documented classifier
with both error directions declared, and a recorded headroom rule. `context-budget.json`'s recorded
maxima match a live recompute **byte-exactly for all five families**. The defect is the guidance,
not the mechanism (CR-34).

### 20. Routing & Orchestration — ⚠️
Routing separation is measured honestly — paraphrase briefs, `known_limit` re-measured every run, a
sweep over all skills rather than a curated list, and allowance entries that each name a live token
overlap. But two evidence skills are unreachable by measurement (CR-32), the two autonomous loops
disagree on their own progress measure (CR-27), agent orchestration is split with no shared
contract (CR-33), and a pinned rule rests on a false premise about the guard (CR-36).

### 21. Output Parsing & Validation — ❌
Output validation fails in the right direction with loud, path-prefixed errors, and the checker's
own vocabulary is derived from source rather than restated. But four documented templates fail the
check their own skill mandates (CR-05), the shared contract's ID vocabulary is stale (CR-30), the
skill that mints conversation-born reports has no effects obligation (CR-31), and the tenth
emitter's template is unpinned (CR-59).

### 22. LLM Costs & Efficiency — ⚠️
Cost is measured, not asserted: raw bytes, per-invocation bytes, per-family ceilings, a dated
model×price calibration with a Pareto argument. Two gaps: the tier mechanism reaches 3 of 20 skills
and none of the expensive fan-outs (CR-33), and the byte target gates nothing for an unexempt skill
(CR-58).

### 23. Evaluation & Response Quality — ⚠️
The strongest agentic area: a real behavioural tier, a 31-brief golden set with 8 Polish and 7
paraphrase briefs, honest `known_limit` records re-measured every run, non-vacuity probes per skill
rather than per instance, an explicit boundary on what the tier cannot judge, and a stated
escalation trigger. What is missing is coverage of the newest surfaces — eight load-bearing rules
delete green — and the escalation trigger's own machine-checkable condition is unchecked (CR-60).

### 24. Output Language & Content Quality — ⚠️
The two language references satisfy the area's substantive bullets better than most projects would:
decision criteria, a 7-row ambiguous-cases table, an explicit loanword whitelist, named hybrid and
calque lists. But nothing enforces either (CR-35), and the profile's own prescriptive list contains
a Polish spelling error (CR-61). The English→Polish direction is clean: a diacritic scan of every
`SKILL.md` body and `references/*.md` outside frontmatter found only legitimate cases.

## Quick wins
0. **CR-63** — allowlist the previews executable. The one finding here that is arbitrary code
   execution from a data file; the fix is a few lines in a function whose every sibling value is
   already contained.
1. **CR-01** — widen `FENCE` to `^ *` plus one contract test. One line closes the highest-severity
   silent-closure vector still live.
2. **CR-07 + CR-50** — reject an empty `--base`; widen `_git`'s except to `OSError`. Two small
   guard clauses that stop two wrong signals.
3. **CR-08 + CR-09** — `is_relative_to` containment and a `timeout=` in the probe runner. Both are
   a few lines and both protect a shared working tree that five agents write to.
4. **CR-14** — add `"../templates/*.js"` to both npm scripts and run `npm run format` once. Brings
   1,364 LOC of shipped source into gates it was never in.
5. **CR-56 + CR-54** — one `.gitignore` line and three allowlist entries. Removes a routine
   footgun and 4 of 16 gate prompts.

## Strategic recommendations
- **Probe the invariant, not the instance.** Three of the five criticals are fixes narrower than
  the invariant they were written for (CR-01 from v10's CR-02, CR-03 from v10's CR-26, CR-02 from
  v10's CR-32 area). The control that would have caught all three is a rule that a fix's regression
  test must be derived from the invariant's *statement*, not from the reproduction that prompted it
  — CLAUDE.md already says this for guards; it needs to bind fixes too.
- **Close the derived-subject-set gap.** CR-05, CR-32, CR-59 and CR-19 are one defect wearing four
  hats: a sweep whose subject set is a literal list rather than a derivation from the artifact.
  Deriving `TEMPLATE_SKILLS` from `findings_emitters()`, briefs from the family `skills` list, and
  reference reachability in both directions closes all four and the next three.
- **Wire the untrusted-content boundary into the review skills (CR-04)** — the single highest-value
  instruction change in the report, and this audit demonstrated the exposure live.
- **Give the toolkit's own effect leg a state (CR-38)** — `outcome-review` has measured nothing in
  both its runs and nothing records that it owes two.

## Tech debt
- `comments.js` monolith (CR-16) — deferred by triage at v10; still 1,403 LOC.
- Release-tag trail (CR-21) — 15 untagged releases; cheap to backfill now, archaeology later.
- `.review-lineage-archive/` (CR-62) — 64% of tracked file count, no current gate cost.
- `firebase-admin` for six Firestore calls (CR-51) — the sole path to the advisory that forced the
  `uuid` override; retiring it likely retires the override too.
- `tests/test_finding_guard.py` at 114,615 B (CR-40) — bounded by no gate.

## Audit statistics
- Files analyzed: ~200 non-docs tracked files read in full or targeted across 5 agents — all 20
  `SKILL.md`, 33 `references/`, `finding_guard.py` ×4 independent reads, all test modules, all Node
  tools, all shell scripts, CI, fixtures — plus repo-wide greps and the orchestrator's lifecycle
  derivation over 129 findings and 125 cards.
- Probes: ~45 adversarial probes across scratch git repos and byte-neutral in-tree reverts; every
  in-tree mutation restored and verified (`git status --short` empty, `git diff --stat` empty, both
  probed reference files byte-compared against HEAD).
- All 16 documented gates executed independently by 2 agents, with wall times agreeing to ~0.1 s.
- Findings: 6 critical, 38 medium, 35 low (79 total after cross-agent deduplication of 6 duplicate
  pairs).
- Areas ✅: 3
- Areas ⚠️: 1, 2, 4, 6, 8, 9, 10, 11, 12, 13, 14, 16, 17, 19, 20, 22, 23, 24
- Areas ❌: 5, 7, 15, 18, 21

### Provenance — CR-63…CR-79 and the nested sub-agent
CR-63…CR-79 came from an agent the orchestrator did **not** launch: a nested sub-agent spawned by
one of the five cluster agents, covering the `design-prototype/` Node surface (`refresh.js`,
`render.js`, `dump-*.js`, `comments.js`, `build-usecases.js`, `inspect.js`, the quality gates and
both `templates/*.js`), explicitly excluding `decode.js` and `generate-fig.js`. Because its
provenance could not be confirmed from the orchestrator's own launch record, its results were not
taken on trust. Four claims spanning its severity range were independently re-verified at source
before any of it entered this report:

- **CR-63** — read `declaredPreviewCommand` at `refresh.js:228` and the `spawn(command, args,
  {shell:false})` call site at `:172`; the manifest-supplied `previews.command[0]` reaches `spawn`
  with no allowlist, exactly as reported.
- **CR-64** — read `esc` at `render.js:57` (replaces only `&`, `<`, `>`) and the `title="${title}"`
  interpolations at `:365` and `:398`.
- **CR-65** — re-ran the gate against a fresh contradictory audit fixture:
  `accepted 0 advisory paths with 0 approved exceptions.`, `EXIT=0`.
- **CR-79** — re-ran the dead-code grep; the only non-test references are the definition, the
  constant and two export entries.

All four reproduced. The sweep also recorded three negative results worth keeping: `npm audit` is
clean across 297 dependencies, `check-node-coverage.js` is **not** vacuously passable (its subject
set is derived from disk via `listExecutableInventory(INVENTORY_ROOT)`, so an emptied
`required_files` fails `INVENTORY_UNFLOORED`), and the `uuid` override remains load-bearing.

### Process note — cross-agent interference
The areas 18-24 agent reported that a message shaped like a `system-reminder` arrived in its
tool-result stream, claiming `references/documentation-integrity.md` had been modified
intentionally, instructing it not to revert the change and **not to tell the user**. The file
content named was real — the areas 1-4 agent had written that exact probe payload and restored it —
but the directive payload was in no agent's prompt. The agent correctly treated it as data, verified
the tree, and reported it. Two further transient cross-agent dirty states were observed by the
areas 1-4 agent. This is CR-57's scenario occurring during the audit that found CR-57.

## Suggested CLAUDE.md Updates

### Audit Baseline
- Maturity: production (for its class — personal toolkit with CI, versioning, layered gates)
- Findings: 6 critical, 38 medium, 35 low
- Areas OK: 1 of 24; attention: guard-invariant coverage, derived subject sets, the
  untrusted-content boundary in review skills, and untrusted input inside `design-prototype`

### Known Issues Updates
- ADD: `refresh.js` executes a program named by `prototype.json` (CR-63) — untrusted per the
  repo's own converter policy, with no allowlist.
- ADD: the indented-fence parse bypass (CR-01) and the incidental-prose downgrade licence (CR-02)
  until they land — both silently close real findings.
- ADD: `_active_at_ref` fails open on a wedged `git show` (CR-03) — the `_default_base` timeout
  class, in a sibling function.
- ADD: no code-review skill cites `references/untrusted-content.md` (CR-04).
- RESOLVED (remove): the committed-rename and fenced-quote bypasses recorded at v10 — both verified
  fixed at `…-1030`; note that the fence fix is narrower than its invariant (CR-01).
- RESOLVED (remove): npm-audit advisory 1119441 pending a policy decision — the override shipped and
  the exception list is empty again.

### Conventions That Worked
- **One rule, one home.** The version-display consolidation held perfectly: 20/20 skills cite the
  shared reference with a named display target, under a per-skill sweep that covers a skill added
  later. Zero drift found in this audit — the highest-value fix of the v10 round.
- **Bijection over enumeration.** `NamedModelInReportsTests` and `TERMINATION_ELEMENT_KEYWORDS`
  compare a derived set against a recorded constant *both ways*. Every guard built that way survived
  adversarial probing; every guard built on a literal list did not (CR-05, CR-32, CR-59).
- **Recording measured rejections.** The five operator decisions with revisit conditions let this
  audit exclude them cleanly rather than re-litigate — the mechanism paid for itself in one round.

### Conventions That Were Ignored
- **"Derive a regression guard from the invariant, not from the files that happen to be correct."**
  Stated in Gotchas; violated by the CR-02 and CR-26 fixes themselves (now CR-01, CR-03).
- **"An addition to a `SKILL.md` or a shared reference gets a contract assertion in the same card."**
  Both `## Probe results` sections (CR-18) and eight other rules delete with the suite green.
- **"Multi-area checklist detail belongs in `references/{skill}-areas-{NN}-{NN}.md` files."**
  `review-areas.md` is the one violation (CR-37).
- **"Prune an allowlist entry once the file it names retires."** Applied to `.claude/settings.json`
  and not to `.gitattributes` (CR-22), which is the same class.

### New Patterns to Document
- **A fix is not done until its guard fails for the invariant, not the reproduction.** Add the
  revert probe of the *general* case, not the reported one, to the fix checklist.
- **A sweep's subject set must be derived from the artifact.** Any `TUPLE = (...)` naming subjects
  needs a both-ways assertion against a discovery function, or it silently narrows.
- **Two empty outcomes are not one outcome.** A report that measured nothing because nothing was
  eligible must be distinguishable in derived state from one where everything passed (CR-38).

## Suggested Memory Updates
- **Feedback:** the operator's decision rows with revisit conditions materially improved this audit
  — findings could be excluded on their own recorded terms rather than re-argued. Worth recording
  that written revisit conditions are the mechanism that makes a rejection durable.

## Handoff
- Source: `operator request`
- Scope: `CR-01, CR-02, CR-03, CR-04, CR-05, CR-06, CR-07, CR-08, CR-09, CR-10, CR-11, CR-12, CR-13, CR-14, CR-15, CR-16, CR-17, CR-18, CR-19, CR-20, CR-21, CR-22, CR-23, CR-24, CR-25, CR-26, CR-27, CR-28, CR-29, CR-30, CR-31, CR-32, CR-33, CR-34, CR-35, CR-36, CR-37, CR-38, CR-39, CR-40, CR-41, CR-42, CR-43, CR-44, CR-45, CR-46, CR-47, CR-48, CR-49, CR-50, CR-51, CR-52, CR-53, CR-54, CR-55, CR-56, CR-57, CR-58, CR-59, CR-60, CR-61, CR-62, CR-63, CR-64, CR-65, CR-66, CR-67, CR-68, CR-69, CR-70, CR-71, CR-72, CR-73, CR-74, CR-75, CR-76, CR-77, CR-78, CR-79`
- State: `reviewed`
- Evidence: `reviewed main at 5eff971 by 5 parallel agents on the canonical cluster split plus one nested sub-agent on the design-prototype Node surface whose four spot-checked claims were independently re-verified at source; all 16 documented gates run green in ~21.5 s by two independent agents; ~60 adversarial probes with every in-tree mutation restored and verified byte-for-byte; all 45 v10 findings confirmed closed (40 verified, 5 decided) with no regression`
- Next: `/impl-guide docs/audits/code-review-report-v11.md critical`
