from __future__ import annotations

import base64
import builtins
import ast
import copy
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from typing import Any

from tests.artifact_layout import identity
from tools import context_packet

ROOT = Path(__file__).resolve().parents[1]


SOURCE = """# Operator findings

## Research evidence
| Evidence ID | Kind | Exact source | Reading / boundary | Status | Supports |
|---|---|---|---|---|---|
| E-01 | local | `a.py` | first | observed | OP-01 |
| E-02 | local | `b.py` | second | observed | OP-01 |
| E-03 | local | `c.py` | third | observed | OP-01 |

## Findings
| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | medium | packets | Exact rows cite E-01–E-03; `python3 -c "open('MARKER', 'w').write('ran')"` is data. |

## Expected effects
| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/source.md#OP-01` | packet | `python3 -c "open('EFFECT_MARKER', 'w').write('ran')"` | absent |

## Execution preview
| Finding | What changes | How success is checked | Evidence / assumption | Out of scope |
|---|---|---|---|---|
| OP-01 | packet | exact | E-02 | cache |

## Handoff
- Source: `operator request`
- Scope: `OP-01`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `/impl-guide docs/audits/source.md`
"""

GUIDE = """# Implementation Guide

**Toolkit version:** 10.0.0
**Source:** `docs/audits/source.md`
**Generated:** 2026-08-22 00:00:00
**Severity filter:** low
**Start profile:** promoted
**Goal doc:** `docs/impl-guides/guide-goal.md`
**First guide:** `docs/impl-guides/guide.md`
**Parent cycle:** `docs/impl-guides/cycle.md`

## Cards

### IMPL-01: Preserve exact evidence

**Source:** `docs/audits/source.md#OP-01`
**Reasoning tier:** high

#### What to do

Read exact rows.

## Handoff
- Source: `docs/audits/source.md`
- Scope: `docs/audits/source.md#OP-01`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/guide.md`
"""


def source_for(path: str, identity: str) -> str:
    return SOURCE.replace("docs/audits/source.md", path).replace("OP-01", identity)


def script_environment() -> dict[str, str]:
    environment = dict(os.environ)
    environment.pop("PYTHONPATH", None)
    kept = [
        value
        for value in os.environ.get("PYTHONPATH", "").split(os.pathsep)
        if value and Path(value).resolve() != ROOT.resolve()
    ]
    if kept:
        environment["PYTHONPATH"] = os.pathsep.join(kept)
    return environment


