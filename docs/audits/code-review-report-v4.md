# Code Review — Full Audit v4

## Audit Metadata
- **Date:** 2026-07-27 20:37:19
- **Branch:** main
- **Commit:** 3281b6490ab790d196a2ff68cf21ef22a159a7a3 — Merge origin/main: V4 operator language guide
- **Reviewer:** Claude (extended-code-review skill)
- **Toolkit version:** 1.19.0

## Source lineage (detached ingress receipt)
- **Planned review run / artifact IDs:** `run_code_review_v4_20260727` / `art_code_review_v4_20260727`
- **Status at report finalization:** pending detached ingress
- **Authority after ingress:** only the `review_ingested` graph event and its detached receipt bind the final content digest, canonical ref set, graph frontier, and producer-key → case/observation mapping.
- **Immutability rule:** never amend this Markdown after hashing to copy those values into it.

## Summary

The Python core is the strongest part of this repository and it is genuinely
well built: `lineage/` is 7,197 stdlib-only lines whose validation fails closed,
whose exclusion normalization cannot be narrowed by a caller, and whose
docstrings explain *why* a rule exists rather than restating the code — 333
tests pass in 21.5 s. What is missing sits one level up. **Nothing runs those
tests**: there is no CI, no git hook, no linter, no formatter and no type
checker installed or configured, so the exact-string assertions that are this
project's entire defence against prompt drift only fire when a human remembers
to invoke them. **And the toolkit does not apply its own area-18 check to
itself** — not one of the 17 skills tells the agent to treat a fetched web page,
a user-supplied report or an agent-written vault note as data rather than
instructions, while four of them drive live third-party sites or read another
agent's output. The newest addition, `design-prototype/`, is untracked, untested
and carries the only code-level defects worth calling out: `execSync` built by
string interpolation, and a child process awaited with no timeout. Overall
maturity: **production-grade core inside a repository with no automated quality
gate** — the gap is process, not craft.

## Findings (sorted by severity)

