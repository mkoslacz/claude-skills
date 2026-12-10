# fmt: off
import ast
import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path
if __package__ in {None, ''}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools import gate_depth as gate, review_facts as review, skill_payload_budget as budget  # noqa: E402
BAD = re.compile(r'^/|^[A-Za-z]:/|(?:^|/)\.\.(?:/|$)|[*<>]|://')

def _read_file(root: Path, path: str, *, text: bool=False) -> bytes | str | None:
    if text:
        return review._text(root, path)
    try:
        return (root / path).read_bytes()
    except OSError:
        return None

def _cited_paths(root: Path, source: str) -> list[str]:
    kept: list[str] = []
    fence: str | None = None
    for line in source.splitlines(keepends=True):
        marker = re.match('^ {0,3}(`{3,}|~{3,})', line)
        if fence:
            if (marker and marker.group(1)[0] == fence[0]
                    and len(marker.group(1)) >= len(fence)
                    and not line[marker.end():].strip()):
                fence = None
            continue
        if marker:
            fence = marker.group(1)
        else:
            kept.append(line)
    cited: set[str] = set()
    spans = re.findall(r'(?<!\\)(?<!`)(`+)(?!`)(.*?)\1(?!`)', ''.join(kept), re.DOTALL)
    for _, span in spans:
        for word in span.split():
            path = re.sub('^<[^<>]+>/|(?:#.*|::.*|:\\d+(?:-\\d+)?)?[,;:.)]*$', '', word)
            if '/' not in path:
                if (root / path).is_file():
                    cited.add(path)
            elif not BAD.search(path):
                cited.add(path)
    return sorted(cited)

def _file_facts(root: Path, cited: list[str]) -> dict[str, dict[str, object]]:
    return {path: {
        'exists': (root / path).exists(),
        'bytes': len(data) if isinstance((data := _read_file(root, path)), bytes) else None,
        'lines': data.count(b'\n') if isinstance(data, bytes) else None,
    } for path in cited}

def _test_reach(root: Path, cited: list[str]) -> tuple[str, list[str], list[str]]:
    if (root / 'tools/gate_depth.py').is_file() and (root / 'tests').is_dir():
        reach = gate.test_reach(root, cited)
        return ('gate_depth', reach['default'], reach['new'])
    try:
        inventory = subprocess.check_output(
            ['git', '-C', str(root), 'ls-files', '-z'], stderr=subprocess.DEVNULL)
        files = [os.fsdecode(path) for path in inventory.split(b'\x00') if path]
    except (OSError, subprocess.CalledProcessError):
        files = []
        for folder, dirs, names in os.walk(root):
            dirs[:] = [name for name in dirs
                       if not name.startswith('.') and name != 'node_modules']
            files.extend((Path(folder) / name).relative_to(root).as_posix()
                         for name in names)
    stems = {Path(path).stem for path in cited}
    regex = re.compile(r'\b(?:' + '|'.join(map(re.escape, stems)) + r')\b') if stems else None
    return (
        'name-match',
        sorted(path for path in files
               if regex and review._is_test(path)
               and isinstance((text := _read_file(root, path, text=True)), str)
               and regex.search(text)),
        [])

def _class_names(root: Path, path: str) -> list[str]:
    text = _read_file(root, path, text=True)
    if not isinstance(text, str):
        return []
    if path.endswith('.py'):
        try:
            tree = ast.parse(text)
        except SyntaxError:
            return []
        return [node.name for node in tree.body if type(node) is ast.ClassDef]
    return re.findall('^[ \\t]*class[ \\t]+(\\w+)\\b', text, re.MULTILINE)

def _budget_facts(root: Path) -> dict[str, object]:
    if not (root / 'tools/skill_payload_budget.py').is_file() or not any(root.glob('*/SKILL.md')):
        return {}
    skills = budget.discover(root)
    source = _read_file(root, 'tools/skill_payload_budget.py', text=True)
    if not isinstance(source, str):
        return {}
    tree = ast.parse(source)
    code_bytes = budget.measure_orchestration_code(root)
    constants = {
        target.id: statement.value.value
        for statement in tree.body
        if isinstance(statement, ast.Assign) and isinstance(statement.value, ast.Constant)
        and type(statement.value.value) is int
        for target in statement.targets if isinstance(target, ast.Name)
    }
    cap = constants.get('ORCHESTRATION_CODE_CAP_BYTES')
    target = constants.get('TARGET_BYTES')
    largest = max((budget.measure(path) for path in skills), key=lambda item: item.bytes)
    fixture = _read_file(root, 'tests/fixtures/skill-behaviour/context-budget.json', text=True)
    records = json.loads(fixture).get('families', {}) if isinstance(fixture, str) else {}
    families = {
        name: {'ceiling_bytes': row['ceiling_bytes'],
               'measured_max_bytes': row['measured_max_bytes'],
               'measured_max_skill': row['measured_max_skill'],
               'headroom_bytes': row['ceiling_bytes'] - row['measured_max_bytes']}
        for name, row in records.items()}
    return {
        'orchestration_code_bytes': code_bytes,
        'orchestration_code_cap_bytes': cap,
        'orchestration_headroom_bytes': cap - code_bytes if cap is not None else None,
        'skill_target_bytes': target,
        'largest_skill': {'skill': largest.skill, 'bytes': largest.bytes},
        'skill_headroom_bytes': target - largest.bytes if target is not None else None,
        'families': families}

def build_facts(root: Path, src: str) -> dict[str, object]:
    root = root.resolve()
    source = _read_file(root, src, text=True)
    if not isinstance(source, str):
        raise FileNotFoundError(src)
    cited = _cited_paths(root, source)
    method, default, new = _test_reach(root, cited)
    paths = ([module.replace('.', '/') + '.py' for module in default]
             if method == 'gate_depth' else default)
    return {
        'files': _file_facts(root, cited),
        'test_reach': {'method': method, 'default': default, 'new': new},
        'budgets': _budget_facts(root),
        'test_classes': {path: _class_names(root, path) for path in paths}}

def _refuse(message: str) -> int:
    sys.stderr.write(f'plan_facts.py: {message}\n')
    return 2

def main(argv: list[str] | None=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('--root')
    parser.add_argument('--source')
    args = parser.parse_args(argv)
    if not args.root or not Path(args.root).is_dir():
        return _refuse('--root must name a directory')
    if not args.source:
        return _refuse('--source must name an existing file')
    try:
        packet = build_facts(Path(args.root), args.source)
    except FileNotFoundError:
        return _refuse('--source must name an existing file')
    print(json.dumps(packet, sort_keys=True, separators=(',', ':')))
    return 0
if __name__ == '__main__':
    raise SystemExit(main())
