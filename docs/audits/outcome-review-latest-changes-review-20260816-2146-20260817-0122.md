# Outcome Review — latest-changes-review-20260816-2146

## Review moment
- **Date:** 2026-08-17 01:22:00
- **Branch:** main
- **Commit:** `38ff3181b561c28f1b3823897432523b34a1a470` — docs: verify production-repo readiness round
- **Source report:** `docs/audits/latest-changes-review-20260816-2146.md`
- **Closing report:** `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154-verify-report-20260817-0106.md`
- **Guide:** `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md`
- **Findings:** 18 in source — 12 measured, 6 excluded (still open: 6)
- **Reviewer:** Claude (outcome-review skill)
- **Toolkit version:** 8.1.1

Every value below was produced by running the `Read how` cell of the source report verbatim against
the working tree at the commit named above. No value was taken from the guide, the implementation
report, or the closing report; where a supplementary reading is quoted it is labelled as one and was
taken here.

## Measurements

| Finding | Class | Observable | Value at emission | Value now | Read how |
|---|---|---|---|---|---|
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-01` | C | the developer-Git directory the child `PATH` prepend points at also contains a `python3` | `True` | `True` | `python3 -c "import subprocess,pathlib;d=pathlib.Path(subprocess.run(['/usr/bin/xcode-select','--print-path'],capture_output=True,text=True).stdout.strip());print((d/'usr/bin/python3').exists())"` |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-02` | achieved | terminal-phase guards inside `finish_outcome` | `0` | `1` | the source row's `python3 -c` reader over `references/review-cycle-phase-contract.py` |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-03` | achieved | target-IV replan arms that require `target_open_refs` to match before resetting it | `1` | `2` | `grep -c "self.pointers.target_open_refs !=" references/review-cycle-phase-contract.py` |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-04` | achieved | recovery treats a provably stale lease whose path is missing as reclaimable | `NO TESTS RAN` | `OK` (1 test: `test_recovery_of_a_missing_path_still_preserves_every_ambiguous_lease`, docstring "A vanished directory alone is reclaimable; every other defect still refuses.") | `python3 -m unittest tests.test_scratch_workspace_contract -k missing_path 2>&1 \| tail -1` |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-05` | C | ordering of `clean -ffdx` against `worktree unlock` inside `_remove_registered_path` | clean at relative line 8, unlock at relative line 24 | *(empty — no matching line in the range)* | `sed -n 1100,1140p references/scratch_workspace.py \| grep -n 'clean\|worktree", "unlock'` |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-06` | achieved | subprocess calls in the module with no `timeout=` | `5` | `0` | the source row's `ast`-walking `python3 -c` reader over `references/scratch_workspace.py` |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-07` | achieved | `_path_metadata` distinguishes a vanished entry from an unreadable tree | `0` | `1` | the source row's `python3 -c` reader over `references/scratch_workspace.py` |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-08` | C | the post-allocation checkout guard measures this owner's own path | `0` | `0` | `sed -n 2865,2900p references/scratch_workspace.py \| grep -c '_path_metadata'` |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-09` | C | the allocation cleanup guard also catches `KeyboardInterrupt` | `0` | `0` | the source row's `python3 -c` reader counting `except BaseException` in lines 2890–2915 |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-10` | achieved | hard refusals inside `_estimate_checkout_capacity` | `13` | `12` | the source row's `python3 -c` reader over `references/scratch_workspace.py` |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-11` | achieved | platform guards in the managed-probe entrypoint suite | `0` | `8` | `grep -c "skipUnless\|skipIf\|sys.platform" tests/test_managed_probe_entrypoint_contract.py` |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-12` | C | the probe runner compares the baseline's collected-test count | `0` | `0` | `grep -c "ran_count(baseline" tools/probe_runner.py` |

Every row above has a matching `EFF-nn` row in `## Findings` or is `achieved`. No row is marked
`B — settled historical baseline`, so no row here depends on that exemption.

### Why five class-C rows, and what each defect is

**`LCR-01` — the observable is a host property, not a repository property.** The reader asks whether
Apple's `xcode-select --print-path` directory contains a `python3`. It does, and it will keep doing
so however the child `PATH` construction is written: the finding's remedy narrows what the child
prepends, which cannot empty a directory owned by Xcode. The row therefore reads `True` before and
`True` after, and a third party comparing the two would conclude the critical finding is unfixed.
The reading cannot distinguish the two states, which is exactly what the admissibility rubric in
`references/review-lifecycle.md` forbids.

**`LCR-05`, `LCR-08`, `LCR-09` — absolute line ranges the round's own edits shifted.** All three
readers pin a literal `sed`/slice range into `references/scratch_workspace.py`. That file grew during
the round, so every range now points at unrelated code:

