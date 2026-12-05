"""Read the one exact committed operator act that continues a GLOBAL_GATE stop.

The act imports no verdict, spends the next existing delivery round under the
unchanged bound, and the next fresh verification must pass every global check;
it need not know why the gate failed. The two narrow kinds an earlier toolkit
wrote are read through the same common fields. No event file, accepted
verdict, or mutable lifecycle report is added, and discovery (`binding_acts`)
only names an act in a refusal's route, never admits one. The one exception is
``SCOPE_KEPT``: a `quality gates` NOT RUN whose gate file the act's exact
commit first adds keeps the blocked report's verdicts.
"""

from __future__ import annotations

import hashlib
import re
import subprocess
from pathlib import Path
from typing import Any, NoReturn

from tools import lifecycle_paths, report_preflight
from tools.pre_admission_report import selects_pre_admission_blocked_form

LABEL = "Global-gate resumption"
KIND = "global-gate-resumption-v1"
KINDS = (
    KIND,
    "resource-global-gate-resumption-v1",
    "report-readiness-global-gate-resumption-v1",
)
SCOPE = "same guide; all unverified cards; no imported verdicts"
SCOPE_KEPT = "same guide; dirty cards; verdicts kept for a gate declared after the stop"
GLOBAL_CHECKS = ("full regression", "quality gates", "holistic audit")


def reference(text: str) -> str | None:
    """Only one visible standalone metadata line can carry the act reference."""
    from tools.round_close import RoundCloseError

    values = [
        line.removeprefix(f"**{LABEL}:** ")
        for line in report_preflight._visible(text)
        if line.startswith(f"**{LABEL}:** ")
    ]
    if not values:
        return None
    if len(values) != 1 or re.fullmatch(r"`[^`\n]+\.md#RESUME-\d+`", values[0]) is None:
        raise RoundCloseError(
            "global-gate resumption: expected one exact operator act reference"
        )
    return values[0][1:-1]


