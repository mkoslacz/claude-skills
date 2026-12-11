"""Performance facts."""

import ast
import re
from collections import Counter
from pathlib import PurePosixPath
from typing import Any

Out = dict[str, Any]
Block = tuple[Any, ...]

OUTLIER_CAP = 50


def _words(text: str) -> list[str]:
    return text.split("|")


PY_IO = _words(
    "subprocess.run|subprocess.Popen|subprocess.call|subprocess.check_call|subprocess.check_output|os.system|open|.read_text|.read_bytes|json.loads|json.load|yaml.safe_load|yaml.load|re.compile|await"
)
JS_IO = _words(
    "fetch(|await|readFileSync(|readFile(|execSync(|spawnSync(|JSON.parse(|new RegExp("
)
SWIFT_IO = _words(
    "await|String(contentsOf|Data(contentsOf|FileManager|Process(|URLSession"
)
DART_IO = _words(
    "await|readAsString|readAsBytes|readAsLines|Process.run(|jsonDecode(|RegExp(|http.get("
)
GO_IO = _words(
    "os.ReadFile(|os.Open(|ioutil.ReadFile(|exec.Command(|http.Get(|http.Post(|json.Unmarshal(|regexp.MustCompile(|regexp.Compile("
)
RS_IO = _words(
    ".await|fs::read_to_string(|fs::read(|File::open(|Command::new(|Regex::new(|serde_json::from_str("
)
PY_EXTERNAL = PY_IO[:6] + ["requests.", "urllib.request.urlopen", "await"]
JS_EXTERNAL = JS_IO[:2] + JS_IO[4:6]
SWIFT_EXTERNAL = SWIFT_IO[:1] + SWIFT_IO[4:6]
DART_EXTERNAL = _words("http.get(|Process.run(|await")
GO_EXTERNAL = GO_IO[3:6]
RS_EXTERNAL = [RS_IO[0], RS_IO[4]]
PY_PARALLEL = _words(
    "ThreadPoolExecutor|ProcessPoolExecutor|asyncio.gather|TaskGroup|as_completed"
)
JS_PARALLEL = _words("Promise.all|Promise.allSettled")
SWIFT_PARALLEL = _words("withTaskGroup|withThrowingTaskGroup|async let")
DART_PARALLEL = ["Future.wait"]
GO_PARALLEL = _words("go |sync.WaitGroup|errgroup")
RS_PARALLEL = _words("join_all|try_join_all|tokio::spawn|join!|try_join!|par_iter")
JS_SUFFIXES = {".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx"}


def _suffix(path: str) -> str:
    return PurePosixPath(path).suffix.lower()


def _vocab(ext: str) -> tuple[list[str], ...]:
    return {
        ".py": (PY_IO, PY_EXTERNAL, PY_PARALLEL),
        ".swift": (SWIFT_IO, SWIFT_EXTERNAL, SWIFT_PARALLEL),
        ".dart": (DART_IO, DART_EXTERNAL, DART_PARALLEL),
        ".go": (GO_IO, GO_EXTERNAL, GO_PARALLEL),
        ".rs": (RS_IO, RS_EXTERNAL, RS_PARALLEL),
    }.get(ext, (JS_IO, JS_EXTERNAL, JS_PARALLEL))


DEFS = (ast.FunctionDef, ast.AsyncFunctionDef)
BOUNDARIES = (*DEFS, ast.Lambda, ast.ClassDef)
LOOPS = (ast.For, ast.AsyncFor, ast.While)
FUNCTION = r"(?:^|[{};\n])[ \t]*(?:[\w<>?, \[\]]+[ \t]+)?(?:\([^)]*\)[ \t]+)?(?!(?:if|for|while|switch|catch|with|function|await)\b)(\w+)(?:<[^{}]*>|\[[^\[\]]*\])?\s*\(([^()]*)\)[^{;\n]*(?:\{|=>)"
ARROW = r"\b(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s*)?\(([^()]*)\)\s*=>\s*\{?"
FORWARD = r"(?:return\s+)?([\w.$:]+)\s*\((.*?)\)\s*;?"
LOOP = r"\b(?:for|while)\s+[^{}\n]*\{"
JS_LOOP = r"\b(?:for|while)(?:\s+await)?\s*\((?:[^(){}]|\([^(){}]*\))*\)\s*\{"
SKIPPED = re.compile(r"main|__.*__")


def _row(path: str, line: int, **fields: Any) -> Out:
    return {"path": path, "line": line, **fields}


