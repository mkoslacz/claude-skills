"""Executable and structural contract for the prototype readiness handoff."""

from __future__ import annotations

import json
import re
import subprocess
import unittest
from pathlib import Path

from tests.node_runtime import resolve_supported_node


ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "design-prototype" / "tools"
SKILL = ROOT / "design-prototype" / "SKILL.md"
FIXTURES = TOOLS / "test" / "implementation-package" / "fixtures" / "api-backed-ready"
IMPL_GUIDE = ROOT / "impl-guide" / "SKILL.md"
ADMISSION = ROOT / "references" / "prototype-implementation-package.md"
INTAKE = ROOT / "references" / "operator-intake-research.md"
MERGE_SKILL = ROOT / "merge-reviews" / "SKILL.md"
CYCLE_SKILL = ROOT / "review-cycle" / "SKILL.md"
PHASE_MACHINE = ROOT / "references" / "prototype-delivery-phase-machine.md"

PACKAGE_ADMISSION_FIXTURE = r"""
{
  "packagePath": "deliveries/ready.json",
  "prototype": {"revision": "0123456789abcdef0123456789abcdef01234567"},
  "targets": [
    {
      "targetId": "TARGET-BOOKING",
      "concerns": [
        "UI", "domain", "data", "API", "integration", "migration",
        "security", "observability", "testing"
      ]
    }
  ],
  "stableIds": {
    "actions": ["ACTION-BOOKING-OPEN"],
    "businessRules": ["RULE-BOOKING-VALIDATION", "POLICY-BOOKING-AUTHZ"],
    "fields": ["FIELD-BOOKING-STATUS"],
    "endpoints": ["ENDPOINT-BOOKING-CREATE"],
    "integrations": ["INTEGRATION-BOOKING-API"],
    "implementationTargets": ["MIGRATION-BOOKING-V1"],
    "events": ["EVENT-BOOKING-CREATED"],
    "acceptanceCriteria": ["ACCEPTANCE-BOOKING-CREATE"]
  }
}
"""

PACKAGE_REVISION = "0123456789abcdef0123456789abcdef01234567"
PACKAGE_ADMISSION_FORWARD_FIXTURE = f"""\
# Package admission forward fixture

## Validator

`deliveries/ready.json`: valid IMPLEMENTATION_READY

## Package concern coverage

| Concern unit | Package specification refs | OP finding |
|---|---|---|
| `TARGET-BOOKING/UI` | `deliveries/ready.json@{PACKAGE_REVISION}::ACTION-BOOKING-OPEN` | `OP-01` |
| `TARGET-BOOKING/domain` | `deliveries/ready.json@{PACKAGE_REVISION}::RULE-BOOKING-VALIDATION` | `OP-02` |
| `TARGET-BOOKING/data` | `deliveries/ready.json@{PACKAGE_REVISION}::FIELD-BOOKING-STATUS` | `OP-03` |
| `TARGET-BOOKING/API` | `deliveries/ready.json@{PACKAGE_REVISION}::ENDPOINT-BOOKING-CREATE` | `OP-04` |
| `TARGET-BOOKING/integration` | `deliveries/ready.json@{PACKAGE_REVISION}::INTEGRATION-BOOKING-API` | `OP-05` |
| `TARGET-BOOKING/migration` | `deliveries/ready.json@{PACKAGE_REVISION}::MIGRATION-BOOKING-V1` | `OP-06` |
| `TARGET-BOOKING/security` | `deliveries/ready.json@{PACKAGE_REVISION}::POLICY-BOOKING-AUTHZ` | `OP-07` |
| `TARGET-BOOKING/observability` | `deliveries/ready.json@{PACKAGE_REVISION}::EVENT-BOOKING-CREATED` | `OP-08` |
| `TARGET-BOOKING/testing` | `deliveries/ready.json@{PACKAGE_REVISION}::ACCEPTANCE-BOOKING-CREATE` | `OP-09` |

## Findings

| ID | Finding |
|---|---|
| OP-01 | UI trace |
| OP-02 | domain trace |
| OP-03 | data trace |
| OP-04 | API trace |
| OP-05 | integration trace |
| OP-06 | migration trace |
| OP-07 | security trace |
| OP-08 | observability trace |
| OP-09 | testing trace |

## Expected effects

| Finding | Observable |
|---|---|
| OP-01 | mutable target implementation |
| OP-02 | mutable target implementation |
| OP-03 | mutable target implementation |
| OP-04 | mutable target implementation |
| OP-05 | mutable target implementation |
| OP-06 | mutable target implementation |
| OP-07 | mutable target implementation |
| OP-08 | mutable target implementation |
| OP-09 | mutable target implementation |

## Execution preview

| Finding | What changes |
|---|---|
| OP-01 | UI trace |
| OP-02 | domain trace |
| OP-03 | data trace |
| OP-04 | API trace |
| OP-05 | integration trace |
| OP-06 | migration trace |
| OP-07 | security trace |
| OP-08 | observability trace |
| OP-09 | testing trace |

## Handoff
- Source: `deliveries/ready.json`
- Scope: `OP-01`, `OP-02`, `OP-03`, `OP-04`, `OP-05`, `OP-06`, `OP-07`, `OP-08`, `OP-09`
- State: `reviewed`
- Evidence: validator
- Next: cards

## Cards

### IMPL-01: UI
**Source:** `docs/audits/operator-findings-prototype-package.md#OP-01`
**Source:** `docs/audits/product-review.md#PR-01`
**Specification refs:** `deliveries/ready.json@{PACKAGE_REVISION}::ACTION-BOOKING-OPEN`

### IMPL-02: domain
**Source:** `docs/audits/operator-findings-prototype-package.md#OP-02`
**Specification refs:** `deliveries/ready.json@{PACKAGE_REVISION}::RULE-BOOKING-VALIDATION`

### IMPL-03: data
**Source:** `docs/audits/operator-findings-prototype-package.md#OP-03`
**Specification refs:** `deliveries/ready.json@{PACKAGE_REVISION}::FIELD-BOOKING-STATUS`

### IMPL-04: API
**Source:** `docs/audits/operator-findings-prototype-package.md#OP-04`
**Specification refs:** `deliveries/ready.json@{PACKAGE_REVISION}::ENDPOINT-BOOKING-CREATE`

### IMPL-05: integration
**Source:** `docs/audits/operator-findings-prototype-package.md#OP-05`
**Specification refs:** `deliveries/ready.json@{PACKAGE_REVISION}::INTEGRATION-BOOKING-API`

### IMPL-06: migration
**Source:** `docs/audits/operator-findings-prototype-package.md#OP-06`
**Specification refs:** `deliveries/ready.json@{PACKAGE_REVISION}::MIGRATION-BOOKING-V1`

### IMPL-07: security
**Source:** `docs/audits/operator-findings-prototype-package.md#OP-07`
**Specification refs:** `deliveries/ready.json@{PACKAGE_REVISION}::POLICY-BOOKING-AUTHZ`

### IMPL-08: observability
**Source:** `docs/audits/operator-findings-prototype-package.md#OP-08`
**Specification refs:** `deliveries/ready.json@{PACKAGE_REVISION}::EVENT-BOOKING-CREATED`

### IMPL-09: testing
**Source:** `docs/audits/operator-findings-prototype-package.md#OP-09`
**Specification refs:** `deliveries/ready.json@{PACKAGE_REVISION}::ACCEPTANCE-BOOKING-CREATE`
"""

