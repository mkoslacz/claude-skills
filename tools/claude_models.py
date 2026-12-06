"""Claude family resolution from retained, time-bounded host observations.

Evidence travels inside the existing launch input and tier resolution, not a
catalogue maintained by the toolkit. Cache expiry belongs to Claude Code;
fallback probe observations have a one-hour admission lifetime. Historical
receipt checks use the declaration time, never today's catalogue.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

SCHEMA = "claude-model-evidence-v1"
PROBE_LIFETIME_MS = 3_600_000
LAUNCH_MARGIN_SECONDS = 600
REFRESH_COMMAND = "python3 <resolved-toolkit>/tools/claude_models.py refresh"
RECORD_PROBES_COMMAND = "python3 <resolved-toolkit>/tools/claude_models.py record-probes --workflow-dir <dir>"


class ModelRefusal(ValueError):
    """A named refusal at the Claude launch boundary."""


def canonical(model: object) -> str:
    from tools.launch_preconditions import claude_model

    if not isinstance(model, str) or claude_model(model) is None:
        raise ModelRefusal(
            f"CLAUDE_MODEL_ALIAS_REFUSED: resolved model must be a canonical ID, got {model!r}"
        )
    return model


def _digest(payload: object) -> str:
    return hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _number(value: object) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ModelRefusal(
            "CLAUDE_MODEL_EVIDENCE_INVALID: timestamp must be epoch milliseconds"
        )
    return float(value)


def _cache_models(
    payload: Mapping[str, Any], at: float
) -> dict[str, tuple[str | None, ...]]:
    if payload.get("version") != 2:
        raise ModelRefusal("CLAUDE_MODEL_EVIDENCE_INVALID: unsupported cache version")
    fetched, stale = _number(payload.get("fetchedAt")), _number(payload.get("staleAt"))
    if not fetched <= at < stale:
        raise ModelRefusal("CLAUDE_CATALOGUE_STALE: cache is not fresh at dispatch")
    try:
        entries = payload["catalog"]["config"]["models"]
        if not isinstance(entries, list) or not entries:
            raise ValueError("empty models")
        result: dict[str, tuple[str | None, ...]] = {}
        for entry in entries:
            model = canonical(entry["id"])
            thinking = entry["thinking"]
            if thinking["type"] == "none":
                efforts: tuple[str | None, ...] = (None,)
            elif thinking["type"] == "effort":
                efforts = tuple(option["id"] for option in thinking["effort_options"])
                if not efforts or any(not isinstance(e, str) or not e for e in efforts):
                    raise ValueError("missing effort options")
            else:
                raise ValueError("unknown thinking type")
            if model in result:
                raise ValueError("duplicate model")
            result[model] = efforts
        return result
    except (KeyError, TypeError, ValueError) as error:
        raise ModelRefusal(f"CLAUDE_MODEL_EVIDENCE_INVALID: {error}") from error


def _probe_models(payload: object, at: float) -> dict[str, tuple[str | None, ...]]:
    if not isinstance(payload, list) or not payload:
        raise ModelRefusal("CLAUDE_MODEL_EVIDENCE_INVALID: probe lines are missing")
    result: dict[str, tuple[str | None, ...]] = {}
    seen: set[tuple[str, str | None]] = set()
    for probe in payload:
        if not isinstance(probe, Mapping):
            raise ModelRefusal("CLAUDE_MODEL_EVIDENCE_INVALID: probe must be an object")
        model = canonical(probe.get("model"))
        observed = _number(probe.get("observed_at"))
        if not observed <= at < observed + PROBE_LIFETIME_MS:
            raise ModelRefusal("CLAUDE_PROBE_STALE: probe is not fresh at dispatch")
        effort, accepted, output = (
            probe.get("effort"),
            probe.get("accepted"),
            probe.get("output"),
        )
        if (
            "effort" not in probe
            or (effort is not None and (not isinstance(effort, str) or not effort))
            or not isinstance(accepted, bool)
            or not isinstance(output, str)
            or not output.strip()
            or "\n" in output
            or "\r" in output
        ):
            raise ModelRefusal(
                "CLAUDE_MODEL_EVIDENCE_INVALID: probe needs explicit effort, result and one output line"
            )
        if (model, effort) in seen:
            raise ModelRefusal("CLAUDE_MODEL_EVIDENCE_INVALID: duplicate probe pair")
        seen.add((model, effort))
        result.setdefault(model, ())
        if accepted:
            if "recorded_effort" not in probe or probe["recorded_effort"] != effort:
                raise ModelRefusal(
                    "CLAUDE_PROBE_EFFORT_MISMATCH: requested and recorded efforts differ"
                )
            if effort is None and probe.get("no_effort") is not True:
                raise ModelRefusal(
                    "CLAUDE_PROBE_EFFORT_UNPROVEN: omission does not prove a no-effort interface"
                )
            if canonical(probe.get("recorded_model")) != model:
                raise ModelRefusal(
                    "CLAUDE_PROBE_MODEL_MISMATCH: requested and recorded IDs differ"
                )
            result[model] += (effort,)
    return result


def models(
    evidence: object, *, at: float | None = None
) -> dict[str, tuple[str | None, ...]]:
    """Validate retained evidence, at dispatch time or its historical resolution time."""
    if not isinstance(evidence, Mapping) or evidence.get("schema") != SCHEMA:
        raise ModelRefusal(
            "CLAUDE_MODEL_EVIDENCE_REQUIRED: enumerate models and efforts before launch"
        )
    payload = evidence.get("payload")
    if evidence.get("sha256") != _digest(payload):
        raise ModelRefusal("CLAUDE_MODEL_EVIDENCE_CHANGED: payload digest differs")
    resolved = _number(evidence.get("resolved_at"))
    when = resolved if at is None else at
    if resolved > when:
        raise ModelRefusal("CLAUDE_MODEL_EVIDENCE_INVALID: resolution is in the future")
    if evidence.get("kind") == "cache" and isinstance(payload, Mapping):
        return _cache_models(payload, when)
    if evidence.get("kind") == "probes":
        if not isinstance(payload, Mapping) or not isinstance(
            payload.get("candidates"), list
        ):
            raise ModelRefusal(
                "CLAUDE_MODEL_EVIDENCE_INVALID: candidate IDs are missing"
            )
        result: dict[str, tuple[str | None, ...]] = {
            canonical(model): () for model in payload["candidates"]
        }
        result.update(_probe_models(payload.get("probes"), when))
        return result
    raise ModelRefusal("CLAUDE_MODEL_EVIDENCE_INVALID: unknown source")


def capture(
    catalogue: Path | None = None,
    probes: Path | None = None,
    *,
    now: float | None = None,
) -> dict[str, Any]:
    """Prefer the freshest unexpired cache; otherwise require recorded JSONL probes."""
    when = time.time() * 1000 if now is None else now
    # Claude Code keeps this cache under its own configuration directory, which is
    # what `delegated_routing`, `inner_redispatch` and `terminal_owner` already read.
    config = os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude"
    directory = Path(config) / "cache" / "model-catalog"
    paths = [catalogue] if catalogue is not None else list(directory.glob("*.json"))
    fresh: list[dict[str, Any]] = []
    candidates: set[str] = set()
    for path in paths:
        try:
            payload = json.loads(path.read_text())
            if not isinstance(payload, Mapping):
                raise ValueError("cache must be an object")
            candidates.update(_cache_models(payload, _number(payload.get("fetchedAt"))))
            evidence = {
                "schema": SCHEMA,
                "kind": "cache",
                "source": str(path.resolve()),
                "resolved_at": when,
                "payload": payload,
                "sha256": _digest(payload),
            }
            models(evidence, at=when)
            fresh.append(evidence)
        except (OSError, ValueError, TypeError):
            continue
    if fresh:
        return max(fresh, key=lambda item: item["payload"]["fetchedAt"])
    if probes is None:
        raise ModelRefusal(
            "CLAUDE_MODEL_EVIDENCE_REQUIRED: no fresh cache; run "
            f"`{REFRESH_COMMAND}` or `{RECORD_PROBES_COMMAND}`"
        )
    try:
        lines = [
            json.loads(line) for line in probes.read_text().splitlines() if line.strip()
        ]
        payload = {"candidates": sorted(candidates), "probes": lines}
    except (OSError, ValueError) as error:
        raise ModelRefusal(
            f"CLAUDE_MODEL_EVIDENCE_INVALID: unreadable probes: {error}"
        ) from error
    evidence = {
        "schema": SCHEMA,
        "kind": "probes",
        "source": str(probes.resolve()),
        "resolved_at": when,
        "payload": payload,
        "sha256": _digest(payload),
    }
    models(evidence, at=when)
    return evidence


def expires_at(evidence: Mapping[str, Any]) -> float:
    """Last admission instant carried into a delayed Workflow launch."""
    models(evidence)
    payload = evidence["payload"]
    if evidence["kind"] == "cache":
        return _number(payload["staleAt"])
    return min(
        _number(probe["observed_at"]) + PROBE_LIFETIME_MS for probe in payload["probes"]
    )


def validity(evidence: Mapping[str, Any]) -> tuple[str, int]:
    """Return the RFC 3339 UTC expiry and its whole seconds after resolution."""
    resolved = _number(evidence.get("resolved_at"))
    expires = expires_at(evidence)
    stale_at = datetime.fromtimestamp(expires / 1000, UTC).strftime(
        "%Y-%m-%dT%H:%M:%SZ"
    )
    return stale_at, int((expires - resolved) / 1000)


def require_launch_margin(evidence: Mapping[str, Any]) -> None:
    """Refuse Claude evidence whose recorded validity is too short for a launch."""
    stale_at, seconds_left = validity(evidence)
    if seconds_left < LAUNCH_MARGIN_SECONDS:
        raise ModelRefusal(
            f"CLAUDE_CATALOGUE_EXPIRING: model evidence is stale at {stale_at}, "
            f"{seconds_left} s after resolution, under the {LAUNCH_MARGIN_SECONDS} s "
            f"launch margin; run `{REFRESH_COMMAND}`, then resolve again"
        )


def _rejected(evidence: object) -> tuple[set[str], set[str]]:
    """Identifiers every probe rejected: (catalogue-listed, probe-only).

    Read only after :func:`models` validated the evidence; a cache rejects nothing.
    """
    if not isinstance(evidence, Mapping) or evidence.get("kind") != "probes":
        return set(), set()
    payload = evidence["payload"]
    probes = payload["probes"]
    rejected = {p["model"] for p in probes} - {
        p["model"] for p in probes if p["accepted"]
    }
    listed = rejected & set(payload["candidates"])
    return listed, rejected - listed


def newest(model: str, evidence: object, *, at: float | None = None) -> str:
    from tools.launch_preconditions import claude_model

    canonical(model)
    minimum = claude_model(model)
    assert minimum is not None
    enumerated = models(evidence, at=at)
    # A rejected probe of an identifier no catalogue lists proves no release.
    _, probe_only = _rejected(evidence)
    candidates = [
        (parsed.version, parsed.snapshot or "", candidate)
        for candidate in enumerated
        if candidate not in probe_only
        and (parsed := claude_model(candidate)) is not None
        and parsed.family == minimum.family
    ]
    if not candidates:
        raise ModelRefusal(
            f"CLAUDE_MODEL_UNAVAILABLE: no enumerated {minimum.family} model"
        )
    version, _, selected = max(candidates)
    if version < minimum.version:
        raise ModelRefusal(f"CLAUDE_MODEL_UNAVAILABLE: catalogue is older than {model}")
    return selected


def require_pair(
    model: str, effort: str | None, evidence: object, *, at: float | None = None
) -> None:
    canonical(model)
    selected = newest(model, evidence, at=at)
    if selected != model:
        named = (
            f"catalogue-listed {selected}, which its probe rejected"
            if selected in _rejected(evidence)[0]
            else f"enumerated {selected}"
        )
        raise ModelRefusal(f"CLAUDE_MODEL_NOT_NEWEST: {model} is older than {named}")
    if effort not in models(evidence, at=at)[model]:
        raise ModelRefusal(
            f"CLAUDE_EFFORT_NOT_ENUMERATED: {model} does not admit {effort!r}"
        )


def resolve(model: str, effort: str | None, evidence: object) -> tuple[str, str | None]:
    selected = newest(model, evidence)
    require_pair(selected, effort, evidence)
    return selected, effort


def _transcript_rows(path: Path) -> list[dict[str, Any]]:
    try:
        rows = [
            json.loads(line)
            for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise ModelRefusal(
            f"CLAUDE_PROBE_TRANSCRIPT_INVALID: cannot read {path}: {error}"
        ) from error
    if not rows or any(not isinstance(row, dict) for row in rows):
        raise ModelRefusal(
            f"CLAUDE_PROBE_TRANSCRIPT_INVALID: {path} has no native records"
        )
    return rows


def _transcript_probe(path: Path) -> dict[str, Any]:
    from tools.launch_preconditions import claude_model

    rows = _transcript_rows(path)
    # A row the harness writes itself (model `<synthetic>`, as a spend-limit
    # notice is) observes no model, so only a canonical model's own row counts.
    returned = [
        row
        for row in rows
        if row.get("type") == "assistant"
        and isinstance(row.get("message"), Mapping)
        and row["message"].get("stop_reason") != "tool_use"
        and isinstance(row["message"].get("content"), list)
        and any(
            isinstance(block, Mapping) and block.get("type") == "text"
            for block in row["message"]["content"]
        )
        and isinstance(row["message"].get("model"), str)
        and claude_model(row["message"]["model"]) is not None
    ]
    if not returned:
        raise ModelRefusal(
            f"CLAUDE_PROBE_TRANSCRIPT_INVALID: {path} has no returned assistant "
            "record of a canonical model"
        )
    record = returned[-1]
    message = record["message"]
    model = canonical(message.get("model"))
    # The row must name its effort: an absent one measures nothing, and only a
    # measured no_effort, which no transcript row carries, admits a null one.
    effort = record.get("effort")
    if not isinstance(effort, str) or not effort:
        raise ModelRefusal(f"CLAUDE_PROBE_TRANSCRIPT_INVALID: {path} records no effort")
    timestamp = record.get("timestamp")
    if not isinstance(timestamp, str) or not timestamp:
        raise ModelRefusal(
            f"CLAUDE_PROBE_TRANSCRIPT_INVALID: {path} has no assistant timestamp"
        )
    try:
        observed = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
        if observed.tzinfo is None:
            raise ValueError("timezone is absent")
        observed_at = observed.timestamp() * 1000
    except ValueError as error:
        raise ModelRefusal(
            f"CLAUDE_PROBE_TRANSCRIPT_INVALID: {path} has an unreadable assistant timestamp"
        ) from error
    return {
        "model": model,
        "effort": effort,
        "observed_at": observed_at,
        "accepted": True,
        "output": f"native transcript observed {model} effort={effort}",
        "recorded_model": model,
        "recorded_effort": effort,
    }


def record_probes(
    *,
    transcripts: Sequence[Path] = (),
    workflow_dir: Path | None = None,
    skipped: list[str] | None = None,
) -> list[dict[str, Any]]:
    """Build probe JSONL rows only from native assistant transcript fields.

    A transcript named in *transcripts* must yield a probe. One found under
    *workflow_dir* that records no native observation — an agent that never
    returned, or one with no canonical model's row — is left out and its
    refusal appended to *skipped*; the directory refuses only when none does.
    """

    named = list(transcripts)
    found = (
        sorted(workflow_dir.rglob("agent-*.jsonl"), key=str)
        if workflow_dir is not None
        else []
    )
    if not named and not found:
        raise ModelRefusal(
            "CLAUDE_PROBE_TRANSCRIPT_REQUIRED: no transcript paths supplied"
        )
    unusable: list[str] = []
    unique: dict[tuple[str, str | None], dict[str, Any]] = {}
    for path in [*named, *found]:
        try:
            probe = _transcript_probe(path)
        except ModelRefusal as error:
            if path in named:
                raise
            unusable.append(str(error))
            continue
        key = (probe["model"], probe["effort"])
        if key not in unique or probe["observed_at"] > unique[key]["observed_at"]:
            unique[key] = probe
    if skipped is not None:
        skipped.extend(unusable)
    if not unique:
        raise ModelRefusal(
            f"CLAUDE_PROBE_TRANSCRIPT_REQUIRED: no transcript under {workflow_dir} "
            "records a native observation: " + "; ".join(unusable)
        )
    return [
        unique[key] for key in sorted(unique, key=lambda pair: (pair[0], pair[1] or ""))
    ]


def refresh(*, timeout: float = 45.0, force: bool = False) -> dict[str, Any]:
    """Refresh Claude's host catalogue using one bounded, headless canonical call.

    When an unexpired host cache already holds at least ``LAUNCH_MARGIN_SECONDS``
    of validity and ``force`` is false, return it immediately without spawning a
    headless Claude CLI session. The headless call runs on the advisory table's
    economy arm, so no model identifier is written here to age apart from the
    table.
    """

    from tools.wave_driver import TOOLKIT_ROOT, WaveDriverError, resolve_launch_pair

    binary = shutil.which("claude")
    if binary is None:
        raise ModelRefusal(
            "CLAUDE_MODEL_REFRESH_BINARY_MISSING: claude is not available on PATH; cache unchanged"
        )
    try:
        model, _effort = resolve_launch_pair("economy", "default", toolkit=TOOLKIT_ROOT)
    except WaveDriverError as error:
        raise ModelRefusal(f"CLAUDE_MODEL_REFRESH_FAILED: {error}") from error
    try:
        current = capture()
    except ModelRefusal:
        current = None
    if current is not None:
        seconds_left = validity(current)[1]
        if not force and seconds_left >= LAUNCH_MARGIN_SECONDS:
            return current
        if seconds_left < LAUNCH_MARGIN_SECONDS:
            seconds_to_expiry = max(0.0, expires_at(current) / 1000 - time.time())
            if seconds_to_expiry:
                print(
                    f"CLAUDE_MODEL_REFRESH_WAIT: the cache goes stale at {validity(current)[0]}, "
                    f"inside the {LAUNCH_MARGIN_SECONDS} s launch margin; waiting "
                    f"{seconds_to_expiry:.0f} s for it, then one headless call",
                    file=sys.stderr,
                    flush=True,
                )
                time.sleep(seconds_to_expiry)
    environment = os.environ.copy()
    environment.pop("CLAUDE_CODE_EFFORT_LEVEL", None)
    environment.pop("CLAUDE_EFFORT", None)
    try:
        result = subprocess.run(
            [
                binary,
                "-p",
                "--model",
                model,
                "--max-turns",
                "1",
                "Reply with OK.",
            ],
            capture_output=True,
            text=True,
            timeout=timeout,
            env=environment,
            check=False,
        )
    except subprocess.TimeoutExpired as error:
        raise ModelRefusal(
            f"CLAUDE_MODEL_REFRESH_TIMEOUT: headless Claude exceeded {timeout:g}s"
        ) from error
    except OSError as error:
        raise ModelRefusal(f"CLAUDE_MODEL_REFRESH_FAILED: {error}") from error
    if result.returncode:
        detail = (result.stderr or result.stdout).strip().splitlines()
        raise ModelRefusal(
            "CLAUDE_MODEL_REFRESH_FAILED: claude exited "
            f"{result.returncode}: {detail[-1] if detail else 'no output'}"
        )
    try:
        return capture()
    except ModelRefusal as error:
        raise ModelRefusal(
            "CLAUDE_MODEL_REFRESH_CAPTURE_FAILED: claude exited 0 but no fresh catalogue "
            "appeared under ~/.claude/cache/model-catalog; this is not a timeout, retry later"
        ) from error


def main(argv: list[str] | None = None) -> int:
    arguments = list(sys.argv[1:] if argv is None else argv)
    if arguments[:1] == ["refresh"]:
        parser = argparse.ArgumentParser(
            description="Refresh the native Claude model catalogue."
        )
        parser.add_argument("--timeout", type=float, default=45.0)
        parser.add_argument(
            "--force",
            action="store_true",
            help="spawn a headless refresh even when the host cache is already fresh",
        )
        parsed = parser.parse_args(arguments[1:])
        try:
            result = refresh(timeout=parsed.timeout, force=parsed.force)
            print(json.dumps(result, sort_keys=True))
            return 0
        except ModelRefusal as error:
            print(error, file=sys.stderr)
            return 1
    if arguments[:1] == ["record-probes"]:
        parser = argparse.ArgumentParser(
            description="Derive candidate/effort probes from native Claude transcripts."
        )
        parser.add_argument("--workflow-dir", type=Path)
        parser.add_argument("--transcript", type=Path, action="append", default=[])
        parser.add_argument("--output", type=Path)
        try:
            args = parser.parse_args(arguments[1:])
            skipped: list[str] = []
            probes = record_probes(
                transcripts=args.transcript,
                workflow_dir=args.workflow_dir,
                skipped=skipped,
            )
            for reason in skipped:
                print(f"skipped: {reason}", file=sys.stderr)
            output = "".join(
                json.dumps(probe, sort_keys=True) + "\n" for probe in probes
            )
            if args.output is not None:
                args.output.write_text(output, encoding="utf-8")
            else:
                sys.stdout.write(output)
            return 0
        except ModelRefusal as error:
            print(error, file=sys.stderr)
            return 1
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog=(
            "Print model_evidence for the selected launch call. Probe JSONL: one object per candidate/effort, "
            "with model (canonical ID), effort, observed_at (epoch milliseconds), accepted (boolean), "
            "output (one native result line), recorded_model and recorded_effort on success. "
            "Null effort additionally requires measured no_effort=true. Rejected candidates stay visible."
        ),
    )
    parser.add_argument(
        "--catalogue", type=Path, help="cache JSON; default: freshest host cache"
    )
    parser.add_argument(
        "--probes", type=Path, help="recorded JSONL when no fresh cache exists"
    )
    args = parser.parse_args(arguments)
    try:
        print(json.dumps(capture(args.catalogue, args.probes), sort_keys=True))
    except ModelRefusal as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
