"""Contract tests for `tools/probe_runner.py`.

The two rejection fixtures are not invented. They replay the two probe specs the
2140 round recorded as **not executable as specified** in
`docs/impl-guides/operator-findings-20260803-2125-impl-guide-20260803-2140-impl-report-20260803-2345.md`:

    The two "not executable" rows are both Guide B IMPL-1 revert drafts (one
    carried a trailing prose paragraph inside its payload, one described code
    the agent had since revised (it named
    `test_refuses_a_decision_table_outside_docs_audits` and
    `test_a_refused_decision_table_leaves_its_finding_open`, method names that
    do not exist in the shipped file …))

Both targeted the same shipped code — `references/finding_guard.py`'s decision
location check — so both fixtures are built against the live repository and the
code half of each payload is *read from that file* rather than pasted. Pasting it
would make the fixture stale the next time the block is edited and the test would
then pass for the wrong reason; reading it means a shape change fails loudly
here. Each rejection is paired with a control probe that differs only in the one
element the round got wrong, so the assertion cannot pass on a runner that
refuses everything.
"""

from __future__ import annotations

import ast
import contextlib
import io
import json
import os
import signal
import stat
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

from tools import probe_runner

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / "tools" / "probe_runner.py"
GUARD_FILE = "references/finding_guard.py"

# Verbatim from the impl report quoted above: the method names the stale spec
# predicted, and the real ones it should have named.
STALE_PREDICTION = (
    "test_refuses_a_decision_table_outside_docs_audits",
    "test_a_refused_decision_table_leaves_its_finding_open",
)
REAL_PREDICTION = (
    "test_a_decision_section_outside_docs_audits_is_refused_by_path",
    "test_a_refused_decision_section_leaves_its_finding_open",
)
# Also verbatim from that round: the sentence its report used to describe the
# change. Prose of exactly this kind is what the unexecutable payload carried.
TRAILING_PROSE = (
    "The location moved from a stated convention to a checked one, "
    "matching DoD bullet 4.\n"
)

FAKE_SUITE = """import pathlib

text = pathlib.Path("target.txt").read_text()
failures = []
if "GUARD" not in text:
    failures.append("test_guard_present")
if "RED" in text:
    failures.append("test_known_red")
for name in failures:
    print(f"FAIL: {name} (fake.Suite.{name})")
print("Ran 2 tests")
"""

TARGET = "GUARD\nRED\nNOTE: nothing reads this line\n"

# --- the mutation window ----------------------------------------------------
#
# The invariant the fixtures below are derived from, in one sentence: the runner
# never leaves the working tree in a state it created, however the run ends. The
# reproduction in `docs/audits/code-review-report-v11.md#CR-09` is one member of
# that class (a wedged command plus `kill -TERM`, which left the target `[]`
# permanently); the class also holds a command that hangs before anything is
# mutated, a command that writes to the target itself, a command that cannot be
# started at all, and the ordinary endings the tests above already cover. Each
# fixture below is one member, not one reproduction.
#
# A command that hangs is written to hang for a fixed span rather than forever,
# so that reverting the bound makes the assertions fail in bounded time instead
# of wedging the suite that is measuring the revert.
HANG_SECONDS = 10.0
# Far below `HANG_SECONDS`, so a probe cut off by the bound is distinguishable
# from one whose command simply finished. The commands that hang are shell, not
# Python: at a bound this short a Python interpreter's own start-up is a real
# fraction of it, and a loaded machine could time out the *baseline* run and
# report a different — still correct — refusal than the test is asking about.
TEST_BOUND_SECONDS = 1.0
# The slowest full-suite probe this repository has actually measured, at
# `ran=314`. The shipped bound is sized against it, and must never fall below
# it, or the runner would refuse the repository's own probes.
SLOWEST_MEASURED_PROBE_SECONDS = 105.0

# Hangs only once the mutation is on disk, and reports the window is open before
# it does. `sh` forks `sleep`, so killing this one also exercises the rule that
# the command's whole process group is what gets killed.
HANGING_WHEN_MUTATED = f"""if grep -q GUARD target.txt; then
  echo "Ran 1 test"
else
  cp target.txt inside-window
  sleep {HANG_SECONDS:g}
  echo "Ran 1 test"
fi
"""
HANGING_COMMAND = "sh fake_suite.sh"
# The audit's own wedged command, verbatim.
ALWAYS_HANGING_COMMAND = f"sleep {HANG_SECONDS:g}"

# Records the inode the target had while each run observed it, so a mutation
# applied in place is distinguishable from one applied by `os.replace`.
INODE_RECORDING = """import os
import pathlib

target = pathlib.Path("target.txt")
text = target.read_text()
state = "guarded" if "GUARD" in text else "mutated"
pathlib.Path("inode-" + state).write_text(str(os.stat(target).st_ino))
if "GUARD" not in text:
    print("FAIL: test_guard_present (fake.Suite.test_guard_present)")
print("Ran 1 test")
"""

# Deletes the probe's own target, on both runs.
DELETING = """import pathlib

target = pathlib.Path("target.txt")
text = target.read_text()
target.unlink()
if "GUARD" not in text:
    print("FAIL: test_guard_present (fake.Suite.test_guard_present)")
print("Ran 1 test")
"""

