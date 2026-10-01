# Protected measurement prerequisites — local blocked handover

Recorded at 2026-10-01T00:18:02.441715+00:00. This is a delivery handover, not independent verification or a frozen terminal attestation.

## Delivery boundary

The runtime repair is committed locally and the exact four unchanged consumer tests pass through the public handler and real native child sandbox. Delivery is **BLOCKED before independent verification**, not verified, activated, released or deployed. The initial attempt used its one extra internal repair; neither that limit nor the consumer acceptance cap has been reset.

- Repository/worktree: `/Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930`.
- Named local WIP: `fix/protected-measurement-prerequisites`; retained rather than switching the shared primary checkout. No push.
- Original base: `dd6154688f467f729cce31c70084c06f57187487`.
- Runtime implementation: `ea4254d38f4c4940374e4b1313b122464f61a001`; typed stderr/fixture correction: `b49df938c020022d7b97ab570232eb2f62464648`.
- Final measured runtime tree: `7cdcdcbc2f8673ea6aece9cf43882bcdcfdc932e`.
- Final integration result: `d4b76a1c6a413787b30702d5f731fc014a9b0983`; later changes are documentation/evidence.
- Committed implementation report checkpoint: `31cc84ea72ca573148951c06b417b0e4b2eaf86d`, `docs/impl-guides/protected-prerequisites-impl-report-20261001-0142.md`.
- The final documentation commit has its own generated `wrap-up-capture.json` under the evidence root, owner `orchestrator:wrapup`; re-collect that capture at the then-current HEAD before any future admission. The optional evidence-only retrospective emitted no report: strict pre-write validation refused the empty/no-admissible-repetitions form; no postcheck or success is claimed. The native evidence-helper transcript retains the refusal.
- External native evidence/logs: `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/toolkit-protected-prerequisites-20260930`; local only, not replicated by Git.
- Exact package: source `docs/audits/operator-findings-20260930-2244-protected-prerequisites.md`, guide `docs/impl-guides/operator-findings-20260930-2244-protected-prerequisites-impl-guide-20260930-2244.md`, Goal `docs/impl-guides/operator-findings-20260930-2244-protected-prerequisites-impl-guide-20260930-2244-goal.md`, Parent cycle `docs/impl-guides/review-cycle-protected-prerequisites-20260930-2244.md`. Card `IMPL-1`; target OP-01 through OP-03 remain open.

## Read these originals before continuation

1. This worktree's `AGENTS.md`, `CLAUDE.md`, `review-cycle/SKILL.md`, `start-impl/SKILL.md`, `impl-verify/SKILL.md`.
2. `references/runtime-execution.md`, `references/execution-cost-controls.md`, `references/full-measurements.md`, `references/managed-probe-worktrees.md`, `references/prototype-delivery-phase-machine.md`, `references/report-draft-preflight.md`.
3. The exact package and report above, plus the cycle ledger and stages in `docs/cycle-state/` carrying the same `review-cycle-protected-prerequisites-20260930-2244` stem.
4. Consumer diagnosis `/Users/botmateusz/workspaces/asystent-2/docs/context/i1-alpha-acceptance-intake-20260930-2215.md` and continuation `/Users/botmateusz/workspaces/asystent-2/docs/handover/2026-09-29-i1-alpha-to-beta-handover.md`, read-only.
5. Shared memory via the configured local vault: `AI/__manifest.md`, `AI/Working-Agreement.md`, `AI/Owner-Profile.md`, and the qualifying session receipt for this handover. `openclaw_memory` was not exposed; local vault access worked.

## What the repair does

`plumbrule_workspace` `run-measurement` now supports two explicit, closed capabilities. `external-temporary-storage` allocates a physical writable sibling outside every Git checkout, with the same managed owner's Git lease, device/inode identity, capacity admission, audit, recovery and cleanup. `process-inspection` grants an exact execution exception to real system `/bin/ps`; its Python caller and other executables retain write restrictions. The default profile is unchanged. No product test, test skip, ps stub, alternate registry or Git-environment disguise was introduced.

