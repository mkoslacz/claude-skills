# R3-brain-memory-setup — repair round 1

Guide: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md`
Verification consumed: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md`
Base: `51ef0356816d40529305eb813971adf33ca52c94`
Cards: `IMPL-81` (was `partial`, 8 of 10 DoD)

---

## IMPL-81

### Unmet bullets, as the verification measured them

The verification left exactly two of ten DoD checkboxes unmet. Every other bullet — the
observable, `profile.py` byte-identity, the three doctor states, both template paths, the two
named modules, and the four lint/type gates — was `verified` and is untouched by this repair.

**DoD 1b (report artifact, not code).** "…and the implementation report states that the second
cell is unchanged by design with the reason from `#### Reading at guide time`." The consumed
implementation report `docs/impl-guides/merged-review-v5-impl-report-20260903-1300.md:145` is the
only place either key appears and the sentence is truncated mid-clause; `grep -n "unchanged by
design"` over that whole report returns nothing.

**DoD 7 (code).** "Every new test drives a fixture home; none reads or writes `$HOME/.config`, and
each asserts the decoy `$HOME` tree is unchanged." Of the 8 tests added by `8c5033f`:

| test | module | gap the verification measured |
|---|---|---|
| `test_hooks_report_an_unresolvable_vault_on_stderr_and_keep_stdout_empty` | setup contract | asserted `tree_state(home)` only, no decoy sweep |
| `test_hooks_stay_silent_on_a_host_with_no_config_file_at_all` | setup contract | asserted no tree at all |
| `test_the_fallback_guard_no_longer_keys_on_file_existence` | brain-memory contract | static file reader, drives no home |
| `test_no_template_resolves_the_vault_with_an_either_or_branch` | setup contract | static file reader, drives no home |

The "`$HOME/.config` is never read or written" half was already met and stays met.

### What I changed

`tests/test_brain_memory_setup_contract.py`

1. `hook_home()` learns an optional `legacy_vault`, and a new `spare_vault()` helper builds a
   second, distinguishable vault under the test's own temp base. Needed for (4).
2. `test_hooks_report_an_unresolvable_vault_on_stderr_and_keep_stdout_empty` captures
   `before_decoy` and asserts `tree_state(self.decoy_home)` at the end.
3. `test_hooks_stay_silent_on_a_host_with_no_config_file_at_all` captures both `before_home` and
   `before_decoy` and asserts both at the end.
4. `test_no_template_resolves_the_vault_with_an_either_or_branch` keeps its two static readings and
   now also drives a fixture home. The drive is not a copy of the existing fallback test: it puts a
   **namespaced** shared config and a legacy config pointing at **different** vaults on one home and
   asserts the shared one wins. A sequence has an order; reading the source cannot show it, and an
   either/or inverted into "legacy last wins" reads identically in the file. Ends with the decoy
   assertion.

`tests/test_brain_memory_contract.py`

5. `test_the_fallback_guard_no_longer_keys_on_file_existence` keeps the source finding's observable
   regex and now also drives two isolated fixture homes (namespaceless shared config, with and
   without a legacy config, `HOME` pointed at a decoy, `XDG_CONFIG_HOME` stripped) and asserts the
   consequence the finding was actually about: `niepoprawny profil` — the line
   `profile.py resolve`'s refusal prints — appears in neither shape. Decoy asserted per shape.

No shipped artifact changed. `git diff --stat` for the whole repair:

```
 tests/test_brain_memory_contract.py       | 25 +++++++++++++++
 tests/test_brain_memory_setup_contract.py | 53 +++++++++++++++++++++++++++++--
 2 files changed, 76 insertions(+), 2 deletions(-)
```

### Mutations applied and the MEASURED reddened sets

