"""Collect lightweight loop and forwarding candidates for review."""

import ast
import re
from pathlib import PurePosixPath
from typing import Any

OUTLIER_CAP = 50
PY_LOOP_IO = "subprocess.run|subprocess.Popen|subprocess.call|subprocess.check_call|subprocess.check_output|os.system|open|.read_text|.read_bytes|json.loads|json.load|yaml.safe_load|yaml.load|re.compile|await".split(  # noqa: SIM905
    "|"
)
JS_LOOP_IO = "fetch(|await|readFileSync(|readFile(|execSync(|spawnSync(|JSON.parse(|new RegExp(".split(  # noqa: SIM905
    "|"
)
SWIFT_LOOP_IO = (
    "await|String(contentsOf|Data(contentsOf|FileManager|Process(|URLSession".split("|")  # noqa: SIM905
)
DART_LOOP_IO = "await|readAsString|readAsBytes|readAsLines|Process.run(|jsonDecode(|RegExp(|http.get(".split(  # noqa: SIM905
    "|"
)
GO_LOOP_IO = "os.ReadFile(|os.Open(|ioutil.ReadFile(|exec.Command(|http.Get(|http.Post(|json.Unmarshal(|regexp.MustCompile(|regexp.Compile(".split(  # noqa: SIM905
    "|"
)
RUST_LOOP_IO = ".await|fs::read_to_string(|fs::read(|File::open(|Command::new(|Regex::new(|serde_json::from_str(".split(  # noqa: SIM905
    "|"
)
PY_EXTERNAL = PY_LOOP_IO[:6] + ["requests.", "urllib.request.urlopen", "await"]
JS_EXTERNAL = ["fetch(", "await", "execSync(", "spawnSync("]
SWIFT_EXTERNAL = ["URLSession", "await", "Process("]
DART_EXTERNAL = ["http.get(", "Process.run(", "await"]
GO_EXTERNAL = ["exec.Command(", "http.Get(", "http.Post("]
RUST_EXTERNAL = [".await", "Command::new("]
PY_CONCURRENCY = "ThreadPoolExecutor|ProcessPoolExecutor|asyncio.gather|TaskGroup|as_completed".split(  # noqa: SIM905
    "|"
)
JS_CONCURRENCY = "Promise.all|Promise.allSettled".split("|")  # noqa: SIM905
SWIFT_CONCURRENCY = "withTaskGroup|withThrowingTaskGroup|async let".split("|")  # noqa: SIM905
DART_CONCURRENCY = ["Future.wait"]
GO_CONCURRENCY = "go |sync.WaitGroup|errgroup".split("|")  # noqa: SIM905
RUST_CONCURRENCY = "join_all|try_join_all|tokio::spawn|join!|try_join!|par_iter".split(  # noqa: SIM905
    "|"
)
LANGUAGES = {
    "py": (PY_LOOP_IO, PY_EXTERNAL, PY_CONCURRENCY),
    "js": (JS_LOOP_IO, JS_EXTERNAL, JS_CONCURRENCY),
    "swift": (SWIFT_LOOP_IO, SWIFT_EXTERNAL, SWIFT_CONCURRENCY),
    "dart": (DART_LOOP_IO, DART_EXTERNAL, DART_CONCURRENCY),
    "go": (GO_LOOP_IO, GO_EXTERNAL, GO_CONCURRENCY),
    "rs": (RUST_LOOP_IO, RUST_EXTERNAL, RUST_CONCURRENCY),
}
JS_SUFFIXES = {".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx"}
BRACED_SUFFIXES = JS_SUFFIXES | {".swift", ".dart", ".go", ".rs"}
BOUNDARIES = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)
LOOPS = (ast.For, ast.AsyncFor, ast.While)


def _suffix(path: str) -> str:
    return PurePosixPath(path).suffix.lower()


def _family(suffix: str) -> str:
    return "js" if suffix in JS_SUFFIXES else suffix[1:]


def _line(text: str, position: int) -> int:
    return text.count("\n", 0, position) + 1