def _line(text: str, at: int) -> int:
    return text.count("\n", 0, at) + 1


def _emit(out: Out, path: str, line: int, scope: str, found: Block, depth: int) -> None:
    io_hits, calls = found
    out["loop_io"].extend(
        _row(path, at, loop_line=line, call=hit) for at, hit in io_hits
    )
    if calls:
        out["serial_external_loops"].append(
            _row(path, line, function=scope, calls=calls)
        )
    if depth > 1:
        out["nested_loops"].append(_row(path, line, function=scope, depth=depth))


def _walk(nodes: Any) -> Any:
    for node in nodes:
        if not isinstance(node, BOUNDARIES):
            yield node
            yield from _walk(ast.iter_child_nodes(node))


def _py_hits(body: Any, markers: list[str]) -> Any:
    for node in _walk(body):
        if not isinstance(node, ast.Await | ast.Call):
            continue
        called = ast.unparse(node.func) if isinstance(node, ast.Call) else "await"
        yield from (
            (node.lineno, word)
            for word in markers
            if word == called
            or called.endswith("." + word)
            or word[0] == "."
            and called.endswith(word)
            or word[-1] == "."
            and called.startswith(word)
        )


def _py_wrapper(node: Any) -> str | None:
    body = node.body
    if node.decorator_list or SKIPPED.fullmatch(node.name) or len(body) != 1:
        return None
    call = body[0].value if isinstance(body[0], ast.Return | ast.Expr) else None
    if not isinstance(call, ast.Call) or not isinstance(
        call.func, ast.Name | ast.Attribute
    ):
        return None
    args = node.args
    names = [
        arg.arg
        for arg in args.posonlyargs + args.args
        if arg.arg not in {"self", "cls"}
    ]
    names += [f"*{args.vararg.arg}"] if args.vararg else []
    names += [f"{arg.arg}={arg.arg}" for arg in args.kwonlyargs]
    names += [f"**{args.kwarg.arg}"] if args.kwarg else []
    called = ast.unparse(call.func)
    if ast.unparse(call) != f"{called}({', '.join(names)})":
        return None
    return called.rsplit(".", 1)[-1]


def _inside(outer: Block, inner: Block) -> Any:
    return outer[1] <= inner[0] < outer[2] and outer[3] == inner[3]


def _depths(loops: list[Block]) -> list[int]:
    levels = [1 + sum(_inside(outer, loop) for outer in loops) for loop in loops]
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
    io, external, pools = _vocab(".py")
    scopes = [("<module>", tree.body)]
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            scopes.append(("<module>", node.body))
        elif isinstance(node, DEFS):
            defs[node.name] += 1
            scopes.append((node.name, node.body))
            if target := _py_wrapper(node):
                out["wrappers"].append(
                    _row(path, node.lineno, name=node.name, target=target)
                )
    for scope, body in scopes:
        parallel = any(_py_hits(body, pools))
        loops = [node for node in _walk(body) if isinstance(node, LOOPS)]
        spans = [
            (loop.lineno, loop.lineno + 1, (loop.body[-1].end_lineno or 0) + 1, 0)
            for loop in loops
        ]
        for loop, depth in zip(loops, _depths(spans), strict=True):
            test = [loop.test] if isinstance(loop, ast.While) else []
            calls = {word for _, word in _py_hits(loop.body, external)}
            found = (
                list(_py_hits([*loop.body, *test], io)),
                sorted(calls) if not parallel else [],
            )
            _emit(out, path, loop.lineno, scope, found, depth)


def _split(text: str) -> list[str]:
    parts, start, depth = [], 0, 0
    for at, char in enumerate(text):
        depth += (char in "(<[{") - (char in ")>]}")
        if char == "," and not depth:
            parts.append(text[start:at].strip())
            start = at + 1
    return [part for part in [*parts, text[start:].strip()] if part]


def _params(text: str, ext: str, call: bool = False) -> list[str]:
    if call:
        return _split(re.sub(r"\b\w+\s*:\s*", "", text) if ext == ".swift" else text)
    index = -1 if ext in (".swift", ".rs", ".dart") else 0
    return [
        fields[index]
        for part in _split(text)
        if (fields := re.findall(r"[\w$]+", re.split(r"[:=]", part)[0]))
        and fields[index] != "_"
        and not (ext == ".rs" and fields[index] in ("self", "cls"))
    ]


