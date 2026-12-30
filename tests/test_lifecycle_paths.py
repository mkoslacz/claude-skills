"""The lifecycle path owner, its thin callers and its typed sinks."""

from __future__ import annotations

import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest import mock

from tests.artifact_layout import identity
from tools import context_packet, lifecycle_paths, report_preflight, round_close
from tools import reader_adjudications
from tools.refusal_route import next_step

ROOT = Path(__file__).resolve().parents[1]
BARE = identity("docs/audits/x.md")
TOOLKIT = "docs/plumbrule/audits/x.md"
# Each layout hands a caller the identity spelled under its own artifact root.
LAYOUTS = {"old": (BARE, TOOLKIT), "new": (TOOLKIT, BARE)}
STATES = ("exact", "other", "both", "neither")


def _run(root: Path, *argv: str) -> str:
    return subprocess.run(
        ["git", "-C", str(root), *argv],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


def _repository(root: Path, files: dict[str, bytes]) -> str:
    """A committed repository holding exactly ``files``; its HEAD commit."""
    _run(root, "init", "-q")
    _run(root, "config", "user.email", "paths@example.com")
    _run(root, "config", "user.name", "Paths Test")
    _run(root, "config", "commit.gpgsign", "false")
    (root / "README.md").write_text("fixture\n", encoding="utf-8")
    for relative, content in files.items():
        (root / relative).parent.mkdir(parents=True, exist_ok=True)
        (root / relative).write_bytes(content)
    _run(root, "add", "-A")
    _run(root, "commit", "-qm", "fixture")
    return _run(root, "rev-parse", "HEAD")


def _state_files(state: str, exact: str, other: str) -> dict[str, bytes]:
    present = {
        "exact": (exact,),
        "other": (other,),
        "both": (exact, other),
        "neither": (),
    }[state]
    return {path: f"{path}\n".encode() for path in present}


class _StateTrees(unittest.TestCase):
    """One committed repository per layout and state, shared by a class."""

    directory: tempfile.TemporaryDirectory[str]
    trees: dict[tuple[str, str], tuple[Path, str]]

    @classmethod
    def setUpClass(cls) -> None:
        cls.directory = tempfile.TemporaryDirectory()
        cls.trees = {}
        for layout, (exact, other) in LAYOUTS.items():
            for state in STATES:
                root = Path(cls.directory.name, layout, state).resolve()
                root.mkdir(parents=True)
                commit = _repository(root, _state_files(state, exact, other))
                cls.trees[layout, state] = root, commit

    @classmethod
    def tearDownClass(cls) -> None:
        cls.directory.cleanup()


class ThinCallerCharacterizationTests(_StateTrees):
    """Each resolver's answer on four states in both layouts, pinned at the planning base.

    `exact` holds only the spelling the caller is handed, `other` only the identity's
    spelling under the other artifact root, `both` both of them and `neither` none.
    """

    def setUp(self) -> None:
        lifecycle_paths.committed_regular_path.cache_clear()
        self.addCleanup(lifecycle_paths.committed_regular_path.cache_clear)

    def answers(self, read: Any) -> dict[tuple[str, str], object]:
        result: dict[tuple[str, str], object] = {}
        for (layout, state), (root, commit) in self.trees.items():
            try:
                result[layout, state] = read(root, commit, LAYOUTS[layout][0])
            except (ValueError, round_close.RoundCloseError) as refusal:
                result[layout, state] = f"refused: {refusal}"
        return result

    def test_artifact_file(self) -> None:
        def read(root: Path, _commit: str, value: str) -> str:
            return round_close.artifact_file(root, value).relative_to(root).as_posix()

        self.assertEqual(
            self.answers(read),
            {
                ("old", "exact"): BARE,
                ("old", "other"): TOOLKIT,
                ("old", "both"): (
                    f"refused: artifact path {BARE!r} resolves to 2 files; {next_step()}"
                ),
                ("old", "neither"): (
                    f"refused: artifact path {BARE!r} resolves to 0 files; {next_step()}"
                ),
                ("new", "exact"): TOOLKIT,
                ("new", "other"): BARE,
                ("new", "both"): (
                    f"refused: artifact path {TOOLKIT!r} resolves to 2 files; {next_step()}"
                ),
                ("new", "neither"): (
                    f"refused: artifact path {TOOLKIT!r} resolves to 0 files; {next_step()}"
                ),
            },
        )

    def test_artifact_file_keeps_a_fragment_out_of_the_path(self) -> None:
        root, _commit = self.trees["old", "exact"]
        self.assertEqual(round_close.artifact_file(root, f"{BARE}#OP-01"), root / BARE)

    def test_round_close_blob_at(self) -> None:
        self.assertEqual(
            self.answers(round_close._blob_at),
            {
                ("old", "exact"): f"{BARE}\n".encode(),
                ("old", "other"): f"{TOOLKIT}\n".encode(),
                ("old", "both"): f"{BARE}\n".encode(),
                ("old", "neither"): None,
                ("new", "exact"): f"{TOOLKIT}\n".encode(),
                ("new", "other"): None,
                ("new", "both"): f"{TOOLKIT}\n".encode(),
                ("new", "neither"): None,
            },
        )

    def test_committed_artifact_path(self) -> None:
        self.assertEqual(
            self.answers(context_packet.committed_artifact_path),
            {
                ("old", "exact"): BARE,
                ("old", "other"): TOOLKIT,
                ("old", "both"): BARE,
                ("old", "neither"): BARE,
                ("new", "exact"): TOOLKIT,
                ("new", "other"): TOOLKIT,
                ("new", "both"): TOOLKIT,
                ("new", "neither"): TOOLKIT,
            },
        )

    def test_committed_regular_path(self) -> None:
        def ambiguous(value: str) -> str:
            return (
                f"refused: source has missing or ambiguous physical identity: {value}"
            )

        self.assertEqual(
            self.answers(lifecycle_paths.committed_regular_path),
            {
                ("old", "exact"): BARE,
                ("old", "other"): TOOLKIT,
                ("old", "both"): ambiguous(BARE),
                ("old", "neither"): ambiguous(BARE),
                ("new", "exact"): TOOLKIT,
                ("new", "other"): BARE,
                ("new", "both"): ambiguous(TOOLKIT),
                ("new", "neither"): ambiguous(TOOLKIT),
            },
        )

    def test_committed_regular_path_refuses_a_symlink(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            (root / identity("docs/audits")).mkdir(parents=True)
            (root / BARE).symlink_to("../../README.md")
            commit = _repository(root, {})
            with self.assertRaises(ValueError) as refusal:
                lifecycle_paths.committed_regular_path(root, commit, BARE)
        self.assertEqual(
            str(refusal.exception),
            "source must be a regular Git blob",
        )

    def test_reader_adjudications_loader(self) -> None:
        guard = report_preflight._guard()

        def loaded(root: Path, _commit: str, value: str) -> list[str]:
            def parse(_root: Path, target: Path) -> object:
                raise ValueError(f"loaded {target.relative_to(root).as_posix()}")

            text = (
                "## Verification moment\n\n"
                f"- **Impl guide:** `{value}`\n\n"
                "## Reader repair dependencies\n"
            )
            with mock.patch.object(guard, "parse_artifact", side_effect=parse):
                return reader_adjudications.reader_adjudication_errors(
                    text, artifact_path="docs/audits/report.md", root=root
                )

        self.assertEqual(
            self.answers(loaded),
            {
                ("old", "exact"): [f"loaded {BARE}"],
                ("old", "other"): [f"loaded {TOOLKIT}"],
                ("old", "both"): [f"loaded {BARE}"],
                ("old", "neither"): [f"loaded {TOOLKIT}"],
                ("new", "exact"): [f"loaded {TOOLKIT}"],
                ("new", "other"): [f"loaded {TOOLKIT}"],
                ("new", "both"): [f"loaded {TOOLKIT}"],
                ("new", "neither"): [f"loaded {TOOLKIT}"],
            },
        )


class OwnerConversionTests(_StateTrees):
    def test_canonical_ref_folds_both_spellings_and_nothing_else(self) -> None:
        self.assertEqual(
            {
                value: lifecycle_paths.canonical_ref(value)
                for value in (
                    BARE,
                    TOOLKIT,
                    f"{TOOLKIT}#OP-01",
                    "docs/plumbrule/impl-guides/g.md",
                    "docs/plumbrule/README.md",
                    "docs/cycle-state/ledger.md",
                )
            },
            {
                BARE: BARE,
                TOOLKIT: BARE,
                f"{TOOLKIT}#OP-01": f"{BARE}#OP-01",
                "docs/plumbrule/impl-guides/g.md": identity("docs/impl-guides/g.md"),
                "docs/plumbrule/README.md": "docs/plumbrule/README.md",
                "docs/cycle-state/ledger.md": "docs/cycle-state/ledger.md",
            },
        )

    def test_one_loader_serves_every_caller(self) -> None:
        self.assertIs(report_preflight._guard, lifecycle_paths._guard)
        self.assertIs(round_close.canonical_ref, lifecycle_paths.canonical_ref)
        self.assertEqual(BARE, lifecycle_paths.canonical_ref("docs/audits/x.md"))

    def test_toolkit_root_spelling_is_the_legacy_digest_spelling(self) -> None:
        self.assertEqual(
            [
                lifecycle_paths.toolkit_root_spelling(ref)
                for ref in (
                    f"{BARE}#OP-01",
                    "docs/impl-guides/g.md#IMPL-1",
                    f"{TOOLKIT}#OP-01",
                    "docs/cycle-state/ledger.md",
                )
            ],
            [
                f"{TOOLKIT}#OP-01",
                "docs/plumbrule/impl-guides/g.md#IMPL-1",
                f"{TOOLKIT}#OP-01",
                "docs/cycle-state/ledger.md",
            ],
        )

    def outcomes(self, resolve: Any) -> dict[tuple[str, str], object]:
        result: dict[tuple[str, str], object] = {}
        for (layout, state), (root, commit) in self.trees.items():
            try:
                result[layout, state] = resolve(root, commit, LAYOUTS[layout][0])
            except lifecycle_paths.LifecyclePathError as refusal:
                result[layout, state] = (
                    type(refusal).__name__,
                    refusal.candidates,
                    refusal.present,
                )
        return result

    def expected(self) -> dict[tuple[str, str], object]:
        result: dict[tuple[str, str], object] = {}
        for layout, (exact, other) in LAYOUTS.items():
            result[layout, "exact"] = exact
            result[layout, "other"] = other
            result[layout, "both"] = (
                "AmbiguousArtifact",
                (exact, other),
                (exact, other),
            )
            result[layout, "neither"] = ("AbsentArtifact", (exact, other), ())
        return result

    def test_physical_path_resolves_one_file_and_refuses_absent_and_ambiguous(
        self,
    ) -> None:
        self.assertEqual(
            self.outcomes(
                lambda root, _commit, value: lifecycle_paths.physical_path(root, value)
            ),
            self.expected(),
        )

    def test_committed_physical_path_resolves_one_blob_and_refuses_the_rest(
        self,
    ) -> None:
        self.assertEqual(
            self.outcomes(lifecycle_paths.committed_physical_path), self.expected()
        )

    def test_a_layout_new_identity_resolves_to_its_toolkit_root_file(self) -> None:
        root, commit = self.trees["new", "exact"]
        self.assertEqual(
            (
                lifecycle_paths.physical_path(root, BARE),
                lifecycle_paths.committed_physical_path(root, commit, BARE),
            ),
            (TOOLKIT, TOOLKIT),
        )

    def test_committed_modes_reports_each_present_spelling_with_its_mode(
        self,
    ) -> None:
        root, commit = self.trees["old", "both"]
        self.assertEqual(
            lifecycle_paths.committed_modes(root, commit, BARE),
            {BARE: "100644", TOOLKIT: "100644"},
        )

    def test_a_git_failure_is_typed_with_its_status(self) -> None:
        root, _commit = self.trees["old", "exact"]
        with self.assertRaises(lifecycle_paths.GitReadFailed) as failure:
            lifecycle_paths.committed_physical_path(root, "0" * 40, BARE)
        self.assertEqual(failure.exception.returncode, 128)


MISUSE = (
    "from pathlib import Path\n"
    "from tools.lifecycle_paths import blob_at, canonical_ref, history, "
    "physical_path, read_artifact\n"
    'r = Path("."); i = canonical_ref("docs/plumbrule/audits/x.md"); '
    "p = physical_path(r, i)\n"
    'history(r, "HEAD", i)\n'
    'blob_at(r, "HEAD", i)\n'
    "read_artifact(r, i)\n"
    'history(r, "HEAD", "docs/audits/x.md")\n'
    "print(i == p)\n"
    'history(r, "HEAD", p); blob_at(r, "HEAD", p); read_artifact(r, p); '
    "print(i == canonical_ref(p))\n"
)
MYPY_ERROR = re.compile(r"lifecycle_misuse\.py:(\d+): error: .*\[([a-z-]+)\]")


def misuse_codes(source: str) -> dict[int, str]:
    """mypy's error code per line of ``source``, under the quality block's config."""
    with tempfile.TemporaryDirectory() as directory:
        module = Path(directory) / "lifecycle_misuse.py"
        module.write_text(source, encoding="utf-8")
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "mypy",
                "--config-file",
                str(ROOT / "pyproject.toml"),
                "--cache-dir",
                str(Path(directory) / "cache"),
                str(module),
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
    return {int(line): code for line, code in MYPY_ERROR.findall(result.stdout)}


class SinkMisuseTests(unittest.TestCase):
    def test_every_misuse_is_refused_with_its_code_and_the_correct_use_passes(
        self,
    ) -> None:
        cache = (ROOT / ".mypy_cache").exists()
        self.assertEqual(
            misuse_codes(MISUSE),
            {
                4: "arg-type",
                5: "arg-type",
                6: "arg-type",
                7: "arg-type",
                8: "comparison-overlap",
            },
        )
        self.assertEqual((ROOT / ".mypy_cache").exists(), cache)


class SinkTests(unittest.TestCase):
    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()

    def test_blob_at_is_git_show_in_both_layouts(self) -> None:
        for layout, (spelling, _other) in LAYOUTS.items():
            with (
                self.subTest(layout=layout),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory).resolve()
                commit = _repository(root, {spelling: b"one\r\ntwo\n"})
                path = lifecycle_paths.committed_physical_path(root, commit, BARE)
                self.assertEqual(
                    lifecycle_paths.blob_at(root, commit, path),
                    subprocess.run(
                        ["git", "-C", str(root), "show", f"{commit}:{spelling}"],
                        capture_output=True,
                        check=True,
                    ).stdout,
                )
                self.assertEqual(path, spelling)

    def test_blob_at_refuses_an_absent_path_with_its_status(self) -> None:
        commit = _repository(self.root, {BARE: b"bare\n"})
        path = lifecycle_paths.physical_path(self.root, BARE)
        (self.root / BARE).unlink()
        _run(self.root, "commit", "-qam", "remove")
        with self.assertRaises(lifecycle_paths.GitReadFailed) as failure:
            lifecycle_paths.blob_at(
                self.root, _run(self.root, "rev-parse", "HEAD"), path
            )
        self.assertEqual(
            (failure.exception.returncode, bool(failure.exception.detail)), (128, True)
        )
        self.assertEqual(lifecycle_paths.blob_at(self.root, commit, path), b"bare\n")

    def test_history_is_round_close_history_across_a_move_between_roots(
        self,
    ) -> None:
        for source, target in LAYOUTS.values():
            with (
                self.subTest(source=source),
                tempfile.TemporaryDirectory() as directory,
            ):
                root = Path(directory).resolve()
                first = _repository(root, {source: b"one\n"})
                (root / target).parent.mkdir(parents=True, exist_ok=True)
                _run(root, "mv", source, target)
                _run(root, "commit", "-qm", "move")
                moved = _run(root, "rev-parse", "HEAD")
                path = lifecycle_paths.physical_path(root, target)
                self.assertEqual(
                    lifecycle_paths.history(root, moved, path),
                    [(first, source), (moved, target)],
                )
                self.assertEqual(
                    lifecycle_paths.history(root, moved, path),
                    round_close._history(root, moved, target),
                )

    def test_history_starts_at_a_copy_and_follows_its_later_move_and_merge(
        self,
    ) -> None:
        copy = identity("docs/audits/copied.md")
        moved = "docs/plumbrule/audits/copied.md"
        _repository(self.root, {BARE: b"one\n"})
        branch = _run(self.root, "branch", "--show-current")
        (self.root / copy).write_bytes((self.root / BARE).read_bytes())
        _run(self.root, "add", "--", copy)
        _run(self.root, "commit", "-qm", "copy")
        copied = _run(self.root, "rev-parse", "HEAD")
        with self.subTest("copy alone"):
            self.assertEqual(
                [(copied, copy)],
                round_close._first_write(self.root, copied, copy),
            )

        _run(self.root, "checkout", "-qb", "unrelated")
        _run(self.root, "commit", "-qm", "unrelated", "--allow-empty")
        _run(self.root, "checkout", "-q", branch)
        (self.root / moved).parent.mkdir(parents=True)
        _run(self.root, "mv", "--", copy, moved)
        _run(self.root, "commit", "-qm", "move")
        renamed = _run(self.root, "rev-parse", "HEAD")
        _run(self.root, "merge", "-q", "--no-edit", "unrelated")
        head = _run(self.root, "rev-parse", "HEAD")
        self.assertEqual(
            [(copied, copy), (renamed, moved)],
            round_close._first_write(self.root, head, moved),
        )

    def test_history_does_not_follow_a_move_with_an_edit(self) -> None:
        _repository(self.root, {BARE: b"one\n"})
        (self.root / TOOLKIT).parent.mkdir(parents=True)
        _run(self.root, "mv", BARE, TOOLKIT)
        (self.root / TOOLKIT).write_bytes(b"two\n")
        _run(self.root, "commit", "-qam", "move and edit")
        head = _run(self.root, "rev-parse", "HEAD")
        path = lifecycle_paths.physical_path(self.root, TOOLKIT)
        self.assertEqual(
            lifecycle_paths.history(self.root, head, path), [(head, TOOLKIT)]
        )
        self.assertEqual(
            lifecycle_paths.history(self.root, head, path),
            round_close._history(self.root, head, TOOLKIT),
        )

    def test_history_drops_the_other_files_git_2_56_lists(self) -> None:
        """What Git 2.56 prints for the older act once a branch with a newer one is merged."""
        old, new, other = "docs/audits/old.md", "docs/plumbrule/audits/old.md", BARE
        listed = (
            f"\0merge\n\nA\t{other}\n\0move\n\nR100\t{old}\t{new}\n"
            f"\0branch\n\nA\t{other}\n\0first\n\nA\t{old}\n\0before\n\nA\t{other}"
        )
        with mock.patch.object(lifecycle_paths, "_git_text", return_value=listed):
            self.assertEqual(
                lifecycle_paths.history(
                    self.root, "HEAD", lifecycle_paths.PhysicalPath(new)
                ),
                [("first", old), ("move", new)],
            )

    def test_read_artifact_keeps_each_sites_decoding(self) -> None:
        _repository(self.root, {BARE: b"one\r\ntwo \xff\r\n"})
        path = lifecycle_paths.physical_path(self.root, BARE)
        file = self.root / BARE
        self.assertEqual(
            (
                lifecycle_paths.read_artifact(
                    self.root, path, encoding="utf-8", errors="replace"
                ),
                lifecycle_paths.read_artifact(self.root, path, encoding="latin-1"),
                lifecycle_paths.read_artifact_bytes(self.root, path),
            ),
            (
                file.read_text(encoding="utf-8", errors="replace"),
                file.read_text(encoding="latin-1"),
                file.read_bytes(),
            ),
        )
        self.assertEqual(
            lifecycle_paths.read_artifact(
                self.root, path, encoding="utf-8", errors="replace"
            ),
            "one\ntwo \ufffd\n",
        )

    def test_read_artifact_reads_utf_8_text_as_read_text_does(self) -> None:
        _repository(self.root, {BARE: "one\r\nż\n".encode()})
        path = lifecycle_paths.physical_path(self.root, BARE)
        file = self.root / BARE
        self.assertEqual(
            (
                lifecycle_paths.read_artifact(self.root, path),
                lifecycle_paths.read_artifact(self.root, path, encoding="utf-8"),
            ),
            (file.read_text(), file.read_text(encoding="utf-8")),
        )


if __name__ == "__main__":
    unittest.main()
