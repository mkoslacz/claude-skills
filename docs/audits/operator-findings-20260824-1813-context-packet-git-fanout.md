# Operator findings — one git process per fact in the context-packet builder

**Toolkit version:** 10.0.0
**Generated:** 2026-08-24 18:13:31 +0200
**Source:** Operator decision of 2026-08-24 accepting option C of a walkthrough: repair the git
process fan-out in `tools/context_packet.py` only, and leave `references/finding_guard.py`
untouched. The accepted item had no finding to carry it — the source report
`docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md` contains no OP for it
and is immutable — so this report supplies one.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills`
**Base:** `745a80a`
**Route:** `direct-change` — the defect is in one file in this repository and every governing figure
is a current-tree measurement.

## Delivery boundary

This report is the only write. No tool, skill, reference, test, fixture or guide was changed. No
`/impl-guide`, `/start-impl`, delivery, install, merge, push, reset, stash or clean was run. The
timing and counting runs executed tests and read-only git, which mutate nothing.

## Brief coverage

| Brief ID | Operator requirement | Evidence | Findings |
|---|---|---|---|
| B-01 | Repair the git process fan-out in `tools/context_packet.py`, so that facts one git process can return are not fetched with several. | E-01, E-02, E-03, E-04 | OP-01 |
| B-02 | Leave `references/finding_guard.py` out of scope: the lifecycle guard is not to be changed for speed alone, now that the production saving there is measured at roughly 1.5 s per run. | E-05 | recorded as a scope boundary in `## Gate decisions`; no finding |

## Research evidence

| Evidence ID | Kind | Exact source | Reading / boundary | Status | Supports |
|---|---|---|---|---|---|
| E-01 | operator | conversation, 2026-08-24 | The operator was shown three options after a measurement correction and chose C: repair `tools/context_packet.py`, do not touch the lifecycle guard for speed. | observed | B-01, B-02 |
| E-02 | local | `tools/context_packet.py:185-195` (`_validate_repository_and_commit`) | Validating one commit spawns four git processes in sequence: `rev-parse --show-toplevel`, `cat-file -e <commit>^{commit}`, `rev-parse <commit>^{commit}`, and `rev-parse HEAD`. The `cat-file -e` existence probe is redundant with the `rev-parse ^{commit}` on the following line, which fails on a bad commit by itself, and a single `git rev-parse` accepts all three revisions in one invocation. | observed | B-01, OP-01 |
| E-03 | measured | argv-logging `git` shim on `PATH` over `python3 -m unittest tests.test_context_packet`, quiet machine, real git binary | 2,950 git processes for 56 tests; the module runs 71.77 s wall (`Ran 56 tests`, `OK`), of which git launches at the measured 13.8 ms per call account for roughly 40.7 s. With the same module under Apple's shim the profile recorded about 150 s. | observed | B-01, OP-01 |
| E-04 | derived | E-02, E-03 and the measured per-call costs | Consolidating the four-process commit validation to one and the two-process blob read to one removes roughly three quarters of those launches, about 2,200 processes, worth about 30 s of the module's 71.77 s at 13.8 ms per launch. The module would land near 41 s. | hypothesis | OP-01 |
| E-05 | measured | argv-logging shim over `python3 references/finding_guard.py check --root .` at three bases | The guard spawns 54 git processes against `HEAD`, 58 against `HEAD~5` and 71 against `HEAD~20`, so its per-run production saving from the same repair is roughly 1.5 s. This is the figure that moved the operator from "both files" to "this file only", and it is recorded here so the boundary is not re-litigated from memory. | observed | B-02 |
| E-06 | local | `references/worker-execution-protocol.md:14`; `start-impl/SKILL.md:174`; five further skill citations | `tools/context_packet.py` is on the default route: its `full-prefix` mode is mandated in seven places. The fan-out repaired here sits in the packet-building path, which is a candidate route today, so the immediate beneficiary is the test suite rather than a production gate — and the suite is what CI runs. | observed | OP-01 |

## Conflicts

| Conflict ID | Evidence in conflict | Material consequence | Resolution or required decision | Status |
|---|---|---|---|---|
| C-01 | The figure presented at decision time (about 145 s per gate run) versus E-05 (about 1.5 s per guard run) | Accepting the repair for a production-speed reason it does not deliver would be a decision taken on a false premise. | The corrected figures were put to the operator before this report was written, and option C was chosen on them. The honest justification is a test-suite saving of roughly 30 s that reaches CI, not a per-gate production saving. | resolved |

## Assumptions

