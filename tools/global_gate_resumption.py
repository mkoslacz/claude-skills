"""Read the one exact committed operator act that continues a GLOBAL_GATE stop.

The act imports no verdict, spends the next existing delivery round under the
unchanged bound, and the next fresh verification must pass every global check;
it need not know why the gate failed. The two narrow kinds an earlier toolkit
wrote are read through the same common fields. No event file, accepted
verdict, or mutable lifecycle report is added, and discovery (`binding_acts`)
only names an act in a refusal's route, never admits one. The one exception is
``SCOPE_KEPT``: a `quality gates` NOT RUN whose gate file the act's exact
commit first adds keeps the blocked report's verdicts.

A stop before any verification of the attempt (`pre-verify-global-gate-resumption`)
has no blocked report: the same act binds the committed terminal ledger that
recorded the stop instead, and its record carries ``report: None``.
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
BLOCKED_LABEL = "Blocked verification"
LEDGER_LABEL = "Blocked terminal ledger"
PRE_VERIFY = "none — pre-verify stop"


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


ACT_PATH = r"docs/(?:plumbrule/)?audits/operator-decisions-[^/]+\.md"


def _act_sections(text: str, identifier: str) -> list[str]:
    """Every visible section under exactly `## <identifier>`, up to the next `## `."""
    return re.findall(
        rf"^## {re.escape(identifier)}\n(.*?)(?=^## |\Z)",
        "\n".join(report_preflight._visible(text)),
        re.MULTILINE | re.DOTALL,
    )


def _field_values(section: str, label: str) -> list[str]:
    """Every value of one standalone `**label:** value` line of an act section."""
    return re.findall(rf"^\*\*{re.escape(label)}:\*\* (.+)$", section, re.MULTILINE)


def pre_verify_stopped_implementation(root: Path, ref: str) -> str | None:
    """The canonical report a pre-verify act names, for display only, never admission.

    `read` validates the act for `resume`. This reads the act's one canonical
    `## RESUME-nn` section: its one backticked `Latest implementation`, with no
    `Blocked verification` but `PRE_VERIFY`, plain or backticked. Any other shape,
    an unreadable act or a malformed reference is `None`.
    """
    from tools.round_close import canonical_ref

    path, _, identifier = ref.rpartition("#")
    if re.fullmatch(r"RESUME-\d+", identifier) is None or not re.fullmatch(
        ACT_PATH, path
    ):
        return None
    try:
        text = lifecycle_paths.read_artifact(
            root, lifecycle_paths.physical_path(root, path), encoding="utf-8"
        )
    except (OSError, UnicodeError, ValueError):
        return None
    sections = _act_sections(text, identifier)
    if len(sections) != 1:
        return None
    latest = _field_values(sections[0], "Latest implementation")
    blocked = _field_values(sections[0], BLOCKED_LABEL)
    if (
        len(latest) != 1
        or re.fullmatch(r"`[^`\n]+`", latest[0]) is None
        or blocked not in ([], [PRE_VERIFY], [f"`{PRE_VERIFY}`"])
    ):
        return None
    return canonical_ref(latest[0][1:-1])


def read(root: Path, ref: str) -> dict[str, Any]:
    """Validate the immutable act and the exact committed reports it names."""
    from tools import round_close as close

    root = root.resolve()

    def refuse(reason: str) -> NoReturn:
        raise close.RoundCloseError("global-gate resumption: " + reason)

    path, separator, identifier = ref.rpartition("#")
    if separator != "#" or re.fullmatch(r"RESUME-\d+", identifier) is None:
        refuse("expected an exact path#RESUME-nn")
    if re.fullmatch(ACT_PATH, path) is None:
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
    sections = _act_sections(text, identifier)
    if len(sections) != 1:
        refuse("missing or duplicate act heading")

    def field(label: str, *, quoted: bool = False) -> str:
        values = _field_values(sections[0], label)
        if len(values) != 1:
            refuse("missing or duplicate " + label)
        value = values[0]
        if quoted:
            if re.fullmatch(r"`[^`\n]+`", value) is None:
                refuse(label + " must be one backticked value")
            value = value[1:-1]
        return value

    def stated(label: str) -> bool:
        return (
            re.search(rf"^\*\*{re.escape(label)}:\*\* ", sections[0], re.M) is not None
        )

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
    # A pre-verify stop names no blocked report, or exactly `PRE_VERIFY`.
    pre_verify = not stated(BLOCKED_LABEL) or field(BLOCKED_LABEL).strip("`") == (
        PRE_VERIFY
    )
    if pre_verify != stated(LEDGER_LABEL):
        refuse(
            f"an act binds a {BLOCKED_LABEL} report or, for a pre-verify stop "
            f"alone, its {LEDGER_LABEL}"
        )
    if pre_verify and kept:
        refuse("a pre-verify stop has no verdicts to keep")
    texts: dict[str, str] = {}
    report_text = blocked_commit = ""
    for label, key in (
        (LEDGER_LABEL, "ledger") if pre_verify else (BLOCKED_LABEL, "report"),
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
        texts[key] = current
        if key == "report":
            report_text, blocked_commit = current, commit
    if pre_verify:
        record["report"] = None
        _check_terminal_ledger(
            root, texts["ledger"], texts["implementation_report"], record
        )
        return record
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


def _check_terminal_ledger(
    root: Path, ledger: str, implementation: str, record: dict[str, Any]
) -> None:
    """A pre-verify stop is read from the frozen handover its terminal ledger keeps.

    The ledger must record the global-gate stop of exactly this attempt, awaiting
    its verification, and no verification of the attempt may be committed. The
    blocked implementation's own feedback and round are added to ``record``.
    """
    from tools import round_close as close

    def refuse(reason: str) -> NoReturn:
        raise close.RoundCloseError(f"global-gate resumption: {LEDGER_LABEL} {reason}")

    def recorded(label: str) -> str | None:
        values = [
            line.partition(": ")[2]
            for line in ledger.splitlines()
            if line.startswith(label + ": ")
        ]
        return values[0] if len(values) == 1 else None

    for label, expected in (
        ("stop_reason", "global gate"),
        ("phase_at_stop", "verify"),
    ):
        if recorded(label) != expected:
            refuse(f"must record `{label}: {expected}` exactly once")
    source = close.source_field(implementation)
    order = close.DELIVERY_ROUND_FIELD.search(implementation)
    # A guide's first attempt names chain head `none`.
    if (
        len(source) != 2
        or close.canonical_ref(source[0]) != record["guide"]
        or not ("-verify-report-" in source[1] or source[1] == "none")
        or order is None
    ):
        refuse(
            "binds an implementation that names no guide, verification-chain "
            "head and delivery round"
        )
    record["feedback"] = close.canonical_ref(source[1])
    record["implementation_order"] = int(order[1])
    if (
        close.canonical_ref(recorded("latest_impl_report") or "")
        != record["implementation_report"]
        or close.canonical_ref(recorded("verification_chain_head") or "")
        != record["feedback"]
        or recorded("failed_global_checks") != ", ".join(record["failed_global_checks"])
    ):
        refuse("records another attempt, chain head or failed global checks")
    for candidate in close._tracked(root, *close.VERIFICATION_REPORT_PATTERNS):
        verified = close.source_field(
            lifecycle_paths.read_artifact(
                root, lifecycle_paths.physical_path(root, candidate), encoding="utf-8"
            )
        )
        if (
            len(verified) == 3
            and close.canonical_ref(verified[1]) == record["implementation_report"]
        ):
            refuse(
                f"follows a verification verdict for the blocked attempt: {candidate}"
            )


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
            or close.canonical_ref(source[-1]) != (act["report"] or act["feedback"])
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
