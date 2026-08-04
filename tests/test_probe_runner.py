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

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tools import probe_runner

ROOT = Path(__file__).resolve().parents[1]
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


if __name__ == "__main__":
    unittest.main()
