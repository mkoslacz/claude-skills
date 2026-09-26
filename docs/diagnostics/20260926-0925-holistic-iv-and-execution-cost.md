# Holistic IV continuation and bounded execution cost

Base: `ebdec6fadd11669c78f8c533f01747889c982ec2`. The active checkout was already at that
commit, so no newer changes needed reconciliation. Implementation lives only in the isolated
`fix/holistic-iv-execution-cost` worktree. No installation, activation, pin change, push or release.

## P2 follow-up — LCR-01 and LCR-02 closed

Review input: `/private/tmp/latest-changes-review-20260926-1123.md`, reviewing `ec131b4`.
Final implementation commit: `77d7af6156efd9d61911c44d184a6b1188df9d92` on
`fix/holistic-iv-execution-cost`. The report-only follow-up adds this evidence without changing
the tested implementation. Both findings are fixed and verified; the candidate is ready for
separate activation. This continuation changed only the two reported mechanisms and their tests.

| Finding | Cause and baseline | Minimal correction | Verified effect |
|---|---|---|---|
| LCR-01 | The standalone exception trusted working Parent cycle before committed identity. After reserving repair cycle 1, changing the field to none and omitting execution_budget admitted another public declaration and one native callback; the ledger still had one row. | Shared `read_guide_identity` compares the working guide with HEAD before returning its text. Both `admit` and public `declare` validate before the standalone exception or budget decision. Existing standalone declarations without a committed guide keep their previous path. | Public declaration and native launch refuse changes to none, none — standalone goal, and a removed field before output/callback. Ledger bytes and index are unchanged; one spent reservation remains. Legal reservations, genuine standalone guides and formal verifier exemptions pass. |
| LCR-02 | Shell recognition examined only the first token. A comment before printf made shell matching and Python parsing miss the program, granting retained-evidence status. | Strip only leading non-shebang shell comments for the existing shell signatures; keep the original text for Python parsing. No new command signatures or general prose analyzer. | Public gate-plan selects executable plus all three integration lanes for the comment-prefixed script in both docs/ and docs/plumbrule/. Ordinary JSON, commented TXT output and comment-only TXT keep the reader-only data path. |

The LCR-01 baseline did **not** demonstrate a Codex launch bypass: Codex returned
`CODEX_WAVE_DIRTY` for the same working-tree drift. The native transport used only a list-append
callback. No real model or Asystent implementation/product test was run.

