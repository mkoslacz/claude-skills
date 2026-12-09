"""The declared-class gate-scope mechanism, shared by every gate reader module.

`tools/lifecycle_gate_dispatch.py` launches seven reader modules for one staged
artifact. A reader whose whole module runs for a one-file subject is a gate that
looks alive and checks nothing proportionate: `OP-01`
(`docs/audits/operator-findings-20260904-0800-gate-readers-run-whole.md`) measured
six of the seven running 745 tests whole on the staged path.

`tests/test_report_content_contract.py` is the reference implementation this module
is reconciled against — it carried the whole mechanism inline, and it is deliberately
**not** migrated onto this module here. Six sibling readers carried none of it, and
copying ~140 lines of fail-closed parser into each of the six is six places for one
copy to quietly stop refusing. So the vocabulary and the seams live here once, and
`tests/test_gate_scope.py` plus the dispatcher's own selector-vocabulary test assert
that this module, the dispatcher's literals and the reference reader's names are one
vocabulary rather than three.

**This module's name deliberately does not start with `test`.** `unittest discover`'s
default pattern is `test*.py` and `tools/concurrent_test_run.py` reuses exactly that
pattern (`DISCOVER_PATTERN`), demanding one coverage shard per collected module. A
helper named `test_gate_scope_support.py` would be collected, produce no shard, and be
refused by name as a lost worker.

### The three declared classes

- **`staged-artifact`** — the test's subject is one artifact's own text, so it can
  speak about a file that was just staged.
- **`corpus-sweep`** — the test's subject is a document *class* of live tracked
  paths. It runs in **both** gates over two subjects: the staged subject alone in the
  staged gate and, for a lifecycle document role, the newest committed document of
  that role in the whole-tree gate (`gate_document_subjects`; operator decisions
  D2-A and D3-A — the historical corpus is never swept). One check with a
  restrictable subject, never two checks — which is why `corpus-sweep` is a
  declarable class and not a selector a gate may ask for.
- **`whole-tree`** — the test's subject is the reader itself: synthetic fixtures,
  mutation controls, parser unit tests. Nothing it asserts changes because a file was
  staged, so it cannot speak about one. A test moves here only after a run over a
  *defective* subject of its role shows its outcome does not depend on the bound
  subject: skipping over clean subjects proves nothing, because a validator that
  passes vacuously on a foreign subject never skips.

**An undeclared test runs in BOTH gates, never neither.** That is what makes an
incomplete migration safe and a wrong one visible: a module's census, not a promise,
is what reports how far it got.

### The orthogonal assertion-subject axis

`assertion_subject(...)` declares whether a test's subject is exact text
(`prose-contract`) or toolkit behaviour (`behavioural`). A prose-presence assertion
cannot enforce behaviour: behavioural tests exercise the action instead. An
undeclared test reads as `behavioural`, so an incomplete migration cannot silently
turn an action rule into a text contract; a prospective reader can name the mismatch.

### The orthogonal architecture-level axis

`test_level(...)` declares a second, independent attribute — `unit`, `integration`
or `e2e` — for whether a test is a pure in-memory assertion, one that touches the
filesystem/network without forking this toolkit's own CLI, or one that forks a real
process (`docs/audits/tests-review-report-v1.md#CR-02`). It composes freely with
`gate_scope`: the two attributes never read each other. An undeclared test reads as
`integration`, never `unit`, so an incomplete migration understates nothing.
"""

from __future__ import annotations

import json
import os
import re
import sys
import unittest
from collections.abc import Callable, Iterable
from collections.abc import Set as AbstractSet
from pathlib import PurePosixPath
from types import MappingProxyType

