#!/usr/bin/env python3
"""Print one JSON facts packet for a code review."""

import argparse
import ast
import json
import posixpath
import re
import subprocess
import sys
from graphlib import CycleError, TopologicalSorter
from pathlib import Path, PurePosixPath
from typing import Any

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools import layout_census, review_perf_facts  # noqa: E402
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
SORT_COLUMNS = ("param_count", "bool_flags")
COLS = ("line", "name", "lines", "max_nesting", *SORT_COLUMNS)
KEYWORDS = {"if", "for", "while", "switch", "catch", "return", "else", "guard"}
TEST_NAME = re.compile(
    r"^verify[_-]|^test(?:_|[A-Z])|(?:[_.-]t|[a-z0-9]T)ests?\.|(?:[_.-]s|[a-z0-9]S)pec\."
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
JAVASCRIPT_SUFFIXES = (".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx")
SPEC = re.compile(
    r"(?:\b(?:import|export|part|require|from)\b|#\[path)[^;\n]*?['\"]([^'\"]+)['\"]"
)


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
    pure_path = PurePosixPath(path)
    return bool(
        TEST_DIRS & {part.lower() for part in pure_path.parts[:-1]}
        or TEST_NAME.search(pure_path.name)
    )


def _measures(params: str, skip: tuple[str, ...] = ()) -> tuple[int, int]:
    parameter_parts = []
    nesting_depth = 0
    current_part = ""
    for character in params:
        if character == "," and not nesting_depth:
            parameter_parts.append(current_part)
            current_part = ""
            continue
        nesting_depth = max(
            0,
            nesting_depth + (character in "([{<") - (character in ")]}>"),
        )
        current_part += character
    filtered_parts = [
        part
        for raw_part in [*parameter_parts, current_part]
        if (part := raw_part.strip())
        and part.split(":")[0].split("=")[0].strip() not in skip
    ]
    return len(filtered_parts), sum(bool(BOOL.search(part)) for part in filtered_parts)


def _depth(node: ast.AST) -> int:
    return max(
        (
            _depth(child)
            + isinstance(child, FLOW)
            - (
                isinstance(node, ast.If)
                and isinstance(child, ast.If)
                and node.orelse == [child]
            )
            for child in ast.iter_child_nodes(node)
        ),
        default=0,
    )


def _nodes(text: str) -> Any:
    try:
        yield from ast.walk(ast.parse(text))
    except (SyntaxError, ValueError):
        return


def _python(text: str) -> Any:
    for node in _nodes(text):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            args = _measures(ast.unparse(node.args), ("self", "cls", "*", "/"))
            span = (node.end_lineno or node.lineno) - node.lineno + 1
            yield node.lineno, node.name, span, _depth(node), *args


def _edges(
    path: str, text: str, files: set[str], stems: dict[str, set[str]]
) -> set[str]:
    suffix = _suffix(path)
    parent = PurePosixPath(path).parent
    stem = PurePosixPath(path).stem
    extensions = JAVASCRIPT_SUFFIXES if suffix in JAVASCRIPT_SUFFIXES else (suffix,)
    tail = {".py": "/__init__", ".rs": "/mod"}.get(
        suffix, "/index" if suffix in JAVASCRIPT_SUFFIXES else ""
    )

    def resolve_candidates(base_path: str) -> set[str]:
        return {
            base_path,
            *(
                base_path + directory + extension
                for extension in extensions
                for directory in ("", tail)
            ),
        } & files

    outgoing: set[str] = set()
    if suffix != ".py":
        import_specs = SPEC.findall(text)
        if suffix == ".go":
            grouped_imports = " ".join(re.findall(r"\bimport\s*\((.*?)\)", text, re.S))
            import_specs += re.findall(r'"([^"]+)"', grouped_imports)
        if suffix == ".rs":
            top = "" if stem in ("main", "lib", "mod") else stem
            import_specs += [
                f"./{top}/{name}" for name in re.findall(r"\bmod\s+(\w+)\s*;", text)
            ]
        for import_spec in import_specs:
            near = ":" not in import_spec and (
                import_spec[0] == "." or PurePosixPath(import_spec).suffix in extensions
            )
            if near:
                matches = resolve_candidates(
                    posixpath.normpath(f"{parent}/{import_spec}")
                )
                if len(matches) == 1:
                    outgoing |= matches
        return outgoing
    for node in _nodes(text):
        if isinstance(node, ast.Import):
            names = [(alias.name, 1) for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            up = (
                parent.parts[: len(parent.parts) - node.level + 1] if node.level else ()
            )
            base = ".".join([*up, node.module or ""]).strip(".")
            names = [(base, not node.level)]
            names += [(f"{base}.{alias.name}".strip("."), 0) for alias in node.names]
        else:
            continue
        for import_name, loose in names:
            if import_name in sys.stdlib_module_names and loose:
                continue
            imported_stem = import_name.split(".")[-1]
            matches = resolve_candidates(import_name.replace(".", "/"))
            if not matches and loose and "." not in import_name:
                matches = resolve_candidates(f"{parent / imported_stem}") or stems.get(
                    imported_stem, set()
                )
            if len(matches) == 1:
                outgoing |= matches
    return outgoing


def _import_cycles(src: dict[str, str]) -> list[list[str]]:
    files = set(src)
    stems: dict[str, set[str]] = {}
    for source_path in files:
        if source_path.endswith(".py"):
            stems.setdefault(PurePosixPath(source_path).stem, set()).add(source_path)
    graph = {
        frozenset([source_path]): {
            frozenset([import_path])
            for import_path in _edges(source_path, text, files, stems)
            if import_path != source_path
        }
        for source_path, text in src.items()
    }
    while True:
        try:
            TopologicalSorter(graph).prepare()
        except CycleError as error:
            cycle_components = set(error.args[1])
            merged_component = frozenset().union(*cycle_components)
            graph[merged_component] = set().union(
                *(graph.pop(component) for component in cycle_components)
            )
            graph = {
                component: {
                    merged_component if dependency in cycle_components else dependency
                    for dependency in dependencies
                }
                - {component}
                for component, dependencies in graph.items()
            }
        else:
            return sorted(
                sorted(component) for component in graph if len(component) > 1
            )


def _braced(path: str, text: str) -> Any:
    for match in DECL.finditer(text):
        name = match[match.lastindex or 0]
        if name in KEYWORDS:
            continue
        params = ""
        position = match.end()
        if match.lastindex != 3:
            depth = 1
            while position < len(text) and depth:
                depth += (text[position] == "(") - (text[position] == ")")
                position += 1
            params = text[match.end() : position - 1]
            if not (opened := OPEN.match(text, position)):
                continue
            position = opened.end() - 1
        depth = peak_depth = 0
        end = len(text)
        for brace in BRACE.finditer(text, position):
            depth += 1 if brace[0] == "{" else -1
            peak_depth = max(peak_depth, depth)
            if not depth:
                end = brace.end()
                break
        declarative_builder = name in ("body", "build") or (
            _suffix(path) in (".jsx", ".tsx") and JSX.search(text, position, end)
        )
        yield (
            text.count("\n", 0, match.start()) + 1,
            name,
            text.count("\n", match.start(), end) + 1,
            None if declarative_builder else peak_depth - 1,
            *_measures(params),
        )


def facts(root: Path, paths: list[str]) -> dict[str, Any]:
    src = {
        relative_path: source_text
        for relative_path in paths
        if _suffix(relative_path) in SOURCE_SUFFIXES
        and not _doc(relative_path)
        and (source_text := _text(root, relative_path)) is not None
    }
    tests = {source_path for source_path in src if _is_test(source_path)}
    sizes: dict[str, list[Any]] = {"tests": [], "production": []}
    for source_path, source_text in src.items():
        line_count, is_test = len(source_text.splitlines()), source_path in tests
        if line_count <= (TEST_LINES if is_test else PROD_LINES):
            continue
        row = {"path": source_path, "lines": line_count}
        if not is_test:
            row.update(
                band=f"{PROD_LINES}-{BAND_LINES}"
                if line_count <= BAND_LINES
                else f">{BAND_LINES}",
                types=len(TYPE.findall(source_text)),
                members=len(MEMBER.findall(source_text)),
            )
        sizes["tests" if is_test else "production"].append(row)
    smells = [
        {"path": source_path, "token": match[1]}
        for source_path in src
        if (match := SMELL.search(PurePosixPath(source_path).name.split(".")[0]))
    ]
    rows = [
        dict(
            zip(COLS, values, strict=True),
            path=source_path,
            declarative_builder=values[3] is None,
        )
        for source_path, source_text in src.items()
        for values in (
            _python(source_text)
            if _suffix(source_path) == ".py"
            else _braced(source_path, source_text)
        )
        if values[2] > FUNC_LINES
        or (values[3] or 0) > NESTING
        or values[4] > PARAMS
        or values[5]
    ]
    rows.sort(
        key=lambda row: (
            -row["lines"],
            -(row["max_nesting"] or 0),
            *(-row[column] for column in SORT_COLUMNS),
            *(row[column] for column in ("path", "line", "name")),
        )
    )
    imports = [
        dict(
            path=source_path,
            line=source_text.count("\n", 0, match.start()) + 1,
            **{"import": match[1]},
        )
        for source_path, source_text in src.items()
        if LAYERS & {part.lower() for part in PurePosixPath(source_path).parts[:-1]}
        for match in UI_IMPORT.finditer(source_text)
    ]
    directives = [
        dict(path=source_path, **directive_counts)
        for source_path, source_text in src.items()
        if any(
            (
                directive_counts := {
                    "if": source_text.count("#if "),
                    "cfg": source_text.count("#[cfg("),
                    "go_build": source_text.count("//go:build"),
                }
            ).values()
        )
    ]
    scripts = [path for path in paths if "scripts" in PurePosixPath(path).parts[:-1]]
    raw = {
        source_path: src.get(source_path) or _text(root, source_path) or ""
        for source_path in paths
        if scripts and not _doc(source_path)
    }
    words = [set(re.findall(r"[\w-]+", src[source_path])) for source_path in tests]
    mentions = {
        source_path: {
            "by_stem": sum(
                PurePosixPath(source_path).name.split(".")[0] in seen for seen in words
            ),
            "by_type": sum(bool(type_names & seen) for seen in words),
        }
        for source_path in src
        if source_path not in tests
        for type_names in [set(TYPE.findall(src[source_path]))]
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
                    "path": script,
                    "inbound": sum(
                        source_path != script
                        and PurePosixPath(script).name in source_text
                        for source_path, source_text in raw.items()
                    ),
                }
                for script in scripts
            ],
        },
        "module_test_map": {
            "mentions": mentions,
            "zero_test_mentions": [
                source_path
                for source_path, mention in mentions.items()
                if not mention["by_stem"] + mention["by_type"]
            ],
        },
        "perf_hotspots": review_perf_facts.perf_hotspots(src),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    root = parser.parse_args(argv).root
    git_result = subprocess.run(
        ["git", "-C", str(root), "ls-files", "-z"], capture_output=True
    )
    if git_result.returncode:
        print(f"review_facts: {root} is not a Git work tree", file=sys.stderr)
        return 2
    names = {*git_result.stdout.decode("utf-8", "surrogateescape").split("\0")} - {""}
    print(json.dumps(facts(root, sorted(names)), sort_keys=True, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
