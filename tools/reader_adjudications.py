"""Bind a verifier's reader correction to its requirement, without parsing Problem prose."""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Callable
from pathlib import Path
from typing import Any

from tools import lifecycle_paths
from tools.lifecycle_paths import canonical_ref
from tools.refusal_route import next_step, untail
from tools.report_preflight import _field, _guard, _visible
from tools.worker_terminal_record import CommittedReport

HEADING = "## Reader adjudications"
HEADER = ["Finding", "Source", "Card", "Reader scope", "Preserved acceptance"]
PRESERVED = "source requirement; at_target; all other acceptance conjuncts"
SOURCE_ID = re.compile(r"\b(?:OP|CR|LCR|PROD|PR|UX|CONV|LEG|VAULT|EFF)-\d+\b")


class ReaderAdjudicationError(ValueError):
    """The independent report does not establish an exact reader binding."""


def bound_source_reports(lines: list[str], *, root: Path | None) -> list[str]:
    """The reports a verification's reader findings may bind.

    The report's Goal doc names them, with a replan guide's own Source beside the
    Goal's roots; the report's `Source reports` field is then not judged. The field
    is read only for a report without a Goal doc, or a draft without a repository.
    """
    # `none`, with a remark or without, is no Goal.
    goal = re.match(r"`?(docs/[^\s`;,()]+\.md)", _field(lines, "Goal doc") or "")
    if root is None or goal is None:
        declared = _field(lines, "Source reports") or ""
        paths = re.findall(r"docs/[^\s`;,()]+\.md", declared)
        return list(dict.fromkeys(map(canonical_ref, paths)))
    from tools.round_close import RoundCloseError, accepted_source_reports, source_field

    roots = source_field(
        lifecycle_paths.read_artifact(
            root, lifecycle_paths.physical_path(root, goal[1])
        ),
        "Source reports",
    )
    moment = _guard()._section(lines, "## Verification moment")
    try:
        accepted = accepted_source_reports(
            root, (_field(moment, "Impl guide") or "").strip("` ")
        )
    except RoundCloseError:
        accepted = ()  # the readers that own the guide's package refuse it
    return list(
        dict.fromkeys(
            map(canonical_ref, [*roots, *(path for item in accepted for path in item)])
        )
    )


