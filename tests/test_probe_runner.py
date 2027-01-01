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
import hashlib
import io
import json
import os
import re
import shutil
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


def node_test_files(root: Path) -> list[Path]:
    """Every Node test source under `root`, pruning what must never be read."""
    return probe_runner._test_files(root, probe_runner.is_node_test_path)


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
# from one whose command simply finished, and far enough above a Python
# interpreter's start-up that the *baseline* run of a fixture that hangs only
# when mutated cannot time out on a loaded machine and report a different —
# still correct — refusal than the test is asking about. That margin used to be
# bought by writing the hanging commands in `sh`; no probe command is a shell
# any more (`IV-06`), so it is bought with the bound instead.
TEST_BOUND_SECONDS = 3.0
# The slowest full-suite probe this repository has actually measured, at
# `ran=314`. The shipped bound is sized against it, and must never fall below
# it, or the runner would refuse the repository's own probes.
SLOWEST_MEASURED_PROBE_SECONDS = 105.0

# Hangs only once the mutation is on disk, and reports the window is open before
# it does. The whole-process-group rule this used to exercise by being `sh` —
# which forks its `sleep` — is exercised by `CLOBBERING_AFTER_A_DELAY` below,
# which starts a real grandchild of its own.
HANGING_WHEN_MUTATED = f"""import pathlib
import time

text = pathlib.Path("target.txt").read_text()
if "GUARD" in text:
    print("Ran 1 test")
else:
    pathlib.Path("inside-window").write_text(text)
    time.sleep({HANG_SECONDS:g})
    print("Ran 1 test")
"""
HANGING_COMMAND = f"{sys.executable} fake_suite.py"
# The audit's own wedged command (`sleep 10`), spelled the way the argv rule
# admits: the wedge is what the fixture is for, and `sleep` is not a test runner.
ALWAYS_HANGING_COMMAND = (
    f'{sys.executable} -c "import time; time.sleep({HANG_SECONDS:g})"'
)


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
# The command records its own PID and the parent resolves the process group from
# it with `os.getpgid`, because an external `ps` is not available in every
# sandbox. The PID is recorded before the marker, so a test that sees the marker
# can always resolve the live group.
#
# It also starts a grandchild that outlives it. That is the half of the rule the
# shell used to supply for free (`sh` forks its `sleep`): with the command no
# longer a shell, a `SIGKILL` aimed at the pid the runner holds would still leave
# this one running, so the group is what has to die.
CLOBBERING_AFTER_A_DELAY = f"""import os
import pathlib
import subprocess
import sys
import time

text = pathlib.Path("target.txt").read_text()
if "GUARD" in text:
    print("Ran 1 test")
else:
    pathlib.Path("command-pid").write_text(str(os.getpid()))
    subprocess.Popen(
        [sys.executable, "-c", "import time; time.sleep({GROUP_LINGER_SECONDS:g})"]
    )
    pathlib.Path("inside-window").write_text(text)
    time.sleep({CLOBBER_DELAY_SECONDS:g})
    pathlib.Path("target.txt").write_text("CLOBBERED BY A SURVIVING CHILD\\n")
    time.sleep({GROUP_LINGER_SECONDS:g})
    print("Ran 1 test")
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


# Destroys the directory its own target lives in, on the mutated run only, so the
# restore has nowhere to write it back to. A real restore failure, caused the way
# the guide's edge case names — the file went away rather than turning read-only.
DESTROYS_ITS_DIRECTORY = """import pathlib
import shutil

if "GUARD" in pathlib.Path("sub/target.txt").read_text():
    print("Ran 1 test")
else:
    shutil.rmtree("sub")
    print("FAIL: test_guard_present (fake.Suite.test_guard_present)")
    print("Ran 1 test")
"""

# The complement `IV-04` names, and the half that had no coverage at all: the
# directory goes during the **baseline** run, before any mutation exists. The
# baseline still collects, so the runner reaches its own write and the write is
# what fails — `mutation-failed:` measured inside the window, with the target
# already gone. That refusal used to be returned straight out of the window, so
# the wreckage was never read back: no `tree-left-mutated:`, and the next probe
# measured against the corrupted tree and printed as `green-control`.
DESTROYS_ITS_DIRECTORY_ON_THE_BASELINE = """import pathlib
import shutil

print("Ran 1 test")
if "GUARD" in pathlib.Path("sub/target.txt").read_text():
    shutil.rmtree("sub")
"""

# The same destruction one step earlier, where the run never reports a suite at
# all. The refusal measured inside the window is `baseline-uncollected:`, whose
# message used to assert `carries no probe mutation` about a file it had just
# watched be deleted.
DESTROYS_ITS_DIRECTORY_BEFORE_COLLECTING = """import shutil

shutil.rmtree("sub")
"""

# Copies the target out of the tree while the run is in flight. The audit read
# the escape this way — "copies taken during the window show the out-of-root file
# was rewritten" — because the runner restores what it mutated, so the file is
# byte-identical again by the time anyone can look at it. It is an admissible
# command on purpose: what must refuse this probe is containment, and a command
# the argv rule turned away would prove nothing about the target path.
COPY_OUT_OF_THE_WINDOW = (
    sys.executable + " -c \"import shutil; shutil.copyfile('{path}', 'escaped-copy')\""
)


def run_main_in_process(*args: str) -> tuple[int, str, str]:
    """`main()` with its argv, stdout and stderr captured in this process.

    The subprocess harness below is still the right shape for asserting that the
    shipped entry point runs; this one is what lets an assertion read the table
    and the exit code, and what lets a test patch something inside the runner —
    a `patch.object` made in this process never reaches a real subprocess.
    """
    out, err = io.StringIO(), io.StringIO()
    with (
        mock.patch.object(sys, "argv", ["probe_runner.py", *args]),
        contextlib.redirect_stdout(out),
        contextlib.redirect_stderr(err),
    ):
        code = probe_runner.main()
    return code, out.getvalue(), err.getvalue()


def leading_literal(node: ast.AST) -> str | None:
    """The literal text a string node starts with, f-string or not.

    Shared by the two vocabulary sweeps below — the refusal codes and the
    classification's reasons — because both ask the same question of the shipped
    file, and a second implementation of it would be a second answer.
    """
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.JoinedStr) and node.values:
        first = node.values[0]
        if isinstance(first, ast.Constant) and isinstance(first.value, str):
            return first.value
    return None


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


class ContainmentTests(unittest.TestCase):
    """`CR-08`: the containment the module docstring declared and never had.

    The escape was measured, not theorised: `--root pr/root` with specs naming
    `../outside/victim.txt` and an absolute path returned `green-control` twice
    and exit 0, and copies taken during the window showed the out-of-root file
    rewritten. The cases below are the class rather than that one input — four
    ways a path reads as being under a root it is not, and the last of them, a
    symlinked *parent directory*, is one the shipped `is_symlink()` rule could
    never have caught because the leaf is a perfectly ordinary file.

    The two controls matter as much: a symlinked root and a relative root must
    still be usable, or the fix would be "refuse everything", which no escape
    test can tell from containment.
    """

    def tree(self, base: Path) -> tuple[Path, Path]:
        """`base/root` is what the runner is given; `base/outside` is off-limits."""
        root = base / "root"
        outside = base / "outside"
        root.mkdir()
        outside.mkdir()
        (root / "target.txt").write_text(TARGET, encoding="utf-8")
        (root / "fake_suite.py").write_text(FAKE_SUITE, encoding="utf-8")
        (outside / "victim.txt").write_text(TARGET, encoding="utf-8")
        (root / "escape.txt").symlink_to(outside / "victim.txt")
        (root / "away").symlink_to(outside)
        return root, outside / "victim.txt"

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

    def test_a_target_outside_the_root_is_refused_before_anything_is_written(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root, victim = self.tree(Path(directory))
            before = victim.read_bytes()

            for name, path in (
                ("a parent-directory segment", "../outside/victim.txt"),
                ("an absolute path", str(victim)),
                ("a symlink at the leaf", "escape.txt"),
                ("a symlink at a parent directory", "away/victim.txt"),
            ):
                with self.subTest(case=name, target=path):
                    reasons = probe_runner.validate(self.probe(target_path=path), root)

                    self.assertEqual(len(reasons), 1, reasons)
                    self.assertIn("target-outside-root", reasons[0])
                    # The reason names where the path really lands, not the
                    # in-root spelling the spec used to get there.
                    self.assertIn(str(victim.resolve()), reasons[0])
                    self.assertEqual(victim.read_bytes(), before)

    def test_a_symlinked_or_relative_root_is_not_treated_as_an_escape(self) -> None:
        """The control: both sides resolve, so a legitimate root still works.

        A root reached through a symlink is not an exotic case — every temporary
        directory in this file is one on macOS, where `/var` is `/private/var`.
        Comparing an unresolved root against a resolved target would refuse
        every probe in this suite.
        """
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            root, _ = self.tree(base)
            (base / "link-to-root").symlink_to(root)

            with self.subTest(root="reached through a symlink"):
                self.assertEqual(
                    probe_runner.validate(self.probe(), base / "link-to-root"), []
                )

            with self.subTest(root="relative"), contextlib.chdir(base):
                self.assertEqual(probe_runner.validate(self.probe(), Path("root")), [])

    def test_measure_refuses_an_out_of_root_target_without_writing_to_it(self) -> None:
        """Containment lives where the write happens, not only where it is validated.

        `execute` validates first, so this is the second answer to the same
        question — and it is the one that holds for every caller that reaches
        `measure` directly, which is how the whole `MutationWindowTests` class
        above drives the runner.
        """
        with tempfile.TemporaryDirectory() as directory:
            root, victim = self.tree(Path(directory))
            before = victim.read_bytes()

            result = probe_runner.measure(
                self.probe(
                    target_path="../outside/victim.txt",
                    command=COPY_OUT_OF_THE_WINDOW.format(path="../outside/victim.txt"),
                ),
                root,
            )

            self.assertEqual(result.verdict, "refused", result.reasons)
            self.assertIn("target-outside-root", result.reasons[0])
            # Nothing ran, so nothing observed the file mid-window either.
            self.assertFalse((root / "escaped-copy").exists())
            self.assertEqual(victim.read_bytes(), before)

    def test_a_spec_naming_a_file_outside_the_root_never_runs_its_command(self) -> None:
        """End to end, with the observable taken inside the window.

        The file is byte-identical after the run whether or not containment
        holds — the runner restores what it mutates — so "the victim is
        unchanged" cannot be the assertion that fails. The copy the command
        takes *while the mutation is live* is the one that can, which is exactly
        how the audit observed the escape.
        """
        with tempfile.TemporaryDirectory() as directory:
            root, victim = self.tree(Path(directory))
            before = victim.read_bytes()
            spec = root / "probes.json"
            spec.write_text(
                json.dumps(
                    {
                        "probes": [
                            {
                                "probe_id": "PROBE-ESCAPE",
                                "target_path": "../outside/victim.txt",
                                "payload_old": "GUARD\n",
                                "payload_new": "",
                                "command": COPY_OUT_OF_THE_WINDOW.format(
                                    path="../outside/victim.txt"
                                ),
                                "predicted_reddened_tests": [],
                                "green_control": "the victim has no tests at all",
                            }
                        ]
                    }
                ),
                encoding="utf-8",
            )

            code, stdout, _ = run_main_in_process(
                "--spec", str(spec), "--root", str(root)
            )

            self.assertEqual(code, 1)
            self.assertIn("| `PROBE-ESCAPE` | refused |", stdout)
            self.assertIn("target-outside-root", stdout)
            self.assertFalse((root / "escaped-copy").exists())
            self.assertEqual(victim.read_bytes(), before)


class CommandAdmissionTests(unittest.TestCase):
    """`IV-06`: the command field crosses the same boundary the target does.

    The measured escape is the first test, verbatim: `echo owned > <tmp>/escaped
    ; echo ran` returned no refusal and wrote a file outside `--root`, while the
    snapshot/restore covers exactly one target path — so nothing the command did
    elsewhere was recoverable. The rest of the class is the class rather than
    that one input: a program that needs no metacharacter at all, a command that
    cannot be lexed, and the two controls without which "refuse everything" would
    satisfy every assertion above it — the interpreters a probe legitimately
    starts, and an operator that is quoted and therefore text.
    """

    def tree(self, root: Path) -> Path:
        target = root / "target.txt"
        target.write_text(TARGET, encoding="utf-8")
        (root / "fake_suite.py").write_text(FAKE_SUITE, encoding="utf-8")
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

    def test_the_measured_escape_is_refused_and_writes_nothing(self) -> None:
        """The finding's own reproduction, at each level it crossed unchecked."""
        with (
            tempfile.TemporaryDirectory() as directory,
            tempfile.TemporaryDirectory() as elsewhere,
        ):
            root = Path(directory)
            target = self.tree(root)
            before = target.read_bytes()
            escaped = Path(elsewhere) / "escaped.txt"
            command = f"echo owned > {escaped} ; echo ran"

            run = probe_runner._run(command, root)
            reasons = probe_runner.validate(self.probe(command=command), root)
            result = probe_runner.measure(self.probe(command=command), root)

            self.assertIn("command-refused", run.error)
            self.assertEqual(run.output, "")
            self.assertEqual(len(reasons), 1, reasons)
            self.assertIn("command-refused", reasons[0])
            self.assertEqual(result.verdict, "refused", result.reasons)
            self.assertIn("command-refused", result.reasons[0])
            # The substance of the finding: the write landed outside a root the
            # target path could never have named, where no restore covers it.
            self.assertFalse(escaped.exists())
            self.assertEqual(target.read_bytes(), before)

    def test_a_program_that_is_not_a_test_runner_is_refused(self) -> None:
        """No metacharacter is needed for the damage, so none is used here.

        `rm -rf <path>` is an argument list already: dropping the shell without
        also constraining the first word would have left it running with the
        integrator's own privileges.
        """
        with (
            tempfile.TemporaryDirectory() as directory,
            tempfile.TemporaryDirectory() as elsewhere,
        ):
            root = Path(directory)
            self.tree(root)
            victim = Path(elsewhere) / "victim.txt"
            victim.write_text("KEEP\n", encoding="utf-8")

            result = probe_runner.measure(self.probe(command=f"rm -rf {victim}"), root)

            self.assertEqual(result.verdict, "refused", result.reasons)
            self.assertIn("command-refused", result.reasons[0])
            self.assertIn("test runners", result.reasons[0])
            self.assertTrue(victim.is_file())

    def test_a_command_that_cannot_be_lexed_is_refused(self) -> None:
        """A shell would have failed to parse it; so does the rule that replaced
        the shell, and without starting anything."""
        refusal, segments = probe_runner.command_argv(UNTERMINATED_QUOTE)

        self.assertIn("command-refused", refusal)
        self.assertEqual(segments, ())

    def test_the_interpreters_a_probe_may_start_are_admitted(self) -> None:
        """The control. Without it, "refuse everything" passes every test above.

        The basename is what is matched, with a trailing version stripped, so a
        venv's `python`, the `python3` this repository's own probes are written
        with, and the absolute `sys.executable` every fixture in this file uses
        are one entry rather than three.
        """
        for command in (
            f"{sys.executable} -m unittest tests.test_probe_runner",
            "python3 -m unittest tests.test_finding_guard",
            "/opt/homebrew/bin/python3.14 fake_suite.py",
            "node --test test/",
            "npm run test",
            "npx tsc",
            "pytest -q",
            "swift test",
            "xcrun xcodebuild test -scheme Demo",
        ):
            with self.subTest(admitted=command):
                self.assertEqual(probe_runner.command_refusal(command), "")

        for command in ("sh destroy.sh", "bash -c ls", "sleep 10", "true", "cat x"):
            with self.subTest(refused=command):
                self.assertIn("command-refused", probe_runner.command_refusal(command))

        self.assertIn(
            "command-refused", probe_runner.command_refusal("swift test; rm target")
        )

    def test_an_unquoted_operator_is_refused_from_an_admitted_interpreter_too(
        self,
    ) -> None:
        """The allowlist and the operator rule are two halves, both load-bearing.

        Every command here names a program a probe may legitimately start, and
        every one of them still does something the argv rule cannot express. The
        allowlist alone would admit them; argv execution alone would turn the
        operator into an argument that quietly does nothing at all, which is a
        probe reporting a measurement of something other than what it says.
        """
        for command in (
            f"{sys.executable} fake_suite.py > escaped",
            f"{sys.executable} fake_suite.py | tee escaped",
            f"{sys.executable} fake_suite.py ; rm -rf escaped",
            f"{sys.executable} -c $(echo pass)",
        ):
            with self.subTest(refused=command):
                self.assertIn("command-refused", probe_runner.command_refusal(command))

    def test_a_quoted_operator_is_an_argument_rather_than_an_operator(self) -> None:
        """The other control: quoting is respected, so a probe whose command line
        legitimately contains `;` or `>` inside an argument is not refused for
        containing text."""
        command = sys.executable + " -c \"print('a; b > c && d')\""

        refusal, segments = probe_runner.command_argv(command)

        self.assertEqual(refusal, "")
        self.assertEqual(len(segments), 1)
        self.assertEqual(segments[0][-1], "print('a; b > c && d')")

    def chain(self, root: Path, first_exit: int) -> str:
        (root / "first.py").write_text(
            "import pathlib\n"
            "import sys\n\n"
            'pathlib.Path("first-ran").write_text("x")\n'
            'print("Ran 1 test")\n'
            f"sys.exit({first_exit})\n",
            encoding="utf-8",
        )
        (root / "second.py").write_text(
            "import pathlib\n\n"
            'pathlib.Path("second-ran").write_text("x")\n'
            'print("Ran 2 tests")\n',
            encoding="utf-8",
        )
        return f"{sys.executable} first.py && {sys.executable} second.py"

    def test_an_and_chain_runs_in_order_and_stops_at_the_first_failure(self) -> None:
        """The one named exception, measured on both of its halves.

        `&&` survives as sequencing rather than as a shell: the second command
        runs only when the first succeeded, and what the classification reads is
        the concatenation — which is why `reported_test_count` sums the
        `Ran N tests` lines instead of reading the first one.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)

            run = probe_runner._run(self.chain(root, 0), root)

            self.assertEqual(run.error, "")
            self.assertTrue((root / "first-ran").exists())
            self.assertTrue((root / "second-ran").exists())
            self.assertEqual(probe_runner.reported_test_count(run.output), 3)

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)

            run = probe_runner._run(self.chain(root, 1), root)

            self.assertEqual(run.error, "")
            self.assertTrue((root / "first-ran").exists())
            self.assertFalse((root / "second-ran").exists())
            self.assertEqual(probe_runner.reported_test_count(run.output), 1)

    def test_a_chain_is_bounded_as_a_whole_rather_than_per_segment(self) -> None:
        """The bound bounds the mutation window, so a chain must not renew it.

        Two segments that each fit inside the bound and together do not: a runner
        handing the full timeout to every segment would report a measurement long
        after the window's own bound had passed.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            half = (
                f'{sys.executable} -c "import time; time.sleep({TEST_BOUND_SECONDS:g})"'
            )

            started = time.monotonic()
            run = probe_runner._run(
                f"{half} && {half}", root, timeout=TEST_BOUND_SECONDS
            )
            elapsed = time.monotonic() - started

            self.assertIn("command-timeout", run.error)
            self.assertLess(elapsed, TEST_BOUND_SECONDS * 2)

    def test_validate_only_refuses_an_inadmissible_command_without_running_it(
        self,
    ) -> None:
        """The DoD's reachability clause: this is not only an execution refusal.

        A spec whose command may not be started is reported by `--validate-only`,
        before a snapshot is taken or a byte is written.
        """
        with (
            tempfile.TemporaryDirectory() as directory,
            tempfile.TemporaryDirectory() as elsewhere,
        ):
            root = Path(directory)
            target = self.tree(root)
            before = target.read_bytes()
            escaped = Path(elsewhere) / "escaped.txt"
            spec = root / "probes.json"
            spec.write_text(
                json.dumps(
                    {
                        "probes": [
                            {
                                "probe_id": "PROBE-COMMAND",
                                "target_path": "target.txt",
                                "payload_old": "GUARD\n",
                                "payload_new": "",
                                "command": f"echo owned > {escaped} ; echo ran",
                                "predicted_reddened_tests": ["test_guard_present"],
                            }
                        ]
                    }
                ),
                encoding="utf-8",
            )

            code, stdout, _ = run_main_in_process(
                "--spec", str(spec), "--root", str(root), "--validate-only"
            )

            self.assertEqual(code, 1)
            self.assertIn("| `PROBE-COMMAND` | refused |", stdout)
            self.assertIn("command-refused", stdout)
            self.assertFalse(escaped.exists())
            self.assertEqual(target.read_bytes(), before)


