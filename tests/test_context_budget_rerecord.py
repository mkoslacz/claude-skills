"""The bookkeeping writer preserves history and refuses unreviewed budget changes."""

from __future__ import annotations

import ast
import copy
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from tests import test_skill_behaviour as behaviour
from tests.test_version_consistency import context_ledger_defects
from tools import context_budget_rerecord as writer

ROOT = Path(__file__).resolve().parents[1]
RETAINED = (
    "B0",
    "B2",
    "B5",
    "CUTOVER",
    "GREEN_CONTROL",
    "PIECE1",
    "CONTINUATION",
    "IV_ROUND2",
    "V4_CONTRACTS",
)
#: The one measurement input the synthetic component window moves. It is on every
#: family maximum's mandatory path (asserted below), so the writer's shared-path
#: half of `narrative_component_defects` has something real to require.
SHARED_INPUT = "references/review-lifecycle.md"
AUTHOR = ("-c", "user.email=budget@example.com", "-c", "user.name=Budget Test")


def write_budget(root, budget):
    """The writer's own serialization, so an unchanged `apply` re-emits these bytes."""
    (root / writer.FIXTURE).write_text(
        json.dumps(budget, indent=2, ensure_ascii=True) + "\n", encoding="utf-8"
    )


def commit_all(root, message):
    writer.git(root, "add", "-A")
    writer.git(root, *AUTHOR, "commit", "-q", "-m", message)
    return writer.git(root, "rev-parse", "HEAD").decode().strip()


def align_acknowledgements(root):
    """Give every family below the headroom fraction an acknowledgement matching its
    own current headroom, and remove one from every family at or above it.

    These tests were written when no family sat below the fraction. That premise
    stopped holding the first time a mandatory-path file grew enough to push one
    under the line, and it is the sandbox's real state rather than a copied string:
    the sandbox copies the live skill and reference files, so `apply` refuses in
    every test for a missing acknowledgement that has nothing to do with what the
    test asserts. Deriving the figure here keeps each sandbox self-consistent as its
    own maxima are mutated, and leaves the two tests that are *about* the
    acknowledgement free to set their own afterwards.
    """
    fixture = root / writer.FIXTURE
    budget = json.loads(fixture.read_text(encoding="utf-8"))
    fraction = budget.get("headroom_rule_fraction")
    if not isinstance(fraction, (int, float)):
        return
    live = writer.measure(root).maxima
    for name, spec in budget.get("families", {}).items():
        ceiling = spec.get("ceiling_bytes")
        measured = live.get(name)
        if not isinstance(ceiling, int) or not ceiling or measured is None:
            continue
        headroom = ceiling - measured[0]
        if headroom / ceiling < float(fraction):
            spec["headroom_acknowledgement"] = (
                f"{headroom:,} B — derived by the test harness from this sandbox's "
                "own live maximum."
            )
        else:
            spec.pop("headroom_acknowledgement", None)
    write_budget(root, budget)


def build_synthetic_history(template):
    """A sandbox repository whose whole Git history is made here, from today's files.

    Nothing in it is read from this repository's history: the product files are
    copied from the working tree, and the three commits every writer path needs
    are made in the sandbox itself —

    - `base`: the commit the flow-speed receipts measure from, whose fixture
      records exactly the ceilings those receipts name as the ceiling before them;
    - `start`: the component window's start, `SHARED_INPUT` one byte shorter;
    - `head`: today's bytes, the commit `measured_at_commit` names, so the newest
      `current_remeasure` entry claims exactly the one byte `start..head` moved.

    HEAD is then left unborn with an empty index — the state of a fresh `git init`
    sandbox, in which `head_commit` resolves nothing — while the three commits stay
    addressable by hash for `--since`, `measure_commit` and `git show`.
    """
    paths = [
        *ROOT.glob("*/SKILL.md"),
        *ROOT.glob("references/*.md"),
        *(ROOT / path for path in (*writer.OUTPUTS, writer.FAMILIES)),
    ]
    for source in paths:
        target = template / source.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    writer.git(template, "init", "-q")
    align_acknowledgements(template)
    budget = json.loads((template / writer.FIXTURE).read_bytes())

    flow_speed_base = copy.deepcopy(budget)
    for spec in flow_speed_base["families"].values():
        spec["ceiling_bytes"] = spec[writer.RECEIPT]["previous_ceiling_bytes"]
    write_budget(template, flow_speed_base)
    base = commit_all(template, "flow-speed receipt base")

    shared = template / SHARED_INPUT
    full = shared.read_bytes()
    shared.write_bytes(full[:-1])
    write_budget(template, budget)
    start = commit_all(template, "component window start")
    shared.write_bytes(full)
    head = commit_all(template, "measured tree")

    skills = len(list(template.glob("*/SKILL.md")))
    budget[writer.MEASURED_AT_COMMIT] = (
        f"context budget measured on the committed tree of {head} — "
        f"{skills} installed skills."
    )
    budget[writer.CURRENT_REMEASURE] = (
        f"{budget[writer.CURRENT_REMEASURE]}  ||  synthetic window from {start} to "
        f"{head}: `{SHARED_INPUT}` +1 B ({len(full) - 1:,} -> {len(full):,})"
    )
    write_budget(template, budget)
    writer.git(template, "symbolic-ref", "HEAD", "refs/heads/sandbox")
    writer.git(template, "read-tree", "--empty")
    return base, start, head


class ContextBudgetRerecordTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        directory = tempfile.TemporaryDirectory(prefix="context-budget-history-")
        cls.addClassCleanup(directory.cleanup)
        cls.template = Path(directory.name).resolve() / "template"
        cls.flow_speed_base, cls.window_start, cls.head = build_synthetic_history(
            cls.template
        )
        cls.live = writer.measure(cls.template)
        cls.budget = json.loads((cls.template / writer.FIXTURE).read_bytes())
        for family, (_, skill) in cls.live.maxima.items():
            assert SHARED_INPUT in cls.live.paths[skill], (family, skill)

    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix="context-budget-test-")
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve() / "repo"
        shutil.copytree(self.template, self.root, symlinks=True)
        # The receipts' ceiling-in-force reader names one commit; point it at the
        # sandbox's own base instead of a commit of this repository's history.
        redirect = patch.object(
            behaviour,
            "FLOW_SPEED_CONTEXT_REMEASUREMENT_BASE_COMMIT",
            self.flow_speed_base,
        )
        redirect.start()
        self.addCleanup(redirect.stop)
        self.ceilings = re.findall(
            rb'"ceiling_bytes": \d+', (self.root / writer.FIXTURE).read_bytes()
        )

    def tearDown(self):
        self.assertEqual(
            re.findall(
                rb'"ceiling_bytes": \d+', (self.root / writer.FIXTURE).read_bytes()
            ),
            self.ceilings,
        )

    def invoke(self, command="apply", *extra):
        output = io.StringIO()
        args = [command, "--root", str(self.root), "--json", *extra]
        if (
            command == "apply"
            and "--since" not in extra
            and "--advance-provenance" not in extra
        ):
            args.extend(("--since", self.head))
        with redirect_stdout(output), redirect_stderr(output):
            status = writer.main(args)
        return status, json.loads(output.getvalue())

    def snapshot(self):
        return {path: (self.root / path).read_bytes() for path in writer.OUTPUTS}

    def commit(self, message, *paths):
        writer.git(self.root, "add", "--", *(paths or (".",)))
        writer.git(self.root, *AUTHOR, "commit", "-q", "-m", message)
        return writer.git(self.root, "rev-parse", "HEAD").decode().strip()

    def assert_aligned_baseline(self):
        """The sandbox's working files carry exactly the fixture's recorded maxima."""
        budget = json.loads((self.root / writer.FIXTURE).read_bytes())
        recorded = {
            family: (spec["measured_max_bytes"], spec["measured_max_skill"])
            for family, spec in budget["families"].items()
        }
        self.assertEqual(writer.measure(self.root).maxima, recorded)

    def edit_budget(self, mutate):
        path = self.root / writer.FIXTURE
        budget = json.loads(path.read_bytes())
        mutate(budget)
        path.write_text(json.dumps(budget, indent=2, ensure_ascii=True) + "\n")

    def grow(self, path="references/review-lifecycle.md", count=1, align=True):
        """`align=False` for the two tests whose subject IS the acknowledgement: one
        needs it missing so the refusal fires, the other needs its own stale figure kept."""
        # Bookkeeping needs only one changed byte. Larger default growth can cross
        # a real headroom floor and mask the unrelated assertion under test; floor
        # and ceiling refusal tests derive their own explicit growth below.
        with (self.root / path).open("ab") as stream:
            stream.write(b"\n" + b"x" * (count - 1))
        if align:
            align_acknowledgements(self.root)

    def assert_refused(self, *args, contains):
        before = self.snapshot()
        status, result = self.invoke("apply", *args)
        self.assertEqual(status, 2, result)
        self.assertIn(contains, "\n".join(result["defects"]))
        self.assertEqual(result["changed_paths"], [])
        self.assertEqual(self.snapshot(), before)
        return result

    def test_apply_on_unchanged_tree_writes_nothing(self):
        before = self.snapshot()
        mtimes = {
            path: (self.root / path).stat().st_mtime_ns for path in writer.OUTPUTS
        }
        status, result = self.invoke()
        self.assertEqual(status, 0, result)
        self.assertEqual(result["changed_paths"], [])
        self.assertEqual(before, self.snapshot())
        self.assertEqual(
            mtimes,
            {path: (self.root / path).stat().st_mtime_ns for path in writer.OUTPUTS},
        )
        status, result = self.invoke("check")
        self.assertEqual((status, result["defects"]), (0, []), result)

    def test_ceiling_breach_refuses_without_writing(self):
        ceiling = self.budget["families"]["review"]["ceiling_bytes"]
        self.grow(
            "redo-code-review/SKILL.md", ceiling - self.live.maxima["review"][0] + 1
        )
        result = self.assert_refused(contains="review: ceiling")
        self.assertIn(str(ceiling), "\n".join(result["defects"]))
        self.assertIn(str(ceiling + 1), "\n".join(result["defects"]))

    def test_check_names_each_stale_field_and_never_writes(self):
        for kind in ("measured_max_bytes", "mandatory_path_bytes", "CLAUDE.md"):
            with self.subTest(field=kind):
                original = self.snapshot()
                if kind == "measured_max_bytes":
                    self.edit_budget(
                        lambda budget, kind=kind: budget["families"][
                            "review"
                        ].__setitem__(kind, self.live.maxima["review"][0] + 1)
                    )
                elif kind == "mandatory_path_bytes":
                    self.edit_budget(
                        lambda budget, kind=kind: budget[
                            "mandated_delivery_round"
                        ].__setitem__(kind, budget["mandated_delivery_round"][kind] + 1)
                    )
                else:
                    path = self.root / "CLAUDE.md"
                    value = self.live.maxima["review"][0]
                    path.write_text(
                        path.read_text().replace(
                            f"`review` is {value:,}", f"`review` is {value + 1:,}"
                        )
                    )
                mutated = self.snapshot()
                status, result = self.invoke("check")
                self.assertEqual(status, 1, result)
                self.assertIn(kind, "\n".join(result["defects"]))
                self.assertEqual(self.snapshot(), mutated)
                for path, data in original.items():
                    (self.root / path).write_bytes(data)

    def test_growth_passes_all_existing_readers_and_accumulates_from_since(self):
        self.grow()
        status, result = self.invoke(
            "apply", "--round-label", "wave 3", "--guide", "guide.md"
        )
        self.assertEqual(status, 0, result)
        self.assertEqual(set(result["changed_paths"]), set(writer.OUTPUTS))
        self.assertEqual(
            (result["round_label"], result["guide"]), ("wave 3", "guide.md")
        )
        with writer.reader_at(self.root):
            budget = behaviour.load_fixture("context-budget.json")
            for reader in (
                behaviour.green_control_context_remeasurement_defects,
                behaviour.mandated_delivery_round_defects,
                behaviour.headroom_acknowledgement_defects,
                behaviour.headroom_rule_defects,
                behaviour.recorded_ceiling_defects,
            ):
                self.assertEqual(reader(budget), [], reader.__name__)
        self.assertEqual(context_ledger_defects(self.root), [])
        for family, before in self.budget["families"].items():
            previous = before[writer.RECEIPT]["component_deltas"]
            current = budget["families"][family][writer.RECEIPT]["component_deltas"]
            for path, delta in previous.items():
                self.assertEqual(
                    current[path],
                    delta + (1 if path == "references/review-lifecycle.md" else 0),
                )
        # Frozen fields and narratives are preserved, not just ceilings.
        restored = copy.deepcopy(budget)
        for family, before in self.budget["families"].items():
            after = restored["families"][family]
            for field in (
                "measured_max_bytes",
                "measured_max_skill",
                writer.RECEIPT,
                writer.RECEIPT + "_rationale",
            ):
                after[field] = before[field]
        restored["mandated_delivery_round"] = self.budget["mandated_delivery_round"]
        # The acknowledgement is a derived figure, not a retained constant: the harness
        # writes the sandbox's own headroom and the live fixture carries the tree's.
        # Comparing them would assert that two different maxima produce one number.
        for name, after in restored["families"].items():
            before = self.budget["families"][name]
            if (
                "headroom_acknowledgement" in after
                or "headroom_acknowledgement" in before
            ):
                after.pop("headroom_acknowledgement", None)
                before = dict(before)
                before.pop("headroom_acknowledgement", None)
                self.budget["families"][name] = before
        self.assertEqual(restored, self.budget)
        self.assertEqual(
            (self.root / writer.FAMILIES).read_bytes(),
            (self.template / writer.FAMILIES).read_bytes(),
        )
        original_claude = (self.template / "CLAUDE.md").read_text()
        current_claude = (self.root / "CLAUDE.md").read_text()
        self.assertEqual(
            original_claude.split("## Gotchas")[1],
            current_claude.split("## Gotchas")[1],
        )

    def test_nine_retained_constants_stay_byte_identical(self):
        original = (self.root / writer.MODULE).read_text()
        self.grow()
        status, result = self.invoke()
        self.assertEqual(status, 0, result)
        current = (self.root / writer.MODULE).read_text()
        for prefix in RETAINED:
            name = prefix + "_CONTEXT_REMEASUREMENT_HISTORY"
            left, right = writer.literal_span(original, name)
            new_left, new_right = writer.literal_span(current, name)
            self.assertEqual(original[left:right], current[new_left:new_right], name)
        left, right = writer.literal_span(original)
        new_left, new_right = writer.literal_span(current)
        self.assertEqual(
            re.findall(r'^\s*"previous_[^\n]+', original[left:right], re.M),
            re.findall(r'^\s*"previous_[^\n]+', current[new_left:new_right], re.M),
        )
        self.assertEqual(original[:left], current[:new_left])
        self.assertEqual(original[right:], current[new_right:])
        formatted = subprocess.run(
            [
                sys.executable,
                "-m",
                "ruff",
                "format",
                "--stdin-filename",
                writer.MODULE,
                "-",
            ],
            input=current,
            text=True,
            capture_output=True,
            check=True,
            cwd=ROOT,
        ).stdout
        self.assertEqual(formatted, current)

    def test_floor_violation_names_both_figures(self):
        # Derived, not tuned: a hard-coded growth constant is a snapshot of the
        # family's maximum on the day it was written, so every round that grows a
        # mandatory-path reference re-tunes it.  `test_ceiling_breach_refuses_without_writing`
        # already derives its own growth from `self.live.maxima`; this does the same.
        # One byte past what the ceiling can floor is the smallest violation that
        # names both figures: ceiling / 1.10 rounded down, plus one.
        ceiling = self.budget["families"]["experience"]["ceiling_bytes"]
        target = ceiling * 10 // 11 + 1
        self.grow(
            "conversion-review/SKILL.md", target - self.live.maxima["experience"][0]
        )
        # Derived through the SAME helper the tool reads, not a second copy of the
        # arithmetic: `target * 11 // 10` truncates the product before rounding, so it
        # disagreed with `headroom_rule_floor` by 1,000 B whenever `max * 1.10` landed
        # just above a 1,000 boundary — which round 21's re-floor of `experience` made
        # it do, turning this assertion red against a tool that was right.
        floor = behaviour.headroom_rule_floor(
            target, float(self.budget["headroom_rule_fraction"])
        )
        result = self.assert_refused(
            contains=(
                f"experience: ceiling {ceiling:,} B is below the {floor:,} B floor"
            )
        )
        self.assertIn(f"{target:,}", "\n".join(result["defects"]))

    def test_newly_owed_acknowledgement_refuses(self):
        # Below 10% of the ceiling, while still above the separate 1.10 floor. Pick
        # whichever family currently has the largest live headroom share, derived from
        # `self.live.maxima` and `self.budget`, so a family already under the line in
        # the live tree — which cannot demonstrate becoming *newly* owed — is never the
        # one a hard-coded name would remove by crossing the line itself.
        family = max(
            self.budget["families"],
            key=lambda name: (
                (
                    self.budget["families"][name]["ceiling_bytes"]
                    - self.live.maxima[name][0]
                )
                / self.budget["families"][name]["ceiling_bytes"]
            ),
        )
        ceiling = self.budget["families"][family]["ceiling_bytes"]
        skill = self.live.maxima[family][1]
        size = ceiling * 9 // 10 + 1
        self.grow(
            f"{skill}/SKILL.md",
            size - self.live.maxima[family][0],
            align=False,
        )
        self.assert_refused(contains=f"{family} has {ceiling - size:,} B of headroom")

    def test_old_since_refuses_instead_of_rewriting_attribution(self):
        # `window_start` is the sandbox commit one byte short on every family
        # maximum's path, so its maxima are not the ones the fixture records.
        result = self.assert_refused(
            "--since", self.window_start, contains="review: --since maximum"
        )
        defects = "\n".join(result["defects"])
        self.assertIn(str(self.live.maxima["review"][0]), defects)
        self.assertIn(str(self.live.maxima["review"][0] - 1), defects)

    def test_invalid_since_refuses_before_writes(self):
        self.assert_refused("--since", "not-a-commit", contains="rev-parse")

    def test_handover_needs_explicit_allowance(self):
        target = "legal-review"
        target_size = sum(self.live.paths[target].values())
        self.grow(
            f"{target}/SKILL.md", self.live.maxima["experience"][0] - target_size + 1
        )
        self.assert_refused(contains="requires --allow-handover")
        status, result = self.invoke("apply", "--allow-handover")
        self.assertEqual(status, 0, result)
        current = json.loads((self.root / writer.FIXTURE).read_bytes())
        spec = current["families"]["experience"]
        self.assertEqual(spec["measured_max_skill"], target)
        self.assertEqual(
            sum(spec[writer.RECEIPT]["component_deltas"].values()),
            spec[writer.RECEIPT]["delta_bytes"],
        )
        self.assertNotIn("previous_measured_max_skill", spec[writer.RECEIPT])

    def handover_from(self, start):
        target = "legal-review"
        recorded = self.live.maxima["experience"][1]

        def name_ends(budget):
            receipt = budget["families"]["experience"][writer.RECEIPT]
            receipt["previous_measured_max_skill"] = start
            receipt["current_measured_max_skill"] = recorded

        self.edit_budget(name_ends)
        target_size = sum(self.live.paths[target].values())
        self.grow(
            f"{target}/SKILL.md", self.live.maxima["experience"][0] - target_size + 1
        )
        status, result = self.invoke("apply", "--allow-handover")
        self.assertEqual(status, 0, result)
        current = json.loads((self.root / writer.FIXTURE).read_bytes())
        return current["families"]["experience"][writer.RECEIPT]

    def test_a_second_handover_moves_the_receipts_current_skill(self):
        receipt = self.handover_from("ux-review")
        self.assertEqual(
            (
                receipt["previous_measured_max_skill"],
                receipt["current_measured_max_skill"],
            ),
            ("ux-review", "legal-review"),
        )

    def test_a_handover_back_to_the_receipts_start_drops_both_skill_ends(self):
        receipt = self.handover_from("legal-review")
        self.assertEqual(
            sorted(
                set(receipt)
                & {"previous_measured_max_skill", "current_measured_max_skill"}
            ),
            [],
        )

    def test_stale_provenance_with_a_resolved_head_refuses(self):
        # IV-02: every other sandbox in this module leaves `HEAD` unresolved
        # (a fresh `git init` with no commit), so the guard's `head_commit(root)
        # is not None` half never fires anywhere else here. Give this one
        # sandbox an actual commit — its hash cannot be one of the 40-hex
        # commits `measured_at_commit` already names, so it disagrees by
        # construction — and confirm the guard refuses once a maximum moves.
        writer.git(self.root, "config", "user.email", "budget@example.com")
        writer.git(self.root, "config", "user.name", "Budget Test")
        writer.git(self.root, "commit", "--allow-empty", "-q", "-m", "resolvable head")
        self.grow()
        self.assert_refused(contains="does not name the current HEAD")

    def test_explicit_provenance_advance_uses_two_real_committed_git_passes(self):
        self.assert_committed_provenance_advance(single_input=False)

    def test_explicit_provenance_advance_accepts_one_changed_mandatory_input(self):
        self.assert_committed_provenance_advance(single_input=True)

    def assert_committed_provenance_advance(self, *, single_input):
        self.assert_aligned_baseline()
        baseline_budget = json.loads((self.root / writer.FIXTURE).read_bytes())
        baseline_current = baseline_budget[writer.CURRENT_REMEASURE]
        baseline_ceilings = {
            family: spec["ceiling_bytes"]
            for family, spec in baseline_budget["families"].items()
        }
        baseline = self.commit("aligned context baseline")

        self.grow("references/runtime-execution.md", align=False)
        if not single_input:
            self.grow("redo-code-review/SKILL.md", count=17, align=False)
        code_head = self.commit(
            "real mandatory-path change",
            "references/runtime-execution.md",
            "redo-code-review/SKILL.md",
        )
        self.assertNotEqual(code_head, baseline)

        # Neither path contributes measurement bytes. The explicit route must leave
        # both admissible while it insists that every actual measurement input is at
        # HEAD.
        claude = self.root / "CLAUDE.md"
        claude.write_text(claude.read_text() + "\nConcurrent operator note.\n")
        staged_guide = "docs/impl-guides/staged-impl-guide-20260909-2200.md"
        guide = self.root / staged_guide
        guide.parent.mkdir(parents=True, exist_ok=True)
        guide.write_text("# Staged guide\n")
        writer.git(self.root, "add", "--", staged_guide)

        status, interim = self.invoke("apply", "--advance-provenance")
        self.assertEqual(status, 0, interim)
        self.assertEqual(set(interim["changed_paths"]), set(writer.OUTPUTS))
        self.assertEqual(
            interim["provenance"],
            {
                "state": "interim_requires_output_commit",
                "verified": False,
                "head": code_head,
                "next_action": (
                    "Commit the changed context-budget outputs, then rerun apply "
                    "--advance-provenance to derive and verify their committed HEAD."
                ),
            },
        )
        interim_budget = json.loads((self.root / writer.FIXTURE).read_bytes())
        self.assertEqual(
            interim_budget[writer.MEASURED_AT_COMMIT],
            baseline_budget[writer.MEASURED_AT_COMMIT],
        )
        self.assertEqual(interim_budget[writer.CURRENT_REMEASURE], baseline_current)
        self.assertEqual(
            claude.read_text().splitlines().count("Concurrent operator note."), 1
        )
        self.assertIn(
            staged_guide,
            writer.git(self.root, "diff", "--cached", "--name-only").decode().split(),
        )

        before_refusal = self.snapshot()
        status, uncommitted = self.invoke("apply", "--advance-provenance")
        self.assertEqual(status, 2, uncommitted)
        self.assertEqual(
            uncommitted["defects"],
            [
                "the interim fixture and module mirror differ from HEAD; commit the "
                "context-budget outputs before the final --advance-provenance pass"
            ],
        )
        self.assertEqual(self.snapshot(), before_refusal)

        writer.git(self.root, "reset", "-q", "HEAD", "--", staged_guide)
        output_head = self.commit("interim context-budget outputs", *writer.OUTPUTS)
        status, final = self.invoke("apply", "--advance-provenance")
        self.assertEqual(status, 0, final)
        self.assertEqual(final["changed_paths"], [writer.FIXTURE])
        self.assertEqual(
            final["provenance"],
            {
                "state": "final_verified",
                "verified": True,
                "head": output_head,
                "next_action": None,
            },
        )

        final_budget = json.loads((self.root / writer.FIXTURE).read_bytes())
        self.assertEqual(
            {
                family: spec["ceiling_bytes"]
                for family, spec in final_budget["families"].items()
            },
            baseline_ceilings,
        )
        self.assertTrue(
            final_budget[writer.CURRENT_REMEASURE].startswith(
                baseline_current + "  ||  "
            )
        )
        self.assertIn(output_head, final_budget[writer.MEASURED_AT_COMMIT])
        self.assertIn(output_head, final_budget[writer.CURRENT_REMEASURE])
        self.assertIn(baseline, final_budget[writer.CURRENT_REMEASURE])
        self.assertEqual(
            len(
                [
                    path
                    for path, (was, now) in writer.component_claims(
                        final_budget[writer.CURRENT_REMEASURE]
                    ).items()
                    if was != now
                ]
            ),
            1 if single_input else 2,
        )
        self.assertEqual(writer.check(self.root), [])
        with writer.reader_at(self.root):
            self.assertEqual(behaviour.fixture_provenance_defects(final_budget), [])

        self.commit("final verified provenance", writer.FIXTURE)
        status, repeated = self.invoke("apply", "--advance-provenance")
        self.assertEqual(status, 0, repeated)
        self.assertEqual(repeated["changed_paths"], [])
        self.assertEqual(repeated["provenance"]["state"], "final_verified")
        self.assertTrue(repeated["provenance"]["verified"])

    def test_explicit_provenance_advance_refuses_a_dirty_measurement_input(self):
        self.assert_aligned_baseline()
        self.commit("aligned context baseline")
        self.grow("references/runtime-execution.md", align=False)
        before = self.snapshot()
        status, result = self.invoke("apply", "--advance-provenance")
        self.assertEqual(status, 2, result)
        self.assertEqual(result["changed_paths"], [])
        self.assertFalse(result["provenance"]["verified"])
        self.assertIn(
            "dirty inputs: references/runtime-execution.md",
            "\n".join(result["defects"]),
        )
        self.assertEqual(self.snapshot(), before)

    def test_component_off_maximum_path_refuses(self):
        self.edit_budget(
            lambda budget: budget["families"]["review"][writer.RECEIPT][
                "component_deltas"
            ].__setitem__("references/absent.md", 0)
        )
        self.assert_refused(
            contains="review: component references/absent.md (+0 B) off"
        )

    def test_a_non_path_component_cannot_impersonate_a_handover(self):
        self.edit_budget(
            lambda budget: budget["families"]["review"][writer.RECEIPT][
                "component_deltas"
            ].__setitem__("README.md", 0)
        )
        self.assert_refused(contains="review: component README.md (+0 B) off")

    def test_malformed_literal_refuses_before_any_write(self):
        path = self.root / writer.MODULE
        original = path.read_text()
        start, end = writer.literal_span(original)
        for literal in ('{"review": {', '{"review": !!!}'):
            with self.subTest(literal=literal):
                path.write_text(original[:start] + literal + original[end:])
                before = self.snapshot()
                status, result = self.invoke()
                self.assertEqual(status, 2, result)
                self.assertEqual(result["changed_paths"], [])
                self.assertEqual(self.snapshot(), before)
        path.write_text(original)

    def test_missing_ledger_refuses_before_any_write(self):
        path = self.root / "CLAUDE.md"
        text = path.read_text()
        path.write_text(text.replace("`review` is", "review was"))
        self.grow()
        self.assert_refused(contains="context ledger publishes no figures for `review`")

    def test_existing_acknowledgement_is_not_silently_rewritten(self):
        # Derived, not tuned: grow `review` to 5% headroom — half the fixture's
        # `headroom_rule_fraction` — so it sits below the line regardless of where the
        # live tree's own maximum currently is, then record an acknowledgement that is
        # deliberately one byte off that headroom before the extra byte that makes the
        # recorded figure stale.
        ceiling = self.budget["families"]["review"]["ceiling_bytes"]
        target = ceiling * 19 // 20
        self.grow(
            "redo-code-review/SKILL.md",
            target - self.live.maxima["review"][0],
            align=False,
        )
        stale = ceiling - target + 1
        self.edit_budget(
            lambda budget: budget["families"]["review"].__setitem__(
                "headroom_acknowledgement",
                f"{stale:,} B — test-only acknowledgement pinned to this family's "
                "live headroom.",
            )
        )
        self.grow("redo-code-review/SKILL.md", 1, align=False)
        self.assert_refused(
            contains=f"review's headroom_acknowledgement leads with {stale:,} B"
        )

    def test_current_acknowledgement_rebinds_without_rewriting_historical_prose(self):
        budget = copy.deepcopy(self.budget)
        # The test writes its own acknowledgement below. When every family of the
        # tree clears 10 % headroom (none acknowledged), the copy re-floors one
        # family's ceiling to the headroom rule's minimum so it sits below 10 %.
        acknowledged = [
            name
            for name, spec in budget["families"].items()
            if "headroom_acknowledgement" in spec
        ]
        family = max(
            acknowledged or list(budget["families"]),
            key=lambda name: (
                budget["families"][name]["ceiling_bytes"] / 1.10
                - self.live.maxima[name][0]
            ),
        )
        spec = budget["families"][family]
        before, skill = self.live.maxima[family]
        if not acknowledged:
            spec["ceiling_bytes"] = -(-(before + 19) * 11 // 10 // 1000) * 1000
        headroom = spec["ceiling_bytes"] - before
        self.assertLess(headroom / spec["ceiling_bytes"], 0.10)
        history = (
            " remain; extract detail before the next addition. "
            "Prior acknowledgement: 12,345 B (7.89%) at its historical boundary."
        )
        acknowledgement = (
            f"{headroom:,} B ({headroom / spec['ceiling_bytes']:.2%})" + history
        )
        spec["headroom_acknowledgement"] = acknowledgement
        live = copy.deepcopy(self.live)
        live.paths[skill][f"{skill}/SKILL.md"] += 19
        live.maxima[family] = before + 19, skill
        updated = writer.updated_budget(budget, self.live, live, False)
        expected = (
            f"{headroom - 19:,} B ({(headroom - 19) / spec['ceiling_bytes']:.2%})"
            + history
        )
        self.assertEqual(
            updated["families"][family]["headroom_acknowledgement"], expected
        )
        self.assertEqual(spec["headroom_acknowledgement"], acknowledgement)
        self.assertEqual(
            updated["families"][family]["ceiling_bytes"], spec["ceiling_bytes"]
        )

    def test_missing_or_duplicate_literal_anchor_refuses(self):
        path = self.root / writer.MODULE
        original = path.read_text()
        for text in (
            original.replace(writer.HISTORY + ":", "RENAMED:"),
            original + "\n" + writer.HISTORY + ": dict = {}\n",
        ):
            with self.subTest(text_length=len(text)):
                path.write_text(text)
                self.assert_refused(contains="expected one " + writer.HISTORY)
        path.write_text(original)

    def test_literal_braces_inside_strings_do_not_select_a_sibling(self):
        text = (
            'OTHER: dict = {"review": {}}\n'
            + writer.HISTORY
            + ': dict = {"review": {"x}": "{", "n": 1}}\nAFTER = 1\n'
        )
        start, end = writer.literal_span(text)
        self.assertEqual(
            ast.literal_eval(text[start:end]), {"review": {"x}": "{", "n": 1}}
        )

    def test_only_group_two_inside_current_state_is_replaced(self):
        value = self.budget["families"]["review"]["measured_max_bytes"]
        claim = "`review` is 1 B against a 214,000 B ceiling"
        text = f"{claim}\n## Current state\n\n{claim}\n## Gotchas\n{claim}\n"
        expected = text.replace(
            "\n\n" + claim, "\n\n" + claim.replace("is 1 B", f"is {value:,} B")
        )
        self.assertEqual(writer.render_ledger(text, self.budget), expected)

    def test_self_check_failure_restores_all_output_bytes(self):
        self.grow()
        with patch.object(
            writer, "check", return_value=["injected self-check failure"]
        ):
            self.assert_refused(contains="self-check: injected self-check failure")

    def test_check_catches_a_stale_module_mirror(self):
        path = self.root / writer.MODULE
        text = path.read_text()
        start, end = writer.literal_span(text)
        literal = ast.literal_eval(text[start:end])
        literal["review"]["delta_bytes"] += 1
        path.write_text(text[:start] + json.dumps(literal) + text[end:])
        status, result = self.invoke("check")
        self.assertEqual(status, 1, result)
        self.assertIn(writer.HISTORY, "\n".join(result["defects"]))


class DirtyMeasurementInputMoveTests(unittest.TestCase):
    def test_a_measurement_input_moved_out_of_the_measured_set_is_dirty(self):
        # v85 CR-01: rename pairing printed only the unmeasured destination.
        directory = tempfile.TemporaryDirectory(prefix="context-budget-move-")
        self.addCleanup(directory.cleanup)
        root = Path(directory.name).resolve()
        writer.git(root, "init", "-q")
        writer.git(root, "config", "user.email", "test@example.invalid")
        writer.git(root, "config", "user.name", "fixture")
        (root / "references/retired").mkdir(parents=True)
        (root / "references/runtime-execution.md").write_text("# input\n")
        writer.git(root, "add", "-A")
        writer.git(root, "commit", "-qm", "inputs")
        writer.git(
            root,
            "mv",
            "references/runtime-execution.md",
            "references/retired/runtime-execution.md",
        )
        self.assertEqual(
            ["references/runtime-execution.md"], writer.dirty_measurement_inputs(root)
        )


if __name__ == "__main__":
    unittest.main()
