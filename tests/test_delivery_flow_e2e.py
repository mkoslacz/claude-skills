"""Drive the public delivery commands against disposable fixture repositories.

All writer and verifier evidence is generated locally; no runtime agent is launched.
"""

from __future__ import annotations

import contextlib
import functools
import hashlib
import io
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any, NamedTuple
from unittest.mock import patch

from tests.claude_model_fixture import write_cache
from tests.gate_scope import PROSE_CONTRACT_SUBJECT, assertion_subject
from tests.artifact_layout import identity
from tools import (
    context_packet,
    claude_models,
    evidence_retention,
    gate_depth,
    implementation_authorship,
    report_preflight,
    round_close,
    round_evidence,
    wave_driver,
)

ROOT = Path(__file__).resolve().parents[1]


def fixture_parent() -> Path:
    """Keep long-running fixtures out of checkout status and format sweeps."""
    return evidence_retention.provision_kind(ROOT, "scratch")


# The legacy-layout paths; a fixture class moves them under its own artifact root.
SOURCE = "docs/audits/fixture-e2e-findings.md"
CODE_REVIEW_SOURCE = "docs/audits/fixture-e2e-code-review.md"
GUIDE = "docs/impl-guides/fixture-e2e-impl-guide-20261024-0000.md"
GOAL = "docs/impl-guides/fixture-e2e-impl-guide-20261024-0000-goal.md"
PLAN = "docs/impl-guides/review-cycle-fixture-e2e-20261024-0000.md"
IMPLEMENTATION_REPORT = "docs/impl-guides/fixture-e2e-impl-report-20261024-0100.md"
VERIFICATION_REPORT = "docs/impl-guides/fixture-e2e-impl-guide-20261024-0000-verify-report-20261024-0200.md"
STEP_LOG = "PLUMBRULE_E2E_STEP_LOG"
LEGACY_ROOT = "docs/"
LAYOUT_NEW_ROOT = "docs/plumbrule/"


def rooted(artifact_root: str, legacy: str) -> str:
    """Move one legacy `docs/…` path under ``artifact_root``.

    Under ``PLUMBRULE_TEST_ARTIFACT_LAYOUT=new`` the import hook has already spelled the
    module's constants under ``docs/plumbrule/``, so a sibling that roots there again
    folds that prefix first instead of doubling it.
    """
    if artifact_root == LEGACY_ROOT:
        return legacy
    return artifact_root + legacy.removeprefix(LAYOUT_NEW_ROOT).removeprefix(
        LEGACY_ROOT
    )


def alias(artifact_root: str, physical: str) -> str:
    """The canonical `docs/…` ref `finding_guard open` prints for ``physical``."""
    return LEGACY_ROOT + physical.removeprefix(artifact_root)


def reading(source: str, finding: str = "OP-01") -> str:
    return f"`{source}#{finding}` — From the repository root: `python3 -c \"print('fixture')\"`"


READING = reading(SOURCE)


class FixtureCard(NamedTuple):
    """One card of a fixture package: its id, the finding it plans, wave and file."""

    card: str
    finding: str
    wave: int
    file: str


# Today's package: each OP planned by one card, one card per wave.
TWO_CARD_PACKAGE = (
    FixtureCard("IMPL-1", "OP-01", 1, "src/a.py"),
    FixtureCard("IMPL-2", "OP-02", 2, "src/b.py"),
)
ORDINALS = ("first", "second", "third", "fourth")


def package_source(artifact_root: str, cards: tuple[FixtureCard, ...]) -> str:
    """The package's one source report: code review for `CR-` findings."""
    code_review = cards[0].finding.startswith("CR-")
    if any(card.finding.startswith("CR-") != code_review for card in cards):
        raise ValueError("a fixture package plans findings of one report")
    return rooted(artifact_root, CODE_REVIEW_SOURCE if code_review else SOURCE)


def child_environment(environment: dict[str, str] | None) -> dict[str, str]:
    """A toolkit child's environment, without the toolkit root on `PYTHONPATH`.

    Each entry is resolved before the comparison, so `/var/…` and `/private/var/…`
    spellings of the root are one path; every other entry and variable is kept.
    """
    child = dict(os.environ if environment is None else environment)
    root = ROOT.resolve()
    kept = [
        entry
        for entry in child.get("PYTHONPATH", "").split(os.pathsep)
        if entry and Path(entry).resolve() != root
    ]
    if kept:
        child["PYTHONPATH"] = os.pathsep.join(kept)
    else:
        child.pop("PYTHONPATH", None)
    child.pop("TMUX", None)
    child.pop("TMUX_PANE", None)
    return child


def git(root: Path, *args: str) -> str:
    completed = subprocess.run(
        ["git", "-C", str(root), *args],
        env=child_environment(None),
        capture_output=True,
        text=True,
        check=False,
    )
    if completed.returncode:
        raise AssertionError(completed.stderr.strip() or completed.stdout.strip())
    return completed.stdout.strip()


def _new_status_lines(before: str, after: str) -> set[str]:
    return set(after.splitlines()) - set(before.splitlines())


def _published_role(arguments: list[str], cwd: Path) -> str | None:
    """The lifecycle role a `round_close.py report` call publishes, else None.

    Mechanical facts name their role; v1 implementation facts carry no schema.
    """
    if arguments[:1] != ["report"] or "--facts" not in arguments:
        return None
    facts = json.loads(
        (cwd / arguments[arguments.index("--facts") + 1]).read_text(encoding="utf-8")
    )
    if facts.get("schema") == report_preflight.SCHEMA:
        return str(facts.get("role"))
    return "implementation"


def run_toolkit_step(
    case: unittest.TestCase | None,
    path: str,
    step: str,
    script: str,
    arguments: list[str],
    *,
    cwd: Path,
    refusal: tuple[int, str] | None = None,
    environment: dict[str, str] | None = None,
    expected_status: str = "ok",
) -> dict[str, Any]:
    argv = [sys.executable, str(ROOT / "tools" / script), *arguments]
    completed = subprocess.run(
        argv,
        cwd=cwd,
        env=child_environment(environment),
        capture_output=True,
        text=True,
        check=False,
    )
    stderr_lines = (completed.stderr or "").strip().splitlines()
    last_stderr = stderr_lines[-1] if stderr_lines else ""
    outcome = "ok"
    if refusal is None:
        expected_exit = 1 if expected_status in {"partial", "failed"} else 0
        if completed.returncode != expected_exit:
            message = (
                f"{path}/{step}: expected exit {expected_exit}, "
                f"got {completed.returncode}; "
                f"{last_stderr or completed.stdout.strip()}"
            )
            if case is None:
                raise AssertionError(message)
            case.fail(message)
        try:
            payload = json.loads(completed.stdout)
        except ValueError as error:
            message = f"{path}/{step}: expected JSON result; {error}; {last_stderr}"
            if case is None:
                raise AssertionError(message) from error
            case.fail(message)
        if not isinstance(payload, dict):
            message = f"{path}/{step}: expected a JSON object; {last_stderr}"
            if case is None:
                raise AssertionError(message)
            case.fail(message)
        actual_status = payload.get("status")
        if actual_status not in (None, expected_status) or (
            expected_status != "ok" and actual_status != expected_status
        ):
            message = (
                f"{path}/{step}: expected status={expected_status!r}, "
                f"got {actual_status!r}; {last_stderr}"
            )
            if case is None:
                raise AssertionError(message)
            case.fail(message)
    else:
        expected_exit, expected_text = refusal
        if (
            completed.returncode != expected_exit
            or expected_text not in completed.stderr
        ):
            message = (
                f"{path}/{step}: expected documented refusal exit {expected_exit} "
                f"containing {expected_text!r}; got {completed.returncode}; {last_stderr}"
            )
            if case is None:
                raise AssertionError(message)
            case.fail(message)
        outcome = "documented-refusal"
        try:
            payload = json.loads(completed.stdout)
        except ValueError:
            payload = {"refusal": completed.stderr.strip()}

    log_step(path, step, script, argv, completed.returncode, outcome, cwd)
    return payload


