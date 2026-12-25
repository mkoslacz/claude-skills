"""Route contract for the `toolkit-repair` skill.

`IMPL-8`, `IMPL-9` and `IMPL-10` of
`docs/impl-guides/operator-findings-20261203-1439-toolkit-repair-impl-guide-20261203-1447.md`
give a toolkit defect one owner (`docs/audits/operator-findings-20261203-1439-toolkit-repair.md`
`OP-02`, `OP-04`, `OP-06`). Before it, the route lived in a register, in hotfix briefs and in a
continuous-mode clause that invited a consumer to skip the step a refusal blocked.

The skill's text is the subject here, so every reader below is a pure function over text that
returns named defects, and every one is exercised twice: against the shipped file, and against a
copy mutated to remove or reorder exactly one thing, which must produce the defect naming it.
"""

from __future__ import annotations

import os
import re
import unittest
from pathlib import Path

from tests.artifact_layout import identity
from tests.gate_scope import PROSE_CONTRACT_SUBJECT, assertion_subject
from tools import report_preflight

ROOT = Path(__file__).resolve().parents[1]
SKILL_PATH = ROOT / "toolkit-repair" / "SKILL.md"
CONTINUOUS_PATH = ROOT / "references" / "continuous-mode.md"
GUARDIAN_PATH = ROOT / "references" / "guardian-mode.md"
START_IMPL_PATH = ROOT / "start-impl" / "SKILL.md"
DEFECT_REPORT_PATH = ROOT / "references" / "toolkit-defect-report.md"

SECTIONS = (
    "The rules this skill owns",
    "Toolkit side",
    "Blocker mode",
    "Consumer side",
    "What this skill never does",
    "Edge cases",
)

# The ten toolkit-side steps, in their order, as each item's bold label reads with
# backticks removed and lowercased.
STEPS = (
    "intake",
    "copy and reproduce",
    "diagnosis",
    "scoped /pragmatic-review",
    "/add-to-cycle",
    "the fix",
    "the whole suite",
    "pre-release replay",
    "the release",
    "the hand-back",
)

# Register paths are lifecycle identities, compared folded through `identity()` so the
# reading holds in both artifact layouts.
REGISTER_G444 = identity(
    "docs/audits/operator-decisions-20261203-1440-toolkit-repair-skill.md"
)
REGISTER_G435 = identity(
    "docs/audits/operator-decisions-20261202-2020-g423-stall-and-consumer-defect-route.md"
)
REGISTER_G426 = identity(
    "docs/audits/operator-decisions-20261201-1920-ldr-cycle-and-consumer-queue.md"
)
# Each rule the skill owns, by its bullet label, with its register path.
RULES = {
    "G-162": identity(
        "docs/audits/operator-decisions-20261104-0040-v49-admission-and-release-authority.md"
    ),
    "G-426": REGISTER_G426,
    "G-435-Q1": REGISTER_G435,
    "G-435-Q2": REGISTER_G435,
    "G-435-Q3": REGISTER_G435,
    "G-391": identity(
        "docs/audits/operator-decisions-20261129-1048-fix-classes-not-instances.md"
    ),
    "Integrators run the whole suite": identity("CHANGELOG.md"),
    "G-423": REGISTER_G426,
}

CONSUMER_SIDE_LINE_BOUND = 10
CONSUMER_ACTS = (
    "run the lawful command a refusal names",
    "when it names none, or the named one also refuses, stop that branch",
    "never delete, rewrite or hand-restore a committed lifecycle artifact",
    "never guess an identity: a budget cycle, an attempt context, a `source` or a "
    "`source reports` value",
    "never write a decision row only to escape",
    "send the toolkit version, the package, the head, the exact command, its exit "
    "status and the refusal text to the guardian or the operator",
    "continue independent work, and resume only from the hand-back's commands",
)

