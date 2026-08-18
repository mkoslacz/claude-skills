#!/usr/bin/env python3
"""Make `references/runtime-execution.md`'s two launch preconditions executable.

CR-57 (v11): the `## Mandatory HEAD precondition` and the `## Shared working
directory` rule 1 ("Declare disjoint ownership before launch... No path appears in
two lists") were enforced by nothing but prose. This tool checks both, in the same
run an orchestrator makes before dispatching agents:

1. **Disjoint ownership** — no path is claimed by more than one agent's declared
   file list.
2. **The base commit** — every agent's workspace already sits on the expected base
   commit before it starts. The one authorised recovery from the reference this
   tool implements: a clean tree whose HEAD is an ancestor of the expected base
   fast-forwards (`git merge --ff-only`) and proceeds; a divergent or dirty tree
   stops.

Both breach classes are derived from the supplied input, never counted or named
literally, the same shape `tools/skill_payload_budget.py::stale_exemptions` uses:
compute the offending set, report it sorted, and let its size speak for itself.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from collections import defaultdict
from pathlib import Path


def overlapping_paths(ownership: dict[str, list[str]]) -> dict[str, list[str]]:
    """{path: [claiming agents]} for every path more than one agent declares.

    Derived from the supplied ownership dict alone — no agent name and no count
    is hardcoded anywhere in this function, so it has no opinion on how many
    agents a launch actually uses.
    """
    claimants: dict[str, list[str]] = defaultdict(list)
    for agent, paths in ownership.items():
        for path in paths:
            claimants[path].append(agent)
    return {
        path: sorted(agents) for path, agents in claimants.items() if len(agents) > 1
    }


def _git(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True,
        text=True,
        check=False,
    )


def head_sha(root: Path) -> str:
    return _git(root, "rev-parse", "HEAD").stdout.strip()


def is_clean(root: Path) -> bool:
    return _git(root, "status", "--porcelain").stdout.strip() == ""


def is_ancestor(root: Path, candidate: str, target: str) -> bool:
    return _git(root, "merge-base", "--is-ancestor", candidate, target).returncode == 0


def resolve_head(root: Path, expected_base: str) -> tuple[str, str | None]:
    """(final HEAD, a fast-forward note or None) implementing the reference's one
    authorised recovery. Returns the HEAD unresolved and no note when the tree
    already sits on `expected_base`, when it cannot be recovered automatically
    (dirty or divergent), or when the attempted fast-forward itself fails —
    the caller compares the returned HEAD against `expected_base` either way,
    so a failed or skipped recovery still surfaces as a base mismatch.
    """
    actual = head_sha(root)
    if actual == expected_base:
        return actual, None
    if not is_clean(root):
        return actual, None
    if not is_ancestor(root, actual, expected_base):
        return actual, None
    merge = _git(root, "merge", "--ff-only", expected_base)
    if merge.returncode != 0:
        return actual, None
    new_head = head_sha(root)
    return new_head, f"fast-forwarded {actual} -> {new_head}"


def parse_ownership(groups: list[list[str]]) -> dict[str, list[str]]:
    """{agent: [paths...]} from repeated `--owner AGENT PATH [PATH ...]` groups.

    A repeated agent name accumulates rather than overwrites, so two `--owner`
    invocations for the same agent are additive, never a silent last-wins drop.
    """
    ownership: dict[str, list[str]] = defaultdict(list)
    for group in groups:
        if not group:
            continue
        agent, *paths = group
        ownership[agent].extend(paths)
    return dict(ownership)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--expected-base", required=True, help="the commit every agent must start on"
    )
    parser.add_argument(
        "--owner",
        nargs="+",
        action="append",
        default=[],
        metavar=("AGENT", "PATH"),
        help="one agent name followed by every path it owns; repeat per agent",
    )
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args(argv)

    breaches = 0

    ownership = parse_ownership(args.owner)
    overlaps = overlapping_paths(ownership)
    for path in sorted(overlaps):
        print(
            f"ownership overlap: {path!r} is claimed by more than one agent: "
            f"{', '.join(overlaps[path])}",
            file=sys.stderr,
        )
        breaches += 1

    final_head, recovery_note = resolve_head(args.root, args.expected_base)
    if recovery_note:
        print(recovery_note, file=sys.stderr)
    if final_head != args.expected_base:
        print(
            f"base mismatch: expected {args.expected_base}, HEAD is {final_head} "
            "(clean-ancestor fast-forward was not applicable or did not resolve it)",
            file=sys.stderr,
        )
        breaches += 1

    return 1 if breaches else 0


if __name__ == "__main__":
    raise SystemExit(main())
