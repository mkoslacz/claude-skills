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


def _vocab(ext: str) -> tuple[list[str], ...]:
    family = "JS" if ext in JS_SUFFIXES else ext[1:].upper()
    return tuple(
        globals()[f"{family}_{kind}"] for kind in ("IO", "EXTERNAL", "PARALLEL")
    )


DEFS = (ast.FunctionDef, ast.AsyncFunctionDef)
BOUNDARIES = (*DEFS, ast.Lambda, ast.ClassDef)
LOOPS = (ast.For, ast.AsyncFor, ast.While)
SIGNATURE = r"(\w+)(?:<[^{};\n]*>|\[[^\[\]]*\])?\s*\(([^()]*)\)"
FUNCTION = r"\b(?:func|fn)\s+(?:\([^)]*\)\s+)?" + SIGNATURE + r"[^{;\n]*\{"
METHOD = (
    r"(?<![^{};\n])[ \t]*+(?!(?:if|else|for|while|switch|catch|on|with|await|return)\b)(?:[\w<>?, \[\]]+[ \t]+)?(?!function\b)"
    + SIGNATURE
    + r"\s*(?::[^{};\n=]+)?\s*(?:async\*?|sync\*)?\s*(?:\{|=>)"
)
ARROW = r"\b(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s+)?(?:function\s*)?\(([^()]*)\)\s*(?::[^{};\n=]+)?(?:=>\s*\{?|\{)"
CALL_SITE = re.compile(r"(?<![\w$])(\w+)\s*\(")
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
    out["loop_io"] += [_row(path, at, loop_line=line, call=hit) for at, hit in io_hits]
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
            or called.endswith("." + word.lstrip("."))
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
    return called if ast.unparse(call) == f"{called}({', '.join(names)})" else None


def _depths(loops: list[Block]) -> list[int]:
    depths = [0] * len(loops)
    stacks: dict[Any, list[int]] = {}
    for index, loop in enumerate(loops):
        stack = stacks.setdefault(loop[3], [])
        while stack and loops[stack[-1]][2] <= loop[0]:
            stack.pop()
        stack.append(index)
        depths[stack[0]] = max(depths[stack[0]], len(stack))
    return depths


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
    parts.append(text[start:].strip())
    return list(filter(None, parts))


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
    patterns = [METHOD if ext in JS_SUFFIXES | {".dart"} else FUNCTION]
    if ext in JS_SUFFIXES:
        patterns.append(ARROW)
    found: list[Block] = []
    for match in (
        match for pattern in patterns for match in re.finditer(pattern, text)
    ):
        left = match.end()
        right = (
            _close(text, left - 1) - 1
            if text[left - 1] == "{"
            else text.find(";", left)
        )
        if right >= left:
            found.append((*match.groups(), match.start(1), left, right))
    return sorted(found, key=lambda func: func[2])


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
    for name, params, start, left, right in funcs:
        defs[name] += bool(CALL_SITE.match(text, start))
        if (
            (match := re.fullmatch(FORWARD, text[left:right].strip(), re.S))
            and not SKIPPED.fullmatch(name)
            and _params(match.group(2), ext, True) == _params(params, ext)
        ):
            out["wrappers"].append(
                _row(path, _line(text, start), name=name, target=match.group(1))
            )
    loop_pattern = JS_LOOP if ext in JS_SUFFIXES | {".dart"} else LOOP
    loop_pattern += r"|\bloop\s*\{" if ext == ".rs" else ""
    loops = []
    for match in re.finditer(loop_pattern, text):
        start, left = match.span()
        inside = [func for func in funcs if func[3] <= start < func[4]]
        outer, owner = (inside[0], inside[-1]) if inside else (None, None)
        loops.append((start, left, _close(text, left - 1) - 1, owner, outer))
    for (start, left, right, owner, outer), depth in zip(
        loops, _depths(loops), strict=True
    ):
        spans = [(left, right)]
        if text.startswith("while", start):
            spans.append((start + len("while"), left))
        outer_span = outer[3:] if outer else (0, len(text))
        found = (
            [(_line(text, at), word) for at, word in _hits(text, io, spans)],
            sorted({word for _, word in _hits(text, external, spans)})
            if not _hits(text, pools, [outer_span])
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
        ext = PurePosixPath(path).suffix.lower()
        if ext == ".py":
            _python(path, text, out, defs)
        elif ext in JS_SUFFIXES | {".swift", ".dart", ".go", ".rs"}:
            _braced(path, text, ext, out, defs)
    sites = Counter(CALL_SITE.findall("\0".join(src.values()))) - defs
    wrappers = []
    for row in out["wrappers"]:
        name, called = row["name"], row["target"]
        target = re.split(r"\.|::", called)[-1]
        count = sites[name] - (called != target == name)
        if count <= 1:
            wrappers.append({**row, "target": target, "call_sites": count})
    out["wrappers"] = wrappers
    out["loop_io"] = list({tuple(row.values()): row for row in out["loop_io"]}.values())
    for rows in out.values():
        rows.sort(key=lambda row: (row["path"], row["line"], row.get("call", "")))
    out["nested_loops"].sort(key=lambda row: row["depth"], reverse=True)
    for key in ("nested_loops", "wrappers"):
        out[f"{key}_total"] = len(out[key])
        out[key] = out[key][:OUTLIER_CAP]
    return out
