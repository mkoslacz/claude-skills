"""Contract tests for the shipped instruction text and the artifacts it produces: skill
wiring, documented templates, and repeatable artifacts.

One third of a three-file split — see `tests/contract_support.py`'s module docstring for
the complete seven-property list this family pins and how the split was drawn. This file
carries properties 1-3:

1. **Skill wiring** — frontmatter, the shared `references` link, one text lifecycle per
   workflow skill, and no surviving reference to a retired runtime.
2. **Documented templates** — the report formats the delivery skills carry as fenced
   blocks survive `finding_guard.analyze()` unchanged, and only the planner mints cards.
3. **Repeatable artifacts** — every role that can legitimately run twice over one scope
   documents a minute-stamped path instead of deadlocking on the immutability guard.

Every property below is derived from the artifact's own structure — a heading, a table
row, a tracked-file sweep — so an edit that drops a rule reddens a test without anyone
remembering to update a list here.
"""

from __future__ import annotations

import re
import subprocess
import tomllib
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from tests.contract_support import (
    ROOT,
    TEMPLATE_MARKERS,
    active_instruction_markdown,
    markdown_blocks,
    tracked_markdown_records,
)
from tests.support import load_guard
from tests.test_skill_behaviour import findings_emitters, skill_texts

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

# --- CI guard-base step ---------------------------------------------------------------
#
# IV-07: `test_ci_runs_the_lossless_guard` used to forbid a four-element denylist of
# single-commit spellings while its own comment claimed to assert the absence "as a
# class". `HEAD~`, `HEAD@{1}`, and any subshell-computed single commit all passed it.
# The class is closed by inversion: extract the guard-base step's own lines and require
# every `base=` assignment inside it to be one of the three expressions the step's
# design actually uses — any other spelling, literal or computed, is rejected by
# construction because it is not a member of this set.
GUARD_BASE_STEP_NAME = "Compute lossless guard base"
APPROVED_GUARD_BASE_ASSIGNMENTS = {
    "",  # the step's own initialization, before any branch runs
    "${{ github.event.pull_request.base.sha }}",
    "$before",
    "$merged",
}
GUARD_BASE_ASSIGNMENT = re.compile(r'^\s*base="([^"]*)"\s*$', re.MULTILINE)


def extract_workflow_step(workflow: str, step_name: str) -> str:
    """The `- name: {step_name}` step's own lines, stopping before the next step at
    the same or a shallower indentation.

    Scoping an assertion to this block (rather than the whole file) is the second half
    of IV-07: `assertIn("exit 1", workflow)` over the whole file cannot see the
    guard-base step's own fail-loud branch being deleted, as long as some unrelated
    step happens to contain the same substring.
    """
    lines = workflow.splitlines()
    start = next(
        i for i, line in enumerate(lines) if line.strip() == f"- name: {step_name}"
    )
    indent = len(lines[start]) - len(lines[start].lstrip(" "))
    end = next(
        (
            i
            for i in range(start + 1, len(lines))
            if lines[i].strip().startswith("- name:")
            and len(lines[i]) - len(lines[i].lstrip(" ")) <= indent
        ),
        len(lines),
    )
    return "\n".join(lines[start:end])


# --- documented lifecycle templates -------------------------------------------------
#
# The three delivery skills carry their report formats as fenced ```markdown blocks.
# `TEMPLATE_MARKERS` and the block extractor that reads them live in
# `tests/contract_support.py` — this file and `test_runtime_execution_contract.py` both
# select a template by its role marker rather than by position, so a template that is
# added, moved, or renamed fails loudly in whichever file reads it instead of quietly
# escaping the check.
#
# CR-05: `TEMPLATE_SKILLS` was this literal three-tuple, so seven of the ten skills whose
# template mints findings were never materialized at all and four of them documented more
# `## Findings` rows than `## Expected effects` rows — a report written verbatim from any
# of the four fails the lossless check the same skill mandates. The union below is the
# repair, and the union matters: `findings_emitters()` returns ten skills and includes
# neither `impl-guide` nor `start-impl` (a guide mints no findings, and neither does a
# card-result report), so replacing the tuple instead of unioning with it would silently
# drop two delivery templates from the check that already covered them.
DELIVERY_TEMPLATE_SKILLS = ("impl-guide", "start-impl", "impl-verify")


