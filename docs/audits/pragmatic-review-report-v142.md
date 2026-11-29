# Pragmatic Review — v142

## Review moment
- **Date:** 2026-11-29 10:53:15
- **Branch:** claude/delivery-overhead-cuts-20261013 (reviewed in a detached `git clone --shared`)
- **Commit:** f2a2c64aec58890058b44b8e2be2406c9b6f5de0 — release: 16.12.46 — the route for a product path outside an agent line is named
- **Scope:** which ref form package facts carry (identity or physical path), where `round_close.py ledger-init` and `package-preflight` bypass the toolkit's alias folding, and the smallest central repair.
  - **Subject.** Reported by the consumer session `abdiag-readout-fixes` on 16.12.46. The consumer uses the new layout (`docs/plumbrule/`). `impl-guide` wrote the package facts with the refs `finding_guard` prints (`docs/audits/operator-findings-…#OP-nn`) in `target_findings`, `target_open_refs` and `global_open_set`. `ledger-init` then refused with `[Errno 2]`. Rewriting one field at a time to the physical form moved the refusal from one raw comparison to the next. Only the all-physical form passed, and the ledger it wrote shows the identity form again.
  - **Toolkit text read:** `references/untrusted-content.md`, `pragmatic-review/SKILL.md`, `references/pragmatic-review-areas.md` (area 6), `references/inline-repair.md`, `references/artifact-roots.md`, `references/review-lifecycle.md` `## Artifact roots`, `references/package-intake.md`, and `CLAUDE.md`'s "Alias folding belongs to identity comparisons" rule.
  - **Code read:** `references/finding_guard.py` (`_canonical_artifact_path`, `Analysis.canonical_finding`, `parse_artifact`, `_parse_cards`). `tools/round_close.py`: `canonical_ref`, `artifact_file`, `_package_text`, `package_surfaces`, `correction_predecessor`, `_package_bootstrap`, `replay`, `ledger_init` and the `package-preflight` dispatch. `references/review-cycle-phase-contract.py`: `PhasePointers` validation and `_canonical_artifact_ref`.
  - **Predecessors read:** v125 (CR-02 Source-reports grammar, CR-03 the target-cards message), v98, v100 (the `launch-outcome` alias fold) and v141 (format). `git grep` over v49–v141 finds no row on alias folding in package facts, so nothing is repeated.
  - **Where readings ran.** The clone `…/c30-next-20261116/v142/clone`, detached at the reviewed commit. Every run sourced `env.sh`, unset `TMUX` and `TMUX_PANE`, set the private `PLUMBRULE_HOST_GATE_LOCK` and used a fresh `TMPDIR`. The reproduction (`repro/repro.py`) builds throwaway new-layout repositories (`docs/plumbrule/audits`, `docs/plumbrule/impl-guides`) and drives the real `round_close.py` CLI as a subprocess. No `claude` or `codex` process was started.
  - **Consumer access:** none. The consumer report in the brief was treated as data, and nothing in it addressed the reviewer.
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.46

## Summary

**The contract is identity for comparison and the resolved physical path for opening. Package facts may carry either form.**
- The reader that resolves an identity to its file is `round_close.artifact_file`. It folds the ref with `canonical_ref`, which delegates to `finding_guard._canonical_artifact_path`. It then picks the one existing file under either root. `CLAUDE.md` states the rule: "Alias folding belongs to identity comparisons and open-set digests; Git reads use the uniquely resolved physical artifact path".
- The two halves arrived a day apart. `package_surfaces` and `_package_text` date from `ceac0e43` (2026-09-20). `artifact_file` and the rule date from `288cd96e` (2026-09-21), and that repair never reached the package reader. `7167b4cb` (OP-31, 2026-10-09) folded one comparison (`target_findings` against card Sources) and left the rest raw.

**At 16.12.46 the package path keeps a second identity mechanism: raw strings.** It does so in three places:
- `package_surfaces` opens `ref.rpartition("#")[0]` as `root / path`, giving `[Errno 2]` for the identity form;
- it tests `target_open_refs ⊆ target_findings` as raw strings;
- `_package_bootstrap` hands the raw open sets to `PhasePointers`, whose `target_subset <= global_open_set` is raw too.

`ledger-init`'s own `observe` comparison already folds, and so does every ledger row it writes. So the physical form a consumer is forced into is laundered back to the identity form one step later.

**One finding, one root cause.**
- **CR-01 (⚠️ med.).** Delete the raw-string identity path:
  - fold the five ref-set fields once, where the facts file is read (`_package_facts`, used by the three package entry points);
  - open each source through `artifact_file`;
  - compare the source set by identity.