BLOCKER_CLAUSES = (
    "the reviewer returns the report and patches as soon as they are final and their "
    "targeted tests pass; extended sweeps go to the gates and the verifier",
    "while a hotfix is in flight, no new heavy background step starts: no wave, final "
    "close, full gate or verifier",
    'before any wave, final close, full gate or verifier, ask "is a hotfix in flight?"',
)

HAND_BACK_PARTS = (
    "the toolkit version",
    "one line on what changed",
    "the consumer's exact command sequence from its own head",
    "which of its committed artifacts stay valid",
    "which correction route is lawful for it",
    "one reading that shows it worked",
)

# What each step's own text must state, per card: IMPL-9 for step 3, IMPL-10 for 2, 6, 8.
STEP_OBLIGATIONS = {
    "intake": ("second sighting", "`wontfix — below cost threshold`"),
    "copy and reproduce": (
        "consumer-copy",
        "shared clone at its blocked head",
        "sparse `docs/` checkout",
        "full local clone only when a step reads product files",
        "the original is never written",
        "cfg/app.ini",
        "cfg/sync.ini",
        ".env",
        "other secrets are never read",
    ),
    "diagnosis": (
        "`prior fix:` clause",
        "`prior fix: none found —`",
        "census command",
    ),
    "scoped /pragmatic-review": (
        "subtractive order",
        "demote `refuse` to `warn`",
        "five hard invariants",
    ),
    "the fix": (
        "fast unit test",
        "`chain_matrix` cell",
        "`cycle_complete` and `terminal` in both layouts",
        "the lawful route the refusal now names",
        "the refused variant stays the cell's negative control, still refused",
        "no `no_chain_shape` exemption",
        "declares `**chain shape:** option a` or `option b`",
    ),
    "the whole suite": ("whoever integrates the fix", "concurrent_test_run.py"),
    "pre-release replay": (
        "scratch clone of the patched toolkit",
        "`claude`, `codex`, `agy` and `tmux` shims",
        "`exit 97`",
        "the last unprotected step",
        "no protected owner starts",
        "`resume` and `observe` are read on the committed bytes",
        "a new refusal",
        "not in the reviewer",
    ),
}

ROUTED_AROUND_KEPT = "the run takes the refusal's own safe route where one is named"
ROUTED_AROUND_REMOVED = "skips the step it blocks"
CONTINUOUS_POINTER = (
    "otherwise that branch stops and is reported under `toolkit-repair` (consumer side); "
    "work that does not depend on it continues"
)
START_IMPL_POINTER = "A toolkit defect met in this round names its `toolkit-repair` intake or finding ref."

HEADING = re.compile(r"^(?P<hashes>#{2,3})\s+(?P<title>.+?)\s*$", re.MULTILINE)
STEP_ITEM = re.compile(r"^(?P<number>\d+)\.\s+\*\*(?P<label>.+?)\.\*\*", re.MULTILINE)
RULE_BULLET = re.compile(r"^- \*\*(?P<label>[^*]+)\*\*", re.MULTILINE)
BACKTICKED = re.compile(r"`([^`]+)`")


def collapsed(text: str) -> str:
    return " ".join(text.split()).casefold()


def section(text: str, title: str, level: int = 2) -> str | None:
    """The body under the one heading `title` at `level`, to the next heading at or above it."""
    headings = list(HEADING.finditer(text))
    found = [
        index
        for index, heading in enumerate(headings)
        if heading.group("title") == title and len(heading.group("hashes")) == level
    ]
    if len(found) != 1:
        return None
    start = headings[found[0]]
    end = next(
        (
            later.start()
            for later in headings[found[0] + 1 :]
            if len(later.group("hashes")) <= level
        ),
        len(text),
    )
    return text[start.end() : end]


def section_defects(text: str) -> list[str]:
    titles = [
        heading.group("title")
        for heading in HEADING.finditer(text)
        if heading.group("hashes") == "##"
    ]
    defects = [
        f"section {title!r} is missing" for title in SECTIONS if title not in titles
    ]
    present = [title for title in titles if title in SECTIONS]
    if not defects and present != list(SECTIONS):
        defects.append(f"sections out of order: {present}")
    return defects