# Writes to the target only *after* a delay, and stays alive afterwards, so the
# command is still running — and has not yet written — at the moment `close()`
# begins. That is the input class neither fixture below reaches on its own:
# `HANGING_WHEN_MUTATED` only sleeps, so a command left alive writes nothing, and
# `CLOBBERING` has already exited by the time `close()` runs, so the restore wins
# by default rather than by ordering. Here the restore wins only if the command
# was stopped first.
CLOBBER_DELAY_SECONDS = 0.6
# How long to keep the surviving group alive once it has clobbered the target, so
# that "the process group is gone" is a real observation rather than a race with
# a command that was about to exit anyway.
GROUP_LINGER_SECONDS = 5.0
# `$$` is the script's own shell; `start_new_session=True` makes the command a
# session leader, so its group is what a kill must reach. The group is recorded
# before the marker, so a test that sees the marker can always read it.
CLOBBERING_AFTER_A_DELAY = f"""if grep -q GUARD target.txt; then
  echo "Ran 1 test"
else
  ps -o pgid= -p $$ | tr -d ' ' > command-group
  cp target.txt inside-window
  sleep {CLOBBER_DELAY_SECONDS:g}
  printf 'CLOBBERED BY A SURVIVING CHILD\\n' > target.txt
  sleep {GROUP_LINGER_SECONDS:g}
  echo "Ran 1 test"
fi
"""

# The bytes a probe's mutation puts on the target in the in-process tests below.
MUTATED = b"MUTATED BY THE RUNNER\n"

# Writes to the probe's own target, on both runs.
CLOBBERING = """import pathlib

target = pathlib.Path("target.txt")
text = target.read_text()
state = "guarded" if "GUARD" in text else "mutated"
pathlib.Path("clobbered-" + state).write_text(text)
target.write_text("CLOBBERED BY THE COMMAND\\n")
if "GUARD" not in text:
    print("FAIL: test_guard_present (fake.Suite.test_guard_present)")
print("Ran 1 test")
"""


def shipped_location_check() -> str:
    """The decision-location block as it stands in the working tree right now."""
    text = (ROOT / GUARD_FILE).read_text(encoding="utf-8")
    start = text.index("    if DECISION_HEADING in lines")
    end = text.index("        return\n", start) + len("        return\n")
    return text[start:end]


class MeasuredFailureTests(unittest.TestCase):
    """The two 2140 specs, replayed."""

    def probe(self, **overrides: object) -> probe_runner.Probe:
        spec: dict[str, object] = {
            "probe_id": "PROBE-IMPL-1",
            "target_path": GUARD_FILE,
            "payload_old": shipped_location_check(),
            "payload_new": "",
            "command": "python3 -m unittest tests.test_finding_guard",
            "predicted": REAL_PREDICTION,
        }
        spec.update(overrides)
        return probe_runner.Probe(**spec)  # type: ignore[arg-type]

    def test_the_shipped_payload_validates(self) -> None:
        """The control: without the round's two defects the same probe is executable.

        Without it a runner that refused every probe would satisfy both
        rejection tests below.
        """
        self.assertEqual(probe_runner.validate(self.probe(), ROOT), [])

    def test_a_payload_carrying_a_trailing_prose_paragraph_is_refused(self) -> None:
        """2140's first unexecutable spec: prose pasted inside the payload.

        The diagnostic names the line where the payload stops matching, which is
        the line a reader has to delete — "not executable as specified" reported
        after the fact named nothing.
        """
        payload = shipped_location_check() + TRAILING_PROSE
        reasons = probe_runner.validate(self.probe(payload_old=payload), ROOT)

        self.assertEqual(len(reasons), 1, reasons)
        self.assertIn("payload-absent", reasons[0])
        self.assertIn(GUARD_FILE, reasons[0])
        self.assertIn("prose does not belong in a payload", reasons[0])
        self.assertIn(TRAILING_PROSE.strip()[:40], reasons[0])

    def test_a_prediction_naming_revised_code_is_refused(self) -> None:
        """2140's second unexecutable spec: test names the author had since renamed."""
        reasons = probe_runner.validate(self.probe(predicted=STALE_PREDICTION), ROOT)

        self.assertEqual(len(reasons), 1, reasons)
        self.assertIn("predicted-test-unknown", reasons[0])
        for name in STALE_PREDICTION:
            self.assertIn(name, reasons[0])

    def test_the_real_names_the_round_should_have_predicted_resolve(self) -> None:
        """The control for the fixture above: the corrected names do exist."""
        inventory = probe_runner.test_inventory(ROOT)

        self.assertTrue(inventory)
        for name in REAL_PREDICTION:
            self.assertIn(name, inventory)


