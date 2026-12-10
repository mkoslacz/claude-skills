# Specification — Package B-9: budget headroom reclamation, root-cause review clustering & import cycles, EFF preflight, and close-round / report-kit ergonomics

**Toolkit version:** 16.12.83 (branched from released `main` `e9f89a6b`)
**Target:** `plumbrule` (`/Users/botmateusz/workspaces/claude/claude-skills-b9`, branch `claude/b9-headroom-root-cause-and-cycle-ergonomics-20261210`, with Codex Luna delegation)
**Input:** Operator directive on 2026-12-10 following review of Package B-8 (`16.12.83`, `e3a1ae18`), `ab-test-diagnosis` `v0.13.0` (`79858c0`), `ab-test-diagnosis` `code-review-report-v2.md` (`06bbdfc`), and `docs/learnings/session-learnings-20261209-2101-b7-review-blind-spots-release.md`. Operator instruction verbatim: *"rob wszystko z p0 i p1, a jesli ma sens w tym pakiecie to i p2, jak nie ma to juz mnie nie pytaj i odlozymy na potem. juz relezase wyszly, uruchamiaj kolejna sesje claude z delegacja do luny na b9"*.
**Status:** finalized — approved by operator; ready for immediate promotion into one immutable source report on `16.12.83`.

## Asked for

1. **Reclaim orchestration-code budget headroom (`>= 34,000 B` under unchanged `4,324,000 B` cap):**
   - **Observed bottleneck (`16.12.83`):** `tools/skill_payload_budget.py::measure_orchestration_code` stands at `4,321,559 B / 4,324,000 B` — only **`2,441 B`** of headroom remaining. Across `tools/*.py` and `references/*.py`, `658,168 B` are comments and multi-paragraph historical docstrings (`references/finding_guard.py` 128 KB, `tools/round_close.py` 58.8 KB, `tools/probe_runner.py` 51.4 KB, `tools/wave_driver.py` 39.2 KB, `tools/round_evidence.py` 39.1 KB, `tools/skill_payload_budget.py` 15.9 KB).
   - **Acceptance conditions:**
     - Trim redundant multi-paragraph historical comments and verbose docstrings in the highest-comment orchestration modules (`references/finding_guard.py`, `tools/round_close.py`, `tools/probe_runner.py`, `tools/skill_payload_budget.py`, etc.) without changing runtime behavior, without removing legacy 3-stage compatibility, without deleting any test, and preserving every comment/docstring asserted by contract tests.
     - Net `measure_orchestration_code(Path('.')) <= 4_290_000` (leaving `>= 34,000 B` of headroom under the unchanged `4,324,000 B` cap even after all other B-9 features land).