Route: managed probe — `python3 references/scratch_workspace.py run-probes --repo . --ref
51ef0356816d40529305eb813971adf33ca52c94 --owner worker:r3-brain-memory-setup --spec
probes-impl-81.json --overlay-from-diff HEAD --max-live-owners 1 --max-managed-bytes 4000000000
--min-free-bytes 5000000000 --timeout 1800 --json`.
5 groups planned, 5 started, 0 skipped, `restorations_verified: 5`, `errors: []`,
`children_without_validated_evidence: 0`, duration 154.5 s. Every mutation is a byte-exact change to
a **shipped** artifact; no test file was mutated. The spec was deleted after the run (the card
declares "New files: none").

| # | Target | payload_old → payload_new | Predicted | **MEASURED red set** | Verdict |
|---|---|---|---|---|---|
| MU1 | `brain-memory/setup/doctor.sh` | `if [ "$SHARED_STATE" != namespaced ]; then` → `if [ ! -f "$CONFIG" ]; then` (restores the original defect: a namespaceless shared config is handed to `profile.py resolve`) | `test_the_fallback_guard_no_longer_keys_on_file_existence`, `test_doctor_falls_back_to_legacy_when_the_shared_config_has_no_namespace` | `['test_doctor_falls_back_to_legacy_when_the_shared_config_has_no_namespace', 'test_doctor_names_the_shared_config_state_it_actually_found', 'test_the_fallback_guard_no_longer_keys_on_file_existence']` | mismatch — superset of the prediction; the new home drive fired |
| MU2 | `templates/claude-session-start.sh` | `if [ -z "$VAULT" ] && [ -f "$LEGACY_CONFIG_FILE" ]; then` → `if [ -f "$LEGACY_CONFIG_FILE" ]; then` (legacy overwrites the shared value: the sequence inverts) | `test_no_template_resolves_the_vault_with_an_either_or_branch` | `['test_no_template_resolves_the_vault_with_an_either_or_branch']` | match |
| MU3 | `templates/codex-session-start.sh` | same | same | `['test_no_template_resolves_the_vault_with_an_either_or_branch']` | match |
| MU4 | `templates/claude-session-start.sh` | `VAULT=""\nif [ -f "$CONFIG_FILE" ]; then` → same with `: > "$HOME/leak"` inserted (a hook that writes inside the resolved home) | `test_hooks_stay_silent_on_a_host_with_no_config_file_at_all`, `test_hooks_report_an_unresolvable_vault_on_stderr_and_keep_stdout_empty`, `test_hooks_fall_back_to_the_legacy_config_when_the_namespace_is_absent` | `['test_hooks_fall_back_to_the_legacy_config_when_the_namespace_is_absent', 'test_hooks_report_an_unresolvable_vault_on_stderr_and_keep_stdout_empty', 'test_hooks_stay_silent_on_a_host_with_no_config_file_at_all']` | match |
| MU5 | `templates/claude-session-start.sh` | same anchor → `: > "$HOME/../decoy-home/leak"` (a hook that writes **outside** the resolved home, which is exactly the class the decoy sweep exists to catch) | the four hook tests plus `test_hooks_emit_no_diagnostic_after_a_real_migration` | `['test_hooks_fall_back_to_the_legacy_config_when_the_namespace_is_absent', 'test_hooks_report_an_unresolvable_vault_on_stderr_and_keep_stdout_empty', 'test_hooks_stay_silent_on_a_host_with_no_config_file_at_all', 'test_no_template_resolves_the_vault_with_an_either_or_branch']` | mismatch — see the note below |

**MU5's missing fifth test is a probe-checkout baseline artefact, not a dead assertion.** The
runner's own record shows `baseline: ["test_hooks_emit_no_diagnostic_after_a_real_migration"]` for
group `C4` — that test was **already red inside the detached probe checkout before any mutation**,
so a differential can never report it. It is green in the working tree (`Ran 79 tests … OK`). I
measured the same mutation directly in the worktree against that one test:

```
python3 -m unittest tests.test_brain_memory_setup_contract.BrainMemorySetupContractTests.test_hooks_emit_no_diagnostic_after_a_real_migration
FAIL: ... line 740, in test_hooks_emit_no_diagnostic_after_a_real_migration
    self.assertEqual(tree_state(self.decoy_home), before_decoy)
AssertionError: {'leak': ('file', 420, b'')} != {}
Ran 1 test in 0.985s — FAILED (failures=1)
```