def read_reader_adjudications(
    text: str,
    *,
    artifact_path: str,
    root: Path | None,
    loader: Callable[[str], Any] | None = None,
    allow_legacy: bool = False,
) -> dict[str, dict[str, str]]:
    """Read explicit bindings, or the finite expected-effect binding of immutable reports.

    Legacy callers must establish committed, unchanged report bytes before opting in.
    Observable and the exact ``--op`` selector must independently name the same single
    source, which must resolve uniquely in the declared source reports and guide card.
    Problem/Recommendation prose and a probe filename never infer source identity.
    """
    guard = _guard()
    canonical = canonical_ref
    lines = _visible(text)
    findings = {}
    for line in guard._finding_sections(lines):
        row = guard._cells(line)
        if len(row) == 7 and row[1].lower() == "probe defect":
            if row[0] in findings:
                raise ReaderAdjudicationError("duplicate reader adjudication finding")
            findings[row[0]] = row
    if not findings and HEADING not in lines:
        return {}
    guide = canonical(
        (
            _field(guard._section(lines, "## Verification moment"), "Impl guide") or ""
        ).strip("` ")
    )
    source_paths = bound_source_reports(lines, root=root)
    if not guide or not source_paths:
        raise ReaderAdjudicationError(
            "reader adjudication needs its guide and Source reports"
        )

    def exact(value: str, prefix: str | None = None) -> str:
        refs = guard._extract_refs(value)
        clean = value.strip("` ")
        if len(refs) != 1 or canonical(clean) != refs[0]:
            raise ReaderAdjudicationError(
                "reader adjudication needs an exact artifact ref"
            )
        if prefix and not refs[0].rpartition("#")[2].startswith(prefix):
            raise ReaderAdjudicationError(f"reader adjudication needs a {prefix} ref")
        return str(refs[0])

    result = {}
    explicit = HEADING in lines
    if explicit:
        rows = [guard._cells(line) for line in guard._section(lines, HEADING)]
        rows = [
            row
            for row in rows
            if row and not all(re.fullmatch(r":?-+:?", cell) for cell in row)
        ]
        if lines.count(HEADING) != 1 or not rows or rows[0] != HEADER:
            raise ReaderAdjudicationError(
                "Reader adjudications needs the exact five-column table"
            )
        for row in rows[1:]:
            if len(row) != len(HEADER) or any(not cell for cell in row):
                raise ReaderAdjudicationError("malformed Reader adjudications row")
            finding, source, card = (exact(value) for value in row[:3])
            if finding.rpartition("#")[0] != canonical(artifact_path):
                raise ReaderAdjudicationError(
                    "reader adjudication belongs to another report"
                )
            identifier = finding.rpartition("#")[2]
            if identifier in result:
                raise ReaderAdjudicationError("duplicate reader adjudication binding")
            result[identifier] = {
                "source": source,
                "card": card,
                "reader_scope": row[3],
                "preserved_acceptance": row[4],
            }
    elif allow_legacy and loader is not None:
        effects: dict[str, list[list[str]]] = {}
        for line in guard._section(lines, "## Expected effects"):
            row = guard._cells(line)
            if len(row) == 4:
                refs = guard._extract_refs(row[0])
                if len(refs) == 1:
                    effects.setdefault(refs[0], []).append(row)
        for identifier, finding in findings.items():
            effect = effects.get(f"{canonical(artifact_path)}#{identifier}", [])
            if len(effect) != 1:
                raise ReaderAdjudicationError(
                    f"{identifier}: legacy reader needs one exact expected effect"
                )
            observed = set(SOURCE_ID.findall(effect[0][1]))
            selectors = set(re.findall(r"--op\s+([A-Z]+-\d+)\b", effect[0][2]))
            if len(observed) != 1 or selectors != observed:
                raise ReaderAdjudicationError(
                    f"{identifier}: legacy reader source is ambiguous or unbound"
                )
            source_id = next(iter(observed))
            candidates = [
                path for path in source_paths if source_id in loader(path).findings
            ]
            if len(candidates) != 1:
                raise ReaderAdjudicationError(
                    f"{identifier}: legacy reader source is ambiguous or foreign"
                )
            card_id = finding[3].strip("` ").rpartition("#")[2]
            result[identifier] = {
                "source": f"{candidates[0]}#{source_id}",
                "card": f"{guide}#{card_id}",
                "reader_scope": finding[4],
                "preserved_acceptance": PRESERVED,
            }
    else:
        raise ReaderAdjudicationError(
            "Probe defect findings require explicit Reader adjudications before publication"
        )
    if set(result) != set(findings):
        raise ReaderAdjudicationError(
            "Reader adjudications must cover exactly the Probe defect findings"
        )
    for identifier, binding in result.items():
        finding = findings[identifier]
        source, card = binding["source"], binding["card"]
        source_path, _, source_id = source.rpartition("#")
        card_path, _, card_id = card.rpartition("#")
        named_card = finding[3].strip("` ")
        if (
            source_path not in source_paths
            or not guard.FINDING_ID.fullmatch(source_id)
            or not guard.CARD_ID.fullmatch(card_id)
            or card_path != guide
            or named_card not in {card_id, card}
            and canonical(named_card) != card
        ):
            raise ReaderAdjudicationError(
                f"{identifier}: reader adjudication source/card differs from independent IV"
            )
        if binding["reader_scope"] != finding[4]:
            raise ReaderAdjudicationError(
                f"{identifier}: reader scope differs from independent IV"
            )
        reader = re.match(r"`([^`]+?)(?:::|`)", binding["reader_scope"])
        if (
            reader is None
            or Path(reader[1]).is_absolute()
            or ".." in Path(reader[1]).parts
            or "\\" in reader[1]
            or any(character in reader[1] for character in "*?[]{}")
            or not Path(reader[1]).suffix
        ):
            raise ReaderAdjudicationError(
                f"{identifier}: reader scope needs one exact repository-relative file"
            )
        if binding["preserved_acceptance"] != PRESERVED:
            raise ReaderAdjudicationError(
                f"{identifier}: reader adjudication cannot weaken product acceptance"
            )
        if not finding[6].strip():
            raise ReaderAdjudicationError(
                f"{identifier}: reader adjudication needs the full Recommendation"
            )
        if loader is not None:
            matching = [
                candidate for candidate in loader(guide).cards if candidate.key == card
            ]
            if (
                source_id not in loader(source_path).findings
                or len(matching) != 1
                or source not in matching[0].sources
            ):
                raise ReaderAdjudicationError(
                    f"{identifier}: reader adjudication source is not retained by its card"
                )
        binding["adjudication"] = f"{canonical(artifact_path)}#{identifier}"
        binding["adopted_reading"] = finding[6]
    return result