class PhpUnitProbeTests(unittest.TestCase):
    def phpunit(
        self, root: Path, body: str, relative: str = "vendor/bin/phpunit"
    ) -> Path:
        executable = root / relative
        executable.parent.mkdir(parents=True, exist_ok=True)
        executable.write_text(f"#!{sys.executable}\n{body}", encoding="utf-8")
        executable.chmod(0o755)
        return executable

    def test_phpunit_prediction_skips_the_python_and_node_inventory(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.phpunit(root, "print('OK (1 test, 1 assertion)')\n")
            target = root / "source.php"
            target.write_text("VALUE = 1\n", encoding="utf-8")
            vendored_node_test = root / "vendor/cache/choices.test.js"
            vendored_node_test.parent.mkdir(parents=True)
            vendored_node_test.write_text(
                "const test = require('node:test');\n"
                "test('vendored title', () => {});\n",
                encoding="utf-8",
            )
            phpunit_probe = probe_runner.Probe(
                probe_id="P-PHPUNIT-INVENTORY",
                target_path="source.php",
                payload_old="VALUE = 1\n",
                payload_new="VALUE = 2\n",
                command="vendor/bin/phpunit",
                predicted=("ATest::testF",),
            )
            python_probe = probe_runner.Probe(
                probe_id="P-PYTHON-INVENTORY",
                target_path="source.php",
                payload_old="VALUE = 1\n",
                payload_new="VALUE = 2\n",
                command="python3 -m unittest",
                predicted=("tests.test_missing.Case.test_absent",),
            )

            self.assertEqual(probe_runner.test_inventory(root), {"vendored title"})
            self.assertEqual(probe_runner.validate(phpunit_probe, root), [])
            self.assertEqual(
                probe_runner.validate(python_probe, root),
                [
                    "predicted-test-unknown: tests.test_missing.Case.test_absent "
                    "names no test this repository declares — no Python `test_*` "
                    "method under tests/, no `node:test` title in a file "
                    "`node --test` collects, and no XCTest declaration in an "
                    "inventoried Swift test source; the prediction describes code "
                    "that has since been revised"
                ],
            )

    def test_phpunit_command_forms_are_admitted_and_other_php_programs_refused(
        self,
    ) -> None:
        cases = (
            (
                "./lib/vendor/bin/phpunit -c phpunit-mobile.xml --no-coverage",
                (
                    (
                        "./lib/vendor/bin/phpunit",
                        "-c",
                        "phpunit-mobile.xml",
                        "--no-coverage",
                    ),
                ),
            ),
            (
                "php -d display_errors=stderr ./lib/vendor/bin/phpunit -c phpunit-mobile.xml --no-coverage",
                (
                    (
                        "php",
                        "-d",
                        "display_errors=stderr",
                        "./lib/vendor/bin/phpunit",
                        "-c",
                        "phpunit-mobile.xml",
                        "--no-coverage",
                    ),
                ),
            ),
            (
                "/usr/local/opt/php@8.2/bin/php -d display_errors=stderr ./lib/vendor/bin/phpunit -c phpunit-mobile.xml --no-coverage",
                (
                    (
                        "/usr/local/opt/php@8.2/bin/php",
                        "-d",
                        "display_errors=stderr",
                        "./lib/vendor/bin/phpunit",
                        "-c",
                        "phpunit-mobile.xml",
                        "--no-coverage",
                    ),
                ),
            ),
            (
                "php8.5 -d display_errors=stderr ./lib/vendor/bin/phpunit -c phpunit-mobile.xml --no-coverage",
                (
                    (
                        "php8.5",
                        "-d",
                        "display_errors=stderr",
                        "./lib/vendor/bin/phpunit",
                        "-c",
                        "phpunit-mobile.xml",
                        "--no-coverage",
                    ),
                ),
            ),
        )
        for command, expected in cases:
            with self.subTest(command=command):
                refusal, segments = probe_runner.command_argv(command)
                self.assertEqual(refusal, "")
                self.assertEqual(segments, expected)

        exact = probe_runner.command_argv(
            "/usr/local/opt/php@8.2/bin/php -d display_errors=stderr ./lib/vendor/bin/phpunit -c phpunit-mobile.xml --no-coverage"
        )[1][0]
        self.assertEqual(probe_runner._phpunit_script_index(exact), 3)

        for command in (
            "php -r 'echo 1;'",
            "php -f ./lib/vendor/bin/phpunit",
            "notphp ./lib/vendor/bin/phpunit",
            "php composer install",
            "php ./scripts/generic.php",
            "php -c php.ini ./lib/vendor/bin/phpunit",
            "php /tmp/lib/vendor/bin/phpunit",
            "php -d missing-value ./lib/vendor/bin/phpunit",
            "php ./lib/vendor/bin/phpunit && echo done",
            "phpunit --version",
        ):
            with self.subTest(refused=command):
                self.assertIn("command-refused", probe_runner.command_refusal(command))

    def test_a_step_without_a_summary_does_not_hide_the_suite_that_ran(self) -> None:
        setup = probe_runner._RunStep(("python3", "-c", "pass"), "", 0)
        unit = probe_runner._RunStep(
            ("python3", "-m", "unittest"), "Ran 3 tests in 0.1s\n\nOK\n", 0
        )
        phpunit = probe_runner._RunStep(
            ("vendor/bin/phpunit",), "OK (5 tests, 9 assertions)\n", 0
        )
        for steps, expected in (
            ((setup, unit), 3),
            ((setup, phpunit), 5),
            ((setup, phpunit, unit), 8),
            ((setup,), None),
        ):
            with self.subTest(steps=[step.argv for step in steps]):
                run = probe_runner.Run(
                    "".join(step.output for step in steps), steps=steps
                )
                self.assertEqual(probe_runner.reported_test_count(run), expected)

    def test_phpunit_summary_forms_and_uncollected_cases(self) -> None:
        self.assertEqual(
            probe_runner.reported_test_count("OK (7 tests, 19 assertions)"), 7
        )
        self.assertEqual(
            probe_runner.reported_test_count("Tests: 4, Assertions: 9, Failures: 1"),
            4,
        )
        for output, expected in (
            ("PHPUnit output without a summary", None),
            ("OK (0 tests, 0 assertions)", 0),
            (
                "OK (7 tests, 19 assertions)\nTests: 4, Assertions: 9, Failures: 1",
                None,
            ),
        ):
            with self.subTest(output=output):
                self.assertEqual(probe_runner.reported_test_count(output), expected)
                if expected in {None, 0}:
                    self.assertTrue(probe_runner.uncollected_reason(output))

    def test_phpunit_failures_keep_class_method_and_data_set_identity(self) -> None:
        output = (
            "1) App\\Tests\\CartTest::testTotal\n"
            "2) App\\Tests\\CartTest::testPrice with data set #0 (1.5)\n"
            '3) App\\Tests\\CartTest::testDiscount with data set "empty cart" '
            "('during')\n"
        )
        self.assertEqual(
            probe_runner.failing_test_identities(output),
            {
                "App\\Tests\\CartTest::testTotal",
                "App\\Tests\\CartTest::testPrice with data set #0",
                'App\\Tests\\CartTest::testDiscount with data set "empty cart"',
            },
        )

    def test_legacy_method_name_keeps_phpunit_data_set_identity(self) -> None:
        price = "Tests\\Unit\\PriceTest::testRounds with data set #0 (1.5)"
        tax = "Tests\\Unit\\TaxTest::testApplies with data set #3 (2.5)"
        dotted_key = 'Tests\\Unit\\PriceTest::testRounds with data set "v1.2" (1.5)'

        self.assertNotEqual(
            probe_runner.method_name(price), probe_runner.method_name(tax)
        )
        self.assertEqual(probe_runner.method_name(price), "testRounds with data set #0")
        self.assertEqual(
            probe_runner.method_name("testRounds"),
            probe_runner.method_name("Tests\\Unit\\PriceTest::testRounds"),
        )
        self.assertEqual(
            probe_runner.method_name("testRounds with data set #0 (2.5)"),
            probe_runner.method_name(price),
        )
        self.assertNotEqual(
            probe_runner.method_name("testRounds"), probe_runner.method_name(price)
        )
        self.assertNotEqual(
            probe_runner.method_name(dotted_key),
            probe_runner.method_name(
                'Tests\\Unit\\PriceTest::testRounds with data set "v1.3" (1.5)'
            ),
        )
        self.assertEqual(
            probe_runner.method_name(dotted_key),
            'testRounds with data set "v1.2"',
        )
        self.assertEqual(
            probe_runner.method_name(
                "Tests\\Unit\\PriceTest::testRounds with data set unsupported"
            ),
            "testRounds with data set unsupported",
        )
        self.assertEqual(probe_runner.method_name("tests.test_x.Case.test_y"), "test_y")

    def test_phpunit_and_chains_retain_each_summary_and_exit_status(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.phpunit(
                root,
                "import sys\n"
                "count = int(sys.argv[1])\n"
                "print(f'OK ({count} tests, {count * 2} assertions)')\n",
                "one/vendor/bin/phpunit",
            )
            self.phpunit(
                root,
                "import sys\n"
                "count = int(sys.argv[1])\n"
                "print(f'OK ({count} tests, {count * 2} assertions)')\n",
                "two/vendor/bin/phpunit",
            )
            command = "one/vendor/bin/phpunit 2 && two/vendor/bin/phpunit 3"

            run = probe_runner._run(command, root)

            self.assertEqual(run.error, "")
            self.assertEqual(run.returncodes, (0, 0))
            self.assertEqual(probe_runner.reported_test_count(run), 5)

    def test_phpunit_chain_refuses_a_step_without_its_own_summary(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.phpunit(
                root,
                "print('OK (2 tests, 4 assertions)')\n",
                "one/vendor/bin/phpunit",
            )
            self.phpunit(root, "print('no summary')\n", "two/vendor/bin/phpunit")

            run = probe_runner._run(
                "one/vendor/bin/phpunit && two/vendor/bin/phpunit", root
            )

            self.assertIsNone(probe_runner.reported_test_count(run))
            self.assertTrue(probe_runner.uncollected_reason(run))

    def test_phpunit_exit_status_disagreement_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.phpunit(
                root,
                "import sys\nprint('OK (1 test, 1 assertion)')\nsys.exit(1)\n",
            )

            run = probe_runner._run("vendor/bin/phpunit", root)

            self.assertEqual(run.returncode, 1)
            self.assertIn("phpunit-status-contradiction", run.error)

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.phpunit(
                root,
                "print('Tests: 1, Assertions: 0, Failures: 1')\n"
                "print('1) App\\\\Tests\\\\CartTest::testTotal')\n",
            )

            run = probe_runner._run("vendor/bin/phpunit", root)

            self.assertEqual(run.returncode, 0)
            self.assertIn("phpunit-status-contradiction", run.error)

    def test_phpunit_result_keeps_each_step_status_and_streams(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / "target.txt"
            target.write_text("VALUE = 1\n", encoding="utf-8")
            self.phpunit(
                root,
                "import pathlib\n"
                "import sys\n"
                "value = pathlib.Path('target.txt').read_text()\n"
                "if 'VALUE = 1' in value:\n"
                "    print('OK (1 test, 1 assertion)')\n"
                "    print('baseline diagnostic', file=sys.stderr)\n"
                "else:\n"
                "    print('Tests: 1, Assertions: 0, Failures: 1')\n"
                "    print('1) App\\\\Tests\\\\CartTest::testTotal')\n"
                "    print('mutation diagnostic', file=sys.stderr)\n"
                "    sys.exit(1)\n",
            )
            probe = probe_runner.Probe(
                probe_id="P-PHPUNIT-DETAILS",
                target_path="target.txt",
                payload_old="VALUE = 1\n",
                payload_new="VALUE = 2\n",
                command="vendor/bin/phpunit",
                predicted=("testTotal",),
            )

            result = probe_runner.measure(probe, root)
            payload = probe_runner._result_payload(result)

            self.assertEqual(result.verdict, "match", result.reasons)
            self.assertEqual(len(payload["baseline_steps"]), 1)
            self.assertEqual(len(payload["mutation_steps"]), 1)
            baseline, mutation = (
                payload["baseline_steps"][0],
                payload["mutation_steps"][0],
            )
            self.assertEqual(baseline["argv"], ["vendor/bin/phpunit"])
            self.assertEqual(baseline["exit_status"], 0)
            self.assertIn("OK (1 test", baseline["stdout"]["text"])
            self.assertEqual(baseline["stderr"]["text"], "baseline diagnostic\n")
            self.assertEqual(mutation["exit_status"], 1)
            self.assertIn("Tests: 1", mutation["stdout"]["text"])
            self.assertEqual(mutation["stderr"]["text"], "mutation diagnostic\n")

    def test_phpunit_step_streams_are_complete_at_limit_and_hashed_when_truncated(
        self,
    ) -> None:
        complete = b"x" * 65_536
        large = b"a" * 32_768 + b"middle" + b"z" * 32_768
        result = probe_runner.Result(
            "P-STREAMS",
            "match",
            mutation_steps=(
                probe_runner._RunStep(("vendor/bin/phpunit",), "", 0, complete, b""),
                probe_runner._RunStep(("vendor/bin/phpunit",), "", 1, large, b""),
            ),
        )

        steps = probe_runner._result_payload(result)["mutation_steps"]

        self.assertEqual(steps[0]["stdout"]["text"], complete.decode())
        self.assertEqual(steps[0]["stdout"]["byte_count"], len(complete))
        self.assertEqual(steps[1]["stdout"]["first_32768"], "a" * 32_768)
        self.assertEqual(steps[1]["stdout"]["last_32768"], "z" * 32_768)
        self.assertEqual(steps[1]["stdout"]["byte_count"], len(large))
        self.assertEqual(
            steps[1]["stdout"]["sha256"], hashlib.sha256(large).hexdigest()
        )


class DeclaredScriptProbeTests(unittest.TestCase):
    def probe(self, **overrides: object) -> probe_runner.Probe:
        values: dict[str, object] = {
            "probe_id": "P-SCENARIO",
            "target_path": "target.txt",
            "payload_old": "VALUE = 1\n",
            "payload_new": "VALUE = 2\n",
            "command": "vendor/bin/phpstan analyse --no-progress",
            "predicted": ("phpstan-analysis",),
            "scenario_identity": "phpstan-analysis",
            "scenario_count": 1,
        }
        values.update(overrides)
        return probe_runner.Probe(**values)  # type: ignore[arg-type]

    def test_declared_script_commands_are_limited_to_the_three_supported_forms(
        self,
    ) -> None:
        cases = (
            (
                "bash ci/test-mobile-mysql-smoke.sh",
                ("bash", "ci/test-mobile-mysql-smoke.sh"),
            ),
            (
                "php -d display_errors=stderr ci/phpstan-check.php",
                ("php", "-d", "display_errors=stderr", "ci/phpstan-check.php"),
            ),
            (
                "php -d display_errors=stderr tests/support/mobile-mysql-concurrency.php 33333",
                (
                    "php",
                    "-d",
                    "display_errors=stderr",
                    "tests/support/mobile-mysql-concurrency.php",
                    "33333",
                ),
            ),
            (
                "/usr/local/opt/php@8.2/bin/php -d display_errors=stderr tests/support/mobile-mysql-concurrency.php 33333",
                (
                    "/usr/local/opt/php@8.2/bin/php",
                    "-d",
                    "display_errors=stderr",
                    "tests/support/mobile-mysql-concurrency.php",
                    "33333",
                ),
            ),
            (
                "php -d display_errors=stderr -d memory_limit=2G ./lib/vendor/bin/phpstan analyse -c phpstan-mobile.neon --no-progress",
                (
                    "php",
                    "-d",
                    "display_errors=stderr",
                    "-d",
                    "memory_limit=2G",
                    "./lib/vendor/bin/phpstan",
                    "analyse",
                    "-c",
                    "phpstan-mobile.neon",
                    "--no-progress",
                ),
            ),
            (
                "/usr/local/opt/php@8.2/bin/php -d display_errors=stderr -d memory_limit=2G ./lib/vendor/bin/phpstan analyse -c phpstan-mobile.neon --no-progress",
                (
                    "/usr/local/opt/php@8.2/bin/php",
                    "-d",
                    "display_errors=stderr",
                    "-d",
                    "memory_limit=2G",
                    "./lib/vendor/bin/phpstan",
                    "analyse",
                    "-c",
                    "phpstan-mobile.neon",
                    "--no-progress",
                ),
            ),
            (
                "vendor/bin/phpstan analyse --no-progress",
                ("vendor/bin/phpstan", "analyse", "--no-progress"),
            ),
        )
        for command, expected in cases:
            with self.subTest(command=command):
                refusal, argv = probe_runner.scenario_command_argv(
                    self.probe(command=command)
                )
                self.assertEqual(refusal, "")
                self.assertEqual(argv, (expected,))
                self.assertIn(
                    "command-refused",
                    probe_runner.command_refusal(command),
                )

        for command in (
            "bash",
            "bash -c 'exit 1'",
            "bash ci/script.sh --unexpected",
            "php -r 'exit(1);'",
            "php -f ci/check.php",
            "php -c php.ini x.php",
            "php -d display_errors=stderr -r 'echo 1;'",
            "php -d invalid ci/script.php",
            "php /tmp/phpstan analyse",
            "vendor/bin/phpstan analyse && echo done",
            "../outside/phpstan analyse",
            "/tmp/phpstan analyse",
        ):
            with self.subTest(refused=command):
                refusal, argv = probe_runner.scenario_command_argv(
                    self.probe(command=command)
                )
                self.assertIn("command-refused", refusal)
                self.assertEqual(argv, ())

        undeclared = self.probe(scenario_identity=None, scenario_count=None)
        refusal, argv = probe_runner.scenario_command_argv(undeclared)
        self.assertIn("scenario", refusal)
        self.assertEqual(argv, ())

    def test_php_script_with_arguments_is_still_proven_inside_checkout(self) -> None:
        with (
            tempfile.TemporaryDirectory() as directory,
            tempfile.TemporaryDirectory() as outside,
        ):
            root = Path(directory)
            script = root / "tests/support/mobile-mysql-concurrency.php"
            script.parent.mkdir(parents=True)
            script.write_text("<?php // fixture\n", encoding="utf-8")
            commands = (
                "php -d display_errors=stderr tests/support/mobile-mysql-concurrency.php 33333",
                "/usr/local/opt/php@8.2/bin/php -d display_errors=stderr tests/support/mobile-mysql-concurrency.php 33333",
            )
            for command in commands:
                probe = self.probe(command=command)
                _refusal, segments = probe_runner.scenario_command_argv(probe)
                self.assertEqual(
                    probe_runner._runtime_command_refusal(segments[0], root, probe),
                    "",
                )
            escaped = Path(outside) / "concurrency.php"
            escaped.write_text("<?php // outside\n", encoding="utf-8")
            script.unlink()
            script.symlink_to(escaped)
            probe = self.probe(command=commands[0])
            _refusal, segments = probe_runner.scenario_command_argv(probe)
            self.assertIn(
                "script path is symlinked",
                probe_runner._runtime_command_refusal(segments[0], root, probe),
            )

    def test_scenario_schema_requires_a_pair_and_a_declared_script(self) -> None:
        base: dict[str, object] = {
            "probe_id": "P-SCENARIO",
            "target_path": "target.txt",
            "payload_old": "VALUE = 1\n",
            "payload_new": "VALUE = 2\n",
            "command": "vendor/bin/phpstan analyse --no-progress",
            "predicted_reddened_tests": ["phpstan-analysis"],
        }
        cases = (
            ({"scenario_identity": "phpstan-analysis"}, "both scenario_identity"),
            ({"scenario_count": 1}, "both scenario_identity"),
            (
                {"scenario_identity": "phpstan-analysis", "scenario_count": 0},
                "positive integer",
            ),
            (
                {
                    "scenario_identity": "phpstan-analysis",
                    "scenario_count": True,
                },
                "positive integer",
            ),
            (
                {
                    "scenario_identity": "phpstan-analysis",
                    "scenario_count": 1,
                    "command": f"{sys.executable} fake_suite.py",
                },
                "command-refused",
            ),
        )
        for extra, expected in cases:
            with self.subTest(extra=extra):
                payload = {**base, **extra}
                spec = probe_runner.parse_spec_bytes(
                    json.dumps({"probes": [payload]}).encode(), "memory.json"
                )
                self.assertTrue(spec.errors)
                self.assertIn(expected, spec.errors[0])

        valid = probe_runner.parse_spec_bytes(
            json.dumps(
                {
                    "probes": [
                        {
                            **base,
                            "scenario_identity": "phpstan-analysis",
                            "scenario_count": 1,
                        }
                    ]
                }
            ).encode(),
            "memory.json",
        )
        self.assertEqual(valid.errors, [])
        self.assertEqual(valid.probes[0].scenario_identity, "phpstan-analysis")
        self.assertEqual(valid.probes[0].scenario_count, 1)

    def test_script_scenario_result_uses_status_and_declared_count(self) -> None:
        probe = self.probe(scenario_count=6)
        self.assertEqual(
            probe_runner.script_scenario_result(0, probe),
            (0, 6, ()),
        )
        self.assertEqual(
            probe_runner.script_scenario_result(1, probe),
            (1, 6, ("phpstan-analysis",)),
        )

    def test_executable_scenario_result_is_separate_from_test_counts(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / "target.txt"
            target.write_text("VALUE = 1\n", encoding="utf-8")
            executable = root / "vendor/bin/phpstan"
            executable.parent.mkdir(parents=True)
            executable.write_text(
                f"#!{sys.executable}\n"
                "import pathlib\n"
                "import sys\n"
                "value = pathlib.Path('target.txt').read_text()\n"
                "if 'VALUE = 1' in value:\n"
                "    print('PHPStan analysed the baseline')\n"
                "else:\n"
                "    print('PHPStan rejected the mutation', file=sys.stderr)\n"
                "sys.exit(0 if 'VALUE = 1' in value else 1)\n",
                encoding="utf-8",
            )
            executable.chmod(0o755)

            result = probe_runner.measure(
                self.probe(scenario_count=6), root, timeout=TEST_BOUND_SECONDS
            )

            self.assertEqual(result.verdict, "match", result.reasons)
            self.assertEqual(result.reddened, ("phpstan-analysis",))
            self.assertEqual(result.ran, "")
            self.assertEqual(result.baseline_ran, "")
            self.assertEqual(result.baseline, ())
            self.assertEqual(result.baseline_scenario_result, (0, 6, ()))
            self.assertEqual(result.scenario_result, (1, 6, ("phpstan-analysis",)))
            payload = probe_runner._result_payload(result)
            self.assertEqual(
                payload["baseline_scenario_result"],
                {"status": 0, "declared_scope_count": 6, "reddened": []},
            )
            self.assertEqual(
                payload["scenario_result"],
                {
                    "status": 1,
                    "declared_scope_count": 6,
                    "reddened": ["phpstan-analysis"],
                },
            )
            baseline_step = payload["baseline_steps"][0]
            mutation_step = payload["mutation_steps"][0]
            self.assertEqual(
                baseline_step["argv"],
                ["vendor/bin/phpstan", "analyse", "--no-progress"],
            )
            self.assertEqual(baseline_step["exit_status"], 0)
            self.assertIn("PHPStan analysed", baseline_step["stdout"]["text"])
            self.assertEqual(baseline_step["stderr"]["text"], "")
            self.assertEqual(mutation_step["exit_status"], 1)
            self.assertEqual(mutation_step["stdout"]["text"], "")
            self.assertIn("PHPStan rejected", mutation_step["stderr"]["text"])
            self.assertIsNone(
                probe_runner.reported_test_count("PHPStan finished with exit status 1")
            )

    def test_declared_script_with_empty_output_is_refused_without_a_result(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "target.txt").write_text("VALUE = 1\n", encoding="utf-8")
            executable = root / "vendor/bin/phpstan"
            executable.parent.mkdir(parents=True)
            executable.write_text(f"#!{sys.executable}\npass\n", encoding="utf-8")
            executable.chmod(0o755)

            result = probe_runner.measure(self.probe(), root)

            self.assertEqual(result.verdict, "refused", result.reasons)
            self.assertIn("scenario-output-empty", result.reasons[0])
            self.assertIsNone(result.baseline_scenario_result)
            payload = probe_runner._result_payload(result)
            self.assertEqual(payload["baseline_steps"][0]["exit_status"], 0)
            self.assertEqual(payload["baseline_steps"][0]["stdout"]["text"], "")
            self.assertEqual(payload["baseline_steps"][0]["stderr"]["text"], "")
            self.assertIsNone(payload["scenario_result"])

    def test_adjacent_scenario_probes_measure_both_baselines_and_plan_four_actions(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "target.txt").write_text("VALUE = 1\n", encoding="utf-8")
            executable = root / "vendor/bin/phpstan"
            executable.parent.mkdir(parents=True)
            executable.write_text(
                f"#!{sys.executable}\n"
                "import pathlib\n"
                "import sys\n"
                "if 'VALUE = 1' in pathlib.Path('target.txt').read_text():\n"
                "    print('analysis passed')\n"
                "else:\n"
                "    print('analysis failed')\n"
                "    sys.exit(1)\n",
                encoding="utf-8",
            )
            executable.chmod(0o755)
            probes = [self.probe(probe_id=f"P-SCENARIO-{index}") for index in (1, 2)]

            batch = probe_runner.execute_with_evidence(
                probe_runner.Spec(probes=probes), root
            )
            evidence = batch.as_dict()

            self.assertTrue(batch.ok, evidence)
            self.assertEqual(
                [result.baseline_source for result in batch.results],
                ["measured", "measured"],
            )
            self.assertEqual(
                evidence["pre_run_action_plan"]["planned_total_actions"], 4
            )
            self.assertEqual(evidence["counters"]["command_actions"], 4)
            self.assertEqual(evidence["counters"]["baselines_measured"], 2)
            self.assertEqual(evidence["counters"]["restorations_verified"], 2)

    def test_scenario_script_symlink_and_signal_are_refusals_without_results(
        self,
    ) -> None:
        with (
            tempfile.TemporaryDirectory() as directory,
            tempfile.TemporaryDirectory() as outside,
        ):
            root = Path(directory)
            (root / "target.txt").write_text("VALUE = 1\n", encoding="utf-8")
            escaped = Path(outside) / "phpstan"
            escaped.write_text(f"#!{sys.executable}\nraise SystemExit(0)\n")
            escaped.chmod(0o755)
            local = root / "vendor/bin/phpstan"
            local.parent.mkdir(parents=True)
            local.symlink_to(escaped)
            result = probe_runner.measure(self.probe(), root)
            self.assertEqual(result.verdict, "refused")
            self.assertIsNone(result.scenario_result)

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "target.txt").write_text("VALUE = 1\n", encoding="utf-8")
            non_executable = root / "vendor/bin/phpstan"
            non_executable.parent.mkdir(parents=True)
            non_executable.write_text("not executable\n", encoding="utf-8")
            result = probe_runner.measure(self.probe(), root)
            self.assertEqual(result.verdict, "refused")
            self.assertIn("not executable", result.reasons[0])
            self.assertIsNone(result.scenario_result)

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / "target.txt"
            target.write_text("VALUE = 1\n", encoding="utf-8")
            executable = root / "vendor/bin/phpstan"
            executable.parent.mkdir(parents=True)
            executable.write_text(
                f"#!{sys.executable}\n"
                "import os\n"
                "import signal\n"
                "os.kill(os.getpid(), signal.SIGTERM)\n",
                encoding="utf-8",
            )
            executable.chmod(0o755)
            result = probe_runner.measure(self.probe(), root)
            self.assertEqual(result.verdict, "refused")
            self.assertIsNone(result.scenario_result)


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

    def test_legacy_singleton_rejects_a_colliding_phpunit_data_set(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "target.txt").write_text("GUARD\n", encoding="utf-8")
            phpunit = root / "vendor/bin/phpunit"
            phpunit.parent.mkdir(parents=True)
            failure = "1) Tests\\Unit\\TaxTest::testApplies with data set #3 (2.5)"
            phpunit.write_text(
                f"#!{sys.executable}\n"
                "from pathlib import Path\n"
                "if Path('target.txt').read_text(encoding='utf-8') == 'GUARD\\n':\n"
                "    print('OK (2 tests, 4 assertions)')\n"
                "else:\n"
                "    print('Tests: 2, Assertions: 4, Failures: 1')\n"
                f"    print({failure!r})\n"
                "    raise SystemExit(1)\n",
                encoding="utf-8",
            )
            phpunit.chmod(0o755)
            spec = probe_runner.load_spec(
                self.spec(
                    root,
                    command="vendor/bin/phpunit",
                    predicted_reddened_tests=[
                        "Tests\\Unit\\PriceTest::testRounds with data set #0 (1.5)"
                    ],
                )
            )

            results = probe_runner.execute(spec, root)

            self.assertEqual(spec.errors, [])
            self.assertEqual(results[0].verdict, "mismatch")
            self.assertEqual(results[0].reddened, ("testApplies with data set #3",))

    def test_singleton_phpunit_prediction_matches_its_data_set_identity(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "target.txt").write_text("GUARD\n", encoding="utf-8")
            phpunit = root / "vendor/bin/phpunit"
            phpunit.parent.mkdir(parents=True)
            failure = (
                "1) Tests\\Mobile\\Account\\PasswordChangeRevocationTest::"
                "testPasswordChangeTimingControls with data set "
                "\"during authentication and insertion\" ('during')"
            )
            phpunit.write_text(
                f"#!{sys.executable}\n"
                "from pathlib import Path\n"
                "if Path('target.txt').read_text(encoding='utf-8') == 'GUARD\\n':\n"
                "    print('OK (2 tests, 4 assertions)')\n"
                "else:\n"
                "    print('Tests: 2, Assertions: 4, Failures: 1')\n"
                f"    print({failure!r})\n"
                "    raise SystemExit(1)\n",
                encoding="utf-8",
            )
            phpunit.chmod(0o755)
            identity = (
                "Tests\\Mobile\\Account\\PasswordChangeRevocationTest::"
                "testPasswordChangeTimingControls with data set "
                '"during authentication and insertion"'
            )
            spec = probe_runner.load_spec(
                self.spec(
                    root,
                    command="vendor/bin/phpunit",
                    predicted_reddened_tests=[identity],
                )
            )

            results = probe_runner.execute(spec, root)

            self.assertEqual(spec.errors, [])
            self.assertEqual(results[0].verdict, "match")
            self.assertEqual(results[0].reddened, (probe_runner.method_name(identity),))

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


class ReuseEligibilityTests(unittest.TestCase):
    """`_reuse_eligible` and `_carry_forward` in isolation, no subprocess involved.

    OP-01 states two conditions and the guide's own DoD scenario names a
    third ("one command and one target"): this is where each is pinned on
    its own, independent of anything a real probe command would print.
    """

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

    def carried(self, **overrides: object) -> probe_runner._CarriedBaseline:
        spec: dict[str, object] = {
            "command": "python3 fake_suite.py",
            "target_path": "target.txt",
            "count": 2,
            "failing": frozenset({"test_known_red"}),
        }
        spec.update(overrides)
        return probe_runner._CarriedBaseline(**spec)  # type: ignore[arg-type]

    def test_no_carried_baseline_is_never_eligible(self) -> None:
        """The first probe of every batch: nothing to reuse yet."""
        self.assertFalse(probe_runner._reuse_eligible(self.probe(), None))

    def test_a_matching_command_and_target_is_eligible(self) -> None:
        self.assertTrue(probe_runner._reuse_eligible(self.probe(), self.carried()))

    def test_a_different_command_is_not_eligible(self) -> None:
        different = self.carried(command="python3 other_suite.py")
        self.assertFalse(probe_runner._reuse_eligible(self.probe(), different))

    def test_a_different_target_is_not_eligible(self) -> None:
        """The guide's third condition: a shared command is not a shared question
        when the target differs — DoD names "one command *and* one target"."""
        different = self.carried(target_path="other.txt")
        self.assertFalse(probe_runner._reuse_eligible(self.probe(), different))

    def test_baseline_inheritance_requires_two_test_probes_with_the_same_key(
        self,
    ) -> None:
        cases = (
            ("scenario after scenario", "scenario-two", "scenario-one", False),
            ("test after scenario", None, "scenario-one", False),
            ("scenario after test", "scenario-one", None, False),
            ("same test key", None, None, True),
        )
        for name, current_scenario, previous_scenario, expected in cases:
            with self.subTest(case=name):
                self.assertEqual(
                    probe_runner.baseline_inheritance_allowed(
                        "python3 fake_suite.py",
                        "target.txt",
                        current_scenario,
                        "python3 fake_suite.py",
                        "target.txt",
                        previous_scenario,
                    ),
                    expected,
                )
        self.assertFalse(
            probe_runner.baseline_inheritance_allowed(
                "python3 fake_suite.py",
                "other.txt",
                None,
                "python3 fake_suite.py",
                "target.txt",
                None,
            )
        )

    def test_singleton_plan_restarts_groups_after_each_scenario(self) -> None:
        probes = [
            self.probe(
                probe_id="SCENARIO-1",
                scenario_identity="scenario-one",
                scenario_count=6,
            ),
            self.probe(
                probe_id="SCENARIO-2",
                scenario_identity="scenario-two",
                scenario_count=6,
            ),
            self.probe(probe_id="TEST-1"),
            self.probe(probe_id="TEST-2"),
        ]

        groups = probe_runner._legacy_planned_groups(probes)

        self.assertEqual(
            [group.planned_baseline_source for group in groups],
            ["measured", "measured", "measured", "inherited"],
        )
        self.assertEqual(
            [group.command_group_id for group in groups],
            ["C1", "C2", "C3", "C3"],
        )
        self.assertEqual(
            [group.planned_total_actions for group in groups], [2, 2, 2, 1]
        )

    def test_carry_forward_is_none_without_a_verified_restore(self) -> None:
        """A refusal that never reached the restore check hands nothing on —
        `restore_verified` defaults to `False` on exactly these Results."""
        refused = probe_runner.Result(
            "P",
            "refused",
            (
                "payload-inert: applying this payload leaves target.txt "
                "byte-identical on disk",
            ),
        )
        self.assertIsNone(probe_runner._carry_forward(self.probe(), refused))

    def test_carry_forward_is_none_after_restore_failed(self) -> None:
        failed = probe_runner.Result("P", "restore-failed", ("tree-left-mutated: …",))
        self.assertIsNone(probe_runner._carry_forward(self.probe(), failed))

    def test_carry_forward_reflects_a_verified_restore_whatever_the_verdict(
        self,
    ) -> None:
        """Gated on `restore_verified` alone, not on `verdict` — a probe whose
        own mutated run was refused after a confirmed restore still hands its
        baseline on (the `probed-uncollected:`/`collection-shrunk:` case)."""
        refused_after_restore = probe_runner.Result(
            "P",
            "refused",
            ("collection-shrunk: the mutation collected 1 tests",),
            baseline=("test_known_red",),
            baseline_ran="2",
            baseline_source="measured",
            restore_verified=True,
        )

        forward = probe_runner._carry_forward(self.probe(), refused_after_restore)

        assert forward is not None
        self.assertEqual(forward.command, "python3 fake_suite.py")
        self.assertEqual(forward.target_path, "target.txt")
        self.assertEqual(forward.count, 2)
        self.assertEqual(forward.failing, frozenset({"test_known_red"}))


class BaselineReuseTests(unittest.TestCase):
    """`OP-01`: a same-command, same-target batch reuses a baseline, visibly.

    Every fixture here runs real commands through `execute()` — nothing is
    hand-built as a `Result` — because the property under test is what the
    runner actually does with a process, not what a mock returns.
    """

    def run_runner(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(RUNNER), *args],
            check=False,
            capture_output=True,
            text=True,
        )

    def tree(self, root: Path, target: str = TARGET) -> None:
        (root / "target.txt").write_text(target, encoding="utf-8")
        (root / "fake_suite.py").write_text(FAKE_SUITE, encoding="utf-8")

    def spec_path(self, root: Path, probes: list[dict[str, object]]) -> Path:
        path = root / "probes.json"
        path.write_text(json.dumps({"probes": probes}), encoding="utf-8")
        return path

    def counter_suite(self, root: Path, name: str = "counter_suite.py") -> Path:
        path = root / name
        path.write_text(
            "import os\n"
            "from pathlib import Path\n"
            "\n"
            'counter = Path(os.environ["PROBE_COUNTER"])\n'
            'with counter.open("a", encoding="utf-8") as stream:\n'
            '    stream.write("run\\n")\n'
            'text = Path("target.txt").read_text(encoding="utf-8")\n'
            'if "GUARD" not in text:\n'
            '    print("FAIL: test_guard_present (counter.Suite.test_guard_present)")\n'
            'print("Ran 1 test")\n',
            encoding="utf-8",
        )
        return path

    def counter_runs(self, counter: Path) -> int:
        return len(counter.read_text(encoding="utf-8").splitlines())

    def cli_counter_spec(
        self,
        root: Path,
        command: str,
        second_command: str | None = None,
    ) -> Path:
        second = second_command or command
        probes = [
            {
                "probe_id": "P1",
                "target_path": "target.txt",
                "payload_old": "RED\n",
                "payload_new": "",
                "command": command,
                "predicted_reddened_tests": [],
                "green_control": "removing RED leaves the guard assertion green",
            },
            {
                "probe_id": "P2",
                "target_path": "target.txt",
                "payload_old": "GUARD\n",
                "payload_new": "",
                "command": second,
                "predicted_reddened_tests": ["test_guard_present"],
            },
        ]
        return self.spec_path(root, probes)

    def test_cli_counter_file_measures_three_runs_and_inherited_baseline(self) -> None:
        """The command itself records the reuse result in a disposable root."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.tree(root)
            counter = root / "counter.log"
            suite = self.counter_suite(root)
            spec = self.cli_counter_spec(root, f"{sys.executable} {suite.name}")

            with mock.patch.dict(os.environ, {"PROBE_COUNTER": str(counter)}):
                result = self.run_runner("--spec", str(spec), "--root", str(root))

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(self.counter_runs(counter), 3)
            self.assertIn("| `P2` | match |", result.stdout)
            self.assertIn("baseline inherited", result.stdout)

    def test_cli_counter_file_measures_four_runs_for_different_commands(self) -> None:
        """A command change forces a fresh baseline even for the same target."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.tree(root)
            counter = root / "counter.log"
            first = self.counter_suite(root, "counter_suite_one.py")
            second = self.counter_suite(root, "counter_suite_two.py")
            spec = self.cli_counter_spec(
                root,
                f"{sys.executable} {first.name}",
                f"{sys.executable} {second.name}",
            )

            with mock.patch.dict(os.environ, {"PROBE_COUNTER": str(counter)}):
                result = self.run_runner("--spec", str(spec), "--root", str(root))

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(self.counter_runs(counter), 4)
            self.assertIn("| `P1` | green-control |", result.stdout)
            self.assertIn("| `P2` | match |", result.stdout)
            self.assertEqual(result.stdout.count("baseline measured"), 2)

    def test_two_probes_sharing_a_command_and_target_cost_three_runs(self) -> None:
        """The card's own headline number: 2 probes, 3 runs, not 4."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.tree(root)
            probes: list[dict[str, object]] = [
                {
                    "probe_id": "P1",
                    "target_path": "target.txt",
                    "payload_old": "RED\n",
                    "payload_new": "",
                    "command": f"{sys.executable} fake_suite.py",
                    "predicted_reddened_tests": [],
                    "green_control": "removing the RED line only heals a "
                    "known failure, it reddens nothing",
                },
                {
                    "probe_id": "P2",
                    "target_path": "target.txt",
                    "payload_old": "GUARD\n",
                    "payload_new": "",
                    "command": f"{sys.executable} fake_suite.py",
                    "predicted_reddened_tests": ["test_guard_present"],
                },
            ]
            spec = probe_runner.load_spec(self.spec_path(root, probes))

            with mock.patch.object(
                probe_runner, "_run", wraps=probe_runner._run
            ) as counted:
                results = probe_runner.execute(spec, root)

            self.assertEqual(counted.call_count, 3, "one baseline, two mutated runs")
            self.assertEqual(spec.errors, [])
            self.assertEqual(len(results), 2)
            self.assertEqual(results[0].verdict, "green-control", results[0].reasons)
            self.assertEqual(results[0].baseline_source, "measured")
            self.assertTrue(results[0].restore_verified)
            self.assertEqual(results[1].verdict, "match", results[1].reasons)
            self.assertEqual(results[1].reddened, ("test_guard_present",))
            self.assertEqual(results[1].baseline_source, "inherited")
            self.assertTrue(results[1].restore_verified)
            # The inherited baseline is the same value the first probe measured.
            self.assertEqual(results[1].baseline, results[0].baseline)
            self.assertEqual(results[1].baseline_ran, results[0].baseline_ran)

    def test_the_reused_baseline_is_visible_in_the_printed_table(self) -> None:
        """DoD: a reader of the table alone must be able to tell measured from
        inherited — never only by re-reading `measure`'s source."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.tree(root)
            probes: list[dict[str, object]] = [
                {
                    "probe_id": "P1",
                    "target_path": "target.txt",
                    "payload_old": "RED\n",
                    "payload_new": "",
                    "command": f"{sys.executable} fake_suite.py",
                    "predicted_reddened_tests": [],
                    "green_control": "heals a known failure, reddens nothing",
                },
                {
                    "probe_id": "P2",
                    "target_path": "target.txt",
                    "payload_old": "GUARD\n",
                    "payload_new": "",
                    "command": f"{sys.executable} fake_suite.py",
                    "predicted_reddened_tests": ["test_guard_present"],
                },
            ]
            spec = probe_runner.load_spec(self.spec_path(root, probes))
            results = probe_runner.execute(spec, root)

            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                probe_runner.report(results, spec)
            rendered = out.getvalue()

            self.assertIn("| `P1` |", rendered)
            self.assertIn("baseline measured", rendered)
            self.assertIn("| `P2` |", rendered)
            self.assertIn("baseline inherited", rendered)

    def test_two_probes_with_different_commands_still_cost_four_runs(self) -> None:
        """A shared target is not enough on its own; the command must match too."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.tree(root)
            (root / "fake_suite_2.py").write_text(FAKE_SUITE, encoding="utf-8")
            probes: list[dict[str, object]] = [
                {
                    "probe_id": "P1",
                    "target_path": "target.txt",
                    "payload_old": "RED\n",
                    "payload_new": "",
                    "command": f"{sys.executable} fake_suite.py",
                    "predicted_reddened_tests": [],
                    "green_control": "heals a known failure, reddens nothing",
                },
                {
                    "probe_id": "P2",
                    "target_path": "target.txt",
                    "payload_old": "GUARD\n",
                    "payload_new": "",
                    # A different file, byte-identical contents: the command
                    # string differs, which is all `_reuse_eligible` reads.
                    "command": f"{sys.executable} fake_suite_2.py",
                    "predicted_reddened_tests": ["test_guard_present"],
                },
            ]
            spec = probe_runner.load_spec(self.spec_path(root, probes))

            with mock.patch.object(
                probe_runner, "_run", wraps=probe_runner._run
            ) as counted:
                results = probe_runner.execute(spec, root)

            self.assertEqual(counted.call_count, 4, "both baselines measured fresh")
            self.assertEqual(results[0].baseline_source, "measured")
            self.assertEqual(results[1].baseline_source, "measured")

    def test_two_probes_with_different_targets_still_cost_four_runs(self) -> None:
        """A shared command is not enough on its own; the target must match too.

        `fake_suite.py` only ever reads `target.txt`, so mutating a second
        file the command never looks at cannot change its output either way
        — the point is that `_reuse_eligible` refuses on the target field
        alone, before the command's actual behaviour enters into it.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.tree(root)
            (root / "target2.txt").write_text("PLACEHOLDER\n", encoding="utf-8")
            probes: list[dict[str, object]] = [
                {
                    "probe_id": "P1",
                    "target_path": "target.txt",
                    "payload_old": "RED\n",
                    "payload_new": "",
                    "command": f"{sys.executable} fake_suite.py",
                    "predicted_reddened_tests": [],
                    "green_control": "heals a known failure, reddens nothing",
                },
                {
                    "probe_id": "P2",
                    "target_path": "target2.txt",
                    "payload_old": "PLACEHOLDER\n",
                    "payload_new": "",
                    "command": f"{sys.executable} fake_suite.py",
                    "predicted_reddened_tests": [],
                    "green_control": "target2.txt is not read by fake_suite.py at all",
                },
            ]
            spec = probe_runner.load_spec(self.spec_path(root, probes))

            with mock.patch.object(
                probe_runner, "_run", wraps=probe_runner._run
            ) as counted:
                results = probe_runner.execute(spec, root)

            self.assertEqual(counted.call_count, 4, "both baselines measured fresh")
            self.assertEqual(results[0].baseline_source, "measured")
            self.assertEqual(results[1].baseline_source, "measured")

    def test_an_inherited_baseline_still_refuses_a_probed_side_collapse(self) -> None:
        """The property most at risk from this change, per the card: a run
        this runner never executed must never read as a measurement. Here the
        baseline is inherited (skipped), so the *only* run this probe makes is
        the mutated one, and it is the one that collapses."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.tree(root)
            (root / "fake_suite.py").write_text(
                COLLAPSING_WHEN_MUTATED, encoding="utf-8"
            )
            probes: list[dict[str, object]] = [
                {
                    "probe_id": "P1",
                    "target_path": "target.txt",
                    # Neither line this touches is read by `COLLAPSING_WHEN_MUTATED`
                    # (it only ever checks for "GUARD"), so GUARD survives P1's
                    # mutation and P1's own run stays a plain green control.
                    "payload_old": "NOTE: nothing reads this line\n",
                    "payload_new": "NOTE: still nothing\n",
                    "command": f"{sys.executable} fake_suite.py",
                    "predicted_reddened_tests": [],
                    "green_control": "the note line is not GUARD, so nothing "
                    "the fixture reads for moves",
                },
                {
                    "probe_id": "P2",
                    "target_path": "target.txt",
                    "payload_old": "GUARD\n",
                    "payload_new": "",
                    "command": f"{sys.executable} fake_suite.py",
                    "predicted_reddened_tests": ["test_suite"],
                },
            ]
            spec = probe_runner.load_spec(self.spec_path(root, probes))

            with mock.patch.object(
                probe_runner, "_run", wraps=probe_runner._run
            ) as counted:
                results = probe_runner.execute(spec, root)

            self.assertEqual(results[0].baseline_source, "measured")
            self.assertEqual(results[0].verdict, "green-control", results[0].reasons)
            # P2 inherited P1's baseline — one run only, its own mutated run —
            # and that run is exactly the one that collapses under the mutation.
            self.assertEqual(results[1].baseline_source, "inherited")
            self.assertEqual(results[1].verdict, "refused", results[1].reasons)
            self.assertIn("probed-uncollected", results[1].reasons[0])
            self.assertTrue(results[1].restore_verified)
            self.assertEqual(counted.call_count, 3, "P1's 2 runs plus P2's 1")

    def test_an_inherited_baseline_still_shows_its_provenance_after_a_mutation_failed_refusal(
        self,
    ) -> None:
        """The exact visibility hole `impl-verify` measured: a probe that
        inherits a good baseline and then hits `mutation-failed:` must still
        say the baseline was inherited. Before the repair `measure()` reached
        `baseline_source = "inherited"` for P2 but the `mutation-failed:`
        `Result` below it carried neither `baseline_source` nor
        `restore_verified`, so the printed row went silent about where the
        number came from — indistinguishable from a probe that never reached
        a baseline at all."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.tree(root)
            probe1 = probe_runner.Probe(
                probe_id="P1",
                target_path="target.txt",
                payload_old="RED\n",
                payload_new="",
                command=f"{sys.executable} fake_suite.py",
                predicted=(),
                green_control="removing the RED line only heals a known "
                "failure, it reddens nothing",
            )
            result1 = probe_runner.measure(probe1, root)
            self.assertEqual(result1.verdict, "green-control", result1.reasons)
            self.assertEqual(result1.baseline_source, "measured")
            self.assertTrue(result1.restore_verified)
            carried = probe_runner._carry_forward(probe1, result1)
            assert carried is not None

            probe2 = probe_runner.Probe(
                probe_id="P2",
                target_path="target.txt",
                payload_old="GUARD\n",
                payload_new="",
                command=f"{sys.executable} fake_suite.py",
                predicted=("test_guard_present",),
            )
            with mock.patch.object(
                probe_runner, "_atomic_write", side_effect=OSError("read-only fs")
            ):
                result2 = probe_runner.measure(probe2, root, carried=carried)

            self.assertEqual(result2.verdict, "refused", result2.reasons)
            self.assertIn("mutation-failed", result2.reasons[0])
            # The hole: this must read "inherited", not "" — P2 never
            # measured its own baseline at all, it adopted P1's.
            self.assertEqual(result2.baseline_source, "inherited")
            self.assertFalse(result2.restore_verified)
            self.assertIsNone(probe_runner._carry_forward(probe2, result2))

    def test_both_uncollected_refusals_fire_under_a_carried_baseline(self) -> None:
        """The card's own most-at-risk property, driven on the half the
        original round left untested (`impl-verify` named the gap): a batch
        whose shared command never collects at all must refuse **both**
        probes with `baseline-uncollected:`, cost exactly 2 runs — never 4,
        and never a false `probed-uncollected:` from a mutated run that is
        never reached — and neither row may claim an inherited baseline,
        because nothing ever verified a restore to inherit."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.tree(root)
            (root / "fake_suite.py").write_text(SELECTS_NOTHING, encoding="utf-8")
            probes: list[dict[str, object]] = [
                {
                    "probe_id": "P1",
                    "target_path": "target.txt",
                    "payload_old": "GUARD\n",
                    "payload_new": "",
                    "command": f"{sys.executable} fake_suite.py",
                    "predicted_reddened_tests": ["test_guard_present"],
                },
                {
                    "probe_id": "P2",
                    "target_path": "target.txt",
                    "payload_old": "GUARD\n",
                    "payload_new": "",
                    "command": f"{sys.executable} fake_suite.py",
                    "predicted_reddened_tests": ["test_guard_present"],
                },
            ]
            spec = probe_runner.load_spec(self.spec_path(root, probes))

            with mock.patch.object(
                probe_runner, "_run", wraps=probe_runner._run
            ) as counted:
                results = probe_runner.execute(spec, root)

            self.assertEqual(len(results), 2)
            self.assertEqual(results[0].verdict, "refused", results[0].reasons)
            self.assertIn("baseline-uncollected", results[0].reasons[0])
            self.assertEqual(results[1].verdict, "refused", results[1].reasons)
            self.assertIn("baseline-uncollected", results[1].reasons[0])
            # Neither ever reached a baseline at all, so neither claims one —
            # in particular P2 never inherits P1's non-measurement.
            self.assertEqual(results[0].baseline_source, "")
            self.assertEqual(results[1].baseline_source, "")
            self.assertFalse(results[0].restore_verified)
            self.assertFalse(results[1].restore_verified)
            self.assertEqual(
                counted.call_count, 2, "one baseline attempt per probe, no mutated run"
            )

    def test_a_restore_failed_first_probe_abandons_the_rest_without_a_carried_baseline(
        self,
    ) -> None:
        """`restore-failed` on the very first probe: the remainder is
        abandoned exactly as before, and nothing about the abandoned rows
        claims an inherited baseline — there is no baseline to inherit."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "sub").mkdir()
            target = root / "sub" / "target.txt"
            target.write_text(TARGET, encoding="utf-8")
            (root / "destroy.py").write_text(DESTROYS_ITS_DIRECTORY, encoding="utf-8")
            probes: list[dict[str, object]] = [
                {
                    "probe_id": "P1",
                    "target_path": "sub/target.txt",
                    "payload_old": "GUARD\n",
                    "payload_new": "",
                    "command": f"{sys.executable} destroy.py",
                    "predicted_reddened_tests": ["test_guard_present"],
                },
                {
                    "probe_id": "P2",
                    "target_path": "sub/target.txt",
                    "payload_old": "GUARD\n",
                    "payload_new": "",
                    "command": f"{sys.executable} destroy.py",
                    "predicted_reddened_tests": ["test_guard_present"],
                },
            ]
            spec = probe_runner.load_spec(self.spec_path(root, probes))

            results = probe_runner.execute(spec, root)

            self.assertEqual(results[0].verdict, "restore-failed")
            self.assertEqual(results[1].verdict, "abandoned")
            self.assertEqual(results[1].baseline_source, "")
            self.assertFalse(results[1].restore_verified)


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
            target = self.tree(root, HANGING_WHEN_MUTATED)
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
            # The baseline was reached (measured, here) before the payload
            # turned out to be inert, so the refusal still says where the
            # number came from — the visibility rule the card names, and the
            # gap `impl-verify` measured: this refusal used to carry neither
            # field.
            self.assertEqual(result.baseline_source, "measured")
            self.assertFalse(result.restore_verified)

    def test_a_mutation_failed_refusal_still_shows_which_baseline_it_used(
        self,
    ) -> None:
        """The exact counter-example `impl-verify` measured: a refusal that
        reaches a baseline and then fails to write the mutation must still say
        whether that baseline was measured or inherited, even though its own
        restore was never independently confirmed (nothing carries forward)."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = self.tree(root, FAKE_SUITE)
            before = target.read_bytes()

            with mock.patch.object(
                probe_runner, "_atomic_write", side_effect=OSError("read-only fs")
            ):
                result = probe_runner.measure(self.probe(), root)

            self.assertEqual(result.verdict, "refused", result.reasons)
            self.assertIn("mutation-failed", result.reasons[0])
            self.assertIn("could not be rewritten", result.reasons[0])
            self.assertEqual(result.baseline_source, "measured")
            self.assertFalse(result.restore_verified)
            self.assertEqual(target.read_bytes(), before)


# --- a run that never reached the tests --------------------------------------

# Collapses on both sides: it never reads the target, so the mutation changes
# nothing about its output. This is the measured case — a command run by an
# interpreter lacking a newly added runtime dependency.
UNIMPORTABLE = """print("ERROR: test_suite (unittest.loader._FailedTest.test_suite)")
print("Ran 1 test")
"""

# Collapses on one side only. The baseline is an ordinary run with an ordinary
# failure; the mutation is what makes the module unimportable. Without a check on
# the probed run this reddens the loader's synthetic name and reports `match`
# against a prediction that happens to spell it.
COLLAPSING_WHEN_MUTATED = """import pathlib

if "GUARD" in pathlib.Path("target.txt").read_text():
    print("FAIL: test_known_red (fake.Suite.test_known_red)")
    print("Ran 2 tests")
else:
    print("ERROR: test_suite (unittest.loader._FailedTest.test_suite)")
    print("Ran 1 test")
"""

# `LCR-12`: the mutation drops a test *without erroring* — the shape a deleted
# test method or a narrowed discovery pattern actually leaves. `ran` stays
# positive and nothing collapses, so `uncollected_reason` clears both runs; the
# reddened difference is empty either way, which is what used to read as a
# passing `green-control` instead of the collection loss it actually is.
SHRINKS_WHEN_MUTATED = """import pathlib

if "GUARD" in pathlib.Path("target.txt").read_text():
    print("FAIL: test_known_red (fake.Suite.test_known_red)")
    print("Ran 3 tests")
else:
    print("Ran 1 test")
"""

SELECTS_NOTHING = """print("Ran 0 tests")
"""

# --- a run that printed no completion line at all ----------------------------
#
# `IV-04`: the rule written last round recognised the two shapes its own
# reproduction printed, so every output below — the general case the invariant
# covers, and the one the reproduction would have been had the command been
# misspelled rather than the dependency missing — read as a collected run.
#
# The three causes are commands rather than canned strings, because what is
# being measured is what a *command* leaves in the output the runner reads.
#
# One of them moved when the argv rule landed (`IV-06`). An interpreter that does
# not exist is now refused a step earlier — `Popen` raises `FileNotFoundError`
# where a shell used to print `command not found` and exit 127 — so its refusal
# is `command-unrunnable:` and the classification never sees its output at all.
# That is a strictly better refusal, and it leaves the general case needing a
# cause of its own, which `PRINTS_NOTHING` is: a command that starts, exits
# cleanly, and says nothing whatsoever about a suite.
ABSENT_INTERPRETER = "/definitely-not-an-interpreter-4b1c/python3 fake_suite.py"
PRINTS_NOTHING = f'{sys.executable} -c "pass"'
# An unterminated quote: not lexable at all, so the argv rule refuses it without
# starting anything, exactly as a shell would have failed to parse it.
UNTERMINATED_QUOTE = "echo 'unterminated"
# A runner that is not `unittest`, announcing its own completion in its own
# words. It really did run three tests; this runner cannot read that, and the
# honest answer to output it cannot read is a refusal rather than a guess.
PYTEST_STYLE_SUITE = """print("collected 3 items")
print("tests/test_target.py ...                    [100%]")
print("3 passed in 0.04s")
"""

# --- a collapse that does not account for the run ----------------------------
#
# `IV-10`, the same derivation error in the opposite direction. Both fixtures
# below are measured against real `unittest discover` output rather than an
# imitation of it: the rule is about what `unittest` prints, and an imitation
# would let the test agree with a reading of the format the format does not
# support. The two differ in exactly one element — whether a module that imports
# cleanly is present — so the pair measures the proportion rather than the
# presence of the loader's name.
BROKEN_MODULE = "import a_module_that_does_not_exist_4b1c\n"
ALSO_BROKEN_MODULE = "import another_module_that_does_not_exist_4b1c\n"

DISCOVERED_TESTS = '''import pathlib
import unittest


class TargetTests(unittest.TestCase):
    def test_guard_present(self):
        self.assertIn("GUARD", pathlib.Path("target.txt").read_text())

    def test_one(self):
        """Present so the run is one the loader's stand-in cannot account for."""

    def test_two(self):
        """The same."""
'''

DISCOVER_COMMAND = f"{sys.executable} -m unittest discover -s tests -t ."

# --- every reason the classification can return ------------------------------
#
# Both dicts are literals, and a guard that only iterated them would pass with
# zero subjects — the shape CLAUDE.md records six times. So the first is
# compared, in both directions, against the reasons the shipped function can
# actually return (read out of the file by AST), and the second carries a floor.
# Emptying either fails; adding a return to the function without recording an
# input here fails too.
MEASURED_UNCOLLECTED_OUTPUTS = {
    "nothing at all": "",
    "a command that printed only an error line": (
        "Traceback (most recent call last):\nValueError: nothing ran\n"
    ),
    "a runner that is not unittest": "collected 3 items\n3 passed in 0.04s\n",
    "an incomplete Node TAP document": "TAP version 13\n1..1\n# tests 1\n",
    "an Xcode UI test": "Test Case '-[AppUITests testTap]' passed.\n",
    "a pattern that matched nothing": "Ran 0 tests in 0.000s\n\nOK\n",
    "a suite that collapsed entirely": (
        "ERROR: tests.test_a (unittest.loader._FailedTest.tests.test_a)\n"
        "ERROR: tests.test_b (unittest.loader._FailedTest.tests.test_b)\n"
        "Ran 2 tests in 0.000s\n"
    ),
}

MEASURED_COLLECTED_OUTPUTS = {
    "an ordinary run with a failure": (
        "FAIL: test_a (fake.Suite.test_a)\nRan 9 tests in 0.01s\n"
    ),
    "one collapse among many tests": (
        "ERROR: tests.test_a (unittest.loader._FailedTest.tests.test_a)\n"
        "FAIL: test_b (fake.Suite.test_b)\nRan 9 tests in 0.01s\n"
    ),
    "two chained runs, one of them collapsed": (
        "ERROR: tests.test_a (unittest.loader._FailedTest.tests.test_a)\n"
        "Ran 1 test in 0.00s\n"
        "FAIL: test_b (fake.Suite.test_b)\nRan 300 tests in 9.00s\n"
    ),
}


class UncollectedRunTests(unittest.TestCase):
    """A set difference is evidence only when both runs executed the suite.

    The measured failure is one member of this class: five probes whose command
    named an interpreter without the round's new runtime dependency, so both runs
    reported one synthetic import failure, the difference was empty, and five
    non-measurements were reported as `mismatch`. The class is larger than that
    input in two directions, and both are covered below — a run that selects no
    tests at all reaches an empty difference the same way, and a collapse under
    the *mutation* alone is worse than a symmetric one, because it produces a
    non-empty difference naming the loader rather than the assertion.

    It is larger in a third direction that the rule derived from that input
    missed entirely (`IV-04`): a command that prints no completion line at all
    said nothing about a suite, and reading silence as success is the most basic
    member of the class. Three of the tests that follow are three causes of it —
    a command that prints nothing, a runner whose completion this one cannot
    read, and (before the argv rule moved it one refusal earlier) an interpreter
    that does not exist, which is now measured as the earlier refusal it has
    become rather than as output nobody could classify.

    The last test is the anchor: an ordinary probe whose baseline carries real
    failures must still be measured. Without it a runner that refused everything
    would satisfy every test above it.
    """

    def tree(self, root: Path, suite: str) -> Path:
        target = root / "target.txt"
        target.write_text(TARGET, encoding="utf-8")
        (root / "fake_suite.py").write_text(suite, encoding="utf-8")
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

    def test_the_reason_reads_each_collapse_and_clears_an_ordinary_run(self) -> None:
        loader = "ERROR: test_x (unittest.loader._FailedTest.test_x)\nRan 1 test\n"
        self.assertIn("import", probe_runner.uncollected_reason(loader))
        self.assertIn("no tests", probe_runner.uncollected_reason("Ran 0 tests\n"))
        self.assertEqual(
            "",
            probe_runner.uncollected_reason(
                "FAIL: test_a (fake.Suite.test_a)\nRan 9 tests\n"
            ),
        )

    def test_a_baseline_that_failed_to_import_is_refused_not_measured(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = self.tree(root, UNIMPORTABLE)
            before = target.read_bytes()

            result = probe_runner.measure(self.probe(), root)

            self.assertEqual(result.verdict, "refused", result.reasons)
            self.assertIn("baseline-uncollected", result.reasons[0])
            self.assertIn("carries no probe mutation", result.reasons[0])
            self.assertEqual(target.read_bytes(), before)

    def test_a_baseline_selecting_no_tests_is_refused_not_measured(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = self.tree(root, SELECTS_NOTHING)

            result = probe_runner.measure(self.probe(), root)

            self.assertEqual(result.verdict, "refused", result.reasons)
            self.assertIn("baseline-uncollected", result.reasons[0])
            self.assertEqual(target.read_text(encoding="utf-8"), TARGET)

    def test_a_collapse_under_the_mutation_alone_is_refused_and_restores(self) -> None:
        """The half a baseline-only check would miss, and it is the worse half.

        The prediction here spells the loader's synthetic name, so a runner that
        measured this side would report `match` — a passing probe whose whole
        evidence is that the mutation broke the import.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = self.tree(root, COLLAPSING_WHEN_MUTATED)
            before = target.read_bytes()

            result = probe_runner.measure(self.probe(predicted=("test_suite",)), root)

            self.assertEqual(result.verdict, "refused", result.reasons)
            self.assertIn("probed-uncollected", result.reasons[0])
            self.assertIn("restored byte-for-byte", result.reasons[0])
            self.assertEqual(target.read_bytes(), before)

    def test_a_mutation_that_shrinks_the_collected_set_is_refused_not_green(
        self,
    ) -> None:
        """`LCR-12`: the empty difference a deleted test method leaves behind
        must not read as a passing `green-control`. Both runs report a positive
        count and neither collapses, so only comparing the two counts catches
        the loss — a baseline-only or probed-only check clears this fixture."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = self.tree(root, SHRINKS_WHEN_MUTATED)
            before = target.read_bytes()

            result = probe_runner.measure(self.probe(predicted=()), root)

            self.assertEqual(result.verdict, "refused", result.reasons)
            self.assertIn("collection-shrunk", result.reasons[0])
            self.assertIn("collected 1 tests", result.reasons[0])
            self.assertIn("baseline collected 3", result.reasons[0])
            self.assertEqual(result.ran, "1")
            self.assertEqual(result.baseline_ran, "3")
            self.assertEqual(target.read_bytes(), before)

    def test_a_probe_that_legitimately_adds_tests_is_not_refused(self) -> None:
        """The edge case named in the card: a probed count *above* the
        baseline's is exactly what a probe that adds coverage under its own
        mutation looks like, and must still be measured normally."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            # Reuses `COLLAPSING_WHEN_MUTATED`'s shape in reverse: the guarded
            # (baseline) run reports fewer tests than the mutated run does.
            grows_when_mutated = (
                'import pathlib\n\nif "GUARD" in '
                'pathlib.Path("target.txt").read_text():\n'
                '    print("Ran 1 test")\nelse:\n'
                '    print("FAIL: test_guard_present (fake.Suite.test_guard_present)")\n'
                '    print("Ran 2 tests")\n'
            )
            target = self.tree(root, grows_when_mutated)

            result = probe_runner.measure(self.probe(), root)

            self.assertEqual(result.verdict, "match", result.reasons)
            self.assertEqual(result.reddened, ("test_guard_present",))
            self.assertEqual(result.ran, "2")
            self.assertEqual(result.baseline_ran, "1")
            self.assertEqual(target.read_text(encoding="utf-8"), TARGET)

    def refuse_a_run_that_reported_nothing(self, command: str, suite: str) -> None:
        """One cause, measured twice: the command's own output, then the verdict.

        The precondition is asserted rather than assumed, because `refused` is
        reachable for reasons this test is not about — an unstartable command, a
        stale payload, a containment failure — and a test that read only the
        verdict would pass on every one of them without ever exercising the
        classification it exists to guard.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = self.tree(root, suite)
            before = target.read_bytes()

            observed = probe_runner._run(command, root).output
            self.assertIsNone(probe_runner.reported_test_count(observed), observed)

            result = probe_runner.measure(self.probe(command=command), root)

            self.assertEqual(result.verdict, "refused", result.reasons)
            self.assertIn("baseline-uncollected", result.reasons[0])
            self.assertIn("no `Ran N tests` line", result.reasons[0])
            # The tree really is untouched here, so the refusal is allowed to say
            # so. `AbandonedRunTests` holds the other half of that pair: the same
            # refusal over a tree the command destroyed must not say it.
            self.assertIn("carries no probe mutation", result.reasons[0])
            self.assertEqual(target.read_bytes(), before)

    def test_a_baseline_whose_interpreter_does_not_exist_is_refused(self) -> None:
        """The round's own input, misspelled instead of under-provisioned.

        Without a shell in front of it there is no `command not found` line to
        classify: the refusal is `command-unrunnable:`, one step earlier and one
        step more precise. Asserting it here rather than deleting the case keeps
        the cause covered and records where its refusal moved to.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = self.tree(root, FAKE_SUITE)
            before = target.read_bytes()

            run = probe_runner._run(ABSENT_INTERPRETER, root)
            result = probe_runner.measure(self.probe(command=ABSENT_INTERPRETER), root)

            self.assertIn("command-unrunnable", run.error)
            self.assertEqual(result.verdict, "refused", result.reasons)
            self.assertIn("command-unrunnable", result.reasons[0])
            self.assertIn("baseline run", result.reasons[0])
            self.assertEqual(target.read_bytes(), before)

    def test_a_baseline_that_printed_nothing_is_refused(self) -> None:
        """Silence is the most basic member of the class, and the one the
        derivation from two printed shapes missed entirely."""
        self.refuse_a_run_that_reported_nothing(PRINTS_NOTHING, FAKE_SUITE)

    def test_a_baseline_from_a_runner_this_one_cannot_read_is_refused(self) -> None:
        """Tests really ran here — under a runner whose report this one cannot
        read. Refusing is the honest answer for a runner whose predicted names
        must resolve under `tests/` anyway; measuring would ground a set
        difference on output nothing parsed."""
        self.refuse_a_run_that_reported_nothing(
            f"{sys.executable} fake_suite.py", PYTEST_STYLE_SUITE
        )

    def test_an_ordinary_probe_with_a_red_baseline_is_still_measured(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.tree(root, FAKE_SUITE)

            result = probe_runner.measure(self.probe(), root)

            self.assertEqual(result.verdict, "match", result.reasons)
            self.assertEqual(result.baseline, ("test_known_red",))
            self.assertEqual(result.reddened, ("test_guard_present",))


class DiscoverCollapseProportionTests(unittest.TestCase):
    """`IV-10`: a collapse that does not account for the run is not a collapse.

    The pair below is the proportion, measured against real `unittest discover`
    output. One unimportable module among three that import cleanly is a run
    that executed, and refusing it discards a measurement that was taken; two
    unimportable modules and nothing else is a run that did not execute, and
    measuring it grounds a set difference on the loader.

    Both directions matter, and only the pair rules out the lazy readings: a
    runner that refuses on the presence of the name fails the first, and one
    that stopped refusing altogether — or that refused only a single collapse —
    fails the second.
    """

    def tree(self, root: Path, modules: dict[str, str]) -> Path:
        target = root / "target.txt"
        target.write_text(TARGET, encoding="utf-8")
        package = root / "tests"
        package.mkdir()
        (package / "__init__.py").write_text("", encoding="utf-8")
        for name, body in modules.items():
            (package / name).write_text(body, encoding="utf-8")
        return target

    def probe(self, **overrides: object) -> probe_runner.Probe:
        spec: dict[str, object] = {
            "probe_id": "P",
            "target_path": "target.txt",
            "payload_old": "GUARD\n",
            "payload_new": "",
            "command": DISCOVER_COMMAND,
            "predicted": ("test_guard_present",),
        }
        spec.update(overrides)
        return probe_runner.Probe(**spec)  # type: ignore[arg-type]

    def test_one_unimportable_module_among_many_is_measured_not_refused(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = self.tree(
                root,
                {"test_broken.py": BROKEN_MODULE, "test_target.py": DISCOVERED_TESTS},
            )
            before = target.read_bytes()

            # The precondition, measured rather than assumed: this really is a
            # run that both collapsed a module and executed the rest. Asserting
            # only the verdict would pass on a fixture where the broken module
            # silently stopped being broken.
            baseline = probe_runner._run(DISCOVER_COMMAND, root).output
            self.assertTrue(probe_runner.COLLECTION_FAILURE.search(baseline), baseline)
            self.assertGreater(probe_runner.reported_test_count(baseline) or 0, 1)

            result = probe_runner.measure(self.probe(), root)

            self.assertEqual(result.verdict, "match", result.reasons)
            self.assertEqual(result.reddened, ("test_guard_present",))
            self.assertEqual(target.read_bytes(), before)

    def test_a_discover_run_that_collapsed_entirely_is_still_refused(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = self.tree(
                root,
                {
                    "test_broken.py": BROKEN_MODULE,
                    "test_also_broken.py": ALSO_BROKEN_MODULE,
                },
            )
            before = target.read_bytes()

            baseline = probe_runner._run(DISCOVER_COMMAND, root).output
            # Two stand-ins and two reported tests: the collapse accounts for
            # the whole run, which is what makes refusing it correct.
            self.assertEqual(len(probe_runner.COLLECTION_FAILURE.findall(baseline)), 2)
            self.assertEqual(probe_runner.reported_test_count(baseline), 2)

            result = probe_runner.measure(self.probe(), root)

            self.assertEqual(result.verdict, "refused", result.reasons)
            self.assertIn("baseline-uncollected", result.reasons[0])
            self.assertIn("failed to import", result.reasons[0])
            self.assertEqual(target.read_bytes(), before)


class UncollectedReasonVocabularyTests(unittest.TestCase):
    """Every reason the classification can return, against a measured input.

    The reasons are read out of the shipped file rather than restated here.
    Restating them would be a second copy of the rule, and the copy is what goes
    stale; reading them means a return added to `uncollected_reason` without a
    measured input recorded beside it fails here, and a return deleted fails
    too. That is the `MEASURED_CASES` shape CLAUDE.md records — a guard that
    iterates a constant must also assert that constant against something derived
    from the artifact, or emptying the constant leaves it green with no
    subjects.
    """

    def returned_literals(self) -> tuple[set[str], bool]:
        """The leading text of every `return` in `uncollected_reason`.

        The second element says whether the collected branch — the one that
        returns `""` — still exists, because a function that lost it would
        refuse every run and satisfy every refusal assertion in this file.
        """
        tree = ast.parse(RUNNER.read_text(encoding="utf-8"))
        function = next(
            node
            for node in ast.walk(tree)
            if isinstance(node, ast.FunctionDef) and node.name == "uncollected_reason"
        )
        leading: set[str] = set()
        collected_branch = False
        for node in ast.walk(function):
            if not isinstance(node, ast.Return) or node.value is None:
                continue
            text = leading_literal(node.value)
            self.assertIsNotNone(text, f"a non-literal return: {ast.dump(node)}")
            if text:
                leading.add(text)
            else:
                collected_branch = True
        return leading, collected_branch

    def declaring(self, reason: str, declared: set[str], case: str) -> str:
        """The one shipped literal `reason` begins with."""
        starts = sorted(text for text in declared if reason.startswith(text))
        self.assertEqual(
            len(starts),
            1,
            f"{case}: {reason!r} matches {starts} of the shipped reasons "
            f"{sorted(declared)}",
        )
        return starts[0]

    def test_every_reason_the_function_can_return_is_measured_here(self) -> None:
        declared, collected_branch = self.returned_literals()

        # The anchors. An extractor that quietly stopped matching returns the
        # empty set, and the empty set equals every empty measured set.
        self.assertTrue(collected_branch, "no branch returns the collected `''`")
        self.assertGreaterEqual(
            len(declared),
            3,
            "the general case and its two named sub-cases are three reasons; "
            f"the file yields {sorted(declared)}",
        )

        measured = {
            self.declaring(probe_runner.uncollected_reason(output), declared, case)
            for case, output in MEASURED_UNCOLLECTED_OUTPUTS.items()
        }

        self.assertEqual(
            measured,
            declared,
            "every reason the shipped function can return needs an output here "
            "that produces it; never returned by any measured output: "
            f"{sorted(declared - measured)}",
        )

    def test_a_run_that_executed_is_classified_as_collected(self) -> None:
        """The other direction, and the one the proportion rule turns on.

        There is nothing in the artifact to enumerate against here — the
        collected branch is one `return ""` — so the constant carries a floor
        instead, which is what stops it from being emptied.
        """
        self.assertGreaterEqual(len(MEASURED_COLLECTED_OUTPUTS), 3)
        for case, output in MEASURED_COLLECTED_OUTPUTS.items():
            with self.subTest(case=case):
                self.assertEqual(probe_runner.uncollected_reason(output), "", case)

    def test_the_reported_count_is_the_one_the_table_prints(self) -> None:
        """One answer to "how many tests ran".

        A chained command reports twice, so a runner that read the first line
        for one purpose and summed for the other could refuse a run on one count
        and print another beside it.
        """
        chained = MEASURED_COLLECTED_OUTPUTS["two chained runs, one of them collapsed"]

        self.assertEqual(probe_runner.reported_test_count(chained), 301)
        self.assertEqual(probe_runner.ran_count(chained), "301")
        self.assertIsNone(probe_runner.reported_test_count(""))
        self.assertEqual(probe_runner.ran_count(""), "?")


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
        (root / "fake_suite.py").write_text(suite, encoding="utf-8")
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

    def test_interrupting_managed_swift_restores_and_removes_its_temp(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "temp").mkdir()
            target = root / "target.txt"
            target.write_bytes(b"before")
            swift = root / "swift"
            swift.write_text(
                f"#!{sys.executable}\n"
                "import os, time\n"
                "from pathlib import Path\n"
                "Path('inside-window').write_text(os.environ['TMPDIR'])\n"
                "time.sleep(30)\n"
            )
            swift.chmod(0o755)
            runner = subprocess.Popen(
                [
                    sys.executable,
                    "-c",
                    "from pathlib import Path\n"
                    "from tools import probe_runner as runner\n"
                    "import sys\n"
                    "root = Path(sys.argv[1])\n"
                    "runner._MANAGED_TEMP.set(root / 'temp')\n"
                    "target = root / 'target.txt'\n"
                    "with runner._MutationWindow(target, b'before', 0o644) as window:\n"
                    "    target.write_bytes(b'mutation')\n"
                    "    runner._run('./swift test', root, timeout=20, window=window)\n",
                    os.fspath(root),
                ],
                cwd=ROOT,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            try:
                self.wait_for_the_window(root, runner)
                self.assertEqual(target.read_bytes(), b"mutation")
                runner.terminate()
                runner.communicate(timeout=HANG_SECONDS)
                self.assertEqual(runner.returncode, -signal.SIGTERM)
                self.assertEqual(target.read_bytes(), b"before")
                self.assertEqual(list((root / "temp").iterdir()), [])
            finally:
                if runner.poll() is None:
                    runner.terminate()
                    runner.communicate(timeout=HANG_SECONDS)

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
                command_pid = int((root / "command-pid").read_text(encoding="utf-8"))
                group = os.getpgid(command_pid)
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
                            "command": f'{sys.executable} -c "pass"',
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


class AbandonedRunTests(unittest.TestCase):
    """`CR-10`: a probe that ends badly must not take the round's evidence with it.

    The measured failure was a two-probe spec whose second command `chmod 444`d
    the target: exit 1, **stdout empty**, a `PermissionError` traceback, and the
    target left `[]` at mode 444. Three losses in one — the tree stayed
    corrupted, every already-measured result was discarded before `report` ran,
    and nothing named the file left mutated.

    The three tests below are the three ways a probe can end other than by
    returning a measurement: a restore that fails without raising, one that
    raises, and an exception that leaves the tree intact. The last is separated
    on purpose. Reporting it as `restore-failed` would abandon the rest of a run
    whose tree is fine, so the wrapper measures the tree instead of assuming it.
    """

    def spec_file(self, root: Path, probes: list[dict[str, object]]) -> Path:
        path = root / "probes.json"
        path.write_text(json.dumps({"probes": probes}), encoding="utf-8")
        return path

    def second_probe(self) -> dict[str, object]:
        """A probe that would run cleanly, so being abandoned is visible."""
        return {
            "probe_id": "P2",
            "target_path": "other.txt",
            "payload_old": "KEEP\n",
            "payload_new": "",
            "command": (
                sys.executable
                + " -c \"import shutil; shutil.copyfile('other.txt', 'second-ran')\""
            ),
            "predicted_reddened_tests": [],
            "green_control": "nothing reads the other file",
        }

    def tree(self, root: Path) -> Path:
        (root / "sub").mkdir()
        target = root / "sub" / "target.txt"
        target.write_text(TARGET, encoding="utf-8")
        (root / "other.txt").write_text("KEEP\n", encoding="utf-8")
        return target

    def test_a_failed_restore_names_the_path_and_abandons_the_rest_of_the_run(
        self,
    ) -> None:
        """A restore that cannot land, caused by a command that deletes the tree.

        No patch anywhere: the command removes the directory its own target
        lives in, so the snapshot has nowhere to go back to. What the run must
        still do is print the table, say which path is left mutated, and refuse
        to measure the probe that follows against a tree the runner changed.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = self.tree(root)
            # `main` resolves the root it is given, so the path in the message is
            # the resolved one — read it while the file is still there to resolve.
            named = target.resolve()
            (root / "destroy.py").write_text(DESTROYS_ITS_DIRECTORY, encoding="utf-8")
            spec = self.spec_file(
                root,
                [
                    {
                        "probe_id": "P1",
                        "target_path": "sub/target.txt",
                        "payload_old": "GUARD\n",
                        "payload_new": "",
                        "command": f"{sys.executable} destroy.py",
                        "predicted_reddened_tests": ["test_guard_present"],
                    },
                    self.second_probe(),
                ],
            )

            code, stdout, _ = run_main_in_process(
                "--spec", str(spec), "--root", str(root)
            )

            self.assertEqual(code, 1)
            self.assertIn("| Probe | Verdict |", stdout)
            self.assertIn("| `P1` | restore-failed |", stdout)
            self.assertIn(f"working tree left mutated at {named}", stdout)
            self.assertIn("| `P2` | abandoned |", stdout)
            self.assertIn("run-abandoned", stdout)
            self.assertFalse((root / "second-ran").exists())

    def test_a_restore_that_raises_is_reported_rather_than_escaping(self) -> None:
        """The measured failure itself: `PermissionError` out of the restore.

        It is raised from the restore rather than from a `chmod`, because the
        rule is about any exception crossing the window, and a mode change that
        happens to be survivable on one filesystem would test the filesystem.
        The tree is asserted to be genuinely mutated afterwards, so the verdict
        is a measurement of the tree and not a guess about it.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = self.tree(root)
            named = target.resolve()
            (root / "quiet.py").write_text('print("Ran 1 test")\n', encoding="utf-8")
            spec = self.spec_file(
                root,
                [
                    {
                        "probe_id": "P1",
                        "target_path": "sub/target.txt",
                        "payload_old": "GUARD\n",
                        "payload_new": "",
                        "command": f"{sys.executable} quiet.py",
                        "predicted_reddened_tests": ["test_guard_present"],
                    },
                    self.second_probe(),
                ],
            )
            installed = {
                number: signal.getsignal(number)
                for number in (signal.SIGTERM, signal.SIGINT)
            }

            with mock.patch.object(
                probe_runner._MutationWindow,
                "restore",
                side_effect=PermissionError("read-only file system"),
            ):
                code, stdout, _ = run_main_in_process(
                    "--spec", str(spec), "--root", str(root)
                )

            self.assertEqual(code, 1)
            self.assertIn("| `P1` | restore-failed |", stdout)
            self.assertIn(f"working tree left mutated at {named}", stdout)
            self.assertIn("PermissionError", stdout)
            self.assertIn("| `P2` | abandoned |", stdout)
            self.assertFalse((root / "second-ran").exists())
            # The tree really was left mutated — otherwise the branch above
            # would be reporting a state it never observed.
            self.assertNotIn(b"GUARD", target.read_bytes())
            # And the window handed its signal dispositions back on the way out,
            # which a `close()` that raises would otherwise have skipped.
            for number, disposition in installed.items():
                self.assertIs(signal.getsignal(number), disposition)

    def test_a_probe_that_raises_with_the_tree_intact_lets_the_run_continue(
        self,
    ) -> None:
        """An exception is not by itself a corrupted tree.

        `measure` restores on every path out of the window, so most exceptions
        leave a tree the next probe can still be measured against. The wrapper
        reads the target and says so, rather than abandoning a run for nothing —
        and the run keeps its already-measured evidence either way.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = self.tree(root)
            before = target.read_bytes()
            spec = probe_runner.load_spec(
                self.spec_file(
                    root,
                    [
                        {
                            "probe_id": "P1",
                            "target_path": "sub/target.txt",
                            "payload_old": "GUARD\n",
                            "payload_new": "",
                            "command": f'{sys.executable} -c "pass"',
                            "predicted_reddened_tests": ["test_guard_present"],
                        },
                        self.second_probe(),
                    ],
                )
            )

            with mock.patch.object(
                probe_runner,
                "measure",
                side_effect=[
                    ValueError("boom"),
                    probe_runner.Result("P2", "green-control"),
                ],
            ):
                results = probe_runner.execute(spec, root)

            self.assertEqual(len(results), 2)
            self.assertEqual(results[0].verdict, "refused", results[0].reasons)
            self.assertIn("probe-raised", results[0].reasons[0])
            self.assertIn("ValueError: boom", results[0].reasons[0])
            self.assertIn("byte-identical", results[0].reasons[0])
            # The second probe was measured, not abandoned.
            self.assertEqual(results[1].verdict, "green-control")
            self.assertEqual(target.read_bytes(), before)

    def destroyed_by(self, fixture: str) -> tuple[int, str, Path, Path]:
        """Drive a two-probe spec whose first command destroys its own target.

        Both callers below differ only in *where inside the mutation window* the
        destruction lands, which is the whole subject: the refusal measured in
        there used to be returned straight out of it, so nothing ever read the
        tree back.
        """
        directory = tempfile.mkdtemp()
        root = Path(directory)
        target = self.tree(root)
        # `main` resolves the root it is given, so the path in the message is the
        # resolved one — read it while the file is still there to resolve.
        named = target.resolve()
        (root / "destroy.py").write_text(fixture, encoding="utf-8")
        spec = self.spec_file(
            root,
            [
                {
                    "probe_id": "P1",
                    "target_path": "sub/target.txt",
                    "payload_old": "GUARD\n",
                    "payload_new": "",
                    "command": f"{sys.executable} destroy.py",
                    "predicted_reddened_tests": ["test_guard_present"],
                },
                self.second_probe(),
            ],
        )

        code, stdout, _ = run_main_in_process("--spec", str(spec), "--root", str(root))
        return code, stdout, root, named

    def test_a_baseline_that_destroys_the_tree_is_read_back_and_abandons_the_rest(
        self,
    ) -> None:
        """`IV-04`: every exit from the mutation window passes the same read-back.

        The destruction happens on the BASELINE run, so the refusal the probe
        measures is `mutation-failed:` — the runner reaches its own write and the
        directory is already gone. That refusal returned from inside the window,
        which is why the corrupted tree was never noticed: measured, P1 printed
        `refused / mutation-failed`, the target stayed deleted, no
        `tree-left-mutated:` reason was emitted, and P2 was measured against the
        wreckage and printed `green-control`.
        """
        code, stdout, root, named = self.destroyed_by(
            DESTROYS_ITS_DIRECTORY_ON_THE_BASELINE
        )

        self.assertEqual(code, 1)
        self.assertIn("| `P1` | restore-failed |", stdout)
        self.assertIn(f"working tree left mutated at {named}", stdout)
        # The in-window reason rides along rather than being replaced by the
        # tree verdict: both are true and the probe author needs both.
        self.assertIn("mutation-failed", stdout)
        self.assertIn("| `P2` | abandoned |", stdout)
        self.assertIn("run-abandoned", stdout)
        self.assertFalse((root / "second-ran").exists())
        self.assertFalse((root / "sub" / "target.txt").exists())

    def test_a_refusal_never_claims_a_tree_nothing_read_back(self) -> None:
        """The sibling one step earlier, and the false assertion it printed.

        Here the command destroys the tree and reports nothing, so the refusal
        measured inside the window is `baseline-uncollected:` — whose message
        asserted, verbatim, that the target `carries no probe mutation`, about a
        file it had just watched be deleted. The claim is now made only by the
        read-back that can support it.
        """
        code, stdout, root, named = self.destroyed_by(
            DESTROYS_ITS_DIRECTORY_BEFORE_COLLECTING
        )

        self.assertEqual(code, 1)
        self.assertIn("| `P1` | restore-failed |", stdout)
        self.assertIn(f"working tree left mutated at {named}", stdout)
        self.assertIn("baseline-uncollected", stdout)
        self.assertNotIn("carries no probe mutation", stdout)
        self.assertIn("| `P2` | abandoned |", stdout)
        self.assertFalse((root / "second-ran").exists())


class RefusalVocabularyTests(unittest.TestCase):
    """The docstring and the code, checked against each other in both directions.

    `CR-08` was not a missing check so much as a documented one: the module
    docstring stated containment as the first refusal, `validate` implemented
    two of its three clauses, and nothing anywhere read the sentence. Prose that
    binds no assertion is the sixth guard shape this repository has shipped and
    had to fix. So the refusal vocabulary is derived from the artifact twice —
    once from the docstring, once from the reason strings the module actually
    emits — and the two sets must be equal.

    Both sets are asserted non-empty and anchored, because two extractors that
    quietly stop matching would agree on the empty set and pass.
    """

    EMITTED = re.compile(r"^([a-z]+(?:-[a-z]+)+): ")
    DECLARED = re.compile(r"`([a-z]+(?:-[a-z]+)+):`")

    def vocabularies(self) -> tuple[set[str], set[str]]:
        tree = ast.parse(RUNNER.read_text(encoding="utf-8"))
        docstring = ast.get_docstring(tree) or ""
        declared = set(self.DECLARED.findall(docstring))
        emitted: set[str] = set()
        for node in ast.walk(tree):
            text = leading_literal(node)
            if text is None or text == docstring:
                continue
            if match := self.EMITTED.match(text):
                emitted.add(match.group(1))
        return declared, emitted

    def test_every_refusal_code_is_both_documented_and_emitted(self) -> None:
        declared, emitted = self.vocabularies()

        # The anchors: a collapsed extractor returns nothing, and nothing equals
        # nothing, so the equality below would pass while measuring no rule.
        self.assertIn("target-outside-root", declared)
        self.assertIn("target-outside-root", emitted)
        self.assertGreater(len(declared), 5)
        self.assertEqual(
            declared,
            emitted,
            "every refusal code the module emits must be named in its docstring "
            "and every code the docstring names must be emitted somewhere; "
            f"documented and never emitted: {sorted(declared - emitted)}; "
            f"emitted and undocumented: {sorted(emitted - declared)}",
        )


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
        return run_main_in_process(*args)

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
            command=f'{sys.executable} -c "pass"',
            predicted=("test_a",),
        )
        with contextlib.redirect_stdout(out):
            probe_runner.report(results, probe_runner.Spec(probes=[measured]))
        rendered = out.getvalue()

        self.assertIn("| `PROBE-SET` | match | test_b, test_a |", rendered)
        self.assertIn("| `PROBE-GREEN` | green-control | — | ran=42 |", rendered)

    def test_the_table_prints_both_counts_when_a_baseline_is_known(self) -> None:
        """`LCR-12`: a collection loss must be visible in the table, not only in
        prose — so a result carrying `baseline_ran` prints `ran=<probed>/
        <baseline>` even on a refused row, alongside its refusal reason."""
        out = io.StringIO()
        results = [
            probe_runner.Result(
                "PROBE-MATCH", "match", reddened=("test_a",), ran="2", baseline_ran="2"
            ),
            probe_runner.Result(
                "PROBE-SHRUNK",
                "refused",
                reasons=("collection-shrunk: the mutation collected 1 tests",),
                ran="1",
                baseline_ran="3",
            ),
        ]
        measured = probe_runner.Probe(
            probe_id="PROBE-MATCH",
            target_path=GUARD_FILE,
            payload_old="x",
            payload_new="y",
            command=f'{sys.executable} -c "pass"',
            predicted=("test_a",),
        )
        with contextlib.redirect_stdout(out):
            probe_runner.report(results, probe_runner.Spec(probes=[measured]))
        rendered = out.getvalue()

        self.assertIn(
            "| `PROBE-MATCH` | match | test_a | ran=2/2 |",
            rendered,
        )
        self.assertIn(
            "| `PROBE-SHRUNK` | refused | — | collection-shrunk: the mutation "
            "collected 1 tests; ran=1/3 |",
            rendered,
        )


class _GroupedProbeFixture:
    SUITE = """import pathlib

text = pathlib.Path("target.txt").read_text()
for token, name in (("ALPHA", "test_alpha"), ("BETA", "test_beta"), ("GAMMA", "test_gamma")):
    if token not in text:
        print(f"FAIL: {name} (fake.Grouped.{name})")
print("Ran 3 tests")
"""

    def tree(self, root: Path) -> bytes:
        target = root / "target.txt"
        target.write_text("ALPHA\nBETA\nGAMMA\n", encoding="utf-8")
        (root / "grouped_suite.py").write_text(self.SUITE, encoding="utf-8")
        return target.read_bytes()

    @staticmethod
    def probe(
        probe_id: str,
        payload_old: str,
        predicted: list[str],
        *,
        target: str = "target.txt",
        command: str | None = None,
    ) -> dict[str, object]:
        canonical = [
            name if "." in name else f"fake.Grouped.{name}" for name in predicted
        ]
        return {
            "probe_id": probe_id,
            "target_path": target,
            "payload_old": payload_old,
            "payload_new": "",
            "command": command or f"{sys.executable} grouped_suite.py",
            "predicted_reddened_tests": canonical,
        }

    @staticmethod
    def plan(groups: list[dict[str, object]]) -> dict[str, object]:
        for index, group in enumerate(groups):
            group["command_group_id"] = "C1"
            group["planned_baseline_source"] = "measured" if index == 0 else "inherited"
            group["planned_mutation_actions"] = 1
            group["planned_total_actions"] = 2 if index == 0 else 1
        selected = [
            member["assertion_id"]
            for group in groups
            for member in group["members"]  # type: ignore[union-attr]
        ]
        return {
            "raw_assertion_count": 9,
            "selected_assertions": selected,
            "pilot_group_ids": [groups[0]["group_id"]],
            "planned_total_actions": len(groups) + 1,
            "groups": groups,
        }

    @staticmethod
    def group(
        group_id: str,
        probe_id: str,
        members: list[tuple[str, list[str]]],
        *,
        pilot: bool = False,
    ) -> dict[str, object]:
        group: dict[str, object] = {
            "group_id": group_id,
            "probe_id": probe_id,
            "members": [
                {
                    "assertion_id": assertion_id,
                    "predicted_reddened_tests": [
                        name if "." in name else f"fake.Grouped.{name}"
                        for name in predicted
                    ],
                }
                for assertion_id, predicted in members
            ],
        }
        if pilot:
            group["pilot_compile_safety"] = (
                "deletes complete newline-terminated tokens; Python remains parseable"
            )
        return group

    @staticmethod
    def load(
        root: Path, probes: list[dict[str, object]], plan: dict[str, object] | None
    ) -> probe_runner.Spec:
        payload: dict[str, object] = {"probes": probes}
        if plan is not None:
            payload["evidence_plan"] = plan
        return probe_runner.parse_spec_bytes(
            json.dumps(payload).encode(), "fixture.json"
        )


class GroupedProbePlanExecutionTests(_GroupedProbeFixture, unittest.TestCase):
    """IMPL-04 plan math, membership, pilot, and stop-series contracts."""

    def valid_input(
        self,
    ) -> tuple[list[dict[str, object]], dict[str, object]]:
        probes = [
            self.probe("P1", "ALPHA\nBETA\n", ["test_alpha", "test_beta"]),
            self.probe("P2", "GAMMA\n", ["test_gamma"]),
        ]
        groups = [
            self.group(
                "G1",
                "P1",
                [
                    ("assert-alpha", ["test_alpha"]),
                    ("assert-beta", ["test_beta"]),
                ],
                pilot=True,
            ),
            self.group("G2", "P2", [("assert-gamma", ["test_gamma"])]),
        ]
        return probes, self.plan(groups)

    def test_integer_formula_and_exact_ordered_membership_are_validated(self) -> None:
        probes, plan = self.valid_input()
        spec = self.load(Path("."), probes, plan)
        self.assertEqual(spec.errors, [])
        assert spec.evidence_plan is not None
        self.assertEqual(spec.evidence_plan.raw_assertion_count, 9)
        self.assertEqual(spec.evidence_plan.sample_size, 3)
        self.assertEqual(
            spec.evidence_plan.selected_assertions,
            ("assert-alpha", "assert-beta", "assert-gamma"),
        )
        self.assertEqual(spec.evidence_plan.planned_total_actions, 3)
        self.assertEqual(
            [group.planned_baseline_source for group in spec.evidence_plan.groups],
            ["measured", "inherited"],
        )

        cases: list[tuple[str, object, str]] = []
        wrong_order = json.loads(json.dumps(plan))
        wrong_order["selected_assertions"] = [
            "assert-beta",
            "assert-alpha",
            "assert-gamma",
        ]
        cases.append(("ordered coverage", wrong_order, "exactly once"))
        wrong_union = json.loads(json.dumps(plan))
        wrong_union["groups"][0]["members"][1]["predicted_reddened_tests"] = [
            "test_gamma"
        ]
        cases.append(("direct union", wrong_union, "direct union"))
        no_safety = json.loads(json.dumps(plan))
        del no_safety["groups"][0]["pilot_compile_safety"]
        cases.append(("pilot rationale", no_safety, "pilot_compile_safety"))
        non_string = json.loads(json.dumps(plan))
        non_string["selected_assertions"][0] = 7
        cases.append(("strict identity", non_string, "must be strings"))
        non_string_prediction = json.loads(json.dumps(plan))
        non_string_prediction["groups"][0]["members"][0]["predicted_reddened_tests"] = [
            7
        ]
        cases.append(
            ("strict member prediction", non_string_prediction, "must be strings")
        )
        non_string_group = json.loads(json.dumps(plan))
        non_string_group["groups"][0]["group_id"] = 7
        cases.append(("strict group identity", non_string_group, "must be strings"))
        no_action_total = json.loads(json.dumps(plan))
        del no_action_total["planned_total_actions"]
        cases.append(("missing action total", no_action_total, "planned_total_actions"))
        wrong_baseline = json.loads(json.dumps(plan))
        wrong_baseline["groups"][1]["planned_baseline_source"] = "measured"
        cases.append(("baseline plan", wrong_baseline, "must be inherited"))
        wrong_mutation_cost = json.loads(json.dumps(plan))
        wrong_mutation_cost["groups"][0]["planned_mutation_actions"] = 0
        cases.append(("mutation action plan", wrong_mutation_cost, "must equal 1"))
        collision = json.loads(json.dumps(plan))
        collision["groups"][0]["members"][1]["predicted_reddened_tests"] = [
            "other.Class.test_alpha"
        ]
        collision_probes = json.loads(json.dumps(probes))
        collision_probes[0]["predicted_reddened_tests"] = [
            "suite.Class.test_alpha",
            "other.Class.test_alpha",
        ]
        cases.append(("normalization collision", collision, "collapse"))

        for name, bad_plan, expected in cases:
            with self.subTest(case=name):
                chosen_probes = (
                    collision_probes if name == "normalization collision" else probes
                )
                rejected = self.load(Path("."), chosen_probes, bad_plan)  # type: ignore[arg-type]
                self.assertTrue(rejected.plan_errors)
                self.assertIn(expected, "\n".join(rejected.plan_errors))

        non_string_probe = json.loads(json.dumps(probes))
        non_string_probe[0]["predicted_reddened_tests"] = [7]
        rejected = self.load(Path("."), non_string_probe, plan)
        self.assertIn("entries must be strings", "\n".join(rejected.errors))

        overlapping_plan = json.loads(json.dumps(plan))
        overlapping_plan["groups"][0]["members"][0]["predicted_reddened_tests"] = [
            "suite.Case.test_alpha"
        ]
        overlapping_plan["groups"][0]["members"][1]["predicted_reddened_tests"] = [
            "suite.Case.test_alpha"
        ]
        overlapping_probes = json.loads(json.dumps(probes))
        overlapping_probes[0]["predicted_reddened_tests"] = ["suite.Case.test_alpha"]
        rejected = self.load(Path("."), overlapping_probes, overlapping_plan)
        self.assertIn("batch-wide disjoint", "\n".join(rejected.plan_errors))

        cross_group_plan = json.loads(json.dumps(plan))
        cross_group_plan["groups"][0]["members"][0]["predicted_reddened_tests"] = [
            "a.Case.test_shared"
        ]
        cross_group_plan["groups"][1]["members"][0]["predicted_reddened_tests"] = [
            "b.Other.test_shared"
        ]
        cross_group_probes = json.loads(json.dumps(probes))
        cross_group_probes[0]["predicted_reddened_tests"] = [
            "a.Case.test_shared",
            "fake.Grouped.test_beta",
        ]
        cross_group_probes[1]["predicted_reddened_tests"] = ["b.Other.test_shared"]
        rejected = self.load(Path("."), cross_group_probes, cross_group_plan)
        errors = "\n".join(rejected.plan_errors)
        self.assertIn("across evidence_plan", errors)
        self.assertIn("batch-wide disjoint", errors)

    def test_grouped_plan_measures_each_scenario_baseline(self) -> None:
        probes = [
            {
                **self.probe(
                    "P1", "ALPHA\n", ["test_alpha"], command="bash ci/scenario.sh"
                ),
                "scenario_identity": "scenario-one",
                "scenario_count": 6,
            },
            {
                **self.probe(
                    "P2", "BETA\n", ["test_beta"], command="bash ci/scenario.sh"
                ),
                "scenario_identity": "scenario-two",
                "scenario_count": 6,
            },
        ]
        groups = [
            self.group("G1", "P1", [("assert-one", ["test_alpha"])], pilot=True),
            self.group("G2", "P2", [("assert-two", ["test_beta"])]),
        ]
        plan = self.plan(groups)
        plan["raw_assertion_count"] = 4
        plan["planned_total_actions"] = 4
        for index, group in enumerate(plan["groups"]):
            group["command_group_id"] = f"C{index + 1}"
            group["planned_baseline_source"] = "measured"
            group["planned_total_actions"] = 2

        accepted = self.load(Path("."), probes, plan)

        self.assertEqual(accepted.errors, [])
        self.assertEqual(accepted.plan_errors, [])
        assert accepted.evidence_plan is not None
        self.assertEqual(
            [group.planned_baseline_source for group in accepted.evidence_plan.groups],
            ["measured", "measured"],
        )
        self.assertEqual(
            [group.command_group_id for group in accepted.evidence_plan.groups],
            ["C1", "C2"],
        )

        unsafe_plan = json.loads(json.dumps(plan))
        unsafe_plan["groups"][1]["command_group_id"] = "C1"
        unsafe_plan["groups"][1]["planned_baseline_source"] = "inherited"
        unsafe_plan["groups"][1]["planned_total_actions"] = 1
        unsafe_plan["planned_total_actions"] = 3
        rejected = self.load(Path("."), probes, unsafe_plan)
        self.assertIn(
            "planned_baseline_source must be measured for this exact consecutive "
            "command+target sequence",
            "\n".join(rejected.plan_errors),
        )

    def test_an_invalid_plan_refuses_before_execution_rather_than_degrading(
        self,
    ) -> None:
        probes, _plan = self.valid_input()
        spec = probe_runner.parse_spec_bytes(
            json.dumps({"probes": probes, "evidence_plan": None}).encode(),
            "invalid-plan.json",
        )

        with mock.patch.object(probe_runner, "_run_probe") as run_probe:
            batch = probe_runner.execute_with_evidence(spec, Path("."))

        # Nothing ran: the plan is the measurement its author asked for, and a
        # singleton batch would answer a question nobody put.
        self.assertEqual(run_probe.call_count, 0)
        evidence = batch.as_dict()
        self.assertEqual(evidence["selection"]["mode"], "refused")
        self.assertEqual(
            evidence["selection"]["reason"],
            "evidence-plan-invalid-before-allocation",
        )
        self.assertNotIn("candidate", evidence["selection"]["reason"])
        self.assertFalse(evidence["fail_stop"]["automatic_fallback_executed"])
        self.assertFalse(batch.ok)
        self.assertTrue(all(row.verdict == "refused" for row in batch.results))
        self.assertTrue(
            all(
                row.reasons[0].startswith("grouped-plan-refused: ")
                for row in batch.results
            )
        )

    def test_pathological_json_integer_is_a_named_parse_refusal(self) -> None:
        payload = (
            b'{"probes":[],"evidence_plan":{"raw_assertion_count":'
            + b"9" * 5000
            + b"}}"
        )

        spec = probe_runner.parse_spec_bytes(payload, "huge-a.json")

        self.assertEqual(len(spec.errors), 1)
        self.assertIn("unreadable probe spec", spec.errors[0])

    def test_a_pilot_mismatch_stops_and_records_every_remaining_action(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            before = self.tree(root)
            probes, plan = self.valid_input()
            # The written prediction still covers both members, but this honest
            # mutation removes only ALPHA. BETA therefore stays green.
            probes[0]["payload_old"] = "ALPHA\n"
            spec = self.load(root, probes, plan)
            self.assertEqual(spec.errors, [])

            with mock.patch.object(
                probe_runner, "_run", wraps=probe_runner._run
            ) as counted:
                batch = probe_runner.execute_with_evidence(spec, root)

            self.assertEqual(counted.call_count, 2, "pilot baseline plus mutation only")
            self.assertEqual(
                [row.verdict for row in batch.results], ["mismatch", "skipped"]
            )
            self.assertEqual((root / "target.txt").read_bytes(), before)
            payload = batch.as_dict()
            self.assertTrue(payload["fail_stop"]["triggered"])
            self.assertEqual(payload["fail_stop"]["remaining_skipped"], 1)
            self.assertEqual(payload["fail_stop"]["recommendation"], "singleton")
            self.assertFalse(payload["fail_stop"]["automatic_fallback_executed"])
            self.assertEqual(payload["economics"]["F"], 1)

    def test_a_failure_from_the_wrong_module_cannot_satisfy_a_group_member(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.tree(root)
            probes, plan = self.valid_input()
            probes[0]["predicted_reddened_tests"] = [
                "expected.Grouped.test_alpha",
                "expected.Grouped.test_beta",
            ]
            plan["groups"][0]["members"][0]["predicted_reddened_tests"] = [
                "expected.Grouped.test_alpha"
            ]
            plan["groups"][0]["members"][1]["predicted_reddened_tests"] = [
                "expected.Grouped.test_beta"
            ]
            spec = self.load(root, probes, plan)
            self.assertEqual(spec.errors, [])

            batch = probe_runner.execute_with_evidence(spec, root)

            self.assertEqual(batch.results[0].verdict, "mismatch")
            self.assertEqual(
                set(batch.results[0].reddened),
                {"fake.Grouped.test_alpha", "fake.Grouped.test_beta"},
            )
            self.assertEqual(batch.results[1].verdict, "skipped")

    def test_every_grouped_failure_class_skips_the_remaining_series(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.tree(root)
            probes, plan = self.valid_input()
            spec = self.load(root, probes, plan)
            outcomes = (
                probe_runner.Result("P1", "mismatch"),
                probe_runner.Result("P1", "green-control"),
                probe_runner.Result("P1", "refused", ("probed-uncollected: no suite",)),
                probe_runner.Result(
                    "P1", "refused", ("compile-failure: invalid syntax",)
                ),
                probe_runner.Result("P1", "refused", ("command-unrunnable: refused",)),
                probe_runner.Result("P1", "restore-failed"),
            )
            for outcome in outcomes:
                with (
                    self.subTest(outcome=outcome.reasons or outcome.verdict),
                    mock.patch.object(
                        probe_runner, "_run_probe", return_value=outcome
                    ) as run_probe,
                ):
                    batch = probe_runner.execute_with_evidence(spec, root)
                    self.assertEqual(run_probe.call_count, 1)
                    self.assertEqual(batch.results[0].verdict, outcome.verdict)
                    self.assertEqual(batch.results[1].verdict, "skipped")
                    self.assertFalse(batch.ok)
                    evidence = batch.as_dict()
                    self.assertTrue(evidence["fail_stop"]["triggered"])
                    self.assertEqual(
                        evidence["fail_stop"]["recommendation"], "singleton"
                    )
                    self.assertFalse(
                        evidence["fail_stop"]["automatic_fallback_executed"]
                    )


class ProbeBatchEconomicsTests(_GroupedProbeFixture, unittest.TestCase):
    """IMPL-04 observed C/G/action economics and legacy singleton control."""

    def successful_input(
        self,
    ) -> tuple[list[dict[str, object]], dict[str, object]]:
        probes = [
            self.probe("P1", "ALPHA\nBETA\n", ["test_alpha", "test_beta"]),
            self.probe("P2", "GAMMA\n", ["test_gamma"]),
        ]
        groups = [
            self.group(
                "G1",
                "P1",
                [("assert-alpha", ["test_alpha"]), ("assert-beta", ["test_beta"])],
                pilot=True,
            ),
            self.group("G2", "P2", [("assert-gamma", ["test_gamma"])]),
        ]
        return probes, self.plan(groups)

    def test_same_command_target_costs_C_plus_G_and_restores_each_group(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            before = self.tree(root)
            probes, plan = self.successful_input()
            spec = self.load(root, probes, plan)

            batch = probe_runner.execute_with_evidence(spec, root)
            evidence = batch.as_dict()

            self.assertTrue(batch.ok, evidence)
            self.assertEqual(evidence["economics"]["A"], 9)
            self.assertEqual(evidence["economics"]["S"], 3)
            self.assertEqual(evidence["economics"]["G"], 2)
            self.assertEqual(evidence["economics"]["C"], 1)
            self.assertEqual(evidence["economics"]["F"], 0)
            plan = evidence["pre_run_action_plan"]
            self.assertEqual(plan["basis"], "declared-and-validated-before-execution")
            self.assertEqual(plan["planned_measured_baselines"], 1)
            self.assertEqual(plan["planned_inherited_baselines"], 1)
            self.assertEqual(plan["planned_mutation_actions"], 2)
            self.assertEqual(plan["planned_total_actions"], 3)
            self.assertEqual(
                [row["planned_baseline_source"] for row in plan["groups"]],
                ["measured", "inherited"],
            )
            self.assertEqual(
                [row["planned_total_actions"] for row in plan["groups"]], [2, 1]
            )
            self.assertEqual(evidence["counters"]["command_actions"], 3)
            self.assertEqual(evidence["economics"]["full_singleton_actions_2S"], 6)
            self.assertEqual(evidence["counters"]["baselines_measured"], 1)
            self.assertEqual(evidence["counters"]["baselines_inherited"], 1)
            self.assertEqual(evidence["counters"]["restorations_verified"], 2)
            self.assertEqual((root / "target.txt").read_bytes(), before)
            self.assertGreaterEqual(evidence["duration"]["total_seconds"], 0.0)

    def test_legacy_spec_stays_full_singleton_and_does_not_group_fail_stop(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            before = self.tree(root)
            probes = [
                self.probe("P1", "ALPHA\n", ["test_beta"]),
                self.probe("P2", "GAMMA\n", ["test_gamma"]),
            ]
            spec = self.load(root, probes, None)

            batch = probe_runner.execute_with_evidence(spec, root)

            self.assertEqual(
                [row.verdict for row in batch.results], ["mismatch", "match"]
            )
            self.assertEqual(batch.as_dict()["mode"], "singleton")
            self.assertFalse(batch.as_dict()["fail_stop"]["triggered"])
            self.assertEqual((root / "target.txt").read_bytes(), before)


class DefaultOptimizationAdmissionTests(_GroupedProbeFixture, unittest.TestCase):
    """OP-04: grouping has a closed V3 selector before any future admission."""

    def valid_input(
        self,
    ) -> tuple[list[dict[str, object]], dict[str, object]]:
        probes = [
            self.probe("P1", "ALPHA\nBETA\n", ["test_alpha", "test_beta"]),
            self.probe("P2", "GAMMA\n", ["test_gamma"]),
        ]
        groups = [
            self.group(
                "G1",
                "P1",
                [("assert-alpha", ["test_alpha"]), ("assert-beta", ["test_beta"])],
                pilot=True,
            ),
            self.group("G2", "P2", [("assert-gamma", ["test_gamma"])]),
        ]
        return probes, self.plan(groups)

    def test_a_valid_plan_alone_selects_grouped_evidence(self) -> None:
        probes, plan = self.valid_input()
        grouped = self.load(Path("."), probes, plan)
        self.assertEqual(grouped.errors, [])
        self.assertTrue(grouped.grouping_requested)
        self.assertEqual(grouped.selection["mode"], "grouped")
        self.assertEqual(
            grouped.selection["reason"], "valid-attributable-evidence-plan"
        )

        omitted = probe_runner.parse_spec_bytes(
            json.dumps({"probes": probes}).encode(), "no-plan.json"
        )
        self.assertEqual(omitted.errors, [])
        self.assertFalse(omitted.grouping_requested)
        self.assertIsNone(omitted.evidence_plan)
        self.assertEqual(omitted.selection["mode"], "singleton")
        self.assertEqual(omitted.selection["reason"], "evidence-plan-omitted")

        invalid = json.loads(json.dumps(plan))
        del invalid["planned_total_actions"]
        refused = self.load(Path("."), probes, invalid)
        self.assertEqual(refused.errors, [])
        self.assertTrue(refused.plan_errors)
        self.assertFalse(refused.grouping_requested)
        self.assertEqual(refused.selection["mode"], "refused")
        self.assertEqual(
            refused.selection["reason"], "evidence-plan-invalid-before-allocation"
        )
        # The renamed reason carries no `candidate-` prefix: it never named a
        # route, and wearing the prefix made a non-route read as one.
        self.assertNotIn("candidate-", refused.selection["reason"])

    def test_the_retired_route_key_is_refused_by_name_and_the_digest_binds_input(
        self,
    ) -> None:
        probes, plan = self.valid_input()
        for retired in (
            "candidate-grouped-v3",
            "full-singleton",
            "group-everything",
            7,
        ):
            with self.subTest(route=retired):
                raw = json.dumps({"grouping_route": retired, "probes": probes}).encode()
                spec = probe_runner.parse_spec_bytes(raw, "retired-route.json")
                self.assertTrue(spec.errors)
                self.assertTrue(
                    any(repr(retired) in error for error in spec.errors), spec.errors
                )
                self.assertEqual(spec.selection["mode"], "refused")
                self.assertEqual(
                    spec.selection,
                    probe_runner.read_grouping_selection(raw, "retired-route.json"),
                )

        first = json.dumps({"probes": probes, "evidence_plan": plan}).encode()
        second = first.replace(b"assert-alpha", b"assert-ALPHA", 1)
        self.assertNotEqual(
            probe_runner.read_grouping_selection(first, "plan.json")["sha256"],
            probe_runner.read_grouping_selection(second, "plan.json")["sha256"],
        )

    def test_no_grouping_route_literal_survives_in_the_runner(self) -> None:
        for retired in ("candidate-grouped-v3", "full-singleton"):
            with self.subTest(retired=retired):
                self.assertNotIn(retired, RUNNER.read_text(encoding="utf-8"))
        self.assertFalse(hasattr(probe_runner, "CANDIDATE_GROUPED_ROUTE"))
        self.assertFalse(hasattr(probe_runner, "FULL_SINGLETON_ROUTE"))
        self.assertFalse(hasattr(probe_runner, "select_grouping_route"))


# `test(` at a statement start, counted without reading a title, so the title
# reader is measured against something that does not share its parsing.
NODE_DECLARATION_LINE = re.compile(
    r"^[ \t]*(?:await[ \t]+)?(?:test|it)(?:\.(?:only|skip|todo))?[ \t]*\(", re.MULTILINE
)


class NodeTestInventoryTests(unittest.TestCase):
    """`IV-03`: a probe spec may name a `node:test` identity.

    Before this arm the inventory enumerated Python `test_*` methods only, so
    a repository's Node titles were refused `predicted-test-unknown` and no
    Node assertion could carry a falsifiability sample at all.

    `design-prototype` — this repository's only Node source — moved to its
    own repository on 2026-09-07
    (`docs/audits/operator-findings-20260907-1003-round-13-package.md#OP-01`).
    Measured here: `git ls-files | grep -E '\\.(js|mjs|cjs)$'` and a whole-tree
    walk pruning `.git`/`node_modules` both return zero matches, so
    `probe_runner.node_test_inventory(ROOT)` is correctly empty rather than
    broken — this repository is no longer a live subject for the Node arm.
    The arm itself stays untouched and generic for whichever target
    repository the toolkit next points at; the tests below measure it against
    a synthetic corpus instead of asserting `ROOT` carries one it does not.
    """

    def test_the_node_arm_is_what_admits_a_node_identity(self) -> None:
        """The mutation control: only the Node arm may enumerate a Node title.

        Stated structurally rather than by editing the module, so it keeps
        holding after this round: the Python inventory alone must not contain
        the identity, and the union must. A synthetic corpus stands in for a
        real one — see the class docstring for why this repository has none.
        """
        identity = "a synthetic identity only the node arm can enumerate"
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / "tests").mkdir()
            (root / "tests" / "test_python.py").write_text(
                "def test_declared(self):\n    pass\n", encoding="utf-8"
            )
            (root / "suite.test.js").write_text(
                f"test('{identity}', () => {{}});\n", encoding="utf-8"
            )

            self.assertNotIn(identity, probe_runner.python_test_inventory(root))
            self.assertIn(identity, probe_runner.node_test_inventory(root))
            self.assertEqual(
                probe_runner.test_inventory(root),
                probe_runner.python_test_inventory(root)
                | probe_runner.node_test_inventory(root),
            )

    def test_the_python_inventory_is_byte_identical_to_the_pre_node_algorithm(
        self,
    ) -> None:
        """`IV-03` is additive, so the Python half must be reproducible exactly."""
        expected: set[str] = set()
        for path in sorted((ROOT / "tests").rglob("*.py")):
            text = path.read_text(encoding="utf-8")
            expected.update(
                match.group(1)
                for line in text.splitlines()
                if (match := probe_runner.TEST_DEFINITION.match(line))
            )

        self.assertEqual(probe_runner.python_test_inventory(ROOT), expected)
        self.assertTrue(expected)
        self.assertTrue(expected <= probe_runner.test_inventory(ROOT))

    def test_every_enumerated_title_occurs_verbatim_in_its_own_source(self) -> None:
        """Extraction integrity: the reader may not invent or garble a name.

        Also cross-checks the count against a regular expression that finds
        declarations without reading their titles, so a title reader that
        silently dropped half the file could not pass. A synthetic corpus
        stands in for a real one — see the class docstring for why this
        repository has none.
        """
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / "suite").mkdir()
            (root / "suite" / "a.test.js").write_text(
                "test('a plain declaration', () => {});\n"
                "it.skip('a skipped declaration', () => {});\n",
                encoding="utf-8",
            )
            (root / "suite" / "b.test.js").write_text(
                "test(`an interpolated ${name} title`, () => {});\n"
                "await test('a multi-line awaited declaration', () => {});\n",
                encoding="utf-8",
            )

            files = node_test_files(root)
            self.assertTrue(files)

            declarations = 0
            titles = 0
            for path in files:
                text = path.read_text(encoding="utf-8")
                found = probe_runner._node_test_names(text)
                for name in found:
                    self.assertIn(name, text, f"{path} does not contain {name!r}")
                declarations += len(NODE_DECLARATION_LINE.findall(text))
                titles += len(found)

            # Every declaration yields a title except the one whose title is an
            # interpolated template literal, which cannot be read without
            # running the suite.
            self.assertEqual(declarations - titles, 1, (declarations, titles))

    def test_a_node_title_carrying_a_dot_resolves_whole_rather_than_truncated(
        self,
    ) -> None:
        """`method_name` alone would refuse a real test whose title has a `.`.

        A synthetic corpus stands in for a real one — see the class docstring
        for why this repository has none.
        """
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / "suite.test.js").write_text(
                "test('v3.2.1 rolls back on a bad probe', () => {});\n",
                encoding="utf-8",
            )

            inventory = probe_runner.test_inventory(root)
            dotted = sorted(
                name for name in probe_runner.node_test_inventory(root) if "." in name
            )

            self.assertTrue(dotted, "no dotted title left to measure the regression on")
            for name in dotted:
                self.assertTrue(probe_runner._resolves(name, inventory))
                self.assertNotIn(probe_runner.method_name(name), inventory)

    def test_a_dotted_python_identity_still_resolves_through_method_name(self) -> None:
        """The comparison `_resolves` adds must not displace the one it had."""
        inventory = probe_runner.test_inventory(ROOT)
        canonical = (
            "tests.test_probe_runner.NodeTestInventoryTests."
            "test_a_dotted_python_identity_still_resolves_through_method_name"
        )

        self.assertNotIn(canonical, inventory)
        self.assertTrue(probe_runner._resolves(canonical, inventory))

    def test_discovery_follows_the_runner_patterns_and_prunes_vendored_trees(
        self,
    ) -> None:
        """The collected set is `node --test`'s own, not a path this repo hard-codes."""
        collected = {
            "a.test.js": True,
            "a.test.mjs": True,
            "a.test.cjs": True,
            "a-test.js": True,
            "a_test.js": True,
            "test-a.js": True,
            "test.js": True,
            "test/anything.js": True,
            "deep/test/nested/anything.js": True,
            "a.js": False,
            "testing.js": False,
            "a.test.ts": True,
            "a.test.cts": True,
            "a.test.mts": True,
            "a.test.txt": False,
            "node_modules/x/a.test.js": False,
            "deep/node_modules/a.test.js": False,
            ".hidden/a.test.js": False,
            "test/../a.js": False,
        }
        for raw, expected in collected.items():
            with self.subTest(path=raw):
                self.assertEqual(
                    probe_runner.is_node_test_path(Path(raw)), expected, raw
                )

    def test_typescript_node_test_files_are_collected(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            sources = {
                "suite/a.test.ts": "test('TypeScript title', () => {});\n",
                "suite/b.test.cts": "test('CommonJS TypeScript title', () => {});\n",
                "suite/c.test.mts": "test('ES module TypeScript title', () => {});\n",
            }
            for relative, source in sources.items():
                path = root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(source, encoding="utf-8")

            self.assertEqual(
                {path.relative_to(root).as_posix() for path in node_test_files(root)},
                set(sources),
            )
            self.assertEqual(
                probe_runner.node_test_inventory(root),
                {
                    "TypeScript title",
                    "CommonJS TypeScript title",
                    "ES module TypeScript title",
                },
            )

    def test_a_vendored_or_hidden_tree_is_never_walked(self) -> None:
        """Walking `node_modules` would enumerate titles this project never declared."""
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            for relative in (
                "node_modules/dep/vendored.test.js",
                ".cache/hidden.test.js",
                "suite/own.test.js",
            ):
                path = root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(f"test('{relative}', () => {{}});\n", encoding="utf-8")

            self.assertEqual(
                probe_runner.node_test_inventory(root), {"suite/own.test.js"}
            )
            self.assertEqual(
                [path.name for path in node_test_files(root)],
                ["own.test.js"],
            )

    def test_an_unreadable_node_source_is_skipped_rather_than_fatal(self) -> None:
        """One undecodable file must not cost the inventory every other title.

        The Python arm has always degraded this way; the Node arm has to match,
        or a stray binary named `*.test.js` would refuse every probe in the
        repository instead of being ignored.
        """
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / "good.test.js").write_text(
                "test('a readable title', () => {});\n", encoding="utf-8"
            )
            (root / "binary.test.js").write_bytes(b"test('\xff\xfe not utf-8');\n")

            self.assertEqual(
                [path.name for path in node_test_files(root)],
                ["binary.test.js", "good.test.js"],
            )
            self.assertEqual(
                probe_runner.node_test_inventory(root), {"a readable title"}
            )

    def test_a_declaration_shaped_line_that_is_not_one_is_not_enumerated(self) -> None:
        """The loose predicate this arm rejected finds all of these."""
        source = (
            "const parts = value.split(',');\n"
            "PATTERN.test('not a declaration');\n"
            "await t.test('a literal nested declaration', () => {});\n"
            "// test('a commented-out declaration', () => {});\n"
            "if (test('guarded', () => {})) {}\n"
            "harness.emit('click', {});\n"
            "test('a real declaration', () => {});\n"
            "  it.skip('an indented skipped declaration', () => {});\n"
            "await test(\n  'a multi-line awaited declaration',\n  { timeout: 1 },\n"
            "  () => {},\n);\n"
        )

        self.assertEqual(
            probe_runner._node_test_names(source),
            {
                "a real declaration",
                "an indented skipped declaration",
                "a multi-line awaited declaration",
                "a literal nested declaration",
            },
        )

    def test_an_interpolated_title_is_skipped_and_escapes_are_expanded(self) -> None:
        """A title only the running suite knows must not be enumerated as static."""
        source = (
            "test(`plain backtick title`, () => {});\n"
            "test(`interpolated ${name} title`, () => {});\n"
            "test('an author\\'s escaped quote', () => {});\n"
            "test('a literal \\\\ backslash', () => {});\n"
        )

        self.assertEqual(
            probe_runner._node_test_names(source),
            {
                "plain backtick title",
                "an author's escaped quote",
                "a literal \\ backslash",
            },
        )
        self.assertEqual(probe_runner._unescape_js_title(r"a\nb"), "a\nb")
        self.assertEqual(probe_runner._unescape_js_title(r"a\qb"), "aqb")
        self.assertEqual(probe_runner._unescape_js_title("plain"), "plain")

    def test_a_repository_with_no_node_tests_still_refuses_an_unknown_name(
        self,
    ) -> None:
        """The emptiness guard stays global: a missing Node corpus is not amnesty."""
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / "tests").mkdir()
            (root / "tests" / "test_only.py").write_text(
                "def test_declared(self):\n    pass\n", encoding="utf-8"
            )
            (root / "target.txt").write_text("GUARD\n", encoding="utf-8")

            self.assertEqual(probe_runner.node_test_inventory(root), set())
            self.assertEqual(probe_runner.test_inventory(root), {"test_declared"})

            def probe(predicted: tuple[str, ...]) -> probe_runner.Probe:
                return probe_runner.Probe(
                    probe_id="P",
                    target_path="target.txt",
                    payload_old="GUARD\n",
                    payload_new="",
                    command="python3 suite.py",
                    predicted=predicted,
                )

            self.assertEqual(probe_runner.validate(probe(("test_declared",)), root), [])
            refused = probe_runner.validate(probe(("test_does_not_exist_xyz",)), root)
            self.assertEqual(len(refused), 1, refused)
            self.assertIn("predicted-test-unknown", refused[0])

    def test_python_test_paths_include_unittest_discovery_outside_tests(self) -> None:
        cases = {
            "trial/part/test_mod.py": True,
            "tests/helpers.py": True,
            "trial/helpers.py": False,
            "node_modules/vendor/test_mod.py": False,
            ".hidden/test_mod.py": False,
        }
        for raw, expected in cases.items():
            with self.subTest(path=raw):
                self.assertEqual(
                    probe_runner.is_python_test_path(Path(raw)), expected, raw
                )

    def test_python_and_virtual_inventories_admit_external_test_modules(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            test_path = root / "trial" / "part" / "test_mod.py"
            test_path.parent.mkdir(parents=True)
            test_path.write_text("def test_x():\n    pass\n", encoding="utf-8")
            (root / "trial" / "part" / "helpers.py").write_text(
                "def test_helper():\n    pass\n", encoding="utf-8"
            )
            vendored = root / "node_modules" / "vendor" / "test_vendor.py"
            vendored.parent.mkdir(parents=True)
            vendored.write_text("def test_vendor():\n    pass\n", encoding="utf-8")

            self.assertEqual(probe_runner.python_test_inventory(root), {"test_x"})
            self.assertEqual(
                probe_runner._virtual_inventory(
                    {
                        "trial/part/test_mod.py": (
                            "regular",
                            b"def test_x():\n    pass\n",
                        ),
                        "trial/part/helpers.py": (
                            "regular",
                            b"def test_helper():\n    pass\n",
                        ),
                        "node_modules/vendor/test_vendor.py": (
                            "regular",
                            b"def test_vendor():\n    pass\n",
                        ),
                    }
                ),
                {"test_x"},
            )

    def test_the_preflight_inventory_learns_a_node_source_it_is_handed(self) -> None:
        """The virtual arm, isolated from whichever caller selects the corpus.

        `validate_preflight_spec_bytes` reads whatever tree it is given, so this
        measures the reader without depending on which blobs
        `references/scratch_workspace.py` chooses to materialise.
        """
        spec = json.dumps(
            {
                "probes": [
                    {
                        "probe_id": "PROBE-NODE",
                        "target_path": "app/bound.js",
                        "payload_old": "const BUDGET = 1;",
                        "payload_new": "const BUDGET = 2;",
                        "command": "node --test suite/app.test.js",
                        "predicted_reddened_tests": ["a title only the node arm knows"],
                    }
                ]
            }
        ).encode()
        files: dict[str, tuple[str, bytes]] = {
            "app": ("directory", b""),
            "app/bound.js": ("regular", b"const BUDGET = 1;\n"),
            "tests": ("directory", b""),
            "tests/test_python.py": ("regular", b"    def test_python(self):\n"),
        }

        starved = probe_runner.validate_preflight_spec_bytes(spec, "s.json", files)
        self.assertEqual(len(starved), 1, starved)
        self.assertIn("predicted-test-unknown", starved[0])

        files["suite"] = ("directory", b"")
        files["suite/app.test.js"] = (
            "regular",
            b"test('a title only the node arm knows', () => {});\n",
        )
        self.assertEqual(
            probe_runner.validate_preflight_spec_bytes(spec, "s.json", files), ()
        )

    def test_the_round_three_spec_is_refused_only_for_the_name_it_invented(
        self,
    ) -> None:
        """The acceptance case, and the exact reason it cannot be the DoD's.

        `IV-03`'s reading names a predicted test that a repository has never
        declared in either language, so the Node arm admits its target, its
        payload and its command and still refuses its prediction — correctly.
        The same spec with an identity the suite really declares is admitted,
        which is the gap the card set out to close. A synthetic corpus stands
        in for a real one — see the class docstring for why this repository
        has none.
        """
        invented_identity = (
            "the outer bound stops a run that outlives its budget and names it"
        )
        real_identity = "a title the synthetic suite really declares"

        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / "suite.test.js").write_text(
                f"test('{real_identity}', () => {{}});\n", encoding="utf-8"
            )
            (root / "budget.js").write_text(
                "const NODE_TEST_BUDGET_MS = 1_000;\n", encoding="utf-8"
            )

            def probe(identity: str) -> probe_runner.Probe:
                return probe_runner.Probe(
                    probe_id="PROBE-NODE",
                    target_path="budget.js",
                    payload_old="const NODE_TEST_BUDGET_MS = 1_000;",
                    payload_new="const NODE_TEST_BUDGET_MS = 3_000;",
                    command="node --test suite.test.js",
                    predicted=(identity,),
                )

            refused = probe_runner.validate(probe(invented_identity), root)
            self.assertEqual(len(refused), 1, refused)
            self.assertIn("predicted-test-unknown", refused[0])
            self.assertIn(invented_identity, refused[0])

            self.assertEqual(probe_runner.validate(probe(real_identity), root), [])


CLASS_HISTORY_SEEDS = (
    {
        "commit": "01bafe433a71722761798ea3b2347ff75e32a42f",
        "paths": ("tools/probe_runner.py",),
        "sites": (
            "tools/probe_runner.py:1027",
            "tools/probe_runner.py:1632",
            "tools/probe_runner.py:1925",
        ),
    },
)


def class_history_sites(root: Path) -> list[str]:
    """Find private Swift runner comparisons even when both names still agree."""
    sites = []
    for directory in ("tools", "references"):
        for path in sorted((root / directory).rglob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if not isinstance(node, ast.Compare):
                    continue
                if any(
                    isinstance(names, (ast.Set, ast.List, ast.Tuple))
                    and all(isinstance(item, ast.Constant) for item in names.elts)
                    and {item.value for item in names.elts} == {"swift", "xcrun"}
                    for names in node.comparators
                ):
                    sites.append(f"{path.relative_to(root)}:{node.lineno}")
    return sorted(sites)


class SwiftTestInventoryTests(unittest.TestCase):
    def test_no_private_swift_runner_comparisons(self) -> None:
        self.assertEqual([], class_history_sites(ROOT))

    def test_swift_dispatch_consults_shared_command_family(self) -> None:
        names = probe_runner.SWIFT_COMMAND_NAMES
        self.assertEqual(names, frozenset({"swift", "xcrun"}))
        family = mock.MagicMock()
        family.__contains__.side_effect = names.__contains__
        with mock.patch.object(probe_runner, "SWIFT_COMMAND_NAMES", family):
            for argv in (("swift", "test"), ("xcrun", "swift", "test")):
                with self.subTest(argv=argv):
                    command = " ".join(argv)
                    family.reset_mock()
                    self.assertEqual(probe_runner.command_argv(command), ("", (argv,)))
                    family.__contains__.assert_called_once_with(argv[0])

                    probe = {
                        "probe_id": "swift",
                        "command": command,
                        "target_path": "Foo.swift",
                        "payload_old": "yes",
                        "payload_new": "no",
                        "predicted_reddened_tests": ["Foo.Math.testAdd"],
                    }
                    family.reset_mock()
                    with mock.patch.object(
                        probe_runner, "command_argv", return_value=("", (argv,))
                    ):
                        spec = probe_runner.parse_spec_bytes(
                            json.dumps({"probes": [probe]}).encode(), "spec"
                        )
                    self.assertFalse(spec.errors)
                    self.assertTrue(spec.probes[0].canonical_predictions)
                    family.__contains__.assert_called_once_with(argv[0])

                    family.reset_mock()
                    self.assertTrue(
                        probe_runner._is_swift_step(probe_runner._RunStep(argv, "", 0))
                    )
                    family.__contains__.assert_called_once_with(argv[0])

            family.reset_mock()
            self.assertFalse(
                probe_runner._is_swift_step(probe_runner._RunStep((), "", 0))
            )
            family.__contains__.assert_not_called()

    def test_managed_swift_argv_and_environment_are_segment_local(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw).resolve()
            temp = root / "temp"
            temp.mkdir()
            tool = root / "swift"
            tool.write_text(
                f"#!{sys.executable}\n"
                """import json, os, sys
from pathlib import Path
print(json.dumps(sys.argv[1:]))
print(json.dumps([os.environ.get('xcrun_nocache'), os.environ.get('xcrun_verbose')]))
if '-timeout-fixture' in sys.argv:
    import time
    time.sleep(10)
for key in ('TMPDIR', 'CLANG_MODULE_CACHE_PATH', 'SWIFTPM_MODULECACHE_OVERRIDE', 'XDG_CACHE_HOME'):
    if key in os.environ:
        (Path(os.environ[key]) / 'written').write_text(key)
if 'build' in sys.argv:
    scratch = Path(sys.argv[sys.argv.index('--scratch-path') + 1])
    scratch.mkdir()
    (scratch / 'output-file-map.json').write_text('{}')
    print("Test Case '-[Example.FooTests testNotARealCase]' failed (0.001 seconds).")
    sys.exit(7 if '-broken-build' in sys.argv else 0)
if '--skip-build' in sys.argv:
    scratch = Path(sys.argv[sys.argv.index('--scratch-path') + 1])
    assert (scratch / 'output-file-map.json').is_file(), scratch
print("Test Case '-[Example.FooTests testReal]' passed (0.001 seconds).")
"""
            )
            tool.chmod(0o755)
            shutil.copy2(tool, root / "xcrun")
            parent = {
                key: os.environ.get(key) for key in probe_runner._SWIFT_TEMP_SELECTORS
            }
            cases = (
                ("./swift test --scratch-path kept", "kept", False),
                ("./swift test --scratch-path=kept", "kept", False),
                ("./xcrun swift test --disable-sandbox", None, False),
                ("./xcrun --no-cache swift test", None, False),
                ("./swift test --build-system=swiftbuild", None, False),
                ("./xcrun swift build && ./swift test --skip-build", None, False),
                ("./swift build && ./xcrun swift test --skip-build", None, False),
                ("./xcrun xcodebuild test -scheme Demo", None, True),
                ("./xcrun xcodebuild test -derivedDataPath kept", "kept", True),
            )
            token = probe_runner._MANAGED_TEMP.set(temp)
            try:
                for command, explicit_path, xcode in cases:
                    with self.subTest(command=command):
                        run = probe_runner._run(command, root)
                        self.assertFalse(run.error, run)
                        self.assertEqual(probe_runner.reported_test_count(run), 1)
                        self.assertNotIn("testNotARealCase", run.test_output)
                        self.assertEqual(
                            len(
                                {
                                    (step.managed_environment or {})["TMPDIR"]
                                    for step in run.steps
                                }
                            ),
                            len(run.steps),
                        )
                        for step in run.steps:
                            self.assertIsNotNone(step.managed_environment)
                            paths = list((step.managed_environment or {}).values())
                            self.assertEqual(len(paths), 4)
                            self.assertTrue(
                                all(Path(path).is_relative_to(temp) for path in paths)
                            )
                            self.assertTrue(
                                all(not Path(path).exists() for path in paths)
                            )
                            args = json.loads(step.output.splitlines()[0])
                            self.assertEqual(
                                int("--no-cache" in command), args.count("--no-cache")
                            )
                            self.assertEqual(
                                json.loads(step.output.splitlines()[1]), [None, "1"]
                            )
                            flag = "-derivedDataPath" if xcode else "--scratch-path"
                            self.assertEqual(
                                sum(
                                    arg == flag or arg.startswith(f"{flag}=")
                                    for arg in args
                                ),
                                1,
                            )
                            self.assertEqual(
                                args.count("--disable-sandbox"), int(not xcode)
                            )
                            if "--build-system=swiftbuild" in command:
                                self.assertIn("--build-system=swiftbuild", args)
                                self.assertNotIn("--build-system", args)
                            elif not xcode:
                                self.assertEqual(
                                    args[args.index("--build-system") + 1], "native"
                                )
                            if explicit_path:
                                self.assertIn(
                                    explicit_path, [arg.split("=")[-1] for arg in args]
                                )
                (root / "escape").symlink_to(root.parent, target_is_directory=True)
                for suffix in (
                    "--scratch-path",
                    "--scratch-path=''",
                    "--scratch-path=escape",
                    "--scratch-path=first --scratch-path second",
                    "--disable-sandbox --disable-sandbox",
                ):
                    with self.subTest(suffix=suffix):
                        run = probe_runner._run(f"./swift test {suffix}", root)
                        self.assertIn("command-refused:", run.error)
                        self.assertFalse(run.steps)
                for command in (
                    "./swift run",
                    "./xcrun sh",
                    "./xcrun xcodebuild build",
                ):
                    self.assertIn(
                        "expected swift test or xcrun test runner",
                        probe_runner._run(command, root).error,
                    )
                build = probe_runner._run("./swift build", root)
                self.assertEqual(probe_runner.reported_test_count(build), 0)
                self.assertTrue(probe_runner.uncollected_reason(build))
                failed = probe_runner._run(
                    "./swift build -broken-build && ./swift test", root
                )
                self.assertEqual(failed.returncodes, (7,))
                self.assertIn("build exited 7", failed.error)
                timeout = probe_runner._run(
                    "./swift test -timeout-fixture", root, timeout=0.1
                )
                self.assertIn("command-timeout:", timeout.error)
                adjacent = probe_runner._run(
                    "./swift test && python3 -m unittest -h", root
                )
                self.assertIsNone(adjacent.steps[-1].managed_environment)
            finally:
                probe_runner._MANAGED_TEMP.reset(token)
            self.assertEqual({key: os.environ.get(key) for key in parent}, parent)
            self.assertEqual(list(temp.iterdir()), [])
            self.assertIn(
                "expected swift test or xcrun test runner",
                probe_runner.command_refusal("./swift build"),
            )
            self.assertIn(
                "expected swift test or xcrun test runner",
                probe_runner.command_refusal("./xcrun swift build"),
            )
            with mock.patch.dict(os.environ, {"TMPDIR": str(temp)}):
                run = probe_runner._run("./swift test", root)
            self.assertEqual(run.steps[0].argv, ("./swift", "test"))
            self.assertIsNone(run.steps[0].managed_environment)

    def test_swift_write_refusal_distinguishes_denial_from_cache_notice(self) -> None:
        notice = "xcrun: note: xcrun_db = '/outside/xcrun_db'"
        for argv in (("xcrun", "--no-cache", "swift", "test"), ("swift", "test")):
            with self.subTest(tool=argv[0]):
                failure = f"{argv[0]}: error: couldn't create cache file '/outside/xcrun_db-random' (errno=Operation not permitted)"
                self.assertEqual(
                    probe_runner._managed_swift_failure(
                        probe_runner._RunStep(argv, notice, 1)
                    ),
                    "",
                )
                for output, status in (
                    (failure, 0),
                    (f"{failure}\nTest Case '-[Example.FooTests testReal]' failed.", 1),
                    (failure, 1),
                ):
                    refusal = probe_runner._managed_swift_failure(
                        probe_runner._RunStep(argv, output, status)
                    )
                    self.assertIn("swift-tool-write-refused:", refusal)
                    self.assertIn(failure, refusal)

    def test_partial_xctest_output_does_not_hide_a_managed_tool_failure(self) -> None:
        fixtures = (
            (
                ("xcrun", "--no-cache", "xcodebuild", "test"),
                'xcrun: error: SDK "Missing" cannot be located.',
                "swift-sdk-unavailable",
            ),
            (
                ("xcrun", "--no-cache", "xcodebuild", "test"),
                "xcodebuild: error: UI testing is not supported on fixture destination",
                "swift-ui-harness-unavailable",
            ),
            (
                ("swift", "test"),
                "error: unable to open output file '/outside/output-file-map.json': Permission denied",
                "swift-tool-write-refused",
            ),
        )
        for argv, diagnostic, reason in fixtures:
            for case_status in ("passed", "failed"):
                with self.subTest(reason=reason, case_status=case_status):
                    case = f"Test Case '-[Example.FooTests testReal]' {case_status}."
                    step = probe_runner._RunStep(argv, f"{case}\n{diagnostic}", 1)
                    refusal = probe_runner._managed_swift_failure(step)
                    self.assertTrue(refusal.startswith(f"{reason}:"), refusal)
                    self.assertIn(diagnostic, refusal)

    def test_on_disk_and_virtual_inventories_collect_only_test_sources(self) -> None:
        source = (
            "import XCTest\n"
            "final class SampleTests: XCTestCase {\n"
            "    func testKeepsGuard() {}\n"
            "    func helper() {}\n"
            "}\n"
        )
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            tests = root / "Tests"
            sources = root / "Sources"
            tests.mkdir()
            sources.mkdir()
            (tests / "SampleTests.swift").write_text(source, encoding="utf-8")
            (sources / "Feature.swift").write_text(
                "func testProductionName() {}\n", encoding="utf-8"
            )
            (root / "SampleTests.swift").write_text(
                "func testNamedTestFile() {}\n", encoding="utf-8"
            )
            ui_tests = root / "UITests"
            ui_tests.mkdir()
            (ui_tests / "LoginUITests.swift").write_text(
                "func testLogin() {}\n", encoding="utf-8"
            )

            self.assertEqual(
                probe_runner.swift_test_inventory(root),
                {"testKeepsGuard", "testNamedTestFile"},
            )
            self.assertEqual(
                probe_runner._virtual_inventory(
                    {
                        "Tests/SampleTests.swift": ("regular", source.encode()),
                        "Sources/Feature.swift": (
                            "regular",
                            b"func testProductionName() {}\n",
                        ),
                    }
                ),
                {"testKeepsGuard"},
            )
            self.assertEqual(
                probe_runner.test_inventory(root),
                {"testKeepsGuard", "testNamedTestFile"},
            )

    def test_swift_json_predictions_distinguish_same_method_in_another_class(self):
        for command in (
            "swift test",
            "xcrun swift test",
            "xcrun xcodebuild test -scheme Demo",
        ):
            with self.subTest(command=command):
                probe = {
                    "probe_id": "swift",
                    "command": command,
                    "target_path": "Foo.swift",
                    "payload_old": "yes",
                    "payload_new": "no",
                    "predicted_reddened_tests": ["Foo.Math.testAdd"],
                }
                spec = probe_runner.parse_spec_bytes(
                    json.dumps({"probes": [probe]}).encode(), "spec"
                )
                self.assertFalse(spec.errors)
                self.assertTrue(spec.probes[0].canonical_predictions)
                self.assertEqual(
                    {"Different.Other.testAdd"},
                    probe_runner._probe_failures(
                        spec.probes[0], "Test Case '-[Different.Other testAdd]' failed."
                    ),
                )
        for command in (
            "swift run",
            "xcrun sh",
            "xcrun swift build",
            "xcrun xcodebuild build",
        ):
            self.assertIn("command-refused", probe_runner.command_refusal(command))
            refusal, argv = probe_runner.command_argv(command)
            self.assertIn("command-refused", refusal)
            self.assertEqual(argv, ())

    def test_terminal_xctest_lines_count_cases_and_keep_failure_identity(self) -> None:
        output = (
            "Compiling SampleTests.swift\n"
            "Test Case '-[AppModule.SampleTests testKeepsGuard]' passed "
            "(0.002 seconds).\n"
            "Test Case '-[AppModule.SampleTests testRejectsMutation]' failed.\n"
        )

        self.assertEqual(probe_runner.reported_test_count(output), 2)
        self.assertEqual(
            probe_runner.failing_test_identities(output),
            {"AppModule.SampleTests.testRejectsMutation"},
        )
        self.assertEqual(probe_runner.uncollected_reason(output), "")

    def test_build_summaries_arbitrary_logs_and_unsupported_case_shapes_are_uncollected(
        self,
    ) -> None:
        outputs = (
            "Executed 2 tests, with 0 failures in 0.001 seconds.\n",
            "Compiling SampleTests.swift; testKeepsGuard passed\n",
            "Test Suite 'All tests' passed at 2026-01-01.\n",
            "Test Case '-[AppUITests.LoginUITests testLogin]' passed "
            "(0.001 seconds).\n",
            "Test Case '-[AppModule.SampleTests testKeepsGuard]' started at 2026-01-01.\n",
            "Test Case 'SampleTests.testKeepsGuard' passed (0.001 seconds)\n",
        )
        for output in outputs:
            with self.subTest(output=output):
                self.assertIsNone(probe_runner.reported_test_count(output))
                self.assertTrue(probe_runner.uncollected_reason(output))

    def test_xctest_reasons_preserve_individual_step_boundaries(self) -> None:
        valid = "Test Case '-[AppTests testTap]' passed.\n"
        argv = ("swift", "test")

        def stepped(second: str) -> probe_runner.Run:
            return probe_runner.Run(
                valid + second,
                steps=tuple(
                    probe_runner._RunStep(argv, row, 0) for row in (valid, second)
                ),
            )

        self.assertEqual(probe_runner.uncollected_reason(stepped(valid)), "")
        for row, reason in (
            (valid.replace("AppTests", "AppUITests"), "Xcode UI test"),
            (valid * 2, "duplicate XCTest case identity"),
            ("Test Case 'AppTests.testTap' passed.\n", "unsupported shape"),
        ):
            for output in (row, stepped(row)):
                with self.subTest(output=output):
                    self.assertIn(reason, probe_runner.uncollected_reason(output))

    def test_swift_steps_require_terminal_xctest_cases(self):
        summary = "Ran 2 tests in 0.123s"
        for argv in (("swift", "test"), ("xcrun", "swift", "test")):
            with self.subTest(argv=argv):
                step = probe_runner._RunStep(argv, summary, 0)
                run = probe_runner.Run(summary, steps=(step,))
                self.assertIsNone(probe_runner.reported_test_count(run))
                self.assertTrue(probe_runner.uncollected_reason(run))
        self.assertEqual(probe_runner.reported_test_count(summary), 2)

    def test_managed_swift_route_collects_discriminates_and_restores(self) -> None:
        source = (
            "import XCTest\n"
            "final class SampleTests: XCTestCase {\n"
            "    func testKeepsGuard() {}\n"
            "    func testOtherRule() {}\n"
            "}\n"
            "let guardIsPresent = true\n"
        )
        fake_swift = (
            f"#!{sys.executable}\n"
            "import os\n"
            "from pathlib import Path\n"
            "text = Path('Tests/SampleTests.swift').read_text()\n"
            "mutated = 'let guardIsPresent = false' in text\n"
            "mode = os.environ.get('SWIFT_FIXTURE_MODE', 'match')\n"
            "rows = {\n"
            "  'guard': \"Test Case '-[AppModule.SampleTests testKeepsGuard]'\",\n"
            "  'other': \"Test Case '-[AppModule.SampleTests testOtherRule]'\",\n"
            "}\n"
            "if not mutated:\n"
            "  print(rows['guard'] + ' passed (0.001 seconds).')\n"
            "  print(rows['other'] + ' passed (0.001 seconds).')\n"
            "elif mode == 'missing':\n"
            "  print(rows['guard'] + ' failed (0.001 seconds).')\n"
            "elif mode == 'unrelated':\n"
            "  print(rows['guard'] + ' failed (0.001 seconds).')\n"
            "  print(\"Test Case '-[OtherModule.OtherTests testUnexpected]' failed (0.001 seconds).\")\n"
            "else:\n"
            "  print(rows['guard'] + ' failed (0.001 seconds).')\n"
            "  print(rows['other'] + ' passed (0.001 seconds).')\n"
        )
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            tests = root / "Tests"
            tests.mkdir()
            target = tests / "SampleTests.swift"
            target.write_text(source, encoding="utf-8")
            swift = root / "swift"
            swift.write_text(fake_swift, encoding="utf-8")
            swift.chmod(0o755)
            original = target.read_bytes()
            probe = probe_runner.Probe(
                probe_id="SWIFT-PROBE",
                target_path="Tests/SampleTests.swift",
                payload_old="let guardIsPresent = true",
                payload_new="let guardIsPresent = false",
                command="swift test",
                predicted=("AppModule.SampleTests.testKeepsGuard",),
                canonical_predictions=True,
            )
            with mock.patch.dict(os.environ, {"PATH": f"{root}:{os.environ['PATH']}"}):
                result = probe_runner.execute(probe_runner.Spec(probes=[probe]), root)[
                    0
                ]

            self.assertEqual(result.verdict, "match", result.reasons)
            self.assertEqual(result.reddened, ("AppModule.SampleTests.testKeepsGuard",))
            self.assertEqual(target.read_bytes(), original)
            self.assertTrue(result.restore_verified)

    def test_unrelated_failure_and_shrunk_collection_refuse_after_restore(self) -> None:
        source = (
            "import XCTest\n"
            "final class SampleTests: XCTestCase {\n"
            "    func testKeepsGuard() {}\n"
            "    func testOtherRule() {}\n"
            "}\n"
            "let guardIsPresent = true\n"
        )
        fake_swift = (
            f"#!{sys.executable}\n"
            "import os\n"
            "from pathlib import Path\n"
            "text = Path('Tests/SampleTests.swift').read_text()\n"
            "mutated = 'let guardIsPresent = false' in text\n"
            "mode = os.environ['SWIFT_FIXTURE_MODE']\n"
            "if mode == ('ui-mutation' if mutated else 'ui-baseline'):\n"
            "  print(\"Test Case '-[AppUITests testTap]' passed.\")\n"
            "elif not mutated:\n"
            "  name = 'testReplacement' if mode == 'absent-baseline' else 'testKeepsGuard'\n"
            "  print(f\"Test Case '-[AppModule.SampleTests {name}]' passed.\")\n"
            "  print(\"Test Case '-[AppModule.SampleTests testOtherRule]' passed.\")\n"
            "elif mode == 'missing':\n"
            "  print(\"Test Case '-[AppModule.SampleTests testKeepsGuard]' failed.\")\n"
            "elif mode in ('substitution', 'absent-baseline'):\n"
            "  print(\"Test Case '-[AppModule.SampleTests testKeepsGuard]' failed.\")\n"
            "  name = 'testReplacement' if mode == 'substitution' else 'testOtherRule'\n"
            "  print(f\"Test Case '-[AppModule.SampleTests {name}]' passed.\")\n"
            "else:\n"
            "  print(\"Test Case '-[AppModule.SampleTests testKeepsGuard]' failed.\")\n"
            "  print(\"Test Case '-[OtherModule.OtherTests testUnexpected]' failed.\")\n"
        )
        for mode, reason in (
            ("unrelated", "swift-unrelated-failure"),
            ("missing", "collection-shrunk"),
            ("substitution", "collection-shrunk"),
            ("absent-baseline", "baseline-uncollected"),
            ("ui-baseline", "baseline-uncollected"),
            ("ui-mutation", "probed-uncollected"),
        ):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as raw:
                root = Path(raw)
                tests = root / "Tests"
                tests.mkdir()
                target = tests / "SampleTests.swift"
                target.write_text(source, encoding="utf-8")
                swift = root / "swift"
                swift.write_text(fake_swift, encoding="utf-8")
                swift.chmod(0o755)
                original = target.read_bytes()
                probe = probe_runner.Probe(
                    probe_id="SWIFT-REFUSAL",
                    target_path="Tests/SampleTests.swift",
                    payload_old="let guardIsPresent = true",
                    payload_new="let guardIsPresent = false",
                    command="swift test",
                    predicted=("AppModule.SampleTests.testKeepsGuard",),
                    canonical_predictions=True,
                )
                with mock.patch.dict(
                    os.environ,
                    {
                        "PATH": f"{root}:{os.environ['PATH']}",
                        "SWIFT_FIXTURE_MODE": mode,
                    },
                ):
                    result = probe_runner.execute(
                        probe_runner.Spec(probes=[probe]), root
                    )[0]

                self.assertEqual(result.verdict, "refused", result.reasons)
                self.assertIn(reason, result.reasons[0])
                if mode.startswith("ui-"):
                    self.assertIn("Xcode UI test", result.reasons[0])
                self.assertEqual(result.restore_verified, mode != "ui-baseline")
                self.assertEqual(target.read_bytes(), original)


@unittest.skipUnless(shutil.which("node"), "Node is required for TAP reader controls")
class NodeTapOutputTests(unittest.TestCase):
    """Read the output Node itself emits, including its ambiguous endings."""

    def run_node(self, source: str) -> subprocess.CompletedProcess[str]:
        with tempfile.TemporaryDirectory(prefix="node-tap-reader-") as raw:
            path = Path(raw) / "reader.test.cjs"
            path.write_text(source, encoding="utf-8")
            completed = subprocess.run(
                [
                    "node",
                    "--test",
                    "--test-reporter=tap",
                    os.fspath(path),
                ],
                check=False,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
        self.assertIn(probe_runner.NODE_TAP_HEADER, completed.stdout)
        return completed

    def test_real_green_failing_and_chained_tap_are_scored(self) -> None:
        green = self.run_node(
            "const { test } = require('node:test');\n"
            "const assert = require('node:assert/strict');\n"
            "test('real green title', () => assert.equal(1, 1));\n"
        )
        failing = self.run_node(
            "const { test } = require('node:test');\n"
            "const assert = require('node:assert/strict');\n"
            "test('real failing title', () => assert.equal(1, 2));\n"
        )

        self.assertEqual(green.returncode, 0, green.stderr)
        self.assertEqual(probe_runner.reported_test_count(green.stdout), 1)
        self.assertEqual(probe_runner.failing_test_identities(green.stdout), set())
        self.assertEqual(probe_runner.uncollected_reason(green.stdout), "")
        with mock.patch.object(probe_runner, "NODE_TAP_HEADER", "disabled"):
            self.assertIsNone(probe_runner.reported_test_count(green.stdout))
            self.assertIn(
                "no `Ran N tests` line", probe_runner.uncollected_reason(green.stdout)
            )
        self.assertNotEqual(failing.returncode, 0)
        self.assertEqual(probe_runner.reported_test_count(failing.stdout), 1)
        self.assertEqual(
            probe_runner.failing_test_identities(failing.stdout),
            {"real failing title"},
        )
        self.assertEqual(probe_runner.uncollected_reason(failing.stdout), "")

        chained = green.stdout + "\n" + failing.stdout
        self.assertEqual(probe_runner.reported_test_count(chained), 2)
        self.assertEqual(
            probe_runner.failing_test_identities(chained), {"real failing title"}
        )
        self.assertEqual(probe_runner.uncollected_reason(chained), "")

    def test_nested_failures_resolve_to_a_statically_enumerated_identity(self) -> None:
        nested_source = (
            "const { test } = require('node:test');\n"
            "const assert = require('node:assert/strict');\n"
            "test('outer test', async (t) => {\n"
            "  await t.test('dynamic child', () => assert.equal(1, 2));\n"
            "});\n"
        )
        nested = self.run_node(nested_source)
        nested_failures = probe_runner.failing_test_identities(nested.stdout)
        self.assertEqual(nested_failures, {"outer test", "dynamic child"})
        self.assertLess({"outer test"}, nested_failures)
        self.assertLessEqual(
            nested_failures, probe_runner._node_test_names(nested_source)
        )
        self.assertEqual(probe_runner.reported_test_count(nested.stdout), 2)
        self.assertEqual(probe_runner.uncollected_reason(nested.stdout), "")

        with tempfile.TemporaryDirectory(prefix="node-tap-nested-score-") as raw:
            root = Path(raw)
            target = root / "value.cjs"
            target.write_text("module.exports = 1;\n", encoding="utf-8")
            (root / "nested.test.cjs").write_text(
                nested_source.replace(
                    "assert.equal(1, 2)",
                    "assert.equal(require('./value.cjs'), 1)",
                ),
                encoding="utf-8",
            )
            result = probe_runner.measure(
                probe_runner.Probe(
                    probe_id="P-NESTED",
                    target_path=target.name,
                    payload_old="module.exports = 1;\n",
                    payload_new="module.exports = 2;\n",
                    command="node --test --test-reporter=tap nested.test.cjs",
                    predicted=("outer test",),
                ),
                root,
            )
            self.assertEqual(result.verdict, "mismatch", result)
            self.assertEqual(result.reddened, ("dynamic child", "outer test"))
            self.assertEqual(
                result.reasons[0].split(":", 1)[0], "incomplete-prediction"
            )
            self.assertEqual(
                target.read_text(encoding="utf-8"), "module.exports = 1;\n"
            )

        suite_source = (
            "const { describe, it } = require('node:test');\n"
            "const assert = require('node:assert/strict');\n"
            "describe('suite wrapper', () => {\n"
            "  it('inside fails', () => assert.equal(1, 2));\n"
            "});\n"
        )
        suite = self.run_node(suite_source)
        suite_failures = probe_runner.failing_test_identities(suite.stdout)
        self.assertEqual(suite_failures, {"inside fails"})
        self.assertLessEqual(
            suite_failures, probe_runner._node_test_names(suite_source)
        )
        self.assertEqual(probe_runner.reported_test_count(suite.stdout), 1)
        self.assertEqual(probe_runner.uncollected_reason(suite.stdout), "")

    def test_skipped_and_todo_results_are_complete_but_not_failures(self) -> None:
        completed = self.run_node(
            "const { test } = require('node:test');\n"
            "const assert = require('node:assert/strict');\n"
            "test.skip('skipped title', () => {});\n"
            "test('todo title', { todo: true }, () => assert.equal(1, 2));\n"
            "test('live title', () => assert.equal(1, 1));\n"
        )

        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertEqual(probe_runner.reported_test_count(completed.stdout), 3)
        self.assertEqual(probe_runner.failing_test_identities(completed.stdout), set())
        self.assertEqual(probe_runner.uncollected_reason(completed.stdout), "")

    def test_duplicate_bare_titles_refuse_instead_of_matching_one_instance(
        self,
    ) -> None:
        completed = self.run_node(
            "const { test } = require('node:test');\n"
            "const assert = require('node:assert/strict');\n"
            "test('same title', () => assert.equal(1, 1));\n"
            "test('same title', () => assert.equal(1, 2));\n"
        )

        self.assertIsNone(probe_runner.reported_test_count(completed.stdout))
        self.assertEqual(probe_runner.failing_test_identities(completed.stdout), set())
        self.assertIn(
            "duplicate Node test titles",
            probe_runner.uncollected_reason(completed.stdout),
        )

    def test_missing_and_inconsistent_summaries_refuse(self) -> None:
        completed = self.run_node(
            "const { test } = require('node:test');\n"
            "test('summary control', () => {});\n"
        )
        cases = {
            "missing": completed.stdout.replace("# fail 0\n", "", 1),
            "inconsistent": completed.stdout.replace("# pass 1", "# pass 0", 1),
            "truncated": completed.stdout.split("1..1", 1)[0],
        }
        for name, output in cases.items():
            with self.subTest(case=name):
                self.assertIsNone(probe_runner.reported_test_count(output))
                self.assertEqual(probe_runner.failing_test_identities(output), set())
                reason = probe_runner.uncollected_reason(output)
                self.assertIn("Node TAP output is incomplete or inconsistent", reason)

    def test_file_exit_and_independent_suite_wrapper_failure_refuse(self) -> None:
        file_exit = self.run_node(
            "const { test } = require('node:test');\n"
            "throw new Error('before collection');\n"
            "test('never reached', () => {});\n"
        )
        suite_hook = self.run_node(
            "const { describe, it, before } = require('node:test');\n"
            "describe('broken suite', () => {\n"
            "  before(() => { throw new Error('setup failed'); });\n"
            "  it('cancelled child', () => {});\n"
            "});\n"
        )

        for name, output, expected in (
            ("file-exit", file_exit.stdout, "test file exited"),
            ("suite-hook", suite_hook.stdout, "suite wrapper failed"),
        ):
            with self.subTest(case=name):
                self.assertIsNone(probe_runner.reported_test_count(output))
                self.assertEqual(probe_runner.failing_test_identities(output), set())
                self.assertIn(expected, probe_runner.uncollected_reason(output))


class IncompletePredictionReasonTests(unittest.TestCase):
    """`IMPL-57` — a mismatch says which of the two cases it is.

    The verdict vocabulary both delivery skills publish is closed, so the
    discrimination the lifecycle reference now states rides in the reason text:
    a prediction the run overshot is an incomplete prediction the card amends
    and re-runs, while a prediction naming a test that stayed green is a plain
    mismatch that stays reported.
    """

    SUITE = """import pathlib

text = pathlib.Path("target.txt").read_text()
failures = []
if "GUARD" not in text:
    failures.append("test_guard_present")
    failures.append("test_guard_second")
for name in failures:
    print(f"FAIL: {name} (fake.Suite.{name})")
print("Ran 2 tests")
"""

    def tree(self, root: Path) -> None:
        (root / "target.txt").write_text("GUARD\n", encoding="utf-8")
        (root / "fake_suite.py").write_text(self.SUITE, encoding="utf-8")

    def run_probe(self, root: Path, predicted: list[str], **extra: object) -> object:
        probe: dict[str, object] = {
            "probe_id": "P",
            "target_path": "target.txt",
            "payload_old": "GUARD\n",
            "payload_new": "",
            "command": f"{sys.executable} fake_suite.py",
            "predicted_reddened_tests": predicted,
        }
        probe.update(extra)
        spec_path = root / "probes.json"
        spec_path.write_text(json.dumps({"probes": [probe]}), encoding="utf-8")
        spec = probe_runner.load_spec(spec_path)
        self.assertEqual(spec.errors, [])
        return probe_runner.execute(spec, root)[0]

    def test_an_overshot_prediction_is_marked_and_names_the_extra_member(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.tree(root)

            result = self.run_probe(root, ["test_guard_present"])

            self.assertEqual(result.verdict, "mismatch")
            self.assertEqual(
                result.reddened, ("test_guard_present", "test_guard_second")
            )
            reasons = " ".join(result.reasons)
            self.assertIn("incomplete-prediction:", reasons)
            self.assertIn("test_guard_second", reasons)

    def test_an_unreddened_predicted_member_carries_no_marker(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.tree(root)

            result = self.run_probe(
                root,
                ["test_guard_present", "test_guard_second", "test_never_reddens"],
            )

            self.assertEqual(result.verdict, "mismatch")
            self.assertNotIn(
                "incomplete-prediction:",
                " ".join(result.reasons),
            )

    def test_an_exact_prediction_stays_a_match_with_no_reason_text(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.tree(root)

            result = self.run_probe(root, ["test_guard_present", "test_guard_second"])

            self.assertEqual(result.verdict, "match")
            self.assertEqual(result.reasons, ())

    def test_a_green_control_that_reddens_is_a_mismatch_without_the_marker(
        self,
    ) -> None:
        """It predicted nothing, so there is no prediction to be incomplete."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.tree(root)

            result = self.run_probe(
                root, [], green_control="the guard stays green under this edit"
            )

            self.assertEqual(result.verdict, "mismatch")
            self.assertNotIn(
                "incomplete-prediction:",
                " ".join(result.reasons),
            )


class TempRootContainmentTests(unittest.TestCase):
    """`IV-04`: an empty difference measured with nowhere outside to look.

    `references/scratch_workspace.py` points the managed child's `TMPDIR`, `TMP`
    and `TEMP` at `<worktree>/.scratch-child-tmp`, because the checkout is the
    only root the sandbox profile makes writable. A probed test whose subject is
    behaviour at a filesystem root *outside* a Git work tree therefore cannot
    observe itself in there: it reddens nothing, and the empty difference used to
    be scored `mismatch` — indistinguishable from a wrong prediction, and read by
    a verifier as an inert assertion.

    The fixture below mutates the one line of `TARGET` that `FAKE_SUITE` does not
    read, so the mutation is real in the bytes and invisible to the suite. That
    is the empty difference, reproduced without needing a sandbox: what decides
    the verdict is only where the temporary root resolves.

    Both directions are asserted every time, because a check that fired
    unconditionally would satisfy the containment half alone.
    """

    def tree(self, root: Path) -> Path:
        target = root / "target.txt"
        target.write_text(TARGET, encoding="utf-8")
        (root / "fake_suite.py").write_text(FAKE_SUITE, encoding="utf-8")
        return target

    def probe(self, **overrides: object) -> probe_runner.Probe:
        spec: dict[str, object] = {
            "probe_id": "P",
            "target_path": "target.txt",
            "payload_old": "NOTE: nothing reads this line\n",
            "payload_new": "NOTE: still nothing reads this line\n",
            "command": f"{sys.executable} fake_suite.py",
            "predicted": ("test_guard_present",),
        }
        spec.update(overrides)
        return probe_runner.Probe(**spec)  # type: ignore[arg-type]

    def temp_root(self, path: Path) -> contextlib.AbstractContextManager[object]:
        """Point all three variables the runner reads at `path`."""
        value = os.fspath(path)
        return mock.patch.dict(
            os.environ, {"TMPDIR": value, "TMP": value, "TEMP": value}
        )

    def test_the_tmp_rung_alone_decides_the_effective_temporary_root(self) -> None:
        """With `TMPDIR` unset and `TMP` set, `TMP`'s value is the root and nothing else.

        `temp_root` sets all three variables together, so it cannot tell the
        `TMPDIR` rung apart from the two fallbacks behind it and deleting either
        fallback leaves every such case green.  One variable at a time is what
        makes a single rung the only term that can decide the result.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            inside = root / "tmp-only"
            inside.mkdir()
            with mock.patch.dict(os.environ, clear=False):
                for name in ("TMPDIR", "TMP", "TEMP"):
                    os.environ.pop(name, None)
                os.environ["TMP"] = os.fspath(inside)
                sentence = probe_runner.temp_root_containment(root)
            self.assertIn("temp-root-contained", sentence)
            self.assertIn(os.fspath(inside.resolve()), sentence)

    def test_the_temp_rung_alone_decides_the_effective_temporary_root(self) -> None:
        """With `TMPDIR` and `TMP` unset and `TEMP` set, `TEMP`'s value is the root."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            inside = root / "temp-only"
            inside.mkdir()
            with mock.patch.dict(os.environ, clear=False):
                for name in ("TMPDIR", "TMP", "TEMP"):
                    os.environ.pop(name, None)
                os.environ["TEMP"] = os.fspath(inside)
                sentence = probe_runner.temp_root_containment(root)
            self.assertIn("temp-root-contained", sentence)
            self.assertIn(os.fspath(inside.resolve()), sentence)

    def test_a_temp_root_inside_the_probe_root_refuses_the_empty_difference(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = self.tree(root)
            before = target.read_bytes()
            inside = root / "child-tmp"
            inside.mkdir()

            with self.temp_root(inside):
                result = probe_runner.measure(self.probe(), root)

            self.assertEqual(result.verdict, "refused", result.reasons)
            self.assertIn("temp-root-contained", result.reasons[0])
            self.assertEqual(
                result.reasons[0],
                "temp-root-contained: no test reddened while the effective temporary root "
                f"{inside.resolve()} resolves inside the probe root {root.resolve()}, "
                "so this empty difference cannot be told from a suppressed one; possible "
                "causes: a subject that must live outside a Git work tree "
                "(run-probes --capability external-temporary-storage), or a predicted "
                "failure that did not occur; target.txt was restored byte-for-byte",
            )
            self.assertIn(os.fspath(inside.resolve()), result.reasons[0])
            self.assertIn("restored byte-for-byte", result.reasons[0])
            self.assertEqual(result.reddened, ())
            self.assertEqual(result.caveat, "")
            self.assertTrue(result.restore_verified)
            self.assertEqual(target.read_bytes(), before)

    def test_the_same_probe_with_the_temp_root_outside_still_mismatches(self) -> None:
        """The control. Without it the refusal above could fire on every probe."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.tree(root)
            with (
                tempfile.TemporaryDirectory() as outside,
                self.temp_root(Path(outside)),
            ):
                result = probe_runner.measure(self.probe(), root)

            self.assertEqual(result.verdict, "mismatch", result.reasons)
            self.assertEqual(result.reddened, ())
            self.assertEqual(result.caveat, "")

    def test_a_green_control_inside_keeps_its_verdict_and_carries_the_caveat(
        self,
    ) -> None:
        """A declared green control is still a reading — a weaker one, and it says so.

        The caveat may never reach the `Reddened` cell, which the report contract
        requires to be exactly `—` with nothing beside it.
        """
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.tree(root)
            inside = root / "child-tmp"
            inside.mkdir()

            with self.temp_root(inside):
                result = probe_runner.measure(self.probe(predicted=()), root)

            self.assertEqual(result.verdict, "green-control", result.reasons)
            self.assertEqual(result.reddened, ())
            self.assertIn("temp-root-contained", result.caveat)
            self.assertEqual(result.reasons, ())

    def test_a_green_control_outside_carries_no_caveat(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.tree(root)
            with (
                tempfile.TemporaryDirectory() as outside,
                self.temp_root(Path(outside)),
            ):
                result = probe_runner.measure(self.probe(predicted=()), root)

            self.assertEqual(result.verdict, "green-control", result.reasons)
            self.assertEqual(result.caveat, "")

    def test_a_probe_that_reddens_is_unaffected_by_a_contained_temp_root(self) -> None:
        """Only the empty difference is unobservable; anything red was observed."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.tree(root)
            inside = root / "child-tmp"
            inside.mkdir()

            with self.temp_root(inside):
                result = probe_runner.measure(
                    self.probe(payload_old="GUARD\n", payload_new=""), root
                )

            self.assertEqual(result.verdict, "match", result.reasons)
            self.assertEqual(result.reddened, ("test_guard_present",))
            self.assertEqual(result.caveat, "")

    def test_a_symlinked_temp_root_into_the_tree_counts_as_inside(self) -> None:
        """The edge case the card names: both sides resolve before comparing."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "real-tmp").mkdir()
            with tempfile.TemporaryDirectory() as elsewhere:
                link = Path(elsewhere) / "looks-outside"
                link.symlink_to(root / "real-tmp")

                with self.temp_root(link):
                    contained = probe_runner.temp_root_containment(root)
                with self.temp_root(Path(elsewhere)):
                    free = probe_runner.temp_root_containment(root)

            self.assertIn("temp-root-contained", contained)
            self.assertEqual(free, "")

    def test_the_probe_root_itself_counts_as_inside(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with self.temp_root(root):
                self.assertIn(
                    "temp-root-contained", probe_runner.temp_root_containment(root)
                )

    def test_an_unset_tmpdir_falls_back_to_the_interpreter_default(self) -> None:
        """`TMPDIR` unset is the ordinary host, whose default decides alone."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with mock.patch.dict(os.environ, clear=False):
                for name in ("TMPDIR", "TMP", "TEMP"):
                    os.environ.pop(name, None)
                with mock.patch.object(
                    probe_runner.tempfile, "gettempdir", return_value=os.fspath(root)
                ):
                    self.assertIn(
                        "temp-root-contained", probe_runner.temp_root_containment(root)
                    )
                with mock.patch.object(
                    probe_runner.tempfile, "gettempdir", return_value=os.fspath(ROOT)
                ):
                    self.assertEqual(probe_runner.temp_root_containment(root), "")

    def test_a_temp_root_that_cannot_be_resolved_claims_nothing(self) -> None:
        """No answer is not the answer `inside`: an unresolvable path names nothing."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with (
                self.temp_root(root),
                mock.patch.object(
                    Path, "resolve", side_effect=OSError("too many levels")
                ),
            ):
                self.assertEqual(probe_runner.temp_root_containment(root), "")

    def test_the_refusal_and_the_caveat_reach_the_json_and_the_table(self) -> None:
        """The reason must be readable by a verifier who never opens the module."""
        reason = "temp-root-contained: nowhere outside to look"
        refused = probe_runner.Result("P-REFUSED", "refused", (reason,))
        control = probe_runner.Result("P-GREEN", "green-control", caveat=reason)

        self.assertEqual(probe_runner._result_payload(refused)["reasons"], [reason])
        self.assertEqual(probe_runner._result_payload(control)["caveat"], reason)
        self.assertEqual(probe_runner._result_payload(refused)["caveat"], "")

        spec = probe_runner.Spec(
            probes=[
                self.probe(probe_id="P-REFUSED"),
                self.probe(probe_id="P-GREEN"),
            ]
        )
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            probe_runner.report([refused, control], spec)
        printed = out.getvalue()

        self.assertIn(f"| `P-GREEN` | green-control | — | {reason}", printed)
        self.assertIn(f"| `P-REFUSED` | refused | — | {reason}", printed)


if __name__ == "__main__":
    unittest.main()
