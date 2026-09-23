"""Bind a verifier's reader correction to its requirement, without parsing Problem prose."""

from __future__ import annotations

import re
from collections.abc import Callable
from pathlib import Path
from typing import Any

from tools.report_preflight import _field, _guard, _visible

HEADING = "## Reader adjudications"
HEADER = ["Finding", "Source", "Card", "Reader scope", "Preserved acceptance"]
PRESERVED = "source requirement; at_target; all other acceptance conjuncts"
SOURCE_ID = re.compile(r"\b(?:OP|CR|LCR|PR|UX|CONV|LEG|VAULT|EFF)-\d+\b")


class ReaderAdjudicationError(ValueError):
    """The independent report does not establish an exact reader binding."""


def read_reader_adjudications(
    text: str,
    *,
    artifact_path: str,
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
    canonical = guard._canonical_artifact_path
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
    source_paths = list(
        dict.fromkeys(
            canonical(path)
            for path in re.findall(
                r"docs/[^\s`;,()]+\.md", _field(lines, "Source reports") or ""
            )
        )
    )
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
        if not target.exists() and path.startswith(
            ("docs/audits/", "docs/impl-guides/")
        ):
            target = root / path.replace("docs/", "docs/plumbrule/", 1)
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
            text, artifact_path=artifact_path, loader=load if root else None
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
    artifact: Callable[[str], tuple[Any, str]],
    independent: Callable[[str, str], None],
    goal_text_loader: Callable[[str], str],
) -> tuple[dict[str, str], ...]:
    """Admit an original closed requirement's reader without inventing a recovery card.

    The named existing worker owns only execution. Original ownership and closure
    remain exact historical facts, and the Goal bytes bind the unchanged delivery.
    """
    import hashlib
    from tools import tier_honouring as tier

    guard = _guard()
    canonical = guard._canonical_artifact_path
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
        independent(closure_text, original_path)
        if closure.verifications.get(card) != "verified":
            raise ReaderAdjudicationError(
                "historical reader needs independent verified original-card closure"
            )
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