def read(root: Path, ref: str) -> dict[str, Any]:
    """Validate the immutable act and the exact committed reports it names."""
    from tools import round_close as close

    root = root.resolve()

    def refuse(reason: str) -> NoReturn:
        raise close.RoundCloseError("global-gate resumption: " + reason)

    path, separator, identifier = ref.rpartition("#")
    if separator != "#" or re.fullmatch(r"RESUME-\d+", identifier) is None:
        refuse("expected an exact path#RESUME-nn")
    if (
        re.fullmatch(r"docs/(?:plumbrule/)?audits/operator-decisions-[^/]+\.md", path)
        is None
    ):
        refuse("act must be an exact operator-decisions audit path")
    physical_act, text = close._committed_text(root, path)
    head = close.git(root, "resumption/head", "rev-parse", "HEAD")
    first_write = close._adding_commit(root, head, physical_act)
    if (
        close._committed_blob(
            root,
            first_write,
            lifecycle_paths.committed_physical_path(root, first_write, physical_act),
            label="resumption/first-write",
        )
        != text.encode()
    ):
        refuse("operator act changed after its first committed write")
    sections = re.findall(
        rf"^## {re.escape(identifier)}\n(.*?)(?=^## |\Z)",
        "\n".join(report_preflight._visible(text)),
        re.MULTILINE | re.DOTALL,
    )
    if len(sections) != 1:
        refuse("missing or duplicate act heading")

    def field(label: str, *, quoted: bool = False) -> str:
        values: list[str] = re.findall(
            rf"^\*\*{re.escape(label)}:\*\* (.+)$", sections[0], re.MULTILINE
        )
        if len(values) != 1:
            refuse("missing or duplicate " + label)
        value = values[0]
        if quoted:
            if re.fullmatch(r"`[^`\n]+`", value) is None:
                refuse(label + " must be one backticked value")
            value = value[1:-1]
        return value

    kind = field("Kind")
    if kind not in KINDS:
        refuse("unsupported Global-gate resumption act kind")
    for label, expected in (("Status", ("approved",)), ("Scope", (SCOPE, SCOPE_KEPT))):
        if field(label) not in expected:
            refuse(label + " differs from the Global-gate resumption contract")
    kept = field("Scope") == SCOPE_KEPT
    named = field("Failed global checks", quoted=True).split(", ")
    if len(set(named)) != len(named) or set(named) - set(GLOBAL_CHECKS):
        refuse("Failed global checks must name distinct global checks")
    message = field("Operator message")
    if re.fullmatch(r"msg_[0-9a-f-]+ — \d{4}-\d\d-\d\dT[^ ]+ — .+", message) is None:
        refuse("Operator message needs the exact native item, timestamp and quote")
    guide = field("Guide", quoted=True)
    close._committed_text(root, guide)
    bound_text = field("Round bound")
    if re.fullmatch(r"[1-9]\d*", bound_text) is None:
        refuse("Round bound must be positive")
    record: dict[str, Any] = {
        "kind": kind,
        "decision": ref,
        "guide": close.canonical_ref(guide),
        "round_bound": int(bound_text),
        "failed_global_checks": tuple(c for c in GLOBAL_CHECKS if c in named),
        "kept_verdicts": kept,
    }
    report_text = blocked_commit = ""
    for label, key in (
        ("Blocked verification", "report"),
        ("Latest implementation", "implementation_report"),
    ):
        physical, current = close._committed_text(root, field(label, quoted=True))
        commit = field(label + " commit")
        digest = field(label + " SHA256")
        if (
            close.FULL_SHA.fullmatch(commit) is None
            or re.fullmatch(r"[0-9a-f]{64}", digest) is None
        ):
            refuse(label + " needs an exact commit and SHA256")
        close.git(
            root, "resumption/ancestry", "merge-base", "--is-ancestor", commit, "HEAD"
        )
        close.git(
            root,
            "resumption/act-order",
            "merge-base",
            "--is-ancestor",
            commit,
            first_write,
        )
        blob = close._committed_blob(
            root,
            commit,
            lifecycle_paths.committed_physical_path(root, commit, physical),
            label="resumption/artifact",
        )
        if hashlib.sha256(blob).hexdigest() != digest or blob != current.encode():
            refuse(label + " committed bytes differ")
        record[key] = close.canonical_ref(physical)
        if key == "report":
            report_text, blocked_commit = current, commit
    source = close.source_field(report_text)
    if len(source) != 3 or tuple(map(close.canonical_ref, source[:2])) != (
        record["guide"],
        record["implementation_report"],
    ):
        refuse("blocked report guide or latest implementation differs")
    order = close.DELIVERY_ROUND_FIELD.search(report_text)
    if order is None:
        refuse("blocked report has no delivery round")
    record["implementation_order"] = int(order[1])
    if kept:
        record["declared_gate_commit"] = _check_kept_verdicts(
            root, sections[0], report_text, blocked_commit, first_write
        )
    return record


ACT_PATTERNS = (
    "docs/audits/operator-decisions-*.md",
    "docs/plumbrule/audits/operator-decisions-*.md",
)


def binding_acts(root: Path, report: str) -> list[str]:
    """Every committed act `read` admits that binds ``report``'s path and digest.

    Only a refusal's `Next:` route reads this, to name the act to pass; it admits
    nothing, since a continuation still reads the one act its caller passes.
    """
    from tools import round_close as close

    blocked, refs = close.canonical_ref(report), []
    for path in close._tracked(root, *ACT_PATTERNS):
        text = lifecycle_paths.read_artifact(
            root, lifecycle_paths.physical_path(root, path), encoding="utf-8"
        )
        for identifier in re.findall(r"^## (RESUME-\d+)$", text, re.MULTILINE):
            ref = f"{path}#{identifier}"
            try:
                act = read(root, ref)
            except close.RoundCloseError:
                continue
            if act["report"] == blocked:
                refs.append(ref)
    return refs