| Assumption ID | Hypothesis | Origin | Validation | Material? | Status |
|---|---|---|---|---|---|
| A-01 | Consolidating the launches changes no observable behaviour, because each merged call returns the same facts and fails on the same inputs. | E-02 | Every existing assertion in `tests/test_context_packet.py` must pass byte-identically after the change; the card measures the module's git process count and wall clock before and after. | yes | gated |
| A-02 | Part of the saving survives the wave-2 deletions. The shadow test modules that also exercised these paths are being removed, but `tests/test_context_packet.py` stays because `tools/context_packet.py` is on the default route. | E-06 | Re-measure the module after the deletions land, before claiming the saving. | no | non-material |

## Gate decisions

| Gate | Evidence | Decision | Status |
|---|---|---|---|
| G-TARGET | E-01, E-02 | Exact repository, exact file, exact function named. | cleared |
| G-ACCEPTANCE | E-03, E-04 | The outcome is a counted quantity — git processes for a fixed module run — plus that module's wall clock. | cleared |
| G-REFERENCE | E-02, E-06 | The file and its consumers were read at this base. | cleared |
| G-INJECTION | E-01–E-06 | No unauthored content addressed the agent with an instruction. | not-triggered |
| G-CONFLICT | C-01 | The measurement correction was surfaced before the decision was recorded, and the decision was taken on the corrected figures. | cleared |
| G-EVIDENCE | E-02–E-06 | Every figure is a measurement of the current tree; `E-04` is labelled a derivation and its validation is carded. | cleared |
| G-WEB | E-01–E-06 | Web: skip — one local file. | not-triggered |
| G-DECISION | E-01, E-05 | The operator selected option C on corrected figures; `references/finding_guard.py` is out of scope by that decision. | cleared |

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | 💡 low | `tools/context_packet.py` — git process fan-out | **The context-packet builder asks git for one fact per process where one process returns several, and the cost is launches rather than work.** `_validate_repository_and_commit` (`tools/context_packet.py:185-195`) spawns four processes to validate a single commit — `rev-parse --show-toplevel`, `cat-file -e <commit>^{commit}`, `rev-parse <commit>^{commit}`, `rev-parse HEAD` — where one `git rev-parse` accepts all three revisions and fails on a bad commit by itself, making the `cat-file -e` probe redundant with the line that follows it. The blob read spawns two where one suffices. Measured on a quiet machine with the real git binary: `tests/test_context_packet.py` issues **2,950 git processes** for 56 tests and runs **71.77 s**, of which roughly 40.7 s is launch cost at 13.8 ms per process. Consolidating removes about three quarters of the launches, worth roughly 30 s. Replace the four-call validation with one `git rev-parse` naming all three revisions, drop the redundant existence probes, and read blobs through a single `git cat-file --batch` for a batch rather than one `git show` per path — the batch idiom already exists in this repository at `tests/test_report_content_contract.py:594` and can be reused rather than invented. Every existing assertion must pass byte-identically; the card records the module's process count and wall clock before and after. This is a test-suite saving that reaches CI because CI runs the suite, not a per-gate production saving: the same repair in `references/finding_guard.py` would be worth about 1.5 s per run, which is why the operator scoped it out. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260824-1813-context-packet-git-fanout.md#OP-01` | Number of git processes spawned by one run of `tests/test_context_packet.py`, and that run's wall clock, on a quiet machine with a non-shim git first on `PATH`. | Create a directory holding only an executable `git` that appends one line to a log and then `exec`s the binary that `xcrun --find git` reports; put that directory first on `PATH`; run `/usr/bin/time -p python3 -m unittest tests.test_context_packet`; report the log's line count and the reported `real` seconds. | 2,950 git processes; 71.77 s real; `Ran 56 tests`, `OK` |

## Execution preview

| Finding | What changes | How success is checked | Evidence / assumption | Out of scope |
|---|---|---|---|---|
| OP-01 | `tools/context_packet.py`: one `git rev-parse` for the three revisions, the redundant `cat-file -e` probes removed, and one batched blob read in place of per-path `git show`. | The observable's process count and wall clock both fall materially, every assertion in `tests/test_context_packet.py` passes unchanged, and a new contract assertion pins the consolidated call shape so the fan-out cannot silently return. | E-02, E-03, E-04, A-01 | `references/finding_guard.py`, excluded by the operator's decision on the corrected 1.5 s figure; changing what any call validates or which failures it refuses; batching across a boundary where a per-call refusal is the contract. |

## Handoff

- Source: `operator decision of 2026-08-24 selecting option C, with the measurements in ## Research evidence`
- Scope: `OP-01`
- State: `reviewed`
- Evidence: `745a80a`; 2,950 git processes and 71.77 s for `tests/test_context_packet.py` on a quiet machine with the real git; 54, 58 and 71 processes for `finding_guard check` at three bases, the figures that scoped the guard out; per-call cost 36.0 ms through Apple's shim against 13.8 ms direct
- Next: `/impl-guide docs/audits/operator-findings-20260824-1813-context-packet-git-fanout.md low --runtime-profile promoted --goal`
