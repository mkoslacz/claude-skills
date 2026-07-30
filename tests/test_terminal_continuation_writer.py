"""Offline contract tests for the append-only terminal-continuation writer."""

from __future__ import annotations

import concurrent.futures
import json
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests.test_terminal_continuation_router import ROUTER, facts, reference


REPO_ROOT = Path(__file__).resolve().parents[1]
WRITER = REPO_ROOT / "brain-memory" / "tools" / "record-terminal-continuation.py"
DOCTOR = REPO_ROOT / "brain-memory" / "setup" / "doctor.sh"


class TerminalContinuationWriterTests(unittest.TestCase):
    """The writer is local-only, bounded, idempotent, and append-only."""

    maxDiff = None

    def make_vault(self, root: Path) -> tuple[Path, Path]:
        vault = (root / "vault").resolve()
        ai = vault / "AI"
        ai.mkdir(parents=True)
        (ai / "__manifest.md").write_text("# test vault\n", encoding="utf-8")
        home = root / "home"
        config = home / ".config" / "brain-memory" / "config.json"
        config.parent.mkdir(parents=True)
        config.write_text(
            json.dumps(
                {
                    "schema_version": 1,
                    "vault_root": str(vault),
                    "installed_agents": ["codex", "claude"],
                    "mcp_configured": False,
                }
            ),
            encoding="utf-8",
        )
        return vault, home

    def write_request(self, root: Path, raw: dict[str, object]) -> Path:
        request = root / "request.json"
        request.write_text(json.dumps(raw), encoding="utf-8")
        return request

    def config_path(self, home: Path) -> Path:
        return home / ".config" / "brain-memory" / "config.json"

    def set_vault_root(self, home: Path, vault_root: str) -> None:
        config = json.loads(self.config_path(home).read_text(encoding="utf-8"))
        config["vault_root"] = vault_root
        self.config_path(home).write_text(json.dumps(config), encoding="utf-8")

    def environment(self, home: Path) -> dict[str, str]:
        env = os.environ.copy()
        env.pop("XDG_CONFIG_HOME", None)
        env["HOME"] = str(home)
        env["PYTHONPYCACHEPREFIX"] = (
            "/private/tmp/claude-skills-terminal-continuation-pycache"
        )
        return env

    def run_writer(
        self, request: Path, home: Path
    ) -> tuple[subprocess.CompletedProcess[str], dict[str, object]]:
        result = subprocess.run(
            [str(WRITER), "--request", str(request)],
            cwd=REPO_ROOT,
            env=self.environment(home),
            capture_output=True,
            text=True,
            check=False,
            timeout=30,
        )
        self.assertEqual("", result.stderr, result.stderr)
        self.assertEqual(1, len(result.stdout.splitlines()), result.stdout)
        return result, json.loads(result.stdout)

    def run_doctor(self, home: Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [
                str(DOCTOR),
                "--target-home",
                str(home),
                "--continuation-quality-only",
            ],
            cwd=REPO_ROOT,
            env=self.environment(home),
            capture_output=True,
            text=True,
            check=False,
            timeout=30,
        )

    def test_valid_request_is_append_only_idempotent_and_doctor_is_session_independent(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            vault, home = self.make_vault(root)
            prepared = ROUTER.prepare_terminal_continuation(facts())
            request = self.write_request(root, prepared)

            empty_doctor = self.run_doctor(home)
            self.assertEqual(
                0, empty_doctor.returncode, empty_doctor.stdout + empty_doctor.stderr
            )
            self.assertIn("kontynuacje: sprawdzono 0", empty_doctor.stdout)

            first, first_body = self.run_writer(request, home)
            self.assertEqual(0, first.returncode, first.stdout)
            self.assertEqual(True, first_body["written"])
            self.assertEqual(True, first_body["created"])
            self.assertEqual("available", first_body["memory_write"])
            self.assertEqual(prepared["handoff"], first_body["handoff"])
            portable = str(first_body["portable_reference"])
            self.assertRegex(
                portable,
                r"^vault:AI/Continuations/\d{8}-\d{6}Z-record-terminal-continuation-"
                r"impl-guide-tc_[a-f0-9]{20}\.md$",
            )

            continuations = vault / "AI" / "Continuations"
            record = continuations / portable.removeprefix("vault:AI/Continuations/")
            first_bytes = record.read_bytes()
            self.assertIn(b"## Stan i granica", first_bytes)
            self.assertIn(b"## Handoff nast\xc4\x99pnej sesji", first_bytes)
            self.assertIn(b"## Routing pami\xc4\x99ci", first_bytes)
            self.assertIn(prepared["handoff"].encode("utf-8"), first_bytes)
            self.assertFalse((vault / "AI" / "Sessions").exists())

            second, second_body = self.run_writer(request, home)
            self.assertEqual(0, second.returncode, second.stdout)
            self.assertEqual(True, second_body["written"])
            self.assertEqual(False, second_body["created"])
            self.assertEqual(portable, second_body["portable_reference"])
            self.assertEqual(first_bytes, record.read_bytes())

            doctor = self.run_doctor(home)
            self.assertEqual(0, doctor.returncode, doctor.stdout + doctor.stderr)
            self.assertIn("kontynuacje: sprawdzono 1", doctor.stdout)

    def test_doctor_rejects_nonportable_or_unbounded_reference_fields(self) -> None:
        oversized_source_refs = [
            reference(
                f"art_terminal_source_{index}",
                "sha256:" + "a" * 64,
                f"run_terminal_source_{index}",
                f"terminal-source-{index}",
            )
            for index in range(17)
        ]
        graph_ref_row = facts()["evidence"]["graph"]["ref_set"][0]
        self.assertIsInstance(graph_ref_row, dict)
        oversized_graph_ref_set = [
            {**graph_ref_row, "component": f"toolkit-{index}"} for index in range(17)
        ]
        mutations = [
            ("guide absolute", "guide_ref", "/absolute/path/not-portable"),
            ("findings absolute", "findings_ref", "/absolute/path/not-portable"),
            ("guide object", "guide_ref", {}),
            ("findings object", "findings_ref", {}),
            ("source refs bound", "source_refs", oversized_source_refs),
            (
                "graph frontier bound",
                "graph_frontier",
                [f"evt_terminal_{index}" for index in range(17)],
            ),
            ("graph ref set bound", "graph_ref_set", oversized_graph_ref_set),
        ]
        for label, field, value in mutations:
            with self.subTest(label=label), tempfile.TemporaryDirectory() as temp_dir:
                root = Path(temp_dir)
                vault, home = self.make_vault(root)
                prepared = ROUTER.prepare_terminal_continuation(facts())
                created, body = self.run_writer(
                    self.write_request(root, prepared), home
                )
                self.assertEqual(0, created.returncode, created.stdout)
                record = (
                    vault
                    / "AI"
                    / "Continuations"
                    / str(body["portable_reference"]).removeprefix(
                        "vault:AI/Continuations/"
                    )
                )
                original = record.read_text(encoding="utf-8")
                self.assertIn("guide_ref: null\n", original)
                self.assertIn("findings_ref: null\n", original)
                valid = self.run_doctor(home)
                self.assertEqual(0, valid.returncode, valid.stdout + valid.stderr)

                replacement = f"{field}: {json.dumps(value, separators=(',', ':'))}"
                mutated, count = re.subn(
                    rf"(?m)^{re.escape(field)}: .*$", replacement, original
                )
                self.assertEqual(1, count)
                record.write_text(mutated, encoding="utf-8")

                rejected = self.run_doctor(home)
                self.assertNotEqual(
                    0, rejected.returncode, rejected.stdout + rejected.stderr
                )
                self.assertIn("nie spełnia pełnego kontraktu", rejected.stdout)

    def test_doctor_rejects_empty_required_body_sections(self) -> None:
        mutations = [
            (
                "state and boundary",
                r"(?s)(## Stan i granica\n).*?(?=\n## Handoff następnej sesji\n)",
            ),
            (
                "next-session handoff",
                r"(?s)(## Handoff następnej sesji\n).*?(?=\n## Routing pamięci\n)",
            ),
            ("memory routing", r"(?s)(## Routing pamięci\n).*"),
        ]
        for label, expression in mutations:
            with self.subTest(label=label), tempfile.TemporaryDirectory() as temp_dir:
                root = Path(temp_dir)
                vault, home = self.make_vault(root)
                prepared = ROUTER.prepare_terminal_continuation(facts())
                created, body = self.run_writer(
                    self.write_request(root, prepared), home
                )
                self.assertEqual(0, created.returncode, created.stdout)
                record = (
                    vault
                    / "AI"
                    / "Continuations"
                    / str(body["portable_reference"]).removeprefix(
                        "vault:AI/Continuations/"
                    )
                )
                original = record.read_text(encoding="utf-8")
                valid = self.run_doctor(home)
                self.assertEqual(0, valid.returncode, valid.stdout + valid.stderr)

                mutated, count = re.subn(expression, r"\1", original)
                self.assertEqual(1, count)
                record.write_text(mutated, encoding="utf-8")

                rejected = self.run_doctor(home)
                self.assertNotEqual(
                    0, rejected.returncode, rejected.stdout + rejected.stderr
                )
                self.assertIn("nie spełnia pełnego kontraktu", rejected.stdout)

    def test_doctor_rejects_parallel_state_with_one_graph_head(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            vault, home = self.make_vault(root)
            prepared = ROUTER.prepare_terminal_continuation(facts())
            created, body = self.run_writer(self.write_request(root, prepared), home)
            self.assertEqual(0, created.returncode, created.stdout)
            record = (
                vault
                / "AI"
                / "Continuations"
                / str(body["portable_reference"]).removeprefix(
                    "vault:AI/Continuations/"
                )
            )
            original = record.read_text(encoding="utf-8")
            valid = self.run_doctor(home)
            self.assertEqual(0, valid.returncode, valid.stdout + valid.stderr)

            mutated, count = re.subn(
                r"(?m)^terminal_state: current$", "terminal_state: parallel", original
            )
            self.assertEqual(1, count)
            record.write_text(mutated, encoding="utf-8")

            rejected = self.run_doctor(home)
            self.assertNotEqual(
                0, rejected.returncode, rejected.stdout + rejected.stderr
            )
            self.assertIn("nie spełnia pełnego kontraktu", rejected.stdout)

    def test_changed_terminal_boundary_creates_a_distinct_successor(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            vault, home = self.make_vault(root)
            first = ROUTER.prepare_terminal_continuation(facts())
            changed_facts = facts()
            changed_facts["terminal"] = {"outcome": "partial", "state": "current"}
            second = ROUTER.prepare_terminal_continuation(changed_facts)
            self.assertNotEqual(first["continuation_id"], second["continuation_id"])

            first_result, _ = self.run_writer(self.write_request(root, first), home)
            self.assertEqual(0, first_result.returncode, first_result.stdout)
            second_request = root / "changed-request.json"
            second_request.write_text(json.dumps(second), encoding="utf-8")
            second_result, second_body = self.run_writer(second_request, home)
            self.assertEqual(0, second_result.returncode, second_result.stdout)
            self.assertEqual(True, second_body["created"])
            records = list((vault / "AI" / "Continuations").glob("*.md"))
            self.assertEqual(3, len(records), records)

    def test_invalid_request_and_collision_are_visible_without_overwrite(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            vault, home = self.make_vault(root)
            invalid = self.write_request(root, {"handoff": "niezweryfikowane"})
            failed, body = self.run_writer(invalid, home)
            self.assertNotEqual(0, failed.returncode)
            self.assertEqual("blocked", body["memory_write"])
            self.assertEqual("REQUEST_INVALID", body["code"])
            self.assertFalse((vault / "AI" / "Continuations").exists())

            prepared = ROUTER.prepare_terminal_continuation(facts())
            request = self.write_request(root, prepared)
            created, created_body = self.run_writer(request, home)
            self.assertEqual(0, created.returncode, created.stdout)
            record = (
                vault
                / "AI"
                / "Continuations"
                / str(created_body["portable_reference"]).removeprefix(
                    "vault:AI/Continuations/"
                )
            )
            record.write_bytes(record.read_bytes() + b"tamper\n")
            conflicted, conflict_body = self.run_writer(request, home)
            self.assertNotEqual(0, conflicted.returncode)
            self.assertEqual("COLLISION_CONFLICT", conflict_body["code"])
            self.assertTrue(record.read_bytes().endswith(b"tamper\n"))

    def test_unavailable_vault_preserves_the_rendered_handoff_without_network(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            home = root / "home"
            home.mkdir()
            prepared = ROUTER.prepare_terminal_continuation(facts())
            request = self.write_request(root, prepared)
            failed, body = self.run_writer(request, home)
            self.assertNotEqual(0, failed.returncode)
            self.assertEqual("unavailable", body["memory_write"])
            self.assertEqual("CONFIG_MISSING", body["code"])
            self.assertEqual(prepared["handoff"], body["handoff"])
            self.assertFalse((root / "vault").exists())

    def test_concurrent_retries_create_exactly_one_record(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            vault, home = self.make_vault(root)
            request = self.write_request(
                root, ROUTER.prepare_terminal_continuation(facts())
            )
            with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
                results = list(
                    executor.map(lambda _: self.run_writer(request, home), range(2))
                )
            bodies = [body for _, body in results]
            detail = [(result.returncode, body) for result, body in results]
            self.assertEqual(
                2, sum(result.returncode == 0 for result, _ in results), detail
            )
            self.assertEqual(1, sum(body.get("created") is True for body in bodies))
            self.assertEqual(1, sum(body.get("created") is False for body in bodies))
            self.assertEqual(
                2, len(list((vault / "AI" / "Continuations").glob("*.md")))
            )

    def test_final_filename_rejects_path_traversal_from_a_mutated_payload(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            vault, home = self.make_vault(root)
            prepared = ROUTER.prepare_terminal_continuation(facts())
            prepared["filename_key"] = "20260730-101500Z-../../escape"
            request = self.write_request(root, prepared)
            failed, body = self.run_writer(request, home)
            self.assertNotEqual(0, failed.returncode)
            self.assertEqual("REQUEST_INVALID", body["code"])
            self.assertFalse((vault / "escape").exists())

    def test_shell_shaped_blocker_remains_literal_data(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            vault, home = self.make_vault(root)
            marker = root / "must-not-exist"
            raw = facts()
            raw["terminal"] = {
                "outcome": "blocked",
                "state": "current",
                "blocker": f"$(touch {marker})",
            }
            request = self.write_request(
                root, ROUTER.prepare_terminal_continuation(raw)
            )
            result, body = self.run_writer(request, home)
            self.assertEqual(0, result.returncode, result.stdout)
            self.assertFalse(marker.exists())
            record = (
                vault
                / "AI"
                / "Continuations"
                / str(body["portable_reference"]).removeprefix(
                    "vault:AI/Continuations/"
                )
            )
            self.assertIn(f"$(touch {marker})".encode(), record.read_bytes())

    def test_configuration_and_vault_refusals_create_no_continuation(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            vault, home = self.make_vault(root)
            request = self.write_request(
                root, ROUTER.prepare_terminal_continuation(facts())
            )

            self.config_path(home).write_text("{", encoding="utf-8")
            malformed, malformed_body = self.run_writer(request, home)
            self.assertNotEqual(0, malformed.returncode)
            self.assertEqual("CONFIG_INVALID", malformed_body["code"])
            self.assertFalse((vault / "AI" / "Continuations").exists())

            self.config_path(home).write_text(
                json.dumps(
                    {
                        "schema_version": 1,
                        "vault_root": str(vault),
                        "installed_agents": ["codex"],
                        "mcp_configured": False,
                    }
                ),
                encoding="utf-8",
            )
            self.set_vault_root(home, str((root / "missing-vault").resolve()))
            missing, missing_body = self.run_writer(request, home)
            self.assertNotEqual(0, missing.returncode)
            self.assertEqual("VAULT_MISSING", missing_body["code"])

            file_root = (root / "not-a-vault").resolve()
            file_root.write_text("not a directory", encoding="utf-8")
            self.set_vault_root(home, str(file_root))
            not_directory, not_directory_body = self.run_writer(request, home)
            self.assertNotEqual(0, not_directory.returncode)
            self.assertEqual("VAULT_NOT_DIRECTORY", not_directory_body["code"])

    def test_ai_and_manifest_refusals_never_repair_existing_user_content(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            vault, home = self.make_vault(root)
            request = self.write_request(
                root, ROUTER.prepare_terminal_continuation(facts())
            )
            manifest = vault / "AI" / "__manifest.md"
            manifest.unlink()
            missing_ai_manifest, missing_ai_body = self.run_writer(request, home)
            self.assertNotEqual(0, missing_ai_manifest.returncode)
            self.assertEqual("AI_MANIFEST_MISSING", missing_ai_body["code"])

            manifest.write_text("# restored\n", encoding="utf-8")
            continuations = vault / "AI" / "Continuations"
            continuations.mkdir()
            (continuations / "operator-owned.txt").write_text("keep", encoding="utf-8")
            missing_continuation_manifest, missing_continuation_body = self.run_writer(
                request, home
            )
            self.assertNotEqual(0, missing_continuation_manifest.returncode)
            self.assertEqual(
                "CONTINUATION_MANIFEST_MISSING", missing_continuation_body["code"]
            )
            self.assertEqual(
                "keep",
                (continuations / "operator-owned.txt").read_text(encoding="utf-8"),
            )

            (continuations / "__manifest.md").write_text(
                "not a manifest", encoding="utf-8"
            )
            malformed, malformed_body = self.run_writer(request, home)
            self.assertNotEqual(0, malformed.returncode)
            self.assertEqual("CONTINUATION_MANIFEST_INVALID", malformed_body["code"])
            self.assertEqual(0, len(list(continuations.glob("*tc_*.md"))))

    def test_symlink_escape_and_unwritable_ai_are_blocked(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            vault, home = self.make_vault(root)
            request = self.write_request(
                root, ROUTER.prepare_terminal_continuation(facts())
            )
            ai = vault / "AI"
            outside = root / "outside"
            outside.mkdir()
            (ai / "__manifest.md").unlink()
            ai.rmdir()
            ai.symlink_to(outside, target_is_directory=True)
            escaped, escaped_body = self.run_writer(request, home)
            self.assertNotEqual(0, escaped.returncode)
            self.assertEqual("AI_PATH_ESCAPE", escaped_body["code"])
            self.assertFalse((outside / "Continuations").exists())

            ai.unlink()
            ai.mkdir()
            (ai / "__manifest.md").write_text("# restored\n", encoding="utf-8")
            ai.chmod(0o500)
            try:
                unwritable, unwritable_body = self.run_writer(request, home)
            finally:
                ai.chmod(0o700)
            self.assertNotEqual(0, unwritable.returncode)
            self.assertEqual("AI_NOT_WRITABLE", unwritable_body["code"])
            self.assertFalse((ai / "Continuations").exists())


if __name__ == "__main__":
    unittest.main()