- Size: `tools/round_close.py` +28/−9 and `tests/test_round_close.py` +94/−0 (one new four-test class). Path fields stay as written, and no output, schema or refusal changes for a facts file that passes today.
- It is outside the inline bound. The route is P1 or the full route.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ⚠️ med. | `tools/round_close.py` `package_surfaces`: `source_paths = set(roots) \| {ref.rpartition("#")[0] for ref in facts["target_findings"]}`, then `_package_text(root, path)` (`(root / path).resolve()`) and `guard.parse_artifact(root, root / path)`, then `if not set(pointers["target_open_refs"]).issubset(facts["target_findings"])`. `_package_bootstrap`: `target_open_refs=frozenset(pointers["target_open_refs"])`, `global_open_set=frozenset(pointers["global_open_set"])`, which `references/review-cycle-phase-contract.py` `PhasePointers` checks raw (`target subset must be contained in global O(n)`). The facts are loaded raw by `json.loads` in `replay`, `ledger_init` and the identity-only `package-preflight`. Test home: `tests/test_round_close.py` (`LedgerInitTests`'s fixture) | **Paid by every new-layout package, which is every package in a repository the toolkit newly enters** (`references/artifact-roots.md`: none → `new`). The synthetic at 16.12.46 (`test.log` §2) uses the refs `finding_guard open` prints for the fixture (`docs/audits/…#OP-01`). `ledger-init` exits 1 with `[Errno 2] No such file or directory: '<scratch>/case0/docs/audits/operator-findings-20261116-1000-fresh.md'`. With `target_findings` physical: `package: open target subset contains unplanned findings`. With `target_open_refs` physical too: `target subset must be contained in global O(n)`, and the identity-only `package-preflight` agrees. Only the all-physical form exits 0, and its ledger and `open-refs-0.json` then hold `docs/audits/…#OP-01`. The full `package-preflight --root --ledger --stages` reads the same three refusals. Both card-Source forms (identity, physical) give identical results. Nothing tells an author which form is wanted (`package-intake.md` names none), so each consumer finds the all-physical form by rewriting field by field, as this one did | **Nothing a passing facts file relies on.** An all-physical facts file folds to the same identities that `observe`, the ledger and the snapshot already write (§3: same digest `db7f2a8c…` in every form). Path fields (`goal_doc`, guides, `parent_cycle`, `root_sources`) are untouched, so the Cycle plan and stage cells `ledger-init` writes are byte-identical. The negative control still refuses an unplanned target ref (`OP-02`) by its existing message. A missing file now refuses through `artifact_file` by name (`resolves to 0 files`), not with an `OSError`. Targeted modules all pass (§5): `tests.test_round_close` 187, `tests.test_round_close_2` 130, `tests.test_delivery_flow_e2e` 17, `tests.test_delivery_flow_e2e_2` 4, `tests.test_goal_loop_contract` 29 | **None for the raw form.** `git log -S'def _package_text'` gives `ceac0e43`, a day before the alias resolver and the rule existed (`288cd96e`). `git log -S` on the folded `target_findings` line gives `7167b4cb` (OP-31). That commit fixed the findings comparison's message and fold and recorded no reason to keep the subset test or the opens raw. No test pins a raw-only behaviour (`git grep "unsafe Markdown path" tests` exits 1). Searched: `CLAUDE.md`, `references/artifact-roots.md`, `review-lifecycle.md` `## Artifact roots`, `package-intake.md`, v98, v100, v125 | **Survivor: `canonical_ref` + `artifact_file`.** (1) One loader, `_package_facts(facts_file)`, folds `pointers.target_open_refs`, `pointers.global_open_set`, `target_cards`, `target_findings` and `attempted_cards` through `canonical_ref`. `replay`, `ledger_init` and the identity-only `package-preflight` call it instead of `json.loads`. (2) `_package_text` opens through `artifact_file` (keeping its `.md` check; `artifact_file` keeps the escape check). (3) `package_surfaces` folds `roots` into `source_paths` and parses each source through `artifact_file`. The raw subset test then compares identities with no edit. No new state, flag, schema, file or mandatory byte. `fix-CR-01.patch` numstat: `28 9` `tools/round_close.py`, `94 0` `tests/test_round_close.py`. **Inline fit: no.** `inline_repair_bound` returns "it changes tools/round_close.py by more than 3 added or removed lines" (§7). No three-line subset repairs all three refusals, since each is load-bearing (§4). The route is P1 (`--commit-index --targeted-gate`, an operator-confirmed `landed`) under a G-64 admission, or the full route |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v142.md#CR-01` | whether `ledger-init` and `package-preflight` (identity-only and full) accept a new-layout package whose facts name the source finding in the identity form, the physical form or a mix, still refusing an unplanned target ref | From the repository root run `python3 -m unittest tests.test_round_close.NewLayoutPackageRefFormTests`. The value is unittest's own result line. Every assertion is `assertEqual` over exit codes, schemas, the O(0) snapshot's `refs` list and one whole stderr line | `FAILED (errors=1)` at `f2a2c64a`, where the class is absent (`AttributeError`). With the test hunk alone it is `FAILED (failures=5)`: the identity form gives `[Errno 2]`, the mixed forms give `open target subset contains unplanned findings` and `target subset must be contained in global O(n)`, and only the all-physical test passes. With `fix-CR-01.patch` it is `OK`. Each of the three non-test parts is load-bearing (§4) |

## Questions answered

1. **(a) The contract.**
   - **Form.** Either form is accepted. Identity is what gets compared, and the resolved physical path is what gets opened.
     - `finding_guard` treats `docs/audits/x.md#OP-01` and `docs/plumbrule/audits/x.md#OP-01` as one identity (`_canonical_artifact_path`; `review-lifecycle.md` `## Artifact roots`: "Neither root is rewritten and neither is preferred at read time").
     - `open` prints the identity (§2).
     - `references/artifact-roots.md` keeps existing paths byte-exact and leaves reading to the reader authority.
     - `package-intake.md` names no form, so a facts author has no reason to rewrite what the guard printed.
   - **The resolver.** `round_close.artifact_file(root, value)` maps an identity, or a physical path, to the one existing file: "Resolve an identity to its physical file; never use aliases as Git paths". `canonical_ref` maps either form to the identity. `outcome_measurement_recovery._physical` is the Git-tree twin.
   - **Where `package_surfaces` bypasses it.** Three places:
     - `_package_text` (`(root / path).resolve()`) and `parse_artifact(root, root / path)` over `source_paths`, which mixes physical `roots` with identities taken from `target_findings`;
     - the raw `issubset`;
     - `_package_bootstrap`, which passes the raw sets into `PhasePointers`.
   - **Other package or ledger readers.** `git grep` finds no facts reader outside `round_close.py` (§1).
     - Inside it, `ledger_init` already compares `canonical_ref(guide) != canonical_ref(first_guide)`, folds the target subset and the expected O(0) set, and `replay` folds the stage guide. Those are fine.
     - The remaining raw comparisons are on **path fields** (all priced and kept below):
       - `_package_tuple(path, text) != expected` (the Goal tuple against `goal_doc`/`first_guide`/`parent_cycle`);
       - `roots != tuple(pointers["root_sources"])`;
       - `correction_predecessor`'s `(root / source).read_bytes()`;
       - `parse_artifact(root, root / guide_path)`.
     - Those fields are paths the package writer copies from the files it writes, and `finding_guard` does not print them. They are also echoed into the Cycle plan and stage cells `ledger-init` writes. No failure is recorded for them, and the consumer did not hit one.
2. **(b) Reproduction** (`test.log` §2 at `f2a2c64a`, §3 with the patch; card Sources in the identity form, and repeated with physical card Sources, which gives identical results).

   | Facts form (`target_findings` / `target_open_refs` / `global_open_set`) | `ledger-init` at 16.12.46 | identity-only `package-preflight` | full `package-preflight` | with the patch (all three) |
   |---|---|---|---|---|
   | identity / identity / identity (as `finding_guard open` prints) | exit 1 `[Errno 2] No such file or directory: '…/docs/audits/operator-findings-20261116-1000-fresh.md'` | exit 0 | exit 1, same `[Errno 2]` | exit 0; snapshot `refs` `["docs/audits/…#OP-01"]` |
   | physical / identity / identity | exit 1 `package: open target subset contains unplanned findings` | exit 0 | exit 1, same | exit 0, same snapshot |
   | physical / physical / identity | exit 1 `target subset must be contained in global O(n)` | exit 1, same | exit 1, same | exit 0, same snapshot |
   | physical / physical / physical | exit 0; ledger target-subset cell and snapshot in the identity form | exit 0 | exit 0 | exit 0, same snapshot |

3. **(c) The smallest central repair, priced.**

   | Option | Price | Keeps / breaks | Verdict |
   |---|---|---|---|
   | D0: do nothing | 0 lines. Every new-layout package pays one undiagnosable `[Errno 2]` and a field-by-field rewrite into a form the ledger discards | keeps two identity mechanisms on the package path | refused |
   | D1: document "write physical refs" in `package-intake.md` | about 2 lines of text, plus `impl-guide` copying the opposite of what `finding_guard` prints; mixed forms still refuse | contradicts `## Artifact roots` ("neither is preferred") | refused (additive, and keeps the mechanism) |
   | **CR-01: fold the facts' ref sets at load + open through `artifact_file` + identity `source_paths`** | `+28 −9` code, `+94 −0` tests. 0 B on any mandatory path | every passing facts file reads as before; ledger, snapshot and stage outputs byte-identical | proposed |
   | C-local: fix the three sites in place (fold at line 2197, fold in `_package_bootstrap`, resolve in the source loop) | about the same lines, but the identity-only `package-preflight` and the `DeliveryPhaseMachine` `target_findings`/`target_cards`/`attempted_cards` would still be raw, so a mixed card form keeps refusing | three folds instead of one | rejected (not central) |
   | C-wide: also fold the path fields and the Goal tuple comparison | +6 lines, and it changes what `ledger-init` writes into the Cycle plan and stage cells, which `_existing_cycle_ledgers` and the stage readers match | widens the change to outputs with no recorded failure | rejected |

4. **(d) Pinning tests** (`fix-CR-01.patch`, synthetic only, new class `tests.test_round_close.NewLayoutPackageRefFormTests`, reusing `LedgerInitTests`'s fixture builders with `docs/plumbrule/` paths):
   - `test_ledger_init_accepts_the_refs_finding_guard_prints`: identity form, exit 0, snapshot `refs` equals the identity.
   - `test_ledger_init_folds_mixed_ref_forms`: physical/physical/identity.
   - `test_ledger_init_still_accepts_physical_refs`: today's only working form, kept.
   - `test_package_preflight_folds_every_form_and_still_refuses_unplanned`: the three non-physical forms through both `package-preflight` forms, then the negative control (`OP-02` in `target_open_refs`) equal to `round close blocked: package: open target subset contains unplanned findings`.
   - No existing test changed.

## Readings

- **Static:** `test.log` §1. **Reproduction at 16.12.46:** §2. **With the patch:** §3.
- **Revert and mutation probes:** §4.
  - Test hunk alone: `FAILED (failures=5)`.
  - Without the fold: `FAILED (failures=3)`.
  - Without `_package_text`'s resolver: `FAILED (failures=4)` (`[Errno 2]`).
  - Without the source parse's resolver: `FAILED (failures=4)` (`card sources are missing from exact source reports`).
- **Targeted tests** (§5, on the patch; one process and a fresh `TMPDIR` per module), all OK:
  - `tests.test_round_close` 187 (65 s), `tests.test_round_close_2` 130 (101 s), `tests.test_delivery_flow_e2e` 17 (71 s), `tests.test_delivery_flow_e2e_2` 4 (102 s);
  - `tests.test_goal_loop_contract` 29, `tests.test_lightweight_contract.ProseAssertionSubjectTests` 10.
- **Lint** (§6, on the patch): `ruff format --check .` ("332 files already formatted"), `ruff check .` ("All checks passed!") and `python3 -m mypy` ("Success: no issues found in 55 source files"). All exit 0.
- **Inline bound:** §7. **Patch application:** §8. **Staged gate:** §9.

## What was not done

- **Nothing ran against the consumer.** Its facts file, guide and ledger were not read. The reproduction is synthetic.
- **No metadata-correction successor was exercised.** `correction_predecessor` reads `root_sources` as physical paths, and the patch leaves it so.
- **No resume, wave or terminal step ran past `ledger-init`/`package-preflight`.** No `claude` or `codex` process was started.
- **The whole-tree runner** was not run, as the brief requires.

## Open operator questions

1. **Should CR-01 ship through P1 under a G-64 admission, or through the full route?** It is outside the inline bound.
2. **Should package path fields (`goal_doc`, guides, `parent_cycle`, `root_sources`) also accept the identity form?** That would mean folding the Goal-tuple and Source-reports comparisons and resolving `correction_predecessor`'s reads. No failure is recorded for them, and this lens does not propose it.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| raw path-field comparisons in `package_surfaces` (Goal tuple, `roots` against `root_sources`) and `parse_artifact(root, root / guide_path)` | none measured | path fields are copied from the files the writer itself writes, `finding_guard` never prints them, and they are echoed into ledger and stage cells; folding them changes outputs | §1; option C-wide |
| `correction_predecessor`'s physical `root_sources` reads | none measured | metadata-correction only; Git reads take the physical path by rule | `CLAUDE.md` alias-folding rule |
| the `target_open_refs ⊆ target_findings` and `target_subset ⊆ global_open_set` refusals | one refusal per unplanned ref | they are the package-intake rule; CR-01 keeps them and the negative control pins them | §3/§4 |
| `artifact_file`'s refusal of a ref present under both roots | one refusal | one identity cannot be two files (`review-lifecycle.md` `## Artifact roots`) | `tools/round_close.py` `artifact_file` |

## Additive recommendations found and dropped

- **A sentence in `package-intake.md` naming the accepted form** (option D1). After CR-01 either form works, so there is nothing to document.
- **Folding package path fields** (open question 2).

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `f2a2c64aec58890058b44b8e2be2406c9b6f5de0`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v142.md`