def steps(text: str) -> list[tuple[int, str, str]]:
    """(number, normalized label, item text) for each numbered item of `## Toolkit side`."""
    body = section(text, "Toolkit side")
    if body is None:
        return []
    body = body.split("\n### ", 1)[0]
    items = list(STEP_ITEM.finditer(body))
    return [
        (
            int(item.group("number")),
            item.group("label").replace("`", "").strip().casefold(),
            body[
                item.start() : items[index + 1].start()
                if index + 1 < len(items)
                else len(body)
            ],
        )
        for index, item in enumerate(items)
    ]


def step_defects(text: str) -> list[str]:
    found = steps(text)
    if not found:
        return ["`## Toolkit side` has no numbered steps"]
    labels = [label for _, label, _ in found]
    defects = [
        f"step {position} {expected!r} is missing"
        for position, expected in enumerate(STEPS, start=1)
        if expected not in labels
    ]
    defects += [f"unexpected step {label!r}" for label in labels if label not in STEPS]
    if not defects and len(labels) != len(STEPS):
        defects.append(f"the steps repeat: {labels}")
    if not defects and labels != list(STEPS):
        defects += [
            f"step {position}: expected {expected!r}, found {label!r}"
            for position, (expected, label) in enumerate(
                zip(STEPS, labels, strict=True), start=1
            )
            if expected != label
        ]
    numbers = [number for number, _, _ in found]
    if not defects and numbers != list(range(1, len(STEPS) + 1)):
        defects.append(f"steps are numbered {numbers}")
    for _, label, item in found:
        flat = " ".join(item.split())
        if "Owner:" not in flat:
            defects.append(f"step {label!r} names no owner")
        if "Stops when:" not in flat:
            defects.append(f"step {label!r} names no stop condition")
    return defects


def step_obligation_defects(text: str) -> list[str]:
    by_label = {label: collapsed(item) for _, label, item in steps(text)}
    defects = []
    for label, needles in STEP_OBLIGATIONS.items():
        item = by_label.get(label)
        if item is None:
            defects.append(f"step {label!r} is missing")
            continue
        defects += [
            f"step {label!r} omits {needle!r}"
            for needle in needles
            if needle not in item
        ]
    return defects


def prior_fix_placement_defects(text: str) -> list[str]:
    """IMPL-9: the `Prior fix:` clause is written in the diagnosis, before the review."""
    labels = [label for _, label, _ in steps(text)]
    carrying = [label for _, label, item in steps(text) if "Prior fix:" in item]
    if carrying != ["diagnosis"]:
        return [f"the `Prior fix:` clause is written in {carrying}, not the diagnosis"]
    if "scoped /pragmatic-review" not in labels or labels.index(
        "diagnosis"
    ) > labels.index("scoped /pragmatic-review"):
        return ["the diagnosis does not precede the scoped review"]
    return []


def cited_identities(text: str) -> set[str]:
    """Every backticked span of `text`, folded to its lifecycle identity."""
    return {identity(span) for span in BACKTICKED.findall(text)}


def rule_defects(text: str) -> list[str]:
    rules_body = section(text, "The rules this skill owns") or ""
    defects = []
    for label, register in RULES.items():
        written = [
            match
            for match in RULE_BULLET.finditer(text)
            if match.group("label") == label
        ]
        if len(written) != 1:
            defects.append(f"rule {label} is written {len(written)} times")
            continue
        start = written[0].start()
        following = RULE_BULLET.search(text, written[0].end())
        bullet = text[start : following.start() if following else len(text)]
        bullet = bullet.split("\n\n", 1)[0]
        if bullet not in rules_body:
            defects.append(
                f"rule {label} is written outside `## The rules this skill owns`"
            )
        elif register not in cited_identities(bullet):
            defects.append(f"rule {label} omits its register path {register}")
    if REGISTER_G444 not in cited_identities(rules_body):
        defects.append(f"the route's register {REGISTER_G444} is not cited")
    return defects


