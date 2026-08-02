"""Behavioural evaluation tier for the installed skills.

The contract tests prove parser mechanics and literal wiring. This module measures four
*objective* properties of what the skills would actually do when invoked, across the five
skill families named in `docs/audits/latest-changes-review-20260802-2226.md#LCR-03`:
review, delivery, experience (UX/product/legal/conversion), design, and memory.

1. **Routing** — does the right skill claim a task brief, and do siblings stay out of it?
2. **Required evidence** — does the context a skill reads carry the lifecycle evidence the
   guard enforces: stable-ID rows the guard registers, the five-field `## Handoff`, and an
   outcome vocabulary equal to the guard's own allowed sets?
3. **Context cost** — what does one invocation of a family member cost in bytes, counting
   `SKILL.md` plus every reference it names on the mandatory path?
4. **Omission** — does every source finding survive the hop from review report to guide to
   implementation report to verification, and does dropping one show up as still open?

Boundary — read this before quoting the tier as evidence
--------------------------------------------------------
This tier **cannot** judge whether a review finds the right defects, whether a card is
well scoped, or whether a report is useful to a human. Those need a model in the loop and
a human-scored golden set; none exists here. What is measured is *structural fitness*:
routing separation between descriptions, presence of the evidence the guard enforces,
per-invocation byte cost, and mechanical retention of finding identity across roles. A
green run means the skills are wired to produce checkable artifacts, not that the content
of those artifacts is any good. Overstating that would be worse than having no tier.

Design family: `design-prototype` is covered here for routing and context cost only. Its
output behaviour is covered by its own Node suite; duplicating it here would add cost
without adding evidence. The gap is declared in `families.json`, not skipped silently.

The routing matcher (deterministic, documented, no model)
--------------------------------------------------------
- The corpus is the `description:` frontmatter of every installed skill — the same text a
  runtime uses to choose a skill.
- Tokens are Unicode word runs of at least three characters, lowercased. Polish briefs
  therefore tokenize the same way English ones do.
- A token's weight is `1 / (number of skill descriptions containing it)`. A word every
  description carries ("review") is nearly free; a distinctive one ("funnel", "vault",
  "figma") dominates. This is inverse document frequency over 18 documents, computed in
  the test — no vocabulary is hardcoded.
- A skill's score for a brief is the sum of the weights of the distinct brief tokens its
  description contains. Ranking is by score descending, then skill name, so ties are
  deterministic.
- A skill **claims** a brief when its score is at least `claim_threshold` (0.5) of the top
  score: within a factor of two of the winner is the regime where the choice is a coin
  flip rather than a clear win. Ranking second with a quarter of the winner's score is
  normal topical overlap, not a false positive.
- A brief may declare several expected owners when the ambiguity is genuine; that is an
  explicit per-brief allowance, never a relaxation of the whole assertion.

The mandatory-path rule for context cost
----------------------------------------
A reference named in `SKILL.md` counts toward the invocation cost unless every mention of
it is conditional. A mention is conditional when its sentence, its list lead-in, or its
nearest preceding heading contains a condition marker (`if`, `unless`, `only`, `optional`,
`when`, `skip`, `may`, ...). The rule is deliberately conservative — an unmarked mention
counts — so the measured figure is an upper bound on the mandatory path, and a default
full-area run (which does read every area file) is counted honestly.
"""

from __future__ import annotations

import ast
import importlib.util
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
from types import ModuleType
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures" / "skill-behaviour"
REFERENCES = ROOT / "references"

WORD = re.compile(r"\w+", re.UNICODE)
REFERENCE = re.compile(r"references/([A-Za-z0-9_.-]+\.md)")
HEADING = re.compile(r"^##\s+\S.*$")
CARD_SHAPE = re.compile(r"^###\s+\S.*$")
LIST_ITEM = re.compile(r"^([-*]|\d+\.)\s")
ID_TOKEN = re.compile(r"\b([A-Z]{2,8})-(nn|NN|\d{1,3})\b")
BACKTICKED = re.compile(r"`([^`]+)`")
MINIMUM_TOKEN = 3
CONDITION_MARKERS = frozenset(
    {
        "if",
        "unless",
        "only",
        "optional",
        "optionally",
        "when",
        "whenever",
        "skip",
        "needed",
        "demand",
        "may",
    }
)