The existing macOS native boundary is retained. Protected child measurements are distinct from the full-access Astra/ultra implementing host. Host integration fixtures are not a fresh protected verifier admission.

## Failure before / success after

Consumer source was pinned to `6841109ca9b6e72e5cc13decaaf6500f4a50917b`.

| Reading | Actual result | Native evidence SHA-256 |
|---|---|---|
| Original public preflight | exit 1: temporary directory has the managed Git root; real ps permission denied | d1f2058bac8313c2e0ae90e070004a430d5617adeaae144352f4ac3f7e7e941c |
| Exact four tests before | 4 tests, 3 failures, 1 error; exit 1 | 20b4c883848155dec4f9d9ffae44b6117321edc6a58bcf6ea453eb75aabf5011 |
| Final documented preflight | exit 0; `TEMP_OUTSIDE_GIT_AND_PS_OWN_PID_OK` | dffd5e544b4b1cba7dbe4b14517d0398d2634947261a4114291fdfc7244ad3d6 |
| Exact four tests after | 4 tests / 0.697 seconds / OK; exit 0 | 45151916d975cce522c46baff7023ea5ecdb3bb9a085a022960b4c269f93303c |

Byte-identical native JSON is retained under `docs/cycle-state/evidence/round-1/protected-prerequisites-*.json`. Full stdout/stderr, native exits, pinned source, resource owner, capacity and teardown remain in each result. Success, intentional native exit 23, timeout and write-denial controls all left source/Git integrity intact and exact managed resources absent. Exit 23 stays failure; timeout stays an invalid measurement. Final toolkit and consumer managed audits each returned exit 0 and zero managed paths.

The four exact selectors are:

- `tests.test_check_runner.ReleaseRef.test_outside_a_checkout_the_ref_is_the_string_unknown`
- `tests.test_release.GitIdentity.test_outside_a_checkout_the_sha_falls_back_rather_than_raising_or_borrowing`
- `tests.test_release.GitIdentity.test_worktree_dirtiness_outside_a_checkout_is_false_rather_than_an_error`
- `tests.test_modules_runner.OneWorkTable.test_after_a_run_no_module_process_survives`

## Remaining blockers and independent verdict

There is **no independent verdict** and no outcome report. The earlier Sol/ultra prerequisite review at `/Users/botmateusz/.codex/sessions/2026/09/30/rollout-2026-09-30T22-10-53-01a0f3f1-00ae-7d51-bd30-20640c833418.jsonl` established the limitation; it is not an impl-verify verdict for this repair. The public protected Astra/ultra read-only launch at `31cc84ea72ca573148951c06b417b0e4b2eaf86d` returned exit 1 **before any thread or native record was created**:

```text
BEFORE_VERIFIER: before-verifier writer provenance: card IMPL-1 is attributed to more than one writer: '01a0f448-831e-7df0-a9c2-a32a9c21d76e', '01a0f4a1-22d2-7130-a682-20474382e989'
```

Both owners are actual, terminal Luna/max writers (initial planned dispatch and its permitted internal repair). The generated six-writer union reaches the committed tree; `collection_card_coverage` rejects the duplicate card attribution. The current contract has no supported same-card supersession path. Do not delete a writer, edit a receipt, impersonate an integration owner or pass a narrower collection to bypass it. `before-verifier-result.json`, `admitted-state-probe.json` and `verification1/launch-result.json` preserve the real refusals; the three outputs are also retained in Git. The launch request's requested pair is not an accepted runtime pair: no protected model turn began.

The implementation's complete local gate at `7cdcdcbc2f8673ea6aece9cf43882bcdcfdc932e` measured 4464 tests across 83 modules in 988.7 s, with one failure. The new replacement-directory test uses a text-content read, which the existing prose guard treats as a prose assertion subject; a later correction can use exact bytes without weakening the audit/ownership assertions. No such correction was made after the cap. The remaining published quality block was run separately after the suite's early exit: all coverage floors, lossless check, lint, mypy and shellcheck passed; formatter reports the missing trailing comma in the new preflight example; payload budget reports the existing `review-cycle/SKILL.md` 5-byte headroom below its 500-byte floor. These are red results, not waivers.