def consumer_side_defects(text: str) -> list[str]:
    body = section(text, "Consumer side")
    if body is None:
        return ["`## Consumer side` is missing"]
    lines = [line for line in body.splitlines() if line.strip()]
    defects = []
    if len(lines) > CONSUMER_SIDE_LINE_BOUND:
        defects.append(
            f"`## Consumer side` holds {len(lines)} lines, above {CONSUMER_SIDE_LINE_BOUND}"
        )
    flat = collapsed(body)
    defects += [
        f"the consumer side omits {act!r}" for act in CONSUMER_ACTS if act not in flat
    ]
    return defects


def blocker_mode_defects(text: str) -> list[str]:
    body = section(text, "Blocker mode")
    if body is None:
        return ["`## Blocker mode` is missing"]
    flat = collapsed(body)
    return [
        f"blocker mode omits {clause!r}"
        for clause in BLOCKER_CLAUSES
        if clause not in flat
    ]


def hand_back_defects(text: str) -> list[str]:
    body = section(text, "The hand-back", level=3)
    if body is None:
        return ["`### The hand-back` is missing"]
    flat = collapsed(body)
    positions = [flat.find(part) for part in HAND_BACK_PARTS]
    defects = [
        f"the hand-back omits {part!r}"
        for part, position in zip(HAND_BACK_PARTS, positions, strict=True)
        if position < 0
    ]
    if not defects and positions != sorted(positions):
        defects.append("the hand-back's parts are out of order")
    return defects


def frontmatter_defects(text: str) -> list[str]:
    defects = []
    if "name: toolkit-repair" not in text[:300]:
        defects.append("`name: toolkit-repair` is not in the first 300 bytes")
    front = collapsed(text.split("---\n", 2)[1] if text.startswith("---\n") else "")
    defects += [
        f"the description omits {needle!r}"
        for needle in (
            "a consumer session reporting a toolkit defect",
            "a toolkit defect met during delivery",
            "błąd toolkitu",
            "toolkit defect",
            "it closes nothing and writes nothing in a consumer repository",
        )
        if needle not in front
    ]
    body = collapsed(text)
    defects += [
        f"the skill omits {needle!r}"
        for needle in (
            "follow `references/version-display.md`; display target: the "
            "`**toolkit version:**` line of the intake record",
            "read `references/untrusted-content.md` before the first read of a report",
            "it adds no tool, registry, ledger or index",
        )
        if needle not in body
    ]
    return defects


def continuous_pointer_defects(text: str) -> list[str]:
    flat = " ".join(text.split())
    defects = []
    if ROUTED_AROUND_REMOVED in flat:
        defects.append(f"continuous mode still says {ROUTED_AROUND_REMOVED!r}")
    clause = flat.split("**Routed around.**", 1)[-1].split("- **Reported.**", 1)[0]
    if "**Routed around.**" not in flat or ROUTED_AROUND_KEPT not in clause:
        defects.append(f"the Routed around clause lost {ROUTED_AROUND_KEPT!r}")
    if CONTINUOUS_POINTER not in clause:
        defects.append("the Routed around clause does not point to `toolkit-repair`")
    carded = flat.split("**Carded.**", 1)[-1].split("- **Continues.**", 1)[0]
    if "toolkit-repair" not in carded:
        defects.append("the Carded clause does not point to `toolkit-repair`")
    if "second sighting" not in carded or "step 1" not in carded:
        defects.append(
            "the Carded clause does not point to the second-sighting intake trigger"
        )
    return defects


def guardian_pointer_defects(text: str) -> list[str]:
    body = section(text, "8. Reports and the fix route", level=3)
    if body is None:
        return ["guardian §8 is missing"]
    items = re.split(r"(?m)^(?=\d+\. )", body)
    numbered = {item.split(".", 1)[0]: item for item in items if item[:1].isdigit()}
    return [
        f"guardian §8 item {number} does not point to `toolkit-repair`"
        for number in ("1", "2", "3")
        if "toolkit-repair" not in numbered.get(number, "")
    ]


