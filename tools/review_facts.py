#!/usr/bin/env python3
"""Print one deterministic JSON facts packet for a code review."""

import argparse
import ast
import json
import posixpath
import re
import subprocess
import sys
from graphlib import CycleError, TopologicalSorter
from pathlib import Path, PurePosixPath as P
from typing import Any

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools import layout_census  # noqa: E402
from tools.review_evidence import SOURCE_SUFFIXES  # noqa: E402

TEST_LINES = 800
PROD_LINES = 500
BAND_LINES = 1000
FUNC_LINES = 50
NESTING = 3
PARAMS = 5
DOC_SUFFIXES = (".md", ".mdx", ".rst", ".txt", ".adoc")
TEST_DIRS = {"test", "tests", "spec", "specs", "__tests__", "e2e"}
FLOW = (ast.If, ast.For, ast.AsyncFor, ast.While, ast.Try, ast.With, ast.AsyncWith)
LAYERS = {"core", "domain", "service", "model", "services", "models", "domains"}
OUTLIER_CAP = 50
KEYWORDS = {"if", "for", "while", "switch", "catch", "return", "else", "guard"}
TEST_NAME = re.compile(
    r"^test(?:_|[A-Z])|(?:[_.-]t|[a-z0-9]T)ests?\.|(?:[_.-]s|[a-z0-9]S)pec\."
)
SMELL = re.compile(
    r"(?<![A-Z])"
    r"((?:CR|IV|OP|EFF|V|Phase|Round|Sprint|PR|Fix|Bug|Ticket)\d+|Regression|Misc)"
    r"(?![a-z])"
)
TYPE = re.compile(
    r"^[ \t]*(?:\w+[ \t]+){0,3}?(?:class|struct|enum|protocol|interface|trait|actor|object)[ \t]+(\w+)",
    re.M,
)
MEMBER = re.compile(r"\b(?:fun(?:c|ction)?|def|fn)\s+\w")
UI_IMPORT = re.compile(
    r"^[ \t]*(?:[#@]?import|from|using|export)\b[^\n]*?(?<![\w.-])"
    r"(SwiftUI|AppKit|UIKit|react|vue|svelte|package:flutter/(?:material|widgets)"
    r"|tkinter|PyQt[56]|PySide6)(?![\w-])",
    re.M,
)
DECL = re.compile(
    r"\b(?:fun(?:c|ction)?|fn)\s+(\w+)\s*(?:<[^>(]*>)?\("
    r"|^[ \t]*(?:[\w<>\[\]?.]+[ \t]+)+(\w+)\("
    r"|\bvar\s+(body)\s*:[^{\n]*(?=\{)",
    re.M,
)
OPEN = re.compile(r"[^{};=]*\{")
BRACE = re.compile(r"[{}]")
JSX = re.compile(r"return\s*\(?\s*<")
BOOL = re.compile(r"\b[Bb]ool(?:ean)?\b|=\s*(?:True|False)\b")


def _text(root: Path, rel: str) -> str | None:
    try:
        return (root / rel).read_bytes().decode("utf-8", "replace")
    except OSError:
        return None


def _suffix(path: str) -> str:
    return P(path).suffix.lower()


def _doc(path: str) -> bool:
    return path.startswith("docs/") or _suffix(path) in DOC_SUFFIXES


def _is_test(path: str) -> bool:
    pure = P(path)
    return bool(
        TEST_DIRS & {x.lower() for x in pure.parts[:-1]} or TEST_NAME.search(pure.name)
    )


def _measures(params: str, skip: tuple[str, ...] = ()) -> tuple[int, int]:
    parts, depth, cur = [], 0, ""
    for ch in params:
        if ch == "," and not depth:
            parts.append(cur)
            cur = ""
            continue
        depth = max(0, depth + (ch in "([{<") - (ch in ")]}>"))
        cur += ch
    parts = [
        y
        for x in [*parts, cur]
        if (y := x.strip()) and y.split(":")[0].split("=")[0].strip() not in skip
    ]
    return len(parts), sum(bool(BOOL.search(x)) for x in parts)


def _depth(node: ast.AST) -> int:
    return max(
        (
            _depth(c)
            + isinstance(c, FLOW)
            - (
                isinstance(node, ast.If)
                and isinstance(c, ast.If)
                and node.orelse == [c]
            )
            for c in ast.iter_child_nodes(node)
        ),
        default=0,
    )


