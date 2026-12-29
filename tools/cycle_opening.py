"""Complete and commit a new cycle's package from its first guide and a Goal draft.

The planning owner judges: the guide's cards, the Goal sentence, its business criteria
and the scope. Everything else in the Goal doc, the cycle plan, the package facts and the
ledger is read from the guide and the repository, and rendered into the two templates
the skills publish. A value nobody wrote refuses the package; none has a default.
"""

from __future__ import annotations

import hashlib
import json
import re
import shlex
import tempfile
from collections.abc import Mapping, Sequence
from datetime import datetime
from pathlib import Path
from typing import Any

from tools import (
    inner_redispatch,
    report_preflight,
    round_close,
    round_evidence,
    second_model,
)
from tools import tier_honouring as tier
from tools.lifecycle_paths import blob_at, canonical_ref, committed_physical_path
from tools.refusal_route import next_step, untail

TOOLKIT_ROOT = Path(__file__).resolve().parents[1]
GOAL_TEMPLATE = TOOLKIT_ROOT / "references" / "goal-loop.md"
PLAN_TEMPLATE = TOOLKIT_ROOT / "review-cycle" / "SKILL.md"
#: `/goal`'s own ceiling (`references/goal-loop.md` → binding constraints).
CONDITION_LIMIT = 4000
JUDGED_SECTIONS = ("Goal", "Business acceptance criteria", "Scope")
#: A value the template leaves open; a generic part of a command reads `<so>`.
OPEN_VALUE = re.compile(r"\{[^{}\n]+\}")
FENCE = r"(?ms)^```{kind}\n({start}.*?)^```$"


def refuse(detail: str) -> round_close.RoundCloseError:
    return round_close.RoundCloseError(
        f"open-cycle: {detail}; {next_step(round_close.NEXT_OPEN_CYCLE)}"
    )


def template(path: Path, kind: str, start: str) -> str:
    """The one fenced template of *path* that begins with *start*."""
    found = re.findall(
        FENCE.format(kind=kind, start=re.escape(start)),
        path.read_text(encoding="utf-8"),
    )
    if len(found) != 1:
        raise refuse(f"{path} holds {len(found)} templates beginning {start!r}")
    return str(found[0])


def judged(draft: str) -> tuple[str, dict[str, str]]:
    """The Goal draft's name and the three sections only its author can write."""
    title = re.search(r"(?m)^# Goal — (.+)$", draft)
    sections = {
        name: match[1].strip()
        for name in JUDGED_SECTIONS
        if (match := re.search(rf"(?ms)^## {name}\n(.*?)(?=^## |\Z)", draft))
    }
    missing = [name for name in JUDGED_SECTIONS if not sections.get(name)]
    if title is None or missing:
        raise refuse(
            "the Goal draft needs a `# Goal — <name>` title and non-empty sections "
            + ", ".join(f"`## {name}`" for name in JUDGED_SECTIONS)
            + (f"; empty or absent: {', '.join(missing)}" if missing else "")
        )
    return title[1].strip(), sections


def filled(text: str, values: Mapping[str, str]) -> str:
    """*text* with every open value filled in."""

    def value(match: re.Match[str]) -> str:
        if match[0][1:-1] not in values:
            raise refuse(f"no value for the template's {match[0]}")
        return values[match[0][1:-1]]

    return OPEN_VALUE.sub(value, text)


def parked(root: Path) -> str:
    """The unmerged branches and how far each is ahead (`review-cycle/SKILL.md` step 3)."""
    names = round_close.git(
        root,
        "open-cycle/parked",
        *("branch", "--no-merged", "HEAD", "--format=%(refname:short)"),
    ).split()
    return (
        ", ".join(
            f"`{name}` ("
            + round_close.git(
                root, "open-cycle/parked", "rev-list", "--count", f"HEAD..{name}"
            ).strip()
            + ")"
            for name in names
        )
        or "none"
    )


def package_condition(root: Path, plan: str) -> tuple[str, bool]:
    """The Goal condition the committed cycle plan embeds, and whether it is plan-only."""
    committed = committed_physical_path(root, "HEAD", plan)
    text = blob_at(root, "HEAD", committed).decode("utf-8")
    condition = text.split("~~~text\n", 1)[-1].split("\n~~~", 1)[0]
    mode = re.search(r"(?m)^\*\*Execution mode:\*\* (\S+)$", text)
    return condition, mode is not None and mode[1] == "plan-only"