STAGED_ARTIFACT_SCOPE = "staged-artifact"
# A test leaves the staged gate for `whole-tree` only after a run over a defective
# subject of its role shows its outcome does not depend on the bound subject; skip
# behaviour over clean subjects proves nothing, because a validator that passes
# vacuously on a foreign subject never skips.
WHOLE_TREE_SCOPE = "whole-tree"
CORPUS_SWEEP_SCOPE = "corpus-sweep"
GATE_SCOPES = frozenset({STAGED_ARTIFACT_SCOPE, WHOLE_TREE_SCOPE, CORPUS_SWEEP_SCOPE})
# The two gates that can ask for a selection. `corpus-sweep` is a declarable class,
# not a gate, so it is deliberately absent: a selector naming it is refused the same
# way any other unknown name is.
GATE_SELECTORS = frozenset({STAGED_ARTIFACT_SCOPE, WHOLE_TREE_SCOPE})
SCOPE_GATES = MappingProxyType(
    {
        STAGED_ARTIFACT_SCOPE: frozenset({STAGED_ARTIFACT_SCOPE}),
        WHOLE_TREE_SCOPE: frozenset({WHOLE_TREE_SCOPE}),
        CORPUS_SWEEP_SCOPE: GATE_SELECTORS,
    }
)
GATE_SCOPE_ATTRIBUTE = "lifecycle_gate_scopes"
GATE_SCOPE_ENVIRONMENT = "LIFECYCLE_GATE_SCOPE"
# The staged subject the running gate bound, as a JSON array of repository-relative
# paths. `tools/lifecycle_gate_dispatch.py` writes it from its own already-validated
# `--path` set — the one the planner refused foreign, untracked and unstaged work
# out of before any subprocess started. A malformed or unsafe value is refused here
# rather than obeyed, so an environment naming a path the dispatcher never validated
# cannot narrow a sweep; see `staged_subject_paths`.
STAGED_SUBJECT_ENVIRONMENT = "LIFECYCLE_GATE_STAGED_PATHS"


def gate_scope[Subject](*scopes: str) -> Callable[[Subject], Subject]:
    """Declare, on the test itself, which gate runs it.

    Membership is declared and never inferred from a test's body. The falsifying
    case is on record: a substring heuristic over bodies silently reclassified 17
    tests into the per-artifact class when a corpus derivation was renamed behind a
    memoised wrapper — the dangerous direction. A declaration a rename cannot move
    is the whole point.

    An unknown scope name is refused here, at import. A declaration naming *two*
    scopes is deliberately not refused here: it is a defect each module's own census
    test names, so the exactly-one-class rule stays falsifiable rather than being an
    import error nobody can exercise.
    """

    unknown = sorted(set(scopes) - GATE_SCOPES)
    if unknown:
        raise ValueError(
            f"unknown gate scope(s) {', '.join(unknown)}; "
            f"declare one of {sorted(GATE_SCOPES)}"
        )

    def declare(subject: Subject) -> Subject:
        setattr(subject, GATE_SCOPE_ATTRIBUTE, tuple(scopes))
        return subject

    return declare


def declared_gate_scopes(test: unittest.TestCase) -> tuple[str, ...]:
    """What this test declares: its own method's declaration, else its class's.

    `()` means the test declares nothing, which is a defect rather than a route.
    """

    method = getattr(type(test), test._testMethodName, None)
    declared = getattr(method, GATE_SCOPE_ATTRIBUTE, None)
    if declared is None:
        declared = getattr(type(test), GATE_SCOPE_ATTRIBUTE, None)
    return tuple(declared or ())


def gate_scopes_running(test: unittest.TestCase) -> frozenset[str]:
    """The gates that run this test. Undeclared runs in BOTH — never neither.

    A `corpus-sweep` declaration also resolves to both gates, and that is the whole
    difference between a class and a gate: the sweep is one check that runs in two
    gates over two subjects, not two checks.
    """

    declared = frozenset(declared_gate_scopes(test))
    if not declared:
        return GATE_SELECTORS
    return frozenset().union(*(SCOPE_GATES[scope] for scope in declared))


def flatten_suite(suite: unittest.TestSuite) -> list[unittest.TestCase]:
    """Every `TestCase` in a suite, depth first."""

    flattened: list[unittest.TestCase] = []
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            flattened.extend(flatten_suite(item))
        else:
            flattened.append(item)
    return flattened


def module_test_cases(module_name: str) -> list[unittest.TestCase]:
    """Every test `module_name` defines, bypassing its own `load_tests` selection.

    A module's census must count what the module *has*, not what the running gate
    selected, or the census reports the selection back to itself and can never see
    an undeclared test the selector already dropped.
    """

    loader = unittest.TestLoader()
    module = sys.modules[module_name]
    cases: list[unittest.TestCase] = []
    for value in vars(module).values():
        if (
            isinstance(value, type)
            and issubclass(value, unittest.TestCase)
            and value.__module__ == module_name
        ):
            cases.extend(flatten_suite(loader.loadTestsFromTestCase(value)))
    return cases


