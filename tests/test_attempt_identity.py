"""The attempt-identity owner and its thin callers (OP-01, IMPL-1).

Every expected value is the planning base's behaviour of the function the owner
lifted; each thin caller is shown to return the owner's value for the same inputs.
Refusals are compared by their code (`INNER_REDISPATCH`, `INNER_REDISPATCH
BLOCKED`), never by their whole text, which later cards extend.
"""

from __future__ import annotations

import ast
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tools import attempt_identity, inner_redispatch, round_close, round_evidence
from tools import wave_driver
from tools.attempt_identity import AttemptIdentity

ROOT = Path(__file__).resolve().parents[1]
CALLERS = (
    "tools.round_close",
    "tools.wave_driver",
    "tools.inner_redispatch",
    "tools.round_evidence",
)


def refusal_code(error: str | None) -> str | None:
    """`None`, or the code before a refusal's first colon."""
    return None if error is None else error.partition(":")[0]


#: (kind, cycle, used, effective) -> refusal code at the planning base.
CYCLE_CASES = (
    (("repair", 2, 1, 9), None),
    (("repair", 1, 1, 9), None),
    (("hunt", 1, 0, 9), None),
    (("planned", 0, 0, 9), None),
    (("integration", 1, 1, 9), None),
    (("repair", 3, 1, 9), "INNER_REDISPATCH"),
    (("repair", 0, 0, 9), "INNER_REDISPATCH"),
    (("repair", 8, 5, 9), "INNER_REDISPATCH"),
    (("planned", 1, 0, 9), "INNER_REDISPATCH"),
    (("integration", 2, 1, 9), "INNER_REDISPATCH"),
    (("repair", 2, 1, 1), "INNER_REDISPATCH BLOCKED"),
)


def ledger(rows: list[tuple[str, ...]]) -> str:
    """An `## Internal dispatch cost` section holding ``rows`` with their cost events."""
    lines = [
        inner_redispatch.HEADING,
        "",
        inner_redispatch.HEADER,
        "| " + " | ".join("---" for _ in inner_redispatch.COLUMNS) + " |",
    ]
    for row in rows:
        event = hashlib.sha256(
            json.dumps(list(row), separators=(",", ":")).encode()
        ).hexdigest()
        lines.append("| " + " | ".join((*row, "launch:" + event)) + " |")
    return "\n".join(lines) + "\n"


def reservation(cycle: int, dispatch: str, *, guide: str = "g.md") -> tuple[str, ...]:
    return (guide, "initial", "9", str(cycle), "repair", "1", "agent-1", dispatch)


def report(
    *, cards: tuple[str, ...], result: str | None, round_: int | None, head: str
) -> str:
    lines = [f"**Source:** `docs/impl-guides/g.md`, `{head}`"]
    if result is not None:
        lines.append(f"**Result commit:** `{result}`")
    if round_ is not None:
        lines.append(f"**Delivery round:** {round_} of 3")
    lines.append("")
    lines.extend(f"| `docs/impl-guides/g.md#{card}` | ✅ |" for card in cards)
    return "\n".join(lines) + "\n"


