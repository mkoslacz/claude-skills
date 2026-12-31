"""What the run records already say of one implementation report, and its author's part.

`prefilled` writes every value a receipt, a gate record, the guide or the cycle state
holds; what only the author can judge stays `OPEN`. `judged` adds the author's answers
and refuses while one value is still open, so nothing unread ever gets a default.
"""

from __future__ import annotations

import json
import re
import shlex
import subprocess
import sys
from collections.abc import Collection, Mapping, Sequence
from datetime import datetime
from pathlib import Path
from typing import Any

from tools import attempt_identity, delegation_usage, round_close
from tools.lifecycle_paths import canonical_ref, physical_path, read_artifact

OPEN = "<value>"
INITIAL = "`none — initial/full attempt`"
TEST_COUNTS = (
    r"(?m)^Ran (\d+) tests?\b",
    r"\b(\d+) passed\b",
    r"(?m)^\S* ?tests (\d+)$",
)


def _json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _named(value: object) -> str:
    return f"`{value}`"


def _paths(values: Sequence[object]) -> str:
    return ", ".join(map(_named, values)) or "no path"


def _gate_status(
    gates: Mapping[Path, dict[str, Any]],
    numbers: Sequence[int | Collection[int]],
    waves: int,
    *,
    repair: bool,
) -> str:
    """Each wave gate's own exit and output size; `OPEN` where no record holds one."""
    by_wave: dict[int, list[tuple[Path, dict[str, Any]]]] = {}
    for covered, (run, gate) in zip(numbers, gates.items(), strict=True):
        for wave in (covered,) if isinstance(covered, int) else covered:
            by_wave.setdefault(wave, []).append((run, gate))
    found = []
    for wave in range(1, waves + 1):
        runs = by_wave.get(wave, [])
        if not runs:
            found.append(f"wave {wave}: not attempted" if repair else OPEN)
            continue
        available = [gate for _, gate in runs if gate.get("exit", -1) >= 0]
        worst = max(available, key=lambda gate: gate["exit"], default={})
        if (
            not worst
            or worst["bytes"] is None
            or worst["exit"] == 0
            and len(available) < len(runs)
        ):
            status = f"wave {wave}: blocked — gate exit or log unavailable"
        else:
            status = (
                f"wave {wave}: {worst['exit']} (marker present, log {worst['bytes']}B)"
            )
        if (
            len(runs) > 1
            or status.endswith("unavailable")
            or any(gate.get("reason") for _, gate in runs)
        ):
            status += "; " + ", ".join(
                f"`{run}` exit {gate.get('exit', 'unavailable')}{gate.get('reason', '')}"
                for run, gate in runs
            )
        found.append(status)
    return "; ".join(found) or OPEN


def _final_tests(run: Path) -> tuple[str, list[dict[str, Any]]]:
    """The whole-tree gate's reading and every gate record of the final close.

    A count is taken only from a log that states exactly one.
    """
    records, final = [], OPEN
    for path in sorted((run / "close-round").glob("*-gate.record.json")):
        record = _json(path)
        records.append(record)
        log = path.with_name(path.name.replace(".record.json", ".log"))
        text = log.read_text(encoding="utf-8", errors="replace")
        counts = [found for rule in TEST_COUNTS for found in re.findall(rule, text)]
        if "full regression" in record["gates"] and len(counts) == 1:
            final = (
                f"{counts[0]}, `{shlex.join(record['argv'])}` exit {record['exit']}, "
                f"measured at `{record['measured']}`"
            )
    return final, records


def _usage(runs: Sequence[Path]) -> str:
    """Each writer's token use, from its retained transcript or Codex receipt."""
    found = []
    for run in runs:
        for transcript in sorted((run / "records").glob("*.jsonl")):
            usage = delegation_usage.read_agent(transcript)["usage"]
            if any(usage.values()):
                found.append(f"{transcript.stem} {json.dumps(usage, sort_keys=True)}")
        for name, codex in delegation_usage.codex_usage(run).items():
            found.append(f"{name} {json.dumps(codex, sort_keys=True)}")
    return "; ".join(found) or "`unavailable`"