def gate_scope_load_tests() -> Callable[
    [unittest.TestLoader, unittest.TestSuite, str | None], unittest.TestSuite
]:
    """The `load_tests` a reader module installs in one line.

    A module opts in with `load_tests = gate_scope_load_tests()` and nothing else;
    the selection itself lives here once. With the selector unset the standard suite
    is returned untouched, so `tools/concurrent_test_run.py` — which sets nothing —
    keeps running every module whole and no check leaves the tree.
    """

    def load_tests(
        loader: unittest.TestLoader,
        standard_tests: unittest.TestSuite,
        pattern: str | None,
    ) -> unittest.TestSuite:
        requested = os.environ.get(GATE_SCOPE_ENVIRONMENT, "").strip()
        if not requested:
            return standard_tests
        if requested not in GATE_SELECTORS:
            raise RuntimeError(
                f"{GATE_SCOPE_ENVIRONMENT}={requested!r} names no declared gate "
                f"class; expected one of {sorted(GATE_SELECTORS)}"
            )
        selected = unittest.TestSuite()
        for test in flatten_suite(standard_tests):
            if requested in gate_scopes_running(test):
                selected.addTest(test)
        return selected

    return load_tests


def staged_subject_paths() -> frozenset[str] | None:
    """The staged subject the running gate bound, or ``None`` when none is bound.

    ``None`` is the whole-tree answer and is never an empty set: "no subject is
    bound" and "the bound subject is empty" are different states, and only the first
    may leave a sweep reading the whole corpus.

    The value is refused rather than obeyed unless it is exactly the shape the
    dispatcher writes: a non-empty JSON array of relative, non-escaping POSIX paths.
    Anything else — malformed JSON, a bare string, an absolute path, a `..` segment,
    a Windows separator, an empty entry — raises here, so a gate launched with a
    hand-written environment fails closed instead of narrowing every sweep onto a
    subject nobody validated. This function cannot re-derive the dispatcher's own
    index validation, so it constrains the shape and says so; the dispatcher remains
    the authority that the paths were staged, tracked and non-foreign.
    """

    raw = os.environ.get(STAGED_SUBJECT_ENVIRONMENT, "").strip()
    if not raw:
        return None
    try:
        decoded = json.loads(raw)
    except json.JSONDecodeError as error:
        raise RuntimeError(
            f"{STAGED_SUBJECT_ENVIRONMENT} is not JSON; the staged subject must be "
            "the JSON array the dispatcher writes"
        ) from error
    if (
        not isinstance(decoded, list)
        or not decoded
        or not all(isinstance(path, str) for path in decoded)
    ):
        raise RuntimeError(
            f"{STAGED_SUBJECT_ENVIRONMENT} must be a non-empty JSON array of "
            f"repository-relative paths; got {decoded!r}"
        )
    for path in decoded:
        parts = PurePosixPath(path).parts
        if (
            not path
            or path != path.strip()
            or "\\" in path
            or PurePosixPath(path).is_absolute()
            or ".." in parts
            or "." in parts
        ):
            raise RuntimeError(
                f"{STAGED_SUBJECT_ENVIRONMENT} names an unsafe subject {path!r}; the "
                "staged subject is a relative path inside the repository"
            )
    return frozenset(decoded)


def narrow_to_staged_subject[Subject](
    subjects: list[tuple[str, Subject]], staged: frozenset[str] | None
) -> list[tuple[str, Subject]]:
    """`subjects` restricted to the ones `staged` names, in order; ``None`` keeps all.

    The pure seam of the narrowing, testable without a fixture repository.
    Membership is by exact record, never by prefix: `…/a.md.bak` is not narrowed in
    by a staged `…/a.md`.
    """

    if staged is None:
        return subjects
    return [(path, subject) for path, subject in subjects if path in staged]


def sweeping_the_whole_corpus() -> bool:
    """True when this run has a whole corpus to assert a floor over.

    A `corpus-sweep` runs in both gates over two subjects, and its ungated floors
    are the parser-drift alarm — a property of the reader rather than of the staged
    artifact. They cannot be narrowed without becoming trivially satisfiable, and
    re-reading the whole corpus in the staged gate to check them would hand back the
    cost this mechanism exists to keep. So they are asserted in the gate that has the
    corpus and skipped in the one that does not; the whole-tree gate runs every sweep
    whole on every push, so no floor is ever lost.
    """

    return staged_subject_paths() is None