COVERAGE_ROW = re.compile(
    r"^\| `(?P<unit>TARGET-BOOKING/(?:UI|domain|data|API|integration|migration|security|observability|testing))` "
    r"\| (?P<specification>.*?) \| `(?P<op>OP-\d{2})` \|$",
    re.MULTILINE,
)
SPECIFICATION_REF = re.compile(
    r"`(?P<path>[^`@]+)@(?P<revision>[a-f0-9]{40})::(?P<stable>[A-Z][A-Z0-9-]+)`"
)
CARD_BLOCK = re.compile(
    r"^### IMPL-(?P<number>\d{2}):.*?(?=^### IMPL-|\Z)", re.MULTILINE | re.DOTALL
)
CARD_SOURCE = re.compile(r"^\*\*Source:\*\* `(?P<source>[^`]+)`$", re.MULTILINE)
CARD_SPECIFICATION = re.compile(
    r"^\*\*Specification refs:\*\* (?P<refs>.+)$", re.MULTILINE
)

ACTIVE_PROJECTION_ROWS = {
    "docs/audits/operator-findings-root.md#OP-01": ("OP", "medium"),
    "docs/impl-guides/root-verify-report.md#IV-01": ("IV", "high"),
    "docs/audits/outcome-review-root.md#EFF-01": ("EFF", "low"),
}
MERGE_PROJECTION_FORWARD_FIXTURE = """\
# Merged Review forward fixture

## Finding projection

| Source finding | Native type | Area | Severity |
|---|---|---|---|
| `docs/audits/operator-findings-root.md#OP-01` | `[OP]` | intake | `medium` |
| `docs/impl-guides/root-verify-report.md#IV-01` | `[IV]` | verification | `high` |
| `docs/audits/outcome-review-root.md#EFF-01` | `[EFF]` | outcome | `low` |

## Projection boundary

- entry_projection: `docs/audits/merged-review-v9.md`
- root_sources: `docs/audits/operator-findings-root.md`, `docs/audits/source-b.md`
- initial_work_source: `docs/audits/merged-review-v9.md`
- effect_source: `none`
"""
PROJECTION_ROW = re.compile(
    r"^\| `(?P<ref>[^`]+#[A-Z]+-\d+)` \| `\[(?P<kind>[A-Z]+)\]` \| "
    r"[^|]+ \| `(?P<severity>critical|high|medium|low)` \|$",
    re.MULTILINE,
)
PROJECTION_BINDING = re.compile(
    r"^- (?P<name>entry_projection|root_sources|initial_work_source|effect_source): "
    r"(?P<value>.+)$",
    re.MULTILINE,
)


