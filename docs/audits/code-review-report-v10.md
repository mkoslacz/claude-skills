# Code Review — Full Audit v10

## Audit Metadata
- **Date:** 2026-08-03 09:56:30
- **Branch:** `main`
- **Commit:** `8a9080b` — merge: lightweight text workflow, derived finding graph, and closure rounds (v5.4.0)
- **Reviewer:** Claude (extended-code-review skill) — 6 parallel agents: areas 1-4, 5-8, 9-13, 14-17,
  18-24, plus a functional design-prototype exercise
- **Toolkit version:** 5.4.0

## Summary

The lightweight architecture is sound and the everyday quality bar is high: all 11 documented gates
run green in under 15 s, the checker and its 34-test suite show unusual adversarial discipline, the
runtime adapter and untrusted-content boundary are exemplary, and the design-prototype pipeline was
proven end-to-end by execution (built prototype → `.fig` export with correct zstd chunking → decode →
near-pixel-identical re-render; 13/13 interaction assertions). Three critical items need immediate
attention: two probe-verified bypasses of the immutability/no-loss guarantee (committed rename;
lifecycle tables quoted inside code fences — the latter silently closes a real card) and a live CI
breaker (a fresh npm advisory fails the shipped audit policy with an empty exception list). Beyond
those, the recurring theme is the repository's own recorded lesson: guards narrower than their
invariants and duplicated rules that have measurably drifted (version display in three forms,
AGENTS.md stuck at 5.3.0, LLM area ranges 18-23 vs 18-24, release tags five versions behind).

## Findings (sorted by severity)