### One document per check (operator decisions D2-A and D3-A, 2026-11-27)
#
# A content check over lifecycle documents reads exactly one document in each gate:
# the staged subject in the staged-role gate, and the newest committed document of
# its role in the whole-tree gate. It never sweeps the historical corpus, and it
# never falls back to an older document when the newest one predates the rule — it
# skips, naming that, so an immutable historical report can no longer redden or
# waive a check. The order is the artifact's own minute stamp in its file name, so
# choosing the subject costs no Git history walk and is the same on every host.

ARTIFACT_MINUTE_STAMP = re.compile(r"(?<![0-9])([0-9]{8})-([0-9]{4})(?![0-9])")


def artifact_minute_stamp(path: str) -> str | None:
    """The artifact's own minute stamp, ``YYYYMMDDHHMM``, or ``None`` when unstamped.

    A lifecycle file name carries every predecessor's stamp before its own
    (``…-impl-guide-20261013-0625-impl-report-20261013-1248.md``), so the artifact's
    own stamp is the **last** one in the file name. Only the file name is read: a
    directory component never orders two documents.
    """

    stamps = ARTIFACT_MINUTE_STAMP.findall(PurePosixPath(path).name)
    if not stamps:
        return None
    day, minute = stamps[-1]
    return day + minute


def is_fixture_document(path: str) -> bool:
    """True for a file inside a ``fixtures`` / ``*-fixtures`` directory.

    Such a directory holds pinned test inputs that live beside lifecycle documents
    (``docs/impl-guides/d2-fixtures/…-impl-report-20990101-0000.md`` carries a
    deliberately future stamp), so it is never the newest document of any role.
    """

    return any(
        part == "fixtures" or part.endswith("-fixtures")
        for part in PurePosixPath(path).parts[:-1]
    )


def newest_document[Subject](
    subjects: Iterable[tuple[str, Subject]],
) -> tuple[str, Subject] | None:
    """The one subject with the greatest own minute stamp, or ``None``.

    Deterministic: equal stamps are ordered by the full path, so two same-minute
    documents always resolve to the same one. An unstamped path is never chosen —
    it has no order a file name can state, and reading history to invent one is the
    cost this selection exists to avoid — and neither is a fixture document
    (`is_fixture_document`).
    """

    newest: tuple[str, str, Subject] | None = None
    for path, subject in subjects:
        stamp = artifact_minute_stamp(path)
        if stamp is None or is_fixture_document(path):
            continue
        if newest is None or (stamp, path) > (newest[0], newest[1]):
            newest = (stamp, path, subject)
    return None if newest is None else (newest[1], newest[2])


def gate_document_subjects[Subject](
    subjects: Iterable[tuple[str, Subject]],
    *,
    role: str,
    staged: frozenset[str] | None,
    predates: AbstractSet[str] | None = None,
    boundary: str = "the rule boundary",
) -> list[tuple[str, Subject]]:
    """The documents a lifecycle-content check reads in the running gate.

    ``subjects`` is every document of the check's role, ``(path, subject)``.

    - A bound staged subject (``staged`` not ``None``) selects the documents it names,
      in order; one ``predates`` names is dropped, because a check does not apply to a
      document older than its rule.
    - No bound subject (the whole-tree gate) selects exactly one document: the newest
      of the role by its own minute stamp (`newest_document`).

    Every empty answer raises ``unittest.SkipTest`` naming why — a role with no
    stamped document, a staged subject naming none of the role, or a newest document
    that ``predates`` the rule. It is never an empty green check and never a fallback
    to an older document.
    """

    candidates = list(subjects)
    if staged is not None:
        selected = [
            (path, subject)
            for path, subject in candidates
            if path in staged and (predates is None or path not in predates)
        ]
        if not selected:
            raise unittest.SkipTest(
                f"staged subject {sorted(staged)} names no {role} at or after "
                f"{boundary}; skipped rather than passing over an empty set"
            )
        return selected
    newest = newest_document(candidates)
    if newest is None:
        raise unittest.SkipTest(f"no stamped {role} is tracked; nothing to read")
    if predates is not None and newest[0] in predates:
        raise unittest.SkipTest(
            f"the newest {role}, {newest[0]}, predates {boundary}; the check reads "
            "only the newest document and never falls back to an older one"
        )
    return [newest]


### The orthogonal assertion-subject axis (round-23 `OP-01`)
#
# A presence assertion over instruction text is legitimate only when that exact text
# is the subject: a pinned vocabulary or byte-exact contract wording.  Behavioural is
# the fail-safe default; omission can never opt an action rule into prose enforcement.

