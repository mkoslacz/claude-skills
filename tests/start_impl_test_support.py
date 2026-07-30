"""Read the phased start-impl contract as one logical instruction bundle."""

from __future__ import annotations

from pathlib import Path


PHASE_PATHS = (
    "references/start-impl-routing.md",
    "references/start-impl-dispatch.md",
    "references/start-impl-execution.md",
    "references/start-impl-finalization.md",
)
TERMINAL_START = "## NEXT STEP FACTS AND CONSTRAINTS\n"


def read_start_impl_bundle(root: Path) -> str:
    """Inline phases for contract tests without inflating the invocation kernel."""

    kernel = root.joinpath("start-impl", "SKILL.md").read_text(encoding="utf-8")
    prefix, marker, terminal = kernel.partition(TERMINAL_START)
    if not marker:
        raise ValueError("start-impl kernel lost its terminal boundary")
    phases = [
        root.joinpath(relative_path).read_text(encoding="utf-8")
        for relative_path in PHASE_PATHS
    ]
    return "\n\n".join(
        [prefix.rstrip(), *[phase.rstrip() for phase in phases], marker + terminal]
    )