def _row(path: str, line: int, **fields: Any) -> dict[str, Any]:
    return {"path": path, "line": line, **fields}


def _walk(node: ast.AST):
    if isinstance(node, BOUNDARIES):
        return
    yield node
    for child in ast.iter_child_nodes(node):
        yield from _walk(child)


def _name(node: ast.AST) -> str:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        parent = _name(node.value)
        return f"{parent}.{node.attr}" if parent else node.attr
    return ""


def _matches(node: ast.Call, markers: list[str]) -> list[str]:
    called = _name(node.func)
    return [
        marker
        for marker in markers
        if marker == called
        or marker.endswith(".")
        and called.startswith(marker)
        or marker.startswith(".")
        and called.endswith(marker)
    ]


def _py_hits(node: ast.AST, markers: list[str]):
    for child in _walk(node):
        if isinstance(child, ast.Await) and "await" in markers:
            yield child.lineno, "await"
        if isinstance(child, ast.Call):
            for marker in _matches(child, markers):
                yield child.lineno, marker


def _py_wrapper(node: ast.FunctionDef | ast.AsyncFunctionDef) -> str | None:
    if (
        node.decorator_list
        or node.name == "main"
        or node.name.startswith("__")
        and node.name.endswith("__")
        or len(node.body) != 1
    ):
        return None
    statement = node.body[0]
    call = statement.value if isinstance(statement, (ast.Return, ast.Expr)) else None
    if not isinstance(call, ast.Call) or not isinstance(call.func, ast.Name):
        return None
    arguments = node.args
    positional = arguments.posonlyargs + arguments.args
    expected = [item.arg for item in positional if item.arg not in ("self", "cls")]
    expected += ["*" + arguments.vararg.arg] if arguments.vararg else []
    expected.extend(f"{item.arg}={item.arg}" for item in arguments.kwonlyargs)
    if arguments.kwarg:
        expected.append("**" + arguments.kwarg.arg)
    actual = [ast.unparse(item) for item in call.args]
    actual.extend(
        f"{item.arg}={ast.unparse(item.value)}"
        if item.arg
        else "**" + ast.unparse(item.value)
        for item in call.keywords
    )
    return call.func.id if actual == expected else None


def _python(tree, path, result, definitions):
    io_markers, external_markers, concurrency_markers = LANGUAGES["py"]
    io_rows, nested_rows, serial_rows, wrapper_rows = (
        result[key]
        for key in ("loop_io", "nested_loops", "serial_external_loops", "wrappers")
    )
    scopes = [("<module>", tree)]
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            definitions[node.name] = definitions.get(node.name, 0) + 1
            scopes.append((node.name, ast.Module(body=node.body, type_ignores=[])))
            target = _py_wrapper(node)
            if target:
                wrapper_rows.append(
                    _row(path, node.lineno, name=node.name, target=target, call_sites=0)
                )
        elif isinstance(node, ast.ClassDef):
            scopes.append(("<module>", ast.Module(body=node.body, type_ignores=[])))
    for function, scope in scopes:
        nodes = list(_walk(scope))
        loops = [node for node in nodes if isinstance(node, LOOPS)]
        parents = {
            child: node
            for node in nodes
            for child in ast.iter_child_nodes(node)
            if not isinstance(child, BOUNDARIES)
        }
        depths, roots, peaks = {}, {}, {}
        for loop in loops:
            parent = parents.get(loop)
            while parent and parent not in depths:
                parent = parents.get(parent)
            depths[loop] = depths[parent] + 1 if parent else 1
            roots[loop] = roots[parent] if parent else loop
            peaks[roots[loop]] = max(peaks.get(roots[loop], 1), depths[loop])
        nested_rows.extend(
            _row(path, root.lineno, function=function, depth=depth)
            for root, depth in peaks.items()
            if depth > 1
        )
        parallel = any(_py_hits(scope, concurrency_markers))
        for loop in loops:
            body = [*loop.body, *([loop.test] if isinstance(loop, ast.While) else [])]
            for statement in body:
                io_rows.extend(
                    _row(path, line, loop_line=loop.lineno, call=marker)
                    for line, marker in _py_hits(statement, io_markers)
                )
            calls = sorted(
                {
                    marker
                    for _, marker in _py_hits(
                        ast.Module(body=loop.body, type_ignores=[]), external_markers
                    )
                }
            )
            if calls and not parallel:
                serial_rows.append(
                    _row(path, loop.lineno, function=function, calls=calls)
                )