def _python(t: str) -> Any:
    try:
        nodes = ast.walk(ast.parse(t))
    except (SyntaxError, ValueError):
        return
    for n in nodes:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            args = _measures(ast.unparse(n.args), ("self", "cls", "*", "/"))
            span = (n.end_lineno or n.lineno) - n.lineno + 1
            yield n.lineno, n.name, span, _depth(n), *args


JS = (".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx")
SPEC = re.compile(
    r"(?:\b(?:import|export|part|require|from)\b|#\[path)[^;\n]*?['\"]([^'\"]+)['\"]"
)


def _edges(path: str, t: str, files: set[str], stems: dict[str, set[str]]) -> set[str]:
    sfx, here, stem = _suffix(path), P(path).parent, P(path).stem
    exts = JS if sfx in JS else (sfx,)
    tail = {".py": "/__init__", ".rs": "/mod"}.get(sfx, "/index" if sfx in JS else "")

    def hits(base: str) -> set[str]:
        return {base, *(base + d + e for e in exts for d in ("", tail))} & files

    out: set[str] = set()
    if sfx != ".py":
        specs = SPEC.findall(t)
        if sfx == ".go":
            specs += [
                s
                for block in re.findall(r"\bimport\s*\((.*?)\)", t, re.S)
                for s in re.findall(r'"([^"]+)"', block)
            ]
        if sfx == ".rs":
            module = "" if stem in ("main", "lib", "mod") else stem
            specs += [f"./{module}/{n}" for n in re.findall(r"\bmod\s+(\w+)\s*;", t)]
        for spec in specs:
            near = ":" not in spec and (spec[0] == "." or P(spec).suffix in exts)
            if near and len(hit := hits(posixpath.normpath(f"{here}/{spec}"))) == 1:
                out |= hit
        return out
    try:
        nodes = ast.walk(ast.parse(t))
    except (SyntaxError, ValueError):
        return out
    for n in nodes:
        if isinstance(n, ast.Import):
            names = [(a.name, 1) for a in n.names]
        elif isinstance(n, ast.ImportFrom):
            up = here.parts[: len(here.parts) - n.level + 1] if n.level else ()
            base = ".".join((*up, *(n.module.split(".") if n.module else ())))
            names = [(base, not n.level)]
            names += [(f"{base}.{a.name}".strip("."), 0) for a in n.names]
        else:
            continue
        for name, loose in names:
            if (
                not getattr(n, "level", 0)
                and name.split(".", 1)[0] in sys.stdlib_module_names
            ):
                continue
            stem = name.rsplit(".", 1)[-1]
            hit = hits(name.replace(".", "/"))
            if not hit and loose:
                hit = hits(f"{here / stem}") or stems.get(stem, set())
            if len(hit) == 1:
                out |= hit
    return out


def _import_cycles(src: dict[str, str]) -> list[list[str]]:
    files = set(src)
    stems: dict[str, set[str]] = {}
    for p in files:
        if p.endswith(".py"):
            stems.setdefault(P(p).stem, set()).add(p)
    graph = {
        frozenset([p]): {frozenset([q]) for q in _edges(p, t, files, stems) if q != p}
        for p, t in src.items()
    }
    while True:
        try:
            TopologicalSorter(graph).prepare()
        except CycleError as error:
            cycle = set(error.args[1])
            head = frozenset().union(*cycle)
            graph[head] = set().union(*(graph.pop(c) for c in cycle))
            graph = {
                k: {head if x in cycle else x for x in v} - {k}
                for k, v in graph.items()
            }
        else:
            return sorted(sorted(k) for k in graph if len(k) > 1)


def _braced(path: str, t: str) -> Any:
    for m in DECL.finditer(t):
        n = m[m.lastindex or 0]
        if n in KEYWORDS:
            continue
        params, at = "", m.end()
        if m.lastindex != 3:
            d = 1
            while at < len(t) and d:
                d += (t[at] == "(") - (t[at] == ")")
                at += 1
            params = t[m.end() : at - 1]
            if not (opened := OPEN.match(t, at)):
                continue
            at = opened.end() - 1
        d = peak = 0
        end = len(t)
        for brace in BRACE.finditer(t, at):
            d += 1 if brace[0] == "{" else -1
            peak = max(peak, d)
            if not d:
                end = brace.end()
                break
        b = n in ("body", "build") or (
            _suffix(path) in (".jsx", ".tsx") and JSX.search(t, at, end)
        )
        yield (
            t.count("\n", 0, m.start()) + 1,
            n,
            t.count("\n", m.start(), end) + 1,
            None if b else peak - 1,
            *_measures(params),
        )


