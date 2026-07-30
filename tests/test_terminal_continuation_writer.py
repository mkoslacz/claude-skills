"""Offline contract tests for the append-only terminal-continuation writer."""

from __future__ import annotations

import concurrent.futures
import copy
import json
import os
import re
import subprocess
import tempfile
import unittest
from collections.abc import Callable
from pathlib import Path

from tests.test_terminal_continuation_router import ROUTER, facts, reference


REPO_ROOT = Path(__file__).resolve().parents[1]
WRITER = REPO_ROOT / "brain-memory" / "tools" / "record-terminal-continuation.py"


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

    def validate_record(
        self, record: Path
    ) -> tuple[subprocess.CompletedProcess[str], dict[str, object]]:
        result = subprocess.run(
            [
                str(WRITER),
                "--validate-record",
                str(record),
            ],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=False,
            timeout=30,
        )
        self.assertEqual("", result.stderr, result.stderr)
        self.assertEqual(1, len(result.stdout.splitlines()), result.stdout)
        return result, json.loads(result.stdout)

    def test_valid_request_is_append_only_idempotent_and_record_validator_is_session_independent(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            vault, home = self.make_vault(root)
            prepared = ROUTER.prepare_terminal_continuation(facts())
            request = self.write_request(root, prepared)

            first, first_body = self.run_writer(request, home)
            self.assertEqual(0, first.returncode, first.stdout)
            self.assertEqual(True, first_body["written"])
            self.assertEqual(True, first_body["created"])
            self.assertEqual("available", first_body["memory_write"])
            self.assertEqual("host_required", first_body["handoff_delivery"])
            self.assertEqual(prepared["handoff_digest"], first_body["handoff_digest"])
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
            self.assertIn(
                f"handoff_digest: {prepared['handoff_digest']}".encode(),
                first_bytes,
            )
            self.assertIn(b"handoff_delivery: host_required", first_bytes)
            self.assertFalse((vault / "AI" / "Sessions").exists())

            second, second_body = self.run_writer(request, home)
            self.assertEqual(0, second.returncode, second.stdout)
            self.assertEqual(True, second_body["written"])
            self.assertEqual(False, second_body["created"])
            self.assertEqual(portable, second_body["portable_reference"])
            self.assertEqual("host_required", second_body["handoff_delivery"])
            self.assertEqual(prepared["handoff_digest"], second_body["handoff_digest"])
            self.assertEqual(first_bytes, record.read_bytes())

            validated, validator_body = self.validate_record(record)
            self.assertEqual(0, validated.returncode, validated.stdout)
            self.assertEqual(True, validator_body["valid"])
            self.assertEqual(2, validator_body["contract"])

    def test_record_validator_rejects_nonportable_or_unbounded_reference_fields(
        self,
    ) -> None:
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
                valid, valid_body = self.validate_record(record)
                self.assertEqual(0, valid.returncode, valid.stdout + valid.stderr)
                self.assertEqual(True, valid_body["valid"])

                replacement = f"{field}: {json.dumps(value, separators=(',', ':'))}"
                mutated, count = re.subn(
                    rf"(?m)^{re.escape(field)}: .*$", replacement, original
                )
                self.assertEqual(1, count)
                record.write_text(mutated, encoding="utf-8")

                rejected, rejected_body = self.validate_record(record)
                self.assertNotEqual(
                    0, rejected.returncode, rejected.stdout + rejected.stderr
                )
                self.assertEqual(False, rejected_body["valid"])

    def test_record_validator_rejects_empty_required_body_sections(self) -> None:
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
                valid, valid_body = self.validate_record(record)
                self.assertEqual(0, valid.returncode, valid.stdout + valid.stderr)
                self.assertEqual(True, valid_body["valid"])

                mutated, count = re.subn(expression, r"\1", original)
                self.assertEqual(1, count)
                record.write_text(mutated, encoding="utf-8")

                rejected, rejected_body = self.validate_record(record)
                self.assertNotEqual(
                    0, rejected.returncode, rejected.stdout + rejected.stderr
                )
                self.assertEqual(False, rejected_body["valid"])

    def test_record_validator_rejects_parallel_state_with_one_graph_head(self) -> None:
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
            valid, valid_body = self.validate_record(record)
            self.assertEqual(0, valid.returncode, valid.stdout + valid.stderr)
            self.assertEqual(True, valid_body["valid"])

            mutated, count = re.subn(
                r"(?m)^terminal_state: current$", "terminal_state: parallel", original
            )
            self.assertEqual(1, count)
            record.write_text(mutated, encoding="utf-8")

            rejected, rejected_body = self.validate_record(record)
            self.assertNotEqual(
                0, rejected.returncode, rejected.stdout + rejected.stderr
            )
            self.assertEqual(False, rejected_body["valid"])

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

    def test_generic_failure_handoff_has_an_exact_natural_polish_snapshot(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            home = root / "home"
            request = self.write_request(root, {})
            result, body = self.run_writer(request, home)

        expected = (
            "Kontynuuj wyłącznie na podstawie zweryfikowanych faktów terminalnych. "
            "Lokalny zapis kontynuacji nie został wykonany; napraw wskazany warunek, "
            "ponownie przygotuj ten sam ograniczony zestaw danych i nie zmieniaj grafu "
            "ani zapieczętowanych artefaktów podczas odzyskiwania pamięci."
        )
        self.assertNotEqual(0, result.returncode)
        self.assertEqual("CONFIG_MISSING", body["code"])
        self.assertEqual(expected, body["handoff"])
        self.assertEqual("host_required", body["handoff_delivery"])
        self.assertNotIn("shown", body["handoff"])
        for hybrid in ("bounded payload", "graphu", "sealed artifacts"):
            with self.subTest(hybrid=hybrid):
                self.assertNotIn(hybrid, body["handoff"])

    def test_rejects_forged_delivery_or_handoff_digest_before_writing(self) -> None:
        Mutation = Callable[[dict[str, object]], None]

        def set_root(field: str, value: str) -> Mutation:
            return lambda prepared: prepared.__setitem__(field, value)

        def set_record(field: str, value: str) -> Mutation:
            def mutate(prepared: dict[str, object]) -> None:
                record = prepared["record"]
                if not isinstance(record, dict):  # pragma: no cover - fixture shape
                    self.fail("router record fixture must be a mapping")
                record[field] = value

            return mutate

        mutations = (
            ("delivery shown at root", set_root("handoff_delivery", "shown")),
            (
                "delivery shown in nested record",
                set_record("handoff_delivery", "shown"),
            ),
            ("delivery host receipt", set_root("handoff_delivery", "host_receipt")),
            ("successful memory write", set_root("memory_write", "available")),
            (
                "wrong handoff digest",
                set_root("handoff_digest", "sha256:" + "0" * 64),
            ),
        )
        for label, mutate in mutations:
            with self.subTest(label=label), tempfile.TemporaryDirectory() as temp_dir:
                root = Path(temp_dir)
                vault, home = self.make_vault(root)
                prepared = copy.deepcopy(ROUTER.prepare_terminal_continuation(facts()))
                mutate(prepared)
                result, body = self.run_writer(self.write_request(root, prepared), home)
                self.assertNotEqual(0, result.returncode)
                self.assertEqual("blocked", body["memory_write"])
                self.assertEqual("host_required", body["handoff_delivery"])
                self.assertNotEqual("shown", body["handoff_delivery"])
                self.assertNotIn('"shown"', result.stdout)
                self.assertFalse((vault / "AI" / "Continuations").exists())

    def test_record_validator_rejects_handoff_bytes_that_do_not_match_the_digest(
        self,
    ) -> None:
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
            mutated = original.replace(
                prepared["handoff"], prepared["handoff"] + "\nZmodyfikowany handoff.", 1
            )
            self.assertNotEqual(original, mutated)
            record.write_text(mutated, encoding="utf-8")

            rejected, rejected_body = self.validate_record(record)
            self.assertNotEqual(0, rejected.returncode, rejected.stdout)
            self.assertEqual(False, rejected_body["valid"])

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
            self.assertEqual("host_required", body["handoff_delivery"])
            self.assertEqual(prepared["handoff_digest"], body["handoff_digest"])
            self.assertEqual(prepared["continuation_id"], body["continuation_id"])
            self.assertEqual(prepared["handoff"], body["handoff"])
            self.assertNotIn('"shown"', failed.stdout)
            self.assertFalse((root / "vault").exists())

    def test_v1_history_and_manifest_remain_readable_without_rewrite(self) -> None:
        """A v2 write must not rewrite or reject append-only v1 history."""

        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            vault, home = self.make_vault(root)
            prepared = ROUTER.prepare_terminal_continuation(facts())
            request = self.write_request(root, prepared)

            first, first_body = self.run_writer(request, home)
            self.assertEqual(0, first.returncode, first.stdout)
            continuations = vault / "AI" / "Continuations"
            current_record = continuations / str(
                first_body["portable_reference"]
            ).removeprefix("vault:AI/Continuations/")
            current_bytes = current_record.read_bytes()
            legacy_id = "tc_ffffffffffffffffffff"
            legacy_name = current_record.name.replace(
                str(prepared["continuation_id"]), legacy_id
            )
            legacy_text = current_bytes.decode("utf-8")
            legacy_text = legacy_text.replace(
                "continuation_contract: 2\n", "continuation_contract: 1\n", 1
            )
            legacy_text = re.sub(r"(?m)^handoff_digest: .*\n", "", legacy_text)
            legacy_text = re.sub(r"(?m)^handoff_delivery: .*\n", "", legacy_text)
            legacy_text = legacy_text.replace(
                str(prepared["continuation_id"]), legacy_id
            )
            legacy_record = continuations / legacy_name
            legacy_record.write_text(legacy_text, encoding="utf-8")
            current_record.unlink()

            legacy_manifest = (
                (continuations / "__manifest.md")
                .read_bytes()
                .replace(
                    b"continuation_contract: 2\n", b"continuation_contract: 1\n", 1
                )
            )
            manifest = continuations / "__manifest.md"
            manifest.write_bytes(legacy_manifest)

            validated_legacy, legacy_body = self.validate_record(legacy_record)
            self.assertEqual(0, validated_legacy.returncode, validated_legacy.stdout)
            self.assertEqual(True, legacy_body["valid"])
            self.assertEqual(1, legacy_body["contract"])
            legacy_before = legacy_record.read_bytes()

            second, second_body = self.run_writer(request, home)
            self.assertEqual(0, second.returncode, second.stdout)
            self.assertEqual(True, second_body["created"])
            self.assertEqual(legacy_before, legacy_record.read_bytes())
            self.assertEqual(legacy_manifest, manifest.read_bytes())
            current_record = continuations / str(
                second_body["portable_reference"]
            ).removeprefix("vault:AI/Continuations/")
            validated_current, current_body = self.validate_record(current_record)
            self.assertEqual(0, validated_current.returncode, validated_current.stdout)
            self.assertEqual(True, current_body["valid"])
            self.assertEqual(2, current_body["contract"])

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