def report_template_skills() -> tuple[str, ...]:
    """Every skill whose own documented template mints findings — discovered, never listed.

    One home for the predicate: `findings_emitters` (`tests/test_skill_behaviour.py`) keys
    on the `## Findings` heading a skill's template actually documents, which is the same
    discrimination Property 6 needs, so the eleventh emitter enters both checks the moment
    it exists.
    """
    return tuple(sorted(findings_emitters(skill_texts())))


TEMPLATE_SKILLS = tuple(
    sorted(set(DELIVERY_TEMPLATE_SKILLS) | set(report_template_skills()))
)

FIXTURE_REVIEW_PATH = "docs/audits/review.md"
FIXTURE_GUIDE_PATH = "docs/impl-guides/guide.md"
# Where a findings-emitting skill's own template is materialized. Each one is written to
# its own temporary root, so a single fixture path serves all of them without collision.
FIXTURE_REPORT_PATH = "docs/audits/report.md"

# A report template need not document its Handoff — five of them instruct appending it
# instead of showing it — but a report written from one always carries it, and without a
# complete five-field Handoff the artifact is inactive and `analyze` surfaces none of its
# errors. Materializing the template alone would therefore have been vacuous: the audit's
# own reproduction of CR-05 only errors because the report it materialized was active.
SYNTHESIZED_HANDOFF = """
## Handoff
- Source: `operator request`
- Scope: `{scope}`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `none`
"""

# Any fence, not just ```markdown: five of the ten emitting skills open their report
# template with a bare ``` fence, so the ```markdown-only extractor in
# `contract_support.py` would silently see no template for half the corpus.
FENCED_BLOCK = re.compile(r"^```[^\n`]*\n(.*?)^```", re.MULTILINE | re.DOTALL)

# IV-22: three templates gained a worked `## Findings` row with no GFM separator row
# after it, so a report written verbatim renders as two lines of pipe-delimited text
# rather than a table — and `finding_guard` skips separator lines and never requires
# one, so the sweep the same card added is blind to the malformation it introduced.
# These two headings are the ones `references/review-lifecycle.md` obligates every
# findings-emitting template to carry, independent of `test_skill_behaviour.py`'s own
# heading patterns, the same way this file's `FENCED_BLOCK` above already stays
# independent of `contract_support.MARKDOWN_BLOCK` (IV-24's still-open half).
REPORT_TABLE_HEADINGS = (
    re.compile(r"^##\s+Findings\b"),
    re.compile(r"^##\s+Expected effects\b"),
)


def header_row_and_separator(
    content: str, heading: re.Pattern[str]
) -> tuple[str, str] | None:
    """The first `|`-led header row under `heading`, and the line right after it.

    Returns `None` when the heading, or a header row under it, is missing — the
    caller treats that as its own failure rather than skipping the heading silently.
    """
    lines = content.splitlines()
    start = next(
        (i for i, line in enumerate(lines) if heading.match(line.strip())), None
    )
    if start is None:
        return None
    header = next(
        (i for i in range(start + 1, len(lines)) if lines[i].strip().startswith("|")),
        None,
    )
    if header is None or header + 1 >= len(lines):
        return None
    return lines[header], lines[header + 1]


def is_gfm_separator_row(line: str) -> bool:
    """A GFM table separator: pipe-delimited cells holding only `-`, an optional
    leading/trailing `:`, and whitespace — nothing else."""
    cells = line.strip().strip("|").split("|")
    return bool(cells) and all(re.fullmatch(r"\s*:?-+:?\s*", cell) for cell in cells)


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
    # Every findings-emitting template names its own saved path in its `## Expected
    # effects` rows, which is the self-reference CLAUDE.md records: without an entry
    # here the row resolves to a path the materialized fixture is not written to, and
    # `_parse_effects` reads every row as an effect claimed for another report's
    # finding. A missing entry therefore fails loudly rather than passing quietly.
    "docs/audits/code-review-report-v{N}.md": FIXTURE_REPORT_PATH,
    "docs/audits/latest-changes-review-YYYYMMDD-HHMM.md": FIXTURE_REPORT_PATH,
    "docs/audits/product-review-report-v{N}.md": FIXTURE_REPORT_PATH,
    "docs/audits/ux-review-report-v{N}.md": FIXTURE_REPORT_PATH,
    "docs/audits/conversion-review-report-v{N}.md": FIXTURE_REPORT_PATH,
    "docs/audits/legal-review-report-v{N}.md": FIXTURE_REPORT_PATH,
    "docs/audits/vault-review-report-v1.md": FIXTURE_REPORT_PATH,
    "docs/audits/outcome-review-{source-report-name}-YYYYMMDD-HHMM.md": (
        FIXTURE_REPORT_PATH
    ),
    "{every EFF-nn ID this report emits}": "EFF-01, EFF-02, EFF-03",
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