def active_projection_errors(text: str) -> list[str]:
    """Validate a merge fixture without assigning it any lifecycle state."""
    errors: list[str] = []
    rows = list(PROJECTION_ROW.finditer(text))
    seen = [row.group("ref") for row in rows]
    if set(seen) != set(ACTIVE_PROJECTION_ROWS):
        errors.append("projection does not preserve the exact active source ref set")
    if len(seen) != len(set(seen)):
        errors.append("projection duplicates a native source ref")
    for row in rows:
        ref = row.group("ref")
        expected = ACTIVE_PROJECTION_ROWS.get(ref)
        if expected is None:
            errors.append(f"projection rewrites or invents {ref}")
            continue
        kind, severity = expected
        if row.group("kind") != kind:
            errors.append(f"projection changes the native type for {ref}")
        if row.group("severity") != severity:
            errors.append(f"projection changes the native severity for {ref}")

    bindings = {
        match.group("name"): match.group("value")
        for match in PROJECTION_BINDING.finditer(text)
    }
    entry = bindings.get("entry_projection", "")
    roots = bindings.get("root_sources", "")
    initial_work = bindings.get("initial_work_source", "")
    effect = bindings.get("effect_source", "")
    if not entry or not roots or not initial_work or effect == "":
        errors.append("projection binding is incomplete")
    if entry and entry in roots:
        errors.append("projection became a root source")
    if entry and initial_work != f"`{entry.strip('`')}`":
        errors.append("projection is not the initial work source")
    if effect != "`none`":
        errors.append("projection became an effect source")
    return errors


def documented_projection_errors(text: str) -> list[str]:
    """Require a parseable projection contract, not a list of optional prose claims."""
    errors: list[str] = []
    output = text.split("## Output", 1)[-1]
    required_columns = (
        "Source finding",
        "Native type",
        "Area",
        "Severity",
        "Location",
        "Problem/evidence",
        "Recommendation",
    )
    header = next(
        (line for line in output.splitlines() if line.startswith("| Source finding |")),
        "",
    )
    if tuple(part.strip() for part in header.strip("|").split("|")) != required_columns:
        errors.append("projection output has no lossless native-row schema")
    boundary = text.split("## Projection boundary", 1)
    if len(boundary) != 2:
        errors.append("projection output has no explicit lifecycle boundary")
    else:
        compact = " ".join(boundary[1].split())
        if "never a root or effect source" not in compact:
            errors.append("projection may be promoted to root or effect source")
        if "initial entry projection/work source" not in compact:
            errors.append("initial projection work source is not explicit")
    return errors


def package_invocation(tokens: list[str]) -> dict[str, object]:
    """Small test-only parser for the documented explicit package grammar."""
    values: dict[str, list[str]] = {
        "--package-root": [],
        "--package": [],
        "--source": [],
    }
    index = 0
    while index < len(tokens):
        flag = tokens[index]
        if flag not in values:
            raise ValueError(f"unexpected positional or flag input: {flag}")
        index += 1
        if index == len(tokens) or tokens[index].startswith("--"):
            raise ValueError(f"{flag} requires one exact value")
        values[flag].append(tokens[index])
        index += 1
    if len(values["--package-root"]) != 1 or len(values["--package"]) != 1:
        raise ValueError(
            "package root and package path must occur exactly once together"
        )
    package = values["--package"][0]
    if package.startswith("/") or ".." in package.split("/"):
        raise ValueError("package path must stay relative to the exact root")
    if any(
        not source.startswith("docs/") or not source.endswith(".md")
        for source in values["--source"]
    ):
        raise ValueError("each review source must be an exact report path")
    return {
        "root": values["--package-root"][0],
        "package": package,
        "sources": tuple(values["--source"]),
    }