def load_guard() -> ModuleType:
    path = REFERENCES / "finding_guard.py"
    spec = importlib.util.spec_from_file_location("finding_guard_behaviour", path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


GUARD = load_guard()


def load_fixture(name: str) -> dict:
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def skill_files() -> dict[str, Path]:
    return {path.parent.name: path for path in sorted(ROOT.glob("*/SKILL.md"))}


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def frontmatter_description(text: str) -> str:
    """The `description:` value, folded block or single line."""
    if not text.startswith("---\n"):
        return ""
    front = text.split("---\n", 2)[1]
    lines = front.splitlines()
    start = next(
        (i for i, line in enumerate(lines) if line.startswith("description:")), None
    )
    if start is None:
        return ""
    head = lines[start].split("description:", 1)[1].strip()
    collected = [] if head in {">", "|", ">-", "|-"} else [head]
    for line in lines[start + 1 :]:
        if re.match(r"^[A-Za-z_-]+:", line):
            break
        collected.append(line.strip())
    return " ".join(collected)


def tokens(text: str) -> set[str]:
    """Ranking tokens: short words carry no routing signal and are dropped."""
    return {
        token
        for token in WORD.findall(text.lower())
        if len(token) >= MINIMUM_TOKEN and not token.isdigit()
    }


def all_words(text: str) -> set[str]:
    """Every word, length included: the condition markers contain `if`."""
    return set(WORD.findall(text.lower()))


def rank_skills(brief: str, corpus: dict[str, set[str]]) -> list[tuple[str, float]]:
    """Skills ranked by inverse-description-frequency overlap with the brief."""
    frequency: dict[str, int] = {}
    for words in corpus.values():
        for word in words:
            frequency[word] = frequency.get(word, 0) + 1
    brief_tokens = tokens(brief)
    scored = [
        (skill, sum(1.0 / frequency[word] for word in brief_tokens & words))
        for skill, words in corpus.items()
    ]
    scored.sort(key=lambda item: (-item[1], item[0]))
    return scored


def blocks(text: str) -> list[tuple[str, str, str]]:
    """(nearest heading, list lead-in, joined block) for every block of the body."""
    body = text.split("---\n", 2)[2] if text.startswith("---\n") else text
    collected: list[tuple[str, str, str]] = []
    heading = ""
    lead_in = ""
    current: list[str] = []

    def flush() -> None:
        nonlocal current
        if current:
            collected.append((heading, lead_in, " ".join(current)))
            current = []

    for raw in body.splitlines():
        line = raw.strip()
        if not line:
            flush()
            continue
        if line.startswith("#"):
            flush()
            heading, lead_in = line, ""
            continue
        if LIST_ITEM.match(line):
            if current and not LIST_ITEM.match(current[0]):
                joined = " ".join(current)
                if joined.endswith(":"):
                    lead_in = joined
            flush()
            current = [line]
            continue
        current.append(line)
    flush()
    return collected


def mandatory_references(text: str) -> set[str]:
    """Reference file names read on the non-conditional path (see module docstring)."""
    unconditional: set[str] = set()
    conditional: set[str] = set()
    for heading, lead_in, block in blocks(text):
        for sentence in re.split(r"(?<=[.!?])\s+", block):
            names = set(REFERENCE.findall(sentence))
            if not names:
                continue
            context = all_words(f"{heading} {lead_in} {sentence}")
            target = conditional if context & CONDITION_MARKERS else unconditional
            target |= names
    return unconditional


def invocation_files(skill: str) -> list[Path]:
    path = skill_files()[skill]
    files = [path]
    files.extend(
        REFERENCES / name
        for name in sorted(mandatory_references(read(path)))
        if (REFERENCES / name).is_file()
    )
    return files


def invocation_bytes(skill: str) -> int:
    return sum(len(path.read_bytes()) for path in invocation_files(skill))


def invocation_text(skill: str) -> str:
    return "\n".join(read(path) for path in invocation_files(skill))


def normalize_placeholders(line: str) -> str:
    """`### IMPL-{NR}: {Title}` and `CR-nn` become the concrete IDs a parser sees."""
    return re.sub(r"\b([A-Z]{2,8})-(?:nn|NN|\{[^}]*\})", r"\1-01", line)


def documented_shapes(text: str) -> list[str]:
    """Section and card headings a skill documents, placeholders resolved.

    Both shapes carry lifecycle identity: a `## ` heading opens a table the guard reads,
    and a `### IMPL-nn:` heading is what creates card identity in the first place.
    """
    seen: dict[str, None] = {}
    for line in text.splitlines():
        stripped = line.strip()
        if HEADING.match(stripped) or CARD_SHAPE.match(stripped):
            seen.setdefault(normalize_placeholders(stripped), None)
    return list(seen)


def section(text: str, heading: str) -> list[str]:
    lines = text.splitlines()
    start = next(
        (i for i, line in enumerate(lines) if line.strip() == heading.strip()), None
    )
    if start is None:
        return []
    end = next(
        (i for i in range(start + 1, len(lines)) if lines[i].strip().startswith("## ")),
        len(lines),
    )
    return lines[start + 1 : end]


def documented_ids(text: str) -> list[str]:
    """Stable IDs a skill documents, with `nn` placeholders normalized to `01`."""
    found: dict[str, None] = {}
    for prefix, suffix in ID_TOKEN.findall(text):
        normalized = f"{prefix}-01" if suffix.lower() == "nn" else f"{prefix}-{suffix}"
        if GUARD.FINDING_ID.fullmatch(normalized) or GUARD.CARD_ID.fullmatch(
            normalized
        ):
            found.setdefault(normalized, None)
    return list(found)


def guard_outcome_vocabularies() -> dict[str, frozenset[str]]:
    """The guard's own allowed outcome sets, read from its source, never copied.

    `parse_artifact` calls `_parse_outcomes(lines, artifact, heading, allowed)` once per
    outcome table. Reading the two literals through the AST keeps this test honest: if the
    guard's vocabulary changes, the expectation changes with it instead of drifting.
    """
    tree = ast.parse(read(REFERENCES / "finding_guard.py"))
    found: dict[str, frozenset[str]] = {}
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        if getattr(node.func, "id", "") != "_parse_outcomes" or len(node.args) < 4:
            continue
        heading, allowed = node.args[2], node.args[3]
        if not isinstance(heading, ast.Constant) or not isinstance(allowed, ast.Set):
            continue
        found[str(heading.value)] = frozenset(
            str(element.value)
            for element in allowed.elts
            if isinstance(element, ast.Constant)
        )
    return found


OUTCOME_VOCABULARIES = guard_outcome_vocabularies()


def documented_outcomes(text: str, heading: str) -> set[str]:
    """Outcome words a skill documents under one lifecycle table heading.

    Two documented shapes carry the vocabulary: the example table rows (second cell of a
    row whose first cell is a card ref) and the `Allowed outcomes:` sentence that follows
    the table. Both are parsed, never assumed.
    """
    found: set[str] = set()
    for line in section(text, heading):
        stripped = line.strip()
        if stripped.startswith("|"):
            cells = [cell.strip() for cell in stripped.strip("|").split("|")]
            if len(cells) >= 2 and GUARD.PLAIN_REF.search(cells[0]):
                found.add(cells[1].strip("` ").lower())
        if "allowed" in stripped.lower() and "outcome" in stripped.lower():
            found.update(
                value.strip().lower() for value in BACKTICKED.findall(stripped)
            )
    return found


class RoutingTests(unittest.TestCase):
    """Property 1 — omission and false positives over the installed descriptions."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.fixture = load_fixture("routing-briefs.json")
        cls.corpus = {
            skill: tokens(frontmatter_description(read(path)))
            for skill, path in skill_files().items()
        }

    def test_every_description_yields_a_usable_token_set(self) -> None:
        for skill, words in self.corpus.items():
            with self.subTest(skill=skill):
                self.assertGreater(len(words), 10, f"{skill} description is too thin")

    def test_expected_owner_wins_every_brief(self) -> None:
        """Omission must be zero: the declared owner ranks first on its own brief."""
        misses = []
        for case in self.fixture["briefs"]:
            ranking = rank_skills(case["brief"], self.corpus)
            winner, score = ranking[0]
            if winner not in case["expected"] or score <= 0:
                misses.append((case["brief"], case["expected"], ranking[:3]))
        self.assertEqual(misses, [], f"routing omissions: {misses}")

    def test_no_sibling_skill_claims_another_skills_brief(self) -> None:
        """False positives: a forbidden claimant scoring within the claim threshold."""
        threshold = self.fixture["claim_threshold"]
        claims = []
        observed_ratio = 0.0
        for case in self.fixture["briefs"]:
            ranking = rank_skills(case["brief"], self.corpus)
            top = ranking[0][1]
            for skill, score in ranking:
                if skill not in case["forbidden"]:
                    continue
                ratio = score / top if top else 0.0
                observed_ratio = max(observed_ratio, ratio)
                if ratio >= threshold:
                    claims.append((case["brief"], skill, round(ratio, 3)))
        self.assertLessEqual(
            len(claims),
            self.fixture["false_positive_ceiling"],
            f"false claims {claims}; strongest competitor ratio {observed_ratio:.3f} "
            f"against a claim threshold of {threshold}",
        )

    def test_every_family_and_every_installed_skill_is_accounted_for(self) -> None:
        families = load_fixture("families.json")
        declared = {
            skill
            for family in families["families"].values()
            for skill in family["skills"]
        } | set(families["unassigned"])
        self.assertEqual(
            declared,
            set(skill_files()),
            "every installed skill must be declared in a family or explicitly unassigned",
        )
        covered = {case["family"] for case in self.fixture["briefs"]}
        self.assertEqual(
            covered,
            set(families["families"]),
            "every family needs at least one routing brief",
        )


class RequiredEvidenceTests(unittest.TestCase):
    """Property 2 — the evidence the lifecycle requires, parsed out of the skills."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.families = load_fixture("families.json")["families"]
        cls.directory = tempfile.TemporaryDirectory()
        cls.probe_root = Path(cls.directory.name)
        (cls.probe_root / "docs" / "audits").mkdir(parents=True)
        cls.probes: dict[tuple[str, str], bool] = {}

    @classmethod
    def tearDownClass(cls) -> None:
        cls.directory.cleanup()

    def evidence_skills(self) -> list[tuple[str, str]]:
        return [
            (family, skill)
            for family, spec in self.families.items()
            for skill in spec["evidence_skills"]
        ]

    def guard_registers(self, shape: str, identifier: str) -> bool:
        """True when the guard turns the documented shape into a lifecycle row.

        A `## ` heading is probed with the two documented first-cell forms — a bare ID and
        an exact `path#ID` ref — and, for an outcome table, an outcome the guard allows. A
        `### ` heading is probed on its own, because a card heading creates card identity
        by itself; that is also why a colon-free per-card heading correctly fails to.
        """
        key = (shape, identifier)
        if key in self.probes:
            return self.probes[key]
        if shape.startswith("###"):
            documents = [f"# Probe\n\n{shape}\n"]
        else:
            outcomes = OUTCOME_VOCABULARIES.get(shape)
            second = sorted(outcomes)[0] if outcomes else "note"
            documents = [
                f"# Probe\n\n{shape}\n| A | B | C |\n|---|---|---|\n{row}\n"
                for row in (
                    f"| {identifier} | {second} | evidence |",
                    f"| `docs/audits/probe.md#{identifier}` | {second} | evidence |",
                )
            ]
        path = self.probe_root / "docs" / "audits" / "probe.md"
        registered = False
        for document in documents:
            path.write_text(document, encoding="utf-8")
            artifact = GUARD.parse_artifact(self.probe_root, path)
            registered = registered or bool(
                artifact.findings
                or artifact.projections
                or artifact.results
                or artifact.verifications
                or artifact.cards
            )
        self.probes[key] = registered
        return registered

    def test_every_skill_outside_the_evidence_set_declares_its_gap(self) -> None:
        """A family member with no evidence case must say why, in the fixture."""
        for family, spec in self.families.items():
            for skill in spec["skills"]:
                if skill in spec["evidence_skills"]:
                    continue
                with self.subTest(family=family, skill=skill):
                    self.assertTrue(
                        spec["gaps"].get(skill, "").strip(),
                        f"{skill} is not evidence-checked and states no reason",
                    )

    def test_each_family_documents_rows_the_guard_registers(self) -> None:
        """A skill's own ID vocabulary must be one the lifecycle parser actually reads."""
        for family, skill in self.evidence_skills():
            with self.subTest(family=family, skill=skill):
                text = read(skill_files()[skill])
                identifiers = documented_ids(text)
                self.assertTrue(identifiers, f"{skill} documents no stable ID")
                hits = [
                    (shape, identifier)
                    for shape in documented_shapes(text)
                    for identifier in identifiers
                    if self.guard_registers(shape, identifier)
                ]
                self.assertTrue(
                    hits,
                    f"{skill} documents no lifecycle row the guard registers; "
                    f"IDs {identifiers}",
                )

    def test_each_family_carries_the_five_field_handoff(self) -> None:
        for family, skill in self.evidence_skills():
            with self.subTest(family=family, skill=skill):
                fields = {
                    match.group(1)
                    for line in invocation_text(skill).splitlines()
                    if (match := GUARD.HANDOFF_ITEM.match(line.strip()))
                }
                self.assertEqual(
                    fields,
                    GUARD.HANDOFF_FIELDS,
                    f"{skill} reaches no complete Handoff definition on its mandatory path",
                )

    def test_documented_outcomes_stay_inside_the_guard_vocabulary(self) -> None:
        self.assertEqual(
            len(OUTCOME_VOCABULARIES),
            2,
            "expected the guard to define exactly two outcome tables; re-read it",
        )
        for _, skill in self.evidence_skills():
            for heading, allowed in OUTCOME_VOCABULARIES.items():
                documented = documented_outcomes(invocation_text(skill), heading)
                with self.subTest(skill=skill, heading=heading):
                    self.assertLessEqual(
                        documented,
                        set(allowed),
                        f"{skill} documents an outcome the guard rejects under {heading}",
                    )

    def test_the_delivery_family_documents_the_whole_outcome_vocabulary(self) -> None:
        """Every allowed outcome must be reachable from the delivery family's context."""
        delivery = self.families["delivery"]["evidence_skills"]
        for heading, allowed in OUTCOME_VOCABULARIES.items():
            documented: set[str] = set()
            for skill in delivery:
                documented |= documented_outcomes(invocation_text(skill), heading)
            with self.subTest(heading=heading):
                self.assertEqual(documented, set(allowed))


class ContextCostTests(unittest.TestCase):
    """Property 3 — per-invocation byte cost against the ceilings in the fixture."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.families = load_fixture("families.json")["families"]
        cls.budget = load_fixture("context-budget.json")

    def test_every_family_has_a_recorded_ceiling(self) -> None:
        self.assertEqual(set(self.budget["families"]), set(self.families))
        for family, spec in self.budget["families"].items():
            with self.subTest(family=family):
                self.assertGreater(spec["ceiling_bytes"], spec["measured_max_bytes"])
                self.assertTrue(spec["rationale"].strip())

    def test_no_invocation_exceeds_its_family_ceiling(self) -> None:
        for family, spec in self.families.items():
            ceiling = self.budget["families"][family]["ceiling_bytes"]
            for skill in spec["skills"]:
                measured = invocation_bytes(skill)
                with self.subTest(family=family, skill=skill):
                    self.assertLessEqual(
                        measured,
                        ceiling,
                        f"{skill} reads {measured} B on its mandatory path "
                        f"({[path.name for path in invocation_files(skill)]}); "
                        f"the {family} ceiling is {ceiling} B. Re-measure and record a "
                        "new ceiling with its rationale, or move detail off the "
                        "mandatory path",
                    )

    def test_the_mandatory_path_excludes_conditional_references(self) -> None:
        """Non-vacuity: the classifier must actually separate the two kinds of mention."""
        text = read(skill_files()["latest-changes-review"])
        mandatory = mandatory_references(text)
        named = set(REFERENCE.findall(text))
        self.assertIn("review-lifecycle.md", mandatory)
        self.assertTrue(
            named - mandatory,
            "latest-changes-review names opt-in references; none was classified "
            "conditional, so the classifier is no longer discriminating",
        )


class OmissionTests(unittest.TestCase):
    """Property 4 — finding identity survives every hop of a real fixture chain.

    The chain is three source reports from three families (code review, UX review, vault
    review), one guide planning all four of their findings, one implementation report and
    one verification. The last source finding is the one the omission case drops.
    """

    CHAIN = FIXTURES / "lifecycle-chain"
    DROPPED_FINDING = "docs/audits/vault-review-20260802-1220.md#VAULT-01"
    DROPPED_CARD = "IMPL-04"
    SCOPE_REF = f", `{DROPPED_FINDING}`"

    def guide_of(self, analysis: Any) -> Any:
        return next(artifact for artifact in analysis.artifacts if artifact.cards)

    def test_the_chain_is_internally_lossless(self) -> None:
        analysis = GUARD.analyze(self.CHAIN)

        self.assertEqual(analysis.errors, [])
        self.assertEqual(GUARD.open_findings(analysis), [])

    def test_every_source_finding_reaches_the_downstream_scope(self) -> None:
        analysis = GUARD.analyze(self.CHAIN)
        guide = self.guide_of(analysis)
        cards = {card.key for card in guide.cards}

        self.assertEqual(
            {source for card in guide.cards for source in card.sources},
            analysis.findings,
            "a source finding lost its card between review and guide",
        )
        self.assertEqual(
            set(GUARD._extract_refs(guide.handoff["Scope"])),
            analysis.findings,
            "a source finding is missing from the guide's Handoff Scope",
        )
        for artifact in analysis.artifacts:
            if artifact.results:
                self.assertEqual(set(artifact.results), cards)
                self.assertEqual(
                    set(GUARD._extract_refs(artifact.handoff["Scope"])), cards
                )
            if artifact.verifications:
                self.assertEqual(set(artifact.verifications), cards)
                self.assertEqual(
                    set(GUARD._extract_refs(artifact.handoff["Scope"])), cards
                )

    def test_a_finding_left_out_of_the_guide_stays_open(self) -> None:
        """An unplanned finding must surface as open, never as quietly resolved."""
        with tempfile.TemporaryDirectory() as directory:
            root = self.copy_chain(Path(directory))
            guide = next((root / "docs/impl-guides").glob("*impl-guide*.md"))
            text = read(guide)
            card = re.search(
                rf"### {self.DROPPED_CARD}:.*?(?=\n### |\n## )", text, re.DOTALL
            )
            assert card is not None
            guide.write_text(
                text.replace(card.group(0), "").replace(self.SCOPE_REF, ""),
                encoding="utf-8",
            )
            self.drop_card_rows(root, self.DROPPED_CARD)

            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])
            self.assertEqual(
                GUARD.open_findings(analysis),
                [("unplanned", self.DROPPED_FINDING, "no guide")],
            )

    def test_dropping_a_scope_ref_is_rejected_rather_than_ignored(self) -> None:
        """Non-vacuity: the Scope rule is enforced, so the chain above proves something."""
        with tempfile.TemporaryDirectory() as directory:
            root = self.copy_chain(Path(directory))
            guide = next((root / "docs/impl-guides").glob("*impl-guide*.md"))
            guide.write_text(read(guide).replace(self.SCOPE_REF, ""), encoding="utf-8")

            errors = GUARD.analyze(root).errors

            self.assertTrue(
                any("Scope exact refs differ" in error for error in errors), errors
            )

    def copy_chain(self, root: Path) -> Path:
        for source in sorted(self.CHAIN.rglob("*.md")):
            target = root / source.relative_to(self.CHAIN)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(read(source), encoding="utf-8")
        return root

    def drop_card_rows(self, root: Path, card: str) -> None:
        """Remove one card's rows from the downstream reports, Scope included."""
        for path in sorted((root / "docs/impl-guides").glob("*.md")):
            text = read(path)
            if f"#{card}`" not in text:
                continue
            kept = [
                line
                for line in text.splitlines()
                if not (line.startswith("|") and f"#{card}`" in line)
            ]
            path.write_text(
                "\n".join(kept).replace(f",{card}}}", "}") + "\n", encoding="utf-8"
            )


if __name__ == "__main__":
    unittest.main()
