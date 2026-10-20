"""Verifier's measurement of IV-01 under answer A without the merged hotfix's bytes.

Run from the repository root: python3 -B <this file> <guide base> <merged hotfix release>
Prints the pair per package profile, the commits outside the merged hotfix lineage
that touch tools/terminal_owner.py since the guide base, and whether `_resolved_pair`'s
source is byte-identical to the guide base.
"""

import ast
import json
import pathlib
import subprocess
import sys
import tempfile
from types import SimpleNamespace as N

sys.path.insert(0, ".")
from tests.test_launch_preconditions import model_catalogue_fixture as k  # noqa: E402
from tools import terminal_owner as t  # noqa: E402

base, hotfix = sys.argv[1], sys.argv[2]
path = pathlib.Path(tempfile.mkdtemp()) / "c.json"
path.write_text(json.dumps(k()))
pairs = {
    s: "/".join(
        t._resolved_pair(
            {"execution_runtime": "codex", "catalogue": str(path)},
            N(terminal_package_context=N(start_profile=s)),
        )
    )
    for s in ("default", "promoted")
}
own = subprocess.run(
    [
        "git",
        "log",
        "--format=%h",
        f"{base}..HEAD",
        f"^{hotfix}",
        "--",
        "tools/terminal_owner.py",
    ],
    capture_output=True,
    text=True,
    check=True,
).stdout.split()


def resolved_pair_source(text: str) -> str:
    node = next(
        n
        for n in ast.parse(text).body
        if isinstance(n, ast.FunctionDef) and n.name == "_resolved_pair"
    )
    return ast.get_source_segment(text, node) or ""


before = subprocess.run(
    ["git", "show", f"{base}:tools/terminal_owner.py"],
    capture_output=True,
    text=True,
    check=True,
).stdout
now = pathlib.Path("tools/terminal_owner.py").read_text(encoding="utf-8")
print(
    f"{pairs}; commits outside the merged hotfix touching terminal_owner.py: {own}; "
    f"_resolved_pair byte-identical: {resolved_pair_source(before) == resolved_pair_source(now)}"
)