def _repository(root: Path) -> tuple[str, str]:
    """The source-integrity counts and the managed-worktree audit, read now."""

    def lines(*command: str) -> int:
        found = round_close.git(root, "report-kit/integrity", *command)
        return len(found.splitlines())

    integrity = (
        f"read by `report-kit`: `git worktree list` {lines('worktree', 'list') - 1} beyond "
        f"the primary checkout; `git tag -l 'impl-save/*'` {lines('tag', '-l', 'impl-save/*')}; "
        f"`git branch --list 'worktree-wf_*'` {lines('branch', '--list', 'worktree-wf_*')}; "
        f"`git status --porcelain` {lines('status', '--porcelain')} paths. No snapshot from "
        "before the wave exists, so no before/after comparison is claimed"
    )
    script = round_close.TOOLKIT_ROOT / "references" / "scratch_workspace.py"
    command = ["audit", "--repo", str(root), "--assert-clean", "--json"]
    audit = subprocess.run(
        [sys.executable, str(script), *command],
        capture_output=True,
        text=True,
        check=False,
    )
    try:
        found = json.loads(audit.stdout)
        zeros = {key: found[key] for key in ("managed_path_count", "violations")}
    except (ValueError, KeyError):
        return integrity, OPEN
    return integrity, (
        f"`python3 {script} {' '.join(command)}` exit {audit.returncode}: "
        f"`{json.dumps(zeros, sort_keys=True)}`"
    )


def readings(card: str, rows: Sequence[Mapping[str, str]]) -> str:
    """One card's section: each required command and result, byte for byte."""
    own = [row for row in rows if canonical_ref(row["card"]) == canonical_ref(card)]
    parts = [f"### {card.rpartition('#')[2]}"]
    if own:
        parts.append("Readings of `close-round --final` at the result commit.")
    for row in own:
        for label in ("command", "result"):
            ticks = "`" * max(
                3, 1 + max(map(len, re.findall("`+", row[label])), default=0)
            )
            parts.append(f"{label.capitalize()}:\n\n{ticks}text\n{row[label]}\n{ticks}")
    return "\n\n".join(parts)


def class_sweeps(
    root: Path, guide: str, guide_text: str, launches: Sequence[Mapping[str, Any]]
) -> str:
    """The `## Class sweeps` table the staged report gate reads, its two answers open.

    One row per class finding of an attempted card, or nothing when there is none.
    """
    from tools import report_preflight, tier_honouring

    attempted = {
        tier_honouring.normalise_card(card)
        for launch in launches
        for agent in launch.get("agents") or ()
        if isinstance(agent, Mapping)
        for card in attempt_identity.record_value(agent, "cards") or ()
    }
    # A card may cite a report the guide's own Source line leaves out.
    cited = (
        *round_close.source_field(guide_text),
        *(
            ref
            for card in report_preflight._guide_cards(guide_text)
            for ref in card.sources
        ),
    )
    sources = {}
    for path in dict.fromkeys(ref.partition("#")[0] for ref in cited):
        try:
            sources[path] = read_artifact(
                root, physical_path(root, path), encoding="utf-8"
            )
        except (OSError, ValueError):
            continue
    rows = [
        f"| `{guide}#{card.identifier}` | `{ref}` | `{found.sweep}` | {OPEN} | {OPEN} |"
        for card, ref, found in report_preflight._source_class_rows(guide_text, sources)
        if tier_honouring.normalise_card(card.identifier) in attempted
    ]
    header = (
        "| Card | Finding | Sweep | Value at result | New instances |",
        "|---|---|---|---|---|",
    )
    return "\n".join((*header, *rows)) if rows else ""