def _split(text):
    parts, start, depth = [], 0, 0
    for position, character in enumerate(text):
        depth += (character in "(<[{") - (character in ")>]}")
        if character == "," and depth == 0:
            parts.append(text[start:position].strip())
            start = position + 1
    tail = text[start:].strip()
    return parts + ([tail] if tail else [])


def _params(text, suffix):
    names = []
    for part in _split(text):
        fields = (
            part.split("=", 1)[0].strip().removeprefix("...").split(":", 1)[0].split()
        )
        if fields:
            name = fields[-1] if suffix in (".swift", ".rs", ".dart") else fields[0]
            if name != "_":
                names.append(name)
    return names


def _close(text, opening):
    depth = 0
    for position in range(opening, len(text)):
        depth += (text[position] == "{") - (text[position] == "}")
        if depth == 0:
            return position + 1
    return len(text)


def _functions(text, suffix):
    patterns = [(r"\b(?:function|func|fn)\s+(\w+)\s*\(([^)]*)\)[^{;]*\{", True)]
    if suffix in JS_SUFFIXES:
        patterns.append(
            (r"\b(?:const|let|var)\s+(\w+)\s*=\s*\(([^)]*)\)\s*=>\s*\{?", False)
        )
    if suffix == ".dart":
        patterns.append(
            (r"\b[\w<>?, \[\]]+\s+(\w+)\s*\(([^)]*)\)(?:[^{;]*\{|\s*=>)", True)
        )
    functions, seen = [], set()
    for pattern, is_definition in patterns:
        for match in re.finditer(pattern, text):
            if match.start(1) in seen:
                continue
            seen.add(match.start(1))
            opening = text.find("{", match.start(), match.end())
            if opening >= 0:
                end = _close(text, opening)
                left, right = opening + 1, end - 1
            else:
                left = match.end()
                right = text.find(";", left)
                if right < 0:
                    continue
                end = right + 1
            functions.append(
                (
                    match.group(1),
                    match.group(2),
                    match.start(),
                    left,
                    right,
                    end,
                    is_definition,
                )
            )
    return functions


def _forward(body, parameters):
    match = re.fullmatch(r"(?:return\s+)?([\w.$:]+)\s*\((.*?)\)\s*;?", body, re.S)
    if not match or [arg.strip() for arg in _split(match.group(2))] != parameters:
        return None
    return match.group(1).split(".")[-1].split("::")[-1]


def _loops(text, suffix):
    if suffix in JS_SUFFIXES:
        pattern = r"\b(for|while)\s*\([^{}]*\)\s*\{"
    elif suffix == ".rs":
        pattern = r"\b(?:for|while)\s+[^{}\n]*\{|\bloop\s*\{"
    else:
        pattern = r"\b(?:for|while)\s+[^{}\n]*\{"
    loops = []
    for match in re.finditer(pattern, text):
        opening = text.find("{", match.start(), match.end())
        end = _close(text, opening)
        loops.append((match.start(), opening + 1, end - 1, match.group(0).split()[0]))
    return loops


def _hits(text, markers, start, end):
    for marker in markers:
        position = text.find(marker, start, end)
        while position >= 0:
            yield position, marker
            position = text.find(marker, position + len(marker), end)