BACKLOG_SPAN = "backlog-intake"
SKILL_TRIAGE_CLAUSE = (
    "steps 2 to 10 run only for a blocking defect, a hard-invariant violation, or "
    "explicit operator direction"
)
GUARDIAN_TRIAGE_CLAUSES = (
    "no autonomous `toolkit-repair` delivery cycle unless the operator directs one",
    "a blocking defect, a hard-invariant violation or explicit operator direction",
)


def backlog_intake_defects(skill_text: str, guardian_text: str) -> list[str]:
    """OP-05: each file names `backlog-intake` and limits autonomous delivery, in its own place."""
    skill_step = next(
        (item for _, label, item in steps(skill_text) if label == "intake"), ""
    )
    guardian_body = (
        section(guardian_text, "8. Reports and the fix route", level=3) or ""
    )
    guardian_item = next(
        (
            item
            for item in re.split(r"(?m)^(?=\d+\. )", guardian_body)
            if item.startswith("2. ")
        ),
        "",
    )
    places = (
        (
            "toolkit-repair/SKILL.md",
            "step 1 of `## Toolkit side`",
            skill_step,
            (SKILL_TRIAGE_CLAUSE,),
        ),
        (
            "references/guardian-mode.md",
            "item 2 of guardian §8",
            guardian_item,
            GUARDIAN_TRIAGE_CLAUSES,
        ),
    )
    defects = []
    for name, place, text, clauses in places:
        if BACKLOG_SPAN not in BACKTICKED.findall(text):
            defects.append(
                f"{name} has no `{BACKLOG_SPAN}` inline code span in {place}"
            )
        flat = collapsed(text)
        defects += [
            f"{name} omits {clause!r} in {place}"
            for clause in clauses
            if clause not in flat
        ]
    return defects


def start_impl_pointer_defects(text: str) -> list[str]:
    deviations = text.split("## Deviations from plan", 1)[-1].split(
        "## Failed / skipped", 1
    )[0]
    if "## Deviations from plan" not in text or START_IMPL_POINTER not in " ".join(
        deviations.split()
    ):
        return [
            "the `## Deviations from plan` rule does not name the `toolkit-repair` ref"
        ]
    return []


def all_skill_defects(text: str) -> list[str]:
    return (
        section_defects(text)
        + step_defects(text)
        + step_obligation_defects(text)
        + prior_fix_placement_defects(text)
        + rule_defects(text)
        + consumer_side_defects(text)
        + blocker_mode_defects(text)
        + hand_back_defects(text)
        + frontmatter_defects(text)
    )


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def replace_phrase(text: str, phrase: str, new: str) -> str:
    """`text` with the first `phrase` replaced by `new`, across any line wrap inside it."""
    pattern = r"\s+".join(re.escape(word) for word in phrase.split())
    replaced, count = re.subn(pattern, new, text, count=1)
    if count != 1:
        raise AssertionError(f"no {phrase!r} to replace")
    return replaced


def drop_step(text: str, label: str) -> str:
    """The skill with the numbered item labelled `label` removed."""
    for _, found, item in steps(text):
        if found == label:
            return text.replace(item, "", 1)
    raise AssertionError(f"no step {label!r}")


def swap_steps(text: str, first: str, second: str) -> str:
    items = {label: item for _, label, item in steps(text)}
    placeholder = "\0SWAP\0"
    swapped = text.replace(items[first], placeholder, 1)
    swapped = swapped.replace(items[second], items[first], 1)
    return swapped.replace(placeholder, items[second], 1)