class ValidationTests(unittest.TestCase):
    def probe(self, **overrides: object) -> probe_runner.Probe:
        spec: dict[str, object] = {
            "probe_id": "P",
            "target_path": "target.txt",
            "payload_old": "GUARD\n",
            "payload_new": "",
            "command": "python3 fake_suite.py",
            "predicted": ("test_guard_present",),
        }
        spec.update(overrides)
        return probe_runner.Probe(**spec)  # type: ignore[arg-type]

    def tree(self, root: Path, target: str = TARGET) -> None:
        (root / "target.txt").write_text(target, encoding="utf-8")
        (root / "fake_suite.py").write_text(FAKE_SUITE, encoding="utf-8")

    def test_a_payload_absent_from_the_target_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.tree(root)

            reasons = probe_runner.validate(
                self.probe(payload_old="NOT IN THE FILE\n"), root
            )

            self.assertEqual(len(reasons), 1, reasons)
            self.assertIn("payload-absent", reasons[0])
            self.assertIn("no leading line of the payload occurs", reasons[0])

    def test_a_payload_matching_more_than_one_site_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.tree(root, target="GUARD\nGUARD\n")

            reasons = probe_runner.validate(self.probe(), root)

            self.assertEqual(len(reasons), 1, reasons)
            self.assertIn("payload-ambiguous", reasons[0])
            self.assertIn("occurs 2 times", reasons[0])

    def test_a_payload_that_leaves_the_file_byte_identical_is_refused(self) -> None:
        """The vacuous probe, refused before it can report a meaningless green.

        This is `PROBE-7A`: its replacement text was byte-identical to the text
        already in the file, so it was green before the fix and green after.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.tree(root)

            reasons = probe_runner.validate(
                self.probe(payload_new="GUARD\n"),
                root,
            )

            self.assertEqual(len(reasons), 1, reasons)
            self.assertIn("payload-inert", reasons[0])
            self.assertIn("exercises neither the old rule nor the new one", reasons[0])

    def test_a_probe_predicting_nothing_must_declare_itself_a_green_control(
        self,
    ) -> None:
        """The distinction execution cannot make, made in the spec instead."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.tree(root)

            undeclared = probe_runner.validate(self.probe(predicted=()), root)
            declared = probe_runner.validate(
                self.probe(
                    predicted=(), green_control="the comment binds no assertion"
                ),
                root,
            )

            self.assertEqual(len(undeclared), 1, undeclared)
            self.assertIn("undeclared-green-prediction", undeclared[0])
            self.assertEqual(declared, [])

    def test_a_missing_or_symlinked_target_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.tree(root)
            (root / "link.txt").symlink_to(root / "target.txt")

            for path in ("absent.txt", "link.txt"):
                with self.subTest(target=path):
                    reasons = probe_runner.validate(self.probe(target_path=path), root)

                    self.assertEqual(len(reasons), 1, reasons)
                    self.assertIn("target-missing", reasons[0])


class ExecutionTests(unittest.TestCase):
    def tree(self, root: Path, target: str = TARGET) -> None:
        (root / "target.txt").write_text(target, encoding="utf-8")
        (root / "fake_suite.py").write_text(FAKE_SUITE, encoding="utf-8")

    def spec(self, root: Path, **overrides: object) -> Path:
        probe: dict[str, object] = {
            "probe_id": "P",
            "card": "IMPL-01",
            "target_path": "target.txt",
            "payload_old": "GUARD\n",
            "payload_new": "",
            "command": f"{sys.executable} fake_suite.py",
            "predicted_reddened_tests": ["test_guard_present"],
        }
        probe.update(overrides)
        path = root / "probes.json"
        path.write_text(json.dumps({"probes": [probe]}), encoding="utf-8")
        return path

    def test_a_matching_probe_reports_only_what_it_reddened(self) -> None:
        """`test_known_red` fails before and after, so it is not in the difference.

        This is the recorded rule for a tree carrying known failures: the result
        is the set difference, never the raw total.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.tree(root)
            spec = probe_runner.load_spec(self.spec(root))

            results = probe_runner.execute(spec, root)

            self.assertEqual(spec.errors, [])
            self.assertEqual(results[0].verdict, "match")
            self.assertEqual(results[0].reddened, ("test_guard_present",))
            self.assertEqual(results[0].baseline, ("test_known_red",))
            self.assertEqual(results[0].ran, "2")

    def test_a_probe_run_leaves_the_working_tree_byte_identical(self) -> None:
        """Restore is from the pre-run snapshot of the working tree, and verified."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.tree(root)
            # An uncommitted edit: the round is mid-flight while probes run, so a
            # restore from HEAD would silently discard it.
            (root / "target.txt").write_text(TARGET + "UNCOMMITTED\n", encoding="utf-8")
            before = (root / "target.txt").read_bytes()
            spec = probe_runner.load_spec(self.spec(root))

            results = probe_runner.execute(spec, root)

            self.assertEqual(results[0].verdict, "match")
            self.assertEqual((root / "target.txt").read_bytes(), before)

    def test_a_probe_missing_its_prediction_is_a_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.tree(root)
            spec = probe_runner.load_spec(
                self.spec(root, predicted_reddened_tests=["test_known_red"])
            )

            results = probe_runner.execute(spec, root)

            self.assertEqual(results[0].verdict, "mismatch")
            self.assertEqual(results[0].reddened, ("test_guard_present",))

    def test_a_declared_green_control_that_stays_green_is_confirmed(self) -> None:
        """A green control passes only because the file provably changed."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.tree(root)
            spec = probe_runner.load_spec(
                self.spec(
                    root,
                    payload_old="NOTE: nothing reads this line\n",
                    payload_new="NOTE: still nothing\n",
                    predicted_reddened_tests=[],
                    green_control="no assertion reads the note line",
                )
            )

            results = probe_runner.execute(spec, root)

            self.assertEqual(spec.errors, [])
            self.assertEqual(results[0].verdict, "green-control")
            self.assertEqual(results[0].reddened, ())

    def test_a_declared_green_control_that_reddens_is_a_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.tree(root)
            spec = probe_runner.load_spec(
                self.spec(
                    root,
                    predicted_reddened_tests=[],
                    green_control="claims the guard line is unread",
                )
            )

            results = probe_runner.execute(spec, root)

            self.assertEqual(results[0].verdict, "mismatch")
            self.assertEqual(results[0].reddened, ("test_guard_present",))

    def test_a_refused_probe_never_runs_its_command(self) -> None:
        """Validation is the gate: a stale payload stops before anything executes."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.tree(root)
            spec = probe_runner.load_spec(
                self.spec(
                    root,
                    payload_old="STALE\n",
                    command=f"{sys.executable} -c \"open('ran','w').write('x')\"",
                )
            )

            results = probe_runner.execute(spec, root)

            self.assertEqual(results[0].verdict, "refused")
            self.assertFalse((root / "ran").exists())