| ID | Area | Severity | Location | Problem | Recommendation |
|----|------|----------|----------|---------|----------------|
| CR-01 | 2/7 Immutability guard | ❌ crit. | references/finding_guard.py:421 | A committed rename of a committed lifecycle artifact bypasses the immutability guard: default git rename detection folds A+D into one R record, `git diff --name-only` prints only the destination, `_active_at_ref` never sees the vanished source, and `check --base <pre-rename>` exits 0. Probe-verified independently by two agents; CI's push-range guard misses the same case. Uncommitted renames and committed deletes ARE caught — only diff-side rename coalescing escapes. Fourth instance of the narrow-guard class. | Add `--no-renames` to the `git diff` invocation (fix probe-verified: the old path then trips the existing "immutable" error). Add a committed-rename regression test beside the existing uncommitted-rename test. |
| CR-02 | 15/21 Parse integrity | ❌ crit. | references/finding_guard.py:92-102, 215-237 | Fenced code blocks parse as authoritative lifecycle state. Probe: a doc quoting a `## Card verification` table inside a ```` ```markdown ```` fence, with complete Handoff, passes `check` and silently closes the real card (`open` 0/1 with no verification performed). Quoted `## Findings` / `## Handoff` variants fail loud; the verification variant is silent closure — the exact loss class the toolkit exists to prevent. Latent (current tree clean). | Strip fenced regions (``` and ~~~) in `parse_artifact` before line scanning (~10 lines, stdlib); regression tests quoting `## Findings`, `## Card verification`, and `## Handoff` inside fences. |
| CR-03 | 17/13 CI gate | ❌ crit. | design-prototype/tools/quality/npm-audit-policy.json | The shipped npm-audit gate fails on today's tree: advisory 1119441 (`uuid` <11.1.1, moderate, buffer bounds in v3/v5/v6) reached via `firebase-admin@13.10.0` transitive paths; policy has `"exceptions": []`, so `check-npm-audit.js` exits 1 (`UNAPPROVED_ADVISORY`) and the CI prototype job fails on next push. Only npm-offered fix is `firebase-admin@14` — semver-major, blocked by the deliberate pin. The gate itself works as designed; the tree is red. | Add one reviewed exception entry (advisory 1119441, exact paths, owner, review/expiry date — the format the policy test already pins), or take the firebase-admin major deliberately. |
| CR-04 | 15 Immutability guard | ⚠️ med. | references/finding_guard.py:426 | A committed file→symlink typechange bypasses immutability: `git diff` reports type `T`, which `--diff-filter=AMDR` excludes, so the artifact's effective content becomes the unguarded symlink target — mutable forever with green checks. Probe-verified; worktree-level swaps are caught. | Use `--diff-filter=AMDRT` (or drop the filter under the guarded dirs) and reject symlinked artifacts in `_discover` (`path.is_symlink()`). |
| CR-05 | 19 Context budget | ⚠️ med. | tests/test_skill_behaviour.py:214-226 | The mandatory-path classifier undercounts: the sentence splitter fails after `.**` (period inside bold), merging a conditional clause into an unconditional `Read references/review-areas.md` mention, so latest-changes-review measures 20,828 B vs ≥32,652 B real (−36%). This falsifies the module's "upper bound" claim and the review-family rationale; the miss is silent (family ceiling still covers the true cost). | Strip markdown emphasis before sentence-splitting; classify imperative "Read X" mentions as mandatory; re-record measured figures; state both error directions in the docstring. |
| CR-06 | 3/11/18 Version display | ⚠️ med. | references/version-display.md + 12 inline copies + open-threads (absent) | One runtime version-display rule in three diverging forms: the shared reference (wired by 5 skills) says "say so once and continue"; 12 skills carry an inline paraphrase with an off-by-one path ("real path → parent dir → version.txt" — that dir holds no version.txt) and "skip silently"; open-threads displays no version though the reference declares itself "shared procedure for every skill". | Pick one authority — cite `references/version-display.md` everywhere with a per-skill display target (the ux-review pattern), fix the path wording, delete the inline copies, decide open-threads explicitly. |
| CR-07 | 18/11 Doc drift | ⚠️ med. | AGENTS.md:70; CLAUDE.md/README gate lists | AGENTS.md (the Codex entry point) hardcodes "Current version: 5.3.0" while version.txt is 5.4.0 — a duplicated fact already drifted; its quality-gates list also omits `npm run format:check`/`lint`, and CLAUDE.md/README omit the ShellCheck and npm-audit-policy steps CI runs. No test derives the version-copies invariant (version.txt ↔ CHANGELOG ↔ CLAUDE.md ↔ AGENTS.md). | Point AGENTS.md at version.txt instead of a number; complete both gate lists (or add one `./check.sh` runner); add a ~10-line test asserting the version sources agree. |
| CR-08 | 11 Release tags | ⚠️ med. | session-wrap-up/SKILL.md:252; start-impl/SKILL.md bump step; git tag state | The bump flow reads `v*` release tags no step creates: tags stop at v4.1.0 while version.txt is 5.4.0 (seven untagged releases), so the "commits since the tag" assessment is wrong by five versions. 59 stale `impl-save/*` tags also linger despite runtime-execution.md mandating post-merge deletion. | Add `git tag v{version}` to the bump procedure (or key the assessment on the CHANGELOG); either delete `impl-save/*` tags at merge time or amend the doc to bless the next-run sweep. |
| CR-09 | 3/18 Area-range drift | ⚠️ med. | redo-code-review/SKILL.md:53; latest-changes-review/SKILL.md:87 | Duplicated cluster guidance drifted: both say LLM areas "18-23" while review-areas.md and extended-code-review define 18-24 — area 24 (Output Language) is silently dropped from redo's split and latest-changes' relevance table. | Fix both to 18-24; make the canonical cluster split live once in review-areas.md and have the three review skills cite it; pin the ranges in a test. |
| CR-10 | 18 Injection boundary | ⚠️ med. | vault-review/SKILL.md; brain-memory/SKILL.md | `references/untrusted-content.md` names "a vault another agent wrote" as in-scope exposure, yet vault-review (reads 10k+ bot-written notes with ingested mail/web content) and brain-memory (same vault + MCP results) never reference it — the two highest-exposure readers are the two unwired ones. | Add the untrusted-content reference to vault-review PREPARATION and brain-memory RECALL; consider open-threads for foreign-repo scans. |
| CR-11 | 24 Language profile | ⚠️ med. | references/polish-output-profile.md (0 inbound skill refs) | The Polish output profile is wired to no executing skill: both surfaces it declares governing (vault session records via brain-memory/session-wrap-up; `/goal` condition templates via goal-loop.md) never load it — and goal-loop's own Polish template violates it ("otwartych findings" where the profile's example is "ustaleń"). | Reference the profile from brain-memory SAVE, session-wrap-up Phase 3c, and goal-loop.md; fix the template's prose tokens (keep genuine literals verbatim). |
| CR-12 | 20 Routing | ⚠️ med. | 6 skill descriptions; tests/test_skill_behaviour.py:368-388 | Routing gaps measured with the repo's own matcher: six skills (impl-verify, product-review, session-wrap-up, kickstart, learn-project, redo-code-review) carry no Polish triggers and lose Polish briefs to brain-memory/extended-code-review; the false-positive guard checks only curated per-brief forbidden lists — brain-memory already claims the "full code review" brief at 0.55 ≥ 0.5 while the suite stays green. | Add Polish triggers to the six descriptions; ≥1 Polish brief per family in routing-briefs.json; assert over all non-expected skills with explicit per-brief allowances. |
| CR-13 | 21 Guard vocabulary | ⚠️ med. | references/conversion-review-modes.md:14,45 | `HAND-nn` handoff-gap IDs are actionable, status-bearing identities that "carry forward across report versions" yet have no prefix in FINDING_TOKEN, no Scope requirement, and no retention check — a dropped handoff gap is invisible to `check`/`open`, the exact silent-loss class the lifecycle rejects. | Add `HAND` to the guard vocabulary + Scope for prototype-mode conversion reports, or state explicitly that handoff gaps sit outside the no-loss guarantee. |
| CR-14 | 16/15 Format gate | ⚠️ med. | pyproject.toml (ruff scope) | `ruff format --check .` covers ~362 tracked .md including 281 immutable docs/, and ruff 0.16 reformats Python fences inside Markdown (verified): the first report quoting real non-ruff-formatted Python fails the gate, and the only ruff-offered fix is rewriting an immutable committed artifact — which the guard then rejects. Latently self-contradictory gate set. | `extend-exclude = ["docs", ".review-lineage-archive"]` under `[tool.ruff]`; keep references/*.md in scope. |
| CR-15 | 1/17 Dead tooling | ⚠️ med. | design-prototype/tools/quality/check-python-coverage.py; executable-quality-baseline.json (terminal_python); tests/fixtures/review-findings/ | Dead quality infrastructure left by the f1f4cad reset: a 146-line coverage checker nothing invokes, ratcheting a file that commit deleted (`brain-memory/tools/terminal_continuation.py`), plus orphaned fixtures — a committed config claiming a protection that no longer runs. | Delete the script, the `terminal_python` baseline section, and the orphaned fixtures in one commit (recoverable from Git). |
| CR-16 | 17/16 Coverage ratchet | ⚠️ med. | design-prototype/tools/quality/executable-quality-baseline.json:5-45; comments.js; refresh.js | The Node ratchet floors only 7 of ~13 executable files: comments.js (1,403 LOC — past the >1000 red-flag line — at 68.5%), build-usecases.js (31.1%), proto-comments.js (43.3%) unfloored, and refresh.js (366 LOC) absent from the coverage report entirely (no test loads it) — invisible to the ratchet at 0%. | Floor every executable file at its current value; make the checker fail when a repo .js file appears on disk but not in `required_files`; add a refresh.js seam test; assess a comments.js split along its visible seams. |
| CR-17 | 17 Python coverage | ⚠️ med. | pyproject.toml; .github/workflows/tests.yml | No Python coverage measurement exists at all — locally or in CI — while the 635-LOC integrity gate is exactly the "meaningful business logic" the repo's own Tier-2 guidance says must be measured; asymmetric with the Node ratchet. Mutation testing absent everywhere (proportionate, except arguably for finding_guard itself). | Add `coverage run -m unittest` + a floor for references/finding_guard.py and tools/ to CI; optional mutation script for finding_guard. |
| CR-18 | 4 Setup tests | ⚠️ med. | brain-memory/setup/setup.sh:187-355; uninstall.sh; install.sh | The riskiest shipped shell code — awk/jq merges that rewrite the user's CLAUDE.md/AGENTS.md/settings.json — has zero automated tests (the read-only doctor path has 14), though every needed seam exists (`--target-home`, `--skip-mcp`); root install.sh's foreign-symlink ownership guard is likewise untested. | Add contract tests driving `setup.sh --apply --skip-mcp --target-home <tmp>` against fixture homes (fresh, marked, foreign, inconsistent), asserting idempotence, backups, and refusal paths. |
| CR-19 | 7 Exit codes | ⚠️ med. | brain-memory/setup/setup.sh:471 | A fully successful claude-only `--apply` exits 1: the final statement `[ "$HAS_CODEX" = true ] && note …` fails as the last command. Probe-verified. Any caller checking `$?` sees a false failure. | Use explicit `if …; fi` or end with `exit 0`. |
| CR-20 | 7 Fail-open root | ⚠️ med. | references/finding_guard.py:596-617 | `check --root /nonexistent` (or a file) prints the no-HEAD warning and `ok (0 findings, 0 cards)`, exit 0 — a typo in CI silently disables the whole gate. | Fail fast when the resolved `--root` is not an existing directory. |
| CR-21 | 7 Recovery path | ⚠️ med. | install.sh:66-74 | The documented remedy for a moved repository ("rerun ./install.sh") doesn't recover: stale links fail the ownership prefix and are skipped as "belongs to another location"; uninstall can't clean them either. Probe-verified. | Treat a dangling symlink as safely replaceable during install; at minimum say "dangling — remove manually". |
| CR-22 | functional Render | ⚠️ med. | design-prototype/tools/render.js:455-458 | With a relative directory argument (the documented invocation), the `images` symlink target resolves against the link's parent, producing a dangling link and silently broken images in rendered pages. Probe-verified; absolute path works. | Use `path.resolve(directory,'images')` (or link-relative `'../images'`); add a relative-dir seam test. |
| CR-23 | functional Export | ⚠️ med. | design-prototype/tools/generate-fig.js:93-98 | The flagship export cannot be bootstrapped from the repo: no schema donor or `.fig` fixture ships, so `generate-fig` hard-refuses until a real Figma export is supplied — the "opens in Figma" hop has no executable verification path anywhere in the repo (round-trip was proven only with a hand-built synthetic donor). | Name manual Figma import as an explicit acceptance step; consider committing a minimal schema-only donor fragment so CI can exercise the export end-to-end. |
| CR-24 | 3/9 Sibling duplication | ⚠️ med. | brain-memory/setup/{setup,doctor,uninstall}.sh; design-prototype/tools/quality/*.js | Sync-coupled duplication: MCP endpoint constants + expected-config checks live in both setup.sh and doctor.sh (doctor validates exactly what setup writes — divergence mis-reports silently); XDG resolution ×3, jq handler-removal ×4, `codex_binary` ×2; the two Node quality scripts duplicate digest/path helpers. | Extract `brain-memory/setup/lib.sh` (constants + predicates) sourced by all three; one shared `quality/evidence-utils.js`. |
| CR-25 | 7/15 Decode errors | 💡 low | references/finding_guard.py:260 | A non-UTF-8 or unreadable artifact crashes with a raw traceback that never names the offending file (fails closed, but unactionable — invites "fix the tool" in an agent loop). | Wrap the per-file read; emit `ERROR: {path}: not valid UTF-8 / unreadable` through the normal channel. |
| CR-26 | 8 Subprocess bound | 💡 low | references/finding_guard.py:370-376 | `subprocess.run` without `timeout` — the only unbounded external call left in the toolkit; a wedged git freezes the gate until the CI job limit. | `timeout=60` per git call, mapped to a clean ERROR line. |
| CR-27 | 5 CI supply chain | 💡 low | .github/workflows/tests.yml | Actions pinned by major tag, not commit SHA (all GitHub-owned; workflow holds `contents: read`, so exposure is low). | Pin `uses:` to full SHAs; let Dependabot bump them. |
| CR-28 | 5 Stale approvals | 💡 low | .claude/settings.json:51 | Standing approval for retired `references/lineage-v4.py` — grants pre-approved execution to any future file planted at that path; broad `cp *` and unprompted `git push*` compound the drift. | Prune allowlist entries when targets retire; reconsider `git push*`. |
| CR-29 | 7 Shell quoting | 💡 low | brain-memory/setup/doctor.sh:317 | `$bin` unquoted in one command substitution (its setup.sh twin is quoted); a spaced `BRAIN_MEMORY_CODEX_BIN` word-splits into a wrong diagnosis; invisible to ShellCheck at `--severity=error`. | Quote it. |
| CR-30 | 6 Crafted input | 💡 low | references/finding_guard.py:111-140 | Per-match `masked.replace()` is quadratic on crafted inputs (5.8 s at 885 KB row); real corpus unaffected (0.08 s / 4.3 MB). | If ever needed, mask in one pass (spans or combined `re.sub`). |
| CR-31 | 6 CI economy | 💡 low | .github/workflows/tests.yml:3-5 | `push:` (all branches) + `pull_request:` double-runs both jobs on PR branches. | Filter push to main or add a `concurrency` group. |
| CR-32 | 15 Downgrade licensing | 💡 low | references/finding_guard.py:498-504 | Bare-ID downgrade coverage collides across guides: one row saying `IMPL-1` licenses downgrades of `guideA#IMPL-1` and `guideB#IMPL-1` in the same report. | Require exact refs when a report downgrades cards in more than one guide. |
| CR-33 | 15 Frontmatter checks | 💡 low | brain-memory/setup/doctor.sh:184-186 | Required-field greps scan the whole note, not the frontmatter block — a body line `outcome: done` yields a false PASS (advisory linter only). | Constrain the greps to the first `---`…`---` block. |
| CR-34 | 17 Type strictness | 💡 low | pyproject.toml:31-35 | `mypy --strict` already passes clean but strict mode is not enabled, and tests/ (~2,900 LOC) is unchecked — a free ratchet unclaimed. | Set `strict = true`; consider adding tests to files. |
| CR-35 | 14 Install atomicity | 💡 low | install.sh:66-82 | Re-link is rm+ln (non-atomic): a mid-install resolution briefly sees a missing link; concurrent installs can race to EEXIST. | Link to a temp name and `mv` over, or accept and note. |
| CR-36 | 18 Severity mapping | 💡 low | impl-guide/SKILL.md:42-45 | The severity filter is ❌/⚠️/💡-based, but conversion findings carry expected-value fields and legal uses exposure labels — `/impl-guide <CONV/LEG report> critical` has no defined meaning. | One severity-mapping table per source vocabulary in impl-guide or review-lifecycle.md. |
| CR-37 | 1/24 Language policy | 💡 low | references/review-areas.md:130,140; references/quality-feedback-loop.md; brain-memory/setup/doctor.sh:123-262, setup.sh:449 | Repo-language leaks both ways: Polish "brak" ×5 in English references, six Polish maintainer comments in the setup scripts — the repo's own policy decides these cases as English. | Translate the six comments and five "brak" occurrences; no mass migration. |
| CR-38 | 23 Eval realism | 💡 low | tests/fixtures/skill-behaviour/routing-briefs.json | Briefs largely echo description vocabulary, so routing evidence proves description separability, not real-phrasing robustness; no written trigger for when a model-in-the-loop golden set becomes justified. | Add paraphrase briefs avoiding description tokens; write the escalation trigger into families.json. |
| CR-39 | 19/22 Stale figures | 💡 low | tests/fixtures/skill-behaviour/context-budget.json | Recorded `measured_max_bytes` drifted ~+120 B per family since 98c4f3f (harmless — recomputed), and the review-family rationale embeds CR-05's undercounted figure; impl-guide conversely over-counts runtime-execution.md (7.7 kB of provenance citation). | Re-measure and re-record after fixing CR-05; optionally distinguish imperative reads from citations. |
| CR-40 | 2 Scope precedence | 💡 low | references/finding_guard.py:292-312 | `expected_refs` picks the first non-empty of cards/results/verifications/projections — an artifact mixing roles would have later tables exempt from Scope validation; undocumented and unreachable via documented templates, but unenforced. | Document the single-role assumption or error on multi-role artifacts. |
| CR-41 | 3 Self duplication | 💡 low | references/finding_guard.py:62-78 vs 324-329 | `analyze()` re-derives what `Analysis.findings`/`.cards` already express. | Reuse the properties or extract shared helpers. |
| CR-42 | 3 Test helpers | 💡 low | tests/test_finding_guard.py:15 + 2 siblings | `load_guard()` copy-pasted ×3; section-extraction and git-init helpers repeated across test files (Rule of Three met). | Add `tests/support.py`. |
| CR-43 | 16 Changelog size | 💡 low | CHANGELOG.md (138.5 KB) | Largest tracked file; latest entry consistent — purely a size observation. | Optionally archive pre-5.0 entries. |
| CR-44 | 10 Hardcoded endpoint | 💡 low | brain-memory/setup/setup.sh:15-18 | MCP endpoint identity hardcoded in two scripts (acceptable for a personal bootstrap; doubles as the CR-24 drift surface). | The CR-24 lib.sh gives a single definition point; add env overrides only if a second deployment appears. |
| CR-45 | 13 Pin asymmetry | 💡 low | pyproject.toml:14-17 | Python dev tools float in minor ranges with no lock while Node is exact-pinned — a ruff patch release can break CI with no repo change. | Exact-pin ruff and mypy. |

## Details per Area

### 1. Code Quality — ⚠️
Idiomatic, intent-revealing code across Python/JS/shell; why-comments follow the repo rule. Dragged
down by the dead coverage-checker cluster (CR-15) and minor language-policy leaks (CR-37).

### 2. Architecture & Design — ❌ (until CR-01 lands)
The architecture itself is exemplary — one text contract, ephemeral derived graph, dependency-free
checker, single trust boundary in the converter, honest runtime adapter — but the core immutability
guarantee is bypassable via committed rename (CR-01) and typechange (CR-04).

### 3. Duplication & Shared Mechanisms — ⚠️
Shared references are the norm, but two duplicated rule blocks measurably drifted (CR-06 version
display, CR-09 area ranges) and sibling scripts duplicate sync-coupled logic (CR-24, CR-41, CR-42).

### 4. Tests & Coverage — ⚠️
170 tests green with outstanding adversarial discipline (non-vacuity checks, AST-derived
vocabularies, non-ASCII/rename edges); gaps: the committed-rename edge that let CR-01 live, the
untested setup.sh mutation logic (CR-18), and the ratchet blind spots (CR-16).

### 5. Security — ✅
No secrets; no command/expression injection (execFileSync/array-args/`shell:false` throughout; CI
interpolates only a git-validated SHA); untrusted `.fig`/HTML/vault inputs cross one validated
policy boundary. Remaining items are hardening polish (CR-27, CR-28, CR-29).

### 6. Performance — ✅
Real workloads fast (guard 0.08-0.18 s on 281 artifacts; explicit budgets bound every converter
path). Only crafted-input quadratic (CR-30) and CI double-runs (CR-31).

### 7. Error Handling & Resilience — ❌ (one critical)
Style is otherwise exemplary — fail-closed defaults, backups, error taxonomies — but CR-01 voids
the core guarantee, and four smaller edges give wrong signals (CR-19, CR-20, CR-21, CR-25).

### 8. Defensive Coding — ✅
Near-exemplary: every loop, retrieval, decompression, traversal, browser phase, and child process
carries a stop condition, cap, or deadline with kill escalation. Sole gap: untimed git subprocess
(CR-26).

### 9-13. Readability / Config / DevOps / Observability / Dependencies — ⚠️ (11), ✅ (10, 12, 13)
Observability is proportionally excellent (sorted, deduped, path-prefixed guard errors; doctor's
local-vs-MCP separation; coded Node errors; CI evidence uploads). DevOps: CI complete vs documented
gates but version-display drift (CR-06), untagged releases (CR-08), and doc-list drift (CR-07).
Dependencies: zero Python runtime deps verified; lockfile committed and clean; pin asymmetry
(CR-45).

### 14. Concurrency — ✅
No in-process threading by design; the real surface (multi-agent repo writes) is governed by an
unusually honest contract (never-fake-isolation, disjoint ownership, HEAD precondition born from a
dated incident); CI's push-range base catches cross-session TOCTOU. Only the install relink window
(CR-35).

### 15. Data Integrity — ⚠️
The parse→validate→guard chain is strong and deeply tested, but fenced quotations parse as state
(CR-02 — the one genuine silent-loss vector found), committed typechange bypasses immutability
(CR-04), and decode errors crash unhelpfully (CR-25).

### 16. File Size & Bloat — ✅ (minor flags)
Tracked repo is lean text (7.2 MB / 1,411 files, zero binaries); payload budget passes (17/18 under
target; design-prototype 38,729 B deliberate). Flags: comments.js 1,403 LOC (CR-16), the
ruff-vs-immutable-docs coupling (CR-14), CHANGELOG size (CR-43).

### 17. Quality Feedback Loop — ⚠️
Tier 1 exemplary (11 green gates < 15 s, all in CI). Tier 2 half-built: Node ratchet watches 7/13
files (CR-16), Python coverage absent entirely (CR-17), dead python-coverage gate (CR-15), audit
gate red today (CR-03). Tier 3 absence (mutation) proportionate except arguably finding_guard.

### 18-24. LLM/Agentic areas — ⚠️ (18, 19, 20, 24), ✅ (21, 22, 23)
Individually the 18 SKILL.md files are unusually clear and boundary-aware, with no lifecycle
contract contradictions; drift lives in duplicated shared rules (CR-06, CR-07, CR-09) and unwired
boundaries (CR-10 untrusted-content for vault readers, CR-11 Polish profile). Context budgeting is
real and tested but the classifier undercounts (CR-05). Routing descriptions are rich; evidence is
softer than its labels (CR-12, CR-38). Output validation fails in the right direction with loud
errors; residuals CR-13 (HAND-nn) and CR-02. Cost governance is honest (two byte gates,
history-derived headroom, documented outlier). The behavioural tier states its own boundary
correctly; golden-set eval correctly deferred (CR-38 names the missing escalation trigger).

## Functional design-prototype verdict

**Works end-to-end, proven by execution** at 8a9080b: 2-screen prototype built from templates
(token stylesheet, shared engine, demo panel; 13/13 puppeteer assertions incl. URL-state carry,
density/inventory switches, export mode) → `dump-frames` (5 frames, deterministic prices) →
`generate-fig` (10,431 B, 5 frames, 212 nodeChanges, correct `fig-kiwi` container, zstd chunk 1)
→ `decode`/`inspect` (exact texts, fonts, token colors, image sha1s recovered) → `render`
near-pixel-identical to the source screens. Generators (`build-changelog`, `build-usecases`) work
and fail correctly on missing docs; `refresh.js` orchestrates the full round in 12.2 s. Caveats:
the real-Figma import hop is unverifiable in-repo (CR-23), relative-path render breaks images
(CR-22), and the audit gate is red today (CR-03).

## Quick Wins
1. CR-01 + CR-04: `--no-renames` + `AMDRT` + symlink rejection in finding_guard — three one-line
   class fixes closing both immutability bypasses.
2. CR-02: strip fenced regions in `parse_artifact` (~10 lines) — closes the silent-closure vector.
3. CR-03: one reviewed npm-audit exception entry — unblocks CI today.
4. CR-19 + CR-20: `exit 0` in setup.sh and a root-exists guard clause — two 2-line fixes that stop
   wrong signals.
5. CR-14: `extend-exclude = ["docs", ".review-lineage-archive"]` — one line, removes the latent
   gate deadlock.

## Strategic Recommendations
- Consolidate duplicated rules to single authorities (version display CR-06, area clusters CR-09,
  gate lists CR-07) and pin each with a drift test — the audit's most repeated failure class.
- Build the missing Tier-2 leg: Python coverage floor for finding_guard (CR-17) and full-inventory
  Node ratchet (CR-16).
- Wire the two unwired boundaries where they matter most: untrusted-content into vault readers
  (CR-10), Polish profile into the three writing surfaces (CR-11).
- Add setup.sh mutation contract tests (CR-18) — the riskiest untested code in the repo.

## Technical Debt
- comments.js monolith (split along visible seams when next touched).
- Release-tag trail and impl-save tag hygiene (CR-08).
- Routing evidence realism (CR-12, CR-38) — cheap now, compounding later.
- Synthetic-donor gap for the Figma hop (CR-23) — decide: committed donor fragment vs documented
  manual acceptance step.

## Audit Statistics
- Files analyzed: ~170 read in full or targeted across 6 agents (all 18 SKILL.md, 16+ references,
  finding_guard.py ×4 independent reads, all 8 test modules, all Node tools, all shell scripts, CI,
  fixtures) plus ~60 repo-wide greps; 25+ adversarial probes in scratch repos; every documented
  gate executed independently by 3 agents.
- Findings: 3 critical, 21 medium, 21 low (45 total after cross-agent deduplication).
- Areas ✅: 5, 6, 8, 10, 12, 13, 14, 16, 21, 22, 23
- Areas ⚠️: 1, 3, 4, 9, 11, 15, 17, 18, 19, 20, 24
- Areas ❌: 2, 7 (both solely due to CR-01/CR-02; the underlying style is strong)

## Suggested CLAUDE.md Updates

### Audit Baseline
- Maturity: production (for its class — personal toolkit with CI, versioning, and layered gates)
- Findings: 3 critical, 21 medium, 21 low
- Areas OK: 11 of 24; attention: immutability guard hardening, duplicated-rule drift, Tier-2
  coverage legs

### Known Issues Updates
- ADD: committed-rename and fenced-quote guard bypasses until CR-01/CR-02 land; npm-audit advisory
  1119441 pending policy decision (CR-03).

### Pattern Gaps to Document
- "One rule, one home": duplicated rule blocks (version display, area clusters, gate lists) must
  cite a single reference — three measured drifts in this audit.

## Handoff
- Source: `operator request`
- Scope: `CR-01, CR-02, CR-03, CR-04, CR-05, CR-06, CR-07, CR-08, CR-09, CR-10, CR-11, CR-12, CR-13, CR-14, CR-15, CR-16, CR-17, CR-18, CR-19, CR-20, CR-21, CR-22, CR-23, CR-24, CR-25, CR-26, CR-27, CR-28, CR-29, CR-30, CR-31, CR-32, CR-33, CR-34, CR-35, CR-36, CR-37, CR-38, CR-39, CR-40, CR-41, CR-42, CR-43, CR-44, CR-45`
- State: `reviewed`
- Evidence: `reviewed main at 8a9080b by 6 parallel agents; all gates run green except the npm-audit policy (CR-03); 25+ adversarial probes; design-prototype round trip proven by execution`
- Next: `/impl-guide docs/audits/code-review-report-v10.md critical`