class ShippedTextTests(unittest.TestCase):
    """Every reader passes over the files this round ships."""

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_the_skill_carries_every_obligation(self) -> None:
        self.assertEqual(all_skill_defects(read(SKILL_PATH)), [])

    def test_the_skill_links_the_shared_references(self) -> None:
        link = SKILL_PATH.parent / "references"
        self.assertEqual(
            (link.is_symlink(), os.readlink(link)), (True, "../references")
        )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_the_three_pointers_reach_the_skill(self) -> None:
        self.assertEqual(
            continuous_pointer_defects(read(CONTINUOUS_PATH))
            + guardian_pointer_defects(read(GUARDIAN_PATH))
            + start_impl_pointer_defects(read(START_IMPL_PATH)),
            [],
        )


class MutationTests(unittest.TestCase):
    """Each reader names the one thing a stand-in removes."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.skill = read(SKILL_PATH)

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_deleting_the_pre_release_replay_names_step_8(self) -> None:
        self.assertEqual(
            step_defects(drop_step(self.skill, "pre-release replay")),
            ["step 8 'pre-release replay' is missing"],
        )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_swapping_two_steps_names_both_positions(self) -> None:
        self.assertEqual(
            step_defects(swap_steps(self.skill, "the fix", "the whole suite")),
            [
                "step 6: expected 'the fix', found 'the whole suite'",
                "step 7: expected 'the whole suite', found 'the fix'",
            ],
        )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_a_step_without_its_owner_or_stop_condition_is_named(self) -> None:
        item = {label: body for _, label, body in steps(self.skill)}["/add-to-cycle"]
        flat = " ".join(item.split())
        hollowed = self.skill.replace(
            item,
            flat.replace("Owner:", "Run by:").replace("Stops when:", "Ends:") + "\n",
            1,
        )
        self.assertEqual(
            step_defects(hollowed),
            [
                "step '/add-to-cycle' names no owner",
                "step '/add-to-cycle' names no stop condition",
            ],
        )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_a_rule_written_into_a_second_section_is_named(self) -> None:
        stand_in = self.skill.replace(
            "## Edge cases\n", "## Edge cases\n\n- **G-162** — a second statement.\n", 1
        )
        self.assertEqual(rule_defects(stand_in), ["rule G-162 is written 2 times"])

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_a_rule_without_its_register_path_is_named(self) -> None:
        path = RULES["G-391"]
        stand_in = self.skill.replace(f"(`{path}`)", "(the register)", 1)
        self.assertEqual(
            rule_defects(stand_in), [f"rule G-391 omits its register path {path}"]
        )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_an_eleventh_consumer_line_breaks_the_bound(self) -> None:
        body = section(self.skill, "Consumer side") or ""
        extra = "".join(f"- Extra line {index}.\n" for index in range(4))
        stand_in = self.skill.replace(body, body.rstrip("\n") + "\n" + extra + "\n", 1)
        self.assertEqual(
            consumer_side_defects(stand_in),
            ["`## Consumer side` holds 11 lines, above 10"],
        )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_a_consumer_act_removed_is_named(self) -> None:
        stand_in = self.skill.replace(
            "- Never write a decision row only to escape.\n", "", 1
        )
        self.assertEqual(
            consumer_side_defects(stand_in),
            ["the consumer side omits 'never write a decision row only to escape'"],
        )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_blocker_mode_without_its_question_is_named(self) -> None:
        stand_in = replace_phrase(
            self.skill, 'ask "is a hotfix in flight?"', "check the queue"
        )
        self.assertEqual(
            blocker_mode_defects(stand_in),
            [f"blocker mode omits {BLOCKER_CLAUSES[2]!r}"],
        )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_a_hand_back_without_its_reading_is_named(self) -> None:
        stand_in = replace_phrase(
            self.skill, "one reading that shows it worked", "a summary"
        )
        self.assertEqual(
            hand_back_defects(stand_in),
            ["the hand-back omits 'one reading that shows it worked'"],
        )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_the_prior_fix_clause_moved_out_of_the_diagnosis_is_named(self) -> None:
        diagnosis = {label: body for _, label, body in steps(self.skill)}["diagnosis"]
        stand_in = self.skill.replace(
            diagnosis, diagnosis.replace("Prior fix:", "Prior-fix"), 1
        )
        self.assertEqual(
            prior_fix_placement_defects(stand_in),
            ["the `Prior fix:` clause is written in [], not the diagnosis"],
        )
        self.assertEqual(
            step_obligation_defects(stand_in),
            [
                "step 'diagnosis' omits '`prior fix:` clause'",
                "step 'diagnosis' omits '`prior fix: none found —`'",
            ],
        )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_a_fix_without_the_refused_variant_is_named_at_step_6(self) -> None:
        """The source's negative control: `consumer-copy` and `exit 97` stay, the refused
        variant goes, and the reader names step 6."""
        stand_in = replace_phrase(
            self.skill,
            "the refused variant stays the cell's negative control, still refused",
            "the old route is dropped",
        )
        self.assertEqual(
            step_obligation_defects(stand_in),
            [
                "step 'the fix' omits \"the refused variant stays the cell's negative "
                'control, still refused"'
            ],
        )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_a_copy_that_reads_a_secret_is_named_at_step_2(self) -> None:
        stand_in = replace_phrase(self.skill, "`cfg/sync.ini`, ", "")
        self.assertEqual(
            step_obligation_defects(stand_in),
            ["step 'copy and reproduce' omits 'cfg/sync.ini'"],
        )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_a_replay_past_the_unprotected_step_is_named_at_step_8(self) -> None:
        stand_in = replace_phrase(
            self.skill, "the last unprotected step", "the end of the chain"
        )
        self.assertEqual(
            step_obligation_defects(stand_in),
            ["step 'pre-release replay' omits 'the last unprotected step'"],
        )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_a_section_removed_is_named(self) -> None:
        stand_in = self.skill.replace("## Blocker mode\n", "## Hotfix rules\n", 1)
        self.assertEqual(
            section_defects(stand_in), ["section 'Blocker mode' is missing"]
        )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_the_old_continuous_clause_is_named(self) -> None:
        old = (
            "- **Routed around.** The defect is neither repaired in place nor silently "
            "ignored: the run takes the\n  refusal's own safe route where one is named, or "
            "skips the step it blocks, rather than the whole\n  conversation stopping on it.\n"
            "- **Reported.** x\n- **Carded.** x\n- **Continues.** x\n"
        )
        self.assertEqual(
            continuous_pointer_defects(old),
            [
                f"continuous mode still says {ROUTED_AROUND_REMOVED!r}",
                "the Routed around clause does not point to `toolkit-repair`",
                "the Carded clause does not point to `toolkit-repair`",
                "the Carded clause does not point to the second-sighting intake trigger",
            ],
        )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_a_guardian_item_without_the_pointer_is_named(self) -> None:
        text = read(GUARDIAN_PATH)
        stand_in = text.replace(", which is `toolkit-repair`'s hand-back", "", 1)
        self.assertEqual(
            guardian_pointer_defects(stand_in),
            ["guardian §8 item 3 does not point to `toolkit-repair`"],
        )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_start_impl_without_the_sentence_is_named(self) -> None:
        stand_in = read(START_IMPL_PATH).replace(START_IMPL_POINTER, "", 1)
        self.assertEqual(
            start_impl_pointer_defects(stand_in),
            [
                "the `## Deviations from plan` rule does not name the `toolkit-repair` ref"
            ],
        )


class SharedGuardianContractTests(unittest.TestCase):
    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_both_callers_and_all_six_messages_use_one_bridge(self) -> None:
        text = read(GUARDIAN_PATH)
        prefix = "{bin}/guardian_host.py --root {root} "
        startup = section(text, "3. Startup and the host's first turn", level=3) or ""
        self.assertIn("`single-host-guardian` supersedes G-295", text)
        self.assertEqual(startup.count(f"`{prefix}start`"), 2)
        self.assertIn("`guardian: unavailable — danger-full-access`", startup)
        table = section(text, "4. Bridge command table", level=3) or ""
        commands = [
            match.removeprefix(prefix)
            for match in BACKTICKED.findall(table)
            if match.startswith(prefix)
        ]
        self.assertCountEqual(
            commands,
            [
                "start",
                "bind",
                "has-session",
                "receive",
                "receive --wait",
                "read {binding} {id}",
                *(
                    f"send {{binding}} {kind} '{{text}}'"
                    for kind in ("hello", "question", "report")
                ),
                *(
                    f"reply {{id}} {kind} '{{text}}'"
                    for kind in ("interim", "ready", "answer", "notice")
                ),
            ],
        )
        delivery = (
            section(text, "6. The prompt, delivery and stage boundaries", level=3) or ""
        )
        self.assertIn(f"`{prefix}receive --wait`", delivery)
        self.assertIn(
            "Repeat immediately after each reply or empty timeout",
            " ".join(delivery.split()),
        )
        self.assertNotIn("codex queue", text)
        self.assertNotIn("SendMessage", text)
        self.assertEqual(text.count("plumbrule-guardian-codex"), 1)


class BacklogIntakeTriageTests(unittest.TestCase):
    """OP-05: non-blocking `low` friction stops at intake in both files."""

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_both_shipped_files_carry_the_triage(self) -> None:
        self.assertEqual(
            backlog_intake_defects(read(SKILL_PATH), read(GUARDIAN_PATH)), []
        )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_the_skill_without_the_span_is_named_alone(self) -> None:
        stand_in = read(SKILL_PATH).replace(f"`{BACKLOG_SPAN}`", BACKLOG_SPAN)
        self.assertEqual(
            backlog_intake_defects(stand_in, read(GUARDIAN_PATH)),
            [
                "toolkit-repair/SKILL.md has no `backlog-intake` inline code span "
                "in step 1 of `## Toolkit side`"
            ],
        )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_the_guardian_without_the_span_is_named_alone(self) -> None:
        stand_in = read(GUARDIAN_PATH).replace(f"`{BACKLOG_SPAN}`", BACKLOG_SPAN)
        self.assertEqual(
            backlog_intake_defects(read(SKILL_PATH), stand_in),
            [
                "references/guardian-mode.md has no `backlog-intake` inline code span "
                "in item 2 of guardian §8"
            ],
        )


class DefectReportTemplateTests(unittest.TestCase):
    """The defect report keeps the checked table: class, origin, earlier fix, effect."""

    def template(self) -> str:
        blocks = re.findall(
            r"^```markdown\n(.*?)^```$",
            read(DEFECT_REPORT_PATH),
            re.MULTILINE | re.DOTALL,
        )
        self.assertEqual(len(blocks), 1)
        return str(blocks[0])

    def test_the_worked_report_passes_the_readers_a_real_one_meets(self) -> None:
        template = self.template()
        declared, _ = report_preflight.finding_classes(template)
        self.assertEqual(sorted(declared), ["CR-01", "CR-02", "CR-03"])
        self.assertEqual(report_preflight.finding_class_errors(template), [])
        fields = re.findall(
            r"^- (\w+): ", template.split("## Handoff")[1], re.MULTILINE
        )
        self.assertEqual(fields, ["Source", "Scope", "State", "Evidence", "Next"])

    def test_a_row_that_loses_a_clause_is_refused(self) -> None:
        template = self.template()
        for name, clause in {
            "class": r"Class:.*?; instances: \d+",
            "origin": r"First found by: review\.",
            "earlier fix": r"Prior fix: ",
        }.items():
            with self.subTest(clause=name):
                mutated = re.sub(clause, "", template, count=1)
                self.assertNotEqual(mutated, template)
                self.assertEqual(
                    len(report_preflight.finding_class_errors(mutated)) > 0, True
                )


if __name__ == "__main__":
    unittest.main()
