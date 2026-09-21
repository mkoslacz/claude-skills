"""Finite independent reader dependencies; no product scope or status is imported."""

from __future__ import annotations

import re
from collections.abc import Callable, Mapping, Sequence
from typing import Any

from tools.report_preflight import _guard, _section, _visible


HEADER = ["Adjudication", "Required by", "Source", "Evidence"]
REPORT_HEADING = "## Reader repair dependencies"
SUPPLEMENT_HEADING = "## Repair measurement dependencies"


def _rows(text: str, heading: str) -> list[list[str]]:
    guard = _guard()
    visible = _visible(text)
    if heading not in visible:
        return []
    rows = [guard._cells(line) for line in _section(visible, heading)]
    rows = [
        row for row in rows if row and not all(re.fullmatch(r":?-+:?", c) for c in row)
    ]
    if visible.count(heading) != 1 or len(rows) < 2 or rows[0] != HEADER:
        raise ValueError(
            f"{heading}: expected Adjudication / Required by / Source / Evidence"
        )
    if any(
        len(row) != 4 or any(not cell.strip("` ") for cell in row) for row in rows[1:]
    ):
        raise ValueError(f"{heading}: malformed dependency row")
    if any(
        not row[3].strip(" `—-.")
        or row[3].strip("` ").lower()
        in {"none", "n/a", "unknown", "todo", "tbd", "pending", "dependency"}
        for row in rows[1:]
    ):
        raise ValueError(f"{heading}: missing independent dependency evidence")
    return rows[1:]


def report_dependencies(
    text: str,
    report: str,
    guide: Any,
    *,
    allow_legacy: bool = True,
    loader: Callable[[str], tuple[Any, str]] | None = None,
) -> dict[str, dict[str, str]]:
    """Read verifier-owned exact rows, or the old explicit dependency sentence.

    The compatibility grammar denotes direction (repair requires these readers),
    not co-occurrence of IDs. Source→card must resolve uniquely in the same guide.
    """
    guard = _guard()
    canonical = guard._canonical_artifact_path
    current, _ = guard._artifact_from_text(report, text)
    inherited: dict[str, dict[str, str]] = {}
    carried_findings: dict[str, list[str]] = {}
    if loader is not None:
        for iv, cards in current.carried_ivs.items():
            origin, origin_text = loader(iv.rpartition("#")[0])
            if guard.finding_target_cards(origin, iv.rpartition("#")[2]) != cards:
                raise ValueError("carried reader dependency changes the original owner")
            original = report_dependencies(origin_text, origin.ref_path, guide)
            if iv in original:
                inherited[iv] = original[iv]
            for line in guard._finding_sections(_visible(origin_text)):
                cells = guard._cells(line)
                if len(cells) == 7 and cells[0] == iv.rpartition("#")[2]:
                    carried_findings[iv] = cells
    rows = _rows(text, REPORT_HEADING)
    if not rows and allow_legacy:
        recommendation = _section(_visible(text), "## Recommendation")
        pattern = re.compile(
            r"(OP-\d+)'s product repair trades (OP-\d+(?: and OP-\d+)*) again "
            r"unless the reader corrections (IV-\d+(?:/IV-\d+)*) are admitted first\."
        )
        for line in recommendation:
            plain = line.replace("`", "").replace("**", "")
            for match in pattern.finditer(plain):
                source_id, readers, ivs = match.groups()
                matches = [
                    (card.key, source)
                    for card in guide.cards
                    for source in card.sources
                    if source.rpartition("#")[2] == source_id
                ]
                if len(matches) != 1:
                    raise ValueError(
                        "legacy reader dependency source must resolve to one guide card"
                    )
                # The full sentence, including all reader IDs, is retained as evidence.
                for iv in ivs.split("/"):
                    rows.append([f"{report}#{iv}", *matches[0], match[0]])
                if len(readers.split(" and ")) != len(ivs.split("/")):
                    raise ValueError(
                        "legacy reader dependency has ambiguous reader/IV pairing"
                    )
    result: dict[str, dict[str, str]] = {}
    findings = {
        row[0]: row
        for line in guard._finding_sections(_visible(text))
        if len(row := guard._cells(line)) == 7
    }
    for row in rows:
        parsed = [guard._extract_refs(cell) for cell in row[:3]]
        if any(len(refs) != 1 for refs in parsed):
            raise ValueError(
                "reader dependency requires exact IV, target card and source"
            )
        iv, card, source = (refs[0] for refs in parsed)
        owner = (
            findings.get(iv.rpartition("#")[2])
            if iv.rpartition("#")[0] == canonical(report)
            else carried_findings.get(iv)
        )
        target = next((value for value in guide.cards if value.key == card), None)
        if (
            owner is None
            or owner[1].lower() != "probe defect"
            or target is None
            or source not in target.sources
            or iv in result
        ):
            raise ValueError(
                "reader dependency is foreign, duplicated or lacks an independent probe IV"
            )
        result[iv] = {
            "dependency_card": card,
            "dependency_source": source,
            "dependency_evidence": row[3],
        }
    return inherited | result


