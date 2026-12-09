#!/usr/bin/env python3
"""Print one deterministic JSON facts packet for a code review (stdlib only, no state)."""

from __future__ import annotations

import argparse
import ast
import json
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath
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
    return PurePosixPath(path).suffix.lower()


def _doc(path: str) -> bool:
    return path.startswith("docs/") or _suffix(path) in DOC_SUFFIXES


def _is_test(path: str) -> bool:
    pure = PurePosixPath(path)
    return bool(TEST_DIRS & {x.lower() for x in pure.parts[:-1]}) or bool(
        TEST_NAME.search(pure.name)
    )


def _stem(path: str) -> str:
    return PurePosixPath(path).name.split(".")[0]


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
    best = 0
    for child in ast.iter_child_nodes(node):
        deeper = _depth(child) + isinstance(child, FLOW)
        if (
            isinstance(node, ast.If)
            and isinstance(child, ast.If)
            and node.orelse == [child]
        ):
            deeper -= 1
        best = max(best, deeper)
    return best


def _python(text: str) -> Any:
    try:
        tree = ast.parse(text)
    except (SyntaxError, ValueError):
        return
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            count, flags = _measures(ast.unparse(node.args), ("self", "cls", "*", "/"))
            length = (node.end_lineno or node.lineno) - node.lineno + 1
            yield node.lineno, node.name, length, _depth(node), count, flags, False


def _braced(path: str, text: str) -> Any:
    for found in DECL.finditer(text):
        name = found.group(1) or found.group(2) or found.group(3)
        if name in KEYWORDS:
            continue
        params, at = "", found.end()
        if not found.group(3):
            depth = 1
            while at < len(text) and depth:
                depth += (text[at] == "(") - (text[at] == ")")
                at += 1
            params = text[found.end() : at - 1]
            opened = OPEN.match(text, at)
            if opened is None:
                continue
            at = opened.end() - 1
        depth = peak = 0
        end = len(text)
        for brace in BRACE.finditer(text, at):
            depth += 1 if brace.group() == "{" else -1
            peak = max(peak, depth)
            if not depth:
                end = brace.end()
                break
        count, flags = _measures(params)
        builder = name in ("body", "build") or (
            _suffix(path) in (".jsx", ".tsx") and JSX.search(text, at, end) is not None
        )
        line = text.count("\n", 0, found.start()) + 1
        yield (
            line,
            name,
            text.count("\n", found.start(), end) + 1,
            peak - 1,
            count,
            flags,
            builder,
        )


def facts(root: Path, tracked: list[str]) -> dict[str, Any]:
    texts: dict[str, str] = {}
    for path in tracked:
        source = _suffix(path) in SOURCE_SUFFIXES and not _doc(path)
        if source and (text := _text(root, path)) is not None:
            texts[path] = text
    sizes: dict[str, list[Any]] = {"production": [], "tests": []}
    smells, outliers, imports, directives = [], [], [], []
    tests = {path for path in texts if _is_test(path)}
    for path, text in texts.items():
        lines = len(text.splitlines())
        if path in tests and lines > TEST_FILE_LINE_LIMIT:
            sizes["tests"].append({"path": path, "lines": lines})
        elif path not in tests and lines > PRODUCTION_FILE_LINE_LIMIT:
            band = (
                f"{PRODUCTION_FILE_LINE_LIMIT}-{PRODUCTION_BAND_LINE_LIMIT}"
                if lines <= PRODUCTION_BAND_LINE_LIMIT
                else f">{PRODUCTION_BAND_LINE_LIMIT}"
            )
            types, members = len(TYPE.findall(text)), len(MEMBER.findall(text))
            sizes["production"].append(
                {
                    "path": path,
                    "lines": lines,
                    "band": band,
                    "types": types,
                    "members": members,
                }
            )
        if smell := SMELL.search(_stem(path)):
            smells.append({"path": path, "token": smell.group(1)})
        scan = (
            _python(text) if _suffix(path) in PYTHON_SUFFIXES else _braced(path, text)
        )
        for line, name, length, nest, count, flags, builder in scan:
            nest = None if builder else nest
            if (
                length > FUNCTION_LINE_LIMIT
                or (nest or 0) > NESTING_LIMIT
                or count > PARAMETER_LIMIT
                or flags
            ):
                outliers.append(
                    {
                        "path": path,
                        "line": line,
                        "name": name,
                        "lines": length,
                        "max_nesting": nest,
                        "param_count": count,
                        "bool_flags": flags,
                        "declarative_builder": builder,
                    }
                )
        if LAYERS & {x.lower() for x in PurePosixPath(path).parts[:-1]}:
            for found in UI_IMPORT.finditer(text):
                row = {"path": path, "line": text.count("\n", 0, found.start()) + 1}
                imports.append({**row, "import": found.group(1)})
        counts = {
            "if": text.count("#if "),
            "cfg": text.count("#[cfg("),
            "go_build": text.count("//go:build"),
        }
        if any(counts.values()):
            directives.append({"path": path, **counts})
    scripts = [x for x in tracked if "scripts" in PurePosixPath(x).parts[:-1]]
    inbound = dict.fromkeys(scripts, 0)
    for path in tracked if scripts else ():
        if (
            not _doc(path)
            and (text := texts.get(path) or _text(root, path)) is not None
        ):
            for script in scripts:
                inbound[script] += script != path and PurePosixPath(script).name in text
    words = {path: set(WORD.findall(texts[path])) for path in tests}
    mentions, zero = {}, []
    for path in texts:
        if path not in tests:
            declared = set(TYPE.findall(texts[path]))
            by_stem = sum(_stem(path) in seen for seen in words.values())
            by_type = sum(bool(declared & seen) for seen in words.values())
            mentions[path] = {"by_stem": by_stem, "by_type": by_type}
            if not by_stem + by_type:
                zero.append(path)
    outliers.sort(
        key=lambda row: (
            -row["lines"],
            -(row["max_nesting"] or 0),
            -row["param_count"],
            -row["bool_flags"],
            row["path"],
            row["line"],
            row["name"],
        )
    )
    outliers_total = len(outliers)
    return {
        "layout": layout_census.census(tracked),
        "file_sizes": sizes,
        "naming_smells": smells,
        "readability_outliers": outliers[:READABILITY_OUTLIERS_LIMIT],
        "readability_outliers_total": outliers_total,
        "layer_imports": imports,
        "conditional_and_scripts": {
            "directives": directives,
            "scripts": [{"path": x, "inbound": inbound[x]} for x in scripts],
        },
        "module_test_map": {"mentions": mentions, "zero_test_mentions": zero},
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
            facts(root, sorted({x for x in names if x})),
            sort_keys=True,
            separators=(",", ":"),
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