class ContextDigestTests(unittest.TestCase):
    def setUp(self) -> None:
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.directory = Path(scratch.name)

    def write(self, name: str, text: str) -> Path:
        path = self.directory / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_json_equal_contexts_at_two_paths_are_one_context(self) -> None:
        first = self.write("a.json", '{"cards": ["IMPL-1"], "head": "x"}\n')
        second = self.write("b.json", '{\n  "head": "x",\n  "cards": ["IMPL-1"]\n}')
        self.assertEqual(
            attempt_identity.attempt_context_digest(first),
            attempt_identity.attempt_context_digest(str(second)),
        )

    def test_contexts_of_different_content_differ_and_compare_names_both(self) -> None:
        first = self.write("a.json", '{"head": "x"}')
        second = self.write("b.json", '{"head": "y"}')
        digests = (
            attempt_identity.attempt_context_digest(first),
            attempt_identity.attempt_context_digest(second),
        )
        launches = [
            {"guide": "g.md", "attempt_context": str(p)} for p in (first, second)
        ]
        self.assertEqual(
            attempt_identity.compare(
                *(attempt_identity.dispatch_identity(launch) for launch in launches)
            ),
            {"context": digests},
        )

    def test_absent_or_unreadable_context_has_no_digest(self) -> None:
        unreadable = self.write("bad.json", "{not json")
        for value in (None, "", 7, self.directory / "missing.json", unreadable):
            self.assertEqual(attempt_identity.attempt_context_digest(value), None)

    def test_round_evidence_returns_the_owners_digest(self) -> None:
        context = self.write("a.json", '{"head": "x"}')
        for value in (context, str(context), None, self.directory / "missing.json"):
            self.assertEqual(
                round_evidence.attempt_context_digest(value),
                attempt_identity.attempt_context_digest(value),
            )

    def test_the_digest_is_the_canonical_json_sha256(self) -> None:
        context = self.write("a.json", '{"b": 1, "a": "é"}')
        self.assertEqual(
            attempt_identity.attempt_context_digest(context),
            hashlib.sha256('{"a":"é","b":1}\n'.encode()).hexdigest(),
        )


class BudgetCycleTests(unittest.TestCase):
    def test_cycle_rule_cases(self) -> None:
        for arguments, code in CYCLE_CASES:
            with self.subTest(arguments=arguments):
                self.assertEqual(
                    refusal_code(attempt_identity.cycle_identity_error(*arguments)),
                    code,
                )

    def test_inner_redispatch_returns_the_owners_value(self) -> None:
        for arguments, _code in CYCLE_CASES:
            with self.subTest(arguments=arguments):
                self.assertEqual(
                    inner_redispatch.cycle_identity_error(*arguments),
                    attempt_identity.cycle_identity_error(*arguments),
                )

    #: The reservation route a consumer can run: the toolkit's own path,
    #: never one relative to the target repository (v164 CR-01).
    RESOLVED_PREPARE = (
        "python3 <resolved-toolkit>/tools/wave_driver.py prepare "
        "<guide> <wave> <base> --execution-budget <request>"
    )
    #: The target-relative spelling the route carried before the repair.
    TARGET_RELATIVE_PREPARE = (
        "python3 tools/wave_driver.py prepare "
        "<guide> <wave> <base> --execution-budget <request>"
    )

    def assert_resolved_prepare(self, command: str) -> None:
        self.assertEqual(command, self.RESOLVED_PREPARE)

    def test_the_reservation_route_names_the_resolved_toolkit(self) -> None:
        self.assert_resolved_prepare(attempt_identity.prepare_command())
        self.assertIs(
            inner_redispatch.prepare_command, attempt_identity.prepare_command
        )
        self.assertEqual(
            attempt_identity.cycle_identity_error("repair", 3, 1, 9),
            "INNER_REDISPATCH: extra passes must retain consecutive cycle "
            "identities: cycle 3 requested, cycle 1 used; the lawful cycle is "
            "cycle 1 for another wave of this attempt, or cycle 2 for the next "
            "attempt of this (guide, feedback) pair; Next: "
            + self.RESOLVED_PREPARE.replace("<request>", "<request with cycle 1 or 2>"),
        )

    def test_the_target_relative_route_fails_the_reading(self) -> None:
        """Negative control: the pre-repair spelling must not pass."""
        with self.assertRaises(AssertionError):
            self.assert_resolved_prepare(self.TARGET_RELATIVE_PREPARE)

    def test_consecutive_cycles_replay_and_a_skipped_cycle_refuses(self) -> None:
        admitted = [reservation(c, f"d{i}") for i, c in enumerate((1, 1, 2))]
        skipped = [reservation(1, "d0"), reservation(3, "d1")]
        self.assertEqual(
            attempt_identity.replay_cycle_identities(
                admitted, "g.md", "initial", 9, lambda _index: 9
            ),
            None,
        )
        self.assertEqual(
            refusal_code(
                attempt_identity.replay_cycle_identities(
                    skipped, "g.md", "initial", 9, lambda _index: 9
                )
            ),
            "INNER_REDISPATCH",
        )

    def test_replay_reads_only_this_attempt_and_refuses_a_changed_limit(self) -> None:
        rows = [reservation(5, "other", guide="h.md"), reservation(1, "d1")]
        self.assertEqual(
            attempt_identity.replay_cycle_identities(
                rows, "g.md", "initial", 9, lambda _index: 9
            ),
            None,
        )
        self.assertEqual(
            refusal_code(
                attempt_identity.replay_cycle_identities(
                    rows, "g.md", "initial", 4, lambda _index: 9
                )
            ),
            "INNER_REDISPATCH",
        )

    def test_replay_reads_each_rows_own_effective_limit(self) -> None:
        rows = [reservation(1, "d0"), reservation(2, "d1")]
        seen: list[int] = []

        def effective(index: int) -> int:
            seen.append(index)
            return 1

        self.assertEqual(
            refusal_code(
                attempt_identity.replay_cycle_identities(
                    rows, "g.md", "initial", 9, effective
                )
            ),
            "INNER_REDISPATCH BLOCKED",
        )
        self.assertEqual(seen, [0, 1])

    def test_inner_redispatch_replay_returns_the_owners_value(self) -> None:
        for cycles in ((1, 1, 2), (1, 3), (0,), (2,)):
            rows = [reservation(c, f"d{i}") for i, c in enumerate(cycles)]
            with self.subTest(cycles=cycles):
                self.assertEqual(
                    inner_redispatch.replay_cycle_identities(
                        ledger(rows), "g.md", "initial", 9
                    ),
                    attempt_identity.replay_cycle_identities(
                        rows, "g.md", "initial", 9, lambda _index: 9
                    ),
                )