Reproductions were read, then executed before either fix, and repeated after the fixes from the
candidate worktree:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -c "import runpy; runpy.run_path('/tmp/inner-redispatch-parent-drift-repro.py', run_name='__main__')"
PYTHONDONTWRITEBYTECODE=1 python3 -c "import runpy; runpy.run_path('/tmp/inner-redispatch-parent-launch-repro.py', run_name='__main__')"
PYTHONDONTWRITEBYTECODE=1 python3 /tmp/codex-retained-evidence-comment-script-repro.py
```

After the fix, the first two reproduction scripts exit 1 with the expected
`INNER_REDISPATCH: guide differs from the committed plan`; persistent regression tests additionally
assert no declaration/callback and unchanged ledger/index. The third exits 0 and reports
`executable` with lossless + Python/shell/Node integration for all four script/root combinations.
The new public gate-plan regression failed in all four comment-prefixed cases before its fix,
then passed all twelve script/data cases across both roots.

Persistent tests are in `tests/test_inner_redispatch.py` and `tests/test_finding_guard.py`.
Targeted checks: `python3 -m unittest tests.test_inner_redispatch` — 35 tests PASS (13.000 seconds);
`python3 -m unittest tests.test_round_evidence -k declare` — 10 tests PASS (2.602 seconds);
seven retained-evidence methods — PASS (14.567 seconds). A bounded independent review of LCR-01
confirmed the admission ordering and positive controls; it found no additional defect.

The published full gate ran **once** after the final executable changes, at `77d7af6`:

```sh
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
```

Result: **4,065 tests / 74 modules / zero failed**, 687.1 seconds (689.693 seconds including the
runner wrapper). All twelve gate steps exited 0. Coverage respectively: **94%, 87%, 88%, 88%, 98%**,
all above their published floors. Guard: 1,221 findings, 1,281 cards, 45 open; 1,047 artifacts.
Ruff: 252 files formatted and lint clean. mypy: 31 source files clean. All eight tracked shell
files pass severity-error shellcheck; the wrapper passed the same Git-selected file list directly.
Payload limits pass with the unchanged four-byte headroom warning. Logs for this host remain at
`/tmp/lcr-p2-full-01.log` through `12.log`, with command/exit/timing records in
`/tmp/lcr-p2-full-results.json`.

Remaining limitations are unchanged: the internal limit covers formal cycle redispatches rather
than time/tokens or local edit/test loops; shell detection is conservative and finite; admitted
writer instructions do not constrain every later OS command a worker may choose. Product-level
Asystent IV-02 optimization remains out of scope. Prior holistic/writer-scope evidence is retained,
without another broad audit. No installation, symlink change, activation, merge or push occurred.

## Reproductions and changes

| Item | Baseline reproduction | Result |
|---|---|---|
| A: holistic IV | Explicit `Source=holistic` fixture and actual Asystent resume refused `IV-02 names no target card`; phase evidence refused empty card bindings. | Explicit holistic identity is a report-bound open IV without an invented card. Resume, same-guide dirty repair, carry and target-IV replan retain its exact ref and spent round budget. Ordinary missing/foreign/mixed bindings still refuse; holistic cannot cover a verified-card downgrade. |
| B: internal repetitions | Four repeated full-wave declarations were admitted before any formal verification. | Default one extra hunt→repair cycle per formal cycle attempt, configurable as `Internal redispatch limit` in the Execution plan. Planned waves, one integration checkpoint per pass and local writer edit/test work are separate. Actual launch admission reserves cost in the existing execution record and Git index; restart, new dispatch IDs and changed feedback cannot restore it. |
| C: writer test scope | Codex prompt admission accepted both fixture writers with the canonical prefix followed by `Run ./check.sh once at the end`. | One generated structured scope assigns affected modules and targeted reproductions to each writer, whole-tree gates to final integration. Declaration and launcher compare generated bytes and actual prompt selectors; conflicting suffixes, native wrappers, scope changes and duplicate prompt arguments refuse. Repairs use the same generator with exact feedback/supplement inputs. |
| D: retained evidence | 82 JSON +92 TXT +12 MD staged fixture selected Python/shell/Node integration. | Only bounded, flat, non-executable retained data at the canonical round-evidence path receives the retained role. It retains lossless and all Markdown readers. Executable/config mixtures still select integration; malformed, unsafe or unreadable inputs refuse. |

The Source-after-STALL and linked progress-order fixes from the base remain in place.
No immutable Asystent report, guide, ledger or product file was edited.

## Existing Asystent, read-only

Subject: `asystent-2@5f142d3df89b2f6e2749ecf42268be61f491952d`.
The actual read-only invocation was recorded at candidate `ca7222bf9dec59709f8ffd7d6d548d6e7a7e55bf`;
the resume and repair-preflight reader paths were unchanged by the subsequent dispatch-scope and
documentation corrections. Source HEAD and status were identical before and after both commands.

```sh
python3 tools/round_close.py resume \
  --root /Users/botmateusz/workspaces/asystent-2 \
  --guide docs/plumbrule/impl-guides/operator-findings-20260925-2126-i1-alpha-remainder-impl-guide-20260925-2134.md \
  --verification docs/plumbrule/impl-guides/operator-findings-20260925-2126-i1-alpha-remainder-verify-report-20260926-0835.md \
  --ledger /Users/botmateusz/workspaces/asystent-2/docs/cycle-state/review-cycle-direct-change-20260925-2134-ledger-20260925-2135.md
python3 tools/round_evidence.py repair-preflight \
  --root /Users/botmateusz/workspaces/asystent-2 \
  --guide docs/plumbrule/impl-guides/operator-findings-20260925-2126-i1-alpha-remainder-impl-guide-20260925-2134.md \
  --verification docs/plumbrule/impl-guides/operator-findings-20260925-2126-i1-alpha-remainder-verify-report-20260926-0835.md \
  --ledger /Users/botmateusz/workspaces/asystent-2/docs/cycle-state/review-cycle-direct-change-20260925-2134-ledger-20260925-2135.md \
  --cards IMPL-122,IMPL-126,IMPL-127
