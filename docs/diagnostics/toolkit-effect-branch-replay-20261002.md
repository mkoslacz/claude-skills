# Durable reconstruction of an ordinary EFF branch

**Implemented and activated locally. Measured candidate:** `b6e6af62d536e4f39cb8305595277ce6957298db`; production source is unchanged from independently reviewed `ae307dd23c0196d01ba8ac0cf471ac4766c7b452`. Baseline `193791946ad18ddfb796358ad884f04ab3d13856`.

## Scope and reproduced defect

Mateusz authorized the additional toolkit repair through the Asystent acceptance conversation after its seven original closing outcomes had completed. The consumer was read-only at `4a7833796e54f72d36bab49037d8eb5429a4d4df`. Its retained public replay at `25eba36dcbc662f7072863fe0e9dbbbdc35cf2f6` had already succeeded: all seven roots consumed, one EFF pending, cost 1/2. The earlier O4 reader problem was not reopened as a current defect.

Before production edits, a real committed synthetic repository reproduced the new failure through the public CLI: the seven-root/16-ref history replayed successfully, while admitting a genuine EFF guide failed because its outcome filename contained `-verify-report-`. The public terminal route independently hit the same reader error. Exact commands and original outputs are retained in `public-regression-before.txt` and `terminal-regression-before.txt`.

## Resulting behavior

The committed reader derives roles from visible artifact content and provenance, replays the original implementation/verification and closing outcomes, admits the exact queued effect guide with `EffectReplanEvidence`, then replays its ordinary implementation, independent verification and fresh effect outcome. Public resume, observation validation, implementation preflight and protected terminal reconstruction share this path. There is no new lifecycle store, success bootstrap or private phase mutation.

Each retained observation is bound to its original committed row and snapshot. Authenticated O1 correction and exclusion of metadata-only O2 remain effective; genuine later raw O4 remains in the history at corrected logical iteration 3. Raw observation deltas and actual transition deltas are separately checked across an EFF emission. No artificial observation is needed to erase an effect or reset STALL. A real closure during the next verification explains the changed runtime set.

Guide admission leaves cost at 1/2. The genuine implementation admission advances it once to 2/2. Repeated reconstruction is read-only and idempotent; attempt 3 refuses. Earlier EFF accounting remains cost 1 with its subject, prior-cycle count and all seven provenance rows, even when the current package has spent two attempts.

The reader rejects missing or repeated outcomes, stale guide selection, source/card/package mismatches, same-source forks (including guides without a timestamp in their name), missing implementation, chronology violations, reused independent owners, altered provenance and forged attempt context. A completed effect chain reaches the ordinary outcome phase; protected terminal ownership, captured sources and independent Goal assessment still determine SUCCESS. Pending/unavailable effects and the genuine no-progress STALL remain non-success states.

## Validation and delivery

The first immutable candidate was `70b80d7e59dcda66f08af10eca08dd372e788b22`. A fresh Astra/ultra reader ran all 23 author regressions successfully, then reproduced two false passes in its own public CLI probes: an additional unsuperseded effect implementation and a parallel independently admitted effect verification were silently omitted. Its original verdict is FAIL, retained in `independent/validation-70b80d7e.md`. These were reconstruction-eligibility defects; the probes did not issue a consumer terminal.

The corrected commit inventories all committed reports belonging to each EFF guide, requires every verification to belong to the selected chain, and reconciles implementation reports through the existing proven same-attempt supersession relation. Two exact refusal regressions and one legitimate-supersession control passed. Report roles are content based, including the parallel verification with a plain filename.

The first full gate was deliberately stopped before source edits once those defects were confirmed. Its owned wrapper exited 143 after SIGTERM, no runner/coverage children remained, and the host lock was released. Partial original logs and `full-gate/abort.json` remain; this is an interrupted run without a gate verdict. The full published block is repeated on the corrected immutable source.

The fresh reader issued **PASS for the corrected commit** after five public CLI controls against unchanged retained fixture histories and four targeted tests, including public terminal success and same-attempt supersession (256.152 seconds for those four tests). Its report is `independent/validation-ae307dd2.md`, SHA256 `4b22ace492d082673f4ec94b517d1890677011d14af87da9f8a9a3af65fb4328`. It authored no production source or repository tests. This is a scoped code/behavior review, not consumer acceptance or a lifecycle terminal verdict.

The first completed full block on `ae307dd2` ran **4,584 tests across 91 modules**, with two failed modules: the older terminal success fixture overwrote committed O(0)/O(1) and retained no observation snapshots, and all four protocol-error subcases timed out during fixture initialization because their 200 ms global deadline included process startup. The new EFF modules passed all 26 tests. Stages 2–12, including all five coverage floors, passed. Exact streams remain under `final-full-gate/`; this full run is FAIL and is not relabeled after targeted repairs.