class DeliveryRoundTests(unittest.TestCase):
    CASES = (
        ((), 1, []),
        (("docs/impl-guides/a.md",), 2, [2]),
        (("docs/impl-guides/a.md", "docs/impl-guides/a.md"), 1, [1, 1]),
        (
            ("docs/impl-guides/a.md", "docs/impl-guides/b.md", "docs/impl-guides/b.md"),
            3,
            [3, 4, 4],
        ),
        (
            ("docs/impl-guides/a.md", "docs/impl-guides/b.md", "docs/impl-guides/a.md"),
            1,
            [1, 2, 3],
        ),
    )

    def test_delivery_round_cases(self) -> None:
        for implementations, first, rounds in self.CASES:
            with self.subTest(implementations=implementations):
                self.assertEqual(
                    attempt_identity.delivery_rounds(implementations, first=first),
                    rounds,
                )

    def test_round_close_returns_the_owners_value(self) -> None:
        for implementations, first, _rounds in self.CASES:
            with self.subTest(implementations=implementations):
                self.assertEqual(
                    round_close.attempt_rounds(implementations, first=first),
                    attempt_identity.delivery_rounds(implementations, first=first),
                )


class DispatchTests(unittest.TestCase):
    BASE = {
        "guide": "docs/impl-guides/g.md",
        "verification": "docs/impl-guides/v.md",
        "measurement_repairs": ["docs/impl-guides/s.md"],
        "attempt_context": None,
    }

    def test_launch_numbers_run_ids_and_stamps_name_no_attempt(self) -> None:
        later = {
            **self.BASE,
            "run_id": "c30-tr-w2",
            "launch": 7,
            "stamp": "20261203-1500",
            "base": "f" * 40,
        }
        self.assertEqual(
            attempt_identity.dispatch_identity(later),
            attempt_identity.dispatch_identity(self.BASE),
        )
        self.assertEqual(attempt_identity.same_dispatch(later, self.BASE), True)

    def test_each_declared_component_separates_two_dispatches(self) -> None:
        for key, value in (
            ("guide", "docs/impl-guides/h.md"),
            ("verification", "docs/impl-guides/w.md"),
            ("measurement_repairs", []),
            ("attempt_context", "missing.json"),
            ("resumes", "docs/audits/operator-decisions-a.md#RESUME-01"),
        ):
            with self.subTest(key=key):
                other = {**self.BASE, key: value}
                self.assertEqual(
                    attempt_identity.same_dispatch(other, self.BASE), False
                )

    def test_a_resumed_first_attempt_is_not_the_stopped_one(self) -> None:
        stopped = {**self.BASE, "verification": None, "measurement_repairs": None}
        act = "docs/audits/operator-decisions-a.md#RESUME-01"
        resumed = {**stopped, "resumes": act}
        self.assertEqual(attempt_identity.same_dispatch(resumed, stopped), False)
        self.assertEqual(attempt_identity.dispatch_identity(resumed).feedback, act)
        self.assertEqual(
            attempt_identity.same_dispatch(resumed, {**resumed, "run_id": "w2"}), True
        )

    def test_wave_driver_returns_the_owners_value(self) -> None:
        pairs = [
            (self.BASE, self.BASE),
            ({**self.BASE, "run_id": "x"}, self.BASE),
            ({**self.BASE, "guide": "docs/impl-guides/h.md"}, self.BASE),
            ({}, {}),
            ({"attempt_context": "a.json"}, {"attempt_context": "b.json"}),
        ]
        for other, declared in pairs:
            with self.subTest(other=other):
                self.assertEqual(
                    wave_driver.same_attempt(other, declared),
                    attempt_identity.same_dispatch(other, declared),
                )