def reader_adjudication_errors(
    text: str, *, artifact_path: str, root: Path | None = None
) -> list[str]:
    """Prospective report gate: legacy prose cannot authorize a new publication."""

    def load(path: str) -> Any:
        assert root is not None
        target = root / path
        if not target.exists() and path.startswith(lifecycle_paths.ARTIFACT_ROOTS):
            try:
                target = root / lifecycle_paths.physical_path(root, path)
            except lifecycle_paths.AbsentArtifact as refusal:
                target = root / refusal.candidates[-1]
        if target.is_symlink() or not target.resolve().is_relative_to(root.resolve()):
            raise ReaderAdjudicationError(
                "reader adjudication artifact escapes repository"
            )
        artifact = _guard().parse_artifact(root, target)
        if artifact.errors:
            raise ReaderAdjudicationError("; ".join(artifact.errors))
        return artifact

    try:
        read_reader_adjudications(
            text,
            artifact_path=artifact_path,
            loader=load if root else None,
            root=root,
        )
        from tools.reader_dependencies import REPORT_HEADING, report_dependencies

        if REPORT_HEADING in _visible(text):
            if root is None:
                raise ReaderAdjudicationError(
                    "reader dependency validation needs the repository root"
                )
            guide = (
                _field(
                    _guard()._section(_visible(text), "## Verification moment"),
                    "Impl guide",
                )
                or ""
            ).strip("` ")
            report_dependencies(text, artifact_path, load(guide), allow_legacy=False)
    except (ValueError, OSError, UnicodeError) as error:
        return [str(error)]
    return []