def _close(text: str, brace: int) -> int:
    depth = 0
    for at in range(brace, len(text)):
        depth += (text[at] == "{") - (text[at] == "}")
        if not depth:
            return at + 1
    return len(text)


def _functions(text: str, ext: str) -> list[Block]:
    patterns = [FUNCTION, ARROW] if ext in JS_SUFFIXES else [FUNCTION]
    found: list[Block] = []
    for pattern, match in (
        (candidate, found)
        for candidate in patterns
        for found in re.finditer(candidate, text)
    ):
        brace = text.find("{", match.start(1), match.end())
        end = _close(text, brace) if brace >= 0 else text.find(";", match.end()) + 1
        left = brace + 1 if brace >= 0 else match.end()
        if end > left:
            found.append(
                (*match.groups(), match.start(1), end, left, end - 1, pattern != ARROW)
            )
    return found


def _marker(word: str) -> str:
    left = r"(?<![\w$])" if word[0].isalnum() else ""
    right = r"(?![\w$])" if word == "await" else ""
    return left + re.escape(word) + right


def _hits(text: str, markers: list[str], spans: Any) -> Any:
    pattern = re.compile(
        "|".join(_marker(word) for word in sorted(markers, key=len, reverse=True))
    )
    return [
        (hit.start(), hit.group())
        for lo, hi in spans
        for hit in pattern.finditer(text, lo, hi)
    ]


def _braced(path: str, text: str, ext: str, out: Out, defs: Any) -> None:
    io, external, pools = _vocab(ext)
    funcs = _functions(text, ext)
    for name, params, start, _end, left, right, is_def in funcs:
        defs[name] += is_def
        if (
            (match := re.fullmatch(FORWARD, text[left:right].strip(), re.S))
            and not SKIPPED.fullmatch(name)
            and _params(match.group(2), ext, True) == _params(params, ext)
        ):
            target = match.group(1).split(".")[-1].split("::")[-1]
            out["wrappers"].append(
                _row(path, _line(text, start), name=name, target=target)
            )
    loop_pattern = JS_LOOP if ext in JS_SUFFIXES or ext == ".dart" else LOOP
    loop_pattern += r"|\bloop\s*\{" if ext == ".rs" else ""
    loops = []
    for match in re.finditer(loop_pattern, text):
        start = match.start()
        brace = text.find("{", start, match.end())
        inside = [func for func in funcs if func[2] < start < func[3]]
        owner = min(inside, key=lambda func: func[3] - func[2], default=None)
        loops.append((start, brace + 1, _close(text, brace) - 1, owner, match.group()))
    depths = _depths([loop[:4] for loop in loops])
    for (start, left, right, owner, head), depth in zip(loops, depths, strict=True):
        spans = [(left, right)]
        if head.startswith("while"):
            spans.append((start + len("while"), left))
        owner_text = text[owner[4] : owner[5]] if owner else text
        found = (
            [(_line(text, at), word) for at, word in _hits(text, io, spans)],
            sorted({word for _, word in _hits(text, external, spans)})
            if not _hits(owner_text, pools, [(0, len(owner_text))])
            else [],
        )
        scope = owner[0] if owner else "<module>"
        _emit(out, path, _line(text, start), scope, found, depth)


def perf_hotspots(src: dict[str, str]) -> dict[str, Any]:
    out: Out = {
        key: []
        for key in ("loop_io", "nested_loops", "serial_external_loops", "wrappers")
    }
    defs: Any = Counter()
    for path, text in src.items():
        ext = _suffix(path)
        if ext == ".py":
            _python(path, text, out, defs)
        elif ext in JS_SUFFIXES or ext in {".swift", ".dart", ".go", ".rs"}:
            _braced(path, text, ext, out, defs)
    sites = Counter(re.findall(r"(?<![\w$.])(\w+)\s*\(", "\0".join(src.values())))
    out["wrappers"] = [
        {**row, "call_sites": count}
        for row in out["wrappers"]
        if (count := sites[row["name"]] - defs[row["name"]]) <= 1
    ]
    out["loop_io"] = list({tuple(row.values()): row for row in out["loop_io"]}.values())
    for rows in out.values():
        rows.sort(key=lambda row: (row["path"], row["line"], row.get("call", "")))
    out["nested_loops"].sort(key=lambda row: row["depth"], reverse=True)
    for key in ("nested_loops", "wrappers"):
        out[f"{key}_total"] = len(out[key])
        out[key] = out[key][:OUTLIER_CAP]
    return out