def bind_dependencies(
    supplement: str,
    report_text: str,
    report: str,
    guide: Any,
    corrections: Sequence[Mapping[str, str]],
    *,
    loader: Callable[[str], tuple[Any, str]] | None = None,
) -> tuple[dict[str, str], ...]:
    admitted = report_dependencies(report_text, report, guide, loader=loader)
    requested = _rows(supplement, SUPPLEMENT_HEADING)
    result = {row["adjudication"]: dict(row) for row in corrections}
    by_identity = {
        row.get("finding_identity", row["adjudication"]): row["adjudication"]
        for row in corrections
    }
    seen: set[str] = set()
    guard = _guard()
    for row in requested:
        refs = [guard._extract_refs(cell) for cell in row[:3]]
        if any(len(values) != 1 for values in refs):
            raise ValueError("reader dependency supplement requires exact references")
        requested_iv, card, source = (values[0] for values in refs)
        iv = by_identity.get(requested_iv, requested_iv)
        identity = result.get(iv, {}).get("finding_identity", iv)
        expected = admitted.get(iv) or admitted.get(identity)
        supplied = dict(
            zip(
                ("dependency_card", "dependency_source", "dependency_evidence"),
                (card, source, row[3]),
                strict=True,
            )
        )
        if iv in seen or iv not in result or expected != supplied:
            raise ValueError(
                "reader dependency is not the exact independently adjudicated dependency"
            )
        if result[iv]["card"] == card:
            raise ValueError("reader dependency must name another card")
        # A legacy sentence must name the reader requirement as well as its IV.
        evidence_text = report_text
        if (
            iv.rpartition("#")[0] != guard._canonical_artifact_path(report)
            and loader is not None
        ):
            _, evidence_text = loader(iv.rpartition("#")[0])
        if REPORT_HEADING not in _visible(evidence_text):
            reader_ids = re.findall(r"OP-\d+", row[3].split(" unless ")[0])[1:]
            if result[iv]["source"].rpartition("#")[2] not in reader_ids:
                raise ValueError(
                    "reader dependency does not bind the unchanged reader source"
                )
        seen.add(iv)
        result[iv].update(supplied)
    return tuple(result.values())