def facts(root: Path, paths: list[str]) -> dict[str, Any]:
    src = {
        path: t
        for path in paths
        if _suffix(path) in SOURCE_SUFFIXES
        and not _doc(path)
        and (t := _text(root, path)) is not None
    }
    tests = {path for path in src if _is_test(path)}
    count = {p: len(t.splitlines()) for p, t in src.items()}
    sizes = {"tests": [], "production": []}
    for p, n in count.items():
        test = p in tests
        if n <= (TEST_LINES if test else PROD_LINES):
            continue
        row = {"path": p, "lines": n}
        if not test:
            row.update(
                band=f"{PROD_LINES}-{BAND_LINES}"
                if n <= BAND_LINES
                else f">{BAND_LINES}",
                types=len(TYPE.findall(src[p])),
                members=len(MEMBER.findall(src[p])),
            )
        sizes["tests" if test else "production"].append(row)
    smells = [
        {"path": p, "token": m[1]}
        for p in src
        if (m := SMELL.search(P(p).name.split(".")[0]))
    ]
    rows = [
        {
            "path": p,
            "line": line,
            "name": name,
            "lines": length,
            "max_nesting": nest,
            "param_count": count,
            "bool_flags": flags,
            "declarative_builder": nest is None,
        }
        for p, t in src.items()
        for line, name, length, nest, count, flags in (
            _python(t) if _suffix(p) == ".py" else _braced(p, t)
        )
        if length > FUNC_LINES or (nest or 0) > NESTING or count > PARAMS or flags
    ]
    rows.sort(
        key=lambda r: (
            -r["lines"],
            -(r["max_nesting"] or 0),
            *(-r[k] for k in ("param_count", "bool_flags")),
            *(r[k] for k in ("path", "line", "name")),
        )
    )
    imports = [
        dict(path=p, line=t.count("\n", 0, m.start()) + 1, **{"import": m[1]})
        for p, t in src.items()
        if LAYERS & {x.lower() for x in P(p).parts[:-1]}
        for m in UI_IMPORT.finditer(t)
    ]
    directives = [
        dict(path=p, **counts)
        for p, t in src.items()
        if any(
            (
                counts := {
                    "if": t.count("#if "),
                    "cfg": t.count("#[cfg("),
                    "go_build": t.count("//go:build"),
                }
            ).values()
        )
    ]
    scripts = [x for x in paths if "scripts" in P(x).parts[:-1]]
    raw = {
        p: src.get(p) or _text(root, p) or "" for p in paths if scripts and not _doc(p)
    }
    words = [set(re.findall(r"[\w-]+", src[p])) for p in tests]
    mentions = {
        p: {
            "by_stem": sum(P(p).name.split(".")[0] in seen for seen in words),
            "by_type": sum(bool(d & seen) for seen in words),
        }
        for p in src
        if p not in tests
        for d in [set(TYPE.findall(src[p]))]
    }
    return {
        "layout": layout_census.census(paths),
        "import_cycles": _import_cycles(src),
        "file_sizes": sizes,
        "naming_smells": smells,
        "readability_outliers": rows[:OUTLIER_CAP],
        "readability_outliers_total": len(rows),
        "layer_imports": imports,
        "conditional_and_scripts": {
            "directives": directives,
            "scripts": [
                {
                    "path": s,
                    "inbound": sum(p != s and P(s).name in t for p, t in raw.items()),
                }
                for s in scripts
            ],
        },
        "module_test_map": {
            "mentions": mentions,
            "zero_test_mentions": [
                p for p, r in mentions.items() if not r["by_stem"] + r["by_type"]
            ],
        },
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    root = parser.parse_args(argv).root
    done = subprocess.run(
        ["git", "-C", str(root), "ls-files", "-z"], capture_output=True
    )
    if done.returncode:
        print(f"review_facts: {root} is not a Git work tree", file=sys.stderr)
        return 2
    names = done.stdout.decode("utf-8", "surrogateescape").split("\0")
    print(
        json.dumps(
            facts(root, sorted({*names} - {""})),
            sort_keys=True,
            separators=(",", ":"),
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