def historical_measurement_corrections(
    supplement: str,
    *,
    supplement_path: str,
    guide_path: str,
    verification_path: str,
    root: Path,
    artifact: Callable[[str], tuple[Any, str]],
    independent: Callable[[str, str], None],
    goal_text_loader: Callable[[str], str],
    fresh_attestation: Callable[[str, dict[str, str]], None] | None = None,
) -> tuple[dict[str, str], ...]:
    """Admit an original closed requirement's reader without inventing a recovery card.

    The named existing worker owns only execution. Original ownership and closure
    remain exact historical facts, and the Goal bytes bind the unchanged delivery.
    """
    import hashlib
    from tools import tier_honouring as tier

    guard = _guard()
    canonical = canonical_ref
    heading = "## Historical measurement corrections"
    visible = _visible(supplement)
    if heading not in visible:
        return ()
    rows = [guard._cells(line) for line in guard._section(visible, heading)]
    rows = [
        row
        for row in rows
        if row and not all(re.fullmatch(r":?-+:?", cell) for cell in row)
    ]
    header = [
        "Source",
        "Original card",
        "Closure",
        "Adjudication",
        "Owner",
        "Reader scope",
        "Preserved acceptance",
    ]
    if visible.count(heading) != 1 or len(rows) < 2 or rows[0] != header:
        raise ReaderAdjudicationError(
            "Historical measurement corrections needs its exact seven-column table"
        )
    guide, guide_text = artifact(guide_path)
    goal_path = (
        _field(
            [
                "- " + line if line.startswith("**") else line
                for line in _visible(guide_text)
            ],
            "Goal doc",
        )
        or ""
    ).strip("` ")
    if not goal_path:
        raise ReaderAdjudicationError(
            "historical reader correction needs the existing Goal doc"
        )
    goal_text = goal_text_loader(goal_path)
    sources = {
        canonical(path)
        for path in re.findall(
            r"docs/[^\s`;,()]+\.md",
            _field(
                [
                    "- " + line if line.startswith("**") else line
                    for line in _visible(goal_text)
                ],
                "Source reports",
            )
            or "",
        )
    }
    plan = tier.read_plan(guide_text)
    result: list[dict[str, str]] = []
    for row in rows[1:]:
        if len(row) != len(header):
            raise ReaderAdjudicationError("malformed historical reader correction")
        refs = [guard._extract_refs(value) for value in (row[0], row[1], row[3])]
        if any(len(value) != 1 for value in refs):
            raise ReaderAdjudicationError(
                "historical correction needs exact source/card/IV refs"
            )
        source, card, iv = (values[0] for values in refs)
        closure_path = row[2].strip("` ")
        original_path = card.rpartition("#")[0]
        if source.rpartition("#")[0] not in sources or any(
            source in value.sources for value in guide.cards
        ):
            raise ReaderAdjudicationError(
                "historical source must belong to original Goal acceptance and be absent from recovery cards"
            )
        origin, origin_text = artifact(iv.rpartition("#")[0])
        independent(origin_text, original_path)
        bindings = read_reader_adjudications(
            origin_text,
            artifact_path=origin.ref_path,
            root=root,
            loader=lambda path: artifact(path)[0],
        )
        binding = bindings.get(iv.rpartition("#")[2])
        if binding is None or (
            binding["source"],
            binding["card"],
            binding["reader_scope"],
            binding["preserved_acceptance"],
        ) != (source, card, row[5], row[6]):
            raise ReaderAdjudicationError(
                "historical reader scope differs from independent adjudication"
            )
        closure, closure_text = artifact(closure_path)
        if closure.verifications.get(card) != "verified":
            raise ReaderAdjudicationError(
                "historical reader needs verified original-card historical closure"
            )
        from tools.report_preflight import admission_payload

        _payload, legacy_defects = admission_payload(
            closure_text, allow_legacy_prose=True
        )
        if (
            _payload is None
            and len(legacy_defects) == 1
            and "found 0" in legacy_defects[0]
        ):
            if fresh_attestation is None:
                raise ReaderAdjudicationError(
                    "legacy closure needs fresh historical attestation"
                )
            fresh_attestation(
                origin_text,
                {
                    "source": source,
                    "card": card,
                    "closure": canonical(closure_path),
                    "closure_sha256": hashlib.sha256(closure_text.encode()).hexdigest(),
                    "reader_scope": row[5],
                    "preserved_acceptance": row[6],
                    "guide": canonical(guide_path),
                    "goal_doc": canonical(goal_path),
                },
            )
        else:
            independent(closure_text, original_path)
        owners = [owner for owner in plan if owner.name == row[4].strip("` ")]
        if len(owners) != 1:
            raise ReaderAdjudicationError(
                "historical reader needs one existing execution owner"
            )
        result.append(
            {
                "supplement": canonical(supplement_path),
                "source": source,
                "card": card,
                "adjudication": iv,
                "verification_head": canonical(verification_path),
                "reader_scope": row[5],
                "adopted_reading": binding["adopted_reading"],
                "preserved_acceptance": row[6],
                "historical_closure": canonical(closure_path),
                "execution_owner": owners[0].name,
                "goal_doc": canonical(goal_path),
                "goal_sha256": hashlib.sha256(goal_text.encode()).hexdigest(),
            }
        )
    if len({(row["source"], row["card"]) for row in result}) != len(result):
        raise ReaderAdjudicationError("duplicate historical reader correction")
    return tuple(result)


# An operator budget amendment rewrites only the Goal's bound: one whole line holding a
# positive integer, so no byte of source, acceptance or delivery identity can ride on it.
_BUDGET_FIELD = re.compile(rb"(?m)^(\*\*Round bound:\*\* )[1-9][0-9]*$")

HISTORICAL_ATTESTATION = "## Historical closure attestation"
HISTORICAL_HEADER = [
    "Source",
    "Original card",
    "Closure",
    "Closure SHA256",
    "Reader scope",
    "Preserved acceptance",
    "Evidence",
]


