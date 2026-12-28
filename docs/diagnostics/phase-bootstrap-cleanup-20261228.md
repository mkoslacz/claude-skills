# Phase bootstrap cleanup evidence

The comparison starts at `b9c4dccf`. The package commands keep their replies,
including the budget stop with its full snapshot and next command. The code
loses the ability to construct a transition snapshot in memory. No command
constructed one after the delivery phase machine was retired.

## Fields and callers

| Fields | Producer and consumer |
|---|---|
| Entry projection, ordered roots, work source, closure guide, current guide | `round_close._package_bootstrap` takes these from facts JSON. The constructor checks paths and root shape. Admission checks source/guide roles and binds the two guides to the Goal package. Replay canonicalizes current guide, roots and work source after proving carried cost. The bound reply prints all five. |
| Severity floor and round bound | The facts JSON supplies both. The shared constructor enforces a positive integer bound, admission binds the floor to the Goal package, and continuation checks carried cost against the active bound. Both appear in the bound reply. |
| Target open refs and global open set | The facts JSON supplies both. The constructor checks the refs and target inclusion. Continuation binds the target refs to the current findings. The bound reply prints both and repeats target open refs as its target subset. |
| Outcome pending and target subset | Bootstrap used ordered roots and target open refs a second time. The bound reply still prints both derived values. |
| Pending implementation attempt, latest implementation report, verification chain head, repair cards, invocation interface cards | No bootstrap caller populated them. The old normalizer and bound snapshot read their defaults. The fold reads actual reports and repair scope. |
| Effect source, current effect source, effect queue | Bootstrap explicitly set effect source to `None` and left the others empty. The old normalizer and bound snapshot read those defaults. The fold reads actual effect branches. |
| Global left, entered, outside entered, entering-ref accounting | No caller populated them in phase pointers. The old normalizer and bound snapshot read their defaults. The standalone O(0) observation checks still use `validate_observation_targets`. |
| Delivery round | Bootstrap fixed it at zero. Replay proved carried cost separately. Only the bound snapshot overwrote it. The reply now prints the bound directly. |
| Continuation package identity, resume scope and cost evidence | Replay constructed the package identity from its current facts, duplicated the resume scope inside the cost object and copied each object through a normalizer. The validator reads the same facts, coerced paths and proved ledger fields directly. |
| Admission, blocked handover and handover route | Replay only read four admission fields or rendered the one budget stop. Identity preflight only needed the checks. The budget route still uses the original command and the global-gate route stays in the fold-backed resume path. |

## Removed refusals

Line numbers refer to `references/review-cycle-phase-contract.py` at
`b9c4dccf`. Entries for a validator called with a retired field also cite its
call site. The last column gives the reason the old refusal could not occur
through a command or identifies the earlier check that already refuses it.
The AST comparison identifies 74 removed explicit raises.

