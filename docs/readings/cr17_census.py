import ast
import re
import sys
from pathlib import Path

PREFIX_ALTERNATION = re.compile(r"\(\?:([A-Z]+(?:\|[A-Z]+){3,})\)")


def assigned_strings(tree):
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


def assigned_value(tree, name):
    for statement in ast.walk(tree):
        if isinstance(statement, ast.Assign):
            targets, value = statement.targets, statement.value
        elif isinstance(statement, ast.AnnAssign) and statement.value is not None:
            targets, value = [statement.target], statement.value
        else:
            continue
        if any(
            isinstance(target, ast.Name) and target.id == name for target in targets
        ):
            return ast.literal_eval(value)
    raise ValueError(f"{name} assignment not found")


def prefixes(value):
    return frozenset(re.findall(r"[A-Z]+", value))


def main():
    root = Path(sys.argv[1])
    test_tree = ast.parse(
        (root / "tests/test_finding_prefix_census.py").read_text(encoding="utf-8")
    )
    exclusions = assigned_value(test_tree, "FINDING_PREFIX_EXCLUSIONS")

    guard_tree = ast.parse(
        (root / "references/finding_guard.py").read_text(encoding="utf-8")
    )
    guard = None
    for node, owner in assigned_strings(guard_tree):
        if owner == "FINDING_TOKEN":
            match = PREFIX_ALTERNATION.search(node.value)
            if match:
                guard = set(match.group(1).split("|")) - {"IMPL"}
                break
    if guard is None:
        raise ValueError("FINDING_TOKEN alternation not found")

    print("finding_guard FINDING_TOKEN:", sorted(guard))
    bad = 0
    found_exclusions = set()
    paths = sorted([*root.glob("tools/*.py"), *root.glob("references/*.py")])
    for path in paths:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        owners = {id(node): owner for node, owner in assigned_strings(tree)}
        relative = path.relative_to(root).as_posix()
        for node in ast.walk(tree):
            if not isinstance(node, ast.Constant) or not isinstance(node.value, str):
                continue
            for match in PREFIX_ALTERNATION.finditer(node.value):
                found = set(match.group(1).split("|")) - {"IMPL"}
                if "CR" not in found:
                    continue
                key = (relative, owners.get(id(node), "<unassigned>"))
                excluded = exclusions.get(key, set())
                if key in exclusions:
                    found_exclusions.add(key)
                expected = guard - excluded
                missing, extra = expected - found, found - expected
                full_missing, full_extra = guard - found, found - guard
                exclusion_matches = key not in exclusions or (
                    full_missing == excluded and not full_extra
                )
                ok = not missing and not extra and exclusion_matches
                bad += not ok
                if ok:
                    print(f"OK   {relative}:{node.lineno} missing=[] extra=[]")
                elif key in exclusions and not exclusion_matches:
                    print(
                        f"DIFF {relative}:{node.lineno} {key[1]} "
                        f"expected exclusion missing={sorted(excluded)}; "
                        f"missing={sorted(missing)} extra={sorted(extra)}"
                    )
                else:
                    print(
                        f"DIFF {relative}:{node.lineno} {key[1]} "
                        f"missing={sorted(missing)} extra={sorted(extra)}"
                    )

    for key, excluded in sorted(exclusions.items()):
        if key not in found_exclusions:
            bad += 1
            print(f"DIFF {key[0]} {key[1]} stale exclusion {sorted(excluded)}")

    print("disagreeing copies:", bad)
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