def prefilled(
    template: dict[str, Any],
    *,
    root: Path,
    guide: str,
    guide_text: str,
    launches_by_run: Mapping[Path, dict[str, Any]],
    receipts: Sequence[Mapping[str, Any]],
    verification_heads: Sequence[str],
    captured_gates: Mapping[Path, dict[str, Any]],
    probe_owed: bool,
    report_path: str,
) -> dict[str, Any]:
    """*template* with every value the records of *runs* hold."""
    runs, launches = list(launches_by_run), list(launches_by_run.values())
    numbers = [attempt_identity.record_value(launch, "wave") for launch in launches]
    writers = [row for row in receipts if attempt_identity.record_value(row, "cards")]
    owners = [row["owner"] for row in receipts if row not in writers]
    tiers = [
        agent
        for run in runs
        if (run / "tier-resolution.json").is_file()
        for agent in _json(run / "tier-resolution.json")["agents"]
    ]
    final, gates = _final_tests(runs[-1])
    modes = {
        run: gate["argv"][gate["argv"].index("--workspace-mode") + 1]
        for run, gate in captured_gates.items()
        if "--workspace-mode" in gate.get("argv", ())
    }
    head = round_close.git(root, "report-kit/head", "rev-parse", "HEAD").strip()
    integrity, audit = _repository(root)
    briefs = [
        path for run in runs for path in (run / "briefs").glob("*") if path.is_file()
    ]
    baselines = re.findall(r"(?m)^\*\*Test baseline:\*\* (.+)$", guide_text)
    fields = template["sections"]["Summary"]["fields"]
    known = {
        "Source report": ", ".join(
            dict.fromkeys(
                _named(ref.partition("#")[0])
                for ref in round_close.source_field(guide_text)
            )
        ),
        "Worker terminal receipts": "; ".join(
            _named(json.dumps(row, sort_keys=True, separators=(",", ":")))
            for row in writers
        ),
        "Integration writer": (
            f"{_paths(owners)}, captured by `close-round`; the next launch captures this "
            f"report's own commit from base `{head}`"
        ),
        "Ownership result": "validated by `round_evidence.py collect`: "
        + "; ".join(
            f"`{row['owner']}` changed {_paths(row['actual_changed_paths'])}, "
            f"workspace {row['workspace_closeout']}"
            for row in writers
        ),
        "Installation": "not applicable"
        if all(launch.get("install_command") == "none" for launch in launches)
        else OPEN,
        "Result commit": _named(head),
        "Toolkit version": (round_close.TOOLKIT_ROOT / "version.txt")
        .read_text(encoding="utf-8")
        .strip(),
        "Runtime and workspace mode": "; ".join(
            f"wave {wave}: `wave_driver.py prepare`, launch script "
            f"`{Path(launch['launch_script']).name}`, workspace mode {modes[run]}, "
            "integrated by `close-round`"
            for wave, run, launch in zip(numbers, runs, launches, strict=True)
        )
        if all(launch.get("launch_script") for launch in launches)
        and len(modes) == len(runs)
        else OPEN,
        "Reasoning tier applied": "; ".join(
            f"{agent['agent']}: {agent['assigned_tier']}/{agent['start_profile']}, "
            f"requested `{agent['requested_model']}` at {agent['requested_effort']}, "
            f"launched `{agent['declared_model']}` at {agent['declared_effort']}"
            for agent in tiers
        )
        or OPEN,
        "Agent bases": "; ".join(
            f"`{row['owner']}` started at `{row['expected_base']}`, the base its wave gave"
            for row in writers
        ),
        "Routing receipt": "; ".join(
            f"{agent['agent']}: implementation, {agent['assigned_tier']}/"
            f"{agent['start_profile']}, `{agent['declared_model']}` at "
            f"{agent['declared_effort']} on {agent.get('runtime') or 'claude-code'}, decision "
            f"{(agent.get('executor_choice') or {}).get('reference') or 'none'}"
            for agent in tiers
        )
        + f"; execution owners {_paths([row['owner'] for row in writers])}; verdict owner: "
        "the independent verifier; records `launch-input.json` and `tier-resolution.json`"
        if tiers
        else OPEN,
        "Cost vector": f"tokens: {_usage(runs)}; money: `unavailable`; coordination: "
        f"{len(writers)} writer launches and handoffs, 1 report author",
        "Baseline tests": "; ".join(dict.fromkeys(baselines)) or OPEN,
        "Final tests": final,
        "Managed-probe capacity evidence": OPEN if probe_owed else "not applicable",
        "Managed-probe owner closeout": OPEN if probe_owed else "not applicable",
        "Source-integrity evidence": integrity,
        "Final post-join global audit": audit,
    }
    second = OPEN
    if round_close._package_field(guide_text, "Goal doc"):
        package = round_close._package_tuple(guide, guide_text)
        state = round_close.cycle_state(root, guide)
        template["delivery_round"] = f"{state.spent + 1} of {state.bound}"
        second = str(state.head.path) if state.head else "none"
        known |= {
            name: value if name.startswith("S") else _named(value)
            for name, value in package.items()
        }
        known["Previous verification-chain head"] = _named(second)
        rounds = state.chain.segments[-1].rounds
        if rounds:
            known["Newest prior implementation evidence"] = _named(
                rounds[-1].reports[-1].path
            )
    if not verification_heads:
        known["Invocation mode"] = "initial/full"
        known["Verification feedback"] = INITIAL
        known["Newest prior implementation evidence"] = INITIAL
    else:
        known["Invocation mode"] = "repair"
        known["Verification feedback"] = (
            _named(verification_heads[0]) if len(verification_heads) == 1 else OPEN
        )
    for label, value in known.items():
        if label in fields:
            fields[label] = value
    # The template has no line for a value only some rounds hold.
    supplements = {launch.get("measurement_repairs") for launch in launches} - {None}
    if len(supplements) == 1:
        fields["Measurement repair supplement"] = _named(*supplements)
    sections = template["sections"]
    if sweeps := class_sweeps(root, guide, guide_text, launches):
        sections["Class sweeps"] = sweeps
    if gates:
        sections["Full-gate runs"] = "\n\n".join(
            f"```json\n{json.dumps(gate, indent=2, sort_keys=True)}\n```"
            for gate in gates
        )
    verify = f"`/impl-verify {guide} {report_path}`"
    sections["Follow-up"] = f"- **Verify next:** in a fresh session run {verify}."
    template["handoff"] |= {
        "Evidence": f"`{head}` and the `Final tests` above",
        "Next": verify,
    }
    template["sources"] = [guide, second]
    started = _json(runs[0] / "tier-resolution.json")["declared_at"] if tiers else None
    seconds = (
        round(
            (
                datetime.fromisoformat(gates[-1]["ended_at"])
                - datetime.fromisoformat(started)
            ).total_seconds()
        )
        if gates and started
        else OPEN
    )
    template["cost"] = {
        "artifact_commit": head,
        "events": [
            *({"id": f"launch:{row['owner']}", "kind": "launch"} for row in writers),
            {"id": f"launch:report-author:{report_path}", "kind": "launch"},
            *({"id": f"handoff:{row['owner']}", "kind": "handoff"} for row in writers),
            *({"id": f"close:{run.name}", "kind": "close"} for run in runs),
        ],
        "local": {
            "context_bytes": {
                "value": len(guide_text.encode("utf-8")),
                "provenance": "bytes of the guide; other context was not measured",
            },
            "prompt_bytes": {
                "value": sum(path.stat().st_size for path in briefs),
                "provenance": "bytes of the writer briefs in the run directories",
            },
            "wall_clock_seconds": {
                "value": seconds,
                "provenance": "first wave's launch declaration to the last gate's end",
            },
        },
    }
    return template


