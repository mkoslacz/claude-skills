import ast
import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools import (
    gate_depth as gate,
    review_facts as review,
    skill_payload_budget as budget,
)  # noqa: E402

BAD = re.compile(r"^/|^[A-Za-z]:/|(?:^|/)\.\.(?:/|$)|[*<>]|://")


def _read_file(root: Path, path: str, *, text: bool = False) -> bytes | str | None:
    try:
        return review._text(root, path) if text else (root / path).read_bytes()
    except OSError:
        return None


def _cited_paths(root: Path, source: str) -> list[str]:
    kept: list[str] = []
    fence: str | None = None
    for line in source.splitlines(keepends=True):
        marker = re.match("^ {0,3}(`{3,}|~{3,})", line)
        if (
            fence
            and marker
            and marker.group(1)[0] == fence[0]
            and len(marker.group(1)) >= len(fence)
            and not line[marker.end() :].strip()
        ):
            fence = None
        elif not fence and marker:
            fence = marker.group(1)
        elif not fence:
            kept.append(line)
    cited: set[str] = set()
    spans = re.findall(r"(?<!\\)(?<!`)(`+)(?!`)(.*?)\1(?!`)", "".join(kept), re.S)
    for _, span in spans:
        for word in span.split():
            path = re.sub("^<[^<>]+>/|(?:#.*|::.*|:\\d+(?:-\\d+)?)?[,;:.)]*$", "", word)
            if ("/" not in path and (root / path).is_file()) or (
                "/" in path and not BAD.search(path)
            ):
                cited.add(path)
    return sorted(cited)


def _file_facts(root: Path, cited: list[str]) -> dict[str, object]:
    return {
        path: {
            "exists": (root / path).exists(),
            "bytes": len(data)
            if isinstance((data := _read_file(root, path)), bytes)
            else None,
            "lines": data.count(b"\n") if isinstance(data, bytes) else None,
        }
        for path in cited
    }


def _test_reach(root: Path, cited: list[str]) -> tuple[str, list[str], list[str]]:
    if (root / "tools/gate_depth.py").is_file() and (root / "tests").is_dir():
        reach = gate.test_reach(root, cited)
        return "gate_depth", reach["default"], reach["new"]
    try:
        inventory = subprocess.check_output(
            ["git", "-C", str(root), "ls-files", "-z"], stderr=subprocess.DEVNULL
        )
        files = [os.fsdecode(path) for path in inventory.split(b"\x00") if path]
    except (OSError, subprocess.SubprocessError):
        files = []
        for folder, dirs, names in os.walk(root):
            dirs[:] = [
                name for name in dirs if name[0] != "." and name != "node_modules"
            ]
            files += [Path(folder, name).relative_to(root).as_posix() for name in names]
    stems = {Path(path).stem for path in cited}
    stem_pattern = "|".join(map(re.escape, stems))
    regex = re.compile(r"\b(" + stem_pattern + r")\b") if stem_pattern else None
    reached = sorted(
        path
        for path in files
        if regex
        and review._is_test(path)
        and isinstance((text := _read_file(root, path, text=True)), str)
        and regex.search(text)
    )
    return "name-match", reached, []


def _class_names(root: Path, path: str) -> list[str]:
    text = _read_file(root, path, text=True)
    if not isinstance(text, str):
        return []
    if path.endswith(".py"):
        try:
            tree = ast.parse(text)
        except SyntaxError:
            return []
        return [node.name for node in tree.body if type(node) is ast.ClassDef]
    return re.findall(r"^[ \t]*class[ \t]+(\w+)\b", text, re.MULTILINE)


def _budget_facts(root: Path) -> dict[str, object]:
    skills = budget.discover(root)
    if not (root / "tools/skill_payload_budget.py").is_file() or not skills:
        return {}
    source = _read_file(root, "tools/skill_payload_budget.py", text=True)
    if not isinstance(source, str):
        return {}
    try:
        constants = {
            target.id: statement.value.value
            for statement in ast.parse(source).body
            if isinstance(statement, ast.Assign)
            and isinstance(statement.value, ast.Constant)
            and type(statement.value.value) is int
            for target in statement.targets
            if isinstance(target, ast.Name)
        }
    except SyntaxError:
        constants = {}
    code_bytes = budget.measure_orchestration_code(root)
    cap = constants.get("ORCHESTRATION_CODE_CAP_BYTES")
    target = constants.get("TARGET_BYTES")
    largest = max(map(budget.measure, skills), key=lambda item: item.bytes)
    fixture = _read_file(
        root, "tests/fixtures/skill-behaviour/context-budget.json", text=True
    )
    records = json.loads(fixture or "{}").get("families", {})
    family_fields = ("ceiling_bytes", "measured_max_bytes", "measured_max_skill")
    families = {
        name: {
            **{field: row[field] for field in family_fields},
            "headroom_bytes": row["ceiling_bytes"] - row["measured_max_bytes"],
        }
        for name, row in records.items()
    }
    return {
        "orchestration_code_bytes": code_bytes,
        "orchestration_code_cap_bytes": cap,
        "orchestration_headroom_bytes": cap - code_bytes if cap is not None else None,
        "skill_target_bytes": target,
        "largest_skill": {"skill": largest.skill, "bytes": largest.bytes},
        "skill_headroom_bytes": target - largest.bytes if target is not None else None,
        "families": families,
    }


def build_facts(root: Path, src: str) -> dict[str, object]:
    source = _read_file(root, src, text=True)
    if not isinstance(source, str):
        raise FileNotFoundError(src)
    cited = _cited_paths(root, source)
    method, default, new = _test_reach(root, cited)
    paths = (
        [module.replace(".", "/") + ".py" for module in default]
        if method == "gate_depth"
        else default
    )
    return {
        "files": _file_facts(root, cited),
        "test_reach": {"method": method, "default": default, "new": new},
        "budgets": _budget_facts(root),
        "test_classes": {path: _class_names(root, path) for path in paths},
    }


def _refuse(message: str = "--source must name an existing file") -> int:
    sys.stderr.write(f"plan_facts.py: {message}\n")
    return 2


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path)
    parser.add_argument("--source")
    args = parser.parse_args(argv)
    if not args.root or not args.root.is_dir():
        return _refuse("--root must name a directory")
    try:
        packet = build_facts(args.root, args.source or "")
    except FileNotFoundError:
        return _refuse()
    print(json.dumps(packet, sort_keys=True, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
