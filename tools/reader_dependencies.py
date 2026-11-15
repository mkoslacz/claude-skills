"""Finite independent reader dependencies; no product scope or status is imported."""

from __future__ import annotations

import re
from collections.abc import Callable, Mapping, Sequence
from typing import Any
from pathlib import Path
import subprocess

from tools.report_preflight import _guard, _section, _visible
from tools.worker_terminal_record import CommittedReport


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
    root: Path | None = None,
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
    repaired = (
        current_reader_repairs(root, report_text, report, loader=loader)
        if root is not None
        else frozenset()
    )
    errors = []
    for iv, dependency in dependencies.items():
        if iv in repaired:
            continue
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
            if (
                identity in repaired
                or iv in repaired
                or identity in seen
                or (
                    artifact.ref_path != canonical(report)
                    and identity not in current.carried_ivs
                )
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


def _positive_and_negative(evidence: str, *, dependency: bool = False) -> bool:
    """Finite legacy evidence grammar; the word 'checked' is never a verdict."""
    plain = evidence.replace("`", "")
    parts: tuple[re.Match[str] | None, ...]
    if dependency:
        reader = re.search(
            r"Reader, positive:(.*?)Reader, negative:(.*?)(?=Affected |$)", plain, re.S
        )
        affected = re.search(
            r"Affected [A-Z]+-\d+, positive:(.*?)Affected [A-Z]+-\d+, negative:(.*)",
            plain,
            re.S,
        )
        parts = (reader, affected)
    else:
        parts = (re.search(r"Positive:(.*?)Negative:(.*)", plain, re.S),)
    return all(
        part is not None
        and re.search(r"\bat target\b", part[1])
        and not re.search(
            r"\boff target\b|\b(?:not|never|no|isn[’']t|wasn[’']t)\s+at target\b|at_target\s*[:=]\s*false",
            part[1],
            re.I,
        )
        and re.search(r"\boff target\b|\breddens\b", part[2])
        and not re.search(
            r"\b(?:not|never|no)\s+(?:off target|reddens)\b", part[2], re.I
        )
        for part in parts
    )


def _unchanged_dependencies(evidence: str, reader: str, changed: Sequence[str]) -> bool:
    """An optional verifier-owned footprint narrows only freshness, never scope."""
    if reader in changed:
        return False
    if "Dependencies:" in evidence:
        declarations = re.findall(r"Dependencies: ((?:`[^`]+`(?:,\s*)?)+);", evidence)
        if len(declarations) != 1 or evidence.count("Dependencies:") != 1:
            return False
        paths = re.findall(r"`([^`]+)`", declarations[0])
        if not paths or any(
            Path(path).is_absolute()
            or Path(path).as_posix() + ("/" if path.endswith("/") else "") != path
            or ".." in Path(path).parts
            or any(c in path for c in "*?[]{}\\")
            or path in {".", "./"}
            for path in paths
        ):
            return False
        return not any(
            path == candidate or candidate.endswith("/") and path.startswith(candidate)
            for candidate in (reader, *paths)
            for path in changed
        )
    return not any(
        path
        and path not in {"CLAUDE.md", "AGENTS.md", "README.md"}
        and not path.startswith(
            (
                "docs/audits/",
                "docs/impl-guides/",
                "docs/plumbrule/",
                "docs/cycle-state/",
                "docs/context/",
                "docs/diagnostics/",
            )
        )
        for path in changed
    )


def current_reader_repairs(
    root: Path,
    text: str,
    report: str,
    *,
    loader: Callable[[str], tuple[Any, str]] | None,
) -> frozenset[str]:
    """Resolve newest exact reader measurements along the committed resume chain."""
    if loader is None:
        return frozenset()
    from functools import cache

    load = cache(loader)
    guard = _guard()
    history = []
    current = guard._artifact_from_text(report, text)[0]
    visited: set[str] = set()
    while current.ref_path not in visited:
        visited.add(current.ref_path)
        history.append((current, text))
        if not current.previous_verification:
            break
        current, text = load(current.previous_verification)
    aliases, defects = guard.finding_identity_aliases([item for item, _ in history])
    if defects:
        raise ValueError("; ".join(defects))
    reused: set[str] = set()
    seen: set[str] = set()
    for current, content in history:
        rows = [
            guard._cells(line)
            for line in _section(
                _visible(content), "## Repair measurement verification"
            )
        ]
        mentioned = {
            refs[0]
            for row in rows
            if len(row) == 3 and len(refs := guard._extract_refs(row[0])) == 1
        }
        dependency_readings = [
            guard._cells(line)
            for line in _section(_visible(content), "## Reader dependency verification")
        ]
        # A later explicit dependency reading or red reader emission supersedes
        # older proof even when the verifier did not repeat the repair table.
        mentioned.update(
            refs[0]
            for row in dependency_readings
            if len(row) == 6 and len(refs := guard._extract_refs(row[0])) == 1
        )
        failed_dependencies = [
            row
            for row in dependency_readings
            if len(row) == 6 and not _positive_and_negative(row[5], dependency=True)
        ]
        if failed_dependencies:
            from tools.report_preflight import _field

            guide_path = (
                _field(
                    _section(_visible(content), "## Verification moment"), "Impl guide"
                )
                or ""
            ).strip("` ")
            if guide_path:
                known = report_dependencies(
                    content, current.ref_path, load(guide_path)[0], loader=load
                )
                mentioned.update(
                    iv
                    for iv, dependency in known.items()
                    if any(
                        guard._extract_refs(row[2]) == [dependency["dependency_card"]]
                        and guard._extract_refs(row[3])
                        == [dependency["dependency_source"]]
                        for row in failed_dependencies
                    )
                )
        red_effects = {
            refs[0]
            for line in _section(_visible(content), "## Expected effects")
            if len(row := guard._cells(line)) == 4
            and len(refs := guard._extract_refs(row[0])) == 1
            and re.search(r"\bat_target\s*:\s*false\b", row[3].replace("`", ""))
        }
        mentioned.update(
            f"{current.ref_path}#{row[0]}"
            for line in guard._finding_sections(_visible(content))
            if len(row := guard._cells(line)) == 7
            and row[1].lower() == "probe defect"
            and f"{current.ref_path}#{row[0]}" in red_effects
        )
        fresh = {iv for iv in mentioned if aliases.get(iv, iv) not in seen}
        if fresh:
            success = _reader_repairs_at(root, content, current.ref_path, loader=load)
            for iv in fresh & success:
                reused.update((iv, aliases.get(iv, iv)))
            seen.update(aliases.get(iv, iv) for iv in fresh)
    return frozenset(reused)


def _committed_report(root: Path, report: str, text: str) -> CommittedReport | None:
    """Claim that ``text`` is ``report`` committed unchanged; Git decides.

    Reuse reads an earlier independent reading, so its admission is committed
    history. The identity is resolved to its physical path; an unresolvable one
    makes no claim and the admission is validated strictly.
    """
    from tools.round_close import RoundCloseError, artifact_file

    try:
        physical = artifact_file(root, report).relative_to(root.resolve())
    except (RoundCloseError, ValueError):
        return None
    return CommittedReport(path=physical.as_posix(), data=text.encode("utf-8"))


def _reader_repairs_at(
    root: Path,
    text: str,
    report: str,
    *,
    loader: Callable[[str], tuple[Any, str]] | None,
) -> frozenset[str]:
    """Reuse exact protected independent readings without closing their IVs.

    No arbitrary timestamp or status wins. Only protected paired
    positive/negative reader evidence is reusable, and any non-documentary tree
    change since its measured commit invalidates it conservatively. This includes
    probe helpers, fixtures, runtime configuration and production dependencies.
    """
    if loader is None:
        return frozenset()
    from tools.protected_runtime_record import validate_record_bytes
    from tools.report_preflight import _field, admission_payload
    from tools.reader_adjudications import read_reader_adjudications

    guard = _guard()
    visible = _visible(text)
    moment = _section(visible, "## Verification moment")
    commit = re.match(r"`?([0-9a-f]{40})(?:`|\s|$)", _field(moment, "Commit") or "")
    payload, defects = admission_payload(text, allow_legacy_prose=True)
    if commit is None or payload is None or defects:
        return frozenset()
    if validate_record_bytes(
        payload,
        admitted_head=commit[1],
        root=root,
        committed=_committed_report(root, report, text),
    ):
        return frozenset()

    def git(*args: str) -> bytes:
        result = subprocess.run(
            ["git", "-C", str(root), *args], capture_output=True, check=False
        )
        if result.returncode:
            raise ValueError("reader evidence cannot resolve its measured tree")
        return result.stdout

    # Source history and uncommitted edits both matter. A later report commit is
    # harmless; a changed dependency or added fixture is not.
    try:
        git("merge-base", "--is-ancestor", commit[1], "HEAD")
        changed = (
            git("diff", "--name-only", "--no-renames", "-z", commit[1], "--")
            .decode()
            .split("\0")
        )
        changed += (
            git("ls-files", "--others", "--exclude-standard", "-z").decode().split("\0")
        )
    except (ValueError, UnicodeError, OSError):
        return frozenset()
    rows = [
        guard._cells(line)
        for line in _section(visible, "## Repair measurement verification")
    ]
    dependency_rows = [
        guard._cells(line)
        for line in _section(visible, "## Reader dependency verification")
    ]
    guide_path = (_field(moment, "Impl guide") or "").strip("` ")
    dependencies = report_dependencies(
        text, report, loader(guide_path)[0], loader=loader
    )
    reused: set[str] = set()
    binding_cache: dict[str, dict[str, dict[str, str]]] = {}

    def binding_for(iv: str) -> dict[str, str] | None:
        origin, origin_text = loader(iv.rpartition("#")[0])
        if origin.ref_path not in binding_cache:
            binding_cache[origin.ref_path] = read_reader_adjudications(
                origin_text,
                artifact_path=origin.ref_path,
                loader=lambda path: loader(path)[0],
                allow_legacy=True,
            )
        return binding_cache[origin.ref_path].get(iv.rpartition("#")[2])

    def dependency_proved(row: list[str], expected: Mapping[str, str]) -> bool:
        if (
            len(row) != 6
            or row[4] != "checked"
            or not _positive_and_negative(row[5], dependency=True)
        ):
            return False
        refs = [guard._extract_refs(cell) for cell in row[:4]]
        if any(len(value) != 1 for value in refs):
            return False
        proof_iv, source, card, affected = (value[0] for value in refs)
        proof_binding = binding_for(proof_iv)
        proof_dependency = dependencies.get(proof_iv)
        affected_id = affected.rpartition("#")[2]
        proof_reader = (
            re.match(r"`([^`]+?)(?:::|`)", proof_binding["reader_scope"])
            if proof_binding
            else None
        )
        if proof_reader is None or not _unchanged_dependencies(
            row[5], proof_reader[1], changed
        ):
            return False
        git("cat-file", "-e", f"{commit[1]}:{proof_reader[1]}")
        return bool(
            proof_binding is not None
            and source == proof_binding["source"]
            and proof_dependency is not None
            and card
            == expected["dependency_card"]
            == proof_dependency["dependency_card"]
            and affected
            == expected["dependency_source"]
            == proof_dependency["dependency_source"]
            and f"Affected {affected_id}, positive:" in row[5]
            and f"Affected {affected_id}, negative:" in row[5]
        )

    for row in rows:
        if len(row) != 3 or row[1] != "checked" or not _positive_and_negative(row[2]):
            continue
        refs = guard._extract_refs(row[0])
        if len(refs) != 1:
            continue
        iv = refs[0]
        try:
            binding = binding_for(iv)
            if binding is None:
                continue
            reader = re.match(r"`([^`]+?)(?:::|`)", binding["reader_scope"])
            if reader is None or not _unchanged_dependencies(
                row[2], reader[1], changed
            ):
                continue
            git("cat-file", "-e", f"{commit[1]}:{reader[1]}")
            dependency = dependencies.get(iv)
            if dependency is not None and not any(
                dependency_proved(value, dependency) for value in dependency_rows
            ):
                continue
            reused.add(iv)
        except (ValueError, OSError, UnicodeError):
            continue
    return frozenset(reused)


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