def validate_historical_attestation(
    root: Path,
    text: str,
    subject: dict[str, str],
    *,
    recheck_readers: bool = True,
    committed_report: CommittedReport | None = None,
) -> None:
    """Authenticate today's bounded adjudication; never backfill yesterday's receipt.

    A draft is validated strictly. Only a reader of the committed attestation
    passes ``committed_report``, so its persisted admission is read as committed
    history; that context never makes it fresh.
    """
    from tools.report_preflight import admission_payload
    from tools.protected_runtime_record import validate_record_bytes
    from tools.round_evidence import git

    guard = _guard()
    lines = _visible(text)
    rows = [
        guard._cells(line) for line in guard._section(lines, HISTORICAL_ATTESTATION)
    ]
    rows = [
        row
        for row in rows
        if row and not all(re.fullmatch(r":?-+:?", cell) for cell in row)
    ]
    expected = [
        subject[key]
        for key in (
            "source",
            "card",
            "closure",
            "closure_sha256",
            "reader_scope",
            "preserved_acceptance",
        )
    ]
    if (
        lines.count(HISTORICAL_ATTESTATION) != 1
        or len(rows) != 2
        or rows[0] != HISTORICAL_HEADER
        or len(rows[1]) != 7
        or [cell.strip("` ") for cell in rows[1][:4]] != expected[:4]
        or rows[1][4:6] != expected[4:]
        or not rows[1][6].strip()
    ):
        raise ReaderAdjudicationError(
            "legacy closure needs one exact fresh historical attestation"
        )
    artifact, _ = guard._artifact_from_text("docs/audits/reader-adjudication.md", text)
    if artifact.verifications or artifact.results or artifact.decisions:
        raise ReaderAdjudicationError(
            "historical attestation cannot issue card outcomes or closure"
        )
    payload, defects = admission_payload(text)
    moment = guard._section(lines, "## Verification moment")
    matched = re.fullmatch(r"`?([0-9a-f]{40})`?", _field(moment, "Commit") or "")
    if payload is None or defects or matched is None:
        raise ReaderAdjudicationError(
            "fresh historical attestation needs current protected admission"
        )
    head = matched[1]
    defects = validate_record_bytes(
        payload, admitted_head=head, root=root, committed=committed_report
    )
    if defects:
        raise ReaderAdjudicationError(
            "fresh historical attestation admission is invalid: " + "; ".join(defects)
        )
    record = json.loads(payload)
    binding = record.get("dispatch_payload_binding", {})
    bound = {canonical_ref(row["path"]) for row in binding.get("source_tuple", [])}
    required = {
        subject["source"].rpartition("#")[0],
        subject["card"].rpartition("#")[0],
        subject["closure"],
        subject["guide"],
        subject["goal_doc"],
    }
    reader = re.match(r"`([^`]+?)(?:::|`)", subject["reader_scope"])
    assert reader is not None
    expected_subject = dict(subject)
    expected_subject["reader_sha256"] = hashlib.sha256(
        git(root, "show", f"{head}:{reader[1]}")
    ).hexdigest()
    if (
        binding.get("instruction_sha256")
        != hashlib.sha256(historical_instruction(expected_subject).encode()).hexdigest()
    ):
        raise ReaderAdjudicationError(
            "fresh historical attestation was dispatched for a different task"
        )
    if defects or not required <= bound:
        raise ReaderAdjudicationError(
            "fresh historical attestation needs bound original sources and current delivery"
        )
    for row in binding["source_tuple"]:
        path = canonical_ref(row["path"])
        if path not in required:
            continue
        committed_path = lifecycle_paths.committed_physical_path(
            root, "HEAD", row["path"]
        )
        measured_path = lifecycle_paths.committed_physical_path(root, head, row["path"])
        committed = lifecycle_paths.blob_at(root, "HEAD", committed_path)
        measured = lifecycle_paths.blob_at(root, head, measured_path)
        if lifecycle_paths.read_artifact_bytes(root, committed_path) != committed or (
            measured != committed
            and not (
                path == subject["goal_doc"]
                and _BUDGET_FIELD.sub(rb"\1", measured)
                == _BUDGET_FIELD.sub(rb"\1", committed)
            )
        ):
            raise ReaderAdjudicationError(
                "fresh historical attestation source or Goal changed"
            )
    if git(root, "merge-base", head, "HEAD").decode().strip() != head:
        raise ReaderAdjudicationError(
            "fresh historical attestation has a foreign measured commit"
        )
    reader = re.match(r"`([^`]+?)(?:::|`)", subject["reader_scope"])
    assert reader is not None
    changed = (
        git(root, "diff", "--name-only", "--no-renames", head, "HEAD")
        .decode()
        .splitlines()
    )
    changed += (
        git(root, "diff", "--name-only", "--no-renames", "HEAD").decode().splitlines()
    )
    changed += (
        git(root, "ls-files", "--others", "--exclude-standard").decode().splitlines()
    )
    # Conservative footprint: unrelated lifecycle publication is allowed; every
    # executable/configuration change and the reader itself requires a fresh owner.
    if recheck_readers and any(
        path == reader[1]
        or not path.startswith(
            (
                "docs/audits/",
                "docs/impl-guides/",
                "docs/plumbrule/audits/",
                "docs/plumbrule/impl-guides/",
                "docs/cycle-state/",
                "docs/diagnostics/",
            )
        )
        for path in changed
    ):
        raise ReaderAdjudicationError(
            "fresh historical attestation is stale after reader or dependency changes"
        )