class MutationWindowTests(unittest.TestCase):
    """One test per way a run can end, all measuring the same invariant.

    The tree state after the run is asserted every time, because "the runner
    never leaves the working tree in a state it created" is the rule; the
    verdict assertions are what keep a runner that simply refuses everything
    from satisfying it.
    """

    def tree(self, root: Path, suite: str, name: str = "fake_suite.py") -> Path:
        target = root / "target.txt"
        target.write_text(TARGET, encoding="utf-8")
        (root / name).write_text(suite, encoding="utf-8")
        return target

    def probe(self, **overrides: object) -> probe_runner.Probe:
        spec: dict[str, object] = {
            "probe_id": "P",
            "target_path": "target.txt",
            "payload_old": "GUARD\n",
            "payload_new": "",
            "command": f"{sys.executable} fake_suite.py",
            "predicted": ("test_guard_present",),
        }
        spec.update(overrides)
        return probe_runner.Probe(**spec)  # type: ignore[arg-type]

    def test_a_command_hanging_inside_the_mutation_window_is_refused_and_restores(
        self,
    ) -> None:
        """The reproduction from CR-09, bounded.

        The audit wedged a probe whose `payload_new` was empty, read the target
        as `[]` at t=13 s, and killed the runner — which left it `[]` forever.
        With a bound the command is killed instead of the runner, so the verdict
        is reported and the restore still runs.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = self.tree(root, HANGING_WHEN_MUTATED, "fake_suite.sh")
            before = target.read_bytes()

            started = time.monotonic()
            result = probe_runner.measure(
                self.probe(command=HANGING_COMMAND), root, timeout=TEST_BOUND_SECONDS
            )
            elapsed = time.monotonic() - started

            self.assertEqual(result.verdict, "refused", result.reasons)
            self.assertIn("command-timeout", result.reasons[0])
            self.assertIn("restored byte-for-byte", result.reasons[0])
            self.assertEqual(target.read_bytes(), before)
            # The bound cut the command off; it did not merely outlast it.
            self.assertLess(elapsed, HANG_SECONDS)

    def test_a_baseline_command_that_hangs_is_refused_before_anything_is_written(
        self,
    ) -> None:
        """The same bound one run earlier, where nothing has been mutated yet.

        The inode is the assertion that separates "restored" from "never
        touched": every write this runner makes goes through `os.replace`, so an
        unchanged inode is proof the target was not written at all.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = self.tree(root, FAKE_SUITE)
            before = target.read_bytes()
            inode = target.stat().st_ino

            started = time.monotonic()
            result = probe_runner.measure(
                self.probe(command=ALWAYS_HANGING_COMMAND),
                root,
                timeout=TEST_BOUND_SECONDS,
            )
            elapsed = time.monotonic() - started

            self.assertEqual(result.verdict, "refused", result.reasons)
            self.assertIn("command-timeout", result.reasons[0])
            self.assertIn("baseline run", result.reasons[0])
            self.assertEqual(target.read_bytes(), before)
            self.assertEqual(target.stat().st_ino, inode)
            self.assertLess(elapsed, HANG_SECONDS)

    def test_the_mutation_arrives_on_a_new_inode_rather_than_in_place(self) -> None:
        """`os.replace`, not a truncating rewrite, so nothing observes it empty.

        A reader cannot be scheduled inside a truncation window on demand, so
        the property is asserted through its cause: the command reports the
        inode it saw on each run, and a mutation written in place would have
        reported the same one twice.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = self.tree(root, INODE_RECORDING)
            before = target.read_bytes()
            inode = target.stat().st_ino

            result = probe_runner.measure(self.probe(), root)

            self.assertEqual(result.verdict, "match", result.reasons)
            guarded = (root / "inode-guarded").read_text(encoding="utf-8")
            mutated = (root / "inode-mutated").read_text(encoding="utf-8")
            # The baseline read the file the probe was handed; the mutated run
            # read a different file at the same path, which is what `os.replace`
            # means and what an in-place rewrite would not have produced.
            self.assertEqual(guarded, str(inode))
            self.assertNotEqual(mutated, guarded)
            self.assertEqual(target.read_bytes(), before)
            self.assertNotEqual(str(target.stat().st_ino), mutated)

    def test_a_command_that_writes_to_the_target_itself_loses_to_the_restore(
        self,
    ) -> None:
        """The restore runs after the command is stopped, so it writes last."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = self.tree(root, CLOBBERING)
            before = target.read_bytes()

            result = probe_runner.measure(self.probe(), root)

            # Both runs really did overwrite the target: the markers hold what
            # each one read before clobbering it.
            self.assertEqual(
                (root / "clobbered-guarded").read_text(encoding="utf-8"), TARGET
            )
            self.assertIn("RED", (root / "clobbered-mutated").read_text("utf-8"))
            self.assertEqual(result.verdict, "match", result.reasons)
            self.assertEqual(target.read_bytes(), before)

    def test_a_command_that_deletes_the_target_still_ends_with_it_restored(
        self,
    ) -> None:
        """Restoring a file that is no longer there is still restoring it.

        The snapshot is bytes the runner holds, not a handle to an inode, so a
        deleted target is recreated rather than reported as unrecoverable.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = self.tree(root, DELETING)
            before = target.read_bytes()

            result = probe_runner.measure(self.probe(), root)

            self.assertEqual(result.verdict, "match", result.reasons)
            self.assertTrue(target.is_file())
            self.assertEqual(target.read_bytes(), before)

    def test_a_command_that_cannot_be_started_is_refused_rather_than_raised(
        self,
    ) -> None:
        """A failure inside the window becomes a verdict, never an escape."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = self.tree(root, FAKE_SUITE)
            before = target.read_bytes()

            with mock.patch.object(
                probe_runner.subprocess, "Popen", side_effect=OSError("no fork")
            ):
                result = probe_runner.measure(self.probe(), root)

            self.assertEqual(result.verdict, "refused", result.reasons)
            self.assertIn("command-unrunnable", result.reasons[0])
            self.assertEqual(target.read_bytes(), before)

    def test_the_restore_preserves_the_target_s_mode(self) -> None:
        """`mkstemp` creates `0600`; a restore that shipped that would disarm a
        target the probe found executable."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = self.tree(root, FAKE_SUITE)
            target.chmod(0o755)
            before = target.read_bytes()

            result = probe_runner.measure(self.probe(), root)

            self.assertEqual(result.verdict, "match", result.reasons)
            self.assertEqual(stat.S_IMODE(target.stat().st_mode), 0o755)
            self.assertEqual(target.read_bytes(), before)

    def test_a_payload_inert_in_the_bytes_on_disk_is_refused_at_measurement(
        self,
    ) -> None:
        """The vacuous-probe rule, restated over what is written rather than read.

        `validate` reads the target with universal newlines, so on a CRLF file a
        multi-line payload can match there and match nothing in the bytes on
        disk. Refusing only in `validate` would let such a probe run its command
        twice against an unchanged file and report the result as a measurement.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / "target.txt"
            target.write_bytes(b"GUARD\r\nRED\r\n")
            (root / "fake_suite.py").write_text(FAKE_SUITE, encoding="utf-8")
            before = target.read_bytes()
            probe = self.probe(payload_old="GUARD\nRED\n")

            self.assertEqual(probe_runner.validate(probe, root), [])
            result = probe_runner.measure(probe, root)

            self.assertEqual(result.verdict, "refused", result.reasons)
            self.assertIn("payload-inert", result.reasons[0])
            self.assertIn("byte-identical on disk", result.reasons[0])
            self.assertEqual(target.read_bytes(), before)