| Old line | Check | Call path |
|---|---|---|
| 111 | Verification path contains the required report marker | Only pending-attempt feedback and the old verification head passed a marker. Bootstrap set neither. |
| 179 | Recurrence subject is text | Only entering-ref accounting called this subject normalizer. Bootstrap had no rows. |
| 182 | Recurrence subject is nonempty | Only entering-ref accounting called this subject normalizer. Bootstrap had no rows. |
| 285 | Package context has the exact object type | The CLI constructs that object immediately before validation. |
| 289 | BC inventory is still a tuple on the copied object | The CLI immediately wraps the input inventory in a tuple. Its contents still undergo the original checks. |
| 313 | Effect branch origin is an exact Markdown path | Bootstrap created no effect batch. |
| 314 | Effect source is an exact Markdown path | Bootstrap created no effect batch. |
| 316 | Effect batch contains an EFF ref | Bootstrap created no effect batch. |
| 318 | Effect ref has an exact EFF identity | Bootstrap created no effect batch. |
| 320 | Effect ref belongs to the producing outcome | Bootstrap created no effect batch. |
| 333 | Entering ref has an exact identity | Bootstrap created no accounting row. |
| 343 | Prior cycle cost is nonnegative | Bootstrap created no accounting row. |
| 345 | Current cycle cost is positive | Bootstrap created no accounting row. |
| 359 | Entering-ref accounting is a tuple | Bootstrap always used the empty tuple. |
| 363 | Every accounting row has the exact row type | Bootstrap created no accounting row. |
| 539 | Attempt guide is an exact Markdown path | Admission used the current guide the constructor had checked. |
| 541 | Admitted round is a positive integer | The CLI derived the next round from zero or positive proved cost. |
| 543 | Admitted round bound is positive | The constructor already checked this public input. |
| 547 | Admitted round fits the bound | Carried cost beyond the bound is refused. Cost equal to it returns the budget stop. |
| 555 | Admitted card selection has the exact shape and is nonempty | Admission checked and normalized the same selection immediately before constructing the result. |
| 562 | Attempt feedback has the exact verification path | Bootstrap admission always supplied `None`. |
| 614 | Effect source is an exact Markdown path | Bootstrap supplied `None`. |
| 616 | Effect source differs from the entry projection | Bootstrap supplied `None` as the effect source. |
| 624 | Pending attempt belongs to the current guide | Bootstrap never supplied a pending attempt. |
| 628 | Pending attempt belongs to the current round | Bootstrap never supplied a pending attempt. |
| 632 | Pending attempt uses the current bound | Bootstrap never supplied a pending attempt. |
| 636 | Pending attempt binds the verification head | Bootstrap never supplied a pending attempt. |
| 640 | Latest implementation report has an exact path | Bootstrap never supplied that report. |
| 645 | Verification head has an exact path | Bootstrap never supplied that head. |
| 657 | Verification head requires one spent round | Bootstrap never supplied that head. |
| 661 | Pending outcome has an exact source path | Bootstrap copied the already checked root paths. |
| 668 | Pending outcomes are an ordered suffix of roots | Bootstrap supplied all roots in order. |
| 671 | Effect queue has unique branch origins | Bootstrap had an empty queue. |
| 673 | Current effect source has an exact path | Bootstrap never supplied a current effect source. |
| 677 | Current effect source requires an active effect source | Bootstrap never supplied a current effect source. |
| 684 | Current effect source equals active effect source | Bootstrap never supplied a current effect source. |
| 688 | Repair and invocation-interface cards have exact IMPL refs | Bootstrap supplied neither collection. |
| 697 | Left, entered and outside-entered refs have exact identities | Bootstrap supplied empty sets. Validation still covers global open and target refs. |
| 699 | Outside-cycle refs are globally entering | Bootstrap supplied no entering or outside-cycle refs. |
| 701 | Outside-cycle refs cannot be in the target subset | Bootstrap supplied no outside-cycle refs. |
| 703 | Target open refs equal the target subset | Bootstrap filled both from the same facts field. |
| 712 | Pointer severity floor has the exact enum type | The CLI already converts the facts value with the same enum. |
| 722 | Entering-ref accounting uses unique refs | Bootstrap created no accounting row. |
| 724 | Every entering ref in scope has an accounting row | Bootstrap supplied no entering refs. |
| 732 | Pointer delivery round is within zero and the bound | Bootstrap used zero. The bound snapshot used the bound itself. |
| 813 | Copied continuation Goal path is exact | The same raw path already passed package-context construction. |
| 814 | Copied continuation Goal digest is exact | The same raw digest already passed package-context construction. |
| 815 | Copied continuation first guide is exact | The same raw path already passed package-context construction. |
| 816 | Copied continuation parent is exact | The same raw value already passed package-context construction. |
| 818 | Continuation floor has the exact enum type | Replay used the enum the CLI already constructed. |
| 825 | Continuation start profile is accepted | The same raw profile already passed package-context construction. |
| 831 | Continuation BC inventory is a tuple of strings | Replay used the inventory already checked by the package-context constructor. |
| 838 | Continuation BC inventory is complete and canonical | Replay used the inventory already checked by the package-context constructor. |
| 849 | Continuation identity has the exact object type | Replay had just constructed it. |
| 853 | Copied continuation BC inventory is still a tuple | Replay constructed it from the checked tuple. |
| 890 | Scope guide is an exact path | Replay validates the canonical path when replacing the bootstrap pointers. |
| 892 | Scope roots are a nonempty ordered tuple | Replay constructs a tuple and the pointer constructor checks nonemptiness. |
| 896 | Every scope root is an exact path | The pointer constructor validates the same canonical roots. |
| 900 | Scope roots have no duplicates | The pointer constructor validates the same canonical roots. |
| 904 | Continuation bound is positive | The pointer constructor validates the same integer. |
| 941 | Copied scope has the exact object type | Replay had just constructed it. |
| 993 | Copied cost evidence has the exact object type | Replay had just constructed it. |
| 1034 | Normalized pointer bundle has the exact object type | Replay and preflight create the bundle in the shared constructor. |
| 1063 | Pointer path is a string | Each reachable path already passed the constructor before the normalizer could run. |
| 1079 | Pointer path collection is a tuple | The caller supplied ordered tuples. |
| 1088 | Pointer ref set is a frozenset | The caller supplied frozensets. |
| 1092 | Pointer ref set contains exact strings | The reachable sets already passed construction after canonicalizing the facts refs. |
| 1108 | Pending attempt has the exact object type | Bootstrap supplied no pending attempt. |
| 1141 | Effect queue is a tuple | Bootstrap used the empty tuple. |
| 1145 | Effect queue contains exact batch objects | Bootstrap supplied no effect batches. |
| 1149 | Effect batch refs are a tuple | Bootstrap supplied no effect batches. |
| 1153 | Effect batch refs are exact strings | Bootstrap supplied no effect batches. |
| 1184 | Normalized severity floor has the exact enum type | The CLI already constructs the enum. |
| 1186 | Normalized delivery round is an integer | Bootstrap used zero. |
| 1188 | Normalized round bound is an integer | The constructor already validated that field. |
| 1232 | Blocked handover has nonempty triggering evidence | Replay supplies fixed budget text with the proved numbers. |
| 1234 | Blocked handover has one nonempty next action | Replay supplies the fixed budget action. |
| 1236 | Cycle target proof is a frozenset | Admission already created an exact set. |
| 1240 | Unresolved handover refs belong to the cycle targets | The earlier carried-cost check requires the two sets to be equal. |
| 1333 | New chain starts with all ordered roots pending | Bootstrap supplied all roots in order. |
| 1337 | New chain starts before an effect branch is dequeued | Bootstrap always used `None`. |
| 1341 | New chain starts with no effect source or queue | Bootstrap used empty effect fields. |
| 1343 | New chain starts at delivery round zero | Bootstrap always used zero. |
| 1396 | Copied cost scope equals the caller-derived scope | Replay put the same current scope into both arguments. |
| 1400–1413 | Copied Goal path, digest, first guide, parent, profile and BC inventory match the package | Replay copied both sides from the same facts. The comparison of independently supplied entry guide and floor still uses the original refusal. |
| 1415 | Cost bootstrap starts at delivery round zero | Bootstrap always used zero. |
| 1424 | Cost bootstrap cannot import a live implementation or verification verdict | Bootstrap supplied none of those fields. |
| 1432 | Cost bootstrap cannot import an effect branch | Bootstrap supplied no effect fields. |
| 1436 | Cost bootstrap keeps every root outcome pending | Bootstrap supplied all roots in order. |
| 1445 | Cost bootstrap uses fresh O(0) without deltas and accounting | Bootstrap supplied empty deltas and accounting. |
| 1449 | Bootstrap guide equals the resume-scope guide | Replay populated both from the same canonical current guide. |
| 1453 | Bootstrap roots equal resume-scope roots | Replay populated both from the same canonical root tuple. |
| 1461 | Bootstrap bound equals the scope bound | Replay populated both from the same facts value. |
| 1465 | Bootstrap floor equals the continuation package floor | Replay populated both from the same pointer floor. |
| 1476 | Committed fresh O(0) contains all current target findings | Construction already checks target refs against the open set and the cost check then requires those refs to equal the target findings. |