- `LCR-05`'s `1100,1140` no longer contains `_remove_registered_path`, which I located at
  `references/scratch_workspace.py:1358` with `grep -n "def _remove_registered_path"`. The reader
  produces no output at all — a value not comparable to `clean at relative line 8, unlock at
  relative line 24` in either direction.
- `LCR-08`'s `2865,2900` now spans the registry-scoping loop; `grep -n "own_allocated"` puts the
  post-allocation guard at `references/scratch_workspace.py:3315`–`3324`, where `_path_metadata` is
  in fact called. The reader still prints `0`, identical to emission, while the subject it was
  written to watch sits 450 lines below the window.
- `LCR-09`'s `2890<=n<=2915` window likewise holds no `except BaseException`; `grep -n "except
  BaseException"` reports thirteen occurrences, the nearest allocation-guard one at line 3355. The
  reader prints `0`, identical to emission.

Two of the three (`LCR-08`, `LCR-09`) are the worse shape: they return a value that *looks* like a
clean comparison and reads as "unchanged, effect not achieved", when the window has simply moved off
its subject. Neither row can be repaired by re-running it; the reader itself has to be anchored to a
symbol rather than to a line number.

**`LCR-12` — the reader pins one spelling of an implementation detail.** `grep -c "ran_count(baseline"`
searches for a literal call form. Reading `tools/probe_runner.py` here, the baseline count is taken
at line 982 as `baseline_count = reported_test_count(baseline_run.output)` and compared at line 1052
as `if probed_count < baseline_count:`, with `baseline_ran=str(baseline_count)` carried into the
result at lines 1065 and 1082. The comparison the observable names exists; the string the reader
greps for never had to. The row reads `0` before and `0` after and would be read as a false negative.

Nothing above is a statement about the implementation. Each of the five is a defect of the source
finding's `## Expected effects` row.

## Excluded from measurement

| Finding | Reason | Evidence |
|---|---|---|
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-13` | still open — below the round's `medium` floor, never carded | `finding_guard.py open` → `unplanned … no guide` |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-14` | still open — below the round's `medium` floor, never carded | `finding_guard.py open` → `unplanned … no guide` |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-15` | still open — below the round's `medium` floor, never carded | `finding_guard.py open` → `unplanned … no guide` |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-16` | still open — below the round's `medium` floor, never carded | `finding_guard.py open` → `unplanned … no guide` |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-17` | still open — below the round's `medium` floor, never carded | `finding_guard.py open` → `unplanned … no guide` |
| `docs/audits/latest-changes-review-20260816-2146.md#LCR-18` | still open — below the round's `medium` floor, never carded | `finding_guard.py open` → `unplanned … no guide` |

12 measured + 6 excluded = 18, the source report's full `## Findings` list. No finding is in neither
list. This is an ordinary partial run, not a deferral: the eligible set was non-empty.

## Findings

| ID | Class | Severity | Closed finding | Card | Problem | Recommendation |
|----|-------|----------|----------------|------|---------|----------------|
| EFF-01 | C | ⚠️ med. | `docs/audits/latest-changes-review-20260816-2146.md#LCR-01` | `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-05` | The expected effect reads a property of the host toolchain (`xcode-select --print-path` contains a `python3`), which no change to this repository can move. It read `True` at emission and `True` now, so the reading is identical whether the child `PATH` prepend was narrowed or not, and a third party would read the critical finding as unfixed. | Re-emit the finding with an observable inside the repository — the set of entries the child shim directory contains, or the resolved interpreter a child reports — so that the value can distinguish the two states. Do not retroactively edit the closed row. |
| EFF-02 | C | ⚠️ med. | `docs/audits/latest-changes-review-20260816-2146.md#LCR-05`, `docs/audits/latest-changes-review-20260816-2146.md#LCR-08`, `docs/audits/latest-changes-review-20260816-2146.md#LCR-09` | `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-07`, `#IMPL-10`, `#IMPL-11` | All three readers pin absolute line ranges into `references/scratch_workspace.py` (`1100,1140`, `2865,2900`, `2890–2915`). The round's own edits moved every subject out of its window — `_remove_registered_path` is now at line 1358, the post-allocation guard at 3315, the widened allocation guard at 3355. `LCR-05` now produces no output; `LCR-08` and `LCR-09` produce values byte-identical to emission while watching unrelated code, which reads as a false negative. | Re-emit each with a symbol-anchored reader (locate the `def` by name, then read within its own body, as `LCR-07` and `LCR-10` already do) rather than a literal line range. An absolute range is inadmissible in any report whose round edits the file it points into. |
| EFF-03 | C | ⚠️ med. | `docs/audits/latest-changes-review-20260816-2146.md#LCR-12` | `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md#IMPL-14` | The reader greps for the literal string `ran_count(baseline`, one possible spelling of the comparison. The comparison exists in `tools/probe_runner.py` under a different spelling (`baseline_count = reported_test_count(baseline_run.output)` at line 982, `if probed_count < baseline_count:` at line 1052), so the reader prints `0` before and `0` after and reads as a false negative. | Re-emit with an observable that a behaviour, not a spelling, decides — e.g. the runner's verdict on a payload that deletes a test method, or the presence of both counts in a real evidence row. A literal grep for one call form measures a naming choice the card never owed. |

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/outcome-review-latest-changes-review-20260816-2146-20260817-0122.md#EFF-01` | the successor finding for `LCR-01` carries an admissible expected effect | re-run this skill's admissibility check on the successor row: execute its `Read how` verbatim against the current tree and confirm the value it returns is comparable to `Value at emission` and could differ between the fixed and unfixed states | inadmissible |
| `docs/audits/outcome-review-latest-changes-review-20260816-2146-20260817-0122.md#EFF-02` | the successor findings for `LCR-05`, `LCR-08` and `LCR-09` carry admissible expected effects | re-run this skill's admissibility check on each successor row: execute its `Read how` verbatim against the current tree and confirm the reader locates its subject by symbol name rather than by an absolute line range | inadmissible |
| `docs/audits/outcome-review-latest-changes-review-20260816-2146-20260817-0122.md#EFF-03` | the successor finding for `LCR-12` carries an admissible expected effect | re-run this skill's admissibility check on the successor row: execute its `Read how` verbatim against the current tree and confirm the value it returns is decided by the runner's behaviour rather than by one literal spelling of a call | inadmissible |