class AttemptRunsTests(unittest.TestCase):
    def test_includes_same_wave_first_pass_and_excludes_current_and_other_context(
        self,
    ) -> None:
        declared = {
            **DispatchTests.BASE,
            "attempt_context": "attempt.json",
            "wave": 4,
        }
        runs = [
            (
                run_id,
                {**declared, "wave": wave, "attempt_context": context},
                Path(run_id) / "collection.json",
            )
            for run_id, wave, context in (
                ("w1", 1, "attempt.json"),
                ("w2", 2, "attempt.json"),
                ("w3", 3, "attempt.json"),
                ("w4b", 4, "attempt.json"),
                ("w4c", 4, "attempt.json"),
                ("w5", 5, "attempt.json"),
                ("other-context", 3, "other.json"),
            )
        ]

        selected = attempt_identity.attempt_runs("w4c", declared, runs)

        self.assertEqual(
            [run_id for run_id, _launch, _path in selected], ["w1", "w2", "w3", "w4b"]
        )


class RecordReaderTests(unittest.TestCase):
    def test_record_value_reads_attempt_fields(self) -> None:
        record = {
            "cards": ["IMPL-1"],
            "wave": 4,
            "attempt_context": "attempt.json",
            "feedback": "verification.md",
            "dispatch": "attempt1-wave1",
        }
        self.assertEqual(
            {key: attempt_identity.record_value(record, key) for key in record}, record
        )

    def test_same_dispatch_label_compares_record_fields(self) -> None:
        self.assertTrue(
            attempt_identity.same_dispatch_label(
                {"dispatch": "attempt1-wave1"},
                {"dispatch": "attempt1-wave1"},
            )
        )
        self.assertFalse(
            attempt_identity.same_dispatch_label(
                {"dispatch": "attempt1-wave1"}, {"dispatch": "attempt1-wave2"}
            )
        )


