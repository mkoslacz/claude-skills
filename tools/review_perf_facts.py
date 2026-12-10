"""Loop, serial-call and wrapper facts for review."""

import ast
import re
from collections import Counter
from typing import Any

Out = dict[str, Any]
Block = tuple[Any, ...]

OUTLIER_CAP = 50


def _words(text: str) -> list[str]:
    return text.split("|")


PY_LOOP_IO = _words(
    "subprocess.run|subprocess.Popen|subprocess.call|subprocess.check_call|subprocess.check_output|os.system|open|.read_text|.read_bytes|json.loads|json.load|yaml.safe_load|yaml.load|re.compile|await"
)
JS_LOOP_IO = _words(
    "fetch(|await|readFileSync(|readFile(|execSync(|spawnSync(|JSON.parse(|new RegExp("
)
SWIFT_LOOP_IO = _words(
    "await|String(contentsOf|Data(contentsOf|FileManager|Process(|URLSession"
)
DART_LOOP_IO = _words(
    "await|readAsString|readAsBytes|readAsLines|Process.run(|jsonDecode(|RegExp(|http.get("
)
GO_LOOP_IO = _words(
    "os.ReadFile(|os.Open(|ioutil.ReadFile(|exec.Command(|http.Get(|http.Post(|json.Unmarshal(|regexp.MustCompile(|regexp.Compile("
)
RS_LOOP_IO = _words(
    ".await|fs::read_to_string(|fs::read(|File::open(|Command::new(|Regex::new(|serde_json::from_str("
)
PY_EXTERNAL = PY_LOOP_IO[:6] + ["requests.", "urllib.request.urlopen", "await"]
JS_EXTERNAL = _words("fetch(|await|execSync(|spawnSync(")
SWIFT_EXTERNAL = _words("URLSession|await|Process(")
DART_EXTERNAL = _words("http.get(|Process.run(|await")
GO_EXTERNAL = _words("exec.Command(|http.Get(|http.Post(")
RS_EXTERNAL = _words(".await|Command::new(")
PY_CONCURRENCY = _words(
    "ThreadPoolExecutor|ProcessPoolExecutor|asyncio.gather|TaskGroup|as_completed"
)
JS_CONCURRENCY = _words("Promise.all|Promise.allSettled")
SWIFT_CONCURRENCY = _words("withTaskGroup|withThrowingTaskGroup|async let")
DART_CONCURRENCY = ["Future.wait"]
GO_CONCURRENCY = _words("go |sync.WaitGroup|errgroup")
RS_CONCURRENCY = _words("join_all|try_join_all|tokio::spawn|join!|try_join!|par_iter")
JS_SUFFIXES = {".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx"}


def _vocabulary(suffix: str) -> tuple[list[str], ...]:
    family = "JS" if suffix in JS_SUFFIXES else suffix[1:].upper()
    return tuple(
        globals()[f"{family}_{kind}"] for kind in ("LOOP_IO", "EXTERNAL", "CONCURRENCY")
    )


BOUNDARIES = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)
LOOPS = (ast.For, ast.AsyncFor, ast.While)
FUNCTION = r"\b(?:function|func|fn)\s+(\w+)\s*\(([^)]*)\)[^{;]*\{"
ARROW = r"\b(?:const|let|var)\s+(\w+)\s*=\s*\(([^)]*)\)\s*=>\s*\{?"
DART_FUNCTION = r"\b[\w<>?, \[\]]+\s+(\w+)\s*\(([^)]*)\)(?:[^{;]*\{|\s*=>)"
FORWARD = r"(?:return\s+)?([\w.$:]+)\s*\((.*?)\)\s*;?"
LOOP = r"\b(?:for|while)\s+[^{}\n]*\{"
JS_LOOP = r"\b(?:for|while)\s*\([^{}]*\)\s*\{"
SKIPPED = re.compile(r"main|__.*__")


def _row(path: str, line: int, **fields: Any) -> Out:
    return {"path": path, "line": line, **fields}


def _line(text: str, at: int) -> int:
    return text.count("\n", 0, at) + 1


def _emit(out: Out, path: str, line: int, scope: str, found: Block, depth: int) -> None:
    io_hits, calls = found
    out["loop_io"] += [_row(path, at, loop_line=line, call=hit) for at, hit in io_hits]
    if calls:
        out["serial_external_loops"].append(
            _row(path, line, function=scope, calls=calls)
        )
    if depth > 1:
        out["nested_loops"].append(_row(path, line, function=scope, depth=depth))