## Command comparison

Each cell counts identical refusals before and after the change on the same
fixture contents. The comparison includes exit status, stdout and stderr. It
replaces fixture and toolkit directory names with common markers and fixes
Git author and committer dates. Both processes use `PYTHONHASHSEED=0`
because the existing package reader reports the first offending Markdown
file from a set. The identity-only `package-preflight --facts` and full
`package-preflight --root --facts --ledger --stages` are measured separately.

| Diagnostic (before and after) | Identity preflight | Full preflight | Replay | Ledger init |
|---|---:|---:|---:|---:|
| package: no executable next attempt: state: BLOCKED | — | 1 | — | — |
| committed ledger spent rounds exceed the active round bound | — | 1 | 1 | — |
| replay/ledger: committed ledger path has staged or working-tree changes | — | 1 | 1 | — |
| committed ledger bootstrap closure guide must equal the package first guide | — | 1 | 1 | — |
| committed ledger terminal context must equal the current package and guide | — | 2 | 2 | — |
| package: Goal digest differs from its current bytes | — | 1 | 1 | — |
| committed ledger bootstrap target refs must equal the current target findings | — | 1 | 1 | — |
| entry projection must not contain discovery syntax | 1 | 1 | 1 | 1 |
| a combined entry projection is not a root source | 1 | 1 | 1 | 1 |
| root_sources must contain at least one report | 1 | 1 | 1 | 1 |
| root_sources must be ordered and duplicate-free | 1 | 1 | 1 | 1 |
| root source must use one canonical repository-relative Markdown path | 1 | 1 | 1 | 1 |
| work source must be a repository-relative Markdown path | 1 | 1 | 1 | 1 |
| one artifact path cannot hold both source and guide roles: docs/impl-guides/first-guide.md | 1 | 1 | 1 | — |
| ledger-init: Parent cycle `none — standalone goal` is a standalone Goal; it keeps no cycle ledger and launches through the standalone mutable execution record (references/execution-cost-controls.md) | — | — | — | 11 |
| terminal package first guide must equal the machine closure guide | 1 | 1 | 1 | — |
| closure guide must be one exact Markdown path | 1 | 1 | 1 | 1 |
| current guide must be a repository-relative Markdown path | 1 | — | — | 1 |
| replay/stages: the stage table's newest guide is docs/impl-guides/first-guide.md, the facts replay /bad.md | — | 1 | 1 | — |
| delivery round bound must be a positive int | 2 | 2 | 2 | 2 |
| 'high' is not a valid SeverityFloor | 1 | 1 | 1 | 1 |
| terminal package severity floor must equal the machine severity floor | 2 | 1 | 1 | — |
| package: Goal tuple differs in docs/impl-guides/first-guide.md | — | 1 | 1 | — |
| target subset must be contained in global O(n) | 1 | 1 | 1 | 1 |
| 'docs/audits/source.md#OP-01 x' is not one exact Markdown identity | 1 | 1 | 1 | 1 |
| terminal package Goal doc must be derived from the exact first guide | 1 | 1 | 1 | 1 |
| terminal package Goal digest must be one exact lowercase SHA-256 digest | 1 | 1 | 1 | 1 |
| terminal package first guide must be a repository-relative Markdown path | 1 | 1 | 1 | 1 |
| terminal package entry guide must equal the machine entry guide | 1 | 1 | 1 | — |
| terminal package entry guide must use one canonical repository-relative Markdown path | 1 | 1 | 1 | 1 |
| terminal package parent cycle must be a repository-relative Markdown path | 1 | 1 | 1 | 1 |
| terminal package start profile must be default or promoted | 1 | 1 | 1 | 1 |
| terminal package BC inventory must be complete canonical BC-1..BC-n | 2 | 2 | 2 | 2 |
| terminal package BC inventory must contain exact string identities | 1 | 1 | 1 | 1 |
| package admission target cards must not be empty | 1 | — | — | — |
| package: target cards differ from current guide: only in facts [], only in guide ['docs/impl-guides/first-guide.md#IMPL-1'] | — | 1 | 1 | — |
| 'docs/impl-guides/first-guide.md#OP-01' must name a IMPL- identity | 1 | — | — | — |
| package: target cards differ from current guide: only in facts ['docs/impl-guides/first-guide.md#OP-01'], only in guide ['docs/impl-guides/first-guide.md#IMPL-1'] | — | 1 | 1 | — |
| package admission target findings must not be empty | 1 | — | — | — |
| package: target findings differ from final card Source refs: only in facts [], only in cards ['docs/audits/source.md#OP-01'] | — | 1 | 1 | — |
| 'docs/audits/source.md#WRONG-01' is not one exact Markdown identity | 1 | — | — | — |
| package: target findings differ from final card Source refs: only in facts ['docs/audits/source.md#WRONG-01'], only in cards ['docs/audits/source.md#OP-01'] | — | 1 | 1 | — |
| begin_implementation_attempt attempted cards must not be empty | 1 | 1 | 1 | — |
| implementation attempt must equal the repair selection; expected ['docs/impl-guides/first-guide.md#IMPL-1'], got ['docs/impl-guides/first-guide.md#IMPL-2'] | 1 | 1 | 1 | — |
| **Total** | 33 | 41 | 40 | 33 |