class ReportRevisionTests(unittest.TestCase):
    OLD = AttemptIdentity("g", ("h",), [], None, ("IMPL-1",))

    def revision(
        self,
        new: AttemptIdentity,
        *,
        results: tuple[str | None, str | None] = ("abc1234", "abc1234"),
        rounds: tuple[tuple[str, ...] | None, tuple[str, ...] | None] = (
            ("1", "3"),
            ("1", "3"),
        ),
        head: bool = False,
        supplement: bool = False,
        continued: bool | None = None,
        old: AttemptIdentity | None = None,
    ) -> bool:
        return attempt_identity.same_report_revision(
            old or self.OLD,
            new,
            results=results,
            rounds=rounds,
            head_corrected=lambda: head,
            supplement_corrected=lambda: supplement,
            continued=None if continued is None else lambda: continued,
        )

    def test_report_identity_sorts_and_dedupes_cards_and_splits_the_source(
        self,
    ) -> None:
        self.assertEqual(
            attempt_identity.report_identity(
                ["g", "h"], [], ["IMPL-2", "IMPL-1", "IMPL-2"]
            ),
            AttemptIdentity("g", ("h",), [], None, ("IMPL-1", "IMPL-2")),
        )
        self.assertEqual(
            attempt_identity.report_identity([], [], []),
            AttemptIdentity(None, (), [], None, ()),
        )

    def test_revision_verdicts(self) -> None:
        moved_head = AttemptIdentity("g", ("h2",), [], None, ("IMPL-1",))
        supplemented = AttemptIdentity("g", ("h",), ["s.md"], None, ("IMPL-1",))
        cases = {
            "same": (self.revision(self.OLD), True),
            "cards": (
                self.revision(AttemptIdentity("g", ("h",), [], None, ("IMPL-2",))),
                False,
            ),
            "no cards": (
                self.revision(
                    AttemptIdentity("g", ("h",), [], None, ()),
                    old=AttemptIdentity("g", ("h",), [], None, ()),
                ),
                False,
            ),
            "head": (self.revision(moved_head), False),
            "head corrected": (self.revision(moved_head, head=True), True),
            "supplement": (self.revision(supplemented), False),
            "supplement corrected": (
                self.revision(supplemented, supplement=True),
                True,
            ),
            "round": (self.revision(self.OLD, rounds=(("1", "3"), ("2", "3"))), False),
            "no result, no round": (
                self.revision(
                    self.OLD, results=(None, None), rounds=(None, ("1", "3"))
                ),
                False,
            ),
            "result": (self.revision(self.OLD, results=("abc1234", "def5678")), False),
            "result continued": (
                self.revision(self.OLD, results=("abc1234", "def5678"), continued=True),
                True,
            ),
            "result continued, head corrected": (
                self.revision(
                    moved_head,
                    results=("abc1234", "def5678"),
                    head=True,
                    continued=True,
                ),
                False,
            ),
        }
        self.assertEqual(
            {name: verdict for name, (verdict, _) in cases.items()},
            {name: expected for name, (_, expected) in cases.items()},
        )

    def test_proofs_run_only_when_reached(self) -> None:
        called: list[str] = []

        def proof(name: str) -> bool:
            called.append(name)
            return True

        attempt_identity.same_report_revision(
            self.OLD,
            self.OLD,
            results=("abc1234", "abc1234"),
            rounds=(("1", "3"), ("1", "3")),
            head_corrected=lambda: proof("head"),
            supplement_corrected=lambda: proof("supplement"),
            continued=lambda: proof("continued"),
        )
        self.assertEqual(called, [])

    def test_round_close_refuses_exactly_where_the_owner_does(self) -> None:
        old = report(cards=("IMPL-1",), result="abc1234", round_=1, head="none")
        cases = {
            "same": (old, True),
            "cards": (
                report(cards=("IMPL-2",), result="abc1234", round_=1, head="none"),
                False,
            ),
            "round": (
                report(cards=("IMPL-1",), result="abc1234", round_=2, head="none"),
                False,
            ),
            "result": (
                report(cards=("IMPL-1",), result="def5678", round_=1, head="none"),
                False,
            ),
        }
        verdicts = {}
        for name, (new, _expected) in cases.items():
            texts = {"old.md": old, "new.md": new}
            try:
                round_close._same_attempt("old.md", "new.md", texts)
            except round_close.RoundCloseError:
                verdicts[name] = False
            else:
                verdicts[name] = True
        self.assertEqual(
            verdicts, {name: expected for name, (_, expected) in cases.items()}
        )