def historical_adjudication_subject(
    root: Path,
    *,
    guide: str,
    source: str,
    card: str,
    closure: str,
    reader_scope: str,
    draft: Path | None = None,
) -> dict[str, Any]:
    """Public read-only preparation/check of a historical reader adjudication.

    A source packet grants no implementation round, card verdict or reader edit.
    The fresh independent owner uses normal protected dispatch and authors the IV.
    """
    from tools.round_evidence import git

    root = root.resolve()
    guard = _guard()
    canonical = canonical_ref
    source, card = canonical(source), canonical(card)
    if len(guard._extract_refs(source)) != 1 or len(guard._extract_refs(card)) != 1:
        raise ReaderAdjudicationError(
            "historical adjudication needs exact source/card refs"
        )
    loaded: dict[str, tuple[Any, str]] = {}

    def artifact(path: str) -> tuple[Any, str]:
        physical = lifecycle_paths.committed_physical_path(root, "HEAD", path)
        content = lifecycle_paths.blob_at(root, "HEAD", physical).decode()
        actual = root / physical
        additions = (
            git(root, "log", "--diff-filter=A", "--format=%H", "--", physical)
            .decode()
            .splitlines()
        )
        if not additions or (
            lifecycle_paths.blob_at(root, additions[-1], physical).decode() != content
        ):
            raise ReaderAdjudicationError(
                "historical adjudication artifact was rewritten"
            )
        parsed = guard.parse_artifact(root, actual)
        if parsed.errors:
            raise ReaderAdjudicationError("; ".join(parsed.errors))
        loaded[canonical(path)] = (parsed, content)
        return parsed, content

    recovery, recovery_text = artifact(guide)
    original, _ = artifact(card.rpartition("#")[0])
    original_source, _ = artifact(source.rpartition("#")[0])
    historical, closure_text = artifact(closure)
    goal = (
        _field(
            [
                "- " + line if line.startswith("**") else line
                for line in _visible(recovery_text)
            ],
            "Goal doc",
        )
        or ""
    ).strip("` ")
    goal_path = lifecycle_paths.committed_physical_path(root, "HEAD", goal)
    goal_text = lifecycle_paths.blob_at(root, "HEAD", goal_path).decode()
    goal_sources = {
        canonical(path)
        for path in re.findall(
            r"docs/[^\s`;,()]+\.md",
            _field(
                [
                    "- " + line if line.startswith("**") else line
                    for line in _visible(goal_text)
                ],
                "Source reports",
            )
            or "",
        )
    }
    matching = [value for value in original.cards if value.key == card]
    if (
        len(matching) != 1
        or source not in matching[0].sources
        or source.rpartition("#")[2] not in original_source.findings
        or historical.verifications.get(card) != "verified"
        or source.rpartition("#")[0] not in goal_sources
        or any(source in value.sources for value in recovery.cards)
    ):
        raise ReaderAdjudicationError(
            "historical adjudication must bind original closed acceptance absent from recovery"
        )
    reader = re.fullmatch(r"`([^`]+?)(?:::[^`]+)?`", reader_scope)
    if reader is None or Path(reader[1]).is_absolute() or ".." in Path(reader[1]).parts:
        raise ReaderAdjudicationError(
            "historical adjudication needs one exact reader file"
        )
    if (
        not (root / reader[1]).is_file()
        or git(root, "show", f"HEAD:{reader[1]}").decode()
        != (root / reader[1]).read_text()
    ):
        raise ReaderAdjudicationError(
            "historical adjudication reader must be committed unchanged"
        )
    subject = {
        "source": source,
        "card": card,
        "closure": canonical(closure),
        "closure_sha256": hashlib.sha256(closure_text.encode()).hexdigest(),
        "reader_scope": reader_scope,
        "preserved_acceptance": PRESERVED,
        "guide": canonical(guide),
        "goal_doc": canonical(goal),
    }
    subject["reader_sha256"] = hashlib.sha256(
        git(root, "show", f"HEAD:{reader[1]}")
    ).hexdigest()
    if draft is not None:
        draft = draft.resolve()
        text = draft.read_text()
        validate_historical_attestation(root, text, subject)
        from tools.report_preflight import draft_errors

        draft_path = draft.relative_to(root).as_posix()
        defects = draft_errors(text, artifact_path=draft_path, role="source", root=root)
        if defects:
            # Each defect may end with its own `Next:`; one tail ends the message.
            detail, route = untail(defects)
            raise ReaderAdjudicationError(
                detail if route is None else f"{detail}; {next_step(route)}"
            )
        bindings = read_reader_adjudications(
            text,
            artifact_path=draft.name
            if not draft.is_relative_to(root)
            else draft.relative_to(root).as_posix(),
            root=root,
            loader=lambda path: artifact(path)[0],
        )
        if len(bindings) != 1 or any(
            binding[key] != subject[key]
            for binding in bindings.values()
            for key in ("source", "card", "reader_scope", "preserved_acceptance")
        ):
            raise ReaderAdjudicationError(
                "historical adjudication must contain exactly its bound reader IV"
            )
    return {
        "schema": "historical-reader-adjudication-v1",
        "expected_base": git(root, "rev-parse", "HEAD").decode().strip(),
        "subject": subject,
        "source_paths": sorted(
            str(lifecycle_paths.committed_physical_path(root, "HEAD", path))
            for path in {*loaded, canonical(goal)}
        ),
        "instruction": historical_instruction(subject),
        "checked": draft is not None,
    }