Nested native sandbox application also independently failed on this host with `sandbox_apply: Operation not permitted` / exit 71 in a cheap host prerequisite reading. A future protected owner must adjudicate its effect on the toolkit's native broker tests before an expensive suite. Do not unsandbox that verifier or invent gate reuse. No supported native dual-repository admission was claimed: the toolkit code and consumer source are separately pinned in the host fixtures.

`references/execution-cost-controls.md` requires: "At the cap, do not start another batch, raise the limit, or mint a package." With readiness failing, this run stops BLOCKED. That rule does not supply a new delivery round without independent feedback. The next concrete prerequisite is to establish an authorized supported admission repair for sequential same-card writers, preserving this package, history and spent cost, then complete the two focused corrections and the ordinary independent verification/outcome contract. This handover grants no broader repair or reset by itself.

## Supported route for the waiting consumer session

The route below is implemented and demonstrated, but **not activated or independently verified**. Do not start Asystent acceptance from this handover alone. After the toolkit delivery is verified and activated through the project install procedure, the consumer's own fresh protected admission must bind its then-current authorized commit. First run the exact cheap prerequisite from `references/full-measurements.md` through `plumbrule_workspace`, action `run-measurement`, with both capabilities. Stop on a nonzero/native prerequisite failure. Then the exact four-selector request at the diagnosed consumer head is:

```json
{
  "action": "run-measurement",
  "capabilities": [
    "external-temporary-storage",
    "process-inspection"
  ],
  "command": [
    "/Users/botmateusz/workspaces/asystent-2/.venv/bin/python3",
    "-m",
    "unittest",
    "-v",
    "tests.test_check_runner.ReleaseRef.test_outside_a_checkout_the_ref_is_the_string_unknown",
    "tests.test_release.GitIdentity.test_outside_a_checkout_the_sha_falls_back_rather_than_raising_or_borrowing",
    "tests.test_release.GitIdentity.test_worktree_dirtiness_outside_a_checkout_is_false_rather_than_an_error",
    "tests.test_modules_runner.OneWorkTable.test_after_a_run_no_module_process_survives"
  ],
  "kind": "reading",
  "max_live_owners": 2,
  "max_managed_bytes": 4294967296,
  "max_output_bytes": 4194304,
  "min_free_bytes": 1073741824,
  "timeout": 180
}
```

The generated broker binds the admitted head; this request cannot repoint it. Later consumer changes require fresh admission and cannot reuse the old four-test measurement as a new run. The full consumer strict sweep remains consumer-owned and was not run here.

## Activation, consumer and cost boundaries

Owned writer checkouts are retained for provenance: `/Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-workers-20260930/agent-1` at `0f7446ac373ffd2bc416bd8b144c3c04b0650e12` and `/Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-repair1-20261001/agent-1` at `25af343dc147231f448af35c4a22f3544a7d52a8`, both clean. The bootstrap checkout `/Users/botmateusz/workspaces/claude/toolkit-ledger-prerequisite-20260930` retains exactly its two original owned modifications (`tools/inner_redispatch.py`, `tests/test_inner_redispatch.py`); they are already integrated in `ceda346bdcdab57c7fd2cea24c0602a7d0c92438`, and the retained raw checkout is not described as clean. These ordinary development checkouts are distinct from managed measurement resources, all of which were removed. No unrelated worktree was pruned.