class CombinedCardsTests(unittest.TestCase):
    #: runs' declared cards -> the attempt's cards at the planning base.
    CASES = (
        ([], ()),
        ([["IMPL-2", "IMPL-1"]], ("IMPL-2", "IMPL-1")),
        ([["IMPL-2", "IMPL-1"], ["IMPL-1", "IMPL-3"]], ("IMPL-2", "IMPL-1", "IMPL-3")),
        ([["IMPL-1", "IMPL-1"]], ("IMPL-1",)),
        ([["IMPL-1"], None], ()),
        ([["IMPL-1"], []], ()),
        ([None, ["IMPL-1"]], ()),
    )

    def test_combined_cards_cases(self) -> None:
        for declared, cards in self.CASES:
            with self.subTest(declared=declared):
                self.assertEqual(attempt_identity.combined_cards(declared), cards)

    def test_combined_record_cards_matches_declared_card_lists(self) -> None:
        records = [
            {"cards": ["IMPL-2", "IMPL-1"]},
            {"cards": ["IMPL-1", "IMPL-3"]},
        ]
        self.assertEqual(
            attempt_identity.combined_record_cards(records),
            attempt_identity.combined_cards([record["cards"] for record in records]),
        )

    def test_a_record_without_cards_means_the_union_is_unknown(self) -> None:
        self.assertEqual(
            attempt_identity.combined_record_cards([{"cards": ["IMPL-1"]}, {}]), ()
        )

    def test_wave_driver_returns_the_owners_value(self) -> None:
        for declared, _cards in self.CASES:
            with self.subTest(declared=declared):
                runs = [
                    (f"r{index}", {"cards": cards})
                    for index, cards in enumerate(declared)
                ]
                self.assertEqual(
                    wave_driver._combined_round_cards((), runs),
                    attempt_identity.combined_cards(declared),
                )


class DispatchHolderTests(unittest.TestCase):
    RUNS = (
        (Path("a/calls.json"), [{"execution_budget": {"dispatch": "d1"}}]),
        (Path("b/calls.json"), [{"execution_budget": {"dispatch": "d2"}}]),
        (Path("c/calls.json"), None),
        (Path("d/calls.json"), [{"execution_budget": "d1"}]),
        (Path("e/calls.json"), [{"execution_budget": None}]),
        (Path("f/calls.json"), []),
    )

    def test_dispatch_holder_cases(self) -> None:
        for dispatch, holders in (
            ("d1", ["a", "c", "d"]),
            ("d2", ["b", "c", "d"]),
            ("d3", ["c", "d"]),
            (None, ["c", "d", "e"]),
        ):
            with self.subTest(dispatch=dispatch):
                self.assertEqual(
                    [
                        path.parent.name
                        for path in attempt_identity.dispatch_holders(
                            self.RUNS, dispatch
                        )
                    ],
                    holders,
                )

    def test_an_unhashable_dispatch_is_refused_as_before(self) -> None:
        with self.assertRaises(TypeError):
            list(attempt_identity.dispatch_holders(self.RUNS[2:3], {}))


