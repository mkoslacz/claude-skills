#!/usr/bin/env python3
"""Print one deterministic JSON facts packet for a code review (stdlib only, no state)."""

from __future__ import annotations

import argparse
import ast
import json
import posixpath
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath as P
from typing import Any

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools import layout_census  # noqa: E402
from tools.review_evidence import PYTHON_SUFFIXES, SOURCE_SUFFIXES  # noqa: E402

# Review limits (OP-03); areas 4, 9 and 16 of the shared review checklist restate them for reviewers.
TEST_FILE_LINE_LIMIT = 800
PRODUCTION_FILE_LINE_LIMIT = 500
PRODUCTION_BAND_LINE_LIMIT = 1000
FUNCTION_LINE_LIMIT = 50
NESTING_LIMIT = 3
PARAMETER_LIMIT = 5
DOC_SUFFIXES = (".md", ".mdx", ".rst", ".txt", ".adoc")
TEST_DIRS = {"test", "tests", "spec", "specs", "__tests__", "e2e"}
LAYERS = {"core", "domain", "service", "model", "services", "models", "domains"}
READABILITY_OUTLIERS_LIMIT = 50
KEYWORDS = {"if", "for", "while", "switch", "catch", "return", "else", "guard"}
FLOW = (ast.If, ast.For, ast.AsyncFor, ast.While, ast.Try, ast.With, ast.AsyncWith)
TEST_NAME = re.compile(
    r"^test(?:_|[A-Z])|[_.-]tests?\.|[a-z0-9]Tests?\.|[_.-]spec\.|[a-z0-9]Spec\."
)
SMELL = re.compile(
    r"(?:(?<![A-Za-z0-9])|(?<=[a-z0-9]))"
    r"(CR\d+|IV\d+|OP\d+|EFF\d+|V\d+|Phase\d+|Round\d+|Sprint\d+|PR\d+|Fix\d+"
    r"|Bug\d+|Ticket\d+|Regression|Misc)(?![a-z])"
)
KINDS = r"(?:class|struct|enum|protocol|interface|trait|actor|object)"
TYPE = re.compile(rf"^[ \t]*(?:\w+[ \t]+){{0,3}}?{KINDS}[ \t]+(\w+)", re.M)
MEMBER = re.compile(r"\b(?:func|fun|def|function|fn)\s+\w")
WORD = re.compile(r"[\w-]+")
UI_IMPORT = re.compile(
    r"^[ \t]*(?:import|from|using|#import|@import|export)\b[^\n]*?(?<![\w.-])"
    r"(SwiftUI|AppKit|UIKit|react|vue|svelte|package:flutter/material"
    r"|package:flutter/widgets|tkinter|PyQt5|PyQt6|PySide6)(?![\w-])",
    re.M,
)
DECL = re.compile(
    r"\b(?:func|fun|function|fn)\s+(\w+)\s*(?:<[^>(]*>)?\("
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


def _stem(path: str) -> str:
    return P(path).name.split(".")[0]


def _split(text: str) -> list[str]:
    parts, depth, current = [], 0, ""
    for char in text:
        if char == "," and not depth:
            parts.append(current)
            current = ""
            continue
        depth = max(0, depth + (char in "([{<") - (char in ")]}>"))
        current += char
    return [x.strip() for x in [*parts, current] if x.strip()]


def _measures(params: str, skip: tuple[str, ...] = ()) -> tuple[int, int]:
    parts = [
        x for x in _split(params) if x.split(":")[0].split("=")[0].strip() not in skip
    ]
    return len(parts), sum(bool(BOOL.search(x)) for x in parts)


def _depth(node: ast.AST) -> int:
    return max(
        [
            0,
            *(
                _depth(c)
                + isinstance(c, FLOW)
                - (
                    isinstance(node, ast.If)
                    and isinstance(c, ast.If)
                    and node.orelse == [c]
                )
                for c in ast.iter_child_nodes(node)
            ),
        ]
    )


def _python(text: str) -> Any:
    try:
        nodes = ast.walk(ast.parse(text))
    except (SyntaxError, ValueError):
        return
    for n in nodes:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            count, flags = _measures(ast.unparse(n.args), ("self", "cls", "*", "/"))
            yield (
                n.lineno,
                n.name,
                (n.end_lineno or n.lineno) - n.lineno + 1,
                _depth(n),
                count,
                flags,
                False,
            )


def _import_edges(
    path: str, text: str, files: set[str], stems: dict[str, set[str]]
) -> set[str]:
    suffix = _suffix(path)
    if suffix == ".py":
        try:
            nodes = ast.walk(ast.parse(text))
        except (SyntaxError, ValueError):
            return set()

        def target(name: str, fallback: bool = False) -> str | None:
            stem = name.rsplit(".", 1)[-1]
            if fallback and name.split(".", 1)[0] in sys.stdlib_module_names:
                return None
            module = name.replace(".", "/")
            parent = P(path).parent
            found = ({f"{module}.py", f"{module}/__init__.py"} & files) or (
                (
                    {str(parent / f"{stem}.py"), str(parent / stem / "__init__.py")}
                    & files
                )
                or stems.get(stem, set())
                if fallback
                else set()
            )
            return next(iter(found)) if len(found) == 1 else None

        edges = set()
        for node in nodes:
            if isinstance(node, ast.Import):
                edges.update(x for a in node.names if (x := target(a.name, True)))
            elif isinstance(node, ast.ImportFrom):
                parent = P(path).parent.parts
                base = (
                    ".".join(
                        (
                            *parent[: len(parent) - node.level + 1],
                            *(node.module.split(".") if node.module else []),
                        )
                    )
                    if node.level
                    else (node.module or "")
                )
                names = ([base] if base else []) + [
                    f"{base}.{a.name}".strip(".") for a in node.names if a.name != "*"
                ]
                edges.update(
                    x
                    for name in names
                    if (x := target(name, not node.level and name == base))
                )
        return edges

    js = (".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx", ".mts", ".cts")
    if suffix in js or suffix in {".swift", ".dart"}:
        specs = re.findall(
            r"\b(?:import|export|part|require)\b[^;\n]*?['\"]([^'\"]+)['\"]", text
        )
        exts, indexes = (js, ("index",)) if suffix in js else ((suffix,), ())
    elif suffix == ".go":
        groups = re.findall(r"\bimport\s+(?:\((.*?)\)|['\"]([^'\"]+)['\"])", text, re.S)
        specs = [
            s
            for block, p in groups
            for s in (re.findall(r"['\"]([^'\"]+)['\"]", block) if block else [p])
        ]
        exts, indexes = (".go",), ()
    elif suffix == ".rs":
        stem = (
            P(path).stem if P(path).name not in {"lib.rs", "main.rs", "mod.rs"} else ""
        )
        mods = re.findall(
            r"(?:#\[\s*path\s*=\s*['\"]([^'\"]+)['\"]\s*\]\s*)?(?:pub(?:\([^)]*\))?\s+)?mod\s+(\w+)\s*;",
            text,
        )
        specs = [p or f"./{stem + '/' if stem else ''}{name}" for p, name in mods]
        exts, indexes = (".rs",), ("mod",)
    else:
        return set()
    edges = set()
    for spec in specs:
        suffix = P(spec).suffix.lower()
        if ":" in spec or not (spec.startswith((".", "/")) or suffix in exts):
            continue
        joined = spec if spec.startswith("/") else f"{P(path).parent}/{spec}"
        base = posixpath.normpath(joined).lstrip("/")
        if base == ".." or base.startswith("../"):
            continue
        candidates = (
            {base}
            if suffix in exts
            else {base + e for e in exts}
            | {f"{base}/{i}{e}" for i in indexes for e in exts}
        )
        if path.endswith(".go") and not suffix:
            candidates |= {
                p for p in files if str(P(p).parent) == base and _suffix(p) in exts
            }
        found = candidates & files
        if len(found) == 1:
            edges.update(found)
    return edges


def _import_cycles(texts: dict[str, str]) -> list[list[str]]:
    files = set(texts)
    py = {p for p in files if _suffix(p) == ".py"}
    stems: dict[str, set[str]] = {}
    for p in py:
        stems.setdefault(P(p).stem, set()).add(p)
    graph = {
        p: _import_edges(p, texts[p], py if p in py else files, stems) for p in files
    }
    seen: set[str] = set()

    def walk(edges: dict[str, set[str]], root: str, out: list[str]) -> None:
        stack = [(root, False)]
        while stack:
            node, done = stack.pop()
            if done:
                out.append(node)
            elif node not in seen:
                seen.add(node)
                stack.append((node, True))
                stack.extend((child, False) for child in edges[node] - seen)

    order: list[str] = []
    for root in sorted(graph):
        if root not in seen:
            walk(graph, root, order)
    reverse = {p: set() for p in files}
    for p, children in graph.items():
        for child in children:
            reverse[child].add(p)
    seen.clear()
    cycles: list[list[str]] = []
    for root in reversed(order):
        if root not in seen:
            component: list[str] = []
            walk(reverse, root, component)
            if len(component) > 1:
                cycles.append(sorted(component))
    return sorted(cycles)


def _braced(path: str, text: str) -> Any:
    for m in DECL.finditer(text):
        n = m.group(1) or m.group(2) or m.group(3)
        if n in KEYWORDS:
            continue
        params, at = "", m.end()
        if not m.group(3):
            d = 1
            while at < len(text) and d:
                d += (text[at] == "(") - (text[at] == ")")
                at += 1
            params = text[m.end() : at - 1]
            opened = OPEN.match(text, at)
            if opened is None:
                continue
            at = opened.end() - 1
        d = peak = 0
        end = len(text)
        for brace in BRACE.finditer(text, at):
            d += 1 if brace.group() == "{" else -1
            peak = max(peak, d)
            if not d:
                end = brace.end()
                break
        c, f = _measures(params)
        b = n in ("body", "build") or (
            _suffix(path) in (".jsx", ".tsx") and JSX.search(text, at, end) is not None
        )
        yield (
            text.count("\n", 0, m.start()) + 1,
            n,
            text.count("\n", m.start(), end) + 1,
            peak - 1,
            c,
            f,
            b,
        )


def facts(root: Path, tracked: list[str]) -> dict[str, Any]:
    texts = {
        path: text
        for path in tracked
        if _suffix(path) in SOURCE_SUFFIXES
        and not _doc(path)
        and (text := _text(root, path)) is not None
    }
    tests = {path for path in texts if _is_test(path)}
    sizes: dict[str, list[Any]] = {
        "tests": [
            dict(path=p, lines=n)
            for p, t in texts.items()
            if p in tests
            for n in (len(t.splitlines()),)
            if n > TEST_FILE_LINE_LIMIT
        ],
        "production": [
            dict(
                path=p,
                lines=n,
                band=f"{PRODUCTION_FILE_LINE_LIMIT}-{PRODUCTION_BAND_LINE_LIMIT}"
                if n <= PRODUCTION_BAND_LINE_LIMIT
                else f">{PRODUCTION_BAND_LINE_LIMIT}",
                types=len(TYPE.findall(t)),
                members=len(MEMBER.findall(t)),
            )
            for p, t in texts.items()
            if p not in tests
            for n in (len(t.splitlines()),)
            if n > PRODUCTION_FILE_LINE_LIMIT
        ],
    }
    smells = [
        dict(path=p, token=m.group(1)) for p in texts if (m := SMELL.search(_stem(p)))
    ]
    outliers: list[dict[str, Any]] = [
        dict(
            path=p,
            line=line,
            name=name,
            lines=length,
            max_nesting=None if builder else nest,
            param_count=count,
            bool_flags=flags,
            declarative_builder=builder,
        )
        for p, text in texts.items()
        for line, name, length, nest, count, flags, builder in (
            _python(text) if _suffix(p) in PYTHON_SUFFIXES else _braced(p, text)
        )
        if length > FUNCTION_LINE_LIMIT
        or ((None if builder else nest) or 0) > NESTING_LIMIT
        or count > PARAMETER_LIMIT
        or flags
    ]
    outliers.sort(
        key=lambda r: (
            -r["lines"],
            -(r["max_nesting"] or 0),
            -r["param_count"],
            -r["bool_flags"],
            r["path"],
            r["line"],
            r["name"],
        )
    )
    imports: list[dict[str, Any]] = [
        dict(path=p, line=text.count("\n", 0, m.start()) + 1, **{"import": m.group(1)})
        for p, text in texts.items()
        if LAYERS & {x.lower() for x in P(p).parts[:-1]}
        for m in UI_IMPORT.finditer(text)
    ]
    directives: list[dict[str, Any]] = [
        dict(path=p, **counts)
        for p, text in texts.items()
        if any(
            (
                counts := {
                    "if": text.count("#if "),
                    "cfg": text.count("#[cfg("),
                    "go_build": text.count("//go:build"),
                }
            ).values()
        )
    ]
    scripts = [x for x in tracked if "scripts" in P(x).parts[:-1]]
    raw = [
        (p, t)
        for p in tracked
        if scripts and not _doc(p) and (t := texts.get(p) or _text(root, p)) is not None
    ]
    words = [set(WORD.findall(texts[p])) for p in tests]
    mentions = {
        p: dict(
            by_stem=sum(_stem(p) in seen for seen in words),
            by_type=sum(bool(set(TYPE.findall(texts[p])) & seen) for seen in words),
        )
        for p in texts
        if p not in tests
    }
    return {
        "layout": layout_census.census(tracked),
        "import_cycles": _import_cycles(texts),
        "file_sizes": sizes,
        "naming_smells": smells,
        "readability_outliers": outliers[:READABILITY_OUTLIERS_LIMIT],
        "readability_outliers_total": len(outliers),
        "layer_imports": imports,
        "conditional_and_scripts": {
            "directives": directives,
            "scripts": [
                dict(path=s, inbound=sum(p != s and P(s).name in t for p, t in raw))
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
        ["git", "-C", str(root), "ls-files", "-z"], capture_output=True, check=False
    )
    if done.returncode:
        print(f"review_facts: {root} is not a Git work tree", file=sys.stderr)
        return 2
    names = done.stdout.decode("utf-8", "surrogateescape").split("\0")
    print(
        json.dumps(
            facts(root, sorted(set(filter(None, names)))),
            sort_keys=True,
            separators=(",", ":"),
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