def _braced(path, text, suffix, result, definitions):
    io_markers, external_markers, concurrency_markers = LANGUAGES[_family(suffix)]
    io_rows, nested_rows, serial_rows, wrapper_rows = (
        result[key]
        for key in ("loop_io", "nested_loops", "serial_external_loops", "wrappers")
    )
    functions = _functions(text, suffix)
    for name, params, start, left, right, _end, is_definition in functions:
        if is_definition:
            definitions[name] = definitions.get(name, 0) + 1
        if name != "main" and not (name.startswith("__") and name.endswith("__")):
            target = _forward(text[left:right].strip(), _params(params, suffix))
            if target:
                wrapper_rows.append(
                    _row(
                        path, _line(text, start), name=name, target=target, call_sites=0
                    )
                )
    loops = _loops(text, suffix)
    for start, left, right, keyword in loops:
        owner = min(
            (item for item in functions if item[2] < start < item[5]),
            key=lambda item: item[5] - item[2],
            default=None,
        )
        same = [
            loop
            for loop in loops
            if (
                min(
                    (item for item in functions if item[2] < loop[0] < item[5]),
                    key=lambda item: item[5] - item[2],
                    default=None,
                )
            )
            == owner
        ]
        spans = [(left, right)]
        if keyword.startswith("while"):
            spans.append((start + len("while"), left))
        line = _line(text, start)
        for span in spans:
            io_rows.extend(
                _row(path, _line(text, position), loop_line=line, call=marker)
                for position, marker in _hits(text, io_markers, *span)
            )
        calls = sorted(
            {
                marker
                for span in spans
                for _, marker in _hits(text, external_markers, *span)
            }
        )
        owner_text = text[owner[3] : owner[4]] if owner else text
        if calls and not any(marker in owner_text for marker in concurrency_markers):
            serial_rows.append(
                _row(
                    path, line, function=owner[0] if owner else "<module>", calls=calls
                )
            )
        nested = [loop for loop in same if left <= loop[0] < right]
        outermost = not any(
            loop[1] <= start < loop[2] for loop in same if loop[0] != start
        )
        depth = max(
            (
                1 + sum(parent[1] <= child[0] < parent[2] for parent in same)
                for child in nested
            ),
            default=1,
        )
        if outermost and depth > 1:
            nested_rows.append(
                _row(
                    path, line, function=owner[0] if owner else "<module>", depth=depth
                )
            )


def perf_hotspots(src: dict[str, str]) -> dict[str, Any]:
    """Return deterministic loop, serial-call and trivial-wrapper facts."""
    keys = ("loop_io", "nested_loops", "serial_external_loops", "wrappers")
    result = {key: [] for key in keys}
    definitions = {}
    for path, text in sorted(src.items()):
        suffix = _suffix(path)
        if suffix == ".py":
            try:
                tree = ast.parse(text)
            except (SyntaxError, ValueError):
                continue
            _python(tree, path, result, definitions)
        elif suffix in BRACED_SUFFIXES:
            _braced(path, text, suffix, result, definitions)
    for name in {row["name"] for row in result["wrappers"]}:
        pattern = re.compile(rf"(?<![\w$]){re.escape(name)}\s*\(")
        count = sum(
            len(pattern.findall(text)) for text in src.values()
        ) - definitions.get(name, 0)
        for row in result["wrappers"]:
            if row["name"] == name:
                row["call_sites"] = count
    result["loop_io"] = list(
        {
            (row["path"], row["line"], row["loop_line"], row["call"]): row
            for row in result["loop_io"]
        }.values()
    )
    result["loop_io"].sort(key=lambda row: (row["path"], row["line"], row["call"]))
    result["nested_loops_total"] = len(result["nested_loops"])
    result["nested_loops"].sort(
        key=lambda row: (-row["depth"], row["path"], row["line"])
    )
    result["nested_loops"] = result["nested_loops"][:OUTLIER_CAP]
    result["serial_external_loops"].sort(key=lambda row: (row["path"], row["line"]))
    result["wrappers"] = [row for row in result["wrappers"] if row["call_sites"] <= 1]
    result["wrappers"].sort(key=lambda row: (row["path"], row["line"]))
    result["wrappers_total"] = len(result["wrappers"])
    result["wrappers"] = result["wrappers"][:OUTLIER_CAP]
    return result