def open_cycle(
    *,
    root: Path,
    guide: str,
    goal_draft: Path,
    pipeline: str,
    round_bound: int,
    goal_loop: bool,
    plan_only: bool,
    trailers: Sequence[str] = (),
) -> dict[str, Any]:
    """Render, check and commit the package of *guide*; name the first wave's launch."""
    root = root.resolve()
    text = round_close._package_text(root, guide)
    package = round_close._package_tuple(guide, text)
    goal_path, plan_path = package["Goal doc"], package["Parent cycle"]
    if canonical_ref(package["First guide"]) != canonical_ref(guide):
        raise refuse(
            f"{guide} is a replan of {package['First guide']}; its cycle is open"
        )
    planned = tier.read_plan(text)
    scope = {"root": root, "guide": guide, "goal": goal_path, "plan": plan_path}
    held = inner_redispatch.cycle_ledgers(root, plan_path)
    if len(held) > 1:
        raise refuse(
            f"{plan_path} has {len(held)} committed ledgers: {', '.join(held)}"
        )
    if held:
        return opened_package(scope, held[0], planned)
    round_close.require_one_version(root, "open-cycle", guide)
    names = [goal_path, plan_path, f":(glob)**/{Path(plan_path).stem}-*"]
    status = ["status", "--porcelain", "--untracked-files=all", "--", *names]
    if left := round_close.git(root, "open-cycle/left", *status):
        raise round_close.RoundCloseError(
            f"open-cycle: a stopped call or somebody else left {left!r}; read these "
            "files, remove them if nobody needs them and run the same command; "
            + next_step(shlex.join(["git", "-C", str(root), *status]))
        )
    name, sections = judged(goal_draft.read_text(encoding="utf-8"))
    guard = report_preflight._guard()
    cards = guard.parse_artifact(root, round_close.artifact_file(root, guide)).cards
    findings = sorted({canonical_ref(ref) for card in cards for ref in card.sources})
    analysis = guard.analyze(root)
    opened = {
        canonical_ref(ref): guard.finding_severity(analysis, ref)
        for _, ref, _ in guard.open_findings(analysis)
    }
    targets = [ref for ref in findings if ref in opened]
    roots = list(
        dict.fromkeys(ref.partition("#")[0] for ref in round_close.source_field(text))
    )
    agents = len(planned)
    head = round_close.git(root, "open-cycle/head", "log", "-1", "--format=%H — %s")
    window = round_close._phase_contract().GLOBAL_STALL_WINDOW
    floor, profile = package["Severity floor"], package["Start profile"]
    common = {
        "version": (TOOLKIT_ROOT / "version.txt").read_text(encoding="utf-8").strip(),
        "generated": datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S %Z"),
        "goal doc": goal_path,
        "first guide": guide,
        "parent cycle": plan_path,
        "floor": floor,
        "start profile": profile,
        "round bound": str(round_bound),
        "pipeline": pipeline,
        "name": name,
        "source reports": ", ".join(f"`{source}`" for source in roots),
        "scope": sections["Scope"],
    }
    goal = filled(
        template(GOAL_TEMPLATE, "markdown", "# Goal — "),
        {
            **common,
            "goal": sections["Goal"],
            "business criteria": sections["Business acceptance criteria"],
        },
    )
    criteria = [row.split("|", 2)[1].strip() for row in round_close._bc_rows(goal)]
    condition = filled(
        template(GOAL_TEMPLATE, "text", "Prowadź "),
        {
            "goal doc": goal_path,
            "criteria": ", ".join(criteria),
            "round bound": str(round_bound),
            "next attempt": str(round_bound + 1),
        },
    ).strip()
    if len(condition) > CONDITION_LIMIT:
        raise refuse(f"the Goal condition is {len(condition)} characters long")
    plan = filled(
        template(PLAN_TEMPLATE, "markdown", "# Cycle plan — "),
        {
            **common,
            "commit": head.strip(),
            "mode": "plan-only" if plan_only else "run",
            "driver": "not started — plan-only"
            if plan_only
            else "Goal activated directly"
            if goal_loop
            else "direct phase driver",
            "goal loop": "yes" if goal_loop else "no",
            "second model": second_model.opening_note(root),
            "sources": " ".join(roots),
            "profile suffix": " --runtime-profile promoted"
            if profile == "promoted"
            else "",
            "parked": parked(root),
            "condition": condition,
            "stall window": str(window),
            "next attempt": str(round_bound + 1),
            "open set": "\n".join(
                f"| `{ref}` | not attempted | {severity} | "
                f"{'yes' if ref in targets else 'no'} |"
                for ref, severity in sorted(opened.items())
            ),
            "agents": str(agents),
            "attempt": str(agents + 2),
            "outcomes": str(len(roots)),
            "total": str((agents + 2) * round_bound + 1 + len(roots)),
            "guide bytes": str(len(text.encode("utf-8"))),
        },
    )
    keys = [f"{guide}#{card.key.rpartition('#')[2]}" for card in cards]
    facts = {
        "pointers": {
            "root_sources": roots,
            "work_source": roots[0],
            "closure_guide": guide,
            "current_guide": guide,
            "severity_floor": floor,
            "round_bound": round_bound,
            "target_open_refs": targets,
            "global_open_set": sorted(opened),
        },
        "terminal_context": {
            "goal_doc": goal_path,
            "goal_sha256": hashlib.sha256(goal.encode("utf-8")).hexdigest(),
            "first_guide": guide,
            "parent_cycle": plan_path,
            "entry_guide": guide,
            "severity_floor": floor,
            "start_profile": profile,
            "business_criterion_ids": criteria,
        },
        "target_cards": keys,
        "target_findings": findings,
        "attempted_cards": keys,
    }
    created: list[str] = []
    try:
        for path, content in ((goal_path, goal), (plan_path, plan)):
            round_close._write_exclusive(root / path, content, step="open-cycle")
            created.append(path)
        with tempfile.TemporaryDirectory() as scratch:
            facts_file, message = (
                Path(scratch) / "facts.json",
                Path(scratch) / "message",
            )
            facts_file.write_text(json.dumps(facts), encoding="utf-8")
            opened_ledger = round_close.ledger_init(
                root=root, facts_file=facts_file, cost_predecessor=None
            )
            created += opened_ledger["staged"]
            round_close.git(root, "open-cycle/stage", "add", "--", guide, *created)
            staged = round_close.git(
                root,
                "open-cycle/staged",
                *("diff", "--cached", "--name-only", "-z", "--", guide, *created),
            ).split("\0")[:-1]
            lines = [f"docs: open the review cycle — {name}"]
            message.write_text(
                "\n".join([*lines, *(["", *trailers] if trailers else [])]) + "\n",
                encoding="utf-8",
            )
            dispatcher = TOOLKIT_ROOT / "tools" / "lifecycle_gate_dispatch.py"
            round_close.run_step(
                "open-cycle/commit",
                [
                    *(round_close._python(), str(dispatcher), "--root", str(root)),
                    *(word for path in staged for word in ("--path", path)),
                    *("--execute", "--then-commit", "--message-file", str(message)),
                    *("--capture-base", head.split(" ", 1)[0]),
                    *("--capture-output", str(Path(scratch) / "capture.json")),
                ],
            )
    except BaseException as error:
        # Only what this call wrote; a commit that stands keeps its files.
        if created and not inner_redispatch.cycle_ledgers(root, plan_path):
            round_close.git(
                root,
                "open-cycle/undo",
                *("rm", "--cached", "--quiet", "--ignore-unmatch", "--", *created),
            )
            for path in created:
                (root / path).unlink()
            if isinstance(error, round_close.RoundCloseError):
                # The step's own route names files this call just took away.
                again = [
                    *("python3", str(TOOLKIT_ROOT / "tools" / "round_close.py")),
                    *("open-cycle", "--root", str(root), "--guide", guide),
                    *("--goal-draft", str(goal_draft), "--pipeline", pipeline),
                    *("--round-bound", str(round_bound)),
                    *("--goal-loop", "yes" if goal_loop else "no"),
                    *(["--plan-only"] if plan_only else []),
                    *(part for value in trailers for part in ("--trailer", value)),
                ]
                raise round_close.RoundCloseError(
                    f"open-cycle: {untail(error)[0]}; {next_step(shlex.join(again))}"
                ) from error
        raise
    return opened_package(scope, opened_ledger["ledger"], planned)


def opened_package(
    scope: Mapping[str, Any], ledger: str, planned: Sequence[Any]
) -> dict[str, Any]:
    """The committed package, its condition and the first wave's launch."""
    root, first = scope["root"], min(agent.wave for agent in planned)
    condition, plan_only = package_condition(root, scope["plan"])
    head = round_close.git(root, "open-cycle/head", "rev-parse", "HEAD").strip()
    boundary = round_evidence.full_gate_boundary(
        root, round_evidence.tree(root, head, round_evidence.FULL_GATE_BOUNDARY)
    )
    tool = str(TOOLKIT_ROOT / "tools" / "wave_driver.py")
    prepare = ["python3", tool, "prepare", scope["guide"], str(first), head]
    return {
        "schema": "round-close-open-cycle-v1",
        "goal": scope["goal"],
        "cycle_plan": scope["plan"],
        "ledger": ledger,
        "condition": condition,
        "opening_note": second_model.opening_note(root),
        "full_gate_boundary": "declared"
        if boundary["declared"]
        else "malformed"
        if boundary["error"] is not None
        else "missing",
        "prepare": None
        if plan_only
        else shlex.join([*prepare, "--root", str(root), "--run-id", f"r1w{first}"]),
    }
