"""One canonical reader for a pipeline document's `## Findings` table.

`references/lineage-v4.md` `### Partial-bootstrap ingress` fixes the admission
scheme — the producer key `<artifact_id>:finding-<n>` and the normalized object
`{"type", "severity", "location", "problem"}`, each value trimmed and
lowercased — but until now nothing in `lineage/` could *read* a findings table.
Every producer key and every normalized value was composed by hand, in a skill,
at admission time.  That is why the same document could be admitted once and
then be indistinguishable from one never admitted at all: the graph held the
result of the reading and no code could repeat it.

This module is the repeatable reading, and it deliberately sits at the bottom of
the package — it imports nothing from `lineage`, so both the detector in
:mod:`lineage.linter` and any future admission path may import it downwards.
:mod:`lineage.locator` is the precedent: one parser, named once, for a grammar
two layers would otherwise each restate.

**What the normalization is, and how that was established.** It was measured
rather than chosen.  Every value below reproduces case IDs that are already on
this repository's ledger: parsing the committed findings tables of eight
documents, normalizing each row as this module does, fingerprinting through
:func:`lineage.ingress.review_case_fingerprint` and deriving
``"case_" + sha256(fingerprint)[:24]`` returns **48 case IDs that appear in
this repository's own guides**, including all five admitted on 2026-07-29.
Three details were settled that way and none of them is a guess:

``\\|`` stays a literal backslash-pipe
    An escaped pipe must not split a cell — but the cell text keeps the escape
    exactly as written.  Row 1 of `art_pd_v5p_verify_20260728` is the proof: it
    is the one committed findings row containing ``\\|``, and it reproduces
    ``case_37e0b5cce794ca5901964b22`` only when the two characters are kept.
    Helpfully unescaping them changes the fingerprint, so a row that *is*
    admitted would be reported as unadmitted forever.

The row number is the row's position in the table
    1-based, counting every data row.  Where a table also carries a ``#``
    column the two agreed in all 48 reproduced rows, so position is used: it is
    defined for a table that has no such column, and it cannot drift from the
    document's own ordering.

Only the literal column names count
    The four columns are matched by name, case-insensitively.  An ``Area``
    column is **not** read as ``type``: that mapping was tested against every
    committed review whose table uses ``Area`` and reproduced no case ID at all,
    so inventing it would fabricate fingerprints that match nothing.  A table
    without the four columns is reported as :data:`COLUMNS_UNREADABLE` rather
    than as an empty result — see :class:`FindingsTable`.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

# The four values the fingerprint covers, in the order
# `references/lineage-v4.md` states them.  The row number, the recommendation
# wording and every measured number stay out, so a case survives a
# re-measurement that changes a number without changing the defect.
FINGERPRINTED_COLUMNS = ("type", "severity", "location", "problem")

# A `## Findings` section is matched on the leading word only, because the
# committed corpus spells the rest six ways — `## Findings`, `## Findings
# (sorted by severity)`, `## Findings inventory`, `## Findings to address`,
# `## Findings / Proposals`, and one proposal whose heading is a whole sentence
# beginning with the word.  The heading is therefore a candidate, never a
# verdict: what decides is whether a table with the four columns follows it.
_FINDINGS_HEADING = re.compile(r"^##\s+Findings\b", re.IGNORECASE)
_SECTION_END = re.compile(r"^#{1,2}\s")
# A separator row is any cell made only of dashes and colons, e.g. `|---|:--|`.
_SEPARATOR_CELL = re.compile(r"^:?-{1,}:?$")

#: No findings table here.  The common case by a wide margin, and **not** an
#: error: most registered artifacts are guides, receipts and reports that never
#: had one, and a verification report that found nothing writes the word
#: "None." as prose instead of a table.  Zero rows, nothing to report.
NO_FINDINGS_TABLE = "no_findings_table"

#: A table follows a findings heading but does not carry the four columns the
#: admission scheme reads.  Distinct from :data:`NO_FINDINGS_TABLE` on purpose:
#: silently returning "no rows" for a table that plainly holds findings is
#: exactly the detectable-but-not-detected gap this whole check exists to close.
COLUMNS_UNREADABLE = "columns_unreadable"

#: A findings table was read.  ``rows`` may still be empty — a header with no
#: data rows under it is a legitimate, if unusual, way to say there are none.
PARSED = "parsed"


@dataclass(frozen=True)
class FindingRow:
    """One data row of a findings table, ready to fingerprint."""

    #: 1-based position among the table's data rows; the `n` of the producer key.
    row_number: int
    #: Every cell of the row, keyed by its column header exactly as written,
    #: trimmed but neither lowercased nor unescaped.  The `problem` text a
    #: reader recognizes comes from here; the fingerprint never does.
    cells: dict[str, str]
    #: The four fingerprinted values, trimmed and lowercased — the object
    #: `review_case_fingerprint` is given, and nothing else.
    normalized: dict[str, str]


@dataclass(frozen=True)
class FindingsTable:
    """The result of reading one document, whatever that reading found."""

    #: :data:`NO_FINDINGS_TABLE`, :data:`COLUMNS_UNREADABLE` or :data:`PARSED`.
    state: str
    rows: tuple[FindingRow, ...] = ()


def finding_producer_key(artifact_id: str, row_number: int) -> str:
    """Compose `<artifact_id>:finding-<n>`, the scheme's only spelling.

    Named here because this is the first place in `lineage/` that composes one
    at all — before this module the string was assembled by hand in whichever
    skill happened to be admitting, which is precisely how a scheme acquires a
    second spelling nobody notices.  A reader and a writer that disagree by one
    character would report every admitted row as unadmitted.
    """

    return f"{artifact_id}:finding-{row_number}"


def split_table_row(line: str) -> list[str]:
    """Split one Markdown table row on its unescaped pipes.

    ``\\|`` is a cell's content, not a boundary, and it is returned unchanged:
    the escape is part of the text that was fingerprinted at admission.  See
    this module's docstring for the measurement that settles that.
    """

    text = line.strip()
    if text.startswith("|"):
        text = text[1:]
    if text.endswith("|") and not text.endswith("\\|"):
        text = text[:-1]
    cells: list[str] = []
    current: list[str] = []
    index = 0
    while index < len(text):
        character = text[index]
        if character == "\\" and index + 1 < len(text) and text[index + 1] == "|":
            current.append("\\|")
            index += 2
            continue
        if character == "|":
            cells.append("".join(current))
            current = []
            index += 1
            continue
        current.append(character)
        index += 1
    cells.append("".join(current))
    return [cell.strip() for cell in cells]


def _is_separator(cells: list[str]) -> bool:
    return bool(cells) and all(_SEPARATOR_CELL.match(cell) for cell in cells)


def _column_positions(header: list[str]) -> dict[str, int] | None:
    """Map required fingerprint columns after rejecting every ambiguous header.

    Every heading, including an optional one, must be unique after trim/case
    normalization.  ``FindingRow.cells`` is a dictionary, so accepting an
    optional duplicate would silently overwrite its earlier physical cell even
    when all fingerprint columns remained unambiguous.  That is not a safe
    secondary contract: the whole table is unreadable instead.
    """

    lowered = [cell.strip().lower() for cell in header]
    if len(set(lowered)) != len(lowered):
        return None
    positions: dict[str, int] = {}
    for column in FINGERPRINTED_COLUMNS:
        matches = [index for index, value in enumerate(lowered) if value == column]
        if len(matches) != 1:
            return None
        positions[column] = matches[0]
    return positions


def parse_findings_table(text: str) -> FindingsTable:
    """Read the findings table out of one document's text.

    The search walks every `## Findings…` section and returns the first that
    holds a table with the four columns.  A document with no such section, or
    one whose section is prose, is :data:`NO_FINDINGS_TABLE` — the common case,
    and not a defect.
    """

    lines = text.splitlines()
    unreadable_seen = False
    for index, line in enumerate(lines):
        # `str.startswith` before the regex: this runs on every line of every
        # registered document on every `lint`, and all but a handful of those
        # lines cannot be a heading at all.  Measured over this repository's own
        # `docs/` — 99 documents, 1803 KiB — at 9.6 ms → 9.0 ms, a 7% saving.
        # Small, and kept because it is free and obvious rather than because it
        # is large.  A cheaper-looking substring pre-check on the whole text
        # before `splitlines` was measured too and **rejected**: it saved 1%,
        # because the word appears in the prose of 74 of those 99 documents.
        # The cost that remains is `splitlines`, not the matching.
        if not line.startswith("#") or not _FINDINGS_HEADING.match(line):
            continue
        table = _read_section_table(lines, index + 1)
        if table.state == PARSED:
            return table
        if table.state == COLUMNS_UNREADABLE:
            unreadable_seen = True
    return FindingsTable(
        state=COLUMNS_UNREADABLE if unreadable_seen else NO_FINDINGS_TABLE
    )


def _read_section_table(lines: list[str], start: int) -> FindingsTable:
    """Read the first Markdown table inside one findings section."""

    index = start
    while index < len(lines) and not _SECTION_END.match(lines[index]):
        if not lines[index].lstrip().startswith("|"):
            index += 1
            continue
        header = split_table_row(lines[index])
        if index + 1 >= len(lines) or not _is_separator(
            split_table_row(lines[index + 1])
        ):
            # A `|` line that is not a table header — a fenced example, a
            # continuation — is skipped rather than read as data.
            index += 1
            continue
        positions = _column_positions(header)
        if positions is None:
            return FindingsTable(state=COLUMNS_UNREADABLE)
        return FindingsTable(
            state=PARSED, rows=_read_rows(lines, index + 2, header, positions)
        )
    return FindingsTable(state=NO_FINDINGS_TABLE)


def _read_rows(
    lines: list[str], start: int, header: list[str], positions: dict[str, int]
) -> tuple[FindingRow, ...]:
    """Consume consecutive data rows, numbering them by position.

    A row too short to carry the four columns, or one whose four values are all
    empty, is counted but not returned: `| None. |` is a sentence someone wrote
    in a table, not an observation against code.  Counting it keeps the
    remaining row numbers equal to the document's own, which is what the
    producer keys on the graph were built from.
    """

    rows: list[FindingRow] = []
    row_number = 0
    index = start
    while index < len(lines) and lines[index].lstrip().startswith("|"):
        cells = split_table_row(lines[index])
        index += 1
        row_number += 1
        if len(cells) <= max(positions.values()):
            continue
        normalized = {
            column: cells[position].strip().lower()
            for column, position in positions.items()
        }
        if not any(normalized.values()):
            continue
        rows.append(
            FindingRow(
                row_number=row_number,
                cells=dict(zip(header, cells, strict=False)),
                normalized=normalized,
            )
        )
    return tuple(rows)
