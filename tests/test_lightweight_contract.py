from __future__ import annotations

import re
import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from tests.support import load_guard


ROOT = Path(__file__).resolve().parents[1]

GUARD = load_guard("finding_guard_contract")
WORKFLOW_SKILLS = {
    "extended-code-review",
    "redo-code-review",
    "latest-changes-review",
    "product-review",
    "ux-review",
    "conversion-review",
    "legal-review",
    "merge-reviews",
    "impl-guide",
    "start-impl",
    "impl-verify",
    "open-threads",
    "vault-review",
}
REMOVED_RUNTIME_TERMS = (
    "references/lineage-v4",
    "references/review-ingress",
    ".review-lineage/",
    "terminal-continuation:v2",
    "pipeline_settlement",
    "sidecar-fetch",
)
REFERENCE_PATTERN = re.compile(r"references/([A-Za-z0-9_.-]+\.md)")

# --- documented lifecycle templates -------------------------------------------------
#
# The three delivery skills carry their report formats as fenced ```markdown blocks.
# Those blocks are the literal instruction a producing agent follows, so they must
# survive `finding_guard.analyze()` unchanged. Selecting them by a role marker rather
# than by position means a template that is added, moved, or renamed fails loudly here
# instead of quietly escaping the check.
TEMPLATE_SKILLS = ("impl-guide", "start-impl", "impl-verify")
TEMPLATE_MARKERS = {
    "card": "### IMPL-{NR}:",
    "execution-plan": "## Execution plan",
    "implementation-report": "## Card results",
    "verification-report": "## Card verification",
}
MARKDOWN_BLOCK = re.compile(r"^```markdown\n(.*?)^```", re.MULTILINE | re.DOTALL)

FIXTURE_REVIEW_PATH = "docs/audits/review.md"
FIXTURE_GUIDE_PATH = "docs/impl-guides/guide.md"

# Only placeholders that carry lifecycle identity are substituted — artifact paths,
# stable IDs, and Handoff Scope. The remaining braces in these templates ({X%}, {N},
# {branch}, {workstream name}) are narrative that the parser never reads, so filling
# them would add noise without strengthening the assertion. Nothing here is a
# substring of another key, so replacement order is irrelevant.
TEMPLATE_SUBSTITUTIONS = {
    "{every exact source report path#finding-ID covered by this guide}": (
        f"{FIXTURE_REVIEW_PATH}#{{CR-01,CR-02}}"
    ),
    "{every exact guide path#IMPL-ID attempted in Card results}": (
        f"{FIXTURE_GUIDE_PATH}#{{IMPL-01,IMPL-02}}"
    ),
    # The card group must close its backticks before the bare IV IDs, or the
    # checker reads the whole cell as one unparseable ref.
    "{every exact guide path#IMPL-ID}": f"{FIXTURE_GUIDE_PATH}#{{IMPL-01,IMPL-02}}",
    "{every new IV-nn finding ID}": "IV-01, IV-02, IV-03",
    # The verification template's `## Expected effects` rows name the report they
    # sit in, so the placeholder must resolve to the same path `materialize`
    # writes them to; otherwise every row reads as an effect claimed for another
    # report's finding.
    "docs/impl-guides/{guide-name}-verify-report-YYYYMMDD-HHMM.md": (
        "docs/impl-guides/verify-report.md"
    ),
    "docs/impl-guides/{guide}.md": FIXTURE_GUIDE_PATH,
    "{exact report path or operator request}": FIXTURE_REVIEW_PATH,
    "{this exact guide path}": FIXTURE_GUIDE_PATH,
    "{exact guide path}": FIXTURE_GUIDE_PATH,
}

# The delivery skills document no source-report template of their own — the review
# skills own that role — so the fixture supplies the input their templates point at.
FIXTURE_REVIEW = """# Contract fixture review

## Findings
| ID | Severity | Problem |
|---|---|---|
| CR-01 | critical | first |
| CR-02 | medium | second |

## Handoff
- Source: `operator request`
- Scope: `CR-01, CR-02`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `/impl-guide docs/audits/review.md`
"""


# --- repeatable producers -----------------------------------------------------------
#
# Every role that can legitimately run twice over the same scope must be able to write
# a second artifact without touching the first. The fixtures below are the smallest
# valid artifact per role; the tests run them against a real Git repository because the
# immutability guard is defined by `git diff` and `git status`, not by parsing.
REPEAT_GUIDE_PATH = "docs/impl-guides/plan-impl-guide-20260802-2311.md"

REPEAT_GUIDE = """# Implementation Guide — repeat fixture

### IMPL-01: First
**Source:** `docs/audits/review.md#CR-01`

### IMPL-02: Second
**Source:** `docs/audits/review.md#CR-02`

## Handoff
- Source: `docs/audits/review.md`
- Scope: `docs/audits/review.md#{CR-01,CR-02}`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl`
"""