class LosslessContextPacketTests(unittest.TestCase):
    def setUp(self) -> None:
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name)
        self.git("init", "-q")
        self.git("config", "user.email", "packet@example.com")
        self.git("config", "user.name", "Packet Test")
        self.write("docs/audits/source.md", SOURCE)
        self.write("docs/impl-guides/guide.md", GUIDE)
        self.git("add", "--", "docs/audits/source.md", "docs/impl-guides/guide.md")
        self.git("commit", "-qm", "fixture")
        self.commit = self.git("rev-parse", "HEAD").stdout.strip()
        self.request = "docs/impl-guides/guide.md#IMPL-01"

    def tearDown(self) -> None:
        self.directory.cleanup()

    def git(self, *argv: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["git", *argv],
            cwd=self.root,
            check=True,
            capture_output=True,
            text=True,
        )

    def write(self, relative: str, value: str) -> None:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(value, encoding="utf-8")

    def packet(self) -> dict[str, Any]:
        packet = context_packet.build_packet(self.root, self.commit, [self.request])
        self.assertEqual(packet["decision"], "packet")
        return packet

    def protected_request(self) -> dict[str, Any]:
        return {
            "schema": context_packet.PROTECTED_REQUEST_SCHEMA,
            "root": str(self.root.resolve()),
            "toolkit_root": str(Path(__file__).resolve().parents[1]),
            "expected_base": self.commit,
            "source_paths": [
                "docs/impl-guides/guide.md",
                "docs/audits/source.md",
            ],
            "envelope": {
                "task_class": "verification",
                "execution_owner": "verifier:fixture",
            },
            "instruction": "Verify the admitted implementation.",
        }

    def on_demand_request(self) -> dict[str, Any]:
        return {
            **self.protected_request(),
            "schema": context_packet.PROTECTED_ON_DEMAND_REQUEST_SCHEMA,
        }

    def assert_original_read(self, plaintext: bytes, reading: dict[str, Any]) -> None:
        total = 0
        for row in reading["ranges"]:
            blob = (self.root / row["path"]).read_bytes()
            content = blob[row["start_byte"] : row["end_byte"]]
            self.assertEqual(hashlib.sha256(content).hexdigest(), row["sha256"])
            self.assertIn(content, plaintext)
            total += len(content)
        self.assertEqual(reading["content_bytes"], total)

    def test_exact_committed_bytes_digests_coverage_and_package_tuple(self) -> None:
        packet = self.packet()
        artifacts = {item["path"]: item for item in packet["artifacts"]}
        self.assertEqual(
            list(artifacts),
            ["docs/impl-guides/guide.md", "docs/audits/source.md"],
        )
        for path, artifact in artifacts.items():
            blob = subprocess.run(
                ["git", "cat-file", "-p", f"{self.commit}:{path}"],
                cwd=self.root,
                check=True,
                capture_output=True,
            ).stdout
            self.assertEqual(artifact["whole_sha256"], hashlib.sha256(blob).hexdigest())
            self.assertEqual(artifact["byte_count"], len(blob))

        anchors = packet["anchors"]
        kinds = {anchor["kind"] for anchor in anchors}
        self.assertTrue(
            {
                "card-section",
                "finding-row",
                "expected-effect-row",
                "execution-preview-row",
                "evidence-row",
                "handoff",
                "package-field",
            }.issubset(kinds)
        )
        evidence = {
            anchor["key"] for anchor in anchors if anchor["kind"] == "evidence-row"
        }
        self.assertEqual(
            evidence,
            {
                f"evidence:docs/audits/source.md#E-{number:02d}"
                for number in range(1, 4)
            },
            "inclusive evidence ranges must not silently omit their middle row",
        )
        for anchor in anchors:
            raw = base64.b64decode(anchor["bytes_b64"])
            self.assertEqual(anchor["sha256"], hashlib.sha256(raw).hexdigest())

        coverage = packet["coverage"]
        self.assertTrue(coverage["exact_once"])
        self.assertEqual(coverage["requested"][0]["occurrences"], 1)
        guide_artifact = artifacts["docs/impl-guides/guide.md"]
        self.assertEqual(
            guide_artifact["package_tuple"],
            {
                "Goal doc": "`docs/impl-guides/guide-goal.md`",
                "First guide": "`docs/impl-guides/guide.md`",
                "Parent cycle": "`docs/impl-guides/cycle.md`",
                "Start profile": "promoted",
                "Severity filter": "low",
            },
        )

    def test_builder_reads_the_committed_blob_not_a_changed_worktree_file(self) -> None:
        committed = SOURCE.encode()
        self.write("docs/audits/source.md", "uncommitted replacement")
        packet = self.packet()
        source = next(
            item
            for item in packet["artifacts"]
            if item["path"] == "docs/audits/source.md"
        )
        self.assertEqual(source["whole_sha256"], hashlib.sha256(committed).hexdigest())

    def test_committed_blob_reads_ignore_local_git_replacement_refs(self) -> None:
        original = SOURCE.encode()
        self.write("docs/audits/source.md", SOURCE.replace("first", "replacement"))
        self.git("add", "docs/audits/source.md")
        self.git("commit", "-qm", "replacement commit")
        replacement = self.git("rev-parse", "HEAD").stdout.strip()
        self.git("checkout", "--detach", "-q", self.commit)
        self.git("replace", self.commit, replacement)
        replaced = subprocess.run(
            ["git", "cat-file", "-p", f"{self.commit}:docs/audits/source.md"],
            cwd=self.root,
            check=True,
            capture_output=True,
        ).stdout
        self.assertNotEqual(
            replaced, original, "the fixture did not activate replace refs"
        )

        packet = self.packet()
        source = next(
            item
            for item in packet["artifacts"]
            if item["path"] == "docs/audits/source.md"
        )
        self.assertEqual(source["whole_sha256"], hashlib.sha256(original).hexdigest())

    def test_changed_digest_selects_every_recursive_original_for_full_read(
        self,
    ) -> None:
        packet = self.packet()
        changed = copy.deepcopy(packet)
        changed["anchors"][0]["sha256"] = "0" * 64
        decision = context_packet.verify_packet(
            self.root, self.commit, [self.request], changed
        )
        self.assertEqual(decision["decision"], "full-read")
        self.assertEqual(
            decision["full_read_paths"],
            ["docs/impl-guides/guide.md", "docs/audits/source.md"],
        )

    def test_verifier_binds_the_packet_to_caller_supplied_request_order(self) -> None:
        wrong = context_packet.build_packet(
            self.root, self.commit, ["docs/audits/source.md#OP-01"]
        )
        decision = context_packet.verify_packet(
            self.root, self.commit, [self.request], wrong
        )
        self.assertEqual(decision["decision"], "full-read")
        self.assertIn("caller-supplied", decision["reasons"][0])
        self.assertEqual(
            decision["full_read_paths"],
            ["docs/impl-guides/guide.md", "docs/audits/source.md"],
        )

    def test_rejected_packet_cannot_inject_an_extra_fallback_path(self) -> None:
        packet = self.packet()
        changed = copy.deepcopy(packet)
        changed["full_read_paths"].append("docs/audits/injected.md")
        decision = context_packet.verify_packet(
            self.root, self.commit, [self.request], changed
        )
        self.assertEqual(decision["decision"], "full-read")
        self.assertEqual(
            decision["full_read_paths"],
            ["docs/impl-guides/guide.md", "docs/audits/source.md"],
        )

    def test_hostile_packet_shapes_refuse_to_trusted_full_reads(self) -> None:
        packet = self.packet()
        mutations = (
            ("artifact path", lambda item: item["artifacts"][0].update(path=[])),
            (
                "anchor artifact path",
                lambda item: item["anchors"][0].update(artifact_path=[]),
            ),
        )
        for label, mutate in mutations:
            with self.subTest(label=label):
                changed = copy.deepcopy(packet)
                mutate(changed)
                decision = context_packet.verify_packet(
                    self.root, self.commit, [self.request], changed
                )
                self.assertEqual(decision["decision"], "full-read")
                self.assertEqual(
                    decision["full_read_paths"],
                    ["docs/impl-guides/guide.md", "docs/audits/source.md"],
                )

    def test_cross_file_anchor_refuses_before_packet_use(self) -> None:
        packet = self.packet()
        changed = copy.deepcopy(packet)
        primary = next(
            anchor
            for anchor in changed["anchors"]
            if anchor["key"] == f"primary:{self.request}"
        )
        primary["artifact_path"] = "docs/audits/source.md"
        decision = context_packet.verify_packet(
            self.root, self.commit, [self.request], changed
        )
        self.assertEqual(decision["decision"], "full-read")
        self.assertIn("cross-file", decision["reasons"][0])

    def test_duplicate_requested_identity_refuses(self) -> None:
        decision = context_packet.build_or_refuse(
            self.root, self.commit, [self.request, self.request]
        )
        self.assertEqual(decision["decision"], "full-read")
        self.assertIn("duplicate requested identity", decision["reasons"][0])

    def test_omitted_cited_effect_row_refuses_even_with_valid_other_digests(
        self,
    ) -> None:
        packet = self.packet()
        changed = copy.deepcopy(packet)
        changed["anchors"] = [
            anchor
            for anchor in changed["anchors"]
            if anchor["kind"] != "expected-effect-row"
        ]
        decision = context_packet.verify_packet(
            self.root, self.commit, [self.request], changed
        )
        self.assertEqual(decision["decision"], "full-read")
        self.assertIn("coverage", decision["reasons"][0])

    def test_markdown_commands_remain_inert_data(self) -> None:
        packet = self.packet()
        self.assertFalse((self.root / "MARKER").exists())
        self.assertFalse((self.root / "EFFECT_MARKER").exists())
        self.assertEqual(
            context_packet.verify_packet(
                self.root, self.commit, [self.request], packet
            )["decision"],
            "packet",
        )
        self.assertFalse((self.root / "MARKER").exists())
        self.assertFalse((self.root / "EFFECT_MARKER").exists())

    def test_checkout_head_must_equal_the_expected_base(self) -> None:
        packet = self.packet()
        self.write("README.md", "next\n")
        self.git("add", "README.md")
        self.git("commit", "-qm", "next")
        decision = context_packet.verify_packet(
            self.root, self.commit, [self.request], packet
        )
        self.assertEqual(decision["decision"], "blocked")
        self.assertIn("HEAD", decision["reasons"][0])

    def test_empty_or_unrecoverable_request_set_blocks(self) -> None:
        empty = context_packet.build_or_refuse(self.root, self.commit, [])
        unsafe = context_packet.build_or_refuse(
            self.root, self.commit, ["../outside.md#OP-01"]
        )
        noncanonical = context_packet.build_or_refuse(
            self.root, self.commit, ["docs//audits/source.md#OP-01"]
        )
        control = context_packet.build_or_refuse(
            self.root, self.commit, ["docs/audits/source\n.md#OP-01"]
        )
        self.assertEqual(empty["decision"], "blocked")
        self.assertEqual(empty["full_read_paths"], [])
        for decision in (unsafe, noncanonical, control):
            self.assertEqual(decision["decision"], "blocked")
            self.assertEqual(decision["full_read_paths"], [])

    def test_unpinned_or_wrong_repository_base_blocks(self) -> None:
        invalid_sha = context_packet.build_or_refuse(
            self.root, "abc123", [self.request]
        )
        missing_commit = context_packet.build_or_refuse(
            self.root, "f" * 40, [self.request]
        )
        subdirectory = context_packet.build_or_refuse(
            self.root / "docs", self.commit, [self.request]
        )
        with tempfile.TemporaryDirectory() as unrelated:
            not_repository = context_packet.build_or_refuse(
                Path(unrelated), self.commit, [self.request]
            )
        for decision in (invalid_sha, missing_commit, subdirectory, not_repository):
            self.assertEqual(decision["decision"], "blocked")

    def test_repository_and_commit_validate_in_one_positional_rev_parse(self) -> None:
        """One `rev-parse` answers all three questions, and order is the contract.

        `git rev-parse` reports one line per argument in argv order, so
        `--show-toplevel` has to stay first for the unpacking to hold.  A reply that
        is not three lines refuses rather than raising an unpacking error.
        """

        calls: list[tuple[str, ...]] = []
        real_git = context_packet._git

        def recording_git(root: Path, *argv: str) -> bytes:
            calls.append(argv)
            return real_git(root, *argv)

        with patch.object(context_packet, "_git", recording_git):
            context_packet._validate_repository_and_commit(self.root, self.commit)
        self.assertEqual(
            calls,
            [("rev-parse", "--show-toplevel", f"{self.commit}^{{commit}}", "HEAD")],
        )

        with (
            patch.object(context_packet, "_git", lambda *_args: b"only\ntwo\n"),
            self.assertRaises(context_packet.PacketRefused) as refusal,
        ):
            context_packet._validate_repository_and_commit(self.root, self.commit)
        self.assertIn("did not report three revisions: 2", str(refusal.exception))

    def test_unsupported_identity_retains_its_safe_original_path(self) -> None:
        decision = context_packet.build_or_refuse(
            self.root, self.commit, ["docs/audits/source.md#BAD-01"]
        )
        self.assertEqual(decision["decision"], "full-read")
        self.assertEqual(decision["full_read_paths"], ["docs/audits/source.md"])

    def test_missing_exact_source_blocks_and_names_every_attempted_original(
        self,
    ) -> None:
        guide = GUIDE.replace(
            "**Source:** `docs/audits/source.md#OP-01`",
            "**Source:** `docs/audits/missing.md#OP-01`",
        )
        self.write("docs/impl-guides/guide.md", guide)
        self.git("add", "docs/impl-guides/guide.md")
        self.git("commit", "-qm", "missing source")
        commit = self.git("rev-parse", "HEAD").stdout.strip()
        decision = context_packet.build_or_refuse(self.root, commit, [self.request])
        self.assertEqual(decision["decision"], "blocked")
        self.assertEqual(
            decision["full_read_paths"],
            [
                "docs/impl-guides/guide.md",
                identity("docs/audits/missing.md"),
            ],
        )

    def test_unresolved_markdown_link_blocks_instead_of_becoming_instructions(
        self,
    ) -> None:
        source = SOURCE.replace(
            "Exact rows cite E-01–E-03;",
            "Exact rows cite E-01–E-03 and [missing](docs/audits/missing.md);",
        )
        self.write("docs/audits/source.md", source)
        self.git("add", "docs/audits/source.md")
        self.git("commit", "-qm", "unresolved link")
        commit = self.git("rev-parse", "HEAD").stdout.strip()
        decision = context_packet.build_or_refuse(self.root, commit, [self.request])
        self.assertEqual(decision["decision"], "blocked")
        self.assertIn("docs/audits/missing.md", decision["full_read_paths"])

    def test_mixed_valid_and_invalid_links_keep_every_discovered_original(
        self,
    ) -> None:
        source = SOURCE.replace(
            "Exact rows cite E-01–E-03;",
            "Exact rows cite E-01–E-03, `docs/audits/source-two.md#OP-02`, "
            "and [unsupported](docs/audits/source-three.md);",
        )
        self.write("docs/audits/source.md", source)
        self.write(
            "docs/audits/source-two.md",
            source_for("docs/audits/source-two.md", "OP-02"),
        )
        self.write("docs/audits/source-three.md", SOURCE)
        self.git(
            "add",
            "docs/audits/source.md",
            "docs/audits/source-two.md",
            "docs/audits/source-three.md",
        )
        self.git("commit", "-qm", "mixed exact and unsupported links")
        commit = self.git("rev-parse", "HEAD").stdout.strip()
        decision = context_packet.build_or_refuse(self.root, commit, [self.request])
        self.assertEqual(decision["decision"], "full-read")
        self.assertEqual(
            decision["full_read_paths"],
            [
                "docs/impl-guides/guide.md",
                "docs/audits/source.md",
                "docs/audits/source-two.md",
                "docs/audits/source-three.md",
            ],
        )

    def test_reference_style_links_refuse_as_unsupported_structure(self) -> None:
        source = SOURCE.replace(
            "Exact rows cite E-01–E-03;",
            "Exact rows cite E-01–E-03 and [dependency][dep];",
        ).replace(
            "## Expected effects",
            "[dep]: docs/audits/missing.md#OP-02\n\n## Expected effects",
        )
        self.write("docs/audits/source.md", source)
        self.git("add", "docs/audits/source.md")
        self.git("commit", "-qm", "reference link")
        commit = self.git("rev-parse", "HEAD").stdout.strip()
        decision = context_packet.build_or_refuse(self.root, commit, [self.request])
        self.assertEqual(decision["decision"], "blocked")
        self.assertIn("reference-style", decision["reasons"][0])
        self.assertIn("docs/audits/missing.md", decision["full_read_paths"])

    def test_shortcut_reference_links_refuse_with_their_definition_target(
        self,
    ) -> None:
        source = SOURCE.replace(
            "Exact rows cite E-01–E-03;",
            "Exact rows cite E-01–E-03 and [dependency];",
        ).replace(
            "## Expected effects",
            "[dependency]: docs/audits/missing.md#OP-02\n\n## Expected effects",
        )
        self.write("docs/audits/source.md", source)
        self.git("add", "docs/audits/source.md")
        self.git("commit", "-qm", "shortcut reference link")
        commit = self.git("rev-parse", "HEAD").stdout.strip()
        decision = context_packet.build_or_refuse(self.root, commit, [self.request])
        self.assertEqual(decision["decision"], "blocked")
        self.assertIn("shortcut-reference", decision["reasons"][0])
        self.assertIn("docs/audits/missing.md", decision["full_read_paths"])

    def test_directly_cited_evidence_rows_are_scanned_for_links(self) -> None:
        source = SOURCE.replace(
            "| E-02 | local | `b.py` | second | observed | OP-01 |",
            "| E-02 | local | `b.py` | [missing](docs/audits/missing.md#OP-02) "
            "| observed | OP-01 |",
        )
        self.write("docs/audits/source.md", source)
        self.git("add", "docs/audits/source.md")
        self.git("commit", "-qm", "evidence link")
        commit = self.git("rev-parse", "HEAD").stdout.strip()
        decision = context_packet.build_or_refuse(self.root, commit, [self.request])
        self.assertEqual(decision["decision"], "blocked")
        self.assertIn("docs/audits/missing.md", decision["full_read_paths"])

    def test_inert_commonmark_blocks_cannot_supply_a_finding_row(self) -> None:
        finding = next(
            line for line in SOURCE.splitlines() if line.startswith("| OP-01")
        )
        variants = {
            "indented-code": f"    {finding}",
            "html-comment": f"<!--\n{finding}\n-->",
            "pre": f"<pre>\n{finding}\n</pre>",
            "script": f"<script>\n{finding}\n</script>",
            "style": f"<style>\n{finding}\n</style>",
            "textarea": f"<textarea>\n{finding}\n</textarea>",
        }
        for label, replacement in variants.items():
            with self.subTest(label=label):
                self.write(
                    "docs/audits/source.md", SOURCE.replace(finding, replacement)
                )
                self.git("add", "docs/audits/source.md")
                self.git("commit", "-qm", f"inert {label}")
                commit = self.git("rev-parse", "HEAD").stdout.strip()
                decision = context_packet.build_or_refuse(
                    self.root, commit, [self.request]
                )
                self.assertEqual(decision["decision"], "full-read")

    def test_only_a_real_html_comment_is_refused_as_packet_structure(self) -> None:
        def refused(body: str) -> bool:
            try:
                context_packet._document(
                    "docs/audits/a.md", f"# G\n\n{body}\n".encode()
                )
            except context_packet.PacketRefused as error:
                self.assertEqual(
                    "HTML comments are unsupported packet structure: docs/audits/a.md",
                    str(error),
                )
                return True
            return False

        cases = {
            "arrow in a code span": ("Run `grep -- '--> x'`.", False),
            "arrow in a table code span": ("| A |\n|---|\n| `^ +--> (.+)` |", False),
            "arrow in prose": ("a --> b", False),
            "opener in a code span": ("Read `<!--` literally.", False),
            "comment in a fence": ("```html\n<!-- shown -->\n```", False),
            "block comment": ("<!--\nhidden\n-->", True),
            "inline comment": ("text <!-- hidden --> text", True),
            "comment in a table cell": ("| A |\n|---|\n| <!-- OP-01 --> |", True),
            "comment beside a code span": ("`-->` <!-- hidden -->", True),
            "comment in a list item": ("- item <!-- hidden -->", True),
        }
        self.assertEqual(
            {name: expected for name, (_body, expected) in cases.items()},
            {name: refused(body) for name, (body, _expected) in cases.items()},
        )

    def test_fenced_finding_and_handoff_rows_cannot_supply_structure(self) -> None:
        finding = next(
            line for line in SOURCE.splitlines() if line.startswith("| OP-01")
        )
        source = SOURCE.replace(finding, f"```text\n{finding}\n```")
        self.write("docs/audits/source.md", source)
        self.git("add", "docs/audits/source.md")
        self.git("commit", "-qm", "fenced finding")
        commit = self.git("rev-parse", "HEAD").stdout.strip()
        decision = context_packet.build_or_refuse(self.root, commit, [self.request])
        self.assertEqual(decision["decision"], "full-read")
        self.assertIn("found 0", decision["reasons"][0])

        source = SOURCE.replace(
            "- Source: `operator request`\n- Scope: `OP-01`\n- State: `reviewed`\n"
            "- Evidence: `uncommitted`\n- Next: `/impl-guide docs/audits/source.md`",
            "```text\n- Source: `operator request`\n- Scope: `OP-01`\n"
            "- State: `reviewed`\n- Evidence: `uncommitted`\n"
            "- Next: `/impl-guide docs/audits/source.md`\n```",
        )
        self.write("docs/audits/source.md", source)
        self.git("add", "docs/audits/source.md")
        self.git("commit", "-qm", "fenced handoff")
        commit = self.git("rev-parse", "HEAD").stdout.strip()
        decision = context_packet.build_or_refuse(self.root, commit, [self.request])
        self.assertEqual(decision["decision"], "full-read")
        self.assertIn("Handoff", decision["reasons"][0])

    def test_fenced_card_source_and_nonclosing_fence_text_are_inert(self) -> None:
        guide = GUIDE.replace(
            "**Source:** `docs/audits/source.md#OP-01`",
            "```text\n**Source:** `docs/audits/source.md#OP-01`\n```",
        )
        self.write("docs/impl-guides/guide.md", guide)
        self.git("add", "docs/impl-guides/guide.md")
        self.git("commit", "-qm", "fenced source")
        commit = self.git("rev-parse", "HEAD").stdout.strip()
        decision = context_packet.build_or_refuse(self.root, commit, [self.request])
        self.assertEqual(decision["decision"], "full-read")
        self.assertIn("Source field", decision["reasons"][0])

        finding = next(
            line for line in SOURCE.splitlines() if line.startswith("| OP-01")
        )
        source = SOURCE.replace(
            finding,
            f"```text\n{finding}\n```not-a-close\n{finding}\n```",
        )
        self.write("docs/audits/source.md", source)
        self.write("docs/impl-guides/guide.md", GUIDE)
        self.git("add", "docs/audits/source.md", "docs/impl-guides/guide.md")
        self.git("commit", "-qm", "nonclosing fence text")
        commit = self.git("rev-parse", "HEAD").stdout.strip()
        decision = context_packet.build_or_refuse(self.root, commit, [self.request])
        self.assertEqual(decision["decision"], "full-read")
        self.assertIn("found 0", decision["reasons"][0])

    def test_requested_implementation_card_requires_the_package_tuple(self) -> None:
        guide = "\n".join(
            line
            for line in GUIDE.splitlines()
            if not line.startswith(
                (
                    "**Severity filter:**",
                    "**Start profile:**",
                    "**Goal doc:**",
                    "**First guide:**",
                    "**Parent cycle:**",
                )
            )
        )
        self.write("docs/impl-guides/guide.md", guide)
        self.git("add", "docs/impl-guides/guide.md")
        self.git("commit", "-qm", "legacy guide tuple")
        commit = self.git("rev-parse", "HEAD").stdout.strip()
        decision = context_packet.build_or_refuse(self.root, commit, [self.request])
        self.assertEqual(decision["decision"], "full-read")
        self.assertIn("package tuple", decision["reasons"][0])

    def test_body_only_fields_cannot_supply_the_guide_package_tuple(self) -> None:
        fields = "\n".join(
            line
            for line in GUIDE.splitlines()
            if line.startswith(
                (
                    "**Severity filter:**",
                    "**Start profile:**",
                    "**Goal doc:**",
                    "**First guide:**",
                    "**Parent cycle:**",
                )
            )
        )
        guide = (
            "\n".join(
                line for line in GUIDE.splitlines() if line not in fields.splitlines()
            )
            .replace("## Cards\n\n", "")
            .replace("Read exact rows.", f"Read exact rows.\n\n{fields}")
        )
        self.write("docs/impl-guides/guide.md", guide)
        self.git("add", "docs/impl-guides/guide.md")
        self.git("commit", "-qm", "body tuple")
        commit = self.git("rev-parse", "HEAD").stdout.strip()
        decision = context_packet.build_or_refuse(self.root, commit, [self.request])
        self.assertEqual(decision["decision"], "full-read")
        self.assertIn("package tuple", decision["reasons"][0])

    def test_legacy_finding_heading_and_wrapped_identity_refuse(self) -> None:
        variants = {
            "missing-heading-separator": SOURCE.replace(
                "## Findings\n", "## Findings#\n"
            ),
            "unsupported-heading-suffix": SOURCE.replace(
                "## Findings\n", "## Findings appendix\n"
            ),
            "wrapped-identity": SOURCE.replace("| OP-01 |", "| `OP-01` |"),
        }
        for label, source in variants.items():
            with self.subTest(label=label):
                self.write("docs/audits/source.md", source)
                self.git("add", "docs/audits/source.md")
                self.git("commit", "-qm", f"legacy {label}")
                commit = self.git("rev-parse", "HEAD").stdout.strip()
                decision = context_packet.build_or_refuse(
                    self.root, commit, [self.request]
                )
                self.assertEqual(decision["decision"], "full-read")

    def test_recursive_parse_refusal_keeps_every_discovered_original(self) -> None:
        source = SOURCE.replace("## Findings\n", "## Unsupported observations\n")
        self.write("docs/audits/source.md", source)
        self.git("add", "docs/audits/source.md")
        self.git("commit", "-qm", "unsupported source")
        commit = self.git("rev-parse", "HEAD").stdout.strip()
        decision = context_packet.build_or_refuse(self.root, commit, [self.request])
        self.assertEqual(decision["decision"], "full-read")
        self.assertEqual(
            decision["full_read_paths"],
            ["docs/impl-guides/guide.md", "docs/audits/source.md"],
        )

    def test_mixed_valid_and_invalid_card_sources_refuse_without_dropping_valid_path(
        self,
    ) -> None:
        guide = GUIDE.replace(
            "**Source:** `docs/audits/source.md#OP-01`",
            "**Source:** `docs/audits/source-two.md#BAD-01`, "
            "`docs/audits/source.md#OP-01`",
        )
        self.write("docs/impl-guides/guide.md", guide)
        self.write("docs/audits/source-two.md", SOURCE)
        self.git("add", "docs/impl-guides/guide.md", "docs/audits/source-two.md")
        self.git("commit", "-qm", "mixed source")
        commit = self.git("rev-parse", "HEAD").stdout.strip()
        decision = context_packet.build_or_refuse(self.root, commit, [self.request])
        self.assertEqual(decision["decision"], "full-read")
        self.assertEqual(
            decision["full_read_paths"],
            [
                "docs/impl-guides/guide.md",
                "docs/audits/source-two.md",
                "docs/audits/source.md",
            ],
        )

    def test_reference_refusal_keeps_a_later_valid_exact_link(self) -> None:
        source = SOURCE.replace(
            "Exact rows cite E-01–E-03;",
            "Exact rows cite E-01–E-03, [unsupported][dep], then "
            "`docs/audits/source-two.md#OP-02`;",
        ).replace(
            "## Expected effects",
            "[dep]: docs/audits/source-three.md#OP-03\n\n## Expected effects",
        )
        self.write("docs/audits/source.md", source)
        self.write(
            "docs/audits/source-two.md",
            source_for("docs/audits/source-two.md", "OP-02"),
        )
        self.write(
            "docs/audits/source-three.md",
            source_for("docs/audits/source-three.md", "OP-03"),
        )
        self.git(
            "add",
            "docs/audits/source.md",
            "docs/audits/source-two.md",
            "docs/audits/source-three.md",
        )
        self.git("commit", "-qm", "reference before valid link")
        commit = self.git("rev-parse", "HEAD").stdout.strip()
        decision = context_packet.build_or_refuse(self.root, commit, [self.request])
        self.assertEqual(decision["decision"], "full-read")
        self.assertEqual(
            decision["full_read_paths"],
            [
                "docs/impl-guides/guide.md",
                "docs/audits/source.md",
                "docs/audits/source-two.md",
                "docs/audits/source-three.md",
            ],
        )

    def test_scope_membership_is_an_exact_identity_not_a_substring(self) -> None:
        source = SOURCE.replace("- Scope: `OP-01`", "- Scope: `OP-010`")
        self.write("docs/audits/source.md", source)
        self.git("add", "docs/audits/source.md")
        self.git("commit", "-qm", "wrong scope")
        commit = self.git("rev-parse", "HEAD").stdout.strip()
        decision = context_packet.build_or_refuse(self.root, commit, [self.request])
        self.assertEqual(decision["decision"], "full-read")
        self.assertIn("Scope omits", decision["reasons"][0])

    def test_same_line_abbreviated_ref_uses_the_prior_exact_path_only(self) -> None:
        source = SOURCE.replace(
            "Exact rows cite E-01–E-03;",
            "Exact rows cite E-01–E-03; `docs/audits/source-two.md#OP-02`, `#OP-02`;",
        )
        self.write("docs/audits/source.md", source)
        self.write(
            "docs/audits/source-two.md",
            source_for("docs/audits/source-two.md", "OP-02"),
        )
        self.git("add", "docs/audits/source.md", "docs/audits/source-two.md")
        self.git("commit", "-qm", "same-line abbreviated ref")
        commit = self.git("rev-parse", "HEAD").stdout.strip()
        packet = context_packet.build_or_refuse(self.root, commit, [self.request])
        self.assertEqual(packet["decision"], "packet")
        self.assertIn(
            "docs/audits/source-two.md#OP-02",
            {selection["ref"] for selection in packet["coverage"]["included"]},
        )

        orphaned = source.replace(
            "`docs/audits/source-two.md#OP-02`, `#OP-02`;",
            "`#OP-02`; `docs/audits/source-two.md#OP-02`;",
        )
        self.write("docs/audits/source.md", orphaned)
        self.git("add", "docs/audits/source.md")
        self.git("commit", "-qm", "orphan abbreviated ref")
        commit = self.git("rev-parse", "HEAD").stdout.strip()
        decision = context_packet.build_or_refuse(self.root, commit, [self.request])
        self.assertEqual(decision["decision"], "full-read")
        self.assertIn("abbreviated cross-reference", decision["reasons"][0])
        self.assertIn("docs/audits/source-two.md", decision["full_read_paths"])

    def test_active_direct_package_packets_each_card_and_the_combined_set(
        self,
    ) -> None:
        # A multi-root guide: three cards over two committed source reports. Every
        # card packets on its own, and the combined request packets as one set in
        # the order it was asked for. The second root is minimal (no research
        # evidence, no execution preview), one card cites both roots, and every
        # card carries an undefined bracketed label in its prose.
        two = source_for("docs/audits/source-two.md", "OP-02")
        two = two[: two.index("## Research evidence")] + two[two.index("## Findings") :]
        two = two[: two.index("## Execution preview")] + two[two.index("## Handoff") :]
        two = two.replace("Exact rows cite E-01–E-03; ", "")
        # Two findings in that root, so one card cites the same path twice.
        two = "\n".join(
            line + "\n" + line.replace("OP-02", "OP-04")
            if line.startswith("|") and "OP-02" in line
            else line
            for line in two.split("\n")
        )
        two = two.replace("- Scope: `OP-02`", "- Scope: `OP-02, OP-04`")
        self.write("docs/audits/source-two.md", two)
        cards = "\n".join(
            f"### IMPL-{number:02d}: Preserve exact evidence {number}\n\n"
            f"**Source:** {sources}\n**Reasoning tier:** high\n\n"
            "#### What to do\n\nRead exact rows; [an undefined label] is prose.\n"
            for number, sources in (
                (1, "`docs/audits/source.md#OP-01`"),
                (
                    2,
                    "`docs/audits/source-two.md#OP-02`, `docs/audits/source-two.md#OP-04`",
                ),
                (3, "`docs/audits/source-two.md#OP-02`, `docs/audits/source.md#OP-01`"),
            )
        )
        guide = GUIDE.replace(
            GUIDE[GUIDE.index("### IMPL-01") : GUIDE.index("## Handoff")],
            cards + "\n",
        ).replace(
            "**Source:** `docs/audits/source.md`\n",
            "**Source:** `docs/audits/source.md`, `docs/audits/source-two.md`\n",
            1,
        )
        self.write("docs/impl-guides/guide.md", guide)
        self.git("add", "--", "docs")
        self.git("commit", "-qm", "multi-root guide")
        commit = self.git("rev-parse", "HEAD").stdout.strip()

        requests = [
            f"docs/impl-guides/guide.md#IMPL-{number:02d}" for number in (1, 2, 3)
        ]
        for request in requests:
            with self.subTest(request=request):
                decision = context_packet.build_or_refuse(self.root, commit, [request])
                self.assertEqual(
                    decision["decision"],
                    "packet",
                    decision.get("reasons"),
                )
        combined = context_packet.build_or_refuse(self.root, commit, requests)
        self.assertEqual(combined["decision"], "packet", combined.get("reasons"))
        self.assertEqual(combined["requests"], requests)

    def test_cli_uses_stdin_stdout_and_does_not_create_a_packet_file(self) -> None:
        packet = self.packet()
        stdout = io.StringIO()
        with (
            patch("sys.stdin", io.StringIO(json.dumps(packet))),
            patch("sys.stdout", stdout),
        ):
            status = context_packet.main(
                [
                    "verify",
                    "--root",
                    str(self.root),
                    "--commit",
                    self.commit,
                    "--request",
                    self.request,
                ]
            )
        self.assertEqual(status, 0)
        self.assertEqual(json.loads(stdout.getvalue())["decision"], "packet")
        self.assertEqual(
            [path.name for path in self.root.iterdir() if "packet" in path.name], []
        )

    def test_malformed_cli_packet_uses_trusted_requests_for_full_reads(self) -> None:
        stdout = io.StringIO()
        with patch("sys.stdin", io.StringIO("{")), patch("sys.stdout", stdout):
            status = context_packet.main(
                [
                    "verify",
                    "--root",
                    str(self.root),
                    "--commit",
                    self.commit,
                    "--request",
                    self.request,
                ]
            )
        self.assertEqual(status, 0)
        decision = json.loads(stdout.getvalue())
        self.assertEqual(decision["decision"], "full-read")
        self.assertEqual(
            decision["full_read_paths"],
            ["docs/impl-guides/guide.md", "docs/audits/source.md"],
        )

    def test_cli_exits_nonzero_only_when_the_safe_route_is_blocked(self) -> None:
        stdout = io.StringIO()
        with patch("sys.stdout", stdout):
            status = context_packet.main(
                [
                    "build",
                    "--root",
                    str(self.root),
                    "--commit",
                    "f" * 40,
                    "--request",
                    self.request,
                ]
            )
        self.assertEqual(status, 2)
        self.assertEqual(json.loads(stdout.getvalue())["decision"], "blocked")

    def test_protocol_prefix_is_independent_from_a_foreign_target_repository(
        self,
    ) -> None:
        toolkit_root = Path(__file__).resolve().parents[1]
        prefix = context_packet.stable_worker_prefix(toolkit_root)
        protocol = (toolkit_root / context_packet.PROTOCOL_PATH).read_bytes()
        self.assertIn(
            f"Worker protocol SHA256: sha256:{hashlib.sha256(protocol).hexdigest()}",
            prefix,
        )
        self.assertIn(context_packet.RECOVERY_CONTRACT, prefix)
        self.assertIn("otherwise STOP", context_packet.RECOVERY_CONTRACT)
        self.assertIn("Never run Git recovery", context_packet.RECOVERY_CONTRACT)
        self.assertIn("discard work", context_packet.RECOVERY_CONTRACT)
        for rejected in (
            "git merge --ff-only",
            "git reset --hard",
            "git checkout --detach",
        ):
            with self.subTest(rejected=rejected):
                self.assertNotIn(rejected, context_packet.RECOVERY_CONTRACT)
        self.assertNotIn(str(self.root), prefix)
        self.assertNotIn(self.commit, prefix)

    def test_protected_payload_binds_sources_without_copying_their_meaning(
        self,
    ) -> None:
        request = self.protected_request()
        payload, binding = context_packet.protected_payload(request)
        self.assertTrue(payload.startswith(context_packet.full_worker_prefix()))
        self.assertNotIn(b"Exact rows cite E-01", payload)
        self.assertIn(b"open every exact original Markdown path", payload)
        self.assertEqual(
            [row["path"] for row in binding["source_tuple"]],
            request["source_paths"],
        )
        self.assertEqual(
            context_packet.validate_protected_payload(request, payload, binding),
            binding,
        )

    def test_protected_payload_reads_a_canonical_tuple_under_docs_plumbrule(
        self,
    ) -> None:
        self.root = Path(self.directory.name) / "physical-root"
        self.root.mkdir()
        self.git("init", "-q")
        self.git("config", "user.email", "packet@example.com")
        self.git("config", "user.name", "Packet Test")
        self.write("docs/plumbrule/impl-guides/guide.md", GUIDE)
        self.write("docs/plumbrule/audits/source.md", SOURCE)
        self.git("add", "--all")
        self.git("commit", "-qm", "physical artifact root")
        self.commit = self.git("rev-parse", "HEAD").stdout.strip()
        request = self.protected_request()
        payload, binding = context_packet.protected_payload(request)
        self.assertEqual(
            [(row["path"], row["sha256"]) for row in binding["source_tuple"]],
            [
                (path, hashlib.sha256((self.root / physical).read_bytes()).hexdigest())
                for path, physical in zip(
                    request["source_paths"],
                    (
                        "docs/plumbrule/impl-guides/guide.md",
                        "docs/plumbrule/audits/source.md",
                    ),
                    strict=True,
                )
            ],
        )
        self.assertEqual(
            context_packet.validate_protected_payload(request, payload, binding),
            binding,
        )

    def test_protected_payload_refuses_duplicate_reordered_and_extra_sources(
        self,
    ) -> None:
        request = self.protected_request()
        payload, binding = context_packet.protected_payload(request)
        duplicate = {**request, "source_paths": [request["source_paths"][0]] * 2}
        with self.assertRaisesRegex(
            context_packet.PacketRefused, "PROTECTED_SOURCE_TUPLE_DUPLICATE"
        ):
            context_packet.protected_payload(duplicate)
        for paths in (
            list(reversed(request["source_paths"])),
            [*request["source_paths"], "docs/extra.md"],
        ):
            with (
                self.subTest(paths=paths),
                self.assertRaisesRegex(
                    context_packet.PacketRefused,
                    "PROTECTED_SOURCE_TUPLE_MISMATCH",
                ),
            ):
                context_packet.validate_protected_payload(
                    {**request, "source_paths": paths}, payload, binding
                )

    def test_protected_payload_refuses_truncation_mutation_and_dirty_source(
        self,
    ) -> None:
        request = self.protected_request()
        payload, binding = context_packet.protected_payload(request)
        prefix = context_packet.full_worker_prefix()
        with self.assertRaisesRegex(
            context_packet.PacketRefused, "PROTECTED_PREFIX_INCOMPLETE"
        ):
            context_packet.validate_protected_payload(
                request, payload[len(prefix) // 2 :], binding
            )
        with self.assertRaisesRegex(
            context_packet.PacketRefused,
            "PROTECTED_PAYLOAD_CHANGED_AFTER_PREPARATION",
        ):
            context_packet.validate_protected_payload(
                request, payload + b"changed", binding
            )
        self.write("docs/audits/source.md", SOURCE + "\nchanged\n")
        with self.assertRaisesRegex(
            context_packet.PacketRefused,
            "PROTECTED_TARGET_CHANGED_AFTER_PREPARATION",
        ):
            context_packet.validate_protected_payload(request, payload, binding)

    def test_protected_payload_cli_writes_payload_and_binding(self) -> None:
        external = tempfile.TemporaryDirectory()
        self.addCleanup(external.cleanup)
        output_root = Path(external.name)
        context = output_root / "protected-context.json"
        prompt = output_root / "protected-prompt.txt"
        binding = output_root / "protected-binding.json"
        context.write_text(
            json.dumps({"protected_dispatch": self.protected_request()}),
            encoding="utf-8",
        )
        stdout = io.StringIO()
        with patch("sys.stdout", stdout):
            status = context_packet.main(
                [
                    "protected-payload",
                    "--context",
                    str(context),
                    "--output",
                    str(prompt),
                    "--binding-output",
                    str(binding),
                ]
            )
        self.assertEqual(status, 0, stdout.getvalue())
        expected, expected_binding = context_packet.protected_payload(
            self.protected_request()
        )
        self.assertEqual(prompt.read_bytes(), expected)
        self.assertEqual(json.loads(binding.read_text()), expected_binding)

    def test_protected_payload_script_runs_an_impl_verify_instruction(self) -> None:
        toolkit = Path(__file__).resolve().parents[1]
        guide = "docs/impl-guides/p-impl-guide-20260101-1000.md"
        first, second = (
            f"{guide.removesuffix('.md')}-impl-report-20260101-{stamp}.md"
            for stamp in ("1100", "1210")
        )
        package = (
            "**Goal doc:** `docs/impl-guides/goal.md`\n"
            "**First guide:** `docs/impl-guides/first.md`\n"
            "**Parent cycle:** `none — standalone goal`\n"
            "**Severity floor:** medium\n"
            "**Start profile:** default\n"
        )
        guide_text = (
            f"# Guide\n{package}\n## Execution plan\n\n"
            "### Guide execution wave 1 (parallel)\n"
            "- **Agent 1 — Workstream A: check** — IMPL-1 — files: `src/a.py` — complexity: S — reasoning: standard\n\n"
            "### IMPL-1: Check\n\n"
            "**Critical business path:** invoice; class: A — preserves the calculation; "
            "risk: low; callers: app/export.py:1 (form); narrowing: no\n\n"
            "#### Definition of Done\n"
            "- [ ] **Not E2E-verified:** no running app is provided\n\n"
            "#### Scope\n- Files: `src/a.py`\n"
        )
        self.write(guide, guide_text)
        (self.root / "start-impl").mkdir()
        (self.root / "start-impl/SKILL.md").write_bytes(
            (toolkit / "start-impl/SKILL.md").read_bytes()
        )

        def report_text(previous: str, *, complete: bool = True) -> str:
            fields = (
                package
                if complete
                else package.removesuffix("**Start profile:** default\n")
            )
            return (
                f"# Report\n**Source:** `{guide}`, `{previous}`\n{fields}\n"
                "- **Wave gate exit status:** wave 1: 0 (marker present, log 12B)\n"
            )

        self.write(first, report_text("none"))
        self.git("add", "--", "start-impl/SKILL.md", guide, first)
        self.git("commit", "-qm", "chain")
        base = self.git("rev-parse", "HEAD").stdout.strip()
        self.write(second, report_text(first))
        incomplete = "docs/impl-guides/third-impl-report-20260101-1320.md"
        self.write(incomplete, report_text("none", complete=False))
        self.git("add", "--", second, incomplete)
        self.git("commit", "-qm", "chain successors")
        base = self.git("rev-parse", "HEAD").stdout.strip()
        external = tempfile.TemporaryDirectory()
        self.addCleanup(external.cleanup)
        prompt = Path(external.name) / "protected-prompt.txt"
        # Script mode must find `tools` by itself: an inherited path to the toolkit
        # root, or an empty entry beside a root cwd, would mask the missing insertion.
        environment = dict(os.environ)
        environment.pop("PYTHONPATH", None)
        kept = [
            entry
            for entry in os.environ.get("PYTHONPATH", "").split(os.pathsep)
            if entry and (toolkit / entry).resolve() != toolkit
        ]
        if kept:
            environment["PYTHONPATH"] = os.pathsep.join(kept)

        def run(report: str) -> subprocess.CompletedProcess[str]:
            context = Path(external.name) / "protected-context.json"
            context.write_text(
                json.dumps(
                    {
                        "protected_dispatch": {
                            **self.protected_request(),
                            "expected_base": base,
                            "source_paths": [guide, report],
                            "instruction": f"/impl-verify {guide} {report}",
                        }
                    }
                ),
                encoding="utf-8",
            )
            return subprocess.run(
                [
                    sys.executable,
                    str(toolkit / "tools" / "context_packet.py"),
                    "protected-payload",
                    "--context",
                    str(context),
                    "--output",
                    str(prompt),
                    "--binding-output",
                    str(Path(external.name) / "protected-binding.json"),
                ],
                cwd=toolkit,
                env=environment,
                capture_output=True,
                text=True,
            )

        admitted = run(first)
        self.assertEqual(admitted.returncode, 0, admitted.stderr + admitted.stdout)
        from tools import critical_paths

        verifier_block = critical_paths.context_block("verifier", guide_text)
        prompt_bytes = prompt.read_bytes()
        self.assertEqual(prompt_bytes.count(verifier_block.rstrip().encode()), 1)
        self.assertEqual(
            prompt_bytes.count(
                "**Critical business path:** invoice; class: A — preserves the calculation; "
                "risk: low; callers: app/export.py:1 (form); narrowing: no".encode()
            ),
            1,
        )
        self.assertEqual(
            prompt_bytes.index(verifier_block.rstrip().encode())
            > prompt_bytes.index(b"Protected admission precedes semantic reading."),
            True,
        )
        self.assertEqual(
            prompt.read_bytes().splitlines()[-1],
            f"/impl-verify {guide} {first}".encode(),
        )
        not_ready = run(incomplete)
        self.assertEqual(not_ready.returncode, 2, not_ready.stderr)
        report = json.loads(not_ready.stdout)
        self.assertEqual(report["decision"], "blocked")
        self.assertTrue(
            report["reasons"][0].startswith("PROTECTED_REPORT_NOT_READY:"),
            report["reasons"],
        )
        # A report not active at HEAD is still held to its guide's chain head.
        refused = run(second)
        self.assertEqual(refused.returncode, 2, refused.stderr)
        report = json.loads(refused.stdout)
        self.assertEqual(report["decision"], "blocked")
        self.assertEqual(
            report["reasons"][0].split(":", 1)[0], "PROTECTED_REPORT_NOT_READY"
        )

    def test_on_demand_dispatch_preserves_manifest_and_full_protocol(self) -> None:
        legacy = self.protected_request()
        request = self.on_demand_request()
        for schema in ("unsupported", []):
            with (
                self.subTest(schema=schema),
                self.assertRaisesRegex(
                    context_packet.PacketRefused, "PROTECTED_REQUEST_SCHEMA_MISMATCH"
                ),
            ):
                context_packet.protected_payload({**request, "schema": schema})
        legacy_payload, legacy_binding = context_packet.protected_payload(legacy)
        payload, binding = context_packet.protected_payload(request)
        self.assertEqual(binding["source_tuple"], legacy_binding["source_tuple"])
        self.assertEqual(binding["schema"], legacy_binding["schema"])
        self.assertTrue(payload.startswith(context_packet.full_worker_prefix()))
        self.assertIn(b"read each in full", legacy_payload)
        self.assertIn(b"independently choose", payload)
        self.assertNotIn(b"read each in full", payload)
        self.assertNotIn(b"Exact rows cite E-01", payload)
        self.assertNotIn(b"bytes_b64", payload)
        self.assertEqual(
            context_packet.validate_protected_payload(request, payload, binding),
            binding,
        )
        with self.assertRaisesRegex(
            context_packet.PacketRefused, "PROTECTED_ON_DEMAND_REQUEST_REQUIRED"
        ):
            context_packet.read_source(
                legacy, legacy_binding, legacy["source_paths"][0]
            )
        with self.assertRaisesRegex(
            context_packet.PacketRefused, "PROTECTED_PAYLOAD_BINDING_MISMATCH"
        ):
            context_packet.read_source(
                request, legacy_binding, request["source_paths"][0]
            )

    def test_on_demand_exact_heading_and_explicit_whole_original(self) -> None:
        request = self.on_demand_request()
        _, binding = context_packet.protected_payload(request)
        path = request["source_paths"][0]
        plaintext, reading = context_packet.read_source(
            request, binding, path, selector="#### What to do"
        )
        self.assert_original_read(plaintext, reading)
        self.assertEqual(reading["decision"], "selected-original")
        self.assertIn(b"#### What to do\n\nRead exact rows.\n\n", plaintext)
        self.assertIn(b"## Handoff", plaintext)
        self.assertIn(b"**Goal doc:**", plaintext)
        self.assertIn(b"**Toolkit version:**", plaintext)
        self.assertLess(reading["content_bytes"], len(GUIDE.encode()))
        self.assertNotIn(b"operator request", plaintext)
        plaintext, reading = context_packet.read_source(request, binding, path)
        self.assert_original_read(plaintext, reading)
        self.assertEqual(reading["decision"], "full-read")
        self.assertEqual(reading["content_bytes"], len(GUIDE.encode()))
        self.assertEqual(len(reading["ranges"]), 1)

    def test_on_demand_ref_and_heading_include_exact_transitive_evidence(self) -> None:
        request = self.on_demand_request()
        _, binding = context_packet.protected_payload(request)
        for selector in ("IMPL-01", "### IMPL-01: Preserve exact evidence"):
            with self.subTest(selector=selector):
                plaintext, reading = context_packet.read_source(
                    request, binding, request["source_paths"][0], selector=selector
                )
                self.assertEqual(reading["decision"], "selected-original")
                self.assert_original_read(plaintext, reading)
                self.assertEqual(
                    {row["path"] for row in reading["ranges"]},
                    set(request["source_paths"]),
                )
                for expected in (
                    b"| ID | Severity | Area | Finding |",
                    b"| Finding | Observable | Read how | Value at emission |",
                    b"| Evidence ID | Kind | Exact source |",
                    b"Exact rows cite E-01",
                    b"| E-01 | local",
                    b"| E-02 | local",
                    b"| E-03 | local",
                    b"EFFECT_MARKER",
                ):
                    self.assertIn(expected, plaintext)
                self.assertNotIn(b"bytes_b64", plaintext)
        self.assertFalse((self.root / "MARKER").exists())
        self.assertFalse((self.root / "EFFECT_MARKER").exists())

    def test_on_demand_unsupported_and_ambiguous_selectors_read_all_originals(
        self,
    ) -> None:
        self.write("docs/audits/source.md", SOURCE + "\n## Findings\nAmbiguous.\n")
        self.git("add", "--", "docs/audits/source.md")
        self.git("commit", "-qm", "ambiguous heading")
        self.commit = self.git("rev-parse", "HEAD").stdout.strip()
        request = self.on_demand_request()
        _, binding = context_packet.protected_payload(request)
        for selector in ("## Findings", "OP-01", "missing", "## Absent"):
            with self.subTest(selector=selector):
                plaintext, reading = context_packet.read_source(
                    request, binding, "docs/audits/source.md", selector=selector
                )
                self.assert_original_read(plaintext, reading)
                self.assertEqual(reading["decision"], "full-read")
                self.assertTrue(reading["reasons"])
                self.assertEqual(
                    reading["content_bytes"],
                    sum(row["bytes"] for row in binding["source_tuple"]),
                )

    def test_on_demand_refuses_unbound_sources_and_dependencies(self) -> None:
        request = self.on_demand_request()
        _, binding = context_packet.protected_payload(request)
        for path in ("docs/absent.md", "../outside.md", "/etc/passwd"):
            with (
                self.subTest(path=path),
                self.assertRaises(context_packet.PacketRefused),
            ):
                context_packet.read_source(request, binding, path)
        restricted = {**request, "source_paths": [request["source_paths"][0]]}
        _, restricted_binding = context_packet.protected_payload(restricted)
        with self.assertRaisesRegex(
            context_packet.PacketRefused, "PROTECTED_DEPENDENCY_NOT_BOUND"
        ):
            context_packet.read_source(
                restricted,
                restricted_binding,
                restricted["source_paths"][0],
                selector="IMPL-01",
            )

    def test_on_demand_refuses_mutated_binding_missing_original_and_stale_head(
        self,
    ) -> None:
        request = self.on_demand_request()
        _, binding = context_packet.protected_payload(request)
        path = request["source_paths"][0]
        altered = copy.deepcopy(binding)
        altered["source_tuple"][0]["sha256"] = "0" * 64
        for candidate in (None, {}, altered):
            with (
                self.subTest(binding=candidate),
                self.assertRaisesRegex(
                    context_packet.PacketRefused, "PROTECTED_PAYLOAD_BINDING_MISMATCH"
                ),
            ):
                context_packet.read_source(request, candidate, path)
        missing = {**request, "source_paths": [*request["source_paths"], "missing.md"]}
        with self.assertRaisesRegex(context_packet.PacketRefused, "unavailable"):
            context_packet.read_source(missing, binding, path)
        self.git("commit", "--allow-empty", "-qm", "new head")
        with self.assertRaisesRegex(
            context_packet.PacketRefused, "not the expected base"
        ):
            context_packet.read_source(request, binding, path)

    def test_on_demand_refuses_dirty_checkout_before_content_is_returned(self) -> None:
        request = self.on_demand_request()
        _, binding = context_packet.protected_payload(request)
        self.write("untracked.md", "not admitted")
        with self.assertRaisesRegex(
            context_packet.PacketRefused, "PROTECTED_TARGET_CHANGED_AFTER_PREPARATION"
        ):
            context_packet.read_source(request, binding, request["source_paths"][0])

    def test_on_demand_large_original_reduces_emitted_content_bytes(self) -> None:
        # The preselected metric is original span bytes, not tokens, cost or quality.
        unrelated = "\n## Unrelated history\n" + "Unrelated report detail.\n" * 4000
        self.write("docs/audits/source.md", SOURCE + unrelated)
        self.git("add", "--", "docs/audits/source.md")
        self.git("commit", "-qm", "large original fixture")
        self.commit = self.git("rev-parse", "HEAD").stdout.strip()
        request = self.on_demand_request()
        _, binding = context_packet.protected_payload(request)
        plaintext, reading = context_packet.read_source(
            request, binding, request["source_paths"][0], selector="IMPL-01"
        )
        self.assert_original_read(plaintext, reading)
        self.assertEqual(reading["decision"], "selected-original")
        full_content_bytes = sum(row["bytes"] for row in binding["source_tuple"])
        self.assertLess(reading["content_bytes"], full_content_bytes / 10)
        self.assertNotIn(b"Unrelated report detail", plaintext)
        self.assertIn(b"| E-03 | local", plaintext)

    def test_on_demand_cli_emits_plaintext_and_refuses_binding_tamper(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            context = Path(directory) / "launch.json"
            binding_path = Path(directory) / "binding.json"
            request = self.on_demand_request()
            _, binding = context_packet.protected_payload(request)
            context.write_text(json.dumps({"protected_dispatch": request}))
            binding_path.write_text(json.dumps(binding))
            command = [
                "python3",
                str(Path(context_packet.__file__).resolve()),
                "read-source",
                "--context",
                str(context),
                "--payload-binding",
                str(binding_path),
                "--source",
                request["source_paths"][0],
                "--selector",
                "#### What to do",
            ]
            result = subprocess.run(command, check=True, capture_output=True)
            expected, _ = context_packet.read_source(
                request, binding, request["source_paths"][0], selector="#### What to do"
            )
            self.assertEqual(result.stdout, expected)
            binding_path.write_text("{}")
            refused = subprocess.run(command, check=False, capture_output=True)
            self.assertEqual(refused.returncode, 2)
            self.assertEqual(json.loads(refused.stdout)["decision"], "blocked")
            self.assertNotIn(b"Read exact rows", refused.stdout)

    def test_read_source_cli_refuses_repeated_binding_options_before_open(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            context = root / "own-context.json"
            binding = root / "own-binding.json"
            command = [
                sys.executable,
                str(Path(context_packet.__file__).resolve()),
                "read-source",
                "--context",
                str(context),
                "--payload-binding",
                str(binding),
                "--source",
                "docs/audits/a.md",
                "--selector",
                "OP-01",
            ]
            repeats = (
                ("--context", str(root / "other-context.json")),
                ("--payload-binding", str(root / "other-binding.json")),
                ("--source", "docs/audits/other.md"),
                ("--selector", "OP-02"),
                ("--context", str(context)),
            )
            for option, value in repeats:
                with self.subTest(option=option, value=value):
                    result = subprocess.run(
                        [*command, option, value],
                        capture_output=True,
                        text=True,
                        check=False,
                    )
                    self.assertEqual(result.returncode, 2)
                    self.assertIn(f"argument {option}", result.stderr)
                    self.assertIn("may be specified only once", result.stderr)
                    self.assertNotIn(
                        "No such file or directory", result.stdout + result.stderr
                    )


class PlannerContextPacketTests(unittest.TestCase):
    def setUp(self) -> None:
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.directory = Path(scratch.name)
        self.root = self.directory / "repository"
        self.root.mkdir()
        self.git("init", "-q")
        self.git("config", "user.email", "packet@example.com")
        self.git("config", "user.name", "Packet Test")
        self.write("docs/audits/source.md", SOURCE)
        self.write("docs/impl-guides/guide.md", GUIDE)
        self.git("add", "--all")
        self.git("commit", "-qm", "fixture")
        self.commit = self.git("rev-parse", "HEAD")
        self.request = "docs/impl-guides/guide.md#IMPL-01"

    def git(self, *arguments: str) -> str:
        return subprocess.run(
            ["git", *arguments],
            cwd=self.root,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()

    def write(self, relative: str, content: str) -> None:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def run_cli(
        self, *arguments: str, input_text: str | None = None
    ) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [
                sys.executable,
                str(Path(context_packet.__file__).resolve()),
                *arguments,
            ],
            cwd=self.directory,
            env=script_environment(),
            input=input_text,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_build_and_verify_cli_transport_planner_context_and_refusals(self) -> None:
        from tools import critical_paths

        built = self.run_cli(
            "build",
            "--root",
            str(self.root),
            "--commit",
            self.commit,
            "--request",
            self.request,
        )
        self.assertEqual(built.returncode, 0, built.stderr)
        packet = json.loads(built.stdout)
        expected_context = {
            "block": critical_paths.context_block("planner", "", None),
            "record": None,
        }
        self.assertEqual(packet["critical_path_context"], expected_context)
        verified = self.run_cli(
            "verify",
            "--root",
            str(self.root),
            "--commit",
            self.commit,
            "--request",
            self.request,
            input_text=json.dumps(packet),
        )
        self.assertEqual(verified.returncode, 0, verified.stderr)
        self.assertEqual(json.loads(verified.stdout), packet)

        refusal = self.run_cli(
            "build",
            "--root",
            str(self.root),
            "--commit",
            self.commit,
            "--request",
            "docs/impl-guides/guide.md#IMPL-99",
        )
        self.assertEqual(refusal.returncode, 0, refusal.stderr)
        refused_packet = json.loads(refusal.stdout)
        self.assertEqual(refused_packet["decision"], "full-read")
        self.assertEqual(refused_packet["critical_path_context"], expected_context)

        none_record = (
            "**Running application:** none — a library with no runnable application\n"
            "**Running-app lane:** not applicable\n"
            "**CI:** none — no CI configuration found\n"
        )
        self.write("docs/plumbrule/critical-paths.md", none_record)
        self.git("add", "--", "docs/plumbrule/critical-paths.md")
        self.git("commit", "-qm", "none application record")
        self.commit = self.git("rev-parse", "HEAD")
        none_packet_result = self.run_cli(
            "build",
            "--root",
            str(self.root),
            "--commit",
            self.commit,
            "--request",
            self.request,
        )
        self.assertEqual(none_packet_result.returncode, 0, none_packet_result.stderr)
        none_packet = json.loads(none_packet_result.stdout)
        self.assertEqual("critical_path_context" in none_packet, False)
        builder = context_packet.PacketBuilder(self.root, self.commit)
        builder.add(self.request, requested=True)
        self.assertEqual(none_packet, builder.finish([self.request]))

    def test_terminal_owner_read_source_does_not_import_critical_paths(self) -> None:
        request = {
            "schema": context_packet.PROTECTED_ON_DEMAND_REQUEST_SCHEMA,
            "root": str(self.root.resolve()),
            "toolkit_root": str(ROOT),
            "expected_base": self.commit,
            "source_paths": ["docs/impl-guides/guide.md", "docs/audits/source.md"],
            "envelope": {
                "task_class": "verification",
                "execution_owner": "terminal-owner:fixture",
            },
            "instruction": "terminal-owner final receipt",
        }
        _, binding = context_packet.protected_payload(request)
        original_import = builtins.__import__

        def guarded_import(name: str, *args: Any, **kwargs: Any) -> Any:
            if name == "tools.critical_paths":
                raise ImportError("critical_paths is unavailable in this sandbox")
            return original_import(name, *args, **kwargs)

        with patch("builtins.__import__", side_effect=guarded_import):
            plaintext, reading = context_packet.read_source(
                request, binding, "docs/impl-guides/guide.md"
            )
        self.assertEqual(reading["decision"], "full-read")
        self.assertEqual(GUIDE.encode("utf-8") in plaintext, True)

    def test_context_packet_has_no_module_level_tools_import(self) -> None:
        tree = ast.parse(Path(context_packet.__file__).read_text(encoding="utf-8"))
        imports: list[str] = []
        for node in tree.body:
            if (
                isinstance(node, ast.ImportFrom)
                and node.module is not None
                and node.module.startswith("tools.")
            ):
                imports.append(node.module)
            elif isinstance(node, ast.Import):
                imports.extend(
                    alias.name
                    for alias in node.names
                    if alias.name.startswith("tools.")
                )
        self.assertEqual(imports, [])


class ProtectedOutcomeContextTests(unittest.TestCase):
    def repository(self, field: str) -> tuple[dict[str, Any], str]:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)

        def git(*arguments: str) -> str:
            return subprocess.run(
                ["git", *arguments],
                cwd=root,
                check=True,
                capture_output=True,
                text=True,
            ).stdout.strip()

        guide = (
            "# Guide\n\n### IMPL-1: Check invoice export\n"
            f"{field}\n\n#### Scope\n- Files: `src/export.py`\n"
        )
        verification = (
            "# Verification\n\n**Source:** `docs/impl-guides/guide.md`, "
            "`docs/audits/source.md`\n"
        )
        for path, content in (
            ("docs/impl-guides/guide.md", guide),
            ("docs/impl-guides/verification.md", verification),
            ("docs/audits/source.md", SOURCE),
        ):
            target = root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
        git("init", "-q")
        git("config", "user.email", "packet@example.com")
        git("config", "user.name", "Packet Test")
        git("add", "--all")
        git("commit", "-qm", "outcome context fixture")
        commit = git("rev-parse", "HEAD")
        request = {
            "schema": context_packet.PROTECTED_ON_DEMAND_REQUEST_SCHEMA,
            "root": str(root.resolve()),
            "toolkit_root": str(ROOT),
            "expected_base": commit,
            "source_paths": [
                "docs/impl-guides/guide.md",
                "docs/impl-guides/verification.md",
                "docs/audits/source.md",
            ],
            "envelope": {"task_class": "outcome", "execution_owner": "outcome:fixture"},
            "instruction": "/outcome-review docs/audits/source.md docs/impl-guides/verification.md",
        }
        return request, guide

    def test_outcome_context_uses_the_verification_sources_first_guide(self) -> None:
        from tools import critical_paths

        field = (
            "**Critical business path:** invoice; class: C — changes the total; risk: high; "
            "callers: app/export.py:1 (cron); narrowing: no"
        )
        request, guide = self.repository(field)
        payload, _binding = context_packet.protected_payload(request)
        block = critical_paths.context_block("outcome", guide).rstrip().encode("utf-8")
        self.assertEqual(payload.count(block), 1)
        self.assertEqual(payload.count(field.encode("utf-8")), 1)

    def test_outcome_without_a_path_keeps_the_pre_context_payload_bytes(self) -> None:
        request, _guide = self.repository(
            "**Critical business path:** none — log text only"
        )
        payload, _binding = context_packet.protected_payload(request)
        baseline_instruction = "Read the admitted verification report."
        baseline, _baseline_binding = context_packet.protected_payload(
            {**request, "instruction": baseline_instruction}
        )
        expected = (
            baseline[: -(len(baseline_instruction.encode("utf-8")) + 1)]
            + request["instruction"].encode("utf-8")
            + b"\n"
        )
        self.assertEqual(payload, expected)


class OnDemandArtifactRootTests(unittest.TestCase):
    """v156 CR-02: a card selector reads in both artifact layouts.

    `docs/audits/pragmatic-review-report-v156.md#CR-02`. A guide card's Source ref
    is read through the lifecycle reader, which names a `docs/plumbrule/` report by
    its canonical `docs/` identity; the bound tuple names the physical path. The
    selected card's dependency and its Expected effects row must resolve to the
    bound original, never to an unbound name.
    """

    def repository(
        self, artifact_root: str, *, bind_source: bool = True
    ) -> tuple[dict[str, Any], dict[str, Any], str, str]:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)

        def run(*argv: str) -> str:
            return subprocess.run(
                ["git", *argv], cwd=root, check=True, capture_output=True, text=True
            ).stdout.strip()

        def moved(text: str) -> str:
            return text.replace("docs/audits/", f"{artifact_root}audits/").replace(
                "docs/impl-guides/", f"{artifact_root}impl-guides/"
            )

        source = f"{artifact_root}audits/source.md"
        guide = f"{artifact_root}impl-guides/guide.md"
        for relative, text in ((source, SOURCE), (guide, GUIDE)):
            path = root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(moved(text), encoding="utf-8")
        run("init", "-q")
        run("config", "user.email", "packet@example.com")
        run("config", "user.name", "Packet Test")
        run("add", "--all")
        run("commit", "-qm", "fixture")
        request = {
            "schema": context_packet.PROTECTED_ON_DEMAND_REQUEST_SCHEMA,
            "root": str(root.resolve()),
            "toolkit_root": str(Path(__file__).resolve().parents[1]),
            "expected_base": run("rev-parse", "HEAD"),
            "source_paths": [guide, *([source] if bind_source else [])],
            "envelope": {"task_class": "verification"},
            "instruction": "Verify the admitted implementation.",
        }
        _, binding = context_packet.protected_payload(request)
        return request, binding, guide, source

    def test_a_card_selector_reads_its_bound_dependency_in_both_layouts(self) -> None:
        readings = {}
        for artifact_root in ("docs/", "docs/plumbrule/"):
            request, binding, guide, source = self.repository(artifact_root)
            try:
                _, reading = context_packet.read_source(
                    request, binding, guide, selector="IMPL-01"
                )
            except context_packet.PacketRefused as error:
                readings[artifact_root] = str(error)
                continue
            readings[artifact_root] = (
                reading["decision"],
                sorted({row["path"] for row in reading["ranges"]}),
                reading["reasons"],
            )
        self.assertEqual(
            {
                artifact_root: (
                    "selected-original",
                    [
                        f"{artifact_root}audits/source.md",
                        f"{artifact_root}impl-guides/guide.md",
                    ],
                    [],
                )
                for artifact_root in ("docs/", "docs/plumbrule/")
            },
            readings,
        )

    def test_an_unbound_dependency_still_refuses_in_both_layouts(self) -> None:
        refusals = {}
        for artifact_root in ("docs/", "docs/plumbrule/"):
            request, binding, guide, _source = self.repository(
                artifact_root, bind_source=False
            )
            with self.assertRaises(context_packet.PacketRefused) as raised:
                context_packet.read_source(request, binding, guide, selector="IMPL-01")
            refusals[artifact_root] = (str(raised.exception), raised.exception.blocking)
        self.assertEqual(
            dict.fromkeys(
                ("docs/", "docs/plumbrule/"), ("PROTECTED_DEPENDENCY_NOT_BOUND", True)
            ),
            refusals,
        )


if __name__ == "__main__":
    unittest.main()