def write(root: Path, relative: str, content: str) -> None:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def fill(template: str) -> str:
    for placeholder, value in TEMPLATE_SUBSTITUTIONS.items():
        template = template.replace(placeholder, value)
    return template


def drop_last_effect_row(content: str) -> str:
    """Remove the last data row of a materialized report's `## Expected effects` table.

    The probe the sweep is settled with: a template whose rows already match its findings
    must go red when one row leaves, or the check is reading nothing.
    """
    lines = content.splitlines()
    start = next(
        i for i, line in enumerate(lines) if line.strip() == "## Expected effects"
    )
    end = next(
        (i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")),
        len(lines),
    )
    last = max(
        i
        for i in range(start + 1, end)
        if lines[i].strip().startswith("|") and GUARD.PLAIN_REF.search(lines[i])
    )
    return "\n".join(lines[:last] + lines[last + 1 :]) + "\n"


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
        # not just the last commit.
        self.assertIn("github.event.before", workflow)
        self.assertIn("0000000000000000000000000000000000000000", workflow)
        self.assertIn('base="$before"', workflow)
        # The `before`-unavailable cases resolve to a merge-base, which spans a
        # range, and a base that cannot be resolved at all fails the step rather
        # than silently narrowing it.
        self.assertIn("git merge-base origin/main HEAD", workflow)
        self.assertIn("github.event.pull_request.base.sha", workflow)

        step = extract_workflow_step(workflow, GUARD_BASE_STEP_NAME)

        # IV-07: assert the absence of a single-commit base AS A CLASS. The former
        # test forbade a four-element denylist of spellings ('HEAD^', 'HEAD~1',
        # 'HEAD~"1"', 'HEAD^1') while its own comment claimed to assert the class;
        # `HEAD~`, `HEAD@{1}`, and any subshell-computed single commit all passed it,
        # because a denylist can only ever name the spellings someone already thought
        # of. An allowlist derived from the invariant closes every spelling at once:
        # collect every `base=` assignment the step actually makes and require each
        # right-hand side to be one of the three the design uses. Any other value —
        # literal or computed — fails by construction, because it is absent from the
        # set rather than present on a list.
        assignments = GUARD_BASE_ASSIGNMENT.findall(step)
        self.assertTrue(assignments, "no base= assignment found in the guard-base step")
        for value in assignments:
            with self.subTest(assignment=value):
                self.assertIn(
                    value,
                    APPROVED_GUARD_BASE_ASSIGNMENTS,
                    f'base="{value}" is not one of the three approved guard-base '
                    "expressions (the PR base sha, $before, or $merged); any other "
                    "right-hand side narrows the immutability guard to fewer commits "
                    "than the pushed range on some event",
                )
        # Scoped to the guard-base step itself, not the whole file: a fail-loud
        # branch elsewhere in the workflow must not satisfy this by accident, which
        # is how the old `assertIn("exit 1", workflow)` stayed green with the guard
        # step's own fail-loud branch deleted.
        self.assertIn("exit 1", step)

        # IV-06/IV-11: on `main`, a push whose `before` is unavailable — a
        # force-push, or the branch's first push — resolves to the merge-base, which
        # after checkout already equals HEAD. That empty range has no guarded
        # subject at all and must fail the step on a push, while workflow_dispatch's
        # own empty range is an honest re-run of an already-guarded commit and stays
        # a notice. Assert the structure, not just the vocabulary: the push check
        # must sit inside the HEAD-equality branch, before the notice, with its own
        # `exit 1` between the two — otherwise a push could fall through to the same
        # notice-and-pass path dispatch uses.
        head_equal_index = step.index(
            '"$(git rev-parse "$base")" = "$(git rev-parse HEAD)"'
        )
        push_check_index = step.index(
            '"${{ github.event_name }}" = "push"', head_equal_index
        )
        notice_index = step.index("::notice::", head_equal_index)
        self.assertLess(head_equal_index, push_check_index)
        self.assertLess(push_check_index, notice_index)
        self.assertIn(
            "exit 1",
            step[push_check_index:notice_index],
            "a push event whose base resolves to HEAD must fail the step before "
            "the workflow_dispatch notice-and-pass branch is reached",
        )

    def test_coverage_source_pins_tools_and_references(self) -> None:
        """IV-08: nothing in the suite pinned `[tool.coverage.run] source`, so
        deleting those two lines left all 362 tests AND both coverage-floor gates
        green — a full run's percentages are identical with and without `source`,
        because only the `--include=` exclusion the floors use can tell the two
        configs apart, and nothing exercises that comparison. `pyproject.toml`'s
        sibling config file (`.github/workflows/tests.yml`) is already pinned by
        `test_ci_runs_the_lossless_guard`; this is the same obligation for the file
        that names it. Parsed with `tomllib`, never grepped, so a reordering or an
        added comment cannot defeat the assertion.
        """
        config = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        source = (
            config.get("tool", {}).get("coverage", {}).get("run", {}).get("source", [])
        )
        self.assertIn("tools", source)
        self.assertIn("references", source)


class DocumentedTemplateTests(unittest.TestCase):
    """The templates the delivery skills prescribe must pass the check they mandate."""

    def collect_templates(self) -> dict[str, str]:
        found: dict[str, str] = {}
        for skill in DELIVERY_TEMPLATE_SKILLS:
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


class DocumentedReportTemplateTests(unittest.TestCase):
    """CR-05 — a template a skill documents must pass the check that same skill mandates.

    `DocumentedTemplateTests` above materializes the delivery chain, whose three templates
    only make sense composed together. A findings-emitting skill's template is a whole
    report on its own, so each one is materialized into its own root and checked alone.
    The subject set is `TEMPLATE_SKILLS` minus the delivery chain — derived from
    `findings_emitters()`, so an eleventh emitter is covered the moment it exists, which
    is the half of CR-05 that outlives the four defects it found.
    """

    def report_skills(self) -> tuple[str, ...]:
        return tuple(
            skill for skill in TEMPLATE_SKILLS if skill not in DELIVERY_TEMPLATE_SKILLS
        )

    def report_template(self, skill: str) -> str:
        """The one fenced block documenting `skill`'s own findings report."""
        heading = findings_emitters(skill_texts())[skill]
        text = (ROOT / skill / "SKILL.md").read_text(encoding="utf-8")
        blocks = [
            block
            for block in FENCED_BLOCK.findall(text)
            if any(line.strip() == heading for line in block.splitlines())
        ]
        self.assertEqual(
            len(blocks),
            1,
            f"{skill}/SKILL.md carries {len(blocks)} fenced blocks documenting "
            f"{heading!r}; exactly one is the report template",
        )
        return fill(blocks[0])

    def materialize_report(self, root: Path, skill: str) -> str:
        """Write `skill`'s template as the report a producing agent would save.

        The five-field Handoff the skill mandates is appended when the template does not
        document one itself; without it the artifact is inactive and `analyze` reports
        none of its errors, which would make this whole sweep pass on any template at all.
        """
        content = self.report_template(skill)
        write(root, FIXTURE_REPORT_PATH, content)
        artifact = GUARD.parse_artifact(root, root / FIXTURE_REPORT_PATH)
        if set(artifact.handoff) != GUARD.HANDOFF_FIELDS:
            content += SYNTHESIZED_HANDOFF.format(
                scope=", ".join(artifact.findings) or "none"
            )
            write(root, FIXTURE_REPORT_PATH, content)
        return content

    def report_errors(self, skill: str, mutate: object = None) -> list[str]:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            content = self.materialize_report(root, skill)
            if callable(mutate):
                write(root, FIXTURE_REPORT_PATH, mutate(content))
            return list(GUARD.analyze(root).errors)

    def test_template_skills_unions_the_emitters_with_the_delivery_chain(self) -> None:
        """The trap CR-05's remedy carries: `findings_emitters()` excludes `impl-guide`
        and `start-impl`, so a replacement rather than a union would drop two delivery
        templates that were already covered."""
        emitters = set(report_template_skills())
        self.assertNotIn("impl-guide", emitters)
        self.assertNotIn("start-impl", emitters)
        self.assertLessEqual(emitters, set(TEMPLATE_SKILLS))
        self.assertLessEqual(set(DELIVERY_TEMPLATE_SKILLS), set(TEMPLATE_SKILLS))
        self.assertGreaterEqual(
            len(emitters),
            10,
            "the emitting set shrank; a sweep with fewer subjects than CR-05 measured "
            "is a parser that stopped matching, not a corpus that got smaller",
        )

    def test_every_documented_report_template_passes_the_lossless_check(self) -> None:
        skills = self.report_skills()
        self.assertTrue(skills, "no report template discovered; the sweep is vacuous")
        for skill in skills:
            with self.subTest(skill=skill):
                self.assertEqual(self.report_errors(skill), [])

    def test_every_template_pairs_each_finding_row_with_an_expected_effect(
        self,
    ) -> None:
        """The specific rule CR-05 found broken, asserted as a count rather than as an
        absence of errors, so a template that documents no findings at all cannot pass
        this by having nothing to pair."""
        for skill in self.report_skills():
            with self.subTest(skill=skill), TemporaryDirectory() as directory:
                root = Path(directory)
                self.materialize_report(root, skill)
                artifact = GUARD.parse_artifact(root, root / FIXTURE_REPORT_PATH)
                self.assertTrue(
                    artifact.findings,
                    f"{skill}'s template documents no finding row; the worked pair "
                    "is what teaches the obligation",
                )
                self.assertEqual(
                    sorted(artifact.effects),
                    sorted(
                        f"{FIXTURE_REPORT_PATH}#{finding}"
                        for finding in artifact.findings
                    ),
                )

    def test_every_findings_and_effects_table_has_a_separator_row(self) -> None:
        """IV-22: three templates gained a worked `## Findings` row with no GFM
        separator, so a report written verbatim from them renders as two lines of
        pipe-delimited text rather than a table — and `finding_guard` skips
        separator lines and never requires one, so the sweep the same card added is
        blind to the malformation it introduced. One predicate over both obligated
        headings, run across every report template this class materializes, so the
        templates that are correct today do not pass only by accident either.
        """
        for skill in self.report_skills():
            with self.subTest(skill=skill), TemporaryDirectory() as directory:
                root = Path(directory)
                content = self.materialize_report(root, skill)
                for heading in REPORT_TABLE_HEADINGS:
                    with self.subTest(skill=skill, heading=heading.pattern):
                        found = header_row_and_separator(content, heading)
                        self.assertIsNotNone(
                            found,
                            f"{skill}: no header row found under {heading.pattern!r}",
                        )
                        assert found is not None
                        header, separator = found
                        self.assertTrue(
                            is_gfm_separator_row(separator),
                            f"{skill}'s table under {heading.pattern!r} has no GFM "
                            f"separator row immediately after its header row "
                            f"{header!r}; it renders as pipe-delimited text, not a "
                            "table",
                        )

    def test_dropping_one_expected_effect_row_reddens_every_template(self) -> None:
        """Non-vacuity, once per template: each row is load-bearing on its own.

        Probing one skill would prove only that one row matters — the narrow-guard shape
        this repository has now paid for five times. Before this class existed the whole
        corpus could lose its effects rows with the suite green, which is exactly how four
        templates shipped a table the check they mandate rejects.
        """
        for skill in self.report_skills():
            with self.subTest(skill=skill):
                errors = self.report_errors(skill, mutate=drop_last_effect_row)
                self.assertTrue(
                    any("every emitted finding needs one row" in e for e in errors),
                    f"removing an expected-effects row from {skill}'s template left the "
                    f"check quiet: {errors}",
                )

    def test_only_the_guide_template_defines_cards_in_a_report(self) -> None:
        """The `### IMPL-nn:` colon rule, swept over the newly covered templates too: a
        report that discusses a card writes `### IMPL-nn — …`, because the colon form
        creates card identity and would demand a source finding the report cannot own."""
        for skill in self.report_skills():
            with self.subTest(skill=skill), TemporaryDirectory() as directory:
                root = Path(directory)
                self.materialize_report(root, skill)
                self.assertEqual(GUARD.analyze(root).cards, {})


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
        exemption. See `tests/contract_support.py`'s `tracked_markdown_records` and
        `active_instruction_markdown` for why the sweep is tracked-only and read as
        NUL records.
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


if __name__ == "__main__":
    unittest.main()