A finding with no admissible expected effect is a defect of the finding, per
`references/review-lifecycle.md`.

## Legacy historical-only EFF proposal (proposal only — creates no lifecycle state)

`finding_guard.py open --root .` still lists both legacy refs below. They are reproduced verbatim
from `outcome-review/SKILL.md`; nothing here edits, reclassifies, or decides them, and neither ref is
in this report's Handoff Scope.

| Finding | Proposed action | Prospective guard | Independently verified by | Revisit when |
|---|---|---|---|---|
| `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-01` | operator may reject after explicit confirmation | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-03` | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md#IMPL-03` | the verified direct-change contract no longer rejects a fresh source finding whose `Read how` is manual-only |
| `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-02` | operator may reject after explicit confirmation | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423.md#IMPL-03` | `docs/impl-guides/operator-findings-20260807-1423-design-prototype-comment-controls-impl-guide-20260807-1423-verify-report-20260807-1643.md#IMPL-03` | the verified direct-change contract no longer rejects non-English repository-facing prose in a fresh source report |

## Summary

Seven of the twelve closed findings show their observable moved as the expected effect said:
`LCR-02` (`0` → `1`), `LCR-03` (`1` → `2`), `LCR-04` (`NO TESTS RAN` → `OK`), `LCR-06` (`5` → `0`),
`LCR-07` (`0` → `1`), `LCR-10` (`13` → `12`), `LCR-11` (`0` → `8`). Those carry nothing forward.

No class A was found: not one finding conformed to its card while leaving a readable observable
unmoved. Every failure this round is a class C — the expected effect could not measure anything.
Five of eighteen rows in a single report were unfalsifiable at emission, and four of the five share
one cause: a reader pinned to a coordinate the same round's edits were certain to move. That is the
pattern worth carrying, and `EFF-02` is its row.

## Next step

`/impl-guide docs/audits/outcome-review-latest-changes-review-20260816-2146-20260817-0122.md`

## Handoff
- Source: `docs/audits/latest-changes-review-20260816-2146.md`, `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154-verify-report-20260817-0106.md`
- Scope: `EFF-01`, `EFF-02`, `EFF-03`
- State: `reviewed`
- Evidence: `38ff3181b561c28f1b3823897432523b34a1a470`; twelve source `Read how` cells executed verbatim at that commit — `xcode-select` interpreter probe (`True`), `finish_outcome` terminal-guard count (`1`), `grep -c "self.pointers.target_open_refs !="` (`2`), `python3 -m unittest tests.test_scratch_workspace_contract -k missing_path` (`OK`), `sed -n 1100,1140p` clean/unlock ordering (empty), unbounded-subprocess AST count (`0`), `_path_metadata` `FileNotFoundError` count (`1`), `sed -n 2865,2900p … grep -c '_path_metadata'` (`0`), `except BaseException` count in lines 2890–2915 (`0`), `_estimate_checkout_capacity` refusal count (`12`), `grep -c "skipUnless\|skipIf\|sys.platform"` (`8`), `grep -c "ran_count(baseline"` (`0`); plus `finding_guard.py open --root .` for the six excluded refs
- Next: `/impl-guide docs/audits/outcome-review-latest-changes-review-20260816-2146-20260817-0122.md`