PROSE_CONTRACT_SUBJECT = "prose-contract"
BEHAVIOURAL_SUBJECT = "behavioural"
ASSERTION_SUBJECTS = frozenset({PROSE_CONTRACT_SUBJECT, BEHAVIOURAL_SUBJECT})
ASSERTION_SUBJECT_ATTRIBUTE = "contract_assertion_subject"
UNDECLARED_ASSERTION_SUBJECT = BEHAVIOURAL_SUBJECT


def assertion_subject[Subject](subject_name: str) -> Callable[[Subject], Subject]:
    """Declare whether a test asserts exact prose or exercises behaviour.

    A method declaration overrides its class declaration. Unknown names fail at
    import, while omission resolves to `UNDECLARED_ASSERTION_SUBJECT` in
    `declared_assertion_subject` rather than silently becoming a prose contract.
    """

    if subject_name not in ASSERTION_SUBJECTS:
        raise ValueError(
            f"unknown assertion subject {subject_name!r}; "
            f"declare one of {sorted(ASSERTION_SUBJECTS)}"
        )

    def declare(subject: Subject) -> Subject:
        setattr(subject, ASSERTION_SUBJECT_ATTRIBUTE, subject_name)
        return subject

    return declare


def declared_assertion_subject(test: unittest.TestCase) -> str:
    """The method's subject, else its class's, else behavioural (fail-safe)."""

    method = getattr(type(test), test._testMethodName, None)
    declared = getattr(method, ASSERTION_SUBJECT_ATTRIBUTE, None)
    if declared is None:
        declared = getattr(type(test), ASSERTION_SUBJECT_ATTRIBUTE, None)
    return str(declared) if declared is not None else UNDECLARED_ASSERTION_SUBJECT


### The orthogonal architecture-level axis (`tests-review-report-v1.md#CR-02`)
#
# `gate_scope` above classifies WHERE a test runs (cost/risk tier). This axis
# classifies WHAT it is (architecture level), and the two compose freely: a test
# can be `staged-artifact` AND `unit` at once. Neither reads the other.

UNIT_LEVEL = "unit"
INTEGRATION_LEVEL = "integration"
E2E_LEVEL = "e2e"
TEST_LEVELS = frozenset({UNIT_LEVEL, INTEGRATION_LEVEL, E2E_LEVEL})
TEST_LEVEL_ATTRIBUTE = "architecture_test_level"
#: An undeclared test reads as this level, never as `unit`: the safe default lets
#: an incomplete migration understate nothing — a test that actually forks a
#: process still counts as the heavier bucket until someone names it `unit`,
#: rather than hiding inside a nominally "fast, in-memory" subset unchecked.
UNDECLARED_TEST_LEVEL = INTEGRATION_LEVEL


def test_level[Subject](level: str) -> Callable[[Subject], Subject]:
    """Declare, on the test itself, its architecture level.

    Membership is declared and never inferred from a test's body, the same
    fail-closed shape as `gate_scope`. An unknown level is refused here, at
    import.
    """

    if level not in TEST_LEVELS:
        raise ValueError(
            f"unknown test level {level!r}; declare one of {sorted(TEST_LEVELS)}"
        )

    def declare(subject: Subject) -> Subject:
        setattr(subject, TEST_LEVEL_ATTRIBUTE, level)
        return subject

    return declare


def declared_test_level(test: unittest.TestCase) -> str:
    """This test's own level: its method's declaration, else its class's, else
    the undeclared default (`UNDECLARED_TEST_LEVEL` — never `unit`).
    """

    method = getattr(type(test), test._testMethodName, None)
    declared = getattr(method, TEST_LEVEL_ATTRIBUTE, None)
    if declared is None:
        declared = getattr(type(test), TEST_LEVEL_ATTRIBUTE, None)
    return str(declared) if declared is not None else UNDECLARED_TEST_LEVEL


def level_census(cases: list[unittest.TestCase]) -> dict[str, int]:
    """`cases` counted by declared (or defaulted) architecture level.

    Every one of `TEST_LEVELS` is always a key, even at zero, so a module with
    no `e2e` tests reads `e2e=0` rather than a key a caller must default.
    """

    counts = dict.fromkeys(TEST_LEVELS, 0)
    for case in cases:
        counts[declared_test_level(case)] += 1
    return counts