def _walk(node: ast.AST) -> Any:
    if not isinstance(node, BOUNDARIES):
        yield node
        for child in ast.iter_child_nodes(node):
            yield from _walk(child)


def _py_hits(body: Any, markers: list[str]) -> Any:
    for node in (child for item in body for child in _walk(item)):
        if isinstance(node, ast.Await | ast.Call):
            called = ast.unparse(node.func) if isinstance(node, ast.Call) else "await"
            for marker in markers:
                if marker == called or (
                    called.startswith(marker)
                    if marker.endswith(".")
                    else marker.startswith(".") and called.endswith(marker)
                ):
                    yield node.lineno, marker


def _py_wrapper(node: ast.FunctionDef | ast.AsyncFunctionDef) -> str | None:
    body = node.body
    call = body[0].value if isinstance(body[0], (ast.Return, ast.Expr)) else None
    if node.decorator_list or SKIPPED.fullmatch(node.name) or len(body) != 1:
        return None
    if not isinstance(call, ast.Call) or not isinstance(call.func, ast.Name):
        return None
    args = node.args
    names = [
        arg.arg
        for arg in args.posonlyargs + args.args
        if arg.arg not in ("self", "cls")
    ]
    names += ["*" + args.vararg.arg] if args.vararg else []
    names += [f"{arg.arg}={arg.arg}" for arg in args.kwonlyargs]
    names += ["**" + args.kwarg.arg] if args.kwarg else []
    target = call.func.id
    return target if ast.unparse(call) == f"{target}({', '.join(names)})" else None


def _inside(outer: Block, inner: Block) -> Any:
    return outer[1] <= inner[0] < outer[2] and outer[3] == inner[3]


def _depths(loops: list[Block]) -> list[int]:
    levels = [1 + sum(_inside(up, loop) for up in loops) for loop in loops]
    return [
        (level == 1)
        * max(
            (levels[at] for at, peer in enumerate(loops) if _inside(loop, peer)),
            default=1,
        )
        for loop, level in zip(loops, levels, strict=True)
    ]


def _python(path: str, text: str, out: Out, defs: Any) -> None:
    try:
        tree = ast.parse(text)
    except (SyntaxError, ValueError):
        return
    io, external, pools = _vocabulary(".py")
    scopes = [("<module>", tree.body)]
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            scopes.append(("<module>", node.body))
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            defs[node.name] += 1
            scopes.append((node.name, node.body))
            if target := _py_wrapper(node):
                out["wrappers"].append(
                    _row(path, node.lineno, name=node.name, target=target)
                )
    for scope, body in scopes:
        parallel = any(_py_hits(body, pools))
        loops = [
            node for item in body for node in _walk(item) if isinstance(node, LOOPS)
        ]
        spans = [
            (it.lineno, it.lineno + 1, (it.end_lineno or 0) + 1, 0) for it in loops
        ]
        for loop, depth in zip(loops, _depths(spans), strict=True):
            test = [loop.test] if isinstance(loop, ast.While) else []
            calls = {marker for _, marker in _py_hits(loop.body, external)}
            found = (
                list(_py_hits([*loop.body, *test], io)),
                sorted(calls) * (not parallel),
            )
            _emit(out, path, loop.lineno, scope, found, depth)


def _split(text: str) -> list[str]:
    parts, start, depth = [], 0, 0
    for at, char in enumerate(text):
        depth += (char in "(<[{") - (char in ")>]}")
        if char == "," and depth == 0:
            parts.append(text[start:at].strip())
            start = at + 1
    return [part for part in [*parts, text[start:].strip()] if part]


def _params(text: str, suffix: str) -> list[str]:
    names = []
    for part in _split(text):
        fields = re.findall(r"[\w$]+", re.split(r"[:=]", part)[0])
        if fields:
            name = fields[-1] if suffix in (".swift", ".rs", ".dart") else fields[0]
            names += [name] * (name != "_")
    return names


def _close(text: str, opening: int) -> int:
    depth = 0
    for at in range(opening, len(text)):
        depth += (text[at] == "{") - (text[at] == "}")
        if depth == 0:
            return at + 1
    return len(text)