REPEAT_IMPL_REPORT = f"""# Implementation Report — repeat fixture

## Card results
| Card | Outcome | Evidence |
|---|---|---|
| `{REPEAT_GUIDE_PATH}#IMPL-01` | implemented | commit |
| `{REPEAT_GUIDE_PATH}#IMPL-02` | implemented | commit |

## Handoff
- Source: `{REPEAT_GUIDE_PATH}`
- Scope: `{REPEAT_GUIDE_PATH}#{{IMPL-01,IMPL-02}}`
- State: `implemented`
- Evidence: `abc123`
- Next: `/impl-verify {REPEAT_GUIDE_PATH}`
"""

REPEAT_VERIFY_REPORT = f"""# Verification Report — repeat fixture

## Card verification
| Card | Outcome | Evidence |
|---|---|---|
| `{REPEAT_GUIDE_PATH}#IMPL-01` | verified | independent test |
| `{REPEAT_GUIDE_PATH}#IMPL-02` | verified | independent test |

## Handoff
- Source: `{REPEAT_GUIDE_PATH}`
- Scope: `{REPEAT_GUIDE_PATH}#{{IMPL-01,IMPL-02}}`
- State: `verified`
- Evidence: `abc123`
- Next: `none`
"""

REPEAT_SNAPSHOT = """# Open threads — repeat fixture

## Finding projection
| Source finding | Severity | Problem |
|---|---|---|
| `docs/audits/review.md#CR-01` | critical | first |
| `docs/audits/review.md#CR-02` | medium | second |

## Handoff
- Source: `docs/audits/review.md`
- Scope: `docs/audits/review.md#{CR-01,CR-02}`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `none`
"""

REPEATABLE_ROLES = {
    "implementation guide": {
        "before": {FIXTURE_REVIEW_PATH: FIXTURE_REVIEW},
        "content": REPEAT_GUIDE,
        "stamped": (
            REPEAT_GUIDE_PATH,
            "docs/impl-guides/plan-impl-guide-20260802-2312.md",
        ),
        "fixed": "docs/impl-guides/plan-impl-guide.md",
    },
    "implementation report": {
        "before": {
            FIXTURE_REVIEW_PATH: FIXTURE_REVIEW,
            REPEAT_GUIDE_PATH: REPEAT_GUIDE,
        },
        "content": REPEAT_IMPL_REPORT,
        "stamped": (
            "docs/impl-guides/plan-impl-guide-impl-report-20260802-2330.md",
            "docs/impl-guides/plan-impl-guide-impl-report-20260802-2331.md",
        ),
        "fixed": "docs/impl-guides/plan-impl-guide-impl-report.md",
    },
    "verification report": {
        "before": {
            FIXTURE_REVIEW_PATH: FIXTURE_REVIEW,
            REPEAT_GUIDE_PATH: REPEAT_GUIDE,
        },
        "content": REPEAT_VERIFY_REPORT,
        "stamped": (
            "docs/impl-guides/plan-impl-guide-verify-report-20260802-2350.md",
            "docs/impl-guides/plan-impl-guide-verify-report-20260802-2351.md",
        ),
        "fixed": "docs/impl-guides/plan-impl-guide-verify-report.md",
    },
    "open-thread snapshot": {
        "before": {FIXTURE_REVIEW_PATH: FIXTURE_REVIEW},
        "content": REPEAT_SNAPSHOT,
        "stamped": (
            "docs/audits/open-threads-20260802-2340.md",
            "docs/audits/open-threads-20260802-2341.md",
        ),
        "fixed": "docs/audits/open-threads.md",
    },
}


# --- runtime execution contract -----------------------------------------------------
RUNTIME_REFERENCE = ROOT / "references" / "runtime-execution.md"
RUNTIME_LABELS = {"claude": "Claude Code", "codex": "Codex"}
RUNTIME_REFERENCE_SECTIONS = (
    "## Step 1 — detect the runtime",
    "## Step 2 — map the reasoning tier",
    "## Step 3 — choose the workspace mode",
    "## Isolated workspace",
    "## Shared working directory",
    "## Single-agent sequential fallback",
    "## Mandatory HEAD precondition",
)
# "sol" is deliberately absent: as a bare substring it matches "resolve".
VENDOR_MODEL_NAMES = (
    "opus",
    "sonnet",
    "haiku",
    "fable",
    "gpt-",
    "luna",
    "terra",
    "o3",
    "gemini",
)
STALE_BASE_COMMIT = "8c86eae"