def feasibility_errors(
    report_text: str,
    report: str,
    guide: Any,
    corrections: Sequence[Mapping[str, str]],
    selected: frozenset[str],
    *,
    loader: Callable[[str], tuple[Any, str]] | None = None,
) -> list[str]:
    """Refuse known missing readers before a card-carrying worker is dispatched."""
    dependencies = report_dependencies(report_text, report, guide, loader=loader)
    present = {
        ref: row
        for row in corrections
        for ref in {
            row["adjudication"],
            row.get("finding_identity", row["adjudication"]),
        }
    }
    errors = []
    for iv, dependency in dependencies.items():
        if dependency["dependency_card"] not in selected:
            continue
        correction = present.get(iv)
        if correction is None:
            errors.append(
                f"reader repair prerequisite {iv} is not admitted for {dependency['dependency_card']}"
            )
        elif correction["card"] not in selected and any(
            correction.get(key) != value for key, value in dependency.items()
        ):
            errors.append(
                f"reader repair prerequisite {iv} has no admitted dependency scope for {dependency['dependency_card']}"
            )
    # A verifier's still-red reader owns work before the product writer starts.
    # Read only its own Expected-effects emission value, never arbitrary prose
    # containing another OP or an unrelated product's failure.
    guard = _guard()
    canonical = guard._canonical_artifact_path
    current, _ = guard._artifact_from_text(report, report_text)
    history = {current.ref_path: (current, report_text)}
    if current.carried_ivs and loader is not None:
        predecessor = current.previous_verification
        while predecessor and predecessor not in history:
            previous, previous_text = loader(predecessor)
            history[previous.ref_path] = previous, previous_text
            predecessor = previous.previous_verification
    aliases, defects = (
        guard.finding_identity_aliases([item for item, _ in history.values()])
        if current.carried_ivs
        else ({}, [])
    )
    if defects:
        raise ValueError("; ".join(defects))
    seen: set[str] = set()
    for artifact, text in history.values():
        effects = {
            refs[0]: row
            for line in _section(_visible(text), "## Expected effects")
            if len(row := guard._cells(line)) == 4
            and len(refs := guard._extract_refs(row[0])) == 1
        }
        for line in guard._finding_sections(_visible(text)):
            finding = guard._cells(line)
            if len(finding) != 7 or finding[1].lower() != "probe defect":
                continue
            iv = f"{artifact.ref_path}#{finding[0]}"
            identity = aliases.get(iv, iv)
            if identity in seen or (
                artifact.ref_path != canonical(report)
                and identity not in current.carried_ivs
            ):
                continue
            # The newest explicit occurrence owns the reading. An older red
            # value cannot override a newer positive one merely through carry.
            seen.add(identity)
            effect = effects.get(iv)
            if effect is None or not re.search(
                r"\bat_target\s*:\s*false\b", effect[3].replace("`", "")
            ):
                continue
            named = finding[3].strip("` ")
            owner_cards = {
                card.key
                for card in guide.cards
                if named in {card.key, card.key.rpartition("#")[2]}
            }
            if owner_cards & selected and iv not in present and identity not in present:
                errors.append(
                    f"unresolved reader prerequisite {iv} is not admitted for {', '.join(sorted(owner_cards & selected))}"
                )
    return errors


def checked_dependencies(text: str, corrections: Sequence[Any]) -> frozenset[str]:
    """The fresh verifier checks both the corrected reader and affected behavior."""
    guard = _guard()
    heading = "## Reader dependency verification"
    visible = _visible(text)
    if visible.count(heading) > 1:
        raise ValueError("Reader dependency verification repeats its section")
    rows = [guard._cells(line) for line in _section(visible, heading)]
    rows = [
        row for row in rows if row and not all(re.fullmatch(r":?-+:?", c) for c in row)
    ]
    if not rows:
        return frozenset()
    header = [
        "Adjudication",
        "Reader source",
        "Required by",
        "Affected source",
        "Outcome",
        "Evidence",
    ]
    if rows[0] != header:
        raise ValueError("Reader dependency verification has malformed columns")
    expected = {
        row.adjudication: row for row in corrections if row.dependency_card is not None
    }
    checked: set[str] = set()
    for row in rows[1:]:
        if (
            len(row) != 6
            or row[4] != "checked"
            or not row[5].strip(" `—-.")
            or row[5].strip().lower()
            in {"none", "n/a", "unknown", "not checked", "not run"}
        ):
            raise ValueError("reader dependency needs independently checked evidence")
        refs = [guard._extract_refs(cell) for cell in row[:4]]
        if any(len(values) != 1 for values in refs):
            raise ValueError("reader dependency verification needs exact references")
        iv, source, card, affected = (values[0] for values in refs)
        correction = expected.get(iv)
        if (
            correction is None
            or iv in checked
            or (source, card, affected)
            != (
                correction.source,
                correction.dependency_card,
                correction.dependency_source,
            )
        ):
            raise ValueError(
                "reader dependency verification differs from admitted scope"
            )
        checked.add(iv)
    return frozenset(checked)