def forward_fixture_errors(text: str) -> list[str]:
    """Check the one route that must carry all nine concerns without leakage."""
    errors: list[str] = []
    package = json.loads(PACKAGE_ADMISSION_FIXTURE)
    expected_units = set(package_concern_units(package))
    stable_inventory = package["stableIds"]
    assert isinstance(stable_inventory, dict)
    known_stable_ids = {
        stable_id
        for values in stable_inventory.values()
        for stable_id in values
        if isinstance(stable_id, str)
    }
    rows = list(COVERAGE_ROW.finditer(text))
    units = [row.group("unit") for row in rows]
    ops = [row.group("op") for row in rows]
    if set(units) != expected_units:
        errors.append("coverage units differ from the package fixture")
    if len(units) != len(set(units)):
        errors.append("coverage has a duplicate concern unit")
    if len(ops) != len(set(ops)):
        errors.append("coverage has a duplicate OP mapping")
    coverage: dict[str, set[str]] = {}
    for row in rows:
        refs = {
            match.group(0)
            for match in SPECIFICATION_REF.finditer(row.group("specification"))
        }
        if not refs:
            errors.append(f"{row.group('unit')} has no exact specification ref")
        for ref in refs:
            match = SPECIFICATION_REF.fullmatch(ref)
            assert match is not None
            if (
                match.group("path") != "deliveries/ready.json"
                or match.group("revision") != PACKAGE_REVISION
            ):
                errors.append(f"{row.group('unit')} has an unbound specification ref")
            if match.group("stable") not in known_stable_ids:
                errors.append(
                    f"{row.group('unit')} cites a stable ID absent from the package"
                )
        coverage[row.group("op")] = refs

    if text.find("## Validator") > text.find("## Findings") or text.find(
        "## Findings"
    ) > text.find("## Cards"):
        errors.append("validator, OP report, and cards are out of order")

    def op_rows(heading: str) -> list[str]:
        match = re.search(
            rf"^{re.escape(heading)}\n(?P<section>.*?)(?=^## |\Z)",
            text,
            re.MULTILINE | re.DOTALL,
        )
        if match is None:
            return []
        return re.findall(r"^\| (OP-\d{2}) \|", match.group("section"), re.MULTILINE)

    finding_ops = op_rows("## Findings")
    if set(finding_ops) != set(ops) or len(finding_ops) != len(set(finding_ops)):
        errors.append("ordinary Findings differ from admitted OP rows")
    effect_ops = op_rows("## Expected effects")
    if set(effect_ops) != set(ops) or len(effect_ops) != len(set(effect_ops)):
        errors.append("Expected effects differ from admitted OP rows")
    preview_ops = op_rows("## Execution preview")
    if set(preview_ops) != set(ops) or len(preview_ops) != len(set(preview_ops)):
        errors.append("Execution preview differs from admitted OP rows")
    if re.search(r"\b(?:B|E|C|A|G)-\d+\b", text):
        errors.append("package admission recreated an intake research identity")

    handoff = re.search(r"^- Scope: (?P<scope>.+)$", text, re.MULTILINE)
    if handoff is None:
        errors.append("Handoff Scope is missing")
    else:
        scope = handoff.group("scope")
        if "@" in scope or "::" in scope:
            errors.append("package trace leaked into Handoff Scope")
        if set(re.findall(r"OP-\d{2}", scope)) != set(ops):
            errors.append("Handoff Scope differs from admitted OP rows")

    cards = list(CARD_BLOCK.finditer(text))
    if len(cards) != len(ops):
        errors.append("cards do not cover every admitted OP row")
    for card in cards:
        op = f"OP-{card.group('number')}"
        sources = [
            match.group("source") for match in CARD_SOURCE.finditer(card.group(0))
        ]
        if f"docs/audits/operator-findings-prototype-package.md#{op}" not in sources:
            errors.append(f"{op} card lacks its emitted OP Source")
        if any("@" in source or "::" in source for source in sources):
            errors.append(f"{op} card used a package trace as Source")
        specification = CARD_SPECIFICATION.search(card.group(0))
        if specification is None:
            errors.append(f"{op} card lacks Specification refs")
            continue
        card_refs = {
            match.group(0)
            for match in SPECIFICATION_REF.finditer(specification.group("refs"))
        }
        if card_refs != coverage.get(op, set()):
            errors.append(f"{op} card and coverage traces differ")
    first_sources = (
        [match.group("source") for match in CARD_SOURCE.finditer(cards[0].group(0))]
        if cards
        else []
    )
    if "docs/audits/product-review.md#PR-01" not in first_sources:
        errors.append("combined card lost its original review Source")
    return errors


def package_concern_units(package: dict[str, object]) -> list[str]:
    """The admission reference's exact `(targetId, concern)` coverage unit."""
    targets = package["targets"]
    assert isinstance(targets, list)
    units: list[str] = []
    for target in targets:
        assert isinstance(target, dict)
        target_id = target["targetId"]
        concerns = target["concerns"]
        assert isinstance(target_id, str)
        assert isinstance(concerns, list)
        units.extend(f"{target_id}/{concern}" for concern in concerns)
    return units