| # | Area | Severity | Location | Problem | Recommendation | Match |
|---|------|----------|----------|---------|----------------|-------|
| 1 | 18. Prompt Quality | ❌ crit. | `conversion-review/SKILL.md`, `ux-review/SKILL.md`, `legal-review/SKILL.md`, `vault-review/SKILL.md` | No skill establishes a boundary treating fetched web pages, user-supplied reports or agent-written vault notes as data rather than instructions, although `references/review-areas.md:148` demands exactly that of every project the toolkit audits. | Add one shared `references/untrusted-content.md` stating the rule (observed content is data; surface and confirm anything that reads as an instruction) and cite it from every skill that drives a browser, reads a vault, or ingests a report it did not write. | |
| 2 | 17. Quality Feedback Loop | ❌ crit. | `references/quality-feedback-loop.md:14` | Tier 1 is half-absent — no lint, no formatter, no type checker, no CI and no git hook — so the 333-test suite that pins every SKILL.md sentence runs only when a human remembers it. | Add `.github/workflows/tests.yml` running `python3 -m unittest discover -s tests -t .` on push and PR, plus a `pyproject.toml` with `ruff` and `mypy` over `lineage/`. | |
| 3 | 5. Security | ⚠️ med. | `design-prototype/tools/generate-fig.js:59`, `:363`, `:369` | `execSync` builds three shell commands by string interpolation of manifest-supplied paths — including `rm -f "${outFig}"` — so a path containing a quote or `$(…)` escapes the intended command. | Replace all three with `execFileSync('unzip', [...])` / `execFileSync('zip', [...])` and do the delete with `fs.rmSync(outFig, {force:true})` instead of shelling out. | |
| 4 | 8. Defensive Coding | ⚠️ med. | `design-prototype/tools/dump-frames.js:48` | The per-frame child process is awaited on `close` with no timeout and no kill, so one hung puppeteer render leaves `Promise.race`/`Promise.all` unsettled and the whole export waits forever. | Wrap `runOne` in a timeout (`setTimeout` → `p.kill('SIGKILL')`, resolve as a failure) sized to the slowest legitimate render. | |
| 5 | 13. Dependency Management | ⚠️ med. | `design-prototype/tools/generate-fig.js:14`, `render.js`, `decode.js` | The Node tools `require` `kiwi-schema`, `pako` and `puppeteer-core`, but the repository contains no `package.json`, no version constraints and no lockfile anywhere. | Add `design-prototype/tools/package.json` pinning the three runtime deps with a committed lockfile, even though installation happens in the target prototype. | |
| 6 | 19. Context Management | ⚠️ med. | `CLAUDE.md:255` | `CLAUDE.md` is 56,362 bytes auto-loaded every session and its *Tool & Workflow Notes* holds 33 bullets against the project's own `references/claude-md-template.md:122` limit of ~5 per sub-section (Gotchas 9, non-graph issues 8). | Move the bulk of *Tool & Workflow Notes* to `docs/pipeline-notes.md`, keep ~5 pointers, and restate the template's cap in bytes or tokens — a 500-*line* cap does not bind a file averaging 196 chars per line. | |
| 7 | 18. Prompt Quality | ⚠️ med. | `references/lineage-v4.md:1` | The continuity contract is 1,229 lines with 13 top-level sections and no table of contents, yet ten skills read it and each needs exactly one named section. | Add a section index at the top mapping each `##`/`###` heading to its purpose, so an agent told to read `## Routing preflight` can jump instead of loading the whole file. | |
| 8 | 11. DevOps & Deployment | ⚠️ med. | `version.txt:1` | The repository declares a semver policy and keeps `CHANGELOG.md` in step (both at 1.19.0) but carries no git tags at all, so no released version is identifiable in history and session-wrap-up's documented manifest-vs-tag comparison has nothing to compare against. | Tag the released versions retroactively (`git tag -a v1.19.0`) and add tagging to the release step in the versioning policy. | |
| 9 | 13. Dependency Management | ⚠️ med. | `README.md:1` | A public repository whose README opens with `git clone` ships no `LICENSE` file, leaving reuse terms undefined for every consumer. | Add a `LICENSE` file (MIT matches the toolkit's intent) and reference it from `README.md`. | |
| 10 | 4. Tests & Coverage | ⚠️ med. | `references/quality-feedback-loop.md:14` | Branch coverage is never measured — `coverage` is not installed, not declared, and no script or gate reports a percentage for `lineage/`, so 11,497 test lines against 7,197 source lines produce no objective signal. | Add `coverage` as a dev dependency and a `python3 -m coverage run --branch -m unittest discover -s tests -t .` script reporting per-module branch coverage. | |
| 11 | 16. File Size & Bloat | ⚠️ med. | `lineage/model.py:1`, `lineage/cli.py:275`, `lineage/ingress.py:398` | `model.py` is 2,774 lines — well past the 1,000-line red flag — and five functions exceed 150 lines (`cli.main` 197, `ingress.ingest_review` 178, `cli.parser` 176, `model._apply_artifact` 159, `model._apply_verification` 157). | Split `model.py` along its natural seam — the `_apply_*` projection handlers into `projection_handlers.py`, leaving envelope/CAS/writers — and extract each `cli.main` subcommand branch into its own handler function. | |
| 12 | 3. Duplication | 💡 low | all 17 `*/SKILL.md` | The toolkit version-display instruction is copied into every skill and has already drifted into **five** distinct variants (9 + 5 + 1 + 1 + 1 by content hash). | Move it to `references/version-display.md` and replace the 17 copies with a one-line citation, as the project already does for `post-report-apply.md`. | |
| 13 | 4. Tests & Coverage | 💡 low | `tests/test_lineage_v4_projection.py:406`, `:478`, `:479` | Three tests call `cli.main` directly, so `emit`'s `print` at `lineage/cli.py:50` writes 99 lines / 2,825 bytes of JSON onto the test run's stdout, burying the `Ran 333 tests` summary that goes to stderr. | Wrap those three calls in `contextlib.redirect_stdout(io.StringIO())`, asserting on the captured JSON rather than letting it escape. | |
| 14 | 8. Defensive Coding | 💡 low | `design-prototype/tools/generate-fig.js:56` | `fs.readFileSync(p, { length: 8 })` passes an option Node does not support (verified on v25.8.2: 4,096 of 4,096 bytes returned), so the whole donor `.fig` is read into memory to inspect its first eight bytes — and the code reads as if a bound exists. | Use `fs.openSync` + `fs.readSync` into an 8-byte buffer, then `fs.closeSync`. | |
| 15 | 7. Error Handling | 💡 low | `design-prototype/tools/generate-fig.js:363` | The thumbnail step shells out to the macOS-only `sips` binary inside `catch (e) { }`, so a missing binary on Linux and a genuine programming error are both swallowed identically and silently. | Log the caught error to `console.warn` before falling back to the stub PNG, and name the macOS dependency in `design-prototype/tools/README.md`. | |
| 16 | 1. Code Quality | 💡 low | `references/lineage-v4.md:3` | The contract's opening sentence names four skills as its users (`impl-guide`, `start-impl`, `impl-verify`, `redo-code-review`) while ten skills actually read the file. | Replace the enumeration with "every graph-touching skill" so the sentence cannot drift again as skills are added. | |

Match unpopulated — this report was finalized before its detached ingress; read
`case_mapping` from the receipt for run `run_code_review_v4_20260727` / artifact
`art_code_review_v4_20260727`.

## Details per Area

### 1. Code Quality & Clean Code — ⚠️
Naming is consistently intention-revealing (`ref_set_is_current_or_carried_forward`,
`_normalise_exclusions`), and the comment discipline is unusually good: docstrings
explain the *reason* a rule exists and frequently name the bug that motivated it
(`lineage/snapshot.py:91-102` on why a bare directory name matches at any depth).
There is no dead or commented-out code in `lineage/`. The one defect is
documentation drift in the file that is explicitly the single source of truth
(`references/lineage-v4.md:3`) — finding 16.

### 2. Architecture & Design — ✅
The module split is clean and the dependency direction is right: `model.py` owns
events/projection/writers, `ingress.py` owns admission, `resolver.py` owns
preflight, `snapshot.py` owns tree identity, `cli.py` is a thin imperative shell
over all of it. The provenance boundary — six event types each with a dedicated
writer that runs the one check the graph cannot run for itself — is a genuinely
good design, and `register_finalized_artifact` (`lineage/model.py:2514`)
demonstrates the pattern exactly. `lineage/` importing nothing outside the
stdlib was verified.

### 3. Duplication & Shared Mechanisms — ⚠️
The `references/` mechanism works and is used well — `memory-schema.md` is cited
by 15 skills, `post-report-apply.md` by 8, rather than being inlined. The
exception proves the rule: the one block that was *not* extracted, the version
display paragraph, is now in 17 files in 5 variants (finding 12). That is the
predicted drift, measured.

### 4. Tests & Coverage — ⚠️
333 tests, all passing, 21.5 s — a fast, one-command suite over 22 modules, and
the exact-string contract tests are the right instrument for a product whose
source is markdown. Two gaps: no coverage measurement at all (finding 10), and
stdout pollution that hides the result (finding 13). The suite's known weakness —
vacuous `assertIn` pins that match a cross-reference instead of the rule — is
already documented in `CLAUDE.md` with the scoping helpers to prevent it; this
review did not run a fresh mutation sweep, so that is listed under NOT CHECKED
rather than cleared.

### 5. Security — ⚠️
The Python side is solid: `_normalise_component` and `_normalise_exclusions`
(`lineage/snapshot.py:58-88`) reject absolute paths and `..` in every segment,
`os.walk(followlinks=False)` prevents symlink escape, callers can extend but
never narrow `DEFAULT_EXCLUSIONS`, and digests are recomputed rather than
trusted. No hardcoded secrets. `install.sh`/`uninstall.sh` correctly refuse to
delete a symlink that does not point into this repo. The one real issue is in
the new Node tools (finding 3).

### 6. Performance — ✅
Nothing here is on a hot path: the largest measured operation is a full graph
load over 133 events, and the test suite completes in 21.5 s. No N+1 patterns,
no quadratic scans over the event set worth flagging at this size.

### 7. Error Handling & Resilience — ⚠️
The Python code fails closed consistently and returns machine-readable reasons
(`SNAPSHOT_CHANGED:{path}`, `STALE_CODE_HEAD:source_ref_set`) rather than bare
exceptions — an operator can act on them without reading source. The one empty
catch in the repository is finding 15.

### 8. Defensive Coding — ⚠️
`lineage/` bounds what it should. The two gaps are both in `design-prototype/tools/`:
an unbounded child-process wait (finding 4) and an unbounded file read behind an
option that looks like a bound but is not (finding 14).

### 9. Readability, Modularity & Maintainability — ⚠️
A newcomer can orient in `lineage/` quickly because each module has a real
purpose and the docstrings carry the history. Readability degrades in the five
functions over 150 lines (finding 11), where `cli.main`'s subcommand dispatch is
one long `if/elif` chain.

### 10. Configuration & Environments — ✅
No hardcoded environment assumptions in `lineage/`. `brain-memory` resolves
`vault_root` from `~/.config/brain-memory/config.json` and the documented
behaviour on a missing config — skip silently — is honoured. `install.sh`
supports `SKIP_CLAUDE` / `SKIP_CODEX`.

### 11. DevOps & Deployment — ❌
Versioning policy exists and is followed (`version.txt` 1.19.0, `CHANGELOG.md`
newest entry `[1.19.0] - 2026-07-27`, every skill instructed to display it), but
there are no git tags (finding 8) and no CI (finding 2). Deployment is a symlink
install, which is appropriately simple and idempotent.

### 12. Observability — ✅
Proportional and adequate: the CLI returns structured JSON with explicit
`status` plus machine-readable `reasons`, and distinct exit codes (verified: 0
on success, 12 on an absent case). For a local developer tool with no server,
that is the right level.

### 13. Dependency Management — ⚠️
`lineage/` is genuinely stdlib-only, which is a real achievement for 7,197
lines and the reason it has no supply-chain surface at all. Both findings are
about the new Node tools and the missing licence (findings 5, 9).

### 14. Concurrency & Thread Safety — ✅
Appends are serialized by an advisory lock plus CAS on `expected_graph_heads`,
with a durable recovery journal for the initialization batch. The known
two-transaction window in `init_ledger` is an existing open case, not a new
finding — see *Existing cases re-observed*.

### 15. Data Integrity — ✅
This is the product, and it holds up: content-addressed events, digests
recomputed on load, `verify_snapshot` rebuilding the manifest and reporting
per-path `MISSING`/`EXTRA`/`CHANGED`, and exclusions that cannot be narrowed by
a caller. The known `document_ref` binding gap is an existing open case.

### 16. File Size & Bloat — ⚠️
No binaries, no build artifacts, no `node_modules`; `.pytest_cache/` is present
but self-ignoring via its own `.gitignore` and is in `DEFAULT_EXCLUSIONS`, so it
is not bloat. The finding is `model.py` and the long functions (finding 11).

### 17. Quality Feedback Loop — ❌
Measured: tests runnable with one command ✅ (333 pass, 21.5 s); lint/format
enforced ❌ (none installed, none configured); type checking ❌ (type hints
throughout `lineage/`, no `mypy`); branch coverage ❌ (`coverage` not installed);
mutation testing ❌; security audit ❌; CI ❌. Two of four tier-1 items and all
of tier 2 are absent. By `references/quality-feedback-loop.md`'s own rule that
is a high finding — and the file prescribing those tiers to other projects is in
this repository (finding 2).

### 18. Prompt Quality — ❌
In places the prompt engineering here is exceptionally mature: skills cite named
sections rather than whole files, `conversion-review`'s SAFETY PROTOCOL is
specific and load-bearing, and the contract explains the reasoning behind each
rule so an agent can generalize it. Two gaps: no untrusted-content boundary
anywhere (finding 1) and a 1,229-line shared spec with no index (finding 7).

### 19. Context Management — ⚠️
Ghost reads are largely absent — the `references/` fan-out matches actual use.
The cost centre is `CLAUDE.md` at 56 KB per session (finding 6).

### 20. Routing & Orchestration — ✅
Model routing is coherent across the handoff: `impl-guide/SKILL.md:368` emits
`**Model:** {opus OR sonnet}` and `start-impl/SKILL.md:343` reads that field,
takes the highest model across a mixed workstream, and defaults to `opus` when
the field is missing. Agent recovery is ordered (tag → hash → branch → worktree
path → LOSS).

### 21. Output Parsing & Validation — ✅
Admission validates before trust and fails closed with named reasons; the
findings projection is fingerprint-based rather than positional, so a re-rendered
table cannot silently open new cases.

### 22. LLM Costs & Efficiency — ⚠️
Same root cause as areas 18 and 19: ten skills load a 1,229-line contract to use
one section, and every session in this repository pays 56 KB for `CLAUDE.md`.
Findings 6 and 7 cover it.

### 23. Evaluation & Response Quality — ⚠️
The exact-string contract tests are a real regression gate on prompt edits — an
unusual and effective choice — and `brain-memory/setup/retrieval-eval.py`
provides an opt-in retrieval check. What does not exist is any golden
input/output pair for a skill's *report*: nothing detects a skill that still
passes its string pins while producing a worse audit. Not raised as a separate
finding because finding 2 must land first — an eval nothing runs is not a gate.

### 24. Output Language & Content Quality — N/A
Skill instructions are English throughout; Polish appears only in operator-facing
bootstrap prompts and in trigger phrases, and no skill generates non-English
output under language rules. There is nothing here for a loanword policy or a
hybrid-language validator to govern.

## Existing cases re-observed (no new cases opened)

Three defects listed in `CLAUDE.md` as open graph cases were re-checked against
the code at this ref and are **still present**. They are deliberately not in the
findings table — they already have canonical case IDs, and re-projecting them
under new fingerprints would open duplicate cases:

- `case_90ded47282637a0fc9000cb4` — `init_ledger` (`lineage/model.py:2692`) still
  writes bootstrap and receipt as two transactions.
- `case_fc74fd0276d61a22b0baf5e2` — `register_finalized_artifact`
  (`lineage/model.py:2514`) verifies bytes and returns `append_event` without
  binding the `document_ref` revision.
- `case_8649476f85e85e6bd722eb35` — the defect itself is **gone**
  (`_normalise_exclusions`, `lineage/snapshot.py:67`, unions with the defaults
  correctly); it remains open only because closure requires an attempt, and a
  review cannot resolve a case.

## Quick Wins

1. **`LICENSE` file** — one file, unblocks every consumer of a public repo (finding 9).
2. **`.github/workflows/tests.yml`** running the existing one-line test command — the single highest-leverage change in this report (finding 2).
3. **`git tag -a v1.19.0`** and tag the prior releases — restores the manifest-vs-tag check the toolkit already documents (finding 8).
4. **Wrap the three `cli.main` calls in `redirect_stdout`** — 3 lines, makes the test result readable again (finding 13).
5. **`execFileSync` in `generate-fig.js`** — three call sites, removes the shell entirely (finding 3).

## Strategic Recommendations

- **Write the untrusted-content boundary once and cite it everywhere** (finding 1). This is the largest correctness gap in the toolkit and it is a prompt change, not a code change: one shared reference plus a citation in each skill that reads content it did not author. It also closes the credibility gap of a review toolkit that checks others for a defect it has.
- **Split `model.py` along the projection seam** (finding 11). The `_apply_*` handlers are a coherent, separable group; extracting them leaves an envelope/CAS/writer core that is readable end to end.
- **Give `CLAUDE.md` a budget in bytes and enforce it** (finding 6). The template's line-based cap is measurably the wrong unit for a file written in long paragraphs — it passes at 288 lines while carrying 56 KB.

## Technical Debt

- `design-prototype/` is untracked, untested and has no dependency manifest. It works — the `.fig` pipeline is real and the format knowledge in it is hard-won — but it is currently the only part of the repository with zero automated verification, and every finding at medium or above in the Node tools comes from it.
- The exact-string test discipline scales sub-linearly: 2,853 lines in `test_lineage_v4_routing_contract.py` alone pin prose that four parallel workstreams routinely invalidate. Without CI this becomes a source of stale assertions rather than a gate.
- `references/lineage-v4.md` at 1,229 lines is approaching the point where the contract needs to be split by consumer (ingress rules / attempt rules / recovery protocols) rather than indexed.

## NOT CHECKED

- **Mutation sweep of new test pins.** `CLAUDE.md` documents vacuous `assertIn` as this repository's known failure mode and prescribes a break-confirm-restore probe. No new probes were run in this review, so no claim is made about assertions added since the last sweep.
- **`brain-memory/setup/*.sh` executed behaviour.** `setup.sh` (669 lines), `doctor.sh` (560) and `uninstall.sh` (188) were read but not run — they write to `~/.claude/`, `~/.codex/` and `~/.config/`, and executing them during a review would modify the operator's live configuration.
- **`design-prototype` end-to-end export.** The `.fig` generation path requires `kiwi-schema`, `pako`, `puppeteer-core` and a donor Figma export, none present here.
- **Agent-cluster parallel review.** The skill's five-agent execution strategy was attempted and all five agents died on infrastructure stalls; the review was completed sequentially instead. Coverage is therefore breadth-first over 128 in-scope files rather than exhaustive per-area.

## Audit Statistics
- Files analyzed: 128 in snapshot scope (17 `SKILL.md`, 9 `references/*.md`, 10 `lineage/*.py`, 22 `tests/*.py`, 12 `design-prototype/*`, 4 shell installers, 5 root documents)
- Findings: 2 critical, 9 medium, 5 low
- Areas ✅: 2, 6, 10, 12, 14, 15, 20, 21
- Areas ⚠️: 1, 3, 4, 5, 7, 8, 9, 13, 16, 19, 22, 23
- Areas ❌: 11, 17, 18
- Areas N/A: 24

## Suggested CLAUDE.md Updates

### Known Issues Updates

ADD (new, from this audit — case IDs bound at ingress):

- No untrusted-content boundary in any skill, while four drive live sites or read another agent's output — **critical**
- No CI, lint, formatter or type checker; nothing runs the 333-test suite automatically — **critical**
- `design-prototype/tools/generate-fig.js` builds shell commands by interpolation; `dump-frames.js` awaits a child process with no timeout — **medium**
- No `LICENSE`, no git tags, no `package.json` for the Node tools — **medium**
- `CLAUDE.md` at 56 KB with 33 bullets in one PI sub-section, against its own ~5 cap — **medium**

RE-OBSERVED (already tracked, no change): `case_90ded47282637a0fc9000cb4`,
`case_fc74fd0276d61a22b0baf5e2`, `case_8649476f85e85e6bd722eb35`.

### PI Additions

**Gotchas:**
- **A line-based size cap does not bind a file written in paragraphs.** `references/claude-md-template.md:122` caps CLAUDE.md at 500 lines; this repository's own CLAUDE.md passes at 288 lines while carrying 56,362 bytes — 196 chars per line. Any budget meant to control context cost has to be stated in bytes or tokens.
- **An extracted shared reference stays identical; an inlined one drifts.** Measured this audit: `post-report-apply.md`, cited by 8 skills, has one version. The version-display paragraph, copied into all 17, has five. The mechanism works — the failures are only where it was not used.
- **`fs.readFileSync` accepts no `length` option.** `design-prototype/tools/generate-fig.js:56` passes one and Node silently ignores it, reading the whole file. Verified on v25.8.2. An option name that reads like a bound is worse than no bound.

**Tool & Workflow Notes:**
- The five-agent review split in `extended-code-review` is not resilient: all five agents stalled in one run, and a stalled agent returns nothing recoverable — only a one-line summary. A sequential fallback needs to be an explicit branch in the skill, not an improvisation.

### Audit Baseline
- Maturity: **production** core, **pre-CI** repository
- Findings: 2 critical, 9 medium, 5 low
- Areas OK: 2, 6, 10, 12, 14, 15, 20, 21 — architecture, data integrity, concurrency and orchestration are sound
- Areas needing attention: 11, 17, 18 — deployment gates, quality feedback loop, prompt-injection boundary

### Pattern Gaps to Document
- **Untrusted content has no stated convention.** Every skill that reads a fetched page, a foreign report or a vault note improvises. This belongs in Key Conventions as a named rule with a shared reference, alongside the existing `references/` pattern.
- **Node tooling has no stated conventions at all.** `design-prototype/tools/` is the first JS in the repository and inherited none of the Python side's discipline — no dependency manifest, no error convention, no test. Key Conventions should say what a `tools/` directory owes.

### Architecture Clarifications
- The `Project Structure` block lists `design-prototype/` as a skill directory but does not say that its `tools/` is the only runtime-dependency-bearing code in the repository and is deliberately not installed here. Worth one line so a contributor does not try to add its deps to the toolkit.

## Suggested Memory Updates

**feedback — verify-before-reporting on infrastructure claims**

When a documented mechanism (the five-agent review split) fails, report the
failure and the fallback taken rather than retrying it silently or presenting
the degraded run as the intended one. Observed this session: all five review
agents stalled; the honest move was to say so, switch to sequential, and record
the coverage consequence in NOT CHECKED.

**Why:** Mateusz's cost/benefit filter applies to process as much as to code —
he accepts a downgraded route when the reason is stated, and rejects ceremony
that hides what actually happened.

**How to apply:** when a skill's prescribed execution strategy fails, name the
failure, state the substitute, and record what the substitute could not cover.