class CycleScopedDispatchHolderTests(unittest.TestCase):
    """`OP-07`: a run reserved under another cycle's record holds no dispatch of this one."""

    DISPATCH = "attempt1-wave1"
    OLD = "docs/cycle-state/old-ledger.md"
    CURRENT = "docs/cycle-state/cur-ledger.md"

    def budget(self, **changes: object) -> dict[str, object]:
        return {"execution_budget": {"dispatch": self.DISPATCH, **changes}}

    def holders(self, calls: object, **scope: object) -> list[str]:
        runs = [(Path("run/calls.json"), calls)]
        return [
            path.parent.name
            for path in attempt_identity.dispatch_holders(runs, self.DISPATCH, **scope)
        ]

    def test_another_cycles_record_does_not_hold_the_dispatch(self) -> None:
        calls = [self.budget(record=self.OLD)]
        self.assertEqual([], self.holders(calls, record=self.CURRENT))

    def test_the_same_record_holds_the_dispatch(self) -> None:
        calls = [self.budget(record=self.CURRENT)]
        self.assertEqual(["run"], self.holders(calls, record=self.CURRENT))

    def test_a_missing_or_malformed_record_holds_the_dispatch(self) -> None:
        for label, record in (
            ("missing", {}),
            ("none", {"record": None}),
            ("empty", {"record": ""}),
            ("number", {"record": 7}),
            ("list", {"record": [self.OLD]}),
        ):
            with self.subTest(record=label):
                self.assertEqual(
                    ["run"], self.holders([self.budget(**record)], record=self.CURRENT)
                )

    def test_one_call_without_a_record_holds_beside_another_cycles_call(self) -> None:
        calls = [self.budget(record=self.OLD), self.budget()]
        self.assertEqual(["run"], self.holders(calls, record=self.CURRENT))

    def test_without_a_carrying_call_the_run_holds_nothing(self) -> None:
        calls = [{"execution_budget": {"dispatch": "other", "record": self.CURRENT}}]
        self.assertEqual([], self.holders(calls, record=self.CURRENT))

    def test_unreadable_or_malformed_calls_hold_with_or_without_a_record(self) -> None:
        for label, calls in (
            ("unreadable", None),
            ("text budget", [{"execution_budget": "attempt1-wave1"}]),
        ):
            for scope in ({}, {"record": self.CURRENT}):
                with self.subTest(calls=label, scope=scope):
                    self.assertEqual(["run"], self.holders(calls, **scope))

    def test_without_a_record_every_run_holds_in_order(self) -> None:
        runs = [
            (Path(f"{name}/calls.json"), [self.budget(record=record)])
            for name, record in (("old", self.OLD), ("cur", self.CURRENT))
        ]
        self.assertEqual(
            ["old", "cur"],
            [
                path.parent.name
                for path in attempt_identity.dispatch_holders(runs, self.DISPATCH)
            ],
        )


class OwnerBoundaryTests(unittest.TestCase):
    def test_the_owner_imports_none_of_its_callers(self) -> None:
        tree = ast.parse((ROOT / "tools" / "attempt_identity.py").read_text("utf-8"))
        imported: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module is not None:
                imported.add(node.module)
                imported.update(f"{node.module}.{alias.name}" for alias in node.names)
        self.assertEqual(sorted(imported & set(CALLERS)), [])

    def test_importing_the_owner_loads_none_of_its_callers(self) -> None:
        environment = {
            key: value for key, value in os.environ.items() if key != "PYTHONPATH"
        }
        probe = (
            "import sys; sys.path.insert(0, sys.argv[1]); import tools.attempt_identity; "
            f"print(sorted(m for m in {CALLERS!r} if m in sys.modules))"
        )
        completed = subprocess.run(
            [sys.executable, "-c", probe, str(ROOT)],
            capture_output=True,
            text=True,
            check=False,
            cwd=tempfile.gettempdir(),
            env=environment,
        )
        self.assertEqual((completed.returncode, completed.stdout), (0, "[]\n"))

    def test_the_identity_is_frozen_with_five_components(self) -> None:
        identity = AttemptIdentity("g", "v", None, None, ())
        self.assertEqual(
            list(identity.__dataclass_fields__),
            ["guide", "feedback", "supplement", "context", "cards"],
        )
        with self.assertRaises(AttributeError):
            identity.guide = "h"


if __name__ == "__main__":
    unittest.main()