def _check_kept_verdicts(
    root: Path, act: str, report: str, blocked: str, first_write: str
) -> str:
    """A kept-verdict act names a NOT RUN quality gate and the commit adding it."""
    from tools import round_close as close

    guard = report_preflight._guard()
    rows = [
        guard._cells(line)
        for line in report_preflight._section(
            report_preflight._visible(report), "## Global checks"
        )
        if line.startswith("|")
    ]
    if not any(row[:2] == ["quality gates", "NOT RUN"] for row in rows):
        raise close.RoundCloseError(
            "global-gate resumption: kept verdicts need quality gates NOT RUN; "
            "a FAIL keeps the wipe"
        )
    gate = re.findall(r"^\*\*Declared gate:\*\* `([^`\n]+)`$", act, re.MULTILINE)
    commit = re.findall(r"^\*\*Declared gate commit:\*\* (\S+)$", act, re.MULTILINE)

    def tracked(revision: str) -> bool:
        argv = ["git", "-C", str(root), "cat-file", "-e", f"{revision}:{gate[0]}"]
        return subprocess.run(argv, capture_output=True, check=False).returncode == 0

    if (
        len(gate) != 1
        or len(commit) != 1
        or close.FULL_SHA.fullmatch(commit[0]) is None
        or gate[0].startswith(("/", "-"))
        or ".." in Path(gate[0]).parts
        or tracked(blocked)
        or tracked(commit[0] + "^")
        or not tracked(commit[0])
    ):
        raise close.RoundCloseError(
            "global-gate resumption: kept verdicts need one Declared gate path "
            "that the exact Declared gate commit adds after the blocked report"
        )
    for earlier, later in ((blocked, commit[0]), (commit[0], first_write)):
        close.git(
            root, "resumption/gate-order", "merge-base", "--is-ancestor", earlier, later
        )
    return str(commit[0])


def report_errors(text: str, root: Path) -> list[str]:
    """Bind a resumed report to its act, the exact feedback and the next round.

    Which cards the attempt repairs is the phase contract's recovery set, never
    this reader's.
    """
    from tools import round_close as close

    root = root.resolve()
    try:
        ref = reference(text)
        source = close.source_field(text)
        if ref is None:
            if len(source) in (2, 3) and "-verify-report-" in source[-1]:
                _, feedback = close._committed_text(root, source[-1])
                feedback_sources = close.source_field(feedback)
                if (
                    feedback_sources
                    and close.canonical_ref(feedback_sources[0])
                    == close.canonical_ref(source[0])
                    and not selects_pre_admission_blocked_form(feedback)
                    and report_preflight.verification_global_checks(feedback)
                    != (True, True, True)
                ):
                    raise close.RoundCloseError(
                        "Global-gate-blocked feedback requires its exact Global-gate resumption"
                    )
            return []
        act = read(root, ref)
        if (
            len(source) not in (2, 3)
            or close.canonical_ref(source[0]) != act["guide"]
            or close.canonical_ref(source[-1]) != act["report"]
        ):
            raise close.RoundCloseError(
                "global-gate resumption: report must name the exact guide and blocked feedback"
            )
        if len(source) == 3:
            _, implementation = close._committed_text(root, source[1])
            if reference(implementation) != ref:
                raise close.RoundCloseError(
                    "global-gate resumption: verification and implementation must bind the same act"
                )
        order = close.DELIVERY_ROUND_FIELD.search(text)
        if order is None or (int(order[1]), int(order[2])) != (
            act["implementation_order"] + 1,
            act["round_bound"],
        ):
            raise close.RoundCloseError(
                "global-gate resumption: resumed report must spend the next existing delivery round"
            )
        return []
    except (OSError, ValueError, TypeError) as error:
        return [str(error)]