def log_step(
    path: str,
    step: str,
    script: str,
    argv: list[str],
    exit_code: int,
    outcome: str,
    cwd: Path,
) -> None:
    """Append one chain step to the step log, as the census reads it."""
    log_path = os.environ.get(STEP_LOG)
    if log_path and script in {"wave_driver.py", "round_close.py"}:
        target = Path(log_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("a", encoding="utf-8") as stream:
            stream.write(
                json.dumps(
                    {
                        "path": path,
                        "step": step,
                        "argv": argv,
                        "exit": exit_code,
                        "outcome": outcome,
                        "role": _published_role(argv[2:], cwd),
                    },
                    sort_keys=True,
                )
                + "\n"
            )


def _restore_environment(name: str, value: str | None) -> None:
    if value is None:
        os.environ.pop(name, None)
    else:
        os.environ[name] = value


def _step_records(log: Path) -> list[dict[str, Any]]:
    if not log.exists():
        return []
    return [
        json.loads(line)
        for line in log.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def _forward_steps(log: Path, outer: str | None) -> None:
    """Append a fixture-owned step log to the caller's `PLUMBRULE_E2E_STEP_LOG`."""
    if outer is None or not log.exists():
        return
    with Path(outer).open("a", encoding="utf-8") as stream:
        stream.write(log.read_text(encoding="utf-8"))


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _fixture_package(
    root: Path, artifact_root: str, cards: tuple[FixtureCard, ...]
) -> None:
    source_path = package_source(artifact_root, cards)
    guide_path = rooted(artifact_root, GUIDE)
    goal_path = rooted(artifact_root, GOAL)
    plan_path = rooted(artifact_root, PLAN)
    guide_identity = (
        f"**Goal doc:** `{goal_path}`\n"
        f"**First guide:** `{guide_path}`\n"
        f"**Parent cycle:** `{plan_path}`\n"
        "**Severity floor:** medium\n"
        "**Start profile:** default\n"
    )
    findings = list(dict.fromkeys(card.finding for card in cards))
    finding_rows = "".join(
        f"| {finding} | medium | Deliver the {ORDINALS[index]} fixture product change. |\n"
        for index, finding in enumerate(findings)
    )
    title = "Operator findings"
    findings_table = f"""| ID | Severity | Description |
|---|---|---|
{finding_rows}"""
    if findings[0].startswith("CR-"):
        title = "Code review"
        # A code-review row declares its finding class (`references/finding-class.md`).
        findings_table = (
            "| ID | Area | Severity | Location | Problem | Recommendation |\n"
        )
        findings_table += "|---|---|---|---|---|---|\n" + "".join(
            f"| {finding} | 1 | medium | `src/` | The {ORDINALS[index]} fixture "
            "product change is missing. First found by: review — reviewer. "
            "Class: singular — one synthetic fixture "
            f"subject | Deliver the {ORDINALS[index]} fixture product change. |\n"
            for index, finding in enumerate(findings)
        )
    effect_rows = "".join(
        f"| `{source_path}#{finding}` | {ORDINALS[index]} fixture output "
        "| `python3 -c \"print('fixture')\"` | absent |\n"
        for index, finding in enumerate(findings)
    )
    source = f"""# {title} — fixture

## Findings

{findings_table}
## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
{effect_rows}
## Handoff
- Source: `operator request`
- Scope: {", ".join(f"`{finding}`" for finding in findings)}
- State: `reviewed`
- Evidence: `fixture`
- Next: `/impl-guide {source_path}`
"""
    card_sections = "".join(
        f"""### {card.card}: Write the {ORDINALS[index]} fixture product file

**Source:** `{source_path}#{card.finding}`
**Wave:** {card.wave}
**Reasoning tier:** standard

#### What to do

Create the {ORDINALS[index]} fixture product file.

#### Scope
- Files: `{card.file}`
- New files: none
- Dependencies: none

#### Reading at guide time

{reading(source_path, findings[0])}

Value at emission: absent

"""
        for index, card in enumerate(cards)
    )
    waves = sorted({card.wave for card in cards})
    plan_sections = "".join(
        (
            "### Guide execution wave 1 (parallel)\n"
            if wave == 1
            else f"### Guide execution wave {wave} (after wave {wave - 1})\n"
        )
        + "".join(
            f"- **Agent {index + 1} — Workstream {chr(ord('A') + index)}: fixture "
            f"{ORDINALS[index]}** — {card.card} — files: `{card.file}` — "
            "complexity: S — reasoning: standard\n"
            for index, card in enumerate(cards)
            if card.wave == wave
        )
        + "\n"
        for wave in waves
    )
    guide = f"""# Implementation guide — fixture delivery flow

{guide_identity}

{card_sections}## Execution plan

{plan_sections}## Handoff
- Source: `{source_path}`
- Scope: {", ".join(f"`{source_path}#{finding}`" for finding in findings)}
- State: `planned`
- Evidence: `fixture package`
- Next: `/start-impl {guide_path}`
"""
    goal = f"""# Goal — fixture delivery flow

{guide_identity}
**Source reports:** `{source_path}`
**Round bound:** 2

## Business acceptance criteria

| ID | Criterion | How to verify |
|---|---|---|
| BC-1 | Fixture source exists. | Read the committed source report. |
"""
    plan = f"""# Cycle plan — fixture delivery flow

{guide_identity}
**Round bound:** 2
**Execution mode:** run
"""
    for relative, text in (
        (source_path, source),
        (guide_path, guide),
        (goal_path, goal),
        (plan_path, plan),
        *((card.file, f"VALUE = 'base-{Path(card.file).stem}'\n") for card in cards),
    ):
        _write(root / relative, text)


def _package_facts(
    root: Path, artifact_root: str, cards: tuple[FixtureCard, ...]
) -> dict[str, Any]:
    """Package facts as `impl-guide` writes them: canonical finding refs (v142).

    Under `docs/plumbrule/` the open refs carry the `docs/audits/…` alias
    `finding_guard open` prints; every other pointer names the physical file.
    """
    source = package_source(artifact_root, cards)
    guide = rooted(artifact_root, GUIDE)
    goal = rooted(artifact_root, GOAL)
    canonical = alias(artifact_root, source)
    target_findings = [
        f"{canonical}#{finding}"
        for finding in dict.fromkeys(card.finding for card in cards)
    ]
    card_refs = [f"{guide}#{card.card}" for card in cards]
    return {
        "pointers": {
            "root_sources": [source],
            "work_source": source,
            "closure_guide": guide,
            "current_guide": guide,
            "severity_floor": "medium",
            "round_bound": 2,
            "target_open_refs": target_findings,
            "global_open_set": target_findings,
        },
        "terminal_context": {
            "goal_doc": goal,
            "goal_sha256": hashlib.sha256((root / goal).read_bytes()).hexdigest(),
            "first_guide": guide,
            "parent_cycle": rooted(artifact_root, PLAN),
            "entry_guide": guide,
            "severity_floor": "medium",
            "start_profile": "default",
            "business_criterion_ids": ["BC-1"],
        },
        "target_cards": card_refs,
        "target_findings": target_findings,
        "attempted_cards": card_refs,
    }


class FixtureResidueTests(unittest.TestCase):
    def test_a_killed_runs_fixture_residue_leaves_the_checkout_clean(self) -> None:
        before = git(ROOT, "status", "--porcelain", "--untracked-files=all")
        residue = Path(
            tempfile.mkdtemp(prefix=".plumbrule-delivery-flow-", dir=fixture_parent())
        )
        try:
            (residue / "unformatted.py").write_text("value=1\n", encoding="utf-8")
            after = git(ROOT, "status", "--porcelain", "--untracked-files=all")
        finally:
            shutil.rmtree(residue)

        self.assertEqual(_new_status_lines(before, after), set())


class DeliveryFlowFixture(unittest.TestCase):
    """One base package, then an independent shared clone for each scenario.

    The slow shard reaches this fixture through the module by attribute. A class
    picks its layout with ``artifact_root`` and its card graph with
    ``package_cards``; every helper reads the paths both derive.
    """

    artifact_root = LEGACY_ROOT
    package_cards: tuple[FixtureCard, ...] = TWO_CARD_PACKAGE

    # Properties read the module constants at call time, so a test patching
    # `GUIDE` still redirects every helper it calls.
    @property
    def source(self) -> str:
        return package_source(self.artifact_root, self.package_cards)

    @property
    def guide(self) -> str:
        return rooted(self.artifact_root, GUIDE)

    @property
    def goal(self) -> str:
        return rooted(self.artifact_root, GOAL)

    @property
    def plan(self) -> str:
        return rooted(self.artifact_root, PLAN)

    @property
    def reading(self) -> str:
        return reading(self.source, self.package_cards[0].finding)

    @classmethod
    def setUpClass(cls) -> None:
        if shutil.which("git") is None:
            raise unittest.SkipTest("the delivery flow drives real git")
        if cls.__module__ not in gate_depth.members_for_depth("full", ROOT):
            raise AssertionError("delivery-flow module is absent from the full gate")
        cls.source_status = git(ROOT, "status", "--porcelain")
        cls._temporary = tempfile.TemporaryDirectory(
            prefix=".plumbrule-delivery-flow-", dir=fixture_parent()
        )
        cls.temporary_root = Path(cls._temporary.name)
        cls.fixture_runtime = cls.temporary_root / "fixture-runtime"
        cls.fixture_runtime.write_text(
            f"#!{sys.executable}\n"
            + "import json, pathlib, sys\n"
            + "if sys.argv[1:] == ['--version']:\n"
            + "    print('codex-cli 0.159.2')\n"
            + "    raise SystemExit(0)\n"
            + "if sys.argv[1:] != ['app-server', '--listen', 'stdio://']:\n"
            + "    raise SystemExit(2)\n"
            + "catalogue = pathlib.Path(__file__).with_name('catalogue.json')\n"
            + "for line in sys.stdin:\n"
            + "    message = json.loads(line)\n"
            + "    if 'id' not in message:\n"
            + "        continue\n"
            + "    if message['method'] == 'initialize':\n"
            + "        result = {'userAgent': 'codex/0.159.2'}\n"
            + "    elif message['method'] == 'model/list':\n"
            + "        result = json.loads(catalogue.read_text())\n"
            + "    else:\n"
            + "        raise SystemExit(3)\n"
            + "    print(json.dumps({'id': message['id'], 'result': result}), flush=True)\n",
            encoding="utf-8",
        )
        cls.fixture_runtime.chmod(0o755)
        efforts = ["low", "medium", "high", "xhigh", "max", "ultra"]
        cls.codex_catalogue = cls.temporary_root / "catalogue.json"
        cls.codex_catalogue.write_text(
            json.dumps(
                {
                    "data": [
                        {
                            "model": model,
                            "supportedReasoningEfforts": [
                                {"reasoningEffort": effort} for effort in efforts
                            ],
                        }
                        for model in (
                            "gpt-6.3-astra",
                            "gpt-6.2-sol",
                            "gpt-6.1-terra",
                            "gpt-6-astra",
                            "gpt-6.1-sol",
                            "gpt-6-sol",
                            "gpt-6-luna",
                            "gpt-5.6-sol",
                            "gpt-5.6-terra",
                            "gpt-5.6-luna",
                            "gpt-5.5",
                            "gpt-5.4-mini",
                            "gpt-5.3-codex-spark",
                        )
                    ],
                    "nextCursor": None,
                }
            ),
            encoding="utf-8",
        )
        cls.base_repository = cls.temporary_root / "base-repository"
        cls.claude_catalogue = write_cache(cls.temporary_root / "claude-catalogue.json")
        cls.records_base = cls.temporary_root / "records"
        cls.budget_file = cls.temporary_root / "execution-budget.json"
        cls.parent_record = cls.temporary_root / "native-parent.jsonl"
        cls.native_children = cls.temporary_root / "native-children"
        cls.native_children.mkdir()
        cls.parent_record.write_text(
            json.dumps(
                {
                    "type": "session_meta",
                    "timestamp": datetime.now(UTC).isoformat(),
                    "payload": {
                        "id": "fixture-parent",
                        "cwd": str(cls.base_repository),
                    },
                }
            )
            + "\n",
            encoding="utf-8",
        )
        from tools import codex_native

        cls.native_capabilities = cls.temporary_root / "native-capabilities.json"
        cls.native_capabilities.write_text(
            json.dumps(
                {
                    "schema": codex_native.SCHEMA,
                    "tool": codex_native.TOOL,
                    "selectors": ["model", "reasoning_effort"],
                    "fork_turns": "none",
                    "evidence": "parent-call-and-child-rollout",
                    "parent_record": str(cls.parent_record),
                    "child_records": str(cls.native_children),
                    "models": {"gpt-6.2-sol": ["low", "medium"]},
                }
            ),
            encoding="utf-8",
        )
        _fixture_package(cls.base_repository, cls.artifact_root, cls.package_cards)
        git(cls.base_repository, "init", "--quiet", "--initial-branch", "main")
        git(cls.base_repository, "config", "user.email", "fixture@example.com")
        git(cls.base_repository, "config", "user.name", "Fixture")
        git(cls.base_repository, "add", "--all", "--")
        git(cls.base_repository, "commit", "--quiet", "--message", "fixture package")
        facts = cls.temporary_root / "package-facts.json"
        facts.write_text(
            json.dumps(
                _package_facts(
                    cls.base_repository, cls.artifact_root, cls.package_cards
                )
            ),
            encoding="utf-8",
        )
        # The class's own step log: what setUpClass runs counts for each cell.
        cls.outer_step_log = os.environ.get(STEP_LOG)
        cls.addClassCleanup(_restore_environment, STEP_LOG, cls.outer_step_log)
        cls.class_step_log = cls.temporary_root / "class-steps.jsonl"
        os.environ[STEP_LOG] = str(cls.class_step_log)
        cls.package_preflight = run_toolkit_step(
            None,
            "fixture",
            "package-preflight",
            "round_close.py",
            ["package-preflight", "--facts", str(facts)],
            cwd=cls.base_repository,
        )
        package = run_toolkit_step(
            None,
            "fixture",
            "ledger-init",
            "round_close.py",
            [
                "ledger-init",
                "--root",
                str(cls.base_repository),
                "--facts",
                str(facts),
            ],
            cwd=cls.base_repository,
        )
        cls.package_admission = package["admission"]
        cls.ledger = package["ledger"]
        cls.initial_snapshot = package["snapshot"]
        git(cls.base_repository, "add", "--all", "--")
        git(
            cls.base_repository, "commit", "--quiet", "--message", "fixture live ledger"
        )
        cls.base_head = git(cls.base_repository, "rev-parse", "HEAD")
        cls.budget_file.write_text(
            json.dumps(
                {
                    "record": cls.ledger,
                    "feedback": "initial",
                    "kind": "planned",
                    "cycle": 0,
                    "dispatch": "fixture-base",
                }
            ),
            encoding="utf-8",
        )

    @classmethod
    def tearDownClass(cls) -> None:
        _forward_steps(cls.class_step_log, cls.outer_step_log)
        cls._temporary.cleanup()
        current_status = git(ROOT, "status", "--porcelain")
        new_status_lines = _new_status_lines(cls.source_status, current_status)
        if new_status_lines:
            raise AssertionError(
                "fixture run changed toolkit checkout status: "
                f"new={sorted(new_status_lines)!r}; "
                f"before={cls.source_status!r}; after={current_status!r}"
            )

    def setUp(self) -> None:
        self.directory = self.temporary_root / self._testMethodName
        self.directory.mkdir()
        self.repository_temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.repository_temporary.cleanup)
        self.root = (Path(self.repository_temporary.name) / "repository").resolve()
        subprocess.run(
            [
                "git",
                "clone",
                "--shared",
                "--quiet",
                str(self.base_repository),
                str(self.root),
            ],
            env=child_environment(None),
            check=True,
            capture_output=True,
            text=True,
        )
        git(self.root, "config", "user.email", "fixture@example.com")
        git(self.root, "config", "user.name", "Fixture")
        self.records = self.directory / "records"
        self.records.mkdir()
        child_env_patch = patch.dict(os.environ, child_environment(None), clear=True)
        child_env_patch.start()
        self.addCleanup(child_env_patch.stop)
        self.test_step_log = self.directory / "chain-steps.jsonl"
        os.environ[STEP_LOG] = str(self.test_step_log)
        self.addCleanup(self._close_test_step_log)
        self.addCleanup(self._chain_self_check)
        self.initial_snapshot_path = self.root / self.initial_snapshot
        self.parent_record = self.directory / "native-parent.jsonl"
        self.parent_record.write_text(
            json.dumps(
                {
                    "type": "session_meta",
                    "timestamp": datetime.now(UTC).isoformat(),
                    "payload": {"id": "fixture-parent", "cwd": str(self.root)},
                }
            )
            + "\n",
            encoding="utf-8",
        )
        self.native_children = self.directory / "native-children"
        self.native_children.mkdir()
        self.native_capabilities = self.directory / "native-capabilities.json"
        self.native_capabilities.write_text(
            json.dumps(
                {
                    "schema": "codex-native-capabilities-v1",
                    "tool": "collaboration.spawn_agent",
                    "selectors": ["model", "reasoning_effort"],
                    "fork_turns": "none",
                    "evidence": "parent-call-and-child-rollout",
                    "parent_record": str(self.parent_record),
                    "child_records": str(self.native_children),
                    "models": {"gpt-6.2-sol": ["low", "medium"]},
                }
            ),
            encoding="utf-8",
        )

    def _close_test_step_log(self) -> None:
        os.environ[STEP_LOG] = str(self.class_step_log)
        _forward_steps(self.test_step_log, self.outer_step_log)

    def _chain_self_check(self) -> None:
        """Refuse a declared chain cell whose logs miss one of its declared steps."""
        from tests import test_consumer_chain_e2e as chain

        failure = chain.census_failure(
            self.id(),
            _step_records(self.class_step_log) + _step_records(self.test_step_log),
        )
        if failure is not None:
            self.fail(failure)

    def step(
        self,
        path: str,
        step: str,
        script: str,
        *arguments: str,
        refusal: tuple[int, str] | None = None,
        environment: dict[str, str] | None = None,
        expected_status: str = "ok",
    ) -> dict[str, Any]:
        return run_toolkit_step(
            self,
            path,
            step,
            script,
            list(arguments),
            cwd=self.root,
            refusal=refusal,
            environment=environment,
            expected_status=expected_status,
        )

    def prepare(
        self,
        path: str,
        run_id: str,
        *,
        wave: int = 1,
        cards: str | None = None,
        guide: str | None = None,
        verification: str | None = None,
        measurement_repairs: str | None = None,
        environment: dict[str, str] | None = None,
        attempt_context: Path | None = None,
        abandons: dict[str, str] | None = None,
        refusal: tuple[int, str] | None = None,
    ) -> dict[str, Any]:
        budget = self.directory / f"{run_id}-execution-budget.json"
        repair = verification is not None
        budget.write_text(
            json.dumps(
                {
                    "record": self.ledger,
                    "feedback": verification or "initial",
                    "kind": "repair" if repair else "planned",
                    "cycle": 1 if repair else 0,
                    "dispatch": run_id,
                    **({"abandons": abandons} if abandons else {}),
                }
            ),
            encoding="utf-8",
        )
        args = [
            "prepare",
            guide or self.guide,
            str(wave),
            git(self.root, "rev-parse", "HEAD"),
            "--root",
            str(self.root),
            "--records-root",
            str(self.records),
            "--run-id",
            run_id,
            "--toolkit",
            str(ROOT),
            "--execution-budget",
            str(budget),
            "--claude-catalogue",
            str(self.claude_catalogue),
            "--install-command",
            "none",
            "--json",
        ]
        if getattr(self, "_native_prepare", False):
            args.remove("--claude-catalogue")
            args.remove(str(self.claude_catalogue))
            args.extend(["--native-capabilities", str(self.native_capabilities)])
        if getattr(self, "_workflow_prepare", False):
            args.extend(
                [
                    "--executor-choice",
                    "docs/cycle-state/fixture-executor-decisions.md#E-01",
                    "--cycle-invocation",
                    "claude-code:00000000-0000-4000-8000-000000000001",
                    "--orchestrator-runtime",
                    "claude-code",
                ]
            )
        if cards is not None:
            args.extend(["--cards", cards])
        if verification is not None:
            args.extend(["--verification", verification])
        if measurement_repairs is not None:
            args.extend(["--measurement-repairs", measurement_repairs])
        if attempt_context is not None:
            args.extend(["--attempt-context", str(attempt_context)])
        if getattr(self, "_workflow_prepare", False):
            return self.historical_prepare(path, args, environment)
        return self.step(
            path,
            "prepare",
            "wave_driver.py",
            *args,
            environment=environment,
            refusal=refusal,
        )

    def historical_prepare(
        self, path: str, args: list[str], environment: dict[str, str] | None
    ) -> dict[str, Any]:
        """The CLI step in-process, preparing the launcher shape the CLI never does."""
        environ = child_environment(environment)
        stdout = io.StringIO()
        with (
            patch.object(
                wave_driver,
                "prepare",
                functools.partial(wave_driver.prepare, include_launcher=True),
            ),
            patch.dict(os.environ, environ, clear=True),
            contextlib.chdir(self.root),
            contextlib.redirect_stdout(stdout),
        ):
            status = wave_driver.main(args, environ)
        argv = [sys.executable, str(ROOT / "tools" / "wave_driver.py"), *args]
        log_step(path, "prepare", "wave_driver.py", argv, status, "ok", self.root)
        self.assertEqual(status, 0, f"{path}/prepare: {stdout.getvalue()}")
        payload: dict[str, Any] = json.loads(stdout.getvalue())
        return payload

    def writer_commits(
        self,
        run_id: str,
        *,
        stacked: bool = False,
        cards: tuple[str, ...] | None = None,
        suffix: str = "",
    ) -> list[str]:
        launch = json.loads(
            (self.records / run_id / "launch-input.json").read_text(encoding="utf-8")
        )
        heads = []
        for agent in launch["agents"]:
            if cards is not None and not set(cards).intersection(agent["cards"]):
                continue
            worktree = Path(agent["worktree"])
            for relative in dict.fromkeys(agent["files"]):
                target = worktree / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(
                    f"VALUE = {agent['name'] + suffix!r}\n", encoding="utf-8"
                )
                git(worktree, "add", "--", relative)
                if stacked:
                    git(
                        worktree,
                        "commit",
                        "--quiet",
                        "--message",
                        f"first {agent['name']}",
                    )
                    target.write_text(
                        f"VALUE = {agent['name'] + '-final'!r}\n", encoding="utf-8"
                    )
                    git(worktree, "add", "--", relative)
                git(
                    worktree,
                    "commit",
                    "--quiet",
                    "--message",
                    f"writer {agent['name']}",
                )
            if getattr(self, "_adopt_extra", False):
                extra = worktree / "src" / "adopted.py"
                extra.write_text("VALUE = 'adopted'\n", encoding="utf-8")
                git(worktree, "add", "--", "src/adopted.py")
                git(worktree, "commit", "--quiet", "--message", "writer adopted path")
            record = Path(agent["record"])
            record.parent.mkdir(parents=True, exist_ok=True)
            record.write_text(
                json.dumps(
                    {
                        "type": "assistant",
                        "agentId": f"{agent['name'].lower().replace(' ', '-')}/writer",
                        "timestamp": datetime.now(UTC).isoformat(),
                        "model": agent["model"],
                        "effort": agent["effort"],
                        "message": {
                            "content": [
                                {"type": "text", "text": "fixture writer complete"}
                            ],
                            "stop_reason": "end_turn",
                        },
                    }
                )
                + "\n",
                encoding="utf-8",
            )
            heads.append(git(worktree, "rev-parse", "HEAD"))
        return heads

    def _rewrite_plan(
        self, *, both_in_wave_one: bool = False, measure_only: bool = False
    ) -> None:
        guide = self.root / self.guide
        text = guide.read_text(encoding="utf-8")
        if both_in_wave_one:
            text = text.replace("**Wave:** 2", "**Wave:** 1")
            text = text.replace(
                "### Guide execution wave 2 (after wave 1)\n- **Agent 2 — Workstream B: fixture second** — IMPL-2 — files: `src/b.py` — complexity: S — reasoning: standard\n",
                "- **Agent 2 — Workstream B: fixture second** — IMPL-2 — files: `src/b.py` — complexity: S — reasoning: standard\n",
            )
        if measure_only:
            text = text.replace("- Files: `src/a.py`", "- Files: none", 1)
        guide.write_text(text, encoding="utf-8")
        git(self.root, "add", "--", self.guide)
        git(self.root, "commit", "--quiet", "--message", "fixture plan variant")

    def _native_child(
        self, run_id: str, agent_name: str
    ) -> tuple[Path, dict[str, Any]]:
        from tools import codex_native

        launch = json.loads((self.records / run_id / "launch-input.json").read_text())
        calls = json.loads(Path(launch["calls"]).read_text(encoding="utf-8"))
        call = next(row for row in calls if row["agent"] == agent_name)
        declaration = Path(launch["tier_resolution"])
        rows = codex_native.rows(self.parent_record)
        number = (
            sum(row.get("payload", {}).get("type") == "function_call" for row in rows)
            + 1
        )
        task = "/root/" + call["arguments"]["task_name"]
        rows.extend(
            [
                {
                    "type": "response_item",
                    "timestamp": datetime.now(UTC).isoformat(),
                    "payload": {
                        "type": "function_call",
                        "namespace": "collaboration",
                        "name": "spawn_agent",
                        "call_id": f"fixture-call-{number}",
                        "arguments": json.dumps(call["arguments"]),
                    },
                },
                {
                    "type": "response_item",
                    "timestamp": datetime.now(UTC).isoformat(),
                    "payload": {
                        "type": "function_call_output",
                        "call_id": f"fixture-call-{number}",
                        "output": json.dumps({"task_name": task}),
                    },
                },
            ]
        )
        self.parent_record.write_text(
            "".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8"
        )
        # The child runs start-native after its spawn and before its terminal event.
        self.auxiliary_step(
            run_id,
            "start-native",
            "round_evidence.py",
            "start-native",
            "--root",
            str(self.root),
            "--declaration",
            str(declaration),
            "--agent",
            agent_name,
        )
        child = self.native_children / f"{run_id}-{agent_name.replace(' ', '-')}.jsonl"
        turn_id = f"fixture-turn-{number}"
        child.write_text(
            "".join(
                json.dumps(row) + "\n"
                for row in (
                    {
                        "type": "session_meta",
                        "timestamp": datetime.now(UTC).isoformat(),
                        "payload": {
                            "id": f"fixture-child-{number}",
                            "parent_thread_id": "fixture-parent",
                            "git": {"commit_hash": launch["base"]},
                            "agent_path": task,
                            "cwd": str(self.root),
                        },
                    },
                    {
                        "type": "event_msg",
                        "timestamp": datetime.now(UTC).isoformat(),
                        "payload": {"type": "task_started", "turn_id": turn_id},
                    },
                    {
                        "type": "turn_context",
                        "timestamp": datetime.now(UTC).isoformat(),
                        "payload": {
                            "model": call["arguments"]["model"],
                            "effort": call["arguments"]["reasoning_effort"],
                            "cwd": str(self.root),
                            "turn_id": turn_id,
                        },
                    },
                    {
                        "type": "event_msg",
                        "timestamp": datetime.now(UTC).isoformat(),
                        "payload": {"type": "task_complete", "turn_id": turn_id},
                    },
                )
            ),
            encoding="utf-8",
        )
        self.auxiliary_step(
            run_id,
            "bind-native",
            "round_evidence.py",
            "bind-native",
            "--declaration",
            str(declaration),
            "--agent",
            agent_name,
            "--child-record",
            str(child),
        )
        return Path(call["record"]), call

    def auxiliary_step(
        self, path: str, step: str, script: str, *arguments: str
    ) -> dict[str, Any]:
        return run_toolkit_step(
            self, path, step, script, list(arguments), cwd=self.root
        )

    def _native_capture(
        self,
        run_id: str,
        agent_name: str,
        target: str,
        contents: str,
        *,
        commit: bool = True,
    ) -> tuple[Path, str | None]:
        launch = json.loads((self.records / run_id / "launch-input.json").read_text())
        base = launch["base"]
        _record, call = self._native_child(run_id, agent_name)
        (self.root / target).write_text(contents, encoding="utf-8")
        capture = (
            self.directory / f"{run_id}-{agent_name.replace(' ', '-')}-capture.json"
        )
        captured = self.auxiliary_step(
            run_id,
            "capture",
            "round_evidence.py",
            "capture",
            "--root",
            str(self.root),
            "--expected-base",
            base,
            "--agent",
            agent_name,
            "--runtime",
            "codex",
            "--record",
            str(call["record"]),
        )
        capture.write_text(json.dumps(captured), encoding="utf-8")
        if not commit:
            return capture, None
        git(self.root, "add", "--", target)
        git(self.root, "commit", "--quiet", "--message", f"native {agent_name}")
        return capture, git(self.root, "rev-parse", "HEAD")

    def _write_executor_act(self) -> None:
        decision = self.root / "docs" / "cycle-state" / "fixture-executor-decisions.md"
        decision.parent.mkdir(parents=True, exist_ok=True)
        decision.write_text(
            "# Fixture executor decision\n\n"
            "| Decision | Cycle invocation | Execution runtime | Delegation scope | Reason | Operator | Status |\n"
            "|---|---|---|---|---|---|---|\n"
            "| E-01 | claude-code:00000000-0000-4000-8000-000000000001 | codex | all | fixture Workflow pipeline | operator fixture | approved |\n",
            encoding="utf-8",
        )
        git(self.root, "add", "--", decision.relative_to(self.root).as_posix())
        git(self.root, "commit", "--quiet", "--message", "fixture executor act")

    def _prepare_delegated_fixture(self, path: str, run_id: str) -> dict[str, Any]:
        self._rewrite_plan(measure_only=True)
        self._write_executor_act()
        self._workflow_prepare = True
        environment = dict(os.environ)
        environment["PLUMBRULE_CODEX_BINARY"] = str(self.fixture_runtime)
        try:
            return self.prepare(
                path,
                run_id,
                cards="IMPL-1",
                environment=environment,
            )
        finally:
            del self._workflow_prepare

    def _delegated_measure_only_return(self, run_id: str) -> tuple[str, str, str, str]:
        run_dir = self.records / run_id
        launch = json.loads((run_dir / "launch-input.json").read_text(encoding="utf-8"))
        calls = json.loads(Path(launch["calls"]).read_text(encoding="utf-8"))
        call = next(row for row in calls if row["agent"] == "Agent 1")
        spec = json.loads(Path(call["workflow_executor"]).read_text(encoding="utf-8"))
        worktree = Path(spec["worktree"])
        worktree.parent.mkdir(parents=True, exist_ok=True)
        git(
            self.root,
            "worktree",
            "add",
            "--quiet",
            "--detach",
            str(worktree),
            spec["base"],
        )
        body = (
            "Agent 1 — Workstream A: fixture first — complete\n"
            "IMPL-1: OK — measure-only\n"
            "Terminal state: complete"
        )
        output = (
            "CODEX-EXIT=0\n"
            f"CODEX-MODEL={spec['model']}\n"
            f"CODEX-EFFORT={spec['effort']}\n"
            "CODEX-SANDBOX=workspace-write\n"
            'CODEX-USAGE={"type":"turn.completed","usage":{}}\n'
            "WRAPPER-EXIT=0\n"
            "CODEX-DELIVERY=[]\n"
            f"CODEX-FINAL-BEGIN\n{body}\nCODEX-FINAL-END\n"
        )
        prefix = Path(spec["prefix"])
        output_path = Path(str(prefix) + ".out")
        output_path.write_text(output, encoding="utf-8")
        digest = hashlib.sha256(output.encode()).hexdigest()
        Path(str(prefix) + ".done").write_text(digest + "\n", encoding="utf-8")
        record = Path(call["record"])
        record.parent.mkdir(parents=True, exist_ok=True)
        record.write_text(
            "".join(
                json.dumps(row) + "\n"
                for row in (
                    {
                        "timestamp": datetime.now(UTC).isoformat(),
                        "type": "session_meta",
                        "payload": {
                            "id": "fixture-executor",
                            "cwd": spec["worktree"],
                            "git": {"commit_hash": spec["base"]},
                        },
                    },
                    {
                        "timestamp": datetime.now(UTC).isoformat(),
                        "type": "turn_context",
                        "payload": {
                            "turn_id": "fixture-turn",
                            "model": spec["model"],
                            "effort": spec["effort"],
                        },
                    },
                    {
                        "timestamp": datetime.now(UTC).isoformat(),
                        "type": "event_msg",
                        "payload": {"type": "task_started", "turn_id": "fixture-turn"},
                    },
                    {
                        "timestamp": datetime.now(UTC).isoformat(),
                        "type": "event_msg",
                        "payload": {
                            "type": "task_complete",
                            "turn_id": "fixture-turn",
                            "last_agent_message": body,
                        },
                    },
                )
            ),
            encoding="utf-8",
        )
        returned = (
            f"CODEX-OUT-SHA256={digest}\n"
            "CODEX-EXIT=0\n"
            "WRAPPER-EXIT=0\n"
            "CODEX-DELIVERY=[]\n"
            f"CODEX-FINAL-BEGIN\n{body}\nCODEX-FINAL-END\n"
        )
        Path(str(prefix) + ".launcher-return.txt").write_text(
            returned, encoding="utf-8"
        )
        Path(str(prefix) + ".integration.md").write_text(
            "| Card | Kind | Command / reading | Exit | Observed | Commit | Measured at |\n"
            "|---|---|---|---|---|---|---|\n"
            f"| IMPL-1 | no-test-owed | fixture card has no product scope | 0 | measure-only fixture | none | {spec['base']} |\n"
            f"| IMPL-1 | reading | fixture reading | 0 | no output change expected | none | {spec['base']} |\n"
            f"| IMPL-1 | measure-only | no product files are assigned | 0 | no product scope | none | {spec['base']} |\n",
            encoding="utf-8",
        )
        stage = next(
            item for item in call["workflow_stages"] if item["role"] == "launcher"
        )
        return stage["prompt"], returned, stage["model"], stage["effort"]

    def _workflow_transcript(
        self,
        prompt: str,
        directory: Path,
        identity: str,
        *,
        assistant_text: str | None = None,
        model: str | None = None,
        effort: str | None = None,
        session_id: str | None = None,
        append: bool = False,
    ) -> None:
        directory.mkdir(exist_ok=append)
        task = "[Workflow harness — computed task] The task text below was computed at runtime by a workflow script.\n"
        task += "\n".join("  " + line for line in prompt.splitlines())
        transcript = directory / f"agent-{identity}.jsonl"
        transcript.write_text(
            "\n".join(
                json.dumps(row)
                for row in (
                    {
                        "type": "user",
                        "sessionId": session_id or f"fixture-workflow-{identity}",
                        "message": {"content": task},
                    },
                    {
                        "type": "assistant",
                        **({"model": model} if model else {}),
                        **({"effort": effort} if effort else {}),
                        "message": {
                            "content": [
                                {
                                    "type": "text",
                                    "text": assistant_text
                                    or (
                                        "CODEX-OUT-SHA256="
                                        + "0" * 64
                                        + "\nCODEX-EXIT=0\nWRAPPER-EXIT=0\n"
                                        'CODEX-DELIVERY=["src/a.py"]\n'
                                        "CODEX-FINAL-BEGIN\nfixture done\nCODEX-FINAL-END"
                                    ),
                                }
                            ],
                            "stop_reason": "end_turn",
                        },
                    },
                )
            )
            + "\n",
            encoding="utf-8",
        )
        transcript.with_suffix(".meta.json").write_text(
            json.dumps({"worktreePath": str(self.root)}), encoding="utf-8"
        )
        journal = directory / "journal.jsonl"
        earlier = journal.read_text(encoding="utf-8") if append else ""
        journal.write_text(
            earlier + json.dumps({"type": "result", "agentId": identity}) + "\n",
            encoding="utf-8",
        )

    def _no_op_collection(self, path: str, run_id: str, card: str) -> Path:
        launch = json.loads((self.records / run_id / "launch-input.json").read_text())
        agent = next(row for row in launch["agents"] if card in row["cards"])
        record = Path(agent["record"])
        record.parent.mkdir(parents=True, exist_ok=True)
        record.write_text(
            json.dumps(
                {
                    "type": "assistant",
                    "agentId": f"{agent['name'].lower().replace(' ', '-')}/writer",
                    "timestamp": datetime.now(UTC).isoformat(),
                    "model": agent["model"],
                    "effort": agent["effort"],
                    "message": {
                        "content": [
                            {"type": "text", "text": "fixture writer complete"}
                        ],
                        "stop_reason": "end_turn",
                    },
                }
            )
            + "\n",
            encoding="utf-8",
        )
        capture = self.auxiliary_step(
            path,
            "capture",
            "round_evidence.py",
            "capture",
            "--root",
            str(self.root),
            "--expected-base",
            launch["base"],
            "--agent",
            agent["name"],
            "--runtime",
            "claude-code",
            "--record",
            str(record),
        )
        capture_path = self.directory / f"{run_id}-no-op-capture.json"
        capture_path.write_text(json.dumps(capture), encoding="utf-8")
        collection = self.auxiliary_step(
            path,
            "collect",
            "round_evidence.py",
            "collect",
            "--root",
            str(self.root),
            "--guide",
            self.guide,
            "--wave",
            str(launch["wave"]),
            "--capture",
            str(capture_path),
            "--admitted-head",
            git(self.root, "rev-parse", "HEAD"),
            "--cards",
            card,
        )
        collection_path = self.records / run_id / "collect.json"
        collection_path.parent.mkdir(parents=True, exist_ok=True)
        collection_path.write_text(json.dumps(collection), encoding="utf-8")
        return collection_path

    def _include_report_commit(self, path: str, run_id: str, card: str) -> Path:
        launch = json.loads((self.records / run_id / "launch-input.json").read_text())
        previous = json.loads((self.records / run_id / "collect.json").read_text())
        integration_heads = [
            receipt["final_head"]
            for receipt in previous["receipts"]
            if isinstance(receipt, dict)
            and isinstance(receipt.get("owner"), str)
            and receipt["owner"].startswith("orchestrator:integration")
        ]
        self.assertTrue(
            integration_heads, "the first collection needs its integration capture"
        )
        integration_capture = self.auxiliary_step(
            path,
            "capture",
            "round_evidence.py",
            "capture",
            "--root",
            str(self.root),
            "--expected-base",
            integration_heads[-1],
            "--integration-owner",
            f"orchestrator:integration-{path}",
        )
        integration_path = self.directory / f"{run_id}-report-integration.json"
        integration_path.write_text(json.dumps(integration_capture), encoding="utf-8")
        collection = self.auxiliary_step(
            path,
            "collect",
            "round_evidence.py",
            "collect",
            "--root",
            str(self.root),
            "--guide",
            self.guide,
            "--wave",
            str(launch["wave"]),
            "--capture",
            str(integration_path),
            "--admitted-head",
            git(self.root, "rev-parse", "HEAD"),
            "--integration-only",
            "--cards",
            card,
        )
        collection_path = self.records / run_id / "collect-report-integration.json"
        collection_path.write_text(json.dumps(collection), encoding="utf-8")
        return collection_path

    def close_round(
        self,
        path: str,
        run_id: str,
        wave: int,
        *,
        final: bool = False,
        retain: bool = False,
        extra: tuple[str, ...] = (),
        expected_status: str = "ok",
    ) -> dict[str, Any]:
        args = [
            "close-round",
            str(wave),
            run_id,
            "--root",
            str(self.root),
            "--records-root",
            str(self.records),
            "--toolkit",
            str(ROOT),
        ]
        if not retain:
            args.extend(("--skip", "retain=fixture writer did not launch a Workflow"))
        args.extend(extra)
        if not final:
            args.extend(["--gate-command", "python3 -c 'print(\"fixture gate\")'"])
        if final:
            args.extend(
                [
                    "--final",
                    "--gate-command",
                    "python3 -c 'print(\"fixture gate\")'",
                ]
            )
        return self.step(
            path,
            "close-round-final" if final else "close-round",
            "wave_driver.py",
            *args,
            expected_status=expected_status,
        )

    def retain_final_writer_captures(self, run_id: str) -> None:
        """Drop duplicate pre-commit snapshots before outcome capture derivation."""
        close_dir = self.records / run_id / "close-round"
        for capture in close_dir.glob("capture-*-precommit.json"):
            capture.unlink()

    def prepare_writers_close(
        self,
        path: str,
        run_id: str,
        wave: int = 1,
        *,
        stacked: bool = False,
    ) -> dict[str, Any]:
        self.prepare(path, run_id, wave=wave)
        self.writer_commits(run_id, stacked=stacked)
        return self.close_round(path, run_id, wave, final=wave == 2)

    def first_chain_round(
        self,
        path: str,
        *,
        card_outcomes: dict[str, str] | None = None,
        findings: dict[str, Any] | None = None,
        verification_path: str | None = None,
        guide: str | None = None,
        observe: bool = True,
    ) -> tuple[
        str,
        str,
        tuple[Path, ...],
        dict[str, Any] | None,
        dict[str, Any] | None,
    ]:
        """Build the package's first real attempt and protected verification."""
        delivered = guide or self.guide
        waves = sorted({card.wave for card in self.package_cards})
        run_ids = tuple(f"{path}-run-{wave}" for wave in waves)
        for index, (wave, run_id) in enumerate(zip(waves, run_ids, strict=True)):
            self.prepare(path, run_id, wave=wave, guide=delivered)
            self.writer_commits(run_id)
            closed = self.close_round(path, run_id, wave, final=index == len(waves) - 1)
            self.assertEqual("ok", closed["status"])
        self.retain_final_writer_captures(run_ids[-1])
        cards = tuple(card.card for card in self.package_cards)
        wave_status = "; ".join(
            f"wave {wave}: "
            + (
                "0 (marker present, log 13B)"
                if index == len(waves) - 1
                else "blocked — the fixture closes this wave before final integration"
            )
            for index, wave in enumerate(waves)
        )
        implementation = self.stub_implementation_report(
            path,
            run_ids,
            cards=cards,
            wave_status=wave_status,
            guide=delivered,
        )
        collections = tuple(self.records / run / "collect.json" for run in run_ids)
        verified = self.launch_verify(
            path,
            implementation,
            collections=collections,
            cards=cards,
            wave=max(waves),
            guide=delivered,
        )
        self.assertEqual(
            ("ok", "launch-verify"), (verified["status"], verified["command"])
        )
        verification = self._verification_report(
            implementation,
            card_outcomes=card_outcomes or dict.fromkeys(cards, "verified"),
            path=verification_path,
            log_path=path,
            findings=findings,
            guide=delivered,
        )
        targets = tuple(
            f"{alias(self.artifact_root, verification)}#{row[0]}"
            for row in ((findings or {}).get("Findings") or {}).get("rows", [])
            if str(row[0]).startswith("IV-") and "low" not in str(row[2]).lower()
        ) + tuple(
            f"{alias(self.artifact_root, self.source)}#{card.finding}"
            for card in self.package_cards
            if (card_outcomes or {}).get(card.card, "verified") != "verified"
        )
        observed = self.observe_verify(path, targets) if observe else None
        if observed is not None:
            self.commit_observation(observed)
            resumed = self.resume(path, verification, guide=delivered)
        else:
            resumed = None
        return implementation, verification, collections, observed, resumed

    def repair_chain_card(
        self,
        path: str,
        card: str,
        previous_implementation: str,
        previous_verification: str,
        *,
        guide: str | None = None,
        supplement: str | None = None,
        verification_findings: dict[str, Any] | None = None,
        delivery_rounds: tuple[str, str] = ("2 of 2", "2 of 2"),
        launch_feedback: bool = False,
        attempt_context: Path | None = None,
    ) -> tuple[str, str, tuple[Path, ...]]:
        """Run and publish one selected same-guide repair card and its verification.

        ``delivery_rounds`` are the implementation and verification reports' own
        `Delivery round` labels; ``launch_feedback`` passes the previous head to
        launch-verify as `--verification`.
        """
        delivered = guide or self.guide
        run_id = f"{path}-repair-run"
        wave = next(item.wave for item in self.package_cards if item.card == card)
        self.prepare(
            path,
            run_id,
            wave=wave,
            cards=card,
            guide=delivered,
            verification=previous_verification,
            measurement_repairs=supplement,
            attempt_context=attempt_context,
        )
        self.writer_commits(run_id, suffix="-repair")
        closed = self.close_round(path, run_id, wave, final=True)
        self.assertEqual("ok", closed["status"])
        self.retain_final_writer_captures(run_id)
        implementation = self.stub_implementation_report(
            path,
            (run_id,),
            cards=(card,),
            wave_status="; ".join(
                f"wave {number}: "
                + (
                    "0 (marker present, log 13B)"
                    if number == wave
                    else "blocked — the fixture repair selects only this card's wave"
                )
                for number in sorted({item.wave for item in self.package_cards})
            ),
            guide=delivered,
            report=rooted(
                self.artifact_root,
                f"docs/impl-guides/{path}-repair-impl-report-20261130-1200.md",
            ),
            delivery_round=delivery_rounds[0],
            summary={
                "Invocation mode": "same-guide selective repair",
                "Verification feedback": f"`{previous_verification}`",
                "Previous verification-chain head": f"`{previous_verification}`",
                "Newest prior implementation evidence": f"`{previous_implementation}`",
            },
            deviations=(
                f"- **Measurement repair supplement:** `{supplement}`"
                if supplement
                else None
            ),
        )
        collections = (self.records / run_id / "collect.json",)
        launched = self.launch_verify(
            path,
            implementation,
            collections=collections,
            cards=(card,),
            wave=wave,
            guide=delivered,
            suffix="-repair",
            verification=previous_verification if launch_feedback else None,
        )
        self.assertEqual(
            ("ok", "launch-verify"), (launched["status"], launched["command"])
        )
        verification = self._verification_report(
            implementation,
            card_outcomes={
                item.card: "verified" if item.card == card else "not checked"
                for item in self.package_cards
            },
            path=rooted(
                self.artifact_root,
                f"docs/impl-guides/{path}-repair-verify-report-20261130-1210.md",
            ),
            log_path=path,
            guide=delivered,
            delivery_round=delivery_rounds[1],
            previous_verification=previous_verification,
            findings=verification_findings,
        )
        return implementation, verification, collections

    def report_route(
        self,
        path: str,
        run_ids: tuple[str, ...],
        *,
        draft: Path | None = None,
        guide: str | None = None,
    ) -> dict[str, Any]:
        kit = self.records / f"{path}-{run_ids[-1]}-report-kit"
        run_dirs = [self.records / run_id for run_id in run_ids]
        collections = [run_dir / "collect.json" for run_dir in run_dirs]
        args = [
            "report-kit",
            "--root",
            str(self.root),
            "--guide",
            guide or self.guide,
        ]
        for run_dir in run_dirs:
            args.extend(["--run-dir", str(run_dir)])
        for collection in collections:
            args.extend(["--collection", str(collection)])
        args.extend(
            [
                "--output-dir",
                str(kit),
                "--runtime",
                "claude-code",
                "--catalogue",
                str(self.claude_catalogue),
            ]
        )
        if draft is not None:
            args.extend(["--report", str(draft)])
        return self.step(
            path,
            "report-kit",
            "round_close.py",
            *args,
        )

    def stub_implementation_report(
        self,
        path: str,
        run_ids: tuple[str, ...],
        *,
        cards: tuple[str, ...] = ("IMPL-1", "IMPL-2"),
        outcome: str = "implemented",
        wave_status: str | None = None,
        step: str = "report-publish",
        guide: str | None = None,
        report: str | None = None,
        delivery_round: str = "1 of 2",
        summary: dict[str, str] | None = None,
        deviations: str | None = None,
    ) -> str:
        """Publish an implementation report through the report route.

        ``guide``, ``delivery_round`` and ``summary`` describe a later guide's
        delivery, such as a target-IV replan's first pass.
        """
        report = report or rooted(self.artifact_root, IMPLEMENTATION_REPORT)
        guide = guide or self.guide
        facts = self._report_facts(
            report,
            guide=guide,
            delivery_round=delivery_round,
            overrides=summary,
            cards=cards,
            outcome=outcome,
            wave_status=wave_status
            or "wave 1: blocked — the fixture closes this wave before its final integration gate; wave 2: blocked — no second wave was attempted",
        )
        if deviations is not None:
            facts["sections"]["Deviations from plan"] = deviations
        draft = self._render_implementation_draft(report, facts, guide=guide)
        draft_path = self.directory / f"{path}-implementation-draft.md"
        draft_path.write_text(draft, encoding="utf-8")
        kit = self.report_route(path, run_ids, draft=draft_path, guide=guide)
        signer_native = self._report_native(
            kit["roles"]["signer"]["route"], "signer", path
        )
        decisions = self.directory / f"{path}-signer-decisions.json"
        decisions.write_text(
            json.dumps(
                {
                    "signer_run_id": self.signer_run_id(path),
                    "report_sha256": implementation_authorship.content_digest(draft),
                    "card_outcomes": {f"{guide}#{card}": outcome for card in cards},
                }
            ),
            encoding="utf-8",
        )
        required_readings = self.directory / f"{path}-required-readings.json"
        required_readings.write_text("[]\n", encoding="utf-8")
        signer = self.step(
            path,
            "report-author",
            "round_close.py",
            "report-author",
            "--role",
            "signer",
            "--resolution",
            kit["roles"]["signer"]["route"],
            "--native",
            str(signer_native),
            "--root",
            str(self.root),
            "--draft",
            str(draft_path),
            "--artifact-path",
            report,
            "--decisions",
            str(decisions),
            "--required-readings",
            str(required_readings),
        )
        facts["authorship"] = signer
        self._report_publish(path, report, facts, step=step, guide=guide)
        return report

    def signer_run_id(self, path: str) -> str:
        """The run ID the report signer's native record carries for cell ``path``."""
        return f"fixture-report-signer-{path}"

    def protected_admission(
        self, path: str, role: str, request: dict[str, Any]
    ) -> dict[str, Any]:
        """The admission a protected ``role`` report embeds, for cell ``path``.

        ``request`` is the protected-payload request the report's sources and
        envelope make; these cells admit its envelope, one instant ago.
        """
        envelope = request["envelope"]
        admission_started = datetime.now(UTC)
        _payload, binding = context_packet.protected_payload(request)
        return {
            "admission_started_at": admission_started.isoformat(),
            "admitted_writer_rows": [
                {
                    "owner": "fixture-writer",
                    "final_head": request["expected_base"],
                    "joined_at": (admission_started - timedelta(seconds=1)).isoformat(),
                    "terminal_state": "complete",
                    "workspace_closeout": "clean",
                }
            ],
            "direct_launch_receipt": {
                "accepted_effort": envelope["resolved_effort"],
                "accepted_model": envelope["resolved_model"],
                "admitted_writer_owners": ["fixture-writer"],
                "execution_owner": envelope["execution_owner"],
                "expected_base": request["expected_base"],
                "issued_at": admission_started.isoformat(),
                "no_history_run_id": envelope["no_history_run_id"],
                "verdict_owner": envelope["verdict_owner"],
            },
            "dispatch_payload_binding": binding,
            "schema": "direct-protected-admission-v2",
            "verifier_resolved_effort": envelope["resolved_effort"],
            "verifier_resolved_model": envelope["resolved_model"],
        }

    def _report_native(self, route_path: str, role: str, path: str) -> Path:
        route = json.loads(Path(route_path).read_text(encoding="utf-8"))["route"]
        native = self.directory / f"{path}-{role}-native.jsonl"
        native.write_text(
            json.dumps(
                {
                    "type": "system",
                    "subtype": "init",
                    "agentId": f"fixture-report-{role}-{path}",
                    "timestamp": datetime.now(UTC).isoformat(),
                    **route["arguments"],
                }
            )
            + "\n",
            encoding="utf-8",
        )
        return native

    def _report_facts(
        self,
        report: str,
        *,
        cards: tuple[str, ...],
        outcome: str,
        wave_status: str,
        card_outcomes: dict[str, str] | None = None,
        guide: str | None = None,
        delivery_round: str = "1 of 2",
        overrides: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        delivered = guide or self.guide
        labels, section_names = round_close.template_shape(
            round_close.report_template(ROOT / "start-impl" / "SKILL.md")
        )
        sections = dict.fromkeys(section_names, "none")
        refs = [f"{delivered}#{card}" for card in cards]
        summary = dict.fromkeys(labels, "fixture evidence")
        summary.update(
            {
                "Source guide": f"`{delivered}`",
                "Source report": f"`{self.source}`",
                "Goal doc": f"`{self.goal}`",
                "First guide": f"`{self.guide}`",
                "Parent cycle": f"`{self.plan}`",
                "Severity floor": "medium",
                "Start profile": "default",
                "Invocation mode": "initial/full",
                "Verification feedback": "`none — initial/full attempt`",
                "Previous verification-chain head": "`none`",
                "Newest prior implementation evidence": "`none — initial/full attempt`",
                "Attempted card subset": ", ".join(f"`{ref}`" for ref in refs),
                "Worker terminal receipts": "Fixture writers have complete receipts in the admitted collections.",
                "Integration writer": "Fixture integration capture follows the implementation commit.",
                "Ownership result": "Each writer's committed source file is within its declared ownership.",
                "Wave gate exit status": wave_status,
                "Installation": "not applicable — fixture install command is none",
                "Result commit": f"`{git(self.root, 'rev-parse', 'HEAD')}`",
                "Toolkit version": (ROOT / "version.txt")
                .read_text(encoding="utf-8")
                .strip(),
                "Runtime and workspace mode": "Claude fixture records; isolated worktrees.",
                "Reasoning tier applied": "Agent 1 and Agent 2: standard/default; fixture catalogue pair.",
                "Agent bases": "Each fixture writer starts from the prepared base.",
                "Routing receipt": "Fixture launch and captured writer records; no live model call.",
                "Cost vector": "Fixture runtime; local wall clock and token cost unavailable.",
                "Baseline tests": "fixture baseline",
                "Final tests": "0 new tests in fixture delivery; result commit measured locally",
                "Branch coverage (changed files)": "N/A",
                "Mutation score (changed files)": "N/A",
                "Managed-probe capacity evidence": "not applicable",
                "Managed-probe owner closeout": "not applicable",
                "Source-integrity evidence": "Fixture repository is a disposable clone; test-owned temp directory.",
                "Final post-join global audit": "not applicable to this fixture report",
                "Total cards": str(len(cards)) + f" | ✅ {len(cards)} | ❌ 0 | ⏸️ 0",
                "Cards merged (shared root cause)": "none",
            }
        )
        summary.update(overrides or {})
        previous = str(summary["Previous verification-chain head"]).strip("`")
        evidence = (
            f"fixture writer committed the card's owned bytes; reading {self.reading}; output: fixture"
            if outcome == "implemented"
            else f"fixture writer capture contains no product bytes; reading {self.reading}; output: no change"
        )
        handoff_state = "implemented" if outcome == "implemented" else "partial"
        sections["Handoff"] = (
            f"- Source: `{delivered}`\n"
            f"- Scope: {', '.join(f'`{ref}`' for ref in refs)}\n"
            f"- State: {handoff_state}\n- Evidence: fixture report\n- Next: verification"
        )
        sections["Card walk"] = "none — fixture card has no probe-bearing walk"
        sections["Probe results"] = "none — fixture guide names no probe"
        return {
            "title": "Fixture delivery",
            "delivery_round": delivery_round,
            "source": f"`{delivered}`, `{previous}`",
            "summary": summary,
            "cards": [
                {
                    "card": f"{delivered}#{card}",
                    "outcome": (card_outcomes or {}).get(card, outcome),
                    "evidence": evidence,
                }
                for card in cards
            ],
            "sections": sections,
        }

    def _render_implementation_draft(
        self, report: str, facts: dict[str, Any], *, guide: str | None = None
    ) -> str:
        template = round_close.report_template(ROOT / "start-impl" / "SKILL.md")
        rendered = round_close.render_report(
            template, self.root / (guide or self.guide), facts
        )
        return rendered

    def _manual_implementation_report(
        self,
        *,
        cards: tuple[str, ...],
        outcome: str = "implemented",
        wave_status: str | None = None,
        card_outcomes: dict[str, str] | None = None,
        deviations: str | None = None,
    ) -> str:
        from tests.report_authorship_fixture import signed_authorship

        report = rooted(self.artifact_root, IMPLEMENTATION_REPORT)
        facts = self._report_facts(
            report,
            cards=cards,
            outcome=outcome,
            wave_status=wave_status
            or "wave 1: blocked — the fixture closes before its final integration gate; wave 2: blocked — no second wave was attempted",
            card_outcomes=card_outcomes,
        )
        if deviations is not None:
            facts["sections"]["Deviations from plan"] = deviations
        initial = self._render_implementation_draft(report, facts)
        facts["authorship"] = signed_authorship(
            initial, self.directory, git(self.root, "rev-parse", "HEAD")
        )
        rendered = self._render_implementation_draft(report, facts)
        target = self.root / report
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(rendered, encoding="utf-8")
        git(self.root, "add", "--", report)
        git(
            self.root, "commit", "--quiet", "--message", "fixture implementation report"
        )
        return report

    def _verification_report(
        self,
        implementation: str,
        *,
        card_outcomes: dict[str, str],
        path: str | None = None,
        log_path: str = "verification_report",
        findings: dict[str, Any] | None = None,
        guide: str | None = None,
        delivery_round: str = "1 of 2",
        previous_verification: str | None = None,
    ) -> str:
        delivered = guide or self.guide
        path = path or rooted(self.artifact_root, VERIFICATION_REPORT)
        head = git(self.root, "rev-parse", "HEAD")
        model = "claude-opus-5-5"
        verifier_id = Path(path).stem
        self.assertIn(
            model, claude_models.models(claude_models.capture(self.claude_catalogue))
        )
        admission_envelope = {
            "resolved_model": model,
            "resolved_effort": "xhigh",
            "expected_base": head,
            "no_history_run_id": f"fixture-verifier-run-{verifier_id}",
            "execution_owner": f"execution:fixture-verifier-{verifier_id}",
            "verdict_owner": f"verdict:fixture-verifier-{verifier_id}",
        }
        admission = self.protected_admission(
            log_path,
            "verification",
            {
                "schema": context_packet.PROTECTED_REQUEST_SCHEMA,
                "root": str(self.root),
                "toolkit_root": str(ROOT),
                "expected_base": head,
                "source_paths": [
                    delivered,
                    implementation,
                    *([previous_verification] if previous_verification else []),
                    self.source,
                ],
                "envelope": admission_envelope,
                "instruction": " ".join(
                    ["/impl-verify", delivered, implementation]
                    + ([previous_verification] if previous_verification else [])
                ),
            },
        )
        facts = {
            "schema": report_preflight.SCHEMA,
            "role": "verification",
            "title": "Fixture verification",
            "delivery_round": delivery_round,
            "sources": [delivered, implementation, previous_verification or "none"],
            "source_reports": [self.source],
            "admission": admission,
            "sections": {
                "Verification moment": {
                    "fields": {
                        "Commit": f"`{head}`",
                        "Impl guide": f"`{delivered}`",
                        "Goal doc": f"`{self.goal}`",
                        "First guide": f"`{self.guide}`",
                        "Parent cycle": f"`{self.plan}`",
                        "Severity floor": "medium",
                        "Start profile": "default",
                        "Previous verification-chain head": (
                            f"`{previous_verification}`"
                            if previous_verification
                            else "`none`"
                        ),
                    }
                },
                "Global checks": {
                    "columns": ["Check", "Outcome", "Evidence"],
                    "rows": [
                        [
                            "full regression",
                            "PASS",
                            f"`python3 -c 'print(\"fixture regression\")'` exit 0; tests 1/1; `{head}`",
                        ],
                        [
                            "quality gates",
                            "PASS",
                            f"`python3 -c 'print(\"fixture quality\")'` exit 0; stages 1/1; `{head}`",
                        ],
                        [
                            "holistic audit",
                            "PASS",
                            "See `## Holistic audit`; completed independent fixture audit",
                        ],
                    ],
                },
                "Holistic audit": "Independent fixture audit reviewed the source paths and found no material regression.",
                "Card verification": {
                    "columns": ["Card", "Outcome", "Evidence"],
                    "rows": [
                        [
                            f"`{delivered}#{card}`",
                            result,
                            (
                                "not checked; unchanged since the verifying report "
                                f"`{previous_verification}`"
                                if result == "not checked"
                                else "independent fixture reading of the committed card output"
                            ),
                        ]
                        for card, result in card_outcomes.items()
                    ],
                },
            },
            "handoff": {
                "State": "partial"
                if "partial" in card_outcomes.values()
                else "verified",
                "Evidence": "stub verifier fixture published through the report route",
                "Next": "launch outcome",
            },
        }
        if findings is not None:
            facts["sections"].update(findings)
        self._report_publish(log_path, path, facts, guide=delivered)
        return path

    def dispatcher_commit(self, relative: str, message: str) -> dict[str, Any]:
        """Commit one lifecycle artifact through its staged-role gate.

        Returns the gate plan the dispatcher prints; a refusal fails the test.
        """
        git(self.root, "add", "--", relative)
        message_file = self.directory / f"{Path(relative).stem}-message.txt"
        message_file.write_text(message + "\n", encoding="utf-8")
        completed = subprocess.run(
            [
                sys.executable,
                str(ROOT / "tools" / "lifecycle_gate_dispatch.py"),
                "--root",
                str(self.root),
                "--path",
                relative,
                "--execute",
                "--then-commit",
                "--message-file",
                str(message_file),
                "--capture-base",
                git(self.root, "rev-parse", "HEAD"),
                "--capture-output",
                str(self.directory / f"{Path(relative).stem}-capture.json"),
                "--capture-owner",
                f"fixture:dispatch-{Path(relative).stem}",
            ],
            cwd=self.root,
            env=child_environment(None),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(
            0,
            completed.returncode,
            f"dispatcher refused {relative}: {completed.stderr or completed.stdout}",
        )
        plan = next(
            line for line in completed.stdout.splitlines() if line.startswith("{")
        )
        return dict(json.loads(plan))

    def observe_verify(
        self, path: str, targets: tuple[str, ...] = ()
    ) -> dict[str, Any]:
        args = [
            "observe",
            "--root",
            str(self.root),
            "--ledger",
            str(self.root / self.ledger),
            "--iter",
            "1",
            "--delivery-round",
            "1",
            "--phase",
            "verify",
            "--guide",
            self.guide,
            "--round-cost",
            "fixture",
            "--progress-render",
            "--gate",
            "none",
            "--terminator",
            "none",
            "--previous",
            str(self.initial_snapshot_path),
            *(argument for ref in targets for argument in ("--target-subset", ref)),
        ]
        return self.step(path, "observe", "round_close.py", *args)

    def commit_observation(self, result: dict[str, Any]) -> None:
        snapshot = Path(result["snapshot"])
        git(
            self.root,
            "add",
            "--",
            self.ledger,
            snapshot.resolve().relative_to(self.root.resolve()).as_posix(),
        )
        git(self.root, "commit", "--quiet", "--message", "fixture observation")

    def resume(
        self, path: str, verification: str, *, guide: str | None = None
    ) -> dict[str, Any]:
        return self.step(
            path,
            "resume",
            "round_close.py",
            "resume",
            "--root",
            str(self.root),
            "--guide",
            guide or self.guide,
            "--verification",
            verification,
            "--ledger",
            str(self.root / self.ledger),
        )

    def resume_outcomes(
        self,
        path: str,
        verification: str,
        outcomes: tuple[str, ...],
        *,
        guide: str | None = None,
        accounting: Path | None = None,
    ) -> dict[str, Any]:
        args = [
            "resume",
            "--root",
            str(self.root),
            "--guide",
            guide or self.guide,
            "--verification",
            verification,
            "--ledger",
            str(self.root / self.ledger),
        ]
        for outcome in outcomes:
            args.extend(("--outcome", outcome))
        if accounting is not None:
            args.extend(("--outcome-accounting", str(accounting)))
        return self.step(path, "resume", "round_close.py", *args)

    def observe_outcomes(
        self,
        path: str,
        outcomes: tuple[str, ...],
        previous: str,
        *,
        iteration: int = 2,
        delivery_round: int = 1,
        guide: str | None = None,
        accounting: Path | None = None,
        targets: tuple[str, ...] = (),
        cost: str = "1",
    ) -> dict[str, Any]:
        args = [
            "observe",
            "--root",
            str(self.root),
            "--ledger",
            str(self.root / self.ledger),
            "--iter",
            str(iteration),
            "--delivery-round",
            str(delivery_round),
            "--phase",
            "verify-complete",
            "--guide",
            guide or self.guide,
            "--round-cost",
            cost,
            "--progress-render",
            "--gate",
            "none",
            "--terminator",
            "none",
            "--previous",
            previous,
        ]
        for outcome in outcomes:
            args.extend(("--outcome", outcome))
        for ref in targets:
            args.extend(("--target-subset", ref))
        if accounting is not None:
            args.extend(("--outcome-accounting", str(accounting)))
        observed = self.step(path, "observe", "round_close.py", *args)
        self.commit_observation(observed)
        return observed

    def publish_outcome(
        self,
        path: str,
        verification: str,
        *,
        finding_refs: tuple[str, ...] | None = None,
        guide: str | None = None,
        measured_commit: str | None = None,
        stamp: str = "1200",
    ) -> str:
        """Publish a protected, mechanical outcome report for this fixture cycle.

        ``stamp`` is the report's minute: a cell publishing two outcomes names two.
        """
        delivered = guide or self.guide
        source = self.source
        report = rooted(
            self.artifact_root,
            f"docs/audits/outcome-review-{path}-20261130-{stamp}.md",
        )
        findings = finding_refs or tuple(
            f"{alias(self.artifact_root, source)}#{finding}"
            for finding in dict.fromkeys(card.finding for card in self.package_cards)
        )
        head = git(self.root, "rev-parse", "HEAD")
        model = "claude-opus-5-5"
        owner = f"fixture-outcome-{path}-{stamp}"
        envelope = {
            "resolved_model": model,
            "resolved_effort": "xhigh",
            "expected_base": head,
            "no_history_run_id": f"{owner}-run",
            "execution_owner": f"{owner}-execution",
            "verdict_owner": f"{owner}-verdict",
        }
        admission = self.protected_admission(
            path,
            "outcome",
            {
                "schema": context_packet.PROTECTED_REQUEST_SCHEMA,
                "root": str(self.root),
                "toolkit_root": str(ROOT),
                "expected_base": head,
                "source_paths": [source, verification, delivered, self.goal],
                "envelope": envelope,
                "instruction": " ".join(["/outcome-review", source, verification]),
            },
        )
        moment: dict[str, Any] = {
            "Commit": f"`{measured_commit or head}`",
            "Mode": "closing",
            "Guide": f"`{delivered}`",
            "Closing report": f"`{verification}`",
        }
        sections: dict[str, Any] = {
            "Review moment": {"fields": moment},
            "Business criteria": {
                "columns": ["Criterion", "Judgment", "Evidence"],
                "rows": [["BC-1", "met", "independent fixture reading: present"]],
            },
            "Measurements": {
                "columns": [
                    "Finding",
                    "Class",
                    "Observable",
                    "Value at emission",
                    "Value now",
                    "Read how",
                ],
                "rows": [
                    [
                        ref,
                        "achieved",
                        "fixture output",
                        "absent",
                        "present",
                        "fixture reading",
                    ]
                    for ref in findings
                ],
            },
        }
        facts = {
            "schema": report_preflight.SCHEMA,
            "role": "outcome",
            "title": "Fixture outcome",
            "sources": [source, verification],
            "admission": admission,
            "sections": sections,
            "handoff": {
                "State": "achieved",
                "Evidence": "protected fixture measurement",
                "Next": "none",
            },
        }
        self._report_publish(
            path, report, facts, step="outcome-publication", guide=delivered
        )
        return report

    def terminal_cell(
        self,
        path: str,
        verification: str,
        outcomes: tuple[str, ...],
        collections: tuple[Path, ...],
        *,
        guide: str | None = None,
        accounting: dict[str, Any] | None = None,
        budget_amendments: tuple[str, ...] = (),
    ) -> dict[str, Any]:
        """Run the account-free terminal-owner protocol against this synthetic cycle."""
        from tools import terminal_owner

        records = self.records / f"{path}-terminal"
        records.mkdir()
        context = records / "context.json"
        (records / "commit.txt").write_text(
            "docs: independent terminal fixture ledger\n", encoding="utf-8"
        )
        output = rooted(
            self.artifact_root,
            f"docs/impl-guides/{Path(alias(self.artifact_root, self.plan)).stem}"
            "-ledger-20261130-1200.md",
        )
        spec: dict[str, Any] = {
            "schema": terminal_owner.ROLE,
            "root": str(self.root),
            "guide": guide or self.guide,
            "verification": verification,
            "ledger": self.ledger,
            "outcomes": list(outcomes),
            "output": output,
            "expected_base": git(self.root, "rev-parse", "HEAD"),
            "orchestrator_owner": f"fixture-terminal-{path}",
            "collected": [str(item.resolve()) for item in collections],
            "message_file": str(records / "commit.txt"),
        }
        if accounting is not None and accounting.get("rows"):
            spec["outcome_accounting"] = accounting
        if budget_amendments:
            spec["budget_amendments"] = list(budget_amendments)
        metadata = {
            "task_class": "verification",
            **self.terminal_runtime(records),
            "calls": str(records / "calls.json"),
            "terminal_owner": spec,
        }
        context.write_text(json.dumps(metadata), encoding="utf-8")
        machine, _summary = terminal_owner._subject(metadata)
        self.context = context
        self.records = records
        self.result = {
            "schema": terminal_owner.RESULT,
            "state": machine.phase.value,
            "assessment": "Fixture owner independently confirms the cycle is complete.",
            "business_criteria": [
                {
                    "id": identifier,
                    "passed": True,
                    "evidence": "synthetic committed fixture artifacts",
                }
                for identifier in machine.terminal_package_context.business_criterion_ids
            ],
            "global_gates": [
                {"id": name, "passed": True, "evidence": "fixture gate"}
                for name in round_close._phase_contract().TERMINAL_GLOBAL_GATE_NAMES
            ],
            "costs": {
                "tokens": "fixture unavailable",
                "money": "fixture unavailable",
                "wall clock": "account-free protocol fixture",
                "coordination": "one terminal owner",
            },
        }
        self.addCleanup(patch.stopall)
        self.terminal_owner_fixture()
        collect = ["terminal", "--context", str(context), "--collect"]
        results = [
            self.terminal_member(
                path, self.terminal_call(path, ["terminal", "--context", str(context)])
            ),
            self.terminal_call(path, collect),
        ]
        for result in results:
            self.assertTrue(result.get("goal_handoff"))
        self.assertEqual(results[0], results[1])
        self.assertIn("goal_handoff", results[0])
        return results[0]

    def terminal_runtime(self, records: Path) -> dict[str, str]:
        """The terminal-owner context's runtime, native record and catalogue."""
        return {
            "orchestrator_runtime": "claude-code",
            "execution_runtime": "claude",
            "record": str(records / "native.jsonl"),
            "catalogue": str(self.claude_catalogue),
        }

    def terminal_owner_fixture(self) -> None:
        """Stand in for the terminal owner's own runtime before its launch."""
        from tests.test_terminal_owner import TerminalOwnerTests

        TerminalOwnerTests.claude_fixture(self)

    def terminal_member(self, path: str, launched: dict[str, Any]) -> dict[str, Any]:
        """The launch's result once its owner has run; a Claude owner runs within it."""
        return launched

    def terminal_call(self, path: str, arguments: list[str]) -> dict[str, Any]:
        """Run one `round_close.py terminal` call in-process and log it as a step."""
        import io
        from contextlib import redirect_stderr, redirect_stdout

        real_step = round_close.run_step

        def fixture_gate(step: str, argv: list[str], *, cwd: Path | None = None):
            if step == "terminal/gate":
                return "fixture staged-role gate passed"
            return real_step(step, argv, cwd=cwd)

        stdout, stderr = io.StringIO(), io.StringIO()
        with (
            patch.object(round_close, "run_step", side_effect=fixture_gate),
            redirect_stdout(stdout),
            redirect_stderr(stderr),
            patch.dict(os.environ, child_environment(None)),
        ):
            status = round_close.main(arguments)
        self.assertEqual((0, ""), (status, stderr.getvalue()))
        result = dict(json.loads(stdout.getvalue().splitlines()[0]))
        with self.test_step_log.open("a", encoding="utf-8") as stream:
            stream.write(
                json.dumps(
                    {
                        "path": path,
                        "step": "terminal",
                        "argv": [
                            sys.executable,
                            str(ROOT / "tools" / "round_close.py"),
                            *arguments,
                        ],
                        "exit": status,
                        "outcome": "ok",
                        "role": None,
                    },
                    sort_keys=True,
                )
                + "\n"
            )
        return result

    def finish_closing_outcome(
        self,
        path: str,
        verification: str,
        collections: tuple[Path, ...],
        first_observation: dict[str, Any],
        *,
        guide: str | None = None,
        iteration: int = 2,
        delivery_round: int = 1,
    ) -> dict[str, Any]:
        outcome = self.publish_outcome(path, verification, guide=guide)
        self.observe_outcomes(
            path,
            (outcome,),
            first_observation["snapshot"],
            iteration=iteration,
            delivery_round=delivery_round,
            guide=guide,
        )
        resumed = self.resume_outcomes(path, verification, (outcome,), guide=guide)
        self.assertIs(resumed.get("cycle_complete"), True)
        self.terminal_cell(
            path,
            verification,
            (outcome,),
            collections,
            guide=guide,
            accounting=resumed.get("outcome_accounting"),
        )
        return resumed

    def launch_outcome(
        self,
        path: str,
        verification: str,
        collections: tuple[Path, ...] = (),
        *,
        include_ledger: bool = True,
        guide: str | None = None,
        suffix: str = "",
        budget_amendments: tuple[str, ...] = (),
    ) -> dict[str, Any]:
        """``suffix`` keeps a second launch of one cell out of the first one's records."""
        target = self.directory / f"{path}{suffix}-outcome-target"
        target.mkdir(exist_ok=True)
        args = [
            "launch-outcome",
            "--root",
            str(self.root),
            "--toolkit",
            str(ROOT),
            "--source",
            self.source,
            "--verification",
            verification,
            "--guide",
            guide or self.guide,
            "--head",
            git(self.root, "rev-parse", "HEAD"),
            "--records-root",
            str(self.records),
            "--model",
            "opus",
            "--effort",
            "xhigh",
            "--run-nonce",
            f"fixture-{path}{suffix}",
            "--target",
            str(target),
            "--out",
            str(self.records / f"outcome-{path}{suffix}"),
            "--claude-catalogue",
            str(self.claude_catalogue),
        ]
        if include_ledger:
            args.extend(("--ledger", str(self.root / self.ledger)))
        for collection in collections:
            args.extend(["--collection", str(collection)])
        for amendment in budget_amendments:
            args.extend(["--budget-amendment", amendment])
        return self.step(path, "launch-outcome", "wave_driver.py", *args)

    def launch_verify(
        self,
        path: str,
        report: str,
        *,
        collections: tuple[Path, ...] = (),
        cards: tuple[str, ...] = (),
        wave: int = 2,
        step: str = "launch-verify",
        refusal: tuple[int, str] | None = None,
        guide: str | None = None,
        suffix: str = "",
        verification: str | None = None,
        attempt_context: Path | None = None,
    ) -> dict[str, Any]:
        readings = self.directory / "required-readings.json"
        readings.write_text("[]\n", encoding="utf-8")
        output = self.records / f"verify-{path}{suffix}"
        args = [
            "launch-verify",
            "--root",
            str(self.root),
            "--toolkit",
            str(ROOT),
            "--guide",
            guide or self.guide,
            "--report",
            report,
            "--head",
            git(self.root, "rev-parse", "HEAD"),
            "--wave",
            str(wave),
            "--required-readings",
            str(readings),
            "--model",
            "opus",
            "--effort",
            "xhigh",
            "--run-nonce",
            f"fixture-{path}{suffix}",
            "--out",
            str(output),
            "--claude-catalogue",
            str(self.claude_catalogue),
        ]
        for collection in collections:
            args.extend(["--collection", str(collection)])
        for card in cards:
            args.extend(["--cards", card])
        if verification is not None:
            args.extend(["--verification", verification])
        if attempt_context is not None:
            args.extend(["--attempt-context", str(attempt_context)])
        return self.step(path, step, "wave_driver.py", *args, refusal=refusal)

    def _report_publish(
        self,
        path: str,
        report: str,
        facts: dict[str, Any],
        *,
        step: str = "report-publish",
        guide: str | None = None,
    ) -> dict[str, Any]:
        facts_path = self.directory / f"{step}-facts.json"
        facts_path.write_text(json.dumps(facts), encoding="utf-8")
        message = self.directory / f"{step}-message.txt"
        message.write_text(f"fixture {step}\n", encoding="utf-8")
        return self.step(
            path,
            step,
            "round_close.py",
            "report",
            "--root",
            str(self.root),
            "--guide",
            guide or self.guide,
            "--facts",
            str(facts_path),
            "--output",
            report,
            "--message-file",
            str(message),
            "--capture-base",
            git(self.root, "rev-parse", "HEAD"),
            "--capture-output",
            str(self.directory / f"{step}-{Path(report).stem}-capture.json"),
            "--skill",
            str(ROOT / "start-impl" / "SKILL.md"),
            "--capture-owner",
            f"fixture:{step}",
        )

    def _mid_round_observation(self, phase: str) -> None:
        # An inner re-dispatch amendment needs an `implement` observation inside
        # round 1; resume replays it before that round's verification, whose IV
        # it could not have carried.
        self.prepare_writers_close("mid_round_observation", "mid-run-1", 1)
        self.prepare_writers_close("mid_round_observation", "mid-run-2", 2)
        targets = (f"{self.source}#OP-01", f"{self.source}#OP-02")
        ledger = str(self.root / self.ledger)
        common = ("--root", str(self.root), "--ledger", ledger, "--guide", self.guide)
        tail = ("--progress-render", "--gate", "none", "--terminator", "none")
        mid = self.step(
            "mid_round_observation",
            "observe",
            "round_close.py",
            "observe",
            *common,
            "--iter",
            "1",
            "--delivery-round",
            "1",
            "--phase",
            phase,
            "--round-cost",
            "1",
            *tail,
            "--previous",
            str(self.initial_snapshot_path),
            *(arg for ref in targets for arg in ("--target-subset", ref)),
        )
        self.commit_observation(mid)
        implementation = self._manual_implementation_report(
            cards=("IMPL-1", "IMPL-2"),
            wave_status="wave 1: blocked — non-final wave close; wave 2: blocked — mid-round fixture",
        )
        path = rooted(
            self.artifact_root,
            "docs/impl-guides/fixture-e2e-impl-guide-20261024-0000-verify-report-20261024-0220.md",
        )
        iv = f"{path}#IV-01"
        verification = self._verification_report(
            implementation,
            card_outcomes={"IMPL-1": "partial", "IMPL-2": "verified"},
            path=path,
            log_path="mid_round_observation",
            findings={
                "Findings": {
                    "columns": [
                        "ID",
                        "Type",
                        "Severity",
                        "Source",
                        "Location",
                        "Problem",
                        "Recommendation",
                    ],
                    "rows": [
                        [
                            "IV-01",
                            "Fixture drift",
                            "⚠️ med.",
                            "IMPL-1",
                            "`fixture.txt`",
                            "The fixture output is stale. First found by: review — verifier. Class: singular — one named fixture file; Reach: pipeline; trigger: fixture reading; evidence: fixture",
                            "Refresh the fixture output.",
                        ]
                    ],
                },
                "Expected effects": {
                    "columns": [
                        "Finding",
                        "Observable",
                        "Read how",
                        "Value at emission",
                    ],
                    "rows": [
                        [
                            f"`{iv}`",
                            "fixture output",
                            "`python3 -c \"print('fixture')\"`",
                            "stale",
                        ]
                    ],
                },
            },
        )
        observed = self.step(
            "mid_round_observation",
            "observe",
            "round_close.py",
            "observe",
            *common,
            "--iter",
            "2",
            "--delivery-round",
            "1",
            "--phase",
            "verify dirty",
            "--round-cost",
            "0",
            *tail,
            "--previous",
            mid["snapshot"],
            "--target-subset",
            targets[0],
            "--target-subset",
            iv,
        )
        self.commit_observation(observed)
        resumed = self.resume("mid_round_observation", verification)
        expected = identity(f"{self.guide}#IMPL-1")
        self.assertEqual(
            ("verify dirty", [expected]),
            (resumed["phase"], [identity(ref) for ref in resumed["dirty"]]),
        )


class DeliveryFlowE2ETests(DeliveryFlowFixture):
    def test_repository_clone_is_outside_fixture_parent(self) -> None:
        self.assertFalse(self.root.resolve().is_relative_to(fixture_parent().resolve()))

    def test_helper_fails_without_logging_a_nonzero_toolkit_step(self) -> None:
        log = self.directory / "steps.jsonl"
        previous = os.environ.get("PLUMBRULE_E2E_STEP_LOG")
        os.environ["PLUMBRULE_E2E_STEP_LOG"] = str(log)
        try:
            with self.assertRaisesRegex(
                AssertionError, r"helper_failure/report-route: expected exit 0"
            ):
                run_toolkit_step(
                    None,
                    "helper_failure",
                    "report-route",
                    "round_close.py",
                    ["report-route", "--role", "invalid", "--runtime", "claude-code"],
                    cwd=self.root,
                )
        finally:
            if previous is None:
                os.environ.pop("PLUMBRULE_E2E_STEP_LOG", None)
            else:
                os.environ["PLUMBRULE_E2E_STEP_LOG"] = previous
        self.assertFalse(log.exists())

    def test_status_comparison_ignores_lines_removed_by_another_process(self) -> None:
        before = "?? tests/.workflow-fixture-hme74xd2/\n M tracked.py"
        after = "?? tests/.workflow-fixture-new/\n M tracked.py"

        self.assertEqual(
            {"?? tests/.workflow-fixture-new/"}, _new_status_lines(before, after)
        )

    def test_repair_round(self) -> None:
        self.prepare("repair_round", "repair-run-1", cards="IMPL-1")
        self.writer_commits("repair-run-1")
        self.close_round("repair_round", "repair-run-1", 1)
        report = self._manual_implementation_report(
            cards=("IMPL-1",),
            wave_status="wave 1: blocked — repair fixture stops before its final integration gate; wave 2: blocked — not attempted in this repair",
        )
        result = self.launch_verify(
            "repair_round",
            report,
            collections=(self.records / "repair-run-1" / "collect.json",),
            cards=("IMPL-1",),
            wave=1,
        )
        self.assertEqual("launch-verify", result["command"])
        self.assertEqual("ok", result["status"])

    def test_native_uncommitted(self) -> None:
        self._native_prepare = True
        prepared = self.prepare(
            "native_uncommitted", "native-uncommitted", cards="IMPL-1"
        )
        del self._native_prepare
        capture, commit = self._native_capture(
            "native-uncommitted",
            "Agent 1",
            "src/a.py",
            "VALUE = 'native-uncommitted'\n",
        )
        assert commit is not None
        result = self.close_round(
            "native_uncommitted",
            "native-uncommitted",
            1,
            extra=(
                "--workspace-mode",
                "shared",
                "--shared-serial",
                "--capture",
                str(capture),
                "--writer",
                commit,
            ),
        )
        self.assertEqual("ok", result["status"], (prepared, result))

    def test_native_stacked(self) -> None:
        self._rewrite_plan(both_in_wave_one=True)
        self._native_prepare = True
        self.prepare("native_stacked", "native-stacked")
        del self._native_prepare
        captures: list[Path] = []
        for agent_name, target in (("Agent 1", "src/a.py"), ("Agent 2", "src/b.py")):
            capture, commit = self._native_capture(
                "native-stacked",
                agent_name,
                target,
                f"VALUE = {agent_name!r}\n",
                commit=False,
            )
            self.assertIsNone(commit)
            captures.append(capture)
        commits = []
        for agent_name, target in (("Agent 1", "src/a.py"), ("Agent 2", "src/b.py")):
            git(self.root, "add", "--", target)
            git(self.root, "commit", "--quiet", "--message", f"native {agent_name}")
            commits.append(git(self.root, "rev-parse", "HEAD"))
        extra = ["--workspace-mode", "shared", "--shared-serial"]
        for capture in captures:
            extra.extend(["--capture", str(capture)])
        for commit in commits:
            extra.extend(["--writer", commit])
        result = self.close_round(
            "native_stacked", "native-stacked", 1, extra=tuple(extra)
        )
        self.assertEqual("ok", result["status"])

    def test_launcher_relaunch(self) -> None:
        self._prepare_delegated_fixture("launcher_relaunch", "launcher-relaunch")
        launcher_prompt, returned, model, effort = self._delegated_measure_only_return(
            "launcher-relaunch"
        )
        first = self.directory / "workflow-attempt-1"
        second = self.directory / "workflow-attempt-2"
        self._workflow_transcript(
            launcher_prompt,
            first,
            "launcher-first",
            assistant_text=returned,
            model=model,
            effort=effort,
            session_id="00000000-0000-4000-8000-000000000001",
        )
        self._workflow_transcript(
            launcher_prompt,
            second,
            "launcher-second",
            assistant_text=returned,
            model=model,
            effort=effort,
            session_id="00000000-0000-4000-8000-000000000001",
        )
        # An all-measure-only executor runs on past its empty delivery: the
        # generated pipeline's integrator stage follows the launcher.
        launch = json.loads(
            (self.records / "launcher-relaunch" / "launch-input.json").read_text()
        )
        call = next(
            row
            for row in json.loads(Path(launch["calls"]).read_text())
            if row["agent"] == "Agent 1"
        )
        integrator = next(
            stage for stage in call["workflow_stages"] if stage["role"] == "integrator"
        )
        self._workflow_transcript(
            integrator["prompt"],
            second,
            "integrator",
            assistant_text="fixture integrator\nREMEASUREMENT=PASS",
            model=integrator.get("model"),
            effort=integrator.get("effort"),
            append=True,
        )
        retained = self.step(
            "launcher_relaunch",
            "retain",
            "wave_driver.py",
            "retain",
            "launcher-relaunch",
            "--records-root",
            str(self.records),
            "--workflow-dir",
            str(first),
            "--workflow-dir",
            str(second),
        )
        self.assertTrue(retained["retained"])
        self.assertTrue(
            any(
                "launcher.attempt-2.jsonl" in row["record"]
                for row in retained["retained"]
            )
        )
        result = self.close_round(
            "launcher_relaunch",
            "launcher-relaunch",
            1,
            retain=True,
            extra=(
                "--writer",
                git(self.root, "rev-parse", "HEAD"),
                "--workflow-dir",
                str(first),
                "--workflow-dir",
                str(second),
            ),
        )
        self.assertEqual("ok", result["status"])

    def test_refused_workstream(self) -> None:
        self._rewrite_plan(both_in_wave_one=True)
        self._write_executor_act()
        self._workflow_prepare = True
        environment = dict(os.environ)
        environment["PLUMBRULE_CODEX_BINARY"] = str(self.fixture_runtime)
        try:
            self.prepare(
                "refused_workstream",
                "refused-workstream",
                environment=environment,
            )
        finally:
            del self._workflow_prepare

        run_id = "refused-workstream"
        run_dir = self.records / run_id
        launch = json.loads((run_dir / "launch-input.json").read_text())
        calls = json.loads(Path(launch["calls"]).read_text(encoding="utf-8"))
        workflow_dirs = []
        for agent_name, card, target, status in (
            ("Agent 1", "IMPL-1", "src/a.py", "FAILED"),
            ("Agent 2", "IMPL-2", "src/b.py", "OK"),
        ):
            call = next(row for row in calls if row["agent"] == agent_name)
            spec = json.loads(Path(call["workflow_executor"]).read_text())
            worktree = Path(spec["worktree"])
            git(
                self.root,
                "worktree",
                "add",
                "--quiet",
                "--detach",
                str(worktree),
                spec["base"],
            )
            _write(worktree / target, f"VALUE = {agent_name!r}\n")
            git(worktree, "add", "--", target)
            git(
                worktree,
                "commit",
                "--quiet",
                "--message",
                f"fix: fixture output [{card}]\n\n"
                f"Executed-by: codex {spec['model']} {spec['effort']} (delegated)",
            )
            commit = git(worktree, "rev-parse", "HEAD")
            delivery = json.dumps([target], separators=(",", ":"))
            body = (
                f"{agent_name} — fixture workstream — complete\n"
                f"{card}: {status}\nTerminal state: complete"
            )
            output = (
                "CODEX-EXIT=0\n"
                f"CODEX-MODEL={spec['model']}\n"
                f"CODEX-EFFORT={spec['effort']}\n"
                "CODEX-SANDBOX=workspace-write\n"
                'CODEX-USAGE={"type":"turn.completed","usage":{}}\n'
                f"CODEX-DELIVERY={delivery}\nWRAPPER-EXIT=0\n"
                f"CODEX-FINAL-BEGIN\n{body}\nCODEX-FINAL-END\n"
            )
            prefix = Path(spec["prefix"])
            output_path = Path(str(prefix) + ".out")
            output_path.write_text(output, encoding="utf-8")
            digest = hashlib.sha256(output.encode()).hexdigest()
            Path(str(prefix) + ".done").write_text(digest + "\n", encoding="utf-8")
            returned = (
                f"CODEX-OUT-SHA256={digest}\nCODEX-EXIT=0\nWRAPPER-EXIT=0\n"
                f"CODEX-DELIVERY={delivery}\n"
                f"CODEX-FINAL-BEGIN\n{body}\nCODEX-FINAL-END\n"
            )
            if agent_name == "Agent 2":
                returned = "wrapper died before publishing a receipt\n"
            Path(str(prefix) + ".launcher-return.txt").write_text(
                returned, encoding="utf-8"
            )
            Path(str(prefix) + ".integration.md").write_text(
                "| Card | Kind | Command / reading | Exit | Observed | Commit | Measured at |\n"
                "|---|---|---|---|---|---|---|\n"
                f"| {card} | test | python3 -m unittest tests.test_delivery_flow_e2e | 0 | fixture executor record | {commit} | {commit} |\n"
                f"| {card} | reading | {READING} | 0 | fixture reading recorded | none | {commit} |\n",
                encoding="utf-8",
            )
            record = Path(call["record"])
            record.parent.mkdir(parents=True, exist_ok=True)
            record.write_text(
                "".join(
                    json.dumps(row) + "\n"
                    for row in (
                        {
                            "timestamp": datetime.now(UTC).isoformat(),
                            "type": "session_meta",
                            "payload": {
                                "id": f"worker:agent-{agent_name.rsplit(' ', 1)[1].lower()}",
                                "cwd": str(worktree),
                                "git": {"commit_hash": spec["base"]},
                            },
                        },
                        {
                            "timestamp": datetime.now(UTC).isoformat(),
                            "type": "turn_context",
                            "payload": {
                                "turn_id": f"fixture-turn-{card}",
                                "model": spec["model"],
                                "effort": spec["effort"],
                            },
                        },
                        {
                            "timestamp": datetime.now(UTC).isoformat(),
                            "type": "event_msg",
                            "payload": {
                                "type": "task_started",
                                "turn_id": f"fixture-turn-{card}",
                            },
                        },
                        {
                            "timestamp": datetime.now(UTC).isoformat(),
                            "type": "event_msg",
                            "payload": {
                                "type": "task_complete",
                                "turn_id": f"fixture-turn-{card}",
                                "last_agent_message": body,
                            },
                        },
                    )
                ),
                encoding="utf-8",
            )
            stage = next(
                item for item in call["workflow_stages"] if item["role"] == "launcher"
            )
            workflow_dir = (
                self.directory / f"workflow-{agent_name.replace(' ', '-')}-launcher"
            )
            self._workflow_transcript(
                stage["prompt"],
                workflow_dir,
                f"refused-{card}",
                assistant_text=returned,
                model=stage["model"],
                effort=stage["effort"],
                session_id="00000000-0000-4000-8000-000000000001",
            )
            workflow_dirs.append(workflow_dir)
            integrator = next(
                item for item in call["workflow_stages"] if item["role"] == "integrator"
            )
            integrator_dir = (
                self.directory / f"workflow-{agent_name.replace(' ', '-')}-integrator"
            )
            self._workflow_transcript(
                integrator["prompt"],
                integrator_dir,
                f"refused-{card}-integrator",
                assistant_text="Fixture remeasurement completed.\nREMEASUREMENT=PASS",
                model=integrator["model"],
                effort=integrator["effort"],
            )
            workflow_dirs.append(integrator_dir)
            if status == "FAILED":
                fix = next(
                    item for item in call["workflow_stages"] if item["role"] == "fix"
                )
                fix_dir = (
                    self.directory / f"workflow-{agent_name.replace(' ', '-')}-fix"
                )
                self._workflow_transcript(
                    fix["prompt"],
                    fix_dir,
                    f"refused-{card}-fix",
                    assistant_text="No fix commit; the failed card remains refused.",
                    model=fix["model"],
                    effort=fix["effort"],
                )
                workflow_dirs.append(fix_dir)

        retain_args = ["retain", run_id, "--records-root", str(self.records)]
        for directory in workflow_dirs:
            retain_args.extend(("--workflow-dir", str(directory)))
        retained = self.step(
            "refused_workstream", "retain", "wave_driver.py", *retain_args
        )
        self.assertTrue(retained["retained"])
        extra = tuple(
            argument
            for directory in workflow_dirs
            for argument in ("--workflow-dir", str(directory))
        )
        result = self.close_round(
            "refused_workstream",
            run_id,
            1,
            retain=True,
            extra=extra,
            expected_status="partial",
        )
        self.assertEqual("partial", result["status"])
        close = next(step for step in result["steps"] if step["step"] == "close")
        close_result = json.loads(Path(f"{close['log']}.out").read_text())
        collect = next(
            step for step in close_result["steps"] if step["step"] == "collect"
        )
        self.assertEqual(
            "ok", collect["status"], f"refused_workstream/close-round: {close_result}"
        )
        self.assertTrue(
            any(
                refusal.startswith("Agent 2 (IMPL-2):")
                for refusal in result["handover_refusals"]
            ),
            result,
        )
        collection = json.loads((run_dir / "collect.json").read_text())
        manifest = collection["manifest"]
        cards_by_agent = {
            worker.get("agent"): set(worker.get("cards", []))
            for worker in manifest["workers"]
            if worker.get("agent")
        }
        self.assertEqual({"IMPL-1"}, cards_by_agent.get("Agent 1"), collection)
        self.assertIsNone(cards_by_agent.get("Agent 2"), collection)

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_an_unadmitted_writer_recovery_reaches_an_admitted_verifier_launch(
        self,
    ) -> None:
        previous_guide = self.guide
        legacy_guide = (
            "docs/impl-guides/fixture-e2e-unadmitted-writer-guide-20261024-0000.md"
        )
        guide_patch = patch("tests.test_delivery_flow_e2e.GUIDE", legacy_guide)
        guide_patch.start()
        self.addCleanup(guide_patch.stop)
        guide = self.guide
        for path in (guide, self.goal, self.plan):
            target = self.root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            contents = (
                (self.root / previous_guide).read_text(encoding="utf-8")
                if path == guide
                else target.read_text(encoding="utf-8")
            )
            target.write_text(contents.replace(previous_guide, guide), encoding="utf-8")
        git(self.root, "add", "--", guide, self.goal, self.plan)
        git(
            self.root,
            "commit",
            "--quiet",
            "--message",
            "fixture recovery guide with current round base",
        )
        with patch.object(
            self, "writer_commits", wraps=self.writer_commits
        ) as writer_stub:
            card_base = git(self.root, "rev-parse", "HEAD")
            product = self.root / "src" / "a.py"
            product.parent.mkdir(parents=True, exist_ok=True)
            product.write_text("VALUE = 'recovered'\n", encoding="utf-8")
            git(self.root, "add", "--", "src/a.py")
            git(self.root, "commit", "--quiet", "--message", "card bytes IMPL-1")
            card_commit = git(self.root, "rev-parse", "HEAD")
            self.assertEqual(card_base, git(self.root, "rev-parse", f"{card_commit}^"))

            decision = "docs/audits/operator-decisions-fixture-e2e.md#UW-01"
            register = self.root / decision.partition("#")[0]
            register.parent.mkdir(parents=True, exist_ok=True)
            register.write_text(
                "# Operator decisions\n\n"
                "| Decision | Guide | Cards | Commits | Reason | Operator | Status |\n"
                "|---|---|---|---|---|---|---|\n"
                f"| UW-01 | {self.guide} | IMPL-1 | {card_commit} | writer return absent | "
                "Mateusz | approved |\n",
                encoding="utf-8",
            )
            git(self.root, "add", "--", register.relative_to(self.root).as_posix())
            git(self.root, "commit", "--quiet", "--message", "approved recovery act")
            act_commit = git(self.root, "rev-parse", "HEAD")

            negative_capture = self.auxiliary_step(
                "unadmitted_negative",
                "capture",
                "round_evidence.py",
                "capture",
                "--root",
                str(self.root),
                "--expected-base",
                card_base,
                "--integration-owner",
                "orchestrator:integration-negative",
            )
            negative_capture_path = self.directory / "unadmitted-negative-capture.json"
            negative_capture_path.write_text(
                json.dumps(negative_capture), encoding="utf-8"
            )
            negative_collection = self.auxiliary_step(
                "unadmitted_negative",
                "collect",
                "round_evidence.py",
                "collect",
                "--root",
                str(self.root),
                "--guide",
                self.guide,
                "--wave",
                "1",
                "--capture",
                str(negative_capture_path),
                "--admitted-head",
                act_commit,
                "--cards",
                "IMPL-1",
                "--integration-only",
                "--integration-path",
                "src/a.py",
                "--integration-repair",
                "src/a.py=negative control carries the card commit under integration ownership",
            )
            negative_collection_path = (
                self.directory / "unadmitted-negative-collection.json"
            )
            negative_collection_path.write_text(
                json.dumps(negative_collection), encoding="utf-8"
            )

            recovered = self.auxiliary_step(
                "unadmitted_recovery",
                "capture",
                "round_evidence.py",
                "capture",
                "--root",
                str(self.root),
                "--expected-base",
                card_base,
                "--agent",
                "Agent 1",
                "--runtime",
                "codex",
                "--unadmitted",
                decision,
            )
            self.assertEqual(
                (decision, [card_commit], "none"),
                (
                    recovered["unadmitted_writer"]["decision"],
                    recovered["unadmitted_writer"]["commits"],
                    recovered["unadmitted_writer"]["native_record"],
                ),
            )
            recovery_capture_path = self.directory / "unadmitted-recovery-capture.json"
            recovery_capture_path.write_text(json.dumps(recovered), encoding="utf-8")
            act_capture = self.auxiliary_step(
                "unadmitted_recovery",
                "capture-act-integration",
                "round_evidence.py",
                "capture",
                "--root",
                str(self.root),
                "--expected-base",
                card_commit,
                "--integration-owner",
                "orchestrator:integration-unadmitted-act",
            )
            act_capture_path = self.directory / "unadmitted-act-integration.json"
            act_capture_path.write_text(json.dumps(act_capture), encoding="utf-8")
            collected = self.auxiliary_step(
                "unadmitted_recovery",
                "collect",
                "round_evidence.py",
                "collect",
                "--root",
                str(self.root),
                "--guide",
                self.guide,
                "--wave",
                "1",
                "--capture",
                str(recovery_capture_path),
                "--capture",
                str(act_capture_path),
                "--admitted-head",
                act_commit,
                "--cards",
                "IMPL-1",
            )
            run_id = "unadmitted-recovery"
            run_dir = self.records / run_id
            run_dir.mkdir(parents=True)
            (run_dir / "launch-input.json").write_text(
                json.dumps({"wave": 1}), encoding="utf-8"
            )
            (run_dir / "collect.json").write_text(
                json.dumps(collected), encoding="utf-8"
            )
            receipt = next(
                row
                for row in collected["receipts"]
                if row["owner"] == recovered["owner"]
            )
            self.assertEqual(["IMPL-1"], receipt["cards"])
            self.assertEqual(
                [recovered["unadmitted_writer"]], collected["unadmitted_writer"]
            )

            deviation = (
                "unadmitted-writer: IMPL-1 — launch not admitted; decision `"
                + decision
                + f"`; commits `{card_commit}`; native record none; tier unknown; "
                "model unknown; effort unknown; cost unknown"
            )
            report = self._manual_implementation_report(
                cards=("IMPL-1",), deviations=f"- {deviation}"
            )
            report_collection = self._include_report_commit(
                "unadmitted_recovery", run_id, "IMPL-1"
            )

            self.assertFalse((run_dir / "Agent 1.jsonl").exists())
            self.assertFalse(
                any(path.suffix == ".jsonl" for path in run_dir.rglob("*"))
            )
            worktree_lines = git(
                self.root, "worktree", "list", "--porcelain"
            ).splitlines()
            self.assertEqual(
                1, sum(line.startswith("worktree ") for line in worktree_lines)
            )
            writer_stub.assert_not_called()

            negative = self.launch_verify(
                "unadmitted_recovery_negative",
                report,
                collections=(negative_collection_path, report_collection),
                cards=("IMPL-1",),
                wave=1,
                refusal=(1, ""),
            )
            self.assertIn(
                "missing card receipts: IMPL-1",
                json.dumps(negative),
                json.dumps(negative),
            )
            verified = self.launch_verify(
                "unadmitted_recovery_positive",
                report,
                collections=(run_dir / "collect.json", report_collection),
                cards=("IMPL-1",),
                wave=1,
            )
            self.assertEqual(
                ("ok", "launch-verify"),
                (verified["status"], verified["command"]),
            )
            unchanged = subprocess.run(
                [
                    "git",
                    "-C",
                    str(self.root),
                    "diff",
                    "--quiet",
                    card_commit,
                    "HEAD",
                    "--",
                    "src",
                ],
                env=child_environment(None),
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(0, unchanged.returncode)

    def test_an_agent_the_caller_captured_runs_no_writer_step_in_close_round(
        self,
    ) -> None:
        # v92 (NOP Flutter parity, run ac5-w1): the only card of a repair round is
        # orchestrator-owned, so its prepared agent is never launched and close-round's
        # writer capture refused for want of a native record. A capture the caller
        # supplies, here the operator-approved unadmitted one, closes that agent.
        self.prepare("supplied_capture", "supplied-run", cards="IMPL-1")
        (self.root / "src" / "a.py").write_text("VALUE = 'orchestrator'\n")
        git(self.root, "add", "--", "src/a.py")
        git(self.root, "commit", "--quiet", "--message", "orchestrator evidence")
        commit = git(self.root, "rev-parse", "HEAD")
        decision = "docs/audits/operator-decisions-fixture-e2e.md#UW-01"
        register = self.root / decision.partition("#")[0]
        register.parent.mkdir(parents=True, exist_ok=True)
        register.write_text(
            "| Decision | Guide | Cards | Commits | Reason | Operator | Status |\n"
            "|---|---|---|---|---|---|---|\n"
            f"| UW-01 | {self.guide} | IMPL-1 | {commit} | orchestrator-owned card | "
            "Mateusz | approved |\n"
        )
        git(self.root, "add", "--", decision.partition("#")[0])
        git(self.root, "commit", "--quiet", "--message", "approved recovery act")
        recovered = self.auxiliary_step(
            "supplied_capture",
            "capture",
            "round_evidence.py",
            "capture",
            "--root",
            str(self.root),
            "--expected-base",
            git(self.root, "log", "--diff-filter=A", "--format=%H", "--", self.guide),
            "--agent",
            "Agent 1",
            "--runtime",
            "claude-code",
            "--unadmitted",
            decision,
        )
        capture = self.directory / "supplied-capture.json"
        capture.write_text(json.dumps(recovered), encoding="utf-8")
        result = self.close_round(
            "supplied_capture",
            "supplied-run",
            1,
            final=True,
            extra=(
                *("--writer", commit, "--capture", str(capture)),
                *("--skip", "honouring=no writer was launched"),
            ),
        )
        collected = json.loads(
            (self.records / "supplied-run" / "collect.json").read_text()
        )
        self.assertEqual(
            (
                "ok",
                [
                    "retain",
                    "close",
                    "collect",
                    "readiness",
                    "clone",
                    "target-gate",
                    "readings",
                ],
            ),
            (result["status"], [step["step"] for step in result["steps"]]),
        )
        self.assertEqual(
            [[recovered["owner"], ["IMPL-1"]]],
            [
                [row["owner"], row["cards"]]
                for row in collected["receipts"]
                if row["cards"]
            ],
        )

    def test_skipped_card(self) -> None:
        self._rewrite_plan(both_in_wave_one=True)
        self.prepare("skipped_card", "skipped-run")
        self._no_op_collection("skipped_card", "skipped-run", "IMPL-1")
        self.writer_commits("skipped-run", cards=("IMPL-2",))
        self.close_round("skipped_card", "skipped-run", 1)
        report = self._manual_implementation_report(
            cards=("IMPL-1", "IMPL-2"),
            outcome="implemented",
            card_outcomes={"IMPL-1": "skipped", "IMPL-2": "implemented"},
            wave_status="wave 1: blocked — skipped-card fixture does not run final integration",
        )
        report_collection = self._include_report_commit(
            "skipped_card", "skipped-run", "IMPL-2"
        )
        verified = self.launch_verify(
            "skipped_card",
            report,
            collections=(
                self.records / "skipped-run" / "collect.json",
                report_collection,
            ),
            cards=("IMPL-1", "IMPL-2"),
            wave=1,
        )
        self.assertEqual(
            ("ok", "launch-verify"), (verified["status"], verified["command"])
        )

    def test_multi_collection_verify(self) -> None:
        self.prepare_writers_close("multi_collection_verify", "multi-run-1", 1)
        self.prepare_writers_close("multi_collection_verify", "multi-run-2", 2)
        report = self._manual_implementation_report(
            cards=("IMPL-1", "IMPL-2"),
            wave_status="wave 1: blocked — non-final wave close; wave 2: blocked — multi-collection verification path",
        )
        result = self.launch_verify(
            "multi_collection_verify",
            report,
            collections=tuple(
                self.records / run / "collect.json"
                for run in ("multi-run-1", "multi-run-2")
            ),
            cards=("IMPL-1", "IMPL-2"),
            wave=2,
        )
        self.assertEqual(("ok", "launch-verify"), (result["status"], result["command"]))

    def test_collect_adoption(self) -> None:
        self.prepare("collect_adoption", "adoption-run", cards="IMPL-1")
        self._adopt_extra = True
        self.writer_commits("adoption-run")
        del self._adopt_extra
        result = self.close_round(
            "collect_adoption",
            "adoption-run",
            1,
            extra=(
                "--integration-path",
                "src/adopted.py",
                "--integration-repair",
                "src/adopted.py=approved fixture adoption",
            ),
        )
        adoptions = json.loads(
            (self.records / "adoption-run" / "collect.json").read_text()
        )["integration_adoption"]
        self.assertEqual("ok", result["status"])
        self.assertEqual("src/adopted.py", adoptions[0]["path"])

    def test_close_round_integrates_a_declared_pending_path_without_a_gap_commit(
        self,
    ) -> None:
        run_id = "declared_integration_path"
        self.prepare("declared_integration_path", run_id, cards="IMPL-1")
        reserved_head = git(self.root, "rev-parse", "HEAD")
        self.writer_commits(run_id)
        path = "src/integrator.py"
        target = self.root / path
        target.write_text("VALUE = 'integrator'\n", encoding="utf-8")
        message = self.directory / "integration-message.txt"
        message.write_text("chore: integrate declared path\n", encoding="utf-8")

        result = self.close_round(
            "declared_integration_path",
            run_id,
            1,
            extra=(
                "--message-file",
                str(message),
                "--integration-path",
                path,
                "--integration-repair",
                f"{path}=approved fixture integration",
            ),
        )

        self.assertEqual("ok", result["status"])
        self.assertEqual(
            [
                f"docs: record wave 1 collected for {self.guide}",
                "chore: integrate declared path",
                "writer Agent 1",
            ],
            git(self.root, "log", "--format=%s", f"{reserved_head}..HEAD").splitlines(),
        )
        self.assertEqual("VALUE = 'integrator'", git(self.root, "show", f"HEAD:{path}"))

    # --- the wave's stage rows and each Claude writer's own report file ----------------

    def stage_table(self) -> Path:
        head, _, tail = (self.root / self.ledger).name.rpartition("-ledger-")
        return (self.root / self.ledger).with_name(f"{head}-stages-{tail}")

    def stage_cells(self) -> list[str]:
        lines = self.stage_table().read_text(encoding="utf-8").splitlines()
        rows = round_close._register_rows(lines, round_close.STAGE_HEADER, step="test")
        return [
            row[1]
            for _, row in rows[2]
            if row[0].strip("`") == self.guide and row[1] != "**owed**"
        ]

    def wave_cell(self, run_id: str, wave: int, state: str) -> str:
        return (
            f"**in flight** — wave {wave} of 2 {state} · dispatch `{run_id}` · run "
            f"`{(self.records / run_id).resolve()}`"
        )

    def head_paths(self, revision: str = "HEAD") -> list[str]:
        return sorted(
            git(self.root, "show", "--format=", "--name-only", revision).splitlines()
        )

    def test_prepare_commits_the_launched_row_in_its_reservation_commit(self) -> None:
        prepared = self.prepare("stage_row_start", "rw-run-1", wave=1)
        table = self.stage_table().relative_to(self.root).as_posix()
        cell = self.wave_cell("rw-run-1", 1, "launched")
        self.assertEqual(sorted([self.ledger, table]), self.head_paths())
        self.assertEqual(
            {"state": "written", "table": table, "cell": cell}, prepared["stage_row"]
        )
        self.assertEqual([cell], self.stage_cells())
        self.assertEqual("", git(self.root, "status", "--porcelain"))

    def assert_start_skipped(self, reason: str, path: str) -> dict[str, Any]:
        reserved = git(self.root, "rev-parse", "HEAD")
        prepared = self.prepare(path, "rw-run-1", wave=1)
        self.assertEqual("skipped", prepared["stage_row"]["state"])
        self.assertIn(reason, prepared["stage_row"]["reason"])
        self.assertEqual([self.ledger], self.head_paths())
        self.assertEqual(reserved, git(self.root, "rev-parse", "HEAD~1"))
        self.assertEqual(
            (False, 0), (prepared["launched"], prepared["tier_resolution_exit"])
        )
        return prepared

    def test_a_table_naming_another_cycle_plan_takes_no_start_row(self) -> None:
        table = self.stage_table()
        text = table.read_text(encoding="utf-8")
        plan = next(
            line for line in text.splitlines() if line.startswith("**Cycle plan:**")
        )
        table.write_text(
            text.replace(plan, "**Cycle plan:** `docs/impl-guides/other.md`"),
            encoding="utf-8",
        )
        git(self.root, "commit", "--quiet", "--all", "--message", "foreign table")
        self.assert_start_skipped("names Cycle plan", "stage_row_foreign")

    def test_a_dirty_table_takes_no_start_row_and_keeps_its_bytes(self) -> None:
        table = self.stage_table()
        table.write_text(table.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        dirty = table.read_bytes()
        self.assert_start_skipped("not a clean committed table", "stage_row_dirty")
        self.assertEqual(dirty, table.read_bytes())

    def test_a_guide_whose_impl_is_done_takes_no_start_row(self) -> None:
        table = self.stage_table()
        report = self.root / "docs/impl-guides/fixture-report.md"
        report.parent.mkdir(parents=True, exist_ok=True)
        report.write_text("# A finished report\n", encoding="utf-8")
        git(self.root, "add", "--", report.relative_to(self.root).as_posix())
        round_close.stage_row(
            stages=table,
            guide=self.guide,
            implementation="done — `docs/impl-guides/fixture-report.md`",
            verification="**owed**",
            outcome="**owed**",
        )
        git(self.root, "commit", "--quiet", "--all", "--message", "impl done")
        committed = table.read_bytes()
        self.assert_start_skipped("never to **in flight**", "stage_row_done")
        self.assertEqual(committed, table.read_bytes())

    def test_a_ledger_with_no_paired_table_takes_no_start_row(self) -> None:
        git(self.root, "rm", "--quiet", "--", self.stage_table().as_posix())
        # A committed table that disappears is a contradiction, so none ever was.
        git(self.root, "update-ref", "-d", "HEAD")
        git(self.root, "commit", "--quiet", "--message", "no table")
        self.assert_start_skipped("no stage table is paired", "stage_row_none")

    def test_two_waves_commit_three_stage_rows_in_order_and_the_final_close_adds_none(
        self,
    ) -> None:
        table = self.stage_table().relative_to(self.root).as_posix()
        self.prepare("stage_row_chain", "rw-run-1", wave=1)
        self.writer_commits("rw-run-1")
        before = git(self.root, "rev-parse", "HEAD")
        first = self.close_round("stage_row_chain", "rw-run-1", 1)
        self.assertEqual("ok", first["status"])
        commits = git(self.root, "log", "--format=%H", f"{before}..HEAD").splitlines()
        self.assertEqual(2, len(commits), "the writer's pick, then the one row")
        self.assertEqual([table], self.head_paths())
        end = git(self.root, "rev-parse", "HEAD")
        self.assertEqual(
            (first["integration_head"], False),
            (git(self.root, "rev-parse", "HEAD~1"), first["integration_head"] == end),
        )
        # The handed `prepare` names the row's commit, and it prepares at that base.
        handed = first["next_command"].split()
        self.assertEqual(end, handed[handed.index("2") + 1])
        self.assertEqual(
            [
                self.wave_cell("rw-run-1", 1, "launched"),
                self.wave_cell("rw-run-1", 1, "collected"),
            ],
            self.stage_cells(),
        )
        self.prepare("stage_row_chain", "rw-run-2", wave=2)
        self.writer_commits("rw-run-2")
        final = self.close_round("stage_row_chain", "rw-run-2", 2, final=True)
        self.assertEqual("ok", final["status"])
        self.assertEqual(
            (final["integration_head"], True),
            (
                git(self.root, "rev-parse", "HEAD"),
                f"--integration-base {final['integration_head']} "
                in final["next_command"],
            ),
        )
        self.assertEqual(
            [
                self.wave_cell("rw-run-1", 1, "launched"),
                self.wave_cell("rw-run-1", 1, "collected"),
                self.wave_cell("rw-run-2", 2, "launched"),
            ],
            self.stage_cells(),
        )
        self.assertEqual("skipped", final["stage_row"]["state"])

    def test_the_verifier_reuses_the_final_close_gate_after_the_report_commit(
        self,
    ) -> None:
        boundary = self.root / ".plumbrule" / "full-gate-boundary.json"
        boundary.parent.mkdir(exist_ok=True)
        boundary.write_text(
            json.dumps(
                {
                    "schema": "plumbrule-full-gate-boundary-v2",
                    "receipt_roles": ["implementation", "verification"],
                    "reason": "the fixture gate reads no lifecycle report",
                }
            ),
            encoding="utf-8",
        )
        git(self.root, "add", "--force", "--", str(boundary))
        git(self.root, "commit", "--quiet", "--message", "declare the gate boundary")
        path, runs = "gate_reuse", ("reuse-run-1", "reuse-run-2")
        for wave, run_id in enumerate(runs, 1):
            self.prepare(path, run_id, wave=wave)
            self.writer_commits(run_id)
            self.close_round(path, run_id, wave, final=wave == 2)
        close = self.records / runs[-1] / "close-round"
        record = json.loads((close / "target-gate.record.json").read_text())
        facts_of = self._report_facts

        def facts_with_the_run(*args: Any, **kwargs: Any) -> dict[str, Any]:
            facts = facts_of(*args, **kwargs)
            facts["sections"]["Full-gate runs"] = f"```json\n{json.dumps(record)}\n```"
            return facts

        with patch.object(self, "_report_facts", facts_with_the_run):
            report = self.stub_implementation_report(path, runs)

        def reuse() -> tuple[bool, list[str]]:
            read = round_evidence.full_gate_reuse(
                self.root,
                record["measured"],
                implementation_report=report,
                gate="full regression",
                command=shlex.join(record["argv"]),
                environment=close / "target-gate.log.environment.json",
            )
            return read["reusable"], read["reasons"]

        self.assertEqual((True, []), reuse())
        (self.root / "src" / "a.py").write_text("# changed\n", encoding="utf-8")
        git(self.root, "commit", "--quiet", "--all", "--message", "a real change")
        self.assertEqual((False, ["gate input changed: src/a.py"]), reuse())

    def test_a_repeated_close_adds_no_commit_and_hands_the_row_commit_as_the_base(
        self,
    ) -> None:
        self.prepare("stage_row_repeat", "rw-run-1", wave=1)
        self.writer_commits("rw-run-1")
        first = self.close_round("stage_row_repeat", "rw-run-1", 1)
        head = git(self.root, "rev-parse", "HEAD")
        again = self.close_round("stage_row_repeat", "rw-run-1", 1)
        self.assertEqual(("ok", "done"), (again["status"], again["stage_row"]["state"]))
        self.assertEqual(head, git(self.root, "rev-parse", "HEAD"))
        self.assertEqual(first["stage_row"]["cell"], again["stage_row"]["cell"])
        self.assertIn(f" 2 {head} ", again["next_command"])

    def test_a_close_that_is_not_ok_writes_no_stage_row(self) -> None:
        self.prepare("stage_row_blocked", "rw-run-1", wave=1)
        reserved = git(self.root, "rev-parse", "HEAD")
        # No writer left a record, so the close fails with exit 1.
        closed = self.close_round(
            "stage_row_blocked", "rw-run-1", 1, expected_status="failed"
        )
        self.assertEqual(
            (
                {
                    "state": "skipped",
                    "reason": "the close is failed; no row is written",
                },
                reserved,
                [self.wave_cell("rw-run-1", 1, "launched")],
            ),
            (
                closed["stage_row"],
                git(self.root, "rev-parse", "HEAD"),
                self.stage_cells(),
            ),
        )

    CLOSE_STEPS = [
        ("retain", "skipped"),
        ("precommit-agent-1", "ok"),
        ("stage-agent-1", "ok"),
        ("commit-agent-1", "ok"),
        ("capture-agent-1", "ok"),
        ("close", "ok"),
        ("clone", "ok"),
        ("readings", "ok"),
    ]

    def close_over_reports(self, path: str, reports: str) -> None:
        """Close wave 1 with the run's `reports/` untouched, planted or deleted."""
        prepared = self.prepare(path, "rw-run-1", wave=1)
        directory = Path(prepared["run_dir"]) / "reports"
        self.assertTrue(directory.is_dir())
        if reports == "planted":
            (directory / "agent1-workstream-A.md").write_text(
                "unrelated bytes\n", encoding="utf-8"
            )
        if reports == "deleted":
            shutil.rmtree(directory)
        self.writer_commits("rw-run-1")
        closed = self.close_round(path, "rw-run-1", 1)
        collected = json.loads(
            (self.records / "rw-run-1" / "collect.json").read_text(encoding="utf-8")
        )
        self.assertEqual(
            (
                "ok",
                self.CLOSE_STEPS,
                [
                    ("agent-1/writer", ["IMPL-1"], "complete", "normal", ["src/a.py"]),
                    ("integration", [], "complete", "normal", ["src/a.py"]),
                ],
            ),
            (
                closed["status"],
                [(step["step"], step["status"]) for step in closed["steps"]],
                [
                    (
                        "integration"
                        if receipt["owner"].startswith("orchestrator:")
                        else receipt["owner"],
                        receipt["cards"],
                        receipt["terminal_state"],
                        receipt["collector_status"],
                        receipt["actual_changed_paths"],
                    )
                    for receipt in collected["receipts"]
                ],
            ),
        )

    def test_a_close_over_an_untouched_reports_directory(self) -> None:
        self.close_over_reports("reports_untouched", "untouched")

    def test_a_close_over_a_planted_reports_file_is_the_same_close(self) -> None:
        self.close_over_reports("reports_planted", "planted")

    def test_a_close_over_a_deleted_reports_directory_is_the_same_close(self) -> None:
        self.close_over_reports("reports_deleted", "deleted")

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_a_delegated_codex_executor_brief_names_no_report_file(self) -> None:
        run_id = "delegated-report"
        prepared = self._prepare_delegated_fixture("delegated_report", run_id)
        run_dir = Path(prepared["run_dir"])
        calls = json.loads(Path(prepared["calls"]).read_text(encoding="utf-8"))
        guide = self.root / self.guide
        for call in calls:
            self.assertIn("workflow_executor", call)
            wave_driver.validate_writer_call(
                guide, guide.read_text(encoding="utf-8"), 1, call, cards=("IMPL-1",)
            )
            brief = Path(call["writer_dispatch"]["brief"]).read_text(encoding="utf-8")
            self.assertNotIn("write this same report verbatim", brief)
            self.assertNotIn(str(run_dir / "reports"), brief)
        self.assertTrue((run_dir / "reports").is_dir())

    def test_collect_admits_a_writer_change_to_a_scoped_test_module_shard(self) -> None:
        module, shard = "tests/test_scope.py", "tests/test_scope_2.py"
        (self.root / "tests").mkdir()
        (self.root / module).write_text("VALUE = 'base'\n", encoding="utf-8")
        (self.root / shard).write_text("VALUE = 'shard'\n", encoding="utf-8")
        guide = self.root / self.guide
        text = guide.read_text(encoding="utf-8")
        text = text.replace("- Files: `src/a.py`", f"- Files: `{module}`", 1)
        text = text.replace(
            "files: `src/a.py`",
            f"files: `{module}`",
            1,
        )
        guide.write_text(text, encoding="utf-8")
        git(self.root, "add", "--", self.guide, module, shard)
        git(
            self.root, "commit", "--quiet", "--message", "fixture: scope a split module"
        )

        run_id = "scoped_module_shard"
        self.prepare("scoped_module_shard", run_id, cards="IMPL-1")
        launch = json.loads(
            (self.records / run_id / "launch-input.json").read_text(encoding="utf-8")
        )
        agent = next(row for row in launch["agents"] if row["name"] == "Agent 1")
        self.assertEqual(["tests/test_scope.py"], agent["files"])
        self.writer_commits(run_id)
        worktree = Path(agent["worktree"])
        (worktree / shard).write_text("VALUE = 'writer shard'\n", encoding="utf-8")
        git(worktree, "add", "--", shard)
        git(
            worktree,
            "commit",
            "--quiet",
            "--message",
            "writer Agent 1 shard [IMPL-1]",
        )
        result = self.close_round("scoped_module_shard", run_id, 1)
        collected = json.loads((self.records / run_id / "collect.json").read_text())
        writer = next(
            row
            for row in collected["manifest"]["workers"]
            if row.get("agent") == "Agent 1"
        )

        self.assertEqual("ok", result["status"])
        self.assertEqual({module, shard}, set(writer["owned_paths"]))

    def test_an_adopted_path_another_agent_owns_closes_the_wave(self) -> None:
        # v91 (NOP Flutter parity, run fu2-w1): Agent 1 rewrote a row of a register
        # Agent 2 owns, the integration owner adopted it, and collect refused the
        # wave as an overlap of two named writers. An adopted path is the integration
        # owner's claim, so the writer that produced it does not claim it again.
        gaps = "docs/gaps.md"
        guide = self.root / self.guide
        text = guide.read_text(encoding="utf-8").replace("**Wave:** 2", "**Wave:** 1")
        text = text.replace(
            "### Guide execution wave 2 (after wave 1)\n- **Agent 2 — Workstream B: fixture second** — IMPL-2 — files: `src/b.py`",
            f"- **Agent 2 — Workstream B: fixture second** — IMPL-2 — files: `src/b.py`, `{gaps}`",
        )
        guide.write_text(
            text.replace("- Files: `src/b.py`", f"- Files: `src/b.py`, `{gaps}`"),
            encoding="utf-8",
        )
        _write(
            self.root / gaps, "| G-27 | base |\n|---|---|\n| keep |\n| G-29 | base |\n"
        )
        git(self.root, "add", "--", self.guide, gaps)
        git(self.root, "commit", "--quiet", "--message", "fixture: Agent 2 owns gaps")
        self.prepare("adopted_overlap", "adopted-overlap", cards="IMPL-1,IMPL-2")
        launch = json.loads(
            (self.records / "adopted-overlap" / "launch-input.json").read_text()
        )
        for agent, row in zip(launch["agents"], ("G-29", "G-27"), strict=True):
            worktree = Path(agent["worktree"])
            body = (worktree / gaps).read_text(encoding="utf-8")
            new = body.replace(f"| {row} | base |", f"| {row} | {agent['name']} |")
            (worktree / gaps).write_text(new, encoding="utf-8")
            git(worktree, "commit", "--quiet", "--all", "--message", f"{row} row")
            Path(agent["record"]).parent.mkdir(parents=True, exist_ok=True)
            Path(agent["record"]).write_text(
                json.dumps(
                    {
                        "type": "assistant",
                        "agentId": f"{agent['name'].lower().replace(' ', '-')}/writer",
                        "timestamp": datetime.now(UTC).isoformat(),
                        "model": agent["model"],
                        "effort": agent["effort"],
                        "message": {
                            "content": [{"type": "text", "text": "fixture writer"}],
                            "stop_reason": "end_turn",
                        },
                    }
                )
                + "\n",
                encoding="utf-8",
            )
        result = self.close_round(
            "adopted_overlap",
            "adopted-overlap",
            1,
            extra=(
                "--integration-path",
                gaps,
                "--integration-repair",
                f"{gaps}=IMPL-1 rewrites row G-29 of Agent 2's register",
            ),
        )
        collected = json.loads(
            (self.records / "adopted-overlap" / "collect.json").read_text()
        )
        self.assertEqual(
            (
                result["status"],
                sorted(c for w in collected["manifest"]["workers"] for c in w["cards"]),
                [
                    (row["agent"], row["path"])
                    for row in collected["integration_adoption"]
                ],
            ),
            ("ok", ["IMPL-1", "IMPL-2"], [("Agent 1", gaps)]),
        )

    def test_measure_only(self) -> None:
        self._rewrite_plan(measure_only=True)
        self.prepare("measure_only", "measure-only-run", cards="IMPL-1")
        self.writer_commits("measure-only-run")
        result = self.close_round("measure_only", "measure-only-run", 1)
        self.assertEqual("ok", result["status"])

    def test_mid_round_observation_under_another_phase_label(self) -> None:
        self._mid_round_observation("verify")

    def test_sibling_runs_close(self) -> None:
        self._rewrite_plan(both_in_wave_one=True)
        self.prepare("sibling_runs_close", "sibling-run-1", cards="IMPL-1")
        self.prepare("sibling_runs_close", "sibling-run-2", cards="IMPL-2")
        self.writer_commits("sibling-run-1")
        self.writer_commits("sibling-run-2")
        result = self.close_round(
            "sibling_runs_close",
            "sibling-run-2",
            1,
            extra=("--with-run", "sibling-run-1"),
        )
        self.assertEqual("ok", result["status"])


class NewDeliveryFlowE2ETests(DeliveryFlowE2ETests):
    artifact_root = LAYOUT_NEW_ROOT