def _functions(text: str, suffix: str) -> list[Block]:
    patterns = [FUNCTION] + [ARROW] * (suffix in JS_SUFFIXES)
    patterns += [DART_FUNCTION] * (suffix == ".dart")
    found: list[Block] = []
    seen: set[int] = set()
    for pattern in patterns:
        for match in re.finditer(pattern, text):
            if match.start(1) in seen:
                continue
            seen.add(match.start(1))
            opening = text.find("{", match.start(), match.end())
            if opening >= 0:
                end = _close(text, opening)
                left, right = opening + 1, end - 1
            else:
                left, right = match.end(), text.find(";", match.end())
                end = right + 1
            if right >= 0:
                found.append(
                    (*match.groups(), match.start(), end, left, right, pattern != ARROW)
                )
    return found


def _hits(text: str, markers: list[str], spans: Any) -> Any:
    found = re.compile("|".join(map(re.escape, markers)))
    return [
        (hit.start(), hit.group())
        for lo, hi in spans
        for hit in found.finditer(text, lo, hi)
    ]


def _braced(path: str, text: str, suffix: str, out: Out, defs: Any) -> None:
    io, external, pools = _vocabulary(suffix)
    funcs = _functions(text, suffix)
    for name, params, start, _end, left, right, is_def in funcs:
        defs[name] += is_def
        match = re.fullmatch(FORWARD, text[left:right].strip(), re.S)
        if (
            match
            and not SKIPPED.fullmatch(name)
            and _split(match.group(2)) == _params(params, suffix)
        ):
            target = match.group(1).split(".")[-1].split("::")[-1]
            out["wrappers"].append(
                _row(path, _line(text, start), name=name, target=target)
            )
    loops = []
    pattern = JS_LOOP if suffix in JS_SUFFIXES else LOOP
    pattern += r"|\bloop\s*\{" * (suffix == ".rs")
    for match in re.finditer(pattern, text):
        start = match.start()
        opening = text.find("{", start, match.end())
        inside = [func for func in funcs if func[2] < start < func[3]]
        owner = min(inside, key=lambda func: func[3] - func[2], default=None)
        loops.append(
            (start, opening + 1, _close(text, opening) - 1, owner, match.group())
        )
    depths = _depths([loop[:4] for loop in loops])
    for (start, left, right, owner, head), depth in zip(loops, depths, strict=True):
        spans = [(left, right)] + [(start + 5, left)] * head.startswith("while")
        owner_text = text[owner[4] : owner[5]] if owner else text
        found = (
            [(_line(text, at), marker) for at, marker in _hits(text, io, spans)],
            sorted({marker for _, marker in _hits(text, external, spans)})
            * (not any(marker in owner_text for marker in pools)),
        )
        scope = owner[0] if owner else "<module>"
        _emit(out, path, _line(text, start), scope, found, depth)


def perf_hotspots(src: dict[str, str]) -> dict[str, Any]:
    """Return deterministic loop, serial-call and trivial-wrapper facts."""
    keys = ("loop_io", "nested_loops", "serial_external_loops", "wrappers")
    out: Out = {key: [] for key in keys}
    defs: Any = Counter()
    for path, text in sorted(src.items()):
        suffix = path[path.rfind(".") :].lower()
        if suffix == ".py":
            _python(path, text, out, defs)
        elif suffix in JS_SUFFIXES | {".swift", ".dart", ".go", ".rs"}:
            _braced(path, text, suffix, out, defs)
    sites = Counter(
        name
        for text in src.values()
        for name in re.findall(r"(?<![\w$])(\w+)\s*\(", text)
    )
    out["wrappers"] = [
        {**row, "call_sites": count}
        for row in out["wrappers"]
        if (count := sites[row["name"]] - defs[row["name"]]) <= 1
    ]
    out["loop_io"] = list({tuple(row.values()): row for row in out["loop_io"]}.values())
    for rows in out.values():
        rows.sort(key=lambda row: (row["path"], row["line"], row.get("call", "")))
    out["nested_loops_total"] = len(out["nested_loops"])
    out["wrappers_total"] = len(out["wrappers"])
    out["nested_loops"].sort(key=lambda row: row["depth"], reverse=True)
    for key in ("nested_loops", "wrappers"):
        out[key] = out[key][:OUTLIER_CAP]
    return out
