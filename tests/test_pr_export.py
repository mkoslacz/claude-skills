from __future__ import annotations

import ast
import contextlib
import copy
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any
from unittest.mock import patch

from tests.gate_scope import (
    E2E_LEVEL,
    INTEGRATION_LEVEL,
    PROSE_CONTRACT_SUBJECT,
    WHOLE_TREE_SCOPE,
    assertion_subject,
    gate_scope,
    gate_scope_load_tests,
    test_level,
)
from tools import pr_export


ROOT = Path(__file__).resolve().parents[1]
load_tests = gate_scope_load_tests()


def git(root: Path, *args: str, check: bool = True) -> str:
    result = subprocess.run(
        ["git", "--no-optional-locks", "-C", str(root), *args],
        check=check,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


def write(root: Path, path: str, content: str, *, mode: int | None = None) -> None:
    target = root / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    if mode is not None:
        target.chmod(mode)


def source_report(stamp: str) -> str:
    def row(*cells: str) -> str:
        return "|" + "|".join(cells) + "|\n"

    findings = (
        "## Findings\n"
        + row(" ID ", " Severity ", " Area ", " Finding ")
        + row("---", "---", "---", "---")
        + row(" OP-01 ", " low ", " a ", " b ")
    )
    effects = (
        "## Expected effects\n"
        + row(" Finding ", " Observable ", " Read how ", " Value at emission ")
        + row("---", "---", "---", "---")
        + row(
            f" docs/audits/operator-findings-{stamp}.md#OP-01 ", " o ", " true ", " v "
        )
    )
    handoff = (
        "## Handoff\n- Source: x\n- Scope: OP-01\n- State: reviewed\n"
        "- Evidence: x\n- Next: x\n"
    )
    return findings + effects + handoff


@contextmanager
def synthetic_repository() -> Iterator[tuple[Path, str, Path]]:
    with tempfile.TemporaryDirectory(prefix="pr-export-test-") as temporary:
        parent = Path(temporary)
        root = parent / "repo"
        root.mkdir()
        git(root, "init", "-q", "-b", "main")
        git(root, "config", "user.email", "pr-export@example.invalid")
        git(root, "config", "user.name", "PR Export Test")
        write(root, "README.md", "# product\n")
        write(root, "src/old.py", "LIMIT = 1\n")
        git(root, "add", "-A")
        git(root, "commit", "-qm", "base")
        base = git(root, "rev-parse", "HEAD")
        git(root, "switch", "-qc", "work")
        yield root, base, parent


def add_reading_fixture(root: Path, *, deletion: bool = True) -> None:
    files = {
        "docs/audits/operator-findings-20260101-1200-x.md": source_report(
            "20260101-1200-x"
        ),
        "docs/impl-guides/operator-findings-20260101-1200-x-impl-guide-20260101-1200.md": (
            "### IMPL-1: do it\n**Source:** "
            "docs/audits/operator-findings-20260101-1200-x.md#OP-01\n"
        ),
        "docs/plumbrule/audits/operator-findings-20260102-1200-y.md": source_report(
            "20260102-1200-y"
        ),
        "docs/cycle-state/x-ledger-20260101-1200.md": "# ledger\n",
        "docs/learnings/x.md": "# learning\n",
        "docs/context/x.md": "# context\n",
        "docs/specs/x-20260101-1200.md": "# spec\n",
        "docs/handover/x.md": "# handover\n",
        ".plumbrule/full-gate-boundary.json": "{}\n",
        "docs/audits/security-audit-2025.md": (
            "# Security audit 2025\n\nRotate the signing keys yearly.\n"
        ),
        "src/app.py": (
            "def total(items):\n"
            "    # measured in /Users/someone/work, see OP-07\n"
            "    return sum(items)\n"
        ),
        "src/clean.py": "def double(value):\n    return value + value\n",
    }
    for path, content in files.items():
        write(root, path, content)
    if deletion:
        (root / "src/old.py").unlink()
    git(root, "add", "-A")
    git(root, "commit", "-qm", "work on OP-01")


def message_file(root: Path, text: str = "Add order totals\n") -> Path:
    path = root.parent / "message.txt"
    path.write_text(text, encoding="utf-8")
    return path


def refs(root: Path) -> tuple[str, ...]:
    return tuple(git(root, "for-each-ref", "--format=%(refname)").splitlines())


def index_path(root: Path) -> Path:
    path = Path(git(root, "rev-parse", "--git-path", "index"))
    return path if path.is_absolute() else root / path


def filled_summary() -> dict[str, Any]:
    return {
        "touches": [
            {
                "card": "IMPL-1",
                "paths": ["invoice"],
                "class": "C",
                "why": "adds a required check",
                "risk": "high",
                "callers": ["app/export.py:88 (form)"],
                "unknown_callers": None,
            }
        ],
        "not_e2e": [{"card": "IMPL-1", "reason": "the lane is unavailable"}],
        "class_inputs": {},
        "qa_depth": {
            "class": "C",
            "why": "adds a required check",
            "usage": "active",
            "usage_source": "read-only 90-day operator query",
            "depth": "full",
        },
        "required": [
            {
                "kind": "flow",
                "role": "QA tester",
                "where": "invoice export form",
                "action": "export an invoice with a valid amount",
                "expected": "the invoice downloads",
            },
            {
                "kind": "flow",
                "role": "Operations",
                "where": "invoice export cron",
                "action": "run one confirmed test invoice",
                "expected": "one invoice is exported",
                "staging": "{{STAGING: confirmed test invoice id}}",
                "vault": "{{VAULT: QA invoice account}}",
                "select": "SELECT id FROM invoices WHERE status = 'confirmed'",
            },
        ],
        "optional": [
            {
                "kind": "smoke",
                "role": "QA tester",
                "where": "invoice list",
                "action": "open the invoice list",
                "expected": "the list loads",
            }
        ],
    }


QA_DEPTH_FILL_MARKERS = [
    "{{FILL: A, B or C}}",
    "{{FILL: why this class fits the changed entry points}}",
    "{{FILL: active, dormant or unknown; run a read-only production "
    "usage query covering the last 90 days}}",
    "{{FILL: code callers or operator query source}}",
    "{{FILL: depth from the table}}",
]
STAGING_DEFAULT = "{{STAGING: a confirmed test value}}"
VAULT_DEFAULT = "{{VAULT: the test account or secret location}}"

# (case, row index, cell, planted value, recorded token)
PLACEHOLDER_CASES = (
    (1, 0, "role", "<role>", "<role>"),
    (2, 0, "role", "<QA tester>", "<QA tester>"),
    (3, 0, "role", "<Accountant>", "<Accountant>"),
    (4, 1, "where", "/reservation?id=<id>", "<id>"),
    (5, 1, "where", "/reservation?id=<ID>", "<ID>"),
    (6, 1, "where", "/reservation/<id>", "<id>"),
    (7, 1, "where", "/reservation/<id>/export", "<id>"),
    (
        8,
        1,
        "where",
        "https://staging.example/invoices/<invoice id>",
        "<invoice id>",
    ),
    (9, 1, "where", "invoice <reservation id>", "<reservation id>"),
    (10, 1, "where", "<reservation id>", "<reservation id>"),
    (
        11,
        1,
        "action",
        "GET /export?reservation=<reservation id>",
        "<reservation id>",
    ),
    (12, 1, "action", "POST /api/invoices/<id>/send", "<id>"),
    (13, 1, "action", "open invoice <invoice id>.", "<invoice id>"),
    (14, 1, "action", "open invoice (<invoice id>)", "<invoice id>"),
    (15, 1, "action", """curl -d '{"id": "<id>"}' https://staging.example/x""", "<id>"),
    (16, 1, "action", "run for <invoice_id>", "<invoice_id>"),
    (17, 1, "action", "run for <invoiceId>", "<invoiceId>"),
    (18, 1, "action", "run for <invoice 2>", "<invoice 2>"),
    (19, 1, "expected", "status <code>", "<code>"),
    (20, 1, "expected", "status <code>,", "<code>"),
    (21, 1, "expected", "Status: <HTTP code>", "<HTTP code>"),
    (22, 1, "staging", "{{STAGING: <id>}}", "<id>"),
    (
        23,
        1,
        "staging",
        "{{STAGING: <confirmed invoice id>}}",
        "<confirmed invoice id>",
    ),
    (24, 1, "vault", "{{VAULT: <account>}}", "<account>"),
    (25, 1, "vault", "{{VAULT: <QA invoice account>}}", "<QA invoice account>"),
    (26, 1, "select", "SELECT id FROM invoices WHERE id = <id>", "<id>"),
    (27, 1, "select", "SELECT id FROM invoices WHERE id=<id>", "<id>"),
    (
        28,
        1,
        "select",
        "SELECT id FROM invoices WHERE number = '<invoice number>'",
        "<invoice number>",
    ),
    (29, 0, "role", "<qa tester>", "<qa tester>"),
    (30, 1, "where", "invoice for <reservation id>", "<reservation id>"),
    (31, 1, "action", "run for <invoice id>", "<invoice id>"),
    (
        32,
        1,
        "staging",
        "{{STAGING: confirmed test invoice id}} <confirmed invoice id>",
        "<confirmed invoice id>",
    ),
    (
        33,
        1,
        "vault",
        "{{VAULT: qa invoice account}} <qa invoice account>",
        "<qa invoice account>",
    ),
    (
        34,
        1,
        "select",
        "SELECT id FROM invoices WHERE id = <invoice id>",
        "<invoice id>",
    ),
)
# The cases carrying `<id>` in any letter case, refused without a record.
UNRECORDED_ID_CASES = (4, 5, 6, 7, 12, 15, 22, 26, 27)

# (real value, Required[1] cell, value)
REAL_VALUES = (
    (1, "action", "php cron/export.php < staging-input.csv > /tmp/export.log"),
    (
        2,
        "action",
        "curl -X POST https://staging.example/partner/booking -d "
        "'<booking><id>42</id></booking>'",
    ),
    (3, "action", "sort < in.csv > out.csv"),
    (
        4,
        "action",
        "curl -X POST https://staging.example/partner/booking -H "
        """'Content-Type: application/json' -d '{"id": 42}'""",
    ),
    (5, "expected", "HTTP 200 with body <status>ok</status>"),
    (6, "expected", "the total is < 100 PLN and > 0 PLN"),
    (7, "select", "SELECT id FROM invoices WHERE amount < 100 AND total > 0"),
    (8, "select", "SELECT id FROM invoices WHERE amount<100 AND total>0"),
)


def three_entry_skeleton() -> dict[str, Any]:
    """The skeleton for one card whose path has a clickable, a cron and a partner entry."""
    guide = (
        "### IMPL-1: Export an invoice\n"
        "**Critical business path:** invoice; class: C — adds a required parameter; "
        "risk: high; callers: app/export.py:88 (form); narrowing: no\n"
    )
    record = (
        "**Running application:** php app.php\n"
        "**Running-app lane:** absent\n"
        "**CI:** GitHub Actions: `.github/workflows/test.yml`\n\n"
        "## Critical business paths\n"
        "| Path | Entry points | Callers | Flow |\n"
        "|---|---|---|---|\n"
        "| invoice | /invoices/export, php cron/export.php (cron), "
        "POST /partner/booking (partner) | app/export.py:88 (form) | money |\n"
    )
    diff = (
        "--- a/app/export.py\n"
        "+++ b/app/export.py\n"
        "@@ -1,1 +1,2 @@\n"
        " def export(request):\n"
        "+    require(request, valuta)\n"
    )
    return pr_export.summary_skeleton([guide], diff, record)


def script_environment() -> dict[str, str]:
    environment = dict(os.environ)
    environment.pop("PYTHONPATH", None)
    kept = [
        item
        for item in os.environ.get("PYTHONPATH", "").split(os.pathsep)
        if item and Path(item).resolve() != ROOT.resolve()
    ]
    if kept:
        environment["PYTHONPATH"] = os.pathsep.join(kept)
    return environment


def invoke_build(
    root: Path,
    base: str,
    branch: str,
    message: Path,
    *extra: str,
    head: str = "HEAD",
) -> tuple[int, str, str]:
    stdout, stderr = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
        status = pr_export.main(
            [
                "build",
                "--root",
                str(root),
                "--base",
                base,
                "--head",
                head,
                "--branch",
                branch,
                "--message-file",
                str(message),
                *extra,
            ]
        )
    return status, stdout.getvalue(), stderr.getvalue()


@gate_scope(WHOLE_TREE_SCOPE)
class PrExportTests(unittest.TestCase):
    @test_level(INTEGRATION_LEVEL)
    def test_plan_matches_the_reading_and_preserves_product_docs_and_deletions(
        self,
    ) -> None:
        with synthetic_repository() as (root, base, _parent):
            add_reading_fixture(root)
            result = pr_export.plan_export(root, base, "HEAD")
            self.assertEqual(
                sorted(item["path"] for item in result["cut"]),
                [
                    ".plumbrule/full-gate-boundary.json",
                    "docs/audits/operator-findings-20260101-1200-x.md",
                    "docs/context/x.md",
                    "docs/cycle-state/x-ledger-20260101-1200.md",
                    "docs/handover/x.md",
                    "docs/impl-guides/operator-findings-20260101-1200-x-impl-guide-20260101-1200.md",
                    "docs/learnings/x.md",
                    "docs/plumbrule/audits/operator-findings-20260102-1200-y.md",
                    "docs/specs/x-20260101-1200.md",
                ],
            )
            self.assertEqual(
                sorted(item["path"] for item in result["kept"]),
                [
                    "docs/audits/security-audit-2025.md",
                    "src/app.py",
                    "src/clean.py",
                    "src/old.py",
                ],
            )
            self.assertEqual(
                {item["path"]: item["status"] for item in result["kept"]},
                {
                    "docs/audits/security-audit-2025.md": "A",
                    "src/app.py": "A",
                    "src/clean.py": "A",
                    "src/old.py": "D",
                },
            )
            self.assertEqual(
                sorted((item["path"], item["kind"]) for item in result["warnings"]),
                [("src/app.py", "absolute-path"), ("src/app.py", "finding-id")],
            )
            completed = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "tools/pr_export.py"),
                    "plan",
                    "--root",
                    str(root),
                    "--base",
                    base,
                    "--json",
                ],
                check=True,
                capture_output=True,
                text=True,
            )
            self.assertEqual(json.loads(completed.stdout), result)

    @test_level(INTEGRATION_LEVEL)
    def test_lifecycle_markdown_under_legacy_roots_is_reader_classified(self) -> None:
        with synthetic_repository() as (root, base, _parent):
            write(
                root, "docs/audits/product.md", "# Product audit\nNo lifecycle rows.\n"
            )
            malformed = source_report("20260101-1200-bad").replace("- Next: x\n", "")
            write(
                root,
                "docs/audits/operator-findings-20260101-1200-bad.md",
                malformed,
            )
            write(
                root,
                "docs/impl-guides/plain-product.md",
                "# Release notes\nKeep this.\n",
            )
            write(
                root,
                "docs/impl-guides/example-impl-guide.md",
                "### IMPL-1: ship\n**Source:** docs/audits/operator-findings-20260101-1200-x.md#OP-01\n",
            )
            git(root, "add", "-A")
            git(root, "commit", "-qm", "add documents")
            result = pr_export.plan_export(root, base, "HEAD")
            self.assertEqual(
                sorted(item["path"] for item in result["cut"]),
                [
                    "docs/audits/operator-findings-20260101-1200-bad.md",
                    "docs/impl-guides/example-impl-guide.md",
                ],
            )
            self.assertEqual(
                sorted(item["path"] for item in result["kept"]),
                ["docs/audits/product.md", "docs/impl-guides/plain-product.md"],
            )
            self.assertEqual(
                [(item["path"], item["kind"]) for item in result["warnings"]],
                [
                    (
                        "docs/audits/operator-findings-20260101-1200-bad.md",
                        "lifecycle-unparseable",
                    )
                ],
            )

    @test_level(INTEGRATION_LEVEL)
    def test_warning_count_uses_added_lines_and_one_warning_per_kind_per_line(
        self,
    ) -> None:
        with synthetic_repository() as (root, base, _parent):
            write(root, "src/context.py", "# /Users/old context OP-01\nvalue = 1\n")
            write(root, "src/deleted.py", "# /Users/deleted OP-02\n")
            git(root, "add", "-A")
            git(root, "commit", "-qm", "record unchanged context")
            comparison_base = git(root, "rev-parse", "HEAD")
            write(root, "src/both.py", "# /Users/a OP-07\n")
            write(root, "src/duplicate.py", "# /Users/a and /Users/a\n")
            write(root, "src/session.py", "# claude.ai/code/session_abc\n")
            write(root, "src/evidence.py", "# .plumbrule/tmp.noindex/run\n")
            write(root, "docs/learnings/leak.md", "# /Users/cut OP-09\n")
            (root / "src/deleted.py").unlink()
            write(root, "src/context.py", "# /Users/old context OP-01\nvalue = 2\n")
            git(root, "add", "-A")
            git(root, "commit", "-qm", "change nearby line")
            result = pr_export.plan_export(root, comparison_base, "HEAD")
            actual = sorted(
                (item["path"], item.get("line"), item["kind"])
                for item in result["warnings"]
            )
            self.assertEqual(
                actual,
                [
                    ("src/both.py", 1, "absolute-path"),
                    ("src/both.py", 1, "finding-id"),
                    ("src/duplicate.py", 1, "absolute-path"),
                    ("src/evidence.py", 1, "evidence-path"),
                    ("src/session.py", 1, "session-link"),
                ],
            )

    @test_level(INTEGRATION_LEVEL)
    def test_a_changed_path_with_pathspec_magic_is_read_literally(self) -> None:
        with synthetic_repository() as (root, base, _parent):
            write(root, "app/[id]/page.tsx", "export const x = 1\n")
            write(root, "app/i/page.tsx", "// see /Users/someone\n")
            git(root, "add", "-A")
            git(root, "commit", "-qm", "add pages")

            result = pr_export.plan_export(root, base, "HEAD")
            self.assertEqual(
                sorted(
                    (item["path"], item["line"], item["kind"])
                    for item in result["warnings"]
                ),
                [("app/i/page.tsx", 1, "absolute-path")],
            )

            status, _stdout, stderr = invoke_build(
                root, base, "feature/totals", message_file(root)
            )
            self.assertEqual(status, 0, stderr)
            for path in ("app/[id]/page.tsx", "app/i/page.tsx"):
                self.assertEqual(
                    git(root, "rev-parse", f"feature/totals:{path}"),
                    git(root, "rev-parse", f"HEAD:{path}"),
                )

    @test_level(INTEGRATION_LEVEL)
    def test_rename_from_uncoded_root_is_two_paths(self) -> None:
        with synthetic_repository() as (root, _base, _parent):
            write(root, "docs/learnings/keep-me.md", "# product note\n")
            git(root, "add", "-A")
            git(root, "commit", "-qm", "add source document")
            base = git(root, "rev-parse", "HEAD")
            destination = root / "product/keep-me.md"
            destination.parent.mkdir(parents=True, exist_ok=True)
            (root / "docs/learnings/keep-me.md").rename(destination)
            git(root, "add", "-A")
            git(root, "commit", "-qm", "move product document")
            result = pr_export.plan_export(root, base, "HEAD")
            self.assertEqual(
                [(item["path"], item["reason"]) for item in result["cut"]],
                [
                    (
                        "docs/learnings/keep-me.md",
                        "root named by session-learnings/SKILL.md",
                    )
                ],
            )
            self.assertEqual(
                [(item["path"], item["status"]) for item in result["kept"]],
                [("product/keep-me.md", "A")],
            )

    @test_level(INTEGRATION_LEVEL)
    def test_plan_does_not_change_refs_status_index_or_current_branch(self) -> None:
        with synthetic_repository() as (root, base, _parent):
            add_reading_fixture(root)
            index = index_path(root)
            before = (
                refs(root),
                git(root, "status", "--porcelain"),
                index.read_bytes(),
                git(root, "branch", "--show-current"),
            )
            pr_export.plan_export(root, base, "HEAD")
            after = (
                refs(root),
                git(root, "status", "--porcelain"),
                index.read_bytes(),
                git(root, "branch", "--show-current"),
            )
            self.assertEqual(after, before)

    @test_level(INTEGRATION_LEVEL)
    def test_build_refuses_every_marker_case_insensitively_without_creating_refs(
        self,
    ) -> None:
        with synthetic_repository() as (root, base, _parent):
            add_reading_fixture(root)
            before = refs(root)
            for branch in (
                "codex/export",
                "Claude/x",
                "chatgpt/export",
                "openclaw/export",
            ):
                with self.subTest(branch=branch):
                    status, _stdout, stderr = invoke_build(
                        root, base, branch, message_file(root)
                    )
                    self.assertEqual(status, 2)
                    self.assertEqual("forbidden marker" in stderr, True)
                    self.assertEqual(refs(root), before)

    @test_level(INTEGRATION_LEVEL)
    def test_tool_substring_is_allowed_and_named_marker_still_refuses(self) -> None:
        with synthetic_repository() as (root, base, _parent):
            add_reading_fixture(root)
            message = message_file(root)
            before = refs(root)
            allowed_status, _stdout, allowed_stderr = invoke_build(
                root, base, "feature/toolbar", message
            )
            allowed_refs = refs(root)
            self.assertEqual(allowed_status, 0)
            self.assertEqual(allowed_stderr, "")
            self.assertEqual(
                allowed_refs,
                tuple(sorted((*before, "refs/heads/feature/toolbar"))),
            )

            refused_status, refused_stdout, refused_stderr = invoke_build(
                root, base, "feat/claude-x", message
            )
            self.assertEqual(refused_status, 2)
            self.assertEqual(refused_stdout, "")
            self.assertEqual(
                refused_stderr,
                "refused: branch name contains forbidden marker: claude\n",
            )
            self.assertEqual(refs(root), allowed_refs)

    @test_level(INTEGRATION_LEVEL)
    def test_existing_branch_without_update_refuses_without_writing(self) -> None:
        with synthetic_repository() as (root, base, _parent):
            add_reading_fixture(root)
            git(root, "branch", "feature/totals", base)
            before = refs(root)
            status, _stdout, stderr = invoke_build(
                root, base, "feature/totals", message_file(root)
            )
            self.assertEqual(status, 2)
            self.assertEqual("branch already exists" in stderr, True)
            self.assertEqual(refs(root), before)

    @test_level(INTEGRATION_LEVEL)
    def test_leaky_message_and_marker_report_both_refusals(self) -> None:
        with synthetic_repository() as (root, base, _parent):
            add_reading_fixture(root)
            before = refs(root)
            status, _stdout, stderr = invoke_build(
                root,
                base,
                "Claude/totals",
                message_file(root, "Fix OP-01 from /Users/someone\n"),
            )
            self.assertEqual(status, 2)
            self.assertEqual("forbidden marker" in stderr, True)
            self.assertEqual("commit message contains a leak pattern" in stderr, True)
            self.assertEqual(refs(root), before)

    @test_level(INTEGRATION_LEVEL)
    def test_message_scan_uses_each_content_leak_kind(self) -> None:
        with synthetic_repository() as (root, base, _parent):
            add_reading_fixture(root)
            messages = (
                "Fix CR-01\n",
                "See claude.ai/code/session_abc\n",
                "See .plumbrule/tmp.noindex/run\n",
                "See /Users/person/file\n",
            )
            for index, text in enumerate(messages):
                with self.subTest(index=index):
                    status, _stdout, stderr = invoke_build(
                        root,
                        base,
                        f"feature/message-{index}",
                        message_file(root, text),
                    )
                    self.assertEqual(status, 2)
                    self.assertEqual(
                        "commit message contains a leak pattern" in stderr, True
                    )

    @test_level(INTEGRATION_LEVEL)
    def test_base_must_be_an_ancestor_of_head(self) -> None:
        with synthetic_repository() as (root, base, _parent):
            add_reading_fixture(root)
            tree = git(root, "rev-parse", "HEAD^{tree}")
            unrelated = git(root, "commit-tree", tree, "-m", "unrelated root")
            before = refs(root)
            status, _stdout, stderr = invoke_build(
                root, base, "feature/totals", message_file(root), head=unrelated
            )
            self.assertEqual(status, 2)
            self.assertEqual("base is not an ancestor of head" in stderr, True)
            self.assertEqual(refs(root), before)

    @test_level(INTEGRATION_LEVEL)
    def test_success_builds_only_base_plus_kept_changes_and_preserves_mode(
        self,
    ) -> None:
        with synthetic_repository() as (root, base, _parent):
            add_reading_fixture(root)
            write(root, "bin/run.sh", "#!/bin/sh\necho run\n", mode=0o755)
            git(root, "add", "-A")
            git(root, "commit", "-qm", "add executable")
            git(root, "config", "core.splitIndex", "true")
            index = index_path(root)
            shared_indexes = sorted(
                path.name for path in (root / ".git").glob("sharedindex.*")
            )
            before = (
                git(root, "rev-parse", "HEAD"),
                index.read_bytes(),
                git(root, "status", "--porcelain"),
                git(root, "branch", "--show-current"),
                git(root, "config", "--local", "--list"),
                refs(root),
            )
            status, _stdout, stderr = invoke_build(
                root, base, "feature/totals", message_file(root)
            )
            self.assertEqual(status, 0, stderr)
            after = (
                git(root, "rev-parse", "HEAD"),
                index.read_bytes(),
                git(root, "status", "--porcelain"),
                git(root, "branch", "--show-current"),
                git(root, "config", "--local", "--list"),
            )
            self.assertEqual(after, before[:5])
            self.assertEqual(len(refs(root)), len(before[5]) + 1)
            self.assertEqual(
                sorted(path.name for path in (root / ".git").glob("sharedindex.*")),
                shared_indexes,
            )
            tree_paths = git(
                root, "ls-tree", "-r", "--name-only", "feature/totals"
            ).splitlines()
            self.assertEqual(
                tree_paths,
                [
                    "README.md",
                    "bin/run.sh",
                    "docs/audits/security-audit-2025.md",
                    "src/app.py",
                    "src/clean.py",
                ],
            )
            self.assertEqual(
                git(root, "ls-tree", "feature/totals", "bin/run.sh").split()[0],
                "100755",
            )
            self.assertEqual(
                git(root, "log", "-1", "--format=%B", "feature/totals"),
                "Add order totals",
            )

    @test_level(INTEGRATION_LEVEL)
    def test_update_has_old_tip_as_only_parent_and_missing_update_refuses(self) -> None:
        with synthetic_repository() as (root, base, _parent):
            add_reading_fixture(root, deletion=False)
            status, _stdout, stderr = invoke_build(
                root, base, "feature/totals", message_file(root)
            )
            self.assertEqual(status, 0, stderr)
            old_tip = git(root, "rev-parse", "feature/totals")
            write(root, "src/next.py", "VALUE = 2\n")
            git(root, "add", "-A")
            git(root, "commit", "-qm", "second product change")
            status, _stdout, stderr = invoke_build(
                root,
                base,
                "feature/totals",
                message_file(root),
                "--update",
            )
            self.assertEqual(status, 0, stderr)
            new_tip = git(root, "rev-parse", "feature/totals")
            parents = git(root, "rev-list", "--parents", "-n", "1", new_tip).split()
            self.assertEqual(parents[1:], [old_tip])
            ancestry = subprocess.run(
                [
                    "git",
                    "--no-optional-locks",
                    "-C",
                    str(root),
                    "merge-base",
                    "--is-ancestor",
                    old_tip,
                    new_tip,
                ],
                capture_output=True,
                check=False,
            )
            self.assertEqual(ancestry.returncode, 0)
            missing_status, _stdout, missing_stderr = invoke_build(
                root,
                base,
                "missing/totals",
                message_file(root),
                "--update",
            )
            self.assertEqual(missing_status, 2)
            self.assertEqual(
                "--update requires an existing branch" in missing_stderr, True
            )

    @test_level(INTEGRATION_LEVEL)
    def test_update_requires_base_ancestor_and_refuses_a_concurrent_move(self) -> None:
        with synthetic_repository() as (root, base, _parent):
            add_reading_fixture(root, deletion=False)
            status, _stdout, stderr = invoke_build(
                root, base, "feature/totals", message_file(root)
            )
            self.assertEqual(status, 0, stderr)
            old_tip = git(root, "rev-parse", "feature/totals")
            write(root, "src/concurrent.py", "VALUE = 3\n")
            git(root, "add", "-A")
            git(root, "commit", "-qm", "source update")
            current_tree = git(root, "rev-parse", "HEAD^{tree}")
            concurrent_tip = git(
                root,
                "commit-tree",
                current_tree,
                "-p",
                old_tip,
                "-m",
                "concurrent update",
            )
            original_git = pr_export._git

            def move_branch_then_run(
                git_root: Path,
                *args: str,
                env: dict[str, str] | None = None,
                check: bool = True,
            ) -> subprocess.CompletedProcess[bytes]:
                if args[:1] == ("update-ref",):
                    original_git(
                        git_root,
                        "update-ref",
                        "refs/heads/feature/totals",
                        concurrent_tip,
                        old_tip,
                    )
                return original_git(git_root, *args, env=env, check=check)

            with (
                patch("tools.pr_export._git", side_effect=move_branch_then_run),
                self.assertRaises(pr_export.ExportError),
            ):
                pr_export.build_export(
                    root,
                    base,
                    "HEAD",
                    "feature/totals",
                    message_file(root),
                    True,
                )
            self.assertEqual(git(root, "rev-parse", "feature/totals"), concurrent_tip)

            unrelated_tree = git(root, "rev-parse", "HEAD^{tree}")
            unrelated = git(root, "commit-tree", unrelated_tree, "-m", "unrelated")
            git(root, "branch", "feature/unrelated", unrelated)
            unrelated_status, _stdout, unrelated_stderr = invoke_build(
                root,
                base,
                "feature/unrelated",
                message_file(root),
                "--update",
            )
            self.assertEqual(unrelated_status, 2)
            self.assertEqual(
                "base is not an ancestor of the existing branch" in unrelated_stderr,
                True,
            )

    @test_level(INTEGRATION_LEVEL)
    def test_plan_json_has_exact_lists_and_human_plan_prints_all_three(self) -> None:
        with synthetic_repository() as (root, base, _parent):
            add_reading_fixture(root)
            output, error = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(output), contextlib.redirect_stderr(error):
                status = pr_export.main(
                    ["plan", "--root", str(root), "--base", base, "--json"]
                )
            self.assertEqual(status, 0, error.getvalue())
            self.assertEqual(
                sorted(json.loads(output.getvalue())), ["cut", "kept", "warnings"]
            )
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                status = pr_export.main(["plan", "--root", str(root), "--base", base])
            printed = output.getvalue()
            self.assertEqual(status, 0)
            self.assertEqual(
                all(label in printed for label in ("Cut:", "Kept:", "Warnings:")), True
            )

    @test_level(E2E_LEVEL)
    def test_script_mode_help_works_without_the_repository_on_pythonpath(self) -> None:
        with synthetic_repository() as (root, _base, parent):
            environment = os.environ.copy()
            kept = [
                item
                for item in environment.get("PYTHONPATH", "").split(os.pathsep)
                if item and Path(item).resolve() != ROOT.resolve()
            ]
            if kept:
                environment["PYTHONPATH"] = os.pathsep.join(kept)
            else:
                environment.pop("PYTHONPATH", None)
            result = subprocess.run(
                [sys.executable, str(ROOT / "tools/pr_export.py"), "plan", "--help"],
                cwd=parent,
                env=environment,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual("--json" in result.stdout, True)
            self.assertEqual("--base" in result.stdout, True)
            self.assertEqual((root / ".git").is_dir(), True)


@gate_scope(WHOLE_TREE_SCOPE)
class PrExportSkillAndToolTextTests(unittest.TestCase):
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    @test_level(INTEGRATION_LEVEL)
    def test_uncoded_roots_are_bound_to_their_reader_files(self) -> None:
        with synthetic_repository():
            source = (ROOT / "tools/pr_export.py").read_text(encoding="utf-8")
            owners = {
                "docs/learnings/": "session-learnings/SKILL.md",
                "docs/context/": "learn-project/SKILL.md",
                "docs/specs/": "operator-brief/SKILL.md",
                "docs/handover/": "tools/terminal_recovery.py",
            }
            for prefix, owner in owners.items():
                with self.subTest(prefix=prefix):
                    owner_text = (ROOT / owner).read_text(encoding="utf-8")
                    self.assertEqual(source.count(prefix), 1)
                    self.assertEqual(prefix in owner_text, True)

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    @test_level(INTEGRATION_LEVEL)
    def test_skill_names_the_user_review_and_publish_boundary(self) -> None:
        with synthetic_repository():
            skill_path = ROOT / "pr-export/SKILL.md"
            skill = skill_path.read_text(encoding="utf-8")
            self.assertEqual(skill.startswith("---\nname: pr-export\n"), True)
            self.assertEqual(len(skill.encode("utf-8")) < 8_000, True)
            self.assertEqual(
                "No existing skill prepares this export branch" in skill, True
            )
            self.assertEqual("references/version-display.md" in skill, True)
            self.assertEqual("first line of the printed summary" in skill, True)
            self.assertEqual("references/untrusted-content.md" in skill, True)
            self.assertEqual(
                "every PR or Jira task for a foreign repository" in skill, True
            )
            self.assertEqual(
                "python3 <resolved-toolkit>/tools/pr_export.py summary" in skill, True
            )
            self.assertEqual("summary_refusals" in skill, True)
            self.assertEqual("--body-file" in skill, True)
            review_arguments = [
                line.split("/latest-changes-review ", 1)[1].split("`", 1)[0]
                for line in skill.splitlines()
                if "/latest-changes-review " in line
            ]
            self.assertEqual(review_arguments, ["<branch>"])
            self.assertEqual("## Open at planning" in skill, False)
            self.assertEqual("Never publish" in skill, False)
            self.assertEqual("git push -u origin <branch>" in skill, True)
            self.assertEqual("gh pr create" in skill, True)
            self.assertEqual((skill_path.parent / "references").is_symlink(), True)
            self.assertEqual(
                os.readlink(skill_path.parent / "references"), "../references"
            )
            self.assertEqual("references/artifact-roots.md" in skill, False)
            self.assertEqual("references/change-summary.md" in skill, False)
            self.assertEqual("docs/audits" in skill, False)
            self.assertEqual("docs/impl-guides" in skill, False)
            self.assertEqual(
                "gh pr create --base <base> --head <branch> --body-file <body.md>"
                in skill,
                True,
            )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    @test_level(INTEGRATION_LEVEL)
    def test_tool_contains_no_remote_mutation_subcommands(self) -> None:
        tool = (ROOT / "tools/pr_export.py").read_text(encoding="utf-8")
        forbidden = [
            node.value
            for node in ast.walk(ast.parse(tool))
            if isinstance(node, ast.Constant)
            and isinstance(node.value, str)
            and node.value in {"push", "fetch", "pull", "remote"}
        ]
        self.assertEqual(forbidden, [])


@gate_scope(WHOLE_TREE_SCOPE)
class SummarySkeletonTests(unittest.TestCase):
    @test_level(INTEGRATION_LEVEL)
    def test_skeleton_carries_card_inputs_nonclickable_entry_points_and_no_schema(self):
        guide = (
            "### IMPL-1: Export an invoice\n"
            "**Critical business path:** invoice; class: C — adds a required parameter; "
            "risk: high; callers: app/export.py:88 (form), unknown: partner scripts; "
            "narrowing: no\n"
            "**Not E2E-verified:** no running lane is available\n"
        )
        record = (
            "**Running application:** php app.php\n"
            "**Running-app lane:** absent\n"
            "**CI:** GitHub Actions: `.github/workflows/test.yml`\n\n"
            "## Critical business paths\n"
            "| Path | Entry points | Callers | Flow |\n"
            "|---|---|---|---|\n"
            "| invoice | php cron/export.php (cron) | app/export.py:88 (cron) | money |\n"
        )
        diff = (
            "--- a/app/export.py\n"
            "+++ b/app/export.py\n"
            "@@ -1,1 +1,2 @@\n"
            " def export(request):\n"
            "+    require(request, valuta)\n"
        )
        summary = pr_export.summary_skeleton([guide], diff, record)
        self.assertEqual(
            summary["touches"],
            [
                {
                    "card": "IMPL-1",
                    "paths": ["invoice"],
                    "class": "C",
                    "why": "adds a required parameter",
                    "risk": "high",
                    "callers": ["app/export.py:88 (form)"],
                    "unknown_callers": "partner scripts",
                }
            ],
        )
        self.assertEqual(
            summary["not_e2e"],
            [{"card": "IMPL-1", "reason": "no running lane is available"}],
        )
        self.assertEqual(
            summary["class_inputs"],
            {
                "app/export.py": {
                    "changed_lines": ["+    require(request, valuta)"],
                    "column_types": "column types: no schema file found",
                }
            },
        )
        row = summary["required"][0]
        self.assertEqual(row["kind"], "flow")
        self.assertEqual(
            row["where"], "{{FILL: entry point: php cron/export.php (cron)}}"
        )
        self.assertEqual(row["staging"], "{{STAGING: a confirmed test value}}")
        self.assertEqual(row["vault"], "{{VAULT: the test account or secret location}}")
        self.assertEqual(row["select"], "")
        self.assertEqual(summary["optional"], [])
        self.assertEqual(
            summary["placeholders"],
            [
                *QA_DEPTH_FILL_MARKERS,
                "{{FILL: role}}",
                "{{FILL: entry point: php cron/export.php (cron)}}",
                "{{FILL: action}}",
                "{{FILL: expected result}}",
                STAGING_DEFAULT,
                VAULT_DEFAULT,
            ],
        )

    @test_level(INTEGRATION_LEVEL)
    def test_skeleton_records_each_written_token_once_and_writes_no_angle_token(
        self,
    ) -> None:
        summary = three_entry_skeleton()
        self.assertEqual(
            summary["placeholders"],
            [
                *QA_DEPTH_FILL_MARKERS,
                "{{FILL: role}}",
                "{{FILL: entry point: /invoices/export}}",
                "{{FILL: action}}",
                "{{FILL: expected result}}",
                "{{FILL: entry point: php cron/export.php (cron)}}",
                STAGING_DEFAULT,
                VAULT_DEFAULT,
                "{{FILL: entry point: POST /partner/booking (partner)}}",
            ],
        )
        self.assertEqual(
            [token for token in summary["placeholders"] if "<" in token], []
        )

    @test_level(INTEGRATION_LEVEL)
    def test_changed_paths_without_unified_hunks_still_get_class_inputs(self) -> None:
        summary = pr_export.summary_skeleton([], "", changed_paths=["assets/logo.bin"])
        self.assertEqual(
            summary["class_inputs"],
            {
                "assets/logo.bin": {
                    "changed_lines": [],
                    "column_types": "column types: no schema file found",
                }
            },
        )
        self.assertEqual(
            summary["required"][0]["where"],
            "{{FILL: entry point for assets/logo.bin}}",
        )
        self.assertEqual(
            summary["placeholders"],
            [
                *QA_DEPTH_FILL_MARKERS,
                "{{FILL: role}}",
                "{{FILL: entry point for assets/logo.bin}}",
                "{{FILL: action}}",
                "{{FILL: expected result}}",
            ],
        )


@gate_scope(WHOLE_TREE_SCOPE)
class SummaryRefusalTests(unittest.TestCase):
    def assert_refused(self, summary: dict[str, Any]) -> list[str]:
        refusals = pr_export.summary_refusals(summary)
        self.assertEqual(bool(refusals), True)
        return refusals

    @test_level(INTEGRATION_LEVEL)
    def test_fill_markers_in_a_field_and_a_required_row_are_refused(self) -> None:
        field_marker = filled_summary()
        field_marker["qa_depth"]["why"] = "{{FILL: explain the class}}"
        row_marker = filled_summary()
        row_marker["required"][0]["action"] = "{{FILL: action}}"
        self.assertEqual(
            self.assert_refused(field_marker),
            ["summary.qa_depth.why still contains an unfilled FILL marker"],
        )
        self.assertEqual(
            self.assert_refused(row_marker),
            ["summary.required[0].action still contains an unfilled FILL marker"],
        )

    @test_level(INTEGRATION_LEVEL)
    def test_missing_and_invalid_class_are_refused(self) -> None:
        missing = filled_summary()
        del missing["qa_depth"]["class"]
        invalid = filled_summary()
        invalid["qa_depth"]["class"] = "D"
        self.assertEqual(self.assert_refused(missing), ["class must be A, B or C"])
        self.assertEqual(self.assert_refused(invalid), ["class must be A, B or C"])

    @test_level(INTEGRATION_LEVEL)
    def test_classes_b_and_c_need_usage(self) -> None:
        summary = filled_summary()
        summary["qa_depth"]["usage"] = ""
        self.assertEqual(
            self.assert_refused(summary), ["class C needs a usage reading"]
        )
        summary["qa_depth"]["class"] = "B"
        summary["qa_depth"]["depth"] = "smoke + edges"
        self.assertEqual(
            self.assert_refused(summary), ["class B needs a usage reading"]
        )

    @test_level(INTEGRATION_LEVEL)
    def test_usage_must_be_named_and_depth_must_follow_the_table(self) -> None:
        cases = (
            ("A", "", "full", "class A with usage '' requires depth 'smoke'"),
            (
                "B",
                "active",
                "smoke",
                "class B with usage 'active' requires depth 'smoke + edges'",
            ),
            (
                "C",
                "dormant",
                "full",
                "class C with usage 'dormant' requires depth 'smoke + changed rule'",
            ),
            (
                "C",
                "active",
                "smoke + changed rule",
                "class C with usage 'active' requires depth 'full'",
            ),
        )
        for classification, usage, depth, expected in cases:
            summary = filled_summary()
            summary["qa_depth"].update(
                {"class": classification, "usage": usage, "depth": depth}
            )
            with self.subTest(classification=classification, usage=usage, depth=depth):
                self.assertEqual(self.assert_refused(summary), [expected])
        invalid_usage = filled_summary()
        invalid_usage["qa_depth"]["usage"] = "maybe"
        self.assertEqual(
            self.assert_refused(invalid_usage),
            ["usage must be active, dormant or unknown"],
        )

    @test_level(INTEGRATION_LEVEL)
    def test_no_required_row_is_refused(self) -> None:
        empty = filled_summary()
        empty["required"] = []
        self.assertEqual(
            self.assert_refused(empty), ["at least one Required row is needed"]
        )

    @test_level(INTEGRATION_LEVEL)
    def test_each_recorded_placeholder_left_in_a_cell_is_refused_once(self) -> None:
        for case, index, field, value, token in PLACEHOLDER_CASES:
            summary = filled_summary()
            summary["required"][index][field] = value
            summary["placeholders"] = [token]
            with self.subTest(case=case):
                self.assertEqual(
                    pr_export.summary_refusals(summary),
                    [
                        f"Required[{index}].{field} still contains the placeholder {token!r}"
                    ],
                )

    @test_level(INTEGRATION_LEVEL)
    def test_real_values_pass_under_the_skeletons_own_record(self) -> None:
        placeholders = three_entry_skeleton()["placeholders"]
        for case, field, value in REAL_VALUES:
            summary = filled_summary()
            summary["required"][1][field] = value
            summary["placeholders"] = placeholders
            with self.subTest(case=case):
                self.assertEqual(pr_export.summary_refusals(summary), [])

    @test_level(INTEGRATION_LEVEL)
    def test_without_a_record_only_id_and_the_default_slot_texts_are_refused(
        self,
    ) -> None:
        for case, index, field, value, _token in PLACEHOLDER_CASES:
            summary = filled_summary()
            summary["required"][index][field] = value
            expected = (
                [f"Required[{index}].{field} still contains the placeholder '<id>'"]
                if case in UNRECORDED_ID_CASES
                else []
            )
            with self.subTest(case=case):
                self.assertEqual(pr_export.summary_refusals(summary), expected)
        for case, field, value in REAL_VALUES:
            summary = filled_summary()
            summary["required"][1][field] = value
            expected = (
                [f"Required[1].{field} still contains the placeholder '<id>'"]
                if case == 2
                else []
            )
            with self.subTest(real_value=case):
                self.assertEqual(pr_export.summary_refusals(summary), expected)
        for field, default in (("staging", STAGING_DEFAULT), ("vault", VAULT_DEFAULT)):
            summary = filled_summary()
            summary["required"][1][field] = default
            with self.subTest(field=field):
                self.assertEqual(
                    pr_export.summary_refusals(summary),
                    [f"Required[1].{field} still contains the placeholder {default!r}"],
                )

    @test_level(INTEGRATION_LEVEL)
    def test_a_replaced_token_passes_and_a_left_token_is_refused_in_any_case(
        self,
    ) -> None:
        cases = (
            (["<id>"], "/reservation?id=42", []),
            (
                ["<id>"],
                "/reservation?id=<ID>",
                ["Required[1].where still contains the placeholder '<id>'"],
            ),
            (
                ["<id>"],
                "/reservation/<id>/copy/<id>",
                ["Required[1].where still contains the placeholder '<id>'"],
            ),
            (
                ["<id>", "<code>"],
                "/reservation/<id>?status=<code>",
                [
                    "Required[1].where still contains the placeholder '<id>'",
                    "Required[1].where still contains the placeholder '<code>'",
                ],
            ),
        )
        for placeholders, where, expected in cases:
            summary = filled_summary()
            summary["required"][1]["where"] = where
            summary["placeholders"] = placeholders
            with self.subTest(where=where):
                self.assertEqual(pr_export.summary_refusals(summary), expected)

    @test_level(INTEGRATION_LEVEL)
    def test_an_optional_cell_is_checked_and_a_malformed_record_is_refused(
        self,
    ) -> None:
        summary = filled_summary()
        summary["optional"][0]["action"] = "open invoice <id>"
        summary["placeholders"] = ["<id>"]
        self.assertEqual(
            pr_export.summary_refusals(summary),
            ["Optional[0].action still contains the placeholder '<id>'"],
        )
        for record in ("<id>", None, [], [""], [" "], ["<id>", 3]):
            summary = filled_summary()
            summary["required"][1]["where"] = "/reservation?id=<id>"
            summary["placeholders"] = record
            expected = (
                []
                if record == []
                else ["placeholders must be a list of non-empty strings"]
            )
            with self.subTest(record=record):
                self.assertEqual(pr_export.summary_refusals(summary), expected)

    @test_level(INTEGRATION_LEVEL)
    def test_a_recorded_fill_marker_is_the_fill_rules_single_refusal(self) -> None:
        summary = filled_summary()
        summary["required"][0]["action"] = "{{FILL: action}}"
        summary["placeholders"] = ["{{FILL: action}}"]
        self.assertEqual(
            pr_export.summary_refusals(summary),
            ["summary.required[0].action still contains an unfilled FILL marker"],
        )
        summary["required"][0]["action"] = "{{fill: action}}"
        self.assertEqual(
            pr_export.summary_refusals(summary),
            ["Required[0].action still contains the placeholder '{{FILL: action}}'"],
        )

    @test_level(INTEGRATION_LEVEL)
    def test_a_filled_summary_keeping_the_skeleton_record_passes(self) -> None:
        summary = filled_summary()
        summary["placeholders"] = three_entry_skeleton()["placeholders"]
        self.assertEqual(pr_export.summary_refusals(summary), [])

    @test_level(INTEGRATION_LEVEL)
    def test_staging_or_vault_slots_require_one_read_only_select(self) -> None:
        cases = (
            (None, "Required[1].select is required for staging or vault slots"),
            (
                "UPDATE reservations SET status = 'used'",
                "Required[1].select must be one read-only SELECT",
            ),
            (
                "SELECT id FROM reservations; DELETE FROM invoices",
                "Required[1].select must be one read-only SELECT",
            ),
            (
                "SELECT id FROM reservations FOR UPDATE",
                "Required[1].select must be one read-only SELECT",
            ),
        )
        for query, expected in cases:
            summary = filled_summary()
            if query is None:
                del summary["required"][1]["select"]
            else:
                summary["required"][1]["select"] = query
            with self.subTest(query=query):
                self.assertEqual(self.assert_refused(summary), [expected])

    @test_level(INTEGRATION_LEVEL)
    def test_attack_row_kind_is_refused(self) -> None:
        summary = filled_summary()
        summary["required"][0]["kind"] = "attack"
        self.assertEqual(
            self.assert_refused(summary),
            ["Required[0] kind must be flow, edge, changed-rule or smoke"],
        )

    @test_level(INTEGRATION_LEVEL)
    def test_unspecified_row_kind_uses_the_flow_default(self) -> None:
        summary = filled_summary()
        for section in ("required", "optional"):
            for row in summary[section]:
                row.pop("kind")
        self.assertEqual(pr_export.summary_refusals(summary), [])

    @test_level(INTEGRATION_LEVEL)
    def test_a_usage_and_depth_combinations_from_the_table_pass(self) -> None:
        cases = (
            ("A", None, "smoke"),
            ("B", "active", "smoke + edges"),
            ("C", "unknown", "full"),
            ("C", "dormant", "smoke + changed rule"),
        )
        for classification, usage, depth in cases:
            summary = filled_summary()
            summary["qa_depth"].update(
                {"class": classification, "usage": usage, "depth": depth}
            )
            if usage is None:
                del summary["qa_depth"]["usage"]
            with self.subTest(classification=classification, usage=usage, depth=depth):
                self.assertEqual(pr_export.summary_refusals(summary), [])


@gate_scope(WHOLE_TREE_SCOPE)
class SummaryRenderTests(unittest.TestCase):
    @test_level(INTEGRATION_LEVEL)
    def test_jira_section_is_last_and_contains_only_required_rows(self) -> None:
        body = pr_export.render_summary(filled_summary())
        headings = [line for line in body.splitlines() if line.startswith("#")]
        self.assertEqual(
            headings,
            [
                "## What this touches",
                "## QA depth",
                "### Required",
                "### Optional",
                "## For the Jira task",
            ],
        )
        self.assertEqual(body.count("## For the Jira task"), 1)
        jira = body.split("## For the Jira task", 1)[1]
        self.assertEqual("run one confirmed test invoice" in jira, True)
        self.assertEqual("open the invoice list" in jira, False)
        self.assertEqual(body.count("run one confirmed test invoice"), 2)
        self.assertEqual(
            "Developer prep: 1 row(s) need staging values and a vault entry before QA "
            "(marked {{STAGING}} / {{VAULT}})" in body,
            True,
        )

    @test_level(INTEGRATION_LEVEL)
    def test_empty_touches_and_class_a_render_their_specific_usage_line(self) -> None:
        summary = filled_summary()
        summary["touches"] = []
        summary["not_e2e"] = []
        summary["required"] = [summary["required"][0]]
        summary["optional"] = []
        summary["qa_depth"].update({"class": "A", "depth": "smoke"})
        del summary["qa_depth"]["usage"]
        body = pr_export.render_summary(summary)
        self.assertEqual(
            "- No business paths are named in the guide cards." in body, True
        )
        self.assertEqual("Usage: not needed for A" in body, True)

    @test_level(INTEGRATION_LEVEL)
    def test_string_touches_render_for_summary_records_without_card_detail(
        self,
    ) -> None:
        summary = filled_summary()
        summary["touches"] = ["invoice (risk high) from IMPL-1"]
        summary.pop("not_e2e")
        body = pr_export.render_summary(summary)
        self.assertEqual(
            "- invoice (risk high) from IMPL-1" in body,
            True,
        )


@gate_scope(WHOLE_TREE_SCOPE)
class SummarySubcommandTests(unittest.TestCase):
    @test_level(E2E_LEVEL)
    def test_subcommands_build_validate_and_write_a_real_body(self) -> None:
        with synthetic_repository() as (root, _initial_base, parent):
            write(
                root,
                "docs/impl-guides/guide.md",
                "# Guide\n\n### IMPL-1: Recalculate invoice amounts\n"
                "**Critical business path:** invoice; class: C — changes the amount; "
                "risk: high; callers: app/export.py:1 (cron); narrowing: no\n"
                "**Not E2E-verified:** the worker has no running app\n",
            )
            write(
                root,
                "docs/plumbrule/critical-paths.md",
                "**Running application:** php app.php\n"
                "**Running-app lane:** absent\n"
                "**CI:** GitHub Actions: `.github/workflows/test.yml`\n\n"
                "## Critical business paths\n"
                "| Path | Entry points | Callers | Flow |\n"
                "|---|---|---|---|\n"
                "| invoice | php cron/export.php (cron) | app/export.py:1 (cron) | money |\n",
            )
            write(
                root,
                "schema.sql",
                "CREATE TABLE invoices (\n"
                "  invoice_id INTEGER NOT NULL,\n"
                "  amount DECIMAL(12,2) NOT NULL,\n"
                "  created_at TIMESTAMP\n"
                ");\n",
            )
            write(
                root,
                "app/export.py",
                "def export(invoice):\n    return invoice['amount']\n",
            )
            git(root, "add", "-A")
            git(root, "commit", "-qm", "summary fixture")
            base = git(root, "rev-parse", "HEAD")
            write(
                root,
                "app/export.py",
                "def export(invoice):\n    return invoice['amount'] * 100\n",
            )
            git(root, "add", "--", "app/export.py")
            git(root, "commit", "-qm", "change invoice amount")
            head = git(root, "rev-parse", "HEAD")
            script = ROOT / "tools/pr_export.py"
            command = [
                sys.executable,
                str(script),
                "summary",
                "--root",
                str(root),
                "--base",
                base,
                "--head",
                head,
                "--guide",
                "docs/impl-guides/guide.md",
            ]
            result = subprocess.run(
                command,
                cwd=parent,
                env=script_environment(),
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            reference = (ROOT / "references/change-summary.md").read_text(
                encoding="utf-8"
            )
            self.assertEqual(result.stdout.endswith(reference), True)
            skeleton_text = result.stdout[: -len(reference)].strip()
            skeleton = json.loads(skeleton_text)
            self.assertEqual(skeleton["touches"][0]["paths"], ["invoice"])
            self.assertEqual(
                skeleton["class_inputs"]["app/export.py"]["column_types"],
                ["amount: DECIMAL(12,2) (schema.sql:3)"],
            )
            self.assertEqual(
                skeleton["required"][0]["where"],
                "{{FILL: entry point: php cron/export.php (cron)}}",
            )
            self.assertEqual(skeleton["required"][0]["select"], "")
            self.assertEqual(
                skeleton["placeholders"],
                [
                    *QA_DEPTH_FILL_MARKERS,
                    "{{FILL: role}}",
                    "{{FILL: entry point: php cron/export.php (cron)}}",
                    "{{FILL: action}}",
                    "{{FILL: expected result}}",
                    STAGING_DEFAULT,
                    VAULT_DEFAULT,
                ],
            )

            skeleton_path = parent / "summary.json"
            skeleton_path.write_text(json.dumps(skeleton), encoding="utf-8")
            body_path = parent / "body.md"
            unfilled = subprocess.run(
                [
                    sys.executable,
                    str(script),
                    "summary",
                    "--filled",
                    str(skeleton_path),
                    "--body-file",
                    str(body_path),
                ],
                cwd=parent,
                env=script_environment(),
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(unfilled.returncode, 2)

            filled = copy.deepcopy(skeleton)
            filled["qa_depth"].update(
                {
                    "class": "C",
                    "why": "the change alters a money amount",
                    "usage": "active",
                    "usage_source": "read-only 90-day operator query",
                    "depth": "full",
                }
            )
            row = filled["required"][0]
            row.update(
                {
                    "role": "Operations",
                    "where": "the invoice export cron",
                    "action": "export confirmed invoice 42",
                    "expected": "invoice 42 is exported once",
                    "staging": "invoice 42",
                    "vault": "the QA invoice account",
                    "select": "SELECT id FROM invoices WHERE id = 42",
                }
            )
            filled_path = parent / "filled-summary.json"
            filled_path.write_text(json.dumps(filled), encoding="utf-8")
            rendered = subprocess.run(
                [
                    sys.executable,
                    str(script),
                    "summary",
                    "--filled",
                    str(filled_path),
                    "--body-file",
                    str(body_path),
                ],
                cwd=parent,
                env=script_environment(),
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(filled["placeholders"], skeleton["placeholders"])
            self.assertEqual(rendered.returncode, 0, rendered.stderr)
            body = body_path.read_text(encoding="utf-8")
            self.assertEqual(body, pr_export.render_summary(filled))
            self.assertEqual(
                [
                    text
                    for text in ["placeholders", *filled["placeholders"]]
                    if text in body
                ],
                [],
            )