Installed `.codex/skills/{review-cycle,start-impl,impl-verify}` and corresponding `.claude/skills/` symlinks still resolve to `/Users/botmateusz/workspaces/claude/claude-skills/...` at `dd6154688f467f729cce31c70084c06f57187487`; no repaired ref is activated. No install, push, release, tag, deployment, real provider/data use, or consumer source/test/probe/lifecycle edit occurred. Version remains 15.3.0. The original four unrelated untracked toolkit files are preserved. The final source comparison (retained as `docs/cycle-state/evidence/round-1/protected-prerequisites-final-source-integrity.json`, SHA-256 `59789854a20400bbe92dd91f46616d3ddcd7552d23a9ae468d29c34686bb7df7`) reports identical primary/consumer source bytes and consumer Git administration; the only recorded primary administration change is the owned fix branch advancing.

Asystent remains clean at `6841109ca9b6e72e5cc13decaaf6500f4a50917b`; its recorded published main and peeled `v0.1.0a0` remain `7e463e91aee5d921e012035d67138b61ad64c868`. Documentation IV-01 remains closed at `4fc70f38ace7246a2132caeeea982e5f0498ede1`; 14 historical refs remain open, the last strict sweep remains 77/78 and new acceptance attempts remain 0/2. The original OP-01 unseeded control failure has unknown cause because its output/temp copy were discarded; it must not be attributed to this broker defect. The old Asystent terminal recovery claim is consumed.

Actual native pairs: parent Astra/ultra; bootstrap, main writer, internal repair and evidence helper Luna/max. Main writer reported 33,294,611 cumulative tokens; internal repair 2,350,441; bootstrap 1,928,502; the research helper's earlier completed boundary reported 8,923,756 (later bookkeeping excluded). These are partial native cumulative telemetry, not a complete run sum. Money is **unavailable**. The report retains timings, launches, rejected preflights and scope limits. Healthy long runs were polled to completion.

Two early package-gate optional smoke tests launched the real Claude CLI with empty stdin and credentials unset. Both stopped at the no-input refusal, with no model task or message, but those CLI launches violated the operator's prohibition. Every later gate/launch used the recorded process-local PATH excluding Claude while preserving the exact required executable bindings. That optional toolkit smoke is explicitly unexecuted/skipped, not a PASS; no consumer test was skipped. No further Claude launch is permitted.

## Paste-ready local continuation prompt