def judged(facts: dict[str, Any], answers: Any) -> dict[str, Any]:
    """*facts* with the author's *answers*.

    An open value, an unknown name and a filled value replaced, not extended, without a
    stated deviation refuse.
    """
    sections, handoff = facts["sections"], facts["handoff"]
    fields = sections["Summary"]["fields"]
    unknown, replaced = [], []
    if not isinstance(answers, Mapping):
        raise round_close.RoundCloseError("report-kit sign: judgment.json is no object")
    for name, answer in answers.items():
        if re.fullmatch(r"IMPL-\d+", name) and isinstance(answer, Mapping):
            cells = [str(answer.get(key) or "") for key in ("outcome", "evidence")]
            cells = [cell if cell.strip() else OPEN for cell in cells]
            row = rf"(?m)^(\| `[^`]+#{name}` \|).*$"
            results = sections["Card results"]
            found = re.search(row, results)
            if found:
                results = results.replace(
                    found[0], f"{found[1]} {' | '.join(cells)} |", 1
                )
            sections["Card results"] = results
            if not found:
                unknown.append(name)
            continue
        owner = next(
            (part for part in (fields, sections, handoff) if name in part), None
        )
        if owner is None or name in ("Summary", "Card results"):
            unknown.append(name)
        else:
            held = owner[name]
            if not open_values(held) and str(held) not in str(answer):
                replaced.append(name)
            owner[name] = answer
    said = []
    if unknown:
        said.append(f"the report has no place for {', '.join(unknown)}")
    if still := open_values(facts):
        said.append(f"nobody answered {', '.join(still)}")
    deviations = str(sections.get("Deviations from plan", "none")).strip(" `*_-–—.")
    if replaced and (not deviations or deviations.lower().startswith("none")):
        said.append(
            f"{', '.join(replaced)} replaces a recorded value; say why under "
            "`Deviations from plan`"
        )
    if said:
        raise round_close.RoundCloseError(f"report-kit sign: {'; '.join(said)}")
    return facts


def open_values(value: Any, where: str = "") -> list[str]:
    """The place of every value in *value* that is open or empty."""
    if isinstance(value, Mapping):
        return [
            place
            for key, item in value.items()
            for place in open_values(item, f"{where} → {key}".strip("→ "))
        ]
    if isinstance(value, list):
        return [place for item in value for place in open_values(item, where)]
    marks = (OPEN, "<outcome>", "<evidence>", "<section body>", "<state>")
    # A card's readings quote what a command printed, whatever it is.
    text = "" if value is None else str(value).strip().split("\n\n### ", 1)[0]
    return [where] if not text or any(mark in text for mark in marks) else []