2. **Reclaim `review` context-family headroom (`>= 4,000 B` below the `194,545 B` 1.10× cliff):**
   - **Observed bottleneck (`16.12.83`):** `redo-code-review`'s mandatory context path stands at `194,524 B` — only `21 B` below the `194,545 B` threshold where `1.10×` rounds above the `214,000 B` ceiling, causing 1-line edits in `references/runtime-execution.md` or `redo-code-review/SKILL.md` to trigger integration repairs and 4× `chore(context)` commits in both B-7 and B-8.
   - **Acceptance conditions:**
     - Trim redundant/duplicate non-normative prose across `redo-code-review/SKILL.md`, `references/review-areas.md`, `references/review-lifecycle.md`, and/or `references/runtime-execution.md` while keeping every normative rule and every contract test green, so `invocation_bytes("redo-code-review") <= 190_500` (giving `>= 4,000 B` of headroom below `194,545 B` even after B-9's `extended-code-review` / `redo-code-review` additions!).
     - Synchronize `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py`, and `CLAUDE.md` via `tools/context_budget_rerecord.py` with all four family ceilings unchanged (`review 214,000`, `delivery 266,000`, `experience 164,000`, `memory 123,000`).

3. **Add deterministic `import_cycles` detection to `tools/review_facts.py`:**
   - **Observed gap (`ab-test-diagnosis` `code-review-report-v2.md` `CR-15`):** `review_facts.py` detected `file_sizes` and `readability_outliers` automatically, but cluster C1 had to write an ad-hoc AST script to uncover the 8-module import cycle around `scripts/readout.py` (`9` function-local back-edges).
   - **Acceptance conditions:**
     - Add an `import_cycles` key to `tools/review_facts.py`'s JSON output detecting strongly connected components (size `>= 2`) across internal tracked module imports (both module-level and function-local Python imports via `ast`, plus local/relative imports in JS/TS/Dart/Swift/Go/Rust where resolvable), sorted deterministically.
     - Keep `tools/review_facts.py <= 12,000 B` (currently `10,988 B`) and add unit tests in `tests/test_review_facts.py` covering a 2-module / function-local Python import cycle and a clean acyclic negative control.

4. **Upgrade `extended-code-review` and `redo-code-review` with `## Root-cause clusters` and file-path `context_packet` prefix:**
   - **Observed gaps (`ab-test-diagnosis` `code-review-report-v2.md`, `c5f117cf`):** (1) The audit produced 38 flat `CR-nn` rows (256 KB) without a structured `## Root-cause clusters` table grouping symptoms under their shared architectural/systemic root causes and fix-first order; (2) the orchestrator had to record a `deviation` to avoid pasting `5 × 29,495 B` of `context_packet.py full-prefix` inline into subagent prompts, instead letting each cluster read the saved prefix file once.
   - **Acceptance conditions:**
     - Update `extended-code-review/SKILL.md` and `redo-code-review/SKILL.md` to: (a) require a `## Root-cause clusters` table (`| Cluster | Root cause | Findings | Fix-first order | Blast radius |`) in synthesis/reports linking related `CR-nn` symptoms to their shared systemic root; (b) route `import_cycles` from `review_facts.py` into cluster C1; and (c) pass the saved `context_packet.py full-prefix` output to semantic subagents by **file path** (each cluster reads it once) instead of pasting it inline.
     - Add contract tests verifying `Root-cause clusters`, `import_cycles` wiring, and file-path prefix guidance, while keeping every `SKILL.md <= 48,000 B` and `redo-code-review` mandatory context `<= 190,500 B`.

5. **Close the remaining `EFF-01` Class C subset-control preflight gap (`abdiag v0.13.0 OP-05` pattern):**
   - **Observed defect (`ab-test-diagnosis` `v0.13.0`, `4319abf` / `d0d3640`):** `tools/report_preflight.py::negative_control_key_coverage_defect` only checks rows where `set(control_dict) == set(emission_dict)`. When a multi-key dict reading's declared `negative control:` prints a *strict non-empty subset* of `emission_dict`'s keys (leaving one or more printed keys uncovered, e.g. `{'k2': False}` against `{'k1': True, 'k2': True}`) without naming the uncovered keys in `unreached: {…}` (including when `unreached: {}` is empty), preflight stays silent and `outcome-review` later emits Class C `EFF-01` → Gate 1 `BLOCKED`.
   - **Acceptance conditions:**
     - Extend `negative_control_key_coverage_defect` in `tools/report_preflight.py` (already enforced prospectively in both `draft_errors(..., role="source")` and `references/finding_guard.py::_proxy_reading_errors`) so that when `len(emission_dict) >= 2` and `control_dict` is a non-empty subset of `emission_dict`'s keys (`control_dict and set(control_dict) <= set(emission_dict)`), every key in `emission_dict` that is either **missing from `control_dict`** or **equal in value (`control_dict[key] == emission_dict[key]`)** must be named in `unreached: {…}` — otherwise refuse prospectively before commit!
     - Keep committed historical reports exempt and add unit tests in `tests/test_report_preflight.py` and `tests/test_finding_guard.py` covering subset-control refusal, `unreached: {}` refusal, acceptance once uncovered keys are named in `unreached: {k1}`, and committed-history exemption.

6. **Append post-verification & `launch-outcome` steps to `close-round --final`'s `## Post-close sequence` (`B-7 Entry 1`):**
   - **Observed waste (`docs/learnings/session-learnings-20261209-2101-b7-review-blind-spots-release.md` Entry 1):** `close-round --final` stops its `## Post-close sequence` at `Launch the verifier.`, omitting `commit-verify`, `round_close.py observe`, and `wave_driver.py launch-outcome`, forcing coordinators to inspect prior runs and `--help` 5–9× per cycle.
   - **Acceptance conditions:**
     - Extend `tools/wave_driver.py`'s `## Post-close sequence` for `close-round --final` with numbered post-verification steps: (a) commit the verification report through `lifecycle_gate_dispatch.py`, (b) run `round_close.py observe` / `round_close.py resume`, and (c) once the target subset is empty, run `wave_driver.py launch-outcome` with exact pre-filled `--guide`, `--source`, `--verification`, `--collection` (all round collections + `<verify-out>/collect-final.json`), and `--run-nonce` template.
     - Preserve existing `## Next command` and `Launch the verifier.` steps intact; add unit tests in `tests/test_wave_driver.py` / `tests/test_wave_driver_2.py`.

7. **Fail fast in `tools/report_kit.py` when earlier waves' `--collection` files are omitted (`abdiag v0.13.0` R1 bug):**
   - **Observed defect (`ab-test-diagnosis` `v0.13.0` R1 impl report `2761a2a`):** Running `round_close.py report-kit` with only the last wave's `--collection` silently narrowed `card_ids` to that wave's 3 cards while `required-readings.json` / earlier `--run-dir`s covered 6 cards, generating a broken signer brief refused downstream by `report-author --role signer`.
   - **Acceptance conditions:**
     - In `tools/report_kit.py`: cross-check the cards covered by `--collection` against all cards declared in the passed `--run-dir`s (`launch-input.json`) and any `close-round/required-readings.json` present under those run directories (when `attempt_context` is absent, or intersected with `attempt_context_cards` when present). When any expected card is missing from the passed `--collection` files, raise `RoundCloseError` naming the missing card IDs and directing the caller to pass every wave's `--collection <run-dir>/collect.json`.
     - Add unit tests in `tests/test_report_kit.py` covering multi-wave missing-collection refusal and full-collection acceptance.

8. **B-8 code-review polish — `REMEASUREMENT=PASS` integrator rule clarity + per-worktree `writer_checks` `TMPDIR`:**
   - **Observed gaps (B-8 code review):** (1) `tools/workflow_codex.py` integrator prompt lets an integrator print `REMEASUREMENT=PASS` without explicitly stating that clearing an executor-declared `FAILED` card requires a `test` row with `Exit == 0` for that card in `.integration.md` (matching Python `cleared()`), creating a potential JS-vs-Python mismatch; (2) `tools/writer_checks.py::_external_writer_tmpdir` shares one flat `<tempdir>/plumbrule-writer` directory across concurrent worktrees.
   - **Acceptance conditions:**
     - Update `tools/workflow_codex.py`'s integrator prompt to explicitly state that emitting `REMEASUREMENT=PASS` when the executor declared any `FAILED` card requires at least one `test` row with `Exit == 0` for each such card in `.integration.md` (otherwise emit `REMEASUREMENT=FAIL`).
     - Update `tools/writer_checks.py::_external_writer_tmpdir(toplevel)` to use a per-worktree subdirectory `Path(tempfile.gettempdir()) / "plumbrule-writer" / <short-sha256-of-toplevel>` so two distinct worktrees receive distinct external `TMPDIR` directories.
     - Add unit tests in `tests/test_writer_checks.py` and `tests/test_workflow_codex.py`.

9. **Budget and release boundaries (execution constraint):**
   - Do **not** raise `ORCHESTRATION_CODE_CAP_BYTES` (`4,324,000 B`) or `TARGET_BYTES` (`48,000 B`), and do **not** raise any of the four family ceilings (`review 214,000`, `delivery 266,000`, `experience 164,000`, `memory 123,000`).
   - Stay strictly in `/Users/botmateusz/workspaces/claude/claude-skills-b9` on branch `claude/b9-headroom-root-cause-and-cycle-ergonomics-20261210` — no merge to `main`, no `./install.sh`, no `version.txt` / `CHANGELOG.md` / `- Version:` release bump, and no `git push`. Zero deleted tests.

## Proposed (not asked for)

None — operator authorized all P0 and P1 items and delegated the P2 scoping call.

## Open questions

None.

## Out of scope

- **P2-6 (Streaming per-workstream integrators in `workflow_codex.py run-wave`):** Deferred to Package B-10 — requires redesigning single-journal wave binding across `launch.workflow.js`, `retain`, `tier_honouring`, and `close-round`; better executed cleanly after B-9 restores `>= 34 KB` of code headroom.
- **P2-7 (Mandatory integrator revert-mutation probes):** Deferred to Package B-10 — writers already own `Card walk` revert checks and verifiers own independent mutation probes; widening integrator scope should be weighed separately against integrator cost/time.
- Removing historical 3-stage (`launcher`, `integrator`, `fix`) compatibility or deleting historical tests.
- Weakening Gate 1 (`BLOCKED` on proposed decision rows) for `outcome-review`.
- Raising `ORCHESTRATION_CODE_CAP_BYTES` (`4,324,000 B`), `TARGET_BYTES` (`48,000 B`), or any context-family ceiling.
- Releasing B-9 (`version.txt`, `CHANGELOG.md`, `./install.sh`, `git push`).