```

Both return exit 0. Resume reports `verify dirty`, six verified cards, exactly
IMPL-122/126/127 dirty, exact IV-01 and IV-02 refs open, spent round 1 / bound 2,
next attempt 2, no stop reason and same-guide selective repair as the next action.
Repair preflight returns `launch_admitted=true` for that exact subset, with no measurement
corrections. This is read-only admission evidence, not a launched repair or product success.
The 13-ref open-set digest remains
`6d91dd765a055fdbe1d2b995ebf9a5a267efca0acc6141e7194f3864c3fc7b71`.

A temporary fixture containing the actual 186 retained/register bytes yields 184 retained-evidence
paths and two documentation paths, no refusal and no integration commands. The source repository
is read only; neither its test suite nor acceptance sweep ran.

## Regression coverage

- A: empty ordinary IV, foreign card, mixed holistic/card binding, forged and cross-predecessor
  carry, verified downgrade, target lineage, public resume/repair and replan with exhausted budget.
- B: cap zero/one/explicit configuration, repeated planned batch, hunt/repair boundary, fresh-process
  resume, changed feedback/plan/record, reserved-row deletion, and real writer integration preserving
  the exact indexed cost append.
- C: generated native and Codex calls, selective repair generation, conflicting scope/suffix,
  repeated prompt selectors, pre-catalogue/pre-worktree refusal and actual fake-runtime wave close.
- D: 186-file fixture, producer-to-dispatch path, mixed config/code, wrong path, executable mode,
  BOM/shebang and recognizable Python/shell scripts, UTF-8/control/size/depth limits,
  duplicate JSON keys and non-finite numbers including exponent overflow.

Independent peer review found and corrected duplicate prompt selector, retained script/JSON,
and internal-budget identity/persistence edge cases before integration.

## Initial delivery verification (ec131b4)

Verified implementation and instruction tree: `35a259a7e4d035f15fd1f86e8b2f28cfb65507f3`.
The original delivery commit `ec131b44c112ac1a4fb2d0f187b5baa66bbb8a9e` only completed this diagnostic.
Within that original delivery, no executable changes followed the full suite at
`059f2dc717c8117317c5404a54d325971e6efb05`. The P2 follow-up below has its own full verification.

The full `python3 tools/concurrent_test_run.py` run exercised all 74 modules in 752.4 seconds.
72 passed; the two failing modules shared one missing exact instruction sentence about timing
not being a DoD threshold. Restoring that sentence changed only `impl-guide/SKILL.md` and its
canonical context measurements. Both affected modules were then rerun separately under branch
coverage: `tests.test_falsifiable_card_contract` — 190 tests, PASS (one skip), 7.646 seconds;
`tests.test_terminal_owner` — 34 tests, PASS, 228.205 seconds. Independent log review confirmed
the terminal errors only propagated the same prose assertion. There was no reason to rerun the
other 72 modules after this documentation-only correction.

The full runner printed 4,312 tests because the terminal failure output repeated 250 nested test
results; the module cases total 4,062. This counting distinction does not change module admission.
Coverage combines the complete full-run dataset and both corrected module datasets.

| Published check | Result | Required floor |
|---|---|---|
| `references/finding_guard.py` branch coverage | 94% | 91% |
| `tools/*` branch coverage | 87% | 83% |
| `references/scratch_workspace.py` branch coverage | 88% | 83% |
| `references/review-cycle-phase-contract.py` branch coverage | 88% | 85% |
| `references/learning_report_guard.py` branch coverage | 98% | 95% |
| `finding_guard.py check --root . --base HEAD` | PASS: 1,221 findings, 1,281 cards, 45 open | lossless |
| `skill_payload_budget.py` and canonical context check | PASS, no ceiling increase | existing limits |
| Ruff format / lint | PASS: 252 files formatted | existing configuration |
| mypy | PASS: 31 source files | existing configuration |
| shellcheck on all eight tracked shell files | PASS | severity error |

The payload checker retains its non-failing warning: `review-cycle/SKILL.md` has only four bytes
of headroom below the 48,000-byte target. Neither that target nor the 50,000-byte cap was raised.

An earlier complete integration run exposed formal-verifier/historical-reader classification,
terminal-snapshot identity and old hand-written dispatch fixture incompatibilities; those were
corrected and covered by the final full run. An intervening run was interrupted after discovering
the standalone first-launch bootstrap issue, before it completed; its coverage was not reused.
The standalone fix preserves the existing path instead of inventing another mutable state store.

## Limits and activation boundary

The inner limit bounds extra orchestration passes in a formal cycle, not elapsed time, tokens,
planned wave count or local edit/test iterations. Standalone guides without a real Parent cycle
retain their existing launch path; this change adds no separate standalone budget store. On
exhaustion, launch refuses: formal verification follows only when its existing readiness conditions
hold; otherwise return BLOCKED with the missing prerequisite.
No new package or automatic budget increase is permitted. Existing full-gate/verification reuse
rules are unchanged.

Retained-data validation does not execute evidence. Its finite script recognizers may conservatively
send source-like retained text to integration; there is no blanket docs/JSON/TXT exemption.
Existing hand-written writer prompts must be regenerated; a valid prefix alone is insufficient.
Product runtime optimization of Asystent IV-02 remains outside this change.
