from __future__ import annotations

import base64
import copy
import hashlib
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
from typing import Any

from tools import context_packet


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
            ["docs/impl-guides/guide.md", "docs/audits/missing.md"],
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
        toolkit_root = Path(__file__).resolve().parents[1]
        commit = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=toolkit_root,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
        guide = (
            "docs/impl-guides/"
            "review-cycle-economics-direct-multi-root-impl-guide-20260821-2147.md"
        )
        requests = [f"{guide}#IMPL-{number:02d}" for number in range(1, 9)]
        for request in requests:
            with self.subTest(request=request):
                decision = context_packet.build_or_refuse(
                    toolkit_root, commit, [request]
                )
                self.assertEqual(
                    decision["decision"],
                    "packet",
                    decision.get("reasons"),
                )
        combined = context_packet.build_or_refuse(toolkit_root, commit, requests)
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
        self.assertNotIn(str(self.root), prefix)
        self.assertNotIn(self.commit, prefix)


class DefaultOptimizationAdmissionTests(unittest.TestCase):
    """OP-03: compact transport is explicit evidence, never an implicit default."""

    def setUp(self) -> None:
        self.fixture = LosslessContextPacketTests(
            "test_exact_committed_bytes_digests_coverage_and_package_tuple"
        )
        self.fixture.setUp()

    def tearDown(self) -> None:
        self.fixture.tearDown()

    @property
    def root(self) -> Path:
        return self.fixture.root

    @property
    def commit(self) -> str:
        return self.fixture.commit

    @property
    def request(self) -> str:
        return self.fixture.request

    def test_verified_packet_transport_default_requires_admitted_shadow(self) -> None:
        full = context_packet.build_transport_manifest(
            self.root, self.commit, [self.request]
        )
        self.assertEqual(full["route"], context_packet.FULL_PREFIX_ROUTE)
        self.assertEqual(full["decision"], context_packet.FULL_PREFIX_ROUTE)
        self.assertNotIn("packet", full)
        self.assertEqual(
            full["full_read_paths"],
            ["docs/impl-guides/guide.md", "docs/audits/source.md"],
        )
        self.assertIn(context_packet.RECOVERY_CONTRACT, full["recovery_contract"])

        candidate = context_packet.build_transport_manifest(
            self.root,
            self.commit,
            [self.request],
            route=context_packet.COMPACT_TRANSPORT_ROUTE,
        )
        self.assertEqual(candidate["route"], context_packet.COMPACT_TRANSPORT_ROUTE)
        self.assertEqual(candidate["decision"], "packet")
        self.assertEqual(candidate["full_read_paths"], full["full_read_paths"])
        self.assertEqual(
            candidate["protected_reopen_paths"], candidate["full_read_paths"]
        )
        self.assertEqual(candidate["protocol"]["path"], context_packet.PROTOCOL_PATH)
        self.assertEqual(
            candidate["transport_bytes"]["verification_input"],
            candidate["transport_bytes"]["packet"],
        )
        self.assertIsInstance(candidate["transport_bytes"]["candidate_total"], int)
        self.assertEqual(
            context_packet.verify_transport_manifest(
                self.root,
                self.commit,
                [self.request],
                candidate,
                route=context_packet.COMPACT_TRANSPORT_ROUTE,
            ),
            candidate,
        )

    def test_one_byte_manifest_or_required_original_change_reverts_to_full_route(
        self,
    ) -> None:
        candidate = context_packet.build_transport_manifest(
            self.root,
            self.commit,
            [self.request],
            route=context_packet.COMPACT_TRANSPORT_ROUTE,
        )
        mutated = copy.deepcopy(candidate)
        mutated["protocol"]["sha256"] = "0" * 64
        fallback = context_packet.verify_transport_manifest(
            self.root,
            self.commit,
            [self.request],
            mutated,
            route=context_packet.COMPACT_TRANSPORT_ROUTE,
        )
        self.assertEqual(fallback["route"], context_packet.FULL_PREFIX_ROUTE)
        self.assertEqual(fallback["decision"], context_packet.FULL_PREFIX_ROUTE)
        self.assertEqual(
            fallback["full_read_paths"],
            ["docs/impl-guides/guide.md", "docs/audits/source.md"],
        )

        incomplete = context_packet.build_transport_manifest(
            self.root,
            self.commit,
            [self.request],
            route=context_packet.COMPACT_TRANSPORT_ROUTE,
            original_paths=["docs/impl-guides/guide.md"],
        )
        self.assertEqual(incomplete["route"], context_packet.FULL_PREFIX_ROUTE)
        self.assertIn("originals differ", "\n".join(incomplete["reasons"]))

    def test_transport_manifest_binds_one_protocol_snapshot(self) -> None:
        """A raced second read cannot mix its bytes into one advertised manifest."""
        first = b"# canonical protocol first snapshot\n"
        second = b"# raced replacement\n"
        with patch.object(
            context_packet, "protocol_bytes", side_effect=(first, second)
        ) as protocol_reader:
            candidate = context_packet.build_transport_manifest(
                self.root,
                self.commit,
                [self.request],
                route=context_packet.COMPACT_TRANSPORT_ROUTE,
                toolkit_root=self.root,
            )

        self.assertEqual(protocol_reader.call_count, 1)
        stable = context_packet._stable_worker_prefix(
            self.root.resolve(), first
        ).encode("utf-8")
        full = stable + b"\n" + first
        self.assertEqual(candidate["route"], context_packet.COMPACT_TRANSPORT_ROUTE)
        self.assertEqual(
            candidate["protocol"]["sha256"], hashlib.sha256(first).hexdigest()
        )
        self.assertEqual(
            candidate["protocol"]["stable_prefix_sha256"],
            hashlib.sha256(stable).hexdigest(),
        )
        self.assertEqual(
            candidate["protocol"]["full_prefix_sha256"],
            hashlib.sha256(full).hexdigest(),
        )

    def test_code_vault_and_cross_file_inputs_keep_full_prefix(self) -> None:
        self.fixture.write("src/worker.py", "VALUE = 1\n")
        self.fixture.git("add", "src/worker.py")
        self.fixture.git("commit", "-qm", "code input")
        commit = self.fixture.git("rev-parse", "HEAD").stdout.strip()

        code = context_packet.build_transport_manifest(
            self.root,
            commit,
            ["src/worker.py#OP-01"],
            route=context_packet.COMPACT_TRANSPORT_ROUTE,
        )
        cross_file = context_packet.build_transport_manifest(
            self.root,
            commit,
            [self.request, "docs/audits/source.md#OP-01"],
            route=context_packet.COMPACT_TRANSPORT_ROUTE,
        )
        vault = context_packet.build_transport_manifest(
            self.root,
            commit,
            [self.request],
            route=context_packet.COMPACT_TRANSPORT_ROUTE,
            source_kind="vault",
        )
        for label, decision in (
            ("code", code),
            ("cross", cross_file),
            ("vault", vault),
        ):
            with self.subTest(input=label):
                self.assertEqual(decision["route"], context_packet.FULL_PREFIX_ROUTE)
                self.assertEqual(decision["decision"], context_packet.FULL_PREFIX_ROUTE)
                self.assertNotIn("packet", decision)


if __name__ == "__main__":
    unittest.main()