# --- execution-plan tier notation ---------------------------------------------------
#
# OP-01 (1413, superseding 1410): a bare tier range in an agent line —
# `reasoning: economy → high` — is not a resolvable instruction. The adapter maps one
# tier to one runtime setting, so the executor silently uplifts every cheaper card in the
# bundle. The check is derived from the notation rather than from a list of known guides:
# an agent entry is a `- **Agent …` bullet plus the lines wrapped under it, and its
# `reasoning:` field must name exactly one tier outside parentheses. A parenthetical is
# where a knowingly-kept bundle states its resolved tier, and a rationale paragraph that
# names two tiers in prose is not an agent line at all. An entry with no `reasoning:`
# field is a different rule (a card with no tier defaults to `high`) and is not read here.
#
# Committed guides are immutable, so this can never sweep `docs/impl-guides/`: it reads
# the shipped template and the fixtures below, both of which a future edit can still fix.
TIER_WORDS = ("economy", "standard", "high")
AGENT_ENTRY = re.compile(r"^- \*\*Agent\b")
PARENTHETICAL = re.compile(r"\([^()]*\)")
REASONING_FIELD = re.compile(r"reasoning:\s*(.*)$", re.IGNORECASE)

PLAN_WITH_TIER_RANGE = """## Execution plan

### Round 1 (parallel)
- **Agent 1 — Workstream A: Guard** — IMPL-1, IMPL-4 — files: `src/guard/*` —
  complexity: M — reasoning: economy → high
- **Agent 2 — Workstream B: API** — IMPL-2 — files: `src/api/*` — complexity: S —
  reasoning: standard
"""

# Shaped after the worked example IMPL-25 names: tier-first rounds, a wrapped agent
# entry, a knowingly-kept bundle whose resolved tier is stated with the mixture in a
# parenthetical, and a rationale paragraph naming two tiers in prose.
PLAN_TIER_FIRST = """## Execution plan

### Round 1 — `economy` (2 agents, parallel)
- **Agent 1 — Workstream A: Guard** — IMPL-1, IMPL-4 — files: `src/guard/*` —
  complexity: S — reasoning: economy
- **Agent 2 — Workstream B: API** — IMPL-2 — files: `src/api/*` — complexity: S —
  reasoning: economy

### Round 2 — `standard` (1 agent; after Round 1)
- **Agent 3 — Workstream C: Reports** — IMPL-3, IMPL-6 — requires: Workstream A —
  files: `src/reports/*`, `tests/test_reports.py` — complexity: M —
  reasoning: standard (resolved from economy+standard; IMPL-3 pays the uplift, and
  splitting it out would have cost one more round boundary)

Agent 3 is `standard` and not `high` under the file-count rule: the third file is
propagation, not cross-module reasoning.

| Round | Agents | Cards | Complexity | Reasoning | Dependencies |
|-------|--------|-------|------------|-----------|--------------|
| 1 | 2 parallel | 3 | S | economy | none |
| 2 | 1 | 2 | M | standard | Round 1 |
"""


def tracked_markdown_records() -> list[str] | None:
    """Tracked `*.md` paths as NUL records, or None when there is no Git work tree.

    Read as `-z` records for the reason CLAUDE.md documents: line splitting mangles
    paths holding a space or a non-ASCII character, and here that decides whether a
    file is inspected at all. A filesystem walk would also reach ignored agent
    worktrees under `.claude/`, whose stale copies of these same skills still carry
    retired wording.
    """
    listed = subprocess.run(
        ["git", "-C", str(ROOT), "ls-files", "-z", "--", "*.md"],
        check=False,
        capture_output=True,
        text=True,
    )
    if listed.returncode:
        return None
    return [record for record in listed.stdout.split("\0") if record]


def active_instruction_markdown(records: list[str]) -> list[Path]:
    """The tracked Markdown that carries active instructions.

    The exemption is a class, not a directory list: a historical record legitimately
    names retired paths and quotes replaced wording, because describing what changed
    means naming the thing that changed. `docs/` holds committed lifecycle artifacts,
    `CHANGELOG.md` holds the same class at the repository root, `tests/` holds those
    patterns as fixture constants, and the lineage archive is inert history.

    `CHANGELOG.md` was added after this sweep flagged a 5.7.0 entry describing the
    `max()` rule it had just retired — the filter had the concept right in its prose
    and enumerated locations in its code, which is this repository's recorded
    narrow-guard failure in miniature. Nothing outside the class is exempt: a real
    fourth home in any skill or reference still reddens the sweep.
    """
    excluded_prefixes = ("docs/", "tests/", ".review-lineage-archive/")
    excluded_files = ("CHANGELOG.md",)
    return [
        ROOT / record
        for record in records
        if not record.startswith(excluded_prefixes)
        and record not in excluded_files
        and (ROOT / record).is_file()
    ]


