from __future__ import annotations

import ast
import re
import shutil
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PREFIX_ALTERNATION = re.compile(r"\(\?:([A-Z]+(?:\|[A-Z]+){3,})\)")
# IV is the reader adjudication's own column, not a source finding prefix.
FINDING_PREFIX_EXCLUSIONS = {
    ("tools/reader_adjudications.py", "SOURCE_ID"): {"IV"},
    # G-367 (10) selects CR/IV/OP/EFF; the exporter deliberately omits other classes.
    ("tools/pr_export.py", "FINDING_ID_PATTERN"): {
        "CONV",
        "LCR",
        "LEG",
        "PR",
        "PROD",
        "UX",
        "VAULT",
    },
}


def _assigned_strings(tree: ast.AST):
    for statement in ast.walk(tree):
        if isinstance(statement, ast.Assign):
            targets, value = statement.targets, statement.value
        elif isinstance(statement, ast.AnnAssign) and statement.value is not None:
            targets, value = [statement.target], statement.value
        else:
            continue
        owner = next(
            (target.id for target in targets if isinstance(target, ast.Name)),
            "<unassigned>",
        )
        for node in ast.walk(value):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                yield node, owner


def _guard_prefixes(root: Path) -> set[str]:
    path = root / "references/finding_guard.py"
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node, owner in _assigned_strings(tree):
        if owner == "FINDING_TOKEN":
            match = PREFIX_ALTERNATION.search(node.value)
            if match:
                return set(match.group(1).split("|")) - {"IMPL"}
    raise AssertionError(f"{path}: FINDING_TOKEN alternation not found")


def _census_errors(
    root: Path,
    exclusions: dict[tuple[str, str], set[str]] = FINDING_PREFIX_EXCLUSIONS,
) -> list[str]:
    guard = _guard_prefixes(root)
    errors = []
    found_exclusions = set()
    paths = sorted([*root.glob("tools/*.py"), *root.glob("references/*.py")])
    for path in paths:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        owners = {id(node): owner for node, owner in _assigned_strings(tree)}
        relative = path.relative_to(root).as_posix()
        for node in ast.walk(tree):
            if not isinstance(node, ast.Constant) or not isinstance(node.value, str):
                continue
            for match in PREFIX_ALTERNATION.finditer(node.value):
                prefixes = set(match.group(1).split("|")) - {"IMPL"}
                if "CR" not in prefixes:
                    continue
                owner = owners.get(id(node), "<unassigned>")
                key = (relative, owner)
                missing, extra = guard - prefixes, prefixes - guard
                expected = exclusions.get(key)
                if expected is not None:
                    found_exclusions.add(key)
                    if missing != expected or extra:
                        errors.append(
                            f"{relative}:{node.lineno} {owner} expected exclusion "
                            f"missing={sorted(expected)}; "
                            f"missing={sorted(missing)} extra={sorted(extra)}"
                        )
                elif missing or extra:
                    errors.append(
                        f"{relative}:{node.lineno} {owner} "
                        f"missing={sorted(missing)} extra={sorted(extra)}"
                    )
    for key, expected in sorted(exclusions.items()):
        if key not in found_exclusions:
            errors.append(f"{key[0]} {key[1]} stale exclusion {sorted(expected)}")
    return errors


def _copy_sources(root: Path, destination: Path) -> None:
    for relative in (
        "tools/reader_adjudications.py",
        "tools/pr_export.py",
        "references/finding_guard.py",
        "references/review-cycle-phase-contract.py",
    ):
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(root / relative, target)


def _without_line(error: str) -> str:
    return re.sub(r"^([^:]+):\d+ ", r"\1 ", error)


def _find_error(errors: list[str], *parts: str) -> str:
    return next(
        (error for error in errors if all(part in error for part in parts)),
        "\n".join(errors),
    )


class FindingPrefixCensusTests(unittest.TestCase):
    def test_all_finding_prefix_lists_match_the_guard(self) -> None:
        errors = _census_errors(ROOT)
        self.assertEqual([], errors, "\n".join(errors))

        with tempfile.TemporaryDirectory() as temporary:
            scratch = Path(temporary)
            _copy_sources(ROOT, scratch)
            (scratch / "tools/reading_lead_fixture.py").write_text(
                'READING_LEAD = r"(?:OP|LCR|PROD|PR)"\n', encoding="utf-8"
            )
            self.assertEqual([], _census_errors(scratch))

            reader = scratch / "tools/reader_adjudications.py"
            reader_text = reader.read_text(encoding="utf-8")
            reader.write_text(reader_text.replace("PROD|PR", "PR", 1), encoding="utf-8")
            error = _find_error(
                _census_errors(scratch), "tools/reader_adjudications.py:", "SOURCE_ID"
            )
            self.assertEqual(
                "tools/reader_adjudications.py SOURCE_ID expected exclusion "
                "missing=['IV']; missing=['IV', 'PROD'] extra=[]",
                _without_line(error),
            )

            reader.write_text(reader_text, encoding="utf-8")
            contract = scratch / "references/review-cycle-phase-contract.py"
            contract_text = contract.read_text(encoding="utf-8")
            contract.write_text(
                contract_text.replace("PROD|PR", "PR", 1), encoding="utf-8"
            )
            error = _find_error(
                _census_errors(scratch),
                "references/review-cycle-phase-contract.py:",
            )
            self.assertEqual(
                "references/review-cycle-phase-contract.py LIFECYCLE_ID "
                "missing=['PROD'] extra=[]",
                _without_line(error),
            )

            contract.write_text(contract_text, encoding="utf-8")
            reader.write_text(
                reader_text.replace("PROD|PR", "PROD|IV|PR", 1), encoding="utf-8"
            )
            error = _find_error(
                _census_errors(scratch), "tools/reader_adjudications.py:", "SOURCE_ID"
            )
            self.assertEqual(
                "tools/reader_adjudications.py SOURCE_ID expected exclusion "
                "missing=['IV']; missing=[] extra=[]",
                _without_line(error),
            )

            reader.write_text(reader_text, encoding="utf-8")
            error = _find_error(
                _census_errors(scratch, exclusions={}),
                "tools/reader_adjudications.py:",
                "SOURCE_ID",
            )
            self.assertEqual(
                "tools/reader_adjudications.py SOURCE_ID missing=['IV'] extra=[]",
                _without_line(error),
            )


if __name__ == "__main__":
    unittest.main()