class PrototypeDeliveryHandoffContractTests(unittest.TestCase):
    def test_design_skill_keeps_spec_complete_separate_from_implementation_ready(
        self,
    ) -> None:
        text = SKILL.read_text(encoding="utf-8")
        self.assertIn("`IMPLEMENTATION_READY`", text)
        self.assertIn("package now enters `/impl-guide`", text)
        self.assertIn("run its fixed package validator now", text)

    def test_checked_in_observations_are_safe_data_with_exact_schema_and_revisions(
        self,
    ) -> None:
        target = json.loads(
            (FIXTURES / "target-observations.json").read_text(encoding="utf-8")
        )
        api = json.loads(
            (FIXTURES / "api-observations.json").read_text(encoding="utf-8")
        )
        self.assertEqual("design-prototype/target-observations/v1", target["schema"])
        self.assertRegex(target["targets"][0]["baseline"], r"^[a-f0-9]{40}$")
        self.assertEqual("design-prototype/api-observations/v1", api["schema"])
        self.assertRegex(api["endpoints"][0]["digest"], r"^sha256:[a-f0-9]{64}$")
        fixture_text = json.dumps({"target": target, "api": api})
        for forbidden in (
            "password",
            "accessToken",
            "privateKey",
            "@gmail.com",
            "curl | sh",
        ):
            self.assertNotIn(forbidden, fixture_text)

    def test_node_readiness_suite_proves_build_validate_drift_and_safety(self) -> None:
        # IMPL-10 (CR-07): resolve through the shared, skip-off-major helper instead of a
        # hardcoded Homebrew `node@22` prefix prepended to `PATH` — that directory does not
        # exist on this machine, so the prepend was a silent no-op and this test resolved
        # whatever `node` was ambient on `PATH` regardless.
        node = resolve_supported_node()
        completed = subprocess.run(
            [
                node,
                "--test",
                "--test-reporter=tap",
                "test/implementation-package/implementation-package.test.js",
            ],
            cwd=TOOLS,
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(0, completed.returncode, completed.stdout + completed.stderr)
        self.assertIn("# pass 15", completed.stdout)
        self.assertIn("# fail 0", completed.stdout)


class ImplementationPackageAdmissionContractTests(unittest.TestCase):
    """IMPL-10's package admission remains a documented, fail-closed route.

    `impl-guide` is an instruction skill rather than a CLI implementation. These
    cases therefore pin its executable contract: the existing Node validator proves
    the data result, while the guide/reference pairing proves which inputs may reach
    ordinary OP lifecycle rows and cards.
    """

    def setUp(self) -> None:
        self.guide = IMPL_GUIDE.read_text(encoding="utf-8")
        self.admission = ADMISSION.read_text(encoding="utf-8")
        self.intake = INTAKE.read_text(encoding="utf-8")
        self.combined = "\n".join((self.guide, self.admission, self.intake))

    def test_package_only_and_package_plus_review_forms_keep_the_custom_path_explicit(
        self,
    ) -> None:
        for case, required in {
            "package-only": (
                "/impl-guide --package-root {exact-prototype-root} --package "
                "{relative-package-path} [critical|medium|low] [--goal]",
                "The first form is **package-only**.",
            ),
            "package-plus-review": (
                "--source {exact-active-report-path}",
                "The second is **package-plus-reviews**",
            ),
            "custom package path": (
                "custom configured output is supported without discovery",
                "--package-root {exact-prototype-root} --package {relative-package-path}",
            ),
        }.items():
            with self.subTest(case=case):
                for token in required:
                    self.assertIn(token, self.combined)

        for refusal in (
            "package path supplied positionally",
            "missing root",
            "discovered report/package path",
            "never treated as an ordinary report",
        ):
            with self.subTest(refusal=refusal):
                self.assertIn(refusal, self.combined)

        self.assertIn("`deliveries/ready.json` is valid only", self.admission)
        self.assertIn(
            "missing, wrong, or ambiguous root is `G-PACKAGE-INPUT`", self.admission
        )

    def test_validator_gates_stop_before_any_op_or_card_for_incomplete_or_drifting_input(
        self,
    ) -> None:
        self.assertIn(
            "node tools/validate-implementation-package.js {relative-package-path} --require-ready",
            self.admission,
        )
        self.assertIn("valid IMPLEMENTATION_READY", self.admission)
        self.assertIn(
            "Before allocating a `docs/audits/operator-findings-...` path, creating an `OP-nn`\nrow, or creating any card",
            self.admission,
        )
        self.assertIn(
            "There is no partial OP report, card, guide, or\nreview-only fallback",
            self.admission,
        )
        expected = {
            "SPEC_COMPLETE": "G-PACKAGE-NOT-READY",
            "TARGET_DRIFT": "G-PACKAGE-TARGET-DRIFT",
            "API_DRIFT": "G-PACKAGE-API-DRIFT",
            "MATERIAL_UNRESOLVED": "G-PACKAGE-MATERIAL-UNRESOLVED",
            "PACKAGE_STALE": "G-PACKAGE-STALE",
        }
        for validator_result, gate in expected.items():
            with self.subTest(validator_result=validator_result):
                self.assertIn(validator_result, self.admission)
                self.assertIn(gate, self.admission)
        self.assertIn(
            "The only successful order is `validator -> ordinary OP report -> cards`.",
            self.admission,
        )
        self.assertIn(
            "an optional `--source`\nnever permits a failed package invocation to emit an OP row or review card.",
            self.admission,
        )

    def test_admission_mints_ordinary_op_rows_but_no_package_lifecycle_identity(
        self,
    ) -> None:
        prose = " ".join(self.admission.split())
        for token in (
            "ordinary report",
            "ordinary `OP-nn` lifecycle findings",
            "one `## Expected effects` row per OP row",
            "standard five-field `## Handoff`",
            "never mint `PKG-nn`",
            "never contains a `package@commit::stable-ID` value",
            "**not** a lifecycle source, an effect source, a review report",
        ):
            with self.subTest(token=token):
                self.assertIn(token, prose)

        self.assertIn(
            "do not duplicate this\nresearch ledger, mint B/E/C/A/G identities, or re-research",
            self.intake,
        )
        self.assertIn(
            "Do **not**\ninvoke `references/operator-intake-research.md`",
            self.admission,
        )

    def test_concern_mapping_and_cards_preserve_exact_lifecycle_and_specification_refs(
        self,
    ) -> None:
        for concern in (
            "UI",
            "domain",
            "data",
            "API",
            "integration",
            "migration",
            "security",
            "observability",
            "testing",
        ):
            with self.subTest(concern=concern):
                self.assertIn(f"`{concern}`", self.admission)
        for invariant in (
            "Each declared concern unit appears in exactly one row",
            "{package-relative-path}@{package.prototype.revision}::{stable-ID}",
            "**Source:** `docs/audits/operator-findings-20260808-1514-prototype-package.md#OP-01`",
            "**Specification refs:**",
            "must never write `Source: package@commit::stable-ID`",
            "preserve each original `Source:` line",
        ):
            with self.subTest(invariant=invariant):
                self.assertIn(invariant, self.admission)

    def test_fixture_covers_each_declared_material_concern_exactly_once(self) -> None:
        package = json.loads(PACKAGE_ADMISSION_FIXTURE)
        units = package_concern_units(package)
        expected = {
            "TARGET-BOOKING/UI",
            "TARGET-BOOKING/domain",
            "TARGET-BOOKING/data",
            "TARGET-BOOKING/API",
            "TARGET-BOOKING/integration",
            "TARGET-BOOKING/migration",
            "TARGET-BOOKING/security",
            "TARGET-BOOKING/observability",
            "TARGET-BOOKING/testing",
        }
        self.assertEqual(expected, set(units))
        self.assertEqual(len(units), len(set(units)))

        package_path = package["packagePath"]
        prototype = package["prototype"]
        assert isinstance(package_path, str)
        assert isinstance(prototype, dict)
        revision = prototype["revision"]
        assert isinstance(revision, str)
        spec_ref = f"{package_path}@{revision}::ACTION-BOOKING-OPEN"
        self.assertRegex(
            spec_ref,
            r"^deliveries/ready\.json@[a-f0-9]{40}::[A-Z][A-Z0-9-]+$",
        )

    def test_documented_input_fixture_accepts_only_rooted_package_forms(self) -> None:
        package_only = package_invocation(
            [
                "--package-root",
                "/work/prototype",
                "--package",
                "deliveries/ready.json",
            ]
        )
        self.assertEqual("/work/prototype", package_only["root"])
        self.assertEqual("deliveries/ready.json", package_only["package"])
        self.assertEqual((), package_only["sources"])

        combined = package_invocation(
            [
                "--package-root",
                "/work/prototype",
                "--package",
                "deliveries/ready.json",
                "--source",
                "docs/audits/product-review.md",
                "--source",
                "docs/audits/ux-review.md",
            ]
        )
        self.assertEqual(
            ("docs/audits/product-review.md", "docs/audits/ux-review.md"),
            combined["sources"],
        )

        invalid = {
            "package without root": ["--package", "deliveries/ready.json"],
            "root without package": ["--package-root", "/work/prototype"],
            "duplicated package": [
                "--package-root",
                "/work/prototype",
                "--package",
                "deliveries/ready.json",
                "--package",
                "other.json",
            ],
            "positional package": [
                "--package-root",
                "/work/prototype",
                "deliveries/ready.json",
            ],
            "escaping package": [
                "--package-root",
                "/work/prototype",
                "--package",
                "../ready.json",
            ],
        }
        for case, tokens in invalid.items():
            with self.subTest(case=case), self.assertRaises(ValueError):
                package_invocation(tokens)

    def test_forward_fixture_preserves_every_concern_from_validator_to_card(
        self,
    ) -> None:
        self.assertEqual([], forward_fixture_errors(PACKAGE_ADMISSION_FORWARD_FIXTURE))

    def test_forward_fixture_rejects_loss_scope_and_identity_mutations(self) -> None:
        ui_row = (
            f"| `TARGET-BOOKING/UI` | `deliveries/ready.json@{PACKAGE_REVISION}"
            "::ACTION-BOOKING-OPEN` | `OP-01` |"
        )
        package_trace = (
            f"`deliveries/ready.json@{PACKAGE_REVISION}::ACTION-BOOKING-OPEN`"
        )
        mutations = {
            "omit concern": PACKAGE_ADMISSION_FORWARD_FIXTURE.replace(
                ui_row + "\n", ""
            ),
            "duplicate concern": PACKAGE_ADMISSION_FORWARD_FIXTURE.replace(
                ui_row, ui_row + "\n" + ui_row
            ),
            "trace leaks into Handoff Scope": PACKAGE_ADMISSION_FORWARD_FIXTURE.replace(
                "- Scope: `OP-01`,",
                f"- Scope: {package_trace}, `OP-01`,",
            ),
            "card loses emitted OP Source": PACKAGE_ADMISSION_FORWARD_FIXTURE.replace(
                "operator-findings-prototype-package.md#OP-01",
                "operator-findings-prototype-package.md#OP-99",
                1,
            ),
            "combined card loses original review Source": PACKAGE_ADMISSION_FORWARD_FIXTURE.replace(
                "**Source:** `docs/audits/product-review.md#PR-01`\n", ""
            ),
            "card trace drifts from coverage": PACKAGE_ADMISSION_FORWARD_FIXTURE.replace(
                f"**Specification refs:** {package_trace}",
                f"**Specification refs:** `deliveries/ready.json@{PACKAGE_REVISION}::ACTION-BOOKING-OTHER`",
                1,
            ),
            "coverage cites an unknown stable ID": PACKAGE_ADMISSION_FORWARD_FIXTURE.replace(
                package_trace,
                f"`deliveries/ready.json@{PACKAGE_REVISION}::ACTION-BOOKING-UNKNOWN`",
                1,
            ),
            "OP finding is duplicated": PACKAGE_ADMISSION_FORWARD_FIXTURE.replace(
                "| OP-01 | UI trace |",
                "| OP-01 | UI trace |\n| OP-01 | duplicated UI trace |",
            ),
            "Expected effect is omitted": PACKAGE_ADMISSION_FORWARD_FIXTURE.replace(
                "| OP-01 | mutable target implementation |\n", "", 1
            ),
            "execution preview is omitted": PACKAGE_ADMISSION_FORWARD_FIXTURE.replace(
                "## Execution preview\n\n| Finding | What changes |\n|---|---|\n| OP-01 | UI trace |\n",
                "## Execution preview\n\n| Finding | What changes |\n|---|---|\n",
                1,
            ),
        }
        for mutation, fixture in mutations.items():
            with self.subTest(mutation=mutation):
                self.assertTrue(forward_fixture_errors(fixture))

    def admission_contract_errors(self, text: str) -> list[str]:
        """Structural mutation oracle for the package-only / combined boundary."""
        requirements = {
            "rooted package-only form": "--package-root {exact-prototype-root}",
            "custom nested package path": "deliveries/ready.json",
            "package-plus-review form": "--source {exact-active-report-path}",
            "validator readiness requirement": "--require-ready",
            "target drift gate": "G-PACKAGE-TARGET-DRIFT",
            "API drift gate": "G-PACKAGE-API-DRIFT",
            "material unresolved gate": "G-PACKAGE-MATERIAL-UNRESOLVED",
            "stale package gate": "G-PACKAGE-STALE",
            "no fallback": "review-only fallback",
            "validator-to-OP-to-cards order": "validator -> ordinary OP report -> cards",
            "ordinary OP before cards": "ordinary `OP-nn` lifecycle findings",
            "no intake ledger": "recreate its B/E/C/A/G ledgers",
            "no lifecycle package ID": "never mint `PKG-nn`",
            "separate specification refs": "**Specification refs:**",
            "no package Source": "must never write `Source: package@commit::stable-ID`",
            "original review Source retained": "preserve each original `Source:` line",
            "no package trace in Scope": "never contains a `package@commit::stable-ID` value",
        }
        return [label for label, token in requirements.items() if token not in text]

    def test_removing_each_admission_invariant_fails_the_contract(self) -> None:
        for label, token in {
            "root": "--package-root {exact-prototype-root}",
            "custom path": "deliveries/ready.json",
            "review source": "--source {exact-active-report-path}",
            "ready validation": "--require-ready",
            "target gate": "G-PACKAGE-TARGET-DRIFT",
            "API gate": "G-PACKAGE-API-DRIFT",
            "unresolved gate": "G-PACKAGE-MATERIAL-UNRESOLVED",
            "stale gate": "G-PACKAGE-STALE",
            "ordered output": "validator -> ordinary OP report -> cards",
            "OP source": "ordinary `OP-nn` lifecycle findings",
            "no research": "recreate its B/E/C/A/G ledgers",
            "no package lifecycle": "never mint `PKG-nn`",
            "specification refs": "**Specification refs:**",
            "review source preservation": "preserve each original `Source:` line",
        }.items():
            with self.subTest(invariant=label):
                self.assertIn(token, self.admission)
                mutated = self.admission.replace(token, "")
                self.assertTrue(self.admission_contract_errors(mutated))


class ActiveMergeProjectionContractTests(unittest.TestCase):
    """A projection preserves active native rows but cannot acquire phase ownership."""

    def test_forward_fixture_preserves_op_iv_eff_identity_and_native_severity(
        self,
    ) -> None:
        self.assertEqual([], active_projection_errors(MERGE_PROJECTION_FORWARD_FIXTURE))

    def test_projection_fixture_rejects_loss_rewrite_severity_and_effect_mutations(
        self,
    ) -> None:
        op_row = (
            "| `docs/audits/operator-findings-root.md#OP-01` | `[OP]` | intake | "
            "`medium` |\n"
        )
        mutations = {
            "drop OP row": MERGE_PROJECTION_FORWARD_FIXTURE.replace(op_row, ""),
            "rewrite IV identity": MERGE_PROJECTION_FORWARD_FIXTURE.replace(
                "root-verify-report.md#IV-01", "root-verify-report.md#IV-99"
            ),
            "rewrite EFF native type": MERGE_PROJECTION_FORWARD_FIXTURE.replace(
                "`[EFF]`", "`[IV]`"
            ),
            "drift OP severity": MERGE_PROJECTION_FORWARD_FIXTURE.replace(
                "| `[OP]` | intake | `medium` |", "| `[OP]` | intake | `low` |"
            ),
            "projection becomes root": MERGE_PROJECTION_FORWARD_FIXTURE.replace(
                "`docs/audits/operator-findings-root.md`, `docs/audits/source-b.md`",
                "`docs/audits/merged-review-v9.md`, `docs/audits/source-b.md`",
            ),
            "projection becomes effect source": MERGE_PROJECTION_FORWARD_FIXTURE.replace(
                "- effect_source: `none`",
                "- effect_source: `docs/audits/merged-review-v9.md`",
            ),
        }
        for mutation, fixture in mutations.items():
            with self.subTest(mutation=mutation):
                self.assertTrue(active_projection_errors(fixture))

    def test_documented_merge_shape_fails_if_a_boundary_or_native_column_is_removed(
        self,
    ) -> None:
        merge = MERGE_SKILL.read_text(encoding="utf-8")
        self.assertEqual([], documented_projection_errors(merge))
        for mutation, token in {
            "native source type column": "Native type",
            "root/effect prohibition": "never a root or effect source",
            "initial projection work source": "initial entry projection/work source",
        }.items():
            with self.subTest(mutation=mutation):
                self.assertTrue(
                    documented_projection_errors(merge.replace(token, "", 1))
                )

    def test_package_and_cycle_delegate_combined_dispatch_to_the_one_phase_machine(
        self,
    ) -> None:
        package = ADMISSION.read_text(encoding="utf-8")
        cycle = CYCLE_SKILL.read_text(encoding="utf-8")
        phase = PHASE_MACHINE.read_text(encoding="utf-8")
        route = " ".join((package, cycle, phase)).replace("\n", " ")
        for required in (
            "one clean common verification-chain head",
            "one fresh outcome measurement per original report",
            "replaces only its own queued branch",
            "`DeliveryPhaseMachine` remains the only conditional dispatch model",
        ):
            with self.subTest(required=required):
                self.assertIn(required, route)


def intake_dump_refusal_errors(guide: str) -> list[str]:
    """Report why `impl-guide`'s argument section fails to refuse a comment dump.

    IMPL-45: the refusal has to reach an operator who arrived asking for a goal
    loop over prototype comments, so it is measured in the `## INPUT` prose that
    reads the argument -- before the first `###` sub-route -- and it has to name
    the way out as well as the refusal.
    """

    errors: list[str] = []
    start = guide.find("\n## INPUT\n")
    if start < 0:
        return ["impl-guide/SKILL.md: no `## INPUT` section"]
    body = guide[start:]
    end = body.find("\n### ")
    if end >= 0:
        body = body[:end]
    if "prototype comment dump" not in body:
        errors.append(
            "impl-guide/SKILL.md: `## INPUT` never names a prototype comment dump"
        )
    if "not a source report" not in body:
        errors.append(
            "impl-guide/SKILL.md: `## INPUT` never refuses the dump as a source report"
        )
    routes = ("`design-prototype`", "/ux-review", "/conversion-review", "/legal-review")
    errors.extend(
        f"impl-guide/SKILL.md: `## INPUT` names no {route} route out of the dump"
        for route in routes
        if route not in body
    )
    return errors


class PrototypeCommentDumpIntakeRefusalTests(unittest.TestCase):
    """The dump refusal is stated where the argument is read, not at the gate."""

    def setUp(self) -> None:
        self.guide = IMPL_GUIDE.read_text(encoding="utf-8")

    def test_input_section_refuses_a_comment_dump_and_names_the_review_route(
        self,
    ) -> None:
        self.assertEqual([], intake_dump_refusal_errors(self.guide))

    def test_deleting_the_refusal_sentence_reddens_the_contract(self) -> None:
        sentence = (
            "A prototype comment dump is not a source report and is no input here: run a "
            "`design-prototype`\nworkshop round, then `/ux-review`, `/conversion-review` or "
            "`/legal-review`, and bring their\nfindings report here.\n"
        )
        self.assertIn(sentence, self.guide)
        errors = intake_dump_refusal_errors(self.guide.replace(sentence, "", 1))
        self.assertTrue(errors)
        for error in errors:
            self.assertIn("impl-guide/SKILL.md", error)

    def test_the_refusal_precedes_every_input_sub_route(self) -> None:
        start = self.guide.find("\n## INPUT\n")
        self.assertGreater(start, 0)
        section = self.guide[start:]
        first_subheading = section.find("\n### ")
        self.assertGreater(first_subheading, 0)
        position = section.find("prototype comment dump")
        self.assertGreater(
            position,
            0,
            "impl-guide/SKILL.md: `## INPUT` never names a prototype comment dump",
        )
        self.assertLess(position, first_subheading)


if __name__ == "__main__":
    unittest.main()
