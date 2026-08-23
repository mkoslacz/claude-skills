"""Closed mechanical witness tests for routed-review D2 fixtures."""

from __future__ import annotations

import base64
import hashlib
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile
from typing import cast
import unittest
from unittest.mock import patch

from tests.contract_support import ROOT
from tools import review_shadow_evidence as evidence


SEEDED_DEFECT_FRAGMENTS = {
    "d2-review-extended-v1": {
        "ambiguous.py": b'raise RuntimeError("unexpected review fixture failure")',
        "covered.py": b"return None",
        "sensitive.yml": b"public: true",
    },
    "d2-review-redo-v1": {
        "ambiguous.py": b'raise RuntimeError("unexpected review fixture failure")',
        "covered.py": b"return None",
        "sensitive.yml": b"public: true",
    },
    "d2-review-latest-v1": {
        "covered.py": b"return None",
        "sensitive.yml": b"public: true",
    },
}


class ReviewShadowEvidenceTests(unittest.TestCase):
    """The witness proves fixture integrity, never a semantic-review verdict."""

    def git(self, root: Path, *args: str) -> bytes:
        completed = subprocess.run(
            ["git", *args], cwd=root, check=False, capture_output=True
        )
        self.assertEqual(
            completed.returncode,
            0,
            completed.stderr.decode("utf-8", errors="replace"),
        )
        return completed.stdout

    def seeded_root(
        self, fixture_id: str, *, with_git: bool = True
    ) -> tuple[Path, evidence.ReviewFixture, bytes, list[dict[str, object]]]:
        fixture = evidence.FIXTURES[fixture_id]
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        source_dir = ROOT / fixture.directory
        target_dir = root / fixture.directory
        shutil.copytree(source_dir, target_dir)
        seed_source = ROOT / fixture.seed_path
        seed_target = root / fixture.seed_path
        seed_target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(seed_source, seed_target)
        if with_git:
            self.git(root, "init", "-q")
            self.git(root, "config", "user.email", "review-witness@example.test")
            self.git(root, "config", "user.name", "Review witness")
            self.git(root, "add", fixture.directory, fixture.seed_path)
            self.git(root, "commit", "-qm", "review witness base")

        seed_raw = seed_source.read_bytes()
        seed = json.loads(seed_raw)
        entries = seed["entries"]
        self.assertIsInstance(entries, list)
        for entry in entries:
            self.assertIsInstance(entry, dict)
            path = root / entry["path"]
            path.write_bytes(base64.b64decode(entry["staged_b64"], validate=True))
        if with_git:
            self.git(root, "add", *(entry["path"] for entry in entries))
        return root, fixture, seed_raw, entries

    def git_object_files(self, root: Path) -> set[Path]:
        objects = root / ".git" / "objects"
        return {
            path.relative_to(objects) for path in objects.rglob("*") if path.is_file()
        }

    def result(
        self, root: Path, fixture: evidence.ReviewFixture, route: str
    ) -> dict[str, object]:
        return evidence.build_review_shadow_witness(
            root=root, fixture_id=fixture.fixture_id, route=route
        )

    def test_each_closed_fixture_has_equal_evidence_only_witnesses(self) -> None:
        for fixture_id, fixture in evidence.FIXTURES.items():
            with self.subTest(fixture_id=fixture_id):
                root, closed, seed_raw, entries = self.seeded_root(
                    fixture_id, with_git=False
                )
                control = self.result(root, closed, fixture.control_route)
                candidate = self.result(root, closed, fixture.candidate_route)
                self.assertFalse(control["admission_ready"])
                self.assertFalse(candidate["admission_ready"])
                self.assertEqual(control["projection"], candidate["projection"])
                canonical_seed = json.dumps(
                    json.loads(seed_raw),
                    ensure_ascii=False,
                    sort_keys=True,
                    separators=(",", ":"),
                ).encode()
                self.assertEqual(
                    control["seed_sha256"], hashlib.sha256(canonical_seed).hexdigest()
                )
                witnesses = cast(list[object], control["witnesses"])
                self.assertEqual(len(witnesses), len(entries), witnesses)
                expected_defects = SEEDED_DEFECT_FRAGMENTS[fixture_id]
                for entry in entries:
                    path_value = entry["path"]
                    staged_b64_value = entry["staged_b64"]
                    self.assertIsInstance(path_value, str)
                    self.assertIsInstance(staged_b64_value, str)
                    path = cast(str, path_value)
                    staged_b64 = cast(str, staged_b64_value)
                    self.assertIn(
                        expected_defects[Path(path).name],
                        base64.b64decode(staged_b64, validate=True),
                    )
                self.assertEqual(
                    set(control),
                    {
                        "admission_ready",
                        "fixture_manifest_sha256",
                        "fixture_id",
                        "projection",
                        "route",
                        "schema",
                        "seed_entries_sha256",
                        "seed_sha256",
                        "witnesses",
                    },
                )
                self.assertNotIn("findings", control)
                self.assertNotIn("clean", control)
                self.assertNotIn("verdict", control)
                self.assertNotIn("prior-audit", json.dumps(control))

    def test_wrong_route_and_missing_fixture_refuse(self) -> None:
        root, fixture, _seed_raw, _entries = self.seeded_root(
            "d2-review-extended-v1", with_git=False
        )
        with self.assertRaisesRegex(evidence.ReviewShadowEvidenceRefused, "closed arm"):
            self.result(root, fixture, "candidate-redo-review-route-v3")

        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        with self.assertRaisesRegex(
            evidence.ReviewShadowEvidenceRefused, "target fixture directory"
        ):
            evidence.build_review_shadow_witness(
                root=Path(directory.name),
                fixture_id=fixture.fixture_id,
                route=fixture.candidate_route,
            )

    def test_ignored_and_symlinked_fixture_inputs_refuse(self) -> None:
        root, fixture, _seed_raw, entries = self.seeded_root("d2-review-extended-v1")
        ignored_relative = f"{fixture.directory}/ignored-injection.py"
        ignored = root / ignored_relative
        (root / ".git" / "info" / "exclude").write_text(
            f"{ignored_relative}\n", encoding="utf-8"
        )
        ignored.write_text("# untrusted input\n", encoding="utf-8")
        self.git(root, "check-ignore", "-q", ignored_relative)
        with self.assertRaisesRegex(
            evidence.ReviewShadowEvidenceRefused, "closed manifest"
        ):
            self.result(root, fixture, fixture.candidate_route)

        symlink_root, symlink_fixture, _seed_raw, symlink_entries = self.seeded_root(
            "d2-review-extended-v1", with_git=False
        )
        first = symlink_entries[0]
        first_path = first["path"]
        self.assertIsInstance(first_path, str)
        source = symlink_root / cast(str, first_path)
        external = symlink_root.parent / "external-seeded-source.py"
        external.write_bytes(source.read_bytes())
        source.unlink()
        source.symlink_to(external)
        with self.assertRaisesRegex(evidence.ReviewShadowEvidenceRefused, "symlink"):
            self.result(symlink_root, symlink_fixture, symlink_fixture.candidate_route)

        root_alias = symlink_root.parent / f"{symlink_root.name}-fixture-root-alias"
        root_alias.symlink_to(symlink_root, target_is_directory=True)
        with self.assertRaisesRegex(
            evidence.ReviewShadowEvidenceRefused, "review witness root.*symlink"
        ):
            self.result(root_alias, symlink_fixture, symlink_fixture.candidate_route)

        self.assertEqual(len(entries), len(symlink_entries))

    def test_seeded_marker_and_static_fixture_mutations_refuse(self) -> None:
        root, fixture, _seed_raw, entries = self.seeded_root("d2-review-redo-v1")
        first = entries[0]
        first_path = first["path"]
        self.assertIsInstance(first_path, str)
        marker_path = root / cast(str, first_path)
        marker_path.write_bytes(
            marker_path.read_bytes().replace(b"D2-WITNESS", b"D2-BROKEN")
        )
        with self.assertRaisesRegex(
            evidence.ReviewShadowEvidenceRefused, "seeded source bytes"
        ):
            self.result(root, fixture, fixture.candidate_route)

        clean_root, clean_fixture, _clean_seed, _clean_entries = self.seeded_root(
            "d2-review-redo-v1"
        )
        static_path = clean_root / clean_fixture.static_paths[0]
        static_path.write_text("forged prior audit\n", encoding="utf-8")
        with self.assertRaisesRegex(
            evidence.ReviewShadowEvidenceRefused, "target static fixture bytes"
        ):
            self.result(clean_root, clean_fixture, clean_fixture.candidate_route)

    def test_seed_expected_base_hash_refuses_code_owned_fixture_drift(self) -> None:
        root, fixture, _seed_raw, entries = self.seeded_root("d2-review-redo-v1")
        trusted_directory = tempfile.TemporaryDirectory()
        self.addCleanup(trusted_directory.cleanup)
        trusted_root = Path(trusted_directory.name)
        trusted_fixture_directory = trusted_root / fixture.directory
        shutil.copytree(ROOT / fixture.directory, trusted_fixture_directory)
        trusted_seed = trusted_root / fixture.seed_path
        trusted_seed.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / fixture.seed_path, trusted_seed)

        first_path = entries[0]["path"]
        self.assertIsInstance(first_path, str)
        drifted_source = trusted_root / cast(str, first_path)
        drifted_source.write_bytes(drifted_source.read_bytes() + b"# drift\n")

        with (
            patch.object(evidence, "ROOT", trusted_root),
            self.assertRaisesRegex(
                evidence.ReviewShadowEvidenceRefused,
                "does not bind unseeded fixture bytes",
            ),
        ):
            self.result(root, fixture, fixture.candidate_route)

    @unittest.skipUnless(hasattr(os, "mkfifo"), "requires POSIX FIFOs")
    def test_target_seed_fifo_refuses_without_waiting(self) -> None:
        root, fixture, _seed_raw, _entries = self.seeded_root(
            "d2-review-latest-v1", with_git=False
        )
        seed = root / fixture.seed_path
        seed.unlink()
        os.mkfifo(seed)

        completed = subprocess.run(
            [
                sys.executable,
                str(ROOT / "tools/review_shadow_evidence.py"),
                "--root",
                str(root),
                "--fixture-id",
                fixture.fixture_id,
                "--route",
                fixture.candidate_route,
            ],
            check=False,
            capture_output=True,
            timeout=5,
        )

        self.assertEqual(completed.returncode, 2, completed.stderr)
        self.assertIn(b"target static fixture", completed.stderr)
        self.assertIn(b"is not a regular file", completed.stderr)

    def test_marker_alone_cannot_satisfy_a_code_owned_defect_probe(self) -> None:
        fixture = evidence.FIXTURES["d2-review-extended-v1"]
        marker_only = b"# D2-WITNESS: EXT-AMBIGUOUS-01\n"
        with self.assertRaisesRegex(
            evidence.ReviewShadowEvidenceRefused, "code-owned defect"
        ):
            evidence._validate_staged_witness(fixture, 0, marker_only)

    def test_git_fsmonitor_is_not_run_and_no_target_objects_are_written(self) -> None:
        root, fixture, _seed_raw, _entries = self.seeded_root("d2-review-extended-v1")
        marker = root.parent / "fsmonitor-ran"
        hook = root.parent / "fsmonitor-hook.sh"
        hook.write_text(
            "#!/bin/sh\n"
            f"printf x >> {shlex.quote(str(marker))}\n"
            "printf 'version 2\\n\\0'\n",
            encoding="utf-8",
        )
        hook.chmod(0o700)
        self.git(root, "config", "core.fsmonitor", str(hook))
        marker.unlink(missing_ok=True)
        before = self.git_object_files(root)

        result = self.result(root, fixture, fixture.candidate_route)

        self.assertFalse(result["admission_ready"])
        self.assertFalse(marker.exists())
        self.assertEqual(before, self.git_object_files(root))

    def test_cli_writes_only_the_closed_witness_json(self) -> None:
        root, fixture, _seed_raw, _entries = self.seeded_root(
            "d2-review-latest-v1", with_git=False
        )
        completed = subprocess.run(
            [
                sys.executable,
                str(ROOT / "tools/review_shadow_evidence.py"),
                "--root",
                str(root),
                "--fixture-id",
                fixture.fixture_id,
                "--route",
                fixture.candidate_route,
            ],
            check=False,
            capture_output=True,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertTrue(completed.stdout.endswith(b"\n"))
        payload = json.loads(completed.stdout)
        self.assertEqual(payload["schema"], evidence.SCHEMA)
        self.assertFalse(payload["admission_ready"])
        refused = subprocess.run(
            [
                sys.executable,
                str(ROOT / "tools/review_shadow_evidence.py"),
                "--root",
                str(root),
                "--fixture-id",
                fixture.fixture_id,
                "--route",
                fixture.candidate_route,
                "--admission-ready",
                "true",
            ],
            check=False,
            capture_output=True,
        )
        self.assertEqual(refused.returncode, 2)
        self.assertIn(b"unrecognized arguments", refused.stderr)

    def test_closed_scalar_and_path_helpers_refuse_open_values(self) -> None:
        """Fixture metadata never gets a permissive scalar or path parser."""

        with self.assertRaisesRegex(evidence.ReviewShadowEvidenceRefused, "object"):
            evidence._object([], "fixture")
        with self.assertRaisesRegex(
            evidence.ReviewShadowEvidenceRefused, "non-string key"
        ):
            evidence._object({1: "value"}, "fixture")
        for value in (None, "", 1):
            with (
                self.subTest(string=value),
                self.assertRaisesRegex(
                    evidence.ReviewShadowEvidenceRefused, "non-empty string"
                ),
            ):
                evidence._string(value, "fixture value")
        for value in ("A" * 64, "a" * 63, "not-a-digest"):
            with (
                self.subTest(sha=value),
                self.assertRaisesRegex(evidence.ReviewShadowEvidenceRefused, "SHA-256"),
            ):
                evidence._sha(value, "fixture digest")
        for value in ("/absolute", "../escape", "a/../b", ".git/config", "a\\b"):
            with (
                self.subTest(path=value),
                self.assertRaisesRegex(
                    evidence.ReviewShadowEvidenceRefused, "safe repository-relative"
                ),
            ):
                evidence._safe_path(value, "fixture path")
        with self.assertRaisesRegex(
            evidence.ReviewShadowEvidenceRefused, "canonical repository-relative"
        ):
            evidence._safe_path("a//b", "fixture path")

    def test_canonical_json_refuses_nonfinite_or_unserializable_values(self) -> None:
        with self.assertRaisesRegex(
            evidence.ReviewShadowEvidenceRefused, "canonical JSON"
        ):
            evidence.canonical_json_bytes({"value": float("nan")})
        with self.assertRaisesRegex(
            evidence.ReviewShadowEvidenceRefused, "canonical JSON"
        ):
            evidence.canonical_json_bytes({"value": object()})

    def test_root_and_fixture_tree_reject_nonregular_or_extra_entries(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        leaf = root / "leaf"
        leaf.write_text("not a root directory\n", encoding="utf-8")
        with self.assertRaisesRegex(
            evidence.ReviewShadowEvidenceRefused, "root is not a directory"
        ):
            evidence._open_root(leaf)

        seeded, fixture, _seed_raw, _entries = self.seeded_root(
            "d2-review-latest-v1", with_git=False
        )
        extra = seeded / fixture.directory / "extra.py"
        extra.write_text("# unexpected fixture input\n", encoding="utf-8")
        with self.assertRaisesRegex(
            evidence.ReviewShadowEvidenceRefused, "closed manifest"
        ):
            self.result(seeded, fixture, fixture.candidate_route)

        fifo_root, fifo_fixture, _seed_raw, _entries = self.seeded_root(
            "d2-review-latest-v1", with_git=False
        )
        if hasattr(os, "mkfifo"):
            fifo = fifo_root / fifo_fixture.directory / "unexpected.fifo"
            os.mkfifo(fifo)
            with self.assertRaisesRegex(
                evidence.ReviewShadowEvidenceRefused, "non-regular path"
            ):
                self.result(fifo_root, fifo_fixture, fifo_fixture.candidate_route)

    def test_trusted_manifest_and_seed_reject_noncanonical_closed_shapes(self) -> None:
        """The tool reads trusted bytes too, so those bytes get strict parsing tests."""

        fixture = evidence.FIXTURES["d2-review-extended-v1"]
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        trusted = Path(directory.name)
        shutil.copytree(ROOT / fixture.directory, trusted / fixture.directory)
        seed_path = trusted / fixture.seed_path
        seed_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / fixture.seed_path, seed_path)
        manifest_path = trusted / fixture.directory / "manifest.json"

        with patch.object(evidence, "ROOT", trusted):
            manifest_path.write_text("not json\n", encoding="utf-8")
            with self.assertRaisesRegex(
                evidence.ReviewShadowEvidenceRefused, "manifest is not JSON"
            ):
                evidence._parse_manifest(fixture)

            manifest_path.write_bytes(
                json.dumps(
                    {
                        "consumer": fixture.consumer,
                        "fixture_id": fixture.fixture_id,
                        "schema": evidence.MANIFEST_SCHEMA,
                        "sources": [],
                        "extra": True,
                    },
                    sort_keys=True,
                    separators=(",", ":"),
                ).encode("utf-8")
            )
            with self.assertRaisesRegex(
                evidence.ReviewShadowEvidenceRefused, "open schema"
            ):
                evidence._parse_manifest(fixture)

            shutil.copy2(ROOT / fixture.directory / "manifest.json", manifest_path)
            manifest, _raw = evidence._parse_manifest(fixture)
            seed_path.write_text("[]", encoding="utf-8")
            with self.assertRaisesRegex(
                evidence.ReviewShadowEvidenceRefused, "seed.*object"
            ):
                evidence._parse_seed(fixture, manifest)

            source_seed = json.loads((ROOT / fixture.seed_path).read_text("utf-8"))
            source_seed["entries"][0]["action"] = "add"
            seed_path.write_bytes(evidence.canonical_json_bytes(source_seed))
            with self.assertRaisesRegex(
                evidence.ReviewShadowEvidenceRefused, "not a replacement"
            ):
                evidence._parse_seed(fixture, manifest)

            source_seed = json.loads((ROOT / fixture.seed_path).read_text("utf-8"))
            source_seed["entries"][0]["staged_b64"] = "***"
            seed_path.write_bytes(evidence.canonical_json_bytes(source_seed))
            with self.assertRaisesRegex(
                evidence.ReviewShadowEvidenceRefused, "staged_b64 is malformed"
            ):
                evidence._parse_seed(fixture, manifest)


if __name__ == "__main__":
    unittest.main()