```text
Continue the blocked toolkit repair on this same machine; no fetch or push is needed.
Repository: /Users/botmateusz/workspaces/claude/toolkit-protected-prerequisites-20260930
Local WIP branch: fix/protected-measurement-prerequisites
Original base: dd6154688f467f729cce31c70084c06f57187487
Committed report checkpoint: 31cc84ea72ca573148951c06b417b0e4b2eaf86d
Read the current HEAD/status and this handover before any work; later commits may only carry handover evidence.
In flight: docs/impl-guides/operator-findings-20260930-2244-protected-prerequisites-impl-guide-20260930-2244.md — IMPL-1.
Read the exact originals and refusal evidence named above. Preserve all genuine native writer owners and the spent internal cycle. Establish a supported admission repair before any new implementation batch; do not silently raise/reset the limit or manufacture verification.
Host: GPT-6 Astra/ultra; standard/economy implementation: Luna/max; fresh protected independent owners retain the toolkit floor. No Claude launches/messages. No consumer edits, full acceptance sweep, acceptance-cap consumption, push, release, tag or deploy.
Do not rebase, squash, force-push or discard this branch. Own only the exact repair scope and explicitly necessary admission prerequisites.
The CI policy is documented in CLAUDE.md: private-repository Actions billing is unpaid and tests.yml runs have no executing jobs. Use the published local gates below; do not claim new CI evidence.
# Python 3.12+ (pyproject's requires-python) must resolve first, with the pinned ruff and coverage installed for it.
# An inherited VIRTUAL_ENV or PYTHONPATH from another project silently swaps that interpreter: clear both, then
# confirm `python3 -c "import markdown_it, coverage"` still resolves and restore them if it does not — where the
# project virtualenv is empty, that inherited PYTHONPATH is what supplies markdown_it, coverage, ruff and mypy.
# One process per test module, each its own coverage run --branch, combined into one dataset.
python3 tools/concurrent_test_run.py
python3 -m coverage report --include='references/finding_guard.py' --fail-under=91
python3 -m coverage report --include='tools/*' --fail-under=83
python3 -m coverage report --include='references/scratch_workspace.py' --fail-under=83
python3 -m coverage report --include='references/review-cycle-phase-contract.py' --fail-under=85
python3 -m coverage report --include='references/learning_report_guard.py' --fail-under=95
python3 references/finding_guard.py check --root . --base HEAD
python3 tools/skill_payload_budget.py
python3 -m ruff format --check .
python3 -m ruff check .
python3 -m mypy
git ls-files -z -- '*.sh' | xargs -0 --no-run-if-empty shellcheck --severity=error
Keep the measured dependency setup: Python 3.14.5 with retained PYTHONPATH /Users/botmateusz/.claude/skills-runtime/lib/python3.14/site-packages supplies markdown_it/coverage/ruff/mypy. Importing dependencies from that directory is not a Claude launch. Use the recorded no-Claude PATH or a newly verified equivalent, and report the optional CLI smoke exclusion honestly.
Open toolkit refs (derived by finding_guard.py open; target is only the three 20260930-2244 OP refs, the rest are legacy outside this repair):
- docs/audits/code-review-report-v13.md#CR-11
- docs/audits/code-review-report-v15.md#CR-06
- docs/audits/code-review-report-v15.md#CR-07
- docs/audits/latest-changes-review-20260816-2146.md#LCR-13
- docs/audits/latest-changes-review-20260816-2146.md#LCR-15
- docs/audits/latest-changes-review-20260816-2146.md#LCR-17
- docs/audits/operator-findings-20260830-1244-learning-ingest.md#OP-13
- docs/audits/operator-findings-20260907-2340-round-16-package.md#OP-04
- docs/audits/operator-findings-20260908-1720-round-23-package.md#OP-04
- docs/audits/operator-findings-20260930-2244-protected-prerequisites.md#OP-01
- docs/audits/operator-findings-20260930-2244-protected-prerequisites.md#OP-02
- docs/audits/operator-findings-20260930-2244-protected-prerequisites.md#OP-03
- docs/audits/outcome-review-operator-findings-20260830-1244-learning-ingest-20260901-0002.md#EFF-01
- docs/audits/outcome-review-operator-findings-20260830-1244-learning-ingest-20260901-0002.md#EFF-02
- docs/audits/outcome-review-operator-findings-20260831-1034-phase-machine-standalone-continuation-20260831-1832.md#EFF-01
- docs/audits/outcome-review-operator-findings-20260831-1050-report-commit-grammar-20260831-1906.md#EFF-01
- docs/audits/outcome-review-operator-findings-20260908-1112-round-21-package-20260908-1655.md#EFF-03
- docs/audits/outcome-review-operator-findings-20260908-2230-round-25-package-20260910-0746.md#EFF-01
- docs/audits/outcome-review-vault-review-report-v1-20260913-1202.md#EFF-01
- docs/audits/outcome-review-vault-review-report-v1-20260913-1202.md#EFF-02
- docs/audits/outcome-review-vault-review-report-v1-20260913-1202.md#EFF-03
- docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-10
- docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-11
- docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-12
- docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-14
- docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-15
- docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-16
- docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-17
- docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-18
- docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-22
- docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-23
- docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-19
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-23
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-24
- docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-28
- docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-39
- docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-40
- docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-41
- docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-42
- docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-43
- docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md#IV-08
- docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-10
- docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-12
- docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-13
- docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-verify-report-20260908-1436.md#IV-01
- docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-verify-report-20260908-1436.md#IV-02
- docs/impl-guides/operator-findings-20260908-1720-round-23-package-impl-guide-20260908-1745-verify-report-20260908-2020.md#IV-09
- docs/impl-guides/stranded-work-recovery-verify-report-20260902-2052.md#IV-02
```

The committed open-set snapshot records all exact identities; this prose is presentation only. Use `/open-threads` for a fresh prioritized view, not as lifecycle state.