def agent_entries(plan: str) -> list[str]:
    """Each `- **Agent …` bullet joined with the lines wrapped under it."""
    entries: list[str] = []
    collecting = False
    for line in plan.splitlines():
        if AGENT_ENTRY.match(line):
            entries.append(line.strip())
            collecting = True
        elif collecting and line.startswith(" ") and line.strip():
            entries[-1] += " " + line.strip()
        else:
            collecting = False
    return entries


def bare_tier_ranges(plan: str) -> list[str]:
    """Agent entries whose `reasoning:` field does not resolve to a single tier."""
    defects = []
    for entry in agent_entries(plan):
        field = REASONING_FIELD.search(entry)
        if field is None:
            continue
        stated = PARENTHETICAL.sub(" ", field.group(1))
        named = [word for word in TIER_WORDS if re.search(rf"\b{word}\b", stated)]
        if len(named) != 1:
            defects.append(entry)
    return defects


def section_body(text: str, heading: str) -> str:
    lines = text.splitlines()
    start = lines.index(heading)
    end = next(
        (i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")),
        len(lines),
    )
    return "\n".join(lines[start + 1 : end])


def write(root: Path, relative: str, content: str) -> None:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def markdown_blocks(path: Path) -> list[str]:
    return MARKDOWN_BLOCK.findall(path.read_text(encoding="utf-8"))


def fill(template: str) -> str:
    for placeholder, value in TEMPLATE_SUBSTITUTIONS.items():
        template = template.replace(placeholder, value)
    return template


def render_card(template: str, number: str, finding: str) -> str:
    return fill(
        template.replace(
            "### IMPL-{NR}: {Title}", f"### IMPL-{number}: Fixture card {number}"
        ).replace(
            "{exact report path}#{stable finding ID}",
            f"{FIXTURE_REVIEW_PATH}#{finding}",
        )
    )


class LightweightContractTests(unittest.TestCase):
    def skill_files(self) -> list[Path]:
        return sorted(ROOT.glob("*/SKILL.md"))

    def test_every_skill_has_frontmatter_and_shared_reference_link(self) -> None:
        for skill_file in self.skill_files():
            with self.subTest(skill=skill_file.parent.name):
                text = skill_file.read_text(encoding="utf-8")
                self.assertTrue(text.startswith("---\n"))
                self.assertIn("\nname:", text)
                self.assertIn("\ndescription:", text)
                link = skill_file.parent / "references"
                self.assertTrue(link.is_symlink(), f"missing symlink: {link}")
                self.assertEqual(link.readlink(), Path("../references"))

    def test_active_skills_do_not_reference_removed_runtime(self) -> None:
        for skill_file in self.skill_files():
            text = skill_file.read_text(encoding="utf-8")
            for term in REMOVED_RUNTIME_TERMS:
                with self.subTest(skill=skill_file.parent.name, term=term):
                    self.assertNotIn(term, text)

    def test_workflow_skills_use_one_text_lifecycle(self) -> None:
        for name in WORKFLOW_SKILLS:
            with self.subTest(skill=name):
                text = (ROOT / name / "SKILL.md").read_text(encoding="utf-8")
                self.assertIn("references/review-lifecycle.md", text)
        lifecycle = (ROOT / "references" / "review-lifecycle.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("## Mandatory lossless check", lifecycle)
        self.assertIn("stores no graph", lifecycle)
        self.assertTrue((ROOT / "references" / "finding_guard.py").is_file())

    def test_finding_producers_use_stable_rows_and_lossless_check(self) -> None:
        expectations = {
            "extended-code-review": "CR-nn",
            "redo-code-review": "CR-nn",
            "latest-changes-review": "LCR-nn",
            "product-review": "PR-nn",
            "ux-review": "UX-nn",
            "conversion-review": "CONV-nn",
            "legal-review": "LEG-nn",
            "vault-review": "VAULT-nn",
            "impl-verify": "IV-nn",
        }
        for name, prefix in expectations.items():
            with self.subTest(skill=name):
                text = (ROOT / name / "SKILL.md").read_text(encoding="utf-8")
                self.assertIn(prefix, text)
                self.assertIn("lossless check", text)

    def test_session_wrap_up_derives_the_open_set_before_closing(self) -> None:
        # OP-01: the wrap-up is the mandated checkpoint that keeps open findings
        # visible; a session in a lifecycle repository must not end without
        # deriving them and handing the refs to the next session.
        text = (ROOT / "session-wrap-up" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("`docs/audits/` or `docs/impl-guides/`", text)
        self.assertIn("references/finding_guard.py", text)
        self.assertIn("open --root .", text)
        # `open` never defaults a base; the step must not smuggle one in.
        self.assertIn("Never pass `--base`", text)
        self.assertIn("path#ID", text)
        self.assertIn("/open-threads", text)

    def test_open_threads_sweeps_unmerged_lifecycle_branches(self) -> None:
        # OP-02: lifecycle artifacts that exist only on unmerged branches must
        # surface in the snapshot instead of vanishing from every derivation.
        text = (ROOT / "open-threads" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("git branch --no-merged HEAD", text)
        self.assertIn("rev-list --count", text)
        self.assertIn("-- docs/audits docs/impl-guides", text)
        self.assertIn("never check anything out", text)
        self.assertIn("## Unmerged lifecycle branches", text)
        self.assertIn(
            "| Branch | Commits ahead | Lifecycle commits | Newest lifecycle commit |",
            text,
        )
        self.assertIn("visibility only", text)
        self.assertIn("write `none` in place of", text)

    def test_all_literal_markdown_references_exist(self) -> None:
        for skill_file in self.skill_files():
            text = skill_file.read_text(encoding="utf-8")
            for reference in REFERENCE_PATTERN.findall(text):
                with self.subTest(skill=skill_file.parent.name, reference=reference):
                    self.assertTrue((ROOT / "references" / reference).is_file())

    def test_ci_runs_the_lossless_guard(self) -> None:
        workflow = (ROOT / ".github/workflows/tests.yml").read_text(encoding="utf-8")
        self.assertIn(
            'references/finding_guard.py check --root . --base "${{ steps.guard-base.outputs.base }}"',
            workflow,
        )
        self.assertIn("id: guard-base", workflow)
        self.assertIn('echo "base=$base" >> "$GITHUB_OUTPUT"', workflow)
        # Push events must guard the full pushed range via github.event.before,
        # not just the last commit — falling back to HEAD^ on branch creation
        # (all-zero before) or an unreachable before (force push).
        self.assertIn("github.event.before", workflow)
        self.assertIn("0000000000000000000000000000000000000000", workflow)
        self.assertIn('base="$before"', workflow)
        self.assertIn('base="HEAD^"', workflow)


class DocumentedTemplateTests(unittest.TestCase):
    """The templates the delivery skills prescribe must pass the check they mandate."""

    def collect_templates(self) -> dict[str, str]:
        found: dict[str, str] = {}
        for skill in TEMPLATE_SKILLS:
            path = ROOT / skill / "SKILL.md"
            for index, block in enumerate(markdown_blocks(path)):
                roles = [
                    role for role, marker in TEMPLATE_MARKERS.items() if marker in block
                ]
                self.assertEqual(
                    len(roles),
                    1,
                    f"{skill} markdown block {index} matched roles {roles}; "
                    "every documented template needs exactly one role marker",
                )
                self.assertNotIn(roles[0], found, f"{skill}: duplicate {roles[0]}")
                found[roles[0]] = block
        self.assertEqual(set(found), set(TEMPLATE_MARKERS))
        return found

    def materialize(self, root: Path) -> None:
        templates = self.collect_templates()
        write(root, FIXTURE_REVIEW_PATH, FIXTURE_REVIEW)
        write(
            root,
            FIXTURE_GUIDE_PATH,
            "# Implementation Guide — template fixture\n\n"
            + render_card(templates["card"], "01", "CR-01")
            + "\n"
            + render_card(templates["card"], "02", "CR-02")
            + "\n"
            + fill(templates["execution-plan"]),
        )
        write(
            root,
            "docs/impl-guides/impl-report.md",
            fill(templates["implementation-report"]),
        )
        write(
            root,
            "docs/impl-guides/verify-report.md",
            fill(templates["verification-report"]),
        )

    def test_documented_templates_pass_the_lossless_check(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            self.materialize(root)

            analysis = GUARD.analyze(root)

            self.assertEqual(analysis.errors, [])

    def test_only_the_guide_template_defines_cards(self) -> None:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            self.materialize(root)

            cards = GUARD.analyze(root).cards

            # The guide's colon heading is the legitimate card definition; the
            # verification report's per-card detail heading must create none.
            self.assertEqual(
                sorted(cards),
                [f"{FIXTURE_GUIDE_PATH}#IMPL-01", f"{FIXTURE_GUIDE_PATH}#IMPL-02"],
            )

    def test_card_identity_is_created_only_by_the_planning_skill(self) -> None:
        # The guide's heading only becomes a card once `{NR}` is a number, so the
        # positive case is asserted on the rendered template.
        rendered = render_card(self.collect_templates()["card"], "01", "CR-01")
        self.assertTrue(GUARD.CARD_HEADING.match(rendered.splitlines()[0]))
        # `start-impl` and `impl-verify` name concrete cards in their templates, so
        # a stray colon there is a card definition the checker would demand a source
        # finding for. Assert directly on the shipped instruction text.
        for skill in ("start-impl", "impl-verify"):
            with self.subTest(skill=skill):
                text = (ROOT / skill / "SKILL.md").read_text(encoding="utf-8")
                self.assertEqual(
                    [
                        line
                        for line in text.splitlines()
                        if GUARD.CARD_HEADING.match(line)
                    ],
                    [],
                )


class RepeatableArtifactTests(unittest.TestCase):
    """A second run of any repeatable role must not collide with the first."""

    def git(self, root: Path, *args: str) -> None:
        subprocess.run(
            ["git", "-C", str(root), *args], check=True, capture_output=True, text=True
        )

    def second_run_errors(
        self, spec: dict[str, object], first: str, second: str
    ) -> list[str]:
        before = spec["before"]
        assert isinstance(before, dict)
        content = spec["content"]
        assert isinstance(content, str)
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for path, text in before.items():
                write(root, path, text)
            write(root, first, content)
            self.git(root, "init", "-q")
            self.git(root, "config", "user.email", "test@example.com")
            self.git(root, "config", "user.name", "Test")
            self.git(root, "add", "-A")
            self.git(root, "commit", "-q", "-m", "first run")
            # A rerun never reproduces the first attempt byte for byte.
            write(root, second, content + "\n<!-- second attempt -->\n")
            errors = GUARD.guard_changes(root, "HEAD", GUARD.analyze(root))
            self.assertTrue((root / first).is_file())
            self.assertTrue((root / second).is_file())
            return list(errors)

    def test_two_minute_stamped_runs_keep_both_artifacts(self) -> None:
        for role, spec in REPEATABLE_ROLES.items():
            with self.subTest(role=role):
                stamped = spec["stamped"]
                assert isinstance(stamped, tuple)
                errors = self.second_run_errors(spec, *stamped)
                self.assertEqual([e for e in errors if "immutable" in e], [])

    def test_a_fixed_name_still_deadlocks_every_role(self) -> None:
        # Non-vacuity: the same fixture with a fixed output name must fail, or the
        # test above would pass for a workflow that still overwrites its predecessor.
        for role, spec in REPEATABLE_ROLES.items():
            with self.subTest(role=role):
                fixed = spec["fixed"]
                assert isinstance(fixed, str)
                errors = self.second_run_errors(spec, fixed, fixed)
                self.assertTrue(
                    any("immutable" in error for error in errors),
                    f"{role}: a rewritten fixed name should deadlock, got {errors}",
                )

    def test_repeatable_producers_document_a_minute_stamp(self) -> None:
        stamped_output = {
            "impl-guide": "-impl-guide-YYYYMMDD-HHMM.md",
            "start-impl": "-impl-report-YYYYMMDD-HHMM.md",
            "impl-verify": "-verify-report-YYYYMMDD-HHMM.md",
        }
        for skill, stamp in stamped_output.items():
            with self.subTest(skill=skill):
                text = (ROOT / skill / "SKILL.md").read_text(encoding="utf-8")
                self.assertIn(stamp, text)
                self.assertIn("previous attempt's exact path", text)

    def tracked_instruction_markdown(self) -> list[Path]:
        """Every tracked Markdown file that carries active instructions.

        Nothing outside the three exclusions is exempt: if a future CHANGELOG entry
        needs to mention a fixed name, quote it differently rather than adding an
        exemption. See the module-level helpers for why the sweep is tracked-only
        and read as NUL records.
        """
        records = tracked_markdown_records()
        if records is None:
            self.skipTest("no Git work tree; cannot enumerate tracked instructions")
        return active_instruction_markdown(records)

    def test_no_active_instruction_names_a_fixed_output_path(self) -> None:
        fixed_names = ("-impl-guide.md", "-impl-report.md", "-verify-report.md")
        paths = self.tracked_instruction_markdown()
        self.assertGreater(len(paths), 20, "the sweep found suspiciously few files")
        for path in paths:
            text = path.read_text(encoding="utf-8")
            relative = path.relative_to(ROOT).as_posix()
            for name in fixed_names:
                with self.subTest(file=relative, name=name):
                    self.assertNotIn(
                        name,
                        text,
                        f"{relative} names the fixed output path {name!r}; "
                        "repeatable artifacts are minute-stamped",
                    )


class RuntimeExecutionContractTests(unittest.TestCase):
    """The planning and execution contract must be expressible in every declared runtime."""

    def runtime_reference(self) -> str:
        return RUNTIME_REFERENCE.read_text(encoding="utf-8")

    def declared_runtimes(self) -> dict[str, str]:
        # Derived from what `install.sh` actually installs into, so a new runtime
        # cannot be added to the toolkit without also being answered here.
        installs = (ROOT / "install.sh").read_text(encoding="utf-8")
        runtimes = {
            directory: label
            for directory, label in RUNTIME_LABELS.items()
            if f".{directory}/skills" in installs
        }
        self.assertEqual(set(runtimes), set(RUNTIME_LABELS))
        return runtimes

    def test_the_runtime_adapter_exists_and_is_reachable(self) -> None:
        self.assertTrue(RUNTIME_REFERENCE.is_file())
        start_impl = (ROOT / "start-impl" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("references/runtime-execution.md", start_impl)

    def test_every_declared_runtime_gets_a_tier_mapping(self) -> None:
        reference = self.runtime_reference()
        for directory, label in self.declared_runtimes().items():
            with self.subTest(runtime=directory):
                rows = [
                    line
                    for line in reference.splitlines()
                    if line.startswith("|") and label in line
                ]
                self.assertTrue(rows, f"{label} has no tier-mapping row")

    def test_the_adapter_covers_every_execution_path(self) -> None:
        # Structural, not literal: each path is a section of its own, so deleting
        # one from the reference turns this red.
        headings = {
            line.strip()
            for line in self.runtime_reference().splitlines()
            if line.startswith("## ")
        }
        for required in RUNTIME_REFERENCE_SECTIONS:
            with self.subTest(section=required):
                self.assertIn(required, headings)

    def advisory_heading(self, reference: str) -> str | None:
        return next(
            (
                line
                for line in reference.splitlines()
                if line.startswith("## Advisory calibration (measured ")
            ),
            None,
        )

    def test_the_adapter_resolves_tiers_against_the_live_environment(self) -> None:
        reference = self.runtime_reference()
        # A hardcoded model list is exactly what LCR-01 was about; the mapping
        # rules must enumerate what the session exposes. The dated advisory
        # calibration table is the one deliberate, self-declared exception
        # (OP-02) — vendor names may appear there and nowhere else.
        heading = self.advisory_heading(reference)
        outside = (
            reference
            if heading is None
            else reference.replace(section_body(reference, heading), "")
        )
        for vendor_name in VENDOR_MODEL_NAMES:
            with self.subTest(term=vendor_name):
                self.assertNotIn(vendor_name, outside.lower())
        self.assertIn("run time", reference)

    def test_the_adapter_calibrates_three_tiers_with_a_dated_table(self) -> None:
        # OP-02: the vocabulary gains `economy`, and the calibration is dated
        # advisory that never overrides what the runtime enumerates.
        reference = self.runtime_reference()
        self.assertIn("high | standard | economy", reference)
        heading = self.advisory_heading(reference)
        self.assertIsNotNone(heading, "dated advisory calibration section missing")
        body = section_body(reference, str(heading))
        self.assertIn("Claude family", body)
        self.assertIn("GPT-5.6 family", body)
        self.assertIn("no `effort` parameter; sending one errors", body)
        self.assertIn("Pareto frontier", body)
        self.assertIn("enumerated", body)
        self.assertIn("always win", body)

    def test_delivery_skills_speak_the_three_tier_vocabulary(self) -> None:
        # OP-02: cards are authored, executed, and verified by three skills;
        # any one of them missing the vocabulary makes the tier dead text.
        planner = (ROOT / "impl-guide" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("**Reasoning tier:** {high OR standard OR economy}", planner)
        self.assertIn("Assign `economy` only when ALL", planner)
        executor = (ROOT / "start-impl" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("advisory calibration", executor)
        self.assertIn(
            "never send `effort` to a model that rejects it", " ".join(executor.split())
        )
        verifier = (ROOT / "impl-verify" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("at least as strong as the tier", verifier)
        self.assertIn("never `economy`", verifier)

    def test_the_adapter_states_the_verification_tier_floor(self) -> None:
        # OP-02: the citation in impl-verify/SKILL.md must resolve to real text here,
        # not just to the file that owns tier resolution in general.
        reference = self.runtime_reference()
        self.assertIn(
            "A verification card resolves at a tier at least as strong as the tier the "
            "card it verifies was implemented at",
            reference,
        )

    def test_cards_and_execution_plans_carry_no_vendor_model_name(self) -> None:
        planner = (ROOT / "impl-guide" / "SKILL.md").read_text(encoding="utf-8")
        for vendor_name in VENDOR_MODEL_NAMES:
            with self.subTest(term=vendor_name):
                self.assertNotIn(vendor_name, planner.lower())
        self.assertIn("**Reasoning tier:**", planner)
        self.assertIn("**Requires:**", planner)
        self.assertIn("| Reasoning |", planner)

    def test_the_shared_directory_path_is_a_first_class_option(self) -> None:
        reference = self.runtime_reference()
        shared = section_body(reference, "## Shared working directory")
        # Disjoint ownership plus serialized integration is what makes a runtime
        # without isolation safe; both halves must survive an edit of this file.
        self.assertIn("disjoint", shared.lower())
        self.assertIn("serially", shared.lower())
        self.assertIn("first-class", shared.lower())

    def test_the_head_precondition_is_mandatory_and_evidenced(self) -> None:
        precondition = section_body(
            self.runtime_reference(), "## Mandatory HEAD precondition"
        )
        self.assertIn("rev-parse HEAD", precondition)
        # The incident that made this mandatory rather than advisory.
        self.assertIn(STALE_BASE_COMMIT, precondition)


class ExecutionPlanTierTests(unittest.TestCase):
    """Tier assigns rounds, an agent line resolves to one tier, and the rule that
    resolves a knowingly-kept mixture lives in exactly one place."""

    def planner(self) -> str:
        return (ROOT / "impl-guide" / "SKILL.md").read_text(encoding="utf-8")

    def execution_plan_template(self) -> str:
        blocks = [
            block
            for block in markdown_blocks(ROOT / "impl-guide" / "SKILL.md")
            if TEMPLATE_MARKERS["execution-plan"] in block
        ]
        self.assertEqual(len(blocks), 1, "one execution-plan template, no more")
        return blocks[0]

    def test_a_bare_tier_range_in_an_agent_line_is_a_plan_defect(self) -> None:
        defects = bare_tier_ranges(PLAN_WITH_TIER_RANGE)
        self.assertEqual(len(defects), 1, defects)
        self.assertIn("Workstream A", defects[0])

    def test_a_tier_first_plan_carries_no_bare_range(self) -> None:
        # Non-vacuity: the fixture must actually contain agent lines, or "no
        # defects" would be true of any text at all.
        self.assertEqual(len(agent_entries(PLAN_TIER_FIRST)), 3)
        self.assertEqual(bare_tier_ranges(PLAN_TIER_FIRST), [])

    def test_the_shipped_plan_template_resolves_one_tier_per_agent(self) -> None:
        template = self.execution_plan_template()
        self.assertTrue(agent_entries(template), "the template shows no agent line")
        self.assertEqual(bare_tier_ranges(template), [])
        # Tier-first means the template demonstrates the ordering, not just the absence
        # of a range: a reader copies this block.
        for tier in TIER_WORDS:
            with self.subTest(tier=tier):
                self.assertIn(f"reasoning: {tier}", template)

    def test_the_planner_composes_rounds_by_tier_then_by_ownership(self) -> None:
        planner = " ".join(self.planner().split())
        self.assertIn("Tier is a **round-assignment key**", planner)
        self.assertIn("one tier per round, cheapest first", planner)
        self.assertIn("A bare tier range in an agent line is a plan defect", planner)

    def test_the_planner_costs_a_kept_bundle_in_round_boundaries(self) -> None:
        planner = " ".join(self.planner().split())
        self.assertIn("extra round boundary", planner)
        self.assertIn("names the cards paying the uplift", planner)
        # The escape clause OP-01 (1413) removed: ownership never forces the mixture.
        self.assertIn("may **not** cite file ownership as the reason", planner)

    def test_the_uplift_rule_has_exactly_one_home(self) -> None:
        # Planner, adapter and executor must agree with one statement and two
        # citations. Derived from the invariant, so a fourth home anywhere in the
        # active instructions reddens this — not only in the three files the cards
        # happened to touch.
        records = tracked_markdown_records()
        if records is None:
            self.skipTest("no Git work tree; cannot enumerate tracked instructions")
        paths = active_instruction_markdown(records)
        self.assertGreater(len(paths), 20, "the sweep found suspiciously few files")
        wording = re.compile(r"max\(\)|take the highest", re.IGNORECASE)
        homes = sorted(
            path.relative_to(ROOT).as_posix()
            for path in paths
            if wording.search(path.read_text(encoding="utf-8"))
        )
        self.assertEqual(homes, ["references/runtime-execution.md"])

    def test_the_adapter_owns_the_kept_bundle_resolution(self) -> None:
        reference = " ".join(RUNTIME_REFERENCE.read_text(encoding="utf-8").split())
        self.assertIn("runs at the strongest tier among its cards", reference)
        self.assertIn("the round boundary the split would have cost", reference)

    def test_planner_and_executor_cite_the_adapter_for_a_kept_bundle(self) -> None:
        # The two citations. Each must reach the section that carries the statement,
        # not just the file that owns tier resolution in general.
        for skill in ("impl-guide", "start-impl"):
            with self.subTest(skill=skill):
                text = " ".join(
                    (ROOT / skill / "SKILL.md").read_text(encoding="utf-8").split()
                )
                self.assertIn("mixed bundle", text)
                self.assertIn("`references/runtime-execution.md` Step 2", text)


if __name__ == "__main__":
    unittest.main()