def validate_historical_context(metadata: dict[str, Any]) -> None:
    """The real protected launch validates the same bounded public preparation."""
    spec = metadata["historical_reader_adjudication"]
    request = metadata["protected_dispatch"]
    if (
        set(spec) != {"guide", "source", "card", "closure", "reader_scope"}
        or "terminal_owner" in metadata
    ):
        raise ReaderAdjudicationError(
            "historical adjudication launch needs its exact bounded subject"
        )
    prepared = historical_adjudication_subject(Path(request["root"]), **spec)
    if any(
        request[key] != prepared[key]
        for key in ("expected_base", "source_paths", "instruction")
    ):
        raise ReaderAdjudicationError(
            "historical adjudication dispatch differs from current exact subject"
        )


def historical_instruction(subject: dict[str, str]) -> str:
    return (
        "Independently adjudicate only this original requirement's reader at the admitted HEAD. Read the exact original source/card and historical closure; closure remains history and has no reconstructed admission. Inspect actual reader and material callers; measure the alleged mismatch with discriminating positive/negative cases in a managed isolated workspace. Preserve source requirement, at_target and all other acceptance conjuncts. Return a new reader-adjudication report with exactly one Probe defect IV and Reader adjudications binding if evidence establishes the defect, plus Historical closure attestation binding the supplied exact history and evidence. Otherwise refuse. No implementation report, Card verification/results, decisions, product edits, new attempt or closure. Use today's own protected admission and Verification moment, never the old receipt. Subject: "
        + json.dumps(subject, sort_keys=True)
    )