class SignalledRunTests(unittest.TestCase):
    """A signal delivered while the target carries the runner's bytes.

    This is the audit's own evidence — `kill -TERM` left the target empty
    permanently — so it is measured on a real process rather than by calling a
    handler directly: installing the handler, delivering the signal to a process
    blocked inside `communicate`, and restoring before the process dies are
    three separate things, and only a real signal exercises all three. `SIGINT`
    is covered alongside `SIGTERM` because the rule is about the class, and an
    operator interrupting a probe run at the keyboard is the likelier member.
    """

    def spec(self, root: Path, suite: str = HANGING_WHEN_MUTATED) -> Path:
        (root / "target.txt").write_text(TARGET, encoding="utf-8")
        (root / "fake_suite.sh").write_text(suite, encoding="utf-8")
        path = root / "probes.json"
        path.write_text(
            json.dumps(
                {
                    "probes": [
                        {
                            "probe_id": "P",
                            "target_path": "target.txt",
                            "payload_old": "GUARD\n",
                            "payload_new": "",
                            "command": HANGING_COMMAND,
                            "predicted_reddened_tests": ["test_guard_present"],
                        }
                    ]
                }
            ),
            encoding="utf-8",
        )
        return path

    def launch(self, spec: Path, root: Path) -> subprocess.Popen[str]:
        return subprocess.Popen(
            [sys.executable, str(RUNNER), "--spec", str(spec), "--root", str(root)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

    def wait_for_the_group_to_die(self, group: int, bound: float = 2.0) -> bool:
        """Whether the command's process group stops existing within `bound`.

        Signal 0 is the existence probe. A zombie still answers it, so this
        polls rather than asserting once: the runner reaps the leader itself,
        and a child reparented to init is reaped a moment later. What it must
        never report is a group that is still there after `bound` — that is a
        `SIGKILL` that never landed.
        """
        deadline = time.monotonic() + bound
        while time.monotonic() < deadline:
            try:
                os.killpg(group, 0)
            except OSError:
                return True
            time.sleep(0.02)
        return False

    def sleep_until(self, moment: float) -> None:
        remaining = moment - time.monotonic()
        if remaining > 0:
            time.sleep(remaining)

    def wait_for_the_window(self, root: Path, runner: subprocess.Popen[str]) -> None:
        """Block until the command reports the mutation is live on disk."""
        marker = root / "inside-window"
        deadline = time.monotonic() + HANG_SECONDS
        while time.monotonic() < deadline:
            if marker.exists():
                return
            if runner.poll() is not None:
                break
            time.sleep(0.02)
        runner.kill()
        stdout, stderr = runner.communicate(timeout=HANG_SECONDS)
        self.fail(f"the mutation window never opened: {stdout}\n{stderr}")

    def test_a_signal_inside_the_mutation_window_leaves_the_target_byte_identical(
        self,
    ) -> None:
        for number in (signal.SIGTERM, signal.SIGINT):
            with (
                self.subTest(signal=number),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory)
                spec = self.spec(root)
                target = root / "target.txt"
                before = target.read_bytes()
                runner = self.launch(spec, root)

                self.wait_for_the_window(root, runner)
                # The window is provably open: the target on disk is not what it
                # was, so a runner that exits without restoring destroys it.
                self.assertNotEqual(target.read_bytes(), before)
                os.kill(runner.pid, number)
                runner.communicate(timeout=HANG_SECONDS)

                self.assertEqual(target.read_bytes(), before)
                self.assertNotEqual(runner.returncode, 0)

    def test_a_command_still_alive_at_close_cannot_outlive_the_restore(self) -> None:
        """The ordering inside `close()`, measured instead of only stated.

        The module says stopping the command before restoring is load-bearing,
        "because a command that writes to the target itself must not be alive to
        overwrite the restore" — and nothing measured it: replacing the body of
        `_stop_command` with `return` left every other test in this file green,
        while the invariant really broke.

        So this command announces the window is open and only *then*, after a
        delay, writes to the target and lingers. The signal arrives while it is
        still sleeping, which puts a live writer and the restore in the exact
        race the ordering exists to settle. Both halves of stopping it are
        asserted, because a `SIGKILL` aimed at the shell alone would leave the
        `sleep` it forked running: the target must still hold the snapshot's
        bytes past the moment the command would have written them, and the
        command's whole process group must be gone.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            spec = self.spec(root, CLOBBERING_AFTER_A_DELAY)
            target = root / "target.txt"
            before = target.read_bytes()
            runner = self.launch(spec, root)
            group: int | None = None
            try:
                self.wait_for_the_window(root, runner)
                opened = time.monotonic()
                group = int((root / "command-group").read_text(encoding="utf-8"))
                # The window is provably open and the command provably alive:
                # the target is not what it was, and the write is still ahead.
                self.assertNotEqual(target.read_bytes(), before)

                os.kill(runner.pid, signal.SIGTERM)
                runner.communicate(timeout=GROUP_LINGER_SECONDS)

                # Past the moment a surviving command would have clobbered it.
                self.sleep_until(opened + CLOBBER_DELAY_SECONDS + 0.4)
                self.assertEqual(target.read_bytes(), before)
                self.assertTrue(
                    self.wait_for_the_group_to_die(group),
                    "the command's process group outlived the restore",
                )
                self.assertNotEqual(runner.returncode, 0)
            finally:
                if group is not None:
                    with contextlib.suppress(OSError):
                        os.killpg(group, signal.SIGKILL)


class SignalDuringCloseTests(unittest.TestCase):
    """Two members of the class no *real* second signal can be scheduled into.

    Both intervals are about a millisecond wide — `close()`'s own body, and
    `_atomic_write`'s gap between `mkstemp` and `os.replace` — so a second `kill`
    from the test process lands inside one by luck, and a test that passes by
    luck guards nothing. The signal is therefore delivered at the seam a real one
    would interrupt, through `_on_signal` itself rather than a stand-in for it,
    and `_deliver` is replaced by a recorder because the shipped one ends the
    process, which is precisely why neither ending can be observed afterwards.

    What is asserted is the invariant in the only form that survives that
    substitution: at every moment this window re-raises a signal — the moment the
    process would die — the tree already holds nothing the runner put there.
    Asserting the tree at the *end* instead would pass either way, since a test
    process that keeps running always reaches the restore eventually.
    """

    def window(self, root: Path) -> tuple[probe_runner._MutationWindow, Path, bytes]:
        target = root / "target.txt"
        target.write_text(TARGET, encoding="utf-8")
        snapshot = target.read_bytes()
        mode = stat.S_IMODE(target.stat().st_mode)
        return probe_runner._MutationWindow(target, snapshot, mode), target, snapshot

    def test_a_second_signal_inside_the_close_is_delivered_after_the_restore(
        self,
    ) -> None:
        """The re-entrant signal waits for the restore rather than racing it.

        With one flag set on entry, `close()` reads as *closed* from the instant
        it starts, so a signal arriving during `_stop_command` — which blocks for
        up to `_SIGNAL_REAP_SECONDS` — restored the default disposition and
        killed the process while the restore was still in flight. Since the
        mutation is written to a temporary and only then renamed, dying there
        leaves the mutated bytes on the target: CR-09's outcome, one signal
        deeper.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            window, target, snapshot = self.window(root)
            probe_runner._atomic_write(target, MUTATED, window.mode, window)
            self.assertEqual(target.read_bytes(), MUTATED)

            delivered: list[tuple[int, bytes]] = []
            arrived: list[int] = []

            def deliver(number: int) -> None:
                delivered.append((number, target.read_bytes()))

            def stop_command() -> None:
                # The second signal, at the point in `close()`'s body where a
                # real one would land: `_stop_command` is the part that blocks.
                if not arrived:
                    arrived.append(signal.SIGINT)
                    window._on_signal(signal.SIGINT, None)

            with (
                mock.patch.object(window, "_deliver", deliver),
                mock.patch.object(window, "_stop_command", stop_command),
            ):
                window._on_signal(signal.SIGTERM, None)

            self.assertEqual(arrived, [signal.SIGINT])
            self.assertEqual(
                [number for number, _ in delivered], [signal.SIGINT, signal.SIGTERM]
            )
            for number, seen in delivered:
                with self.subTest(signal=number):
                    self.assertEqual(seen, snapshot)
            self.assertEqual(target.read_bytes(), snapshot)

    def test_a_signal_between_mkstemp_and_replace_leaves_no_temporary_behind(
        self,
    ) -> None:
        """`_atomic_write`'s cleanup is unwinding-only, and a signal never unwinds.

        `except BaseException` covers every ending that returns through this
        frame; `_on_signal` ends the process inside the handler instead, so the
        temporary it was holding is a state the runner created and left. The
        target itself is untouched in that instant — the rename has not
        happened — which is why the assertion is about the directory, not the
        file.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            window, target, snapshot = self.window(root)

            def strays() -> list[str]:
                return sorted(
                    path.name for path in root.glob(f".{target.name}.*.probe")
                )

            delivered: list[tuple[int, list[str]]] = []

            def deliver(number: int) -> None:
                delivered.append((number, strays()))

            def fire(*_: object) -> None:
                window._on_signal(signal.SIGTERM, None)

            with (
                mock.patch.object(window, "_deliver", deliver),
                mock.patch.object(probe_runner.os, "replace", side_effect=fire),
            ):
                probe_runner._atomic_write(target, MUTATED, window.mode, window)

            self.assertEqual([number for number, _ in delivered], [signal.SIGTERM])
            self.assertEqual(delivered[0][1], [])
            self.assertEqual(strays(), [])
            self.assertEqual(target.read_bytes(), snapshot)


class BoundRationaleTests(unittest.TestCase):
    def rationale(self, name: str) -> str:
        """The attribute docstring following a module-level constant, or ''."""
        body = ast.parse(RUNNER.read_text(encoding="utf-8")).body
        for node, following in zip(body, body[1:], strict=False):
            named = isinstance(node, ast.Assign) and any(
                isinstance(target, ast.Name) and target.id == name
                for target in node.targets
            )
            if (
                named
                and isinstance(following, ast.Expr)
                and isinstance(following.value, ast.Constant)
                and isinstance(following.value.value, str)
            ):
                return following.value.value
        return ""

    def test_the_bound_is_not_shorter_than_this_repository_s_own_probe_commands(
        self,
    ) -> None:
        """A bound below the suite it must accommodate refuses honest probes."""
        self.assertGreaterEqual(
            probe_runner.COMMAND_TIMEOUT_SECONDS, SLOWEST_MEASURED_PROBE_SECONDS
        )

    def test_each_bound_carries_a_written_rationale(self) -> None:
        """`references/finding_guard.py` states why its 60 s is 60 s; so must these.

        A bare number invites the next reader to raise it, lower it, or delete
        it without knowing what it was measured against.
        """
        for name in (
            "COMMAND_TIMEOUT_SECONDS",
            "TERMINATION_GRACE_SECONDS",
            "_SIGNAL_REAP_SECONDS",
        ):
            with self.subTest(constant=name):
                self.assertGreaterEqual(len(self.rationale(name).split()), 20)


class SpecLoadingTests(unittest.TestCase):
    def load(self, root: Path, payload: object) -> probe_runner.Spec:
        path = root / "probes.json"
        path.write_text(json.dumps(payload), encoding="utf-8")
        return probe_runner.load_spec(path)

    def test_a_probe_missing_a_required_field_is_named(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)

            spec = self.load(root, {"probes": [{"probe_id": "P-1"}]})

            self.assertEqual(spec.probes, [])
            self.assertEqual(len(spec.errors), 1)
            self.assertIn("P-1: malformed spec; missing", spec.errors[0])
            self.assertIn("target_path", spec.errors[0])

    def test_a_non_list_prediction_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)

            spec = self.load(
                root,
                {
                    "probes": [
                        {
                            "probe_id": "P-2",
                            "target_path": "a",
                            "payload_old": "b",
                            "payload_new": "",
                            "command": "true",
                            "predicted_reddened_tests": "test_x",
                        }
                    ]
                },
            )

            self.assertEqual(spec.probes, [])
            self.assertIn("must be a list", spec.errors[0])

    def test_a_spec_that_is_not_an_object_with_probes_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)

            for payload in ([], {"probe": []}):
                with self.subTest(payload=payload):
                    spec = self.load(root, payload)

                    self.assertEqual(spec.probes, [])
                    self.assertIn("`probes` list", spec.errors[0])

    def test_an_unreadable_spec_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "probes.json"
            path.write_text("{not json", encoding="utf-8")

            spec = probe_runner.load_spec(path)

            self.assertEqual(spec.probes, [])
            self.assertIn("unreadable probe spec", spec.errors[0])

    def test_a_non_object_probe_entry_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)

            spec = self.load(root, {"probes": ["PROBE-1"]})

            self.assertEqual(spec.probes, [])
            self.assertIn("probe 0 is not an object", spec.errors[0])


class CommandLineTests(unittest.TestCase):
    def run_runner(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(ROOT / "tools" / "probe_runner.py"), *args],
            check=False,
            capture_output=True,
            text=True,
        )

    def test_a_card_specifying_no_probe_is_not_a_failure(self) -> None:
        """Most cards specify none; the runner is not a required step for them."""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "probes.json"
            path.write_text(json.dumps({"probes": []}), encoding="utf-8")

            result = self.run_runner("--spec", str(path), "--root", str(ROOT))

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("no probes specified", result.stdout)

    def test_validate_only_reports_the_measured_refusals_without_running(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "probes.json"
            path.write_text(
                json.dumps(
                    {
                        "probes": [
                            {
                                "probe_id": "PROBE-IMPL-1",
                                "target_path": GUARD_FILE,
                                "payload_old": shipped_location_check()
                                + TRAILING_PROSE,
                                "payload_new": "",
                                "command": "python3 -m unittest tests.test_finding_guard",
                                "predicted_reddened_tests": list(REAL_PREDICTION),
                            },
                            {
                                "probe_id": "PROBE-IMPL-1-EXEC",
                                "target_path": GUARD_FILE,
                                "payload_old": shipped_location_check(),
                                "payload_new": "",
                                "command": "python3 -m unittest tests.test_finding_guard",
                                "predicted_reddened_tests": list(REAL_PREDICTION),
                            },
                        ]
                    }
                ),
                encoding="utf-8",
            )

            result = self.run_runner(
                "--spec", str(path), "--root", str(ROOT), "--validate-only"
            )

            self.assertEqual(result.returncode, 1)
            self.assertIn("| `PROBE-IMPL-1` | refused |", result.stdout)
            self.assertIn("| `PROBE-IMPL-1-EXEC` | valid |", result.stdout)
            self.assertEqual(
                (ROOT / GUARD_FILE)
                .read_text(encoding="utf-8")
                .count(shipped_location_check()),
                1,
            )

    def test_a_root_that_is_not_a_directory_fails_loudly(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "probes.json"
            path.write_text(json.dumps({"probes": []}), encoding="utf-8")

            result = self.run_runner(
                "--spec", str(path), "--root", str(Path(directory) / "absent")
            )

            self.assertEqual(result.returncode, 1)
            self.assertIn("is not an existing directory", result.stderr)


class InProcessCommandLineTests(unittest.TestCase):
    """The same CLI surface, driven in-process so the assertions are observable.

    `CommandLineTests` above launches the runner as a real subprocess, which is
    the right shape wherever a real subprocess is what is being tested — but a
    coverage run cannot see inside one, so `main()` and `report()` scored as
    dead code while being exercised on every run. That is the distinction
    CLAUDE.md already records for the guard's `run_guard` and
    `run_guard_in_process`, reproduced here because `probe_runner` grew a CLI
    and never grew the second harness. Both shapes stay: the subprocess tests
    prove the shipped entry point runs, these prove what it prints and returns.
    """

    def run_in_process(self, *args: str) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with (
            mock.patch.object(sys, "argv", ["probe_runner.py", *args]),
            contextlib.redirect_stdout(out),
            contextlib.redirect_stderr(err),
        ):
            code = probe_runner.main()
        return code, out.getvalue(), err.getvalue()

    def spec_file(self, directory: str, payload: dict[str, object]) -> Path:
        path = Path(directory) / "probes.json"
        path.write_text(json.dumps(payload), encoding="utf-8")
        return path

    def test_an_empty_spec_prints_the_nothing_to_measure_line_and_succeeds(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = self.spec_file(directory, {"probes": []})

            code, stdout, _ = self.run_in_process(
                "--spec", str(path), "--root", str(ROOT)
            )

            self.assertEqual(code, 0)
            self.assertIn("no probes specified", stdout)

    def test_a_non_positive_timeout_is_refused_before_anything_is_read(self) -> None:
        """The bound is what bounds the mutation window, so `--timeout 0` is not
        a way to ask for an unbounded run — it is the one argument whose removal
        reinstates the exact defect CR-09 recorded."""
        with tempfile.TemporaryDirectory() as directory:
            path = self.spec_file(directory, {"probes": []})

            for value in ("0", "-1"):
                with self.subTest(timeout=value):
                    code, _, stderr = self.run_in_process(
                        "--spec", str(path), "--root", str(ROOT), "--timeout", value
                    )

                    self.assertEqual(code, 1)
                    self.assertIn("must be a positive number of seconds", stderr)

    def test_a_root_that_is_not_a_directory_returns_one_in_process(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = self.spec_file(directory, {"probes": []})

            code, _, stderr = self.run_in_process(
                "--spec", str(path), "--root", str(Path(directory) / "absent")
            )

            self.assertEqual(code, 1)
            self.assertIn("is not an existing directory", stderr)

    def test_a_refusal_renders_its_reason_in_the_table_and_returns_one(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = self.spec_file(
                directory,
                {
                    "probes": [
                        {
                            "probe_id": "PROBE-STALE",
                            "target_path": GUARD_FILE,
                            "payload_old": "a payload that is not in the file at all",
                            "payload_new": "",
                            "command": "python3 -m unittest tests.test_finding_guard",
                            "predicted_reddened_tests": list(REAL_PREDICTION),
                        }
                    ]
                },
            )

            code, stdout, _ = self.run_in_process(
                "--spec", str(path), "--root", str(ROOT), "--validate-only"
            )

            self.assertEqual(code, 1)
            self.assertIn("| `PROBE-STALE` | refused |", stdout)
            self.assertIn(
                "| Probe | Verdict | Reddened (set difference) | Detail |", stdout
            )

    def test_a_spec_error_reaches_stderr_and_fails_the_run(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "probes.json"
            path.write_text("{not json at all", encoding="utf-8")

            code, _, stderr = self.run_in_process(
                "--spec", str(path), "--root", str(ROOT)
            )

            self.assertEqual(code, 1)
            self.assertIn("ERROR:", stderr)

    def test_the_table_renders_a_reddened_set_and_an_em_dash_for_an_empty_one(
        self,
    ) -> None:
        """`report()` is the runner's whole output contract: a set difference per
        probe, never a count. An empty set must read as an em dash rather than as
        a blank cell that a reader could mistake for a missing measurement."""
        out = io.StringIO()
        results = [
            probe_runner.Result("PROBE-SET", "match", reddened=("test_b", "test_a")),
            probe_runner.Result("PROBE-GREEN", "green-control", ran="42"),
        ]
        # `report` short-circuits on an empty spec, so the spec must carry the
        # probes these results came from — otherwise the assertion would pass
        # against the "nothing to measure" line instead of against the table.
        measured = probe_runner.Probe(
            probe_id="PROBE-SET",
            target_path=GUARD_FILE,
            payload_old="x",
            payload_new="y",
            command="true",
            predicted=("test_a",),
        )
        with contextlib.redirect_stdout(out):
            probe_runner.report(results, probe_runner.Spec(probes=[measured]))
        rendered = out.getvalue()

        self.assertIn("| `PROBE-SET` | match | test_b, test_a |", rendered)
        self.assertIn("| `PROBE-GREEN` | green-control | — | ran=42 |", rendered)


if __name__ == "__main__":
    unittest.main()