The legacy terminal fixture requires a genuine committed clean history. The runtime test separates a normal 5-second initialization allowance from its unchanged 200 ms stalled-request deadline; production transport deadlines are unchanged. The original runtime selector passed once in isolation, supporting the startup-contention diagnosis; the corrected whole module passed 14/14. These corrections are test-only.

The authentic terminal fixture and two historical tampering controls passed 3/3. A second fresh independent reader inspected both test-only repairs and ran the original runtime/terminal failing selectors plus two historical tampering controls: **4/4 PASS in 34.514 seconds**. Its additive report is `fixture-independent/validation-test-fixtures.md` (SHA256 `760fb0d04388556d8773e8eb22f9dd25559637381f40b32e94e042c2172f5ee5`). The reviewed diff hash `b1acc6791318c05c3565af447a70d5cee7a617f07cf5b5007a2ee7916d7ea4ca` exactly equals the committed `ae307dd2..b6e6af62` diff; `fixture-independent/commit-binding.json` retains this check. The corrected terminal fixture now asserts its real cost 1/2; the unchanged EFF terminal regression retains successful completion at the exhausted 2/2 bound.

The final published block on clean committed `b6e6af62d536e4f39cb8305595277ce6957298db` passed **all 12 stages**. The runner completed **4,584 tests across 91 modules, zero failed**, in 1,512.3 seconds; total recorded stage wall time was 1,546.796 seconds. The required guard, skill payload budget, Ruff format/check, mypy and shellcheck all exited 0. Mypy checked 42 source files; Ruff format checked 281 files. This is the permanent local release gate, not a GitHub Actions result.

| Coverage scope | Measured | Required |
|---|---:|---:|
| `references/finding_guard.py` | 93% | 91% |
| `tools/*` | 87% | 83% |
| `references/scratch_workspace.py` | 87% | 83% |
| `references/review-cycle-phase-contract.py` | 88% | 85% |
| `references/learning_report_guard.py` | 98% | 95% |

Exact commands, interpreter/dependencies, eight changed-file hashes, streams and exits are under `committed-final-full-gate/`. All twelve log hashes were independently compared with `results.json`; its SHA256 is `fe93a79cbf981a88821e0757f73b858954694bd557476b5c9d1c3ba12fd74709`. The combined coverage dataset is retained as `coverage.data`.

The primary checkout was fast-forwarded from `19379194` to the measured commit. `./install.sh` exited 0; all **60 Claude/Codex skill links and their shared-reference links** resolve to the primary checkout. All four pre-existing untracked files retain their original SHA256. `activation.json`, `activation-fast-forward.log` and `install.log` retain these checks. The delivery reports are committed afterwards without changing any measured source/test bytes; the exact final active commit is recorded in the external `delivery-manifest.json`.

Author controls: the new public reader module passed 15 tests; its final immutable-row/snapshot assertion passed separately. The terminal module's six unchanged cases passed together, with final positive/capture and exact STALL controls passing in a focused two-test run. Compatibility controls initially passed 50/51; the sole failure concerned refusal wording, which was restored and passed its targeted rerun. Ruff and mypy passed before the full gate. These author controls do not substitute for the final gate or independent review.

## Supported continuation and consumer prerequisites

Use the actual committed EFF guide as `--guide`. Before its first implementation, `--verification` names the original branch's closing verification; after its own verification exists, it names that exact current head. Retain the seven original `--outcome` arguments in their queue order and append each fresh effect outcome in execution order. Preserve the existing cumulative `--outcome-accounting` input. Pass the same outcome/accounting inputs to public `observe` and `repair-preflight`; dispatch revalidates the retained attempt context. The input schema and examples are owned by `references/continuous-mode.md`.

This repair supports the authorized single queued branch and tested ancestry linked through its successive closing heads. A later sibling whose source jumps back past an already completed sibling was not validated; no support is claimed for that history. This is not a claim that every possible multi-branch historical layout has been reconstructed.

Consumer adoption remains with the Asystent orchestrator. No consumer test, sweep, check.sh, resume, terminal, source edit, report amendment, new attempt, pin or cycle update was performed. No push, tag, version bump or deployment is included.

Before ordinary EFF implementation, substantiate real still-missing work; prior toolkit adoption or published permission is not a new implementation or closure decision. Preserve the original OP-02 observable, all sweep arms, assertions, seeds and 900-second probe limit. The native newer permission authorizes one further original sweep if needed. Ordinary verifier acceptance and the later fresh outcome are two distinct readings; resolve that two-read cost before consuming either if both remain required. The old root6 permission remains consumed, its unavailable result remains unchanged, and no previous verification value can stand in for the fresh outcome.

## Evidence location

`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/toolkit-effect-branch-replay-20261002-1737`

The full gate retains exact commands, source hashes, original streams and exit statuses. The isolated independent review is retained separately under `independent/`.