All 154 replies matched. The seven exit-zero replies include the bootstrap
admissions, continuation with carried cost and the budget-stop JSON from
`replay`. At the bound, full preflight returns the same stop text followed
by the same budget-amendment command.

## Verification

The public package tests use the fixtures in `tests/test_round_close.py`.
The comparison additionally mutates the facts and committed ledgers of those
fixtures. The combined replay files are `tools/round_close.py`,
`references/review-cycle-phase-contract.py` and `tools/cycle_fold.py`.

| Scope | AST statements before → after | Bytes before → after |
|---|---:|---:|
| Phase contract | 691 → 297 | 61,941 → 24,979 |
| Replay files | 5,497 → 5,090 | 501,175 → 461,973 |
| `tools/*.py` and `references/*.py` | 44,525 → 44,118 | 4,003,443 → 3,964,241 |

With the initial target inclusion check disabled, the new test fails through
all four bootstrap invocations. With the source/guide collision check disabled,
the identity preflight test fails. Both mutations were loaded in memory for
the public command tests.

Coverage uses the normal CLI, ledger and report paths. The two local probes
drive the package commands and read a historical supplement through
`attempt_measurement_corrections` with the existing historical report fixture.

```bash
COVERAGE_FILE=/tmp/plumbrule-7d.V2kFVox4/coverage-public
export COVERAGE_FILE
tools/plumbrule-env python3 -m coverage run --branch -m unittest \
  tests.test_round_close.RoundCloseReplayTests \
  tests.test_round_close.LedgerInitTests \
  tests.test_round_close.RoundCloseObserveTests \
  tests.test_round_close.NewLayoutPackageRefFormTests \
  tests.test_measurement_corrections tests.test_reader_repair_evidence \
  tests.test_observation_targets
PYTHONHASHSEED=0 tools/plumbrule-env python3 -m coverage run --branch --append \
  /tmp/plumbrule-7d.V2kFVox4/package_matrix.py
tools/plumbrule-env python3 -m coverage run --branch --append \
  /tmp/plumbrule-7d.V2kFVox4/historical_report_read.py
tools/plumbrule-env python3 -m coverage report \
  --include='references/review-cycle-phase-contract.py' --fail-under=85
```

108 tests and both local probes passed. The phase module reported 87%
coverage. The full suite was outside this step's test scope.