so its decoy assertion is alive too. Why that test is red in a detached probe worktree (it runs
`setup.sh --profile local_stdio` there) I did **not** diagnose — it is out of this card's scope,
it predates the mutation, and it changes no verdict above. Naming it for whoever owns probe-host
parity.

**No mutation left every test green.** All five turned at least one guard red, and MU5 turned red
exactly the four tests that carry a decoy sweep and ran green at that baseline — including both
tests where I added that sweep and the test I converted from a static reader.

**Restore proof.** `restore_verified: true` on all five probes; `restorations_verified: 5`,
`reset_failures: 0`, `errors: []`; `owner_closeout: {clean: true, lease_absent: true,
path_absent: true, registration_absent: true, proof_error: null}`. The local MU5 re-measurement was
restored from a byte copy taken before it, and `git status --porcelain` afterwards showed only my
two intended test-file modifications — `brain-memory/setup/templates/claude-session-start.sh` is
absent from it, which is the byte-identity proof.

### Gates run (each once, at the final tree state)

| Gate | Result |
|---|---|
| `python3 -m unittest tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` | `Ran 79 tests in 82.245s`, `OK`, exit 0 |
| source `Read how`, verbatim from the repository root | `{'fallback_guards_on_file_existence': 0, 'resolver_exit_on_namespaceless_shared_config': 2}` |
| `python3 -m ruff format --check .` | `192 files already formatted`, exit 0 |
| `python3 -m ruff check .` | `All checks passed!`, exit 0 |
| `python3 -m mypy` | `Success: no issues found in 17 source files`, exit 0 |
| `git ls-files -z -- '*.sh' \| xargs -0 shellcheck --severity=error` | exit 0 |

`python3 tools/concurrent_test_run.py` and the coverage floors were **not** run — the worker brief
forbids them; the integrator's whole-tree sweep is the verdict of record.

### DoD 1b — REQUIRED TEXT FOR THIS ROUND'S IMPLEMENTATION REPORT

DoD 1b is satisfiable only by the report, not by the tree, and the consumed report is immutable. It
is therefore **still open at the end of my work** and closes when this round's implementation report
carries the statement. Paste this sentence into that report's `IMPL-81` row verbatim:

> `resolver_exit_on_namespaceless_shared_config` is **unchanged by design** and stays `2`.
> `brain-memory/setup/profile.py resolve` is asked for a transport profile; when the shared config
> carries no `brain_memory` object there is no profile, and refusing with exit 2 is the correct
> answer. This card changes only that `brain-memory/setup/doctor.sh` stops routing a namespaceless
> file to it, so the resolver is never edited and its exit code is expected to hold at `2`. The
> first cell is the card's own observable and moved `1` → `0`.

(The reason is the one the guide's `#### Reading at guide time` records; nothing here is invented.)

### Deviations from plan

- The two static readers were **extended**, not replaced: their file-level assertions (the
  observable regex; the absent either/or literal, the `#!/bin/sh` shebang, the no-`[[` rule) all
  survive byte-for-byte. Deleting them to satisfy "drives a fixture home" would have traded a
  measured guard for a bullet.
- MU5's contrived-looking `$HOME/../decoy-home/leak` is the only write the harness makes reachable
  in the decoy: `run_template` overrides `HOME` to the fixture home, so no template can otherwise
  address the decoy at all. It is still the honest falsifier for that assertion class — "a hook
  wrote outside its resolved home" — and it did redden every decoy sweep that was green at
  baseline, so none of them is a dead assertion.
- Left untouched, per the card and the brief: `brain-memory/setup/doctor.sh`, both templates,
  `brain-memory/setup/profile.py`, `references/memory-schema.md`.

### Commit

`fix: assert the decoy home and drive fixture homes in every IMPL-81 test [IMPL-81]`
