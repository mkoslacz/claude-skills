"""One owner and one run per round for the expensive whole-set measurements.

Measured in a consumer's round 18: the implementer ran the target's 78-probe acceptance
sweep at integration (2,032 s) and the independent verifier ran the identical sweep again
(2,014 s) over byte-identical code, tests and probes, because every card's Definition of Done
said "stays 78 of 78" and no text named who runs it. The same round's whole-tree gate was
rerun too, because no implementation-report field recorded the command, runtime, tool
versions or environment the verifier's reuse rule asks for.

These readers keep the repair true in the texts an orchestrator actually reads: the
verifier owns the sweep by default, a project requirement moves it and never duplicates
it, the verifier's independent checks never move, the full-gate record has a producer the
template names and a consumer the verifier cites, and the owning reference stays off every
mandatory path. Two unrelated instruction repairs of the same package live here too: the
round bound changes only by an explicit operator amendment, and a protected launch passes
explicit model and effort after the existing preflight.
"""

from __future__ import annotations

import contextlib
import io
import re
import unittest
from pathlib import Path

from tests.gate_scope import PROSE_CONTRACT_SUBJECT, assertion_subject
from tests.test_skill_behaviour import invocation_files, markdown_subsection
from tools import round_evidence

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "references" / "full-measurements.md"
REFERENCE_CITATION = "`references/full-measurements.md`"
CITING_SKILLS = ("start-impl", "impl-verify", "impl-guide", "review-cycle")
CONDITION_WORDS = re.compile(r"\b(?:only|when|whenever|unless|if)\b")


def text(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def collapsed(value: str) -> str:
    return " ".join(value.split())


def sentences_citing(body: str, citation: str) -> list[str]:
    """Every sentence of ``body`` that names ``citation``, whitespace-collapsed."""
    flat = collapsed(body)
    return [
        sentence
        for sentence in re.split(r"(?<=[.!?])\s+(?=[A-Z`*(\[])", flat)
        if citation in sentence
    ]


def cli_help(subcommand: str) -> str:
    """The live `--help` text of one `round_evidence.py` subcommand."""
    output = io.StringIO()
    with contextlib.redirect_stdout(output), contextlib.suppress(SystemExit):
        round_evidence.main([subcommand, "--help"])
    return output.getvalue()


class AcceptanceSweepOwnershipTests(unittest.TestCase):
    """The default flow schedules one whole-set acceptance sweep per round."""

    reference: str
    sweep: str

    @classmethod
    def setUpClass(cls) -> None:
        cls.reference = REFERENCE.read_text(encoding="utf-8")
        cls.sweep = collapsed(markdown_subsection(cls.reference, "## Acceptance sweep"))

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_the_verifier_owns_the_sweep_and_the_implementer_never_runs_it(
        self,
    ) -> None:
        for required in (
            "**The verifier owns it by default.**",
            "`/impl-verify` runs the sweep once per round, at the verified commit after "
            "integration",
            "**The implementer never runs a verifier-owned sweep.**",
            "each card's targeted reproduction",
            "the round's `Final tests:` run and quality gates once at final integration",
            "the card's figure is `DoD k/M` with that bullet counted in `M` and never "
            "in `k`, the card can still be `implemented`",
            "`{card} — no probe owed, DoD {that bullet's ordinal}: verifier-owned "
            "acceptance sweep`",
            "Every card bullet naming the sweep is read from that one run, never run per "
            "card.",
        ):
            with self.subTest(required=required):
                self.assertIn(required, self.sweep)

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_a_project_requirement_moves_the_sweep_and_never_duplicates_it(
        self,
    ) -> None:
        for required in (
            "**A project requirement moves the sweep; it never adds a run by itself.**",
            "row names `implementer`, the target's own gate runs the sweep before an "
            "implementation report or commit, or a Definition of Done bullet explicitly "
            "requires its run before the report",
            'A total such as "stays 78 of 78" is not such a requirement; it is '
            "verifier-owned.",
            "once, at the result commit, never per wave or per card and never in a worker",
            '`--gate "acceptance sweep"`',
            "**The verifier reuses that run only when the evidence is admissible.**",
            "needs a sweep whose probes read no live, time- or load-sensitive input",
            "A red `--strict` run is never reused",
            "Otherwise the verifier's own single run is the round's measurement, and the "
            "report says which condition failed.",
            "draft preflight checks such claims only in `## Global checks`, so this one "
            "is the verifier's attested reading.",
        ):
            with self.subTest(required=required):
                self.assertIn(required, self.sweep)

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_the_verifier_keeps_every_independent_check_whoever_owns_the_sweep(
        self,
    ) -> None:
        clause = self.sweep.split("**The verifier's independent checks never move.**")[
            1
        ]
        for check in (
            "own readings",
            "negative controls",
            "falsifiability samples",
            "holistic audit",
            "at-target verdicts",
            "semantic verdict",
            "An author's `PASS` replaces none of them.",
        ):
            with self.subTest(check=check):
                self.assertIn(check, clause)
        verifier = collapsed(text("impl-verify/SKILL.md"))
        for kept in (
            "Run the readings yourself;",
            "**The falsifiability sample — mandatory for every card this pass walks.**",
            "Green suites, at-target probes and ticked DoD bullets never replace reading "
            "the expected effect yourself.",
            "### Step 3: Holistic consistency audit",
        ):
            with self.subTest(kept=kept):
                self.assertIn(kept, verifier)
        owner = collapsed(text("references/protected-delivery-evidence.md"))
        self.assertIn(
            "Semantic correctness, security judgment, lifecycle closure, outcome "
            "classification, final gate meaning, and every non-inert verifier probe are "
            "never reusable",
            owner,
        )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_each_phase_text_assigns_the_sweep_to_exactly_one_default_run(
        self,
    ) -> None:
        # The phase texts an orchestrator reads, each reduced to what it says about
        # the sweep: only the verifier's text runs it unconditionally; every
        # implementer-side text runs it only on the named exception.
        implementer = {
            "start-impl Final check": collapsed(
                markdown_subsection(text("start-impl/SKILL.md"), "### Final check")
            ),
            "worker protocol step 8": collapsed(
                text("references/worker-execution-protocol.md")
                .split("8. **Verify DoD**", 1)[1]
                .split("9. **", 1)[0]
            ),
        }
        self.assertIn(
            "a whole-set acceptance sweep runs here only when "
            "`references/full-measurements.md` names you",
            implementer["start-impl Final check"],
        )
        self.assertIn(
            "A bullet naming the whole-set acceptance sweep is never run by a worker: "
            "record it for the verifier's run, or the orchestrator's single run when the "
            "guide names the implementer.",
            implementer["worker protocol step 8"],
        )
        self.assertIn(
            "A bullet naming the whole-set acceptance sweep is read from the 3b run.",
            collapsed(
                markdown_subsection(
                    text("impl-verify/SKILL.md"), "#### 2b. DoD checklist"
                )
            ),
        )
        regressions = collapsed(
            markdown_subsection(text("impl-verify/SKILL.md"), "#### 3b. Regressions")
        )
        self.assertIn(
            "When the target declares a whole-set acceptance sweep, it runs here once "
            "unless `references/full-measurements.md` admits the implementer's record.",
            regressions,
        )
        default_runs = [
            phase
            for phase, body in {**implementer, "impl-verify 3b": regressions}.items()
            if re.search(r"sweep[^.]*\bruns here\b(?! only when)", body)
        ]
        self.assertEqual(["impl-verify 3b"], default_runs)

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_no_implementer_text_runs_the_sweep_without_the_named_exception(
        self,
    ) -> None:
        # Wording-independent: every sentence of an implementer-facing or cycle
        # text that makes the sweep the object of a run must carry the exception,
        # the verifier's ownership, a never-run, or the owning reference, so an
        # unconditional "run the acceptance sweep" anywhere in them reddens this,
        # not only a rewording of one pinned sentence. The owning reference and
        # the verifier's own skill are the texts that run it, so they are not read.
        sweep = r"(?:the\s+|a\s+|its\s+|this\s+|that\s+)?(?:target's\s+)?(?:whole-set\s+)?acceptance[ -]sweep"
        runs_it = re.compile(
            rf"(?i)\b(?:run|runs|running|execute|executes)\s+{sweep}"
            r"|acceptance[ -]sweep\b[^.;:]{0,40}\b(?:run|runs)\b"
        )
        qualified = re.compile(
            r"only when|never run|verifier|references/full-measurements\.md"
        )
        self.assertRegex("Run the whole-set acceptance sweep too.", runs_it)
        self.assertNotRegex("Run the whole-set acceptance sweep too.", qualified)
        for relative in (
            "start-impl/SKILL.md",
            "references/worker-execution-protocol.md",
            "review-cycle/SKILL.md",
            "references/goal-loop.md",
            "impl-guide/SKILL.md",
        ):
            flat = collapsed(text(relative))
            for sentence in re.split(r"(?<=[.!?:;])\s+", flat):
                if not runs_it.search(sentence):
                    continue
                with self.subTest(file=relative, sentence=sentence[:90]):
                    self.assertRegex(sentence, qualified)

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_new_guides_name_the_owner_and_old_guides_are_clarified_without_edits(
        self,
    ) -> None:
        planner = text("impl-guide/SKILL.md")
        step_six = markdown_subsection(planner, "### Step 6: Save and display")
        rows = re.findall(r"(?m)^\s+- `\*\*Acceptance sweep:\*\* .*$", step_six)
        self.assertEqual(1, len(rows), rows)
        self.assertIn(
            "owner {verifier | implementer — the target rule requiring it}", rows[0]
        )
        self.assertIn("or `none`", rows[0])
        self.assertIn(
            "a grant total, a whole acceptance-sweep total — because a later round "
            "legitimately moves that population",
            collapsed(planner),
        )
        self.assertIn("A guide without that row is never edited", self.sweep)
        self.assertIn("`Acceptance sweep: verifier (guide names no owner)`", self.sweep)
        self.assertIn(
            "IV/EFF/full re-plans copy all five values and the Acceptance sweep row",
            collapsed(planner),
        )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_the_owning_reference_is_reachable_but_never_mandatory(self) -> None:
        for skill in CITING_SKILLS:
            body = text(f"{skill}/SKILL.md")
            with self.subTest(skill=skill):
                citing = sentences_citing(body, REFERENCE_CITATION)
                self.assertTrue(citing, f"{skill} never cites the owning reference")
                for sentence in citing:
                    self.assertRegex(sentence, CONDITION_WORDS)
                self.assertNotIn(
                    REFERENCE, [path.resolve() for path in invocation_files(skill)]
                )
        self.assertNotIn(
            "background", self.reference.lower(), "the reference detaches nothing"
        )


class FullGateRecordContractTests(unittest.TestCase):
    """The template, the owner and the reference name the code's own record."""

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_the_template_section_is_the_one_the_code_reads(self) -> None:
        start = text("start-impl/SKILL.md")
        heading = round_evidence.FULL_GATE_RUNS_HEADING
        self.assertEqual("## Full-gate runs", heading)
        template = start.split("```markdown\n# Implementation Report", 1)[1]
        template = template.split("\n```\n", 1)[0]
        self.assertEqual(1, template.count(f"\n{heading}\n"))
        body = template.split(f"\n{heading}\n", 1)[1].split("\n## ", 1)[0]
        for required in (
            f"`{round_evidence.FULL_GATE_RUN_SCHEMA}`",
            "`round_evidence.py gate-run`",
            "`Final tests:`'s commit",
            "`none — {reason}`, and the verifier reruns",
        ):
            with self.subTest(required=required):
                self.assertIn(required, body)
        # The report section never shares a name with the owner section it cites.
        self.assertNotEqual("## Full-gate evidence", heading)

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_the_documented_producer_flags_are_the_parser_s_own(self) -> None:
        reference = REFERENCE.read_text(encoding="utf-8")
        documented = re.search(r"round_evidence\.py gate-run ([^\n]+)", reference)
        assert documented is not None
        flags = set(re.findall(r"(?<![\w-])(--[a-z][a-z-]*)", documented[1]))
        accepted = set(re.findall(r"(?<![\w-])(--[a-z][a-z-]*)", cli_help("gate-run")))
        self.assertTrue(flags, documented[1])
        self.assertLessEqual(flags, accepted)
        self.assertLessEqual(
            {"--root", "--gate", "--python", "--executable", "--env", "--log"}, flags
        )
        consumer = re.search(r"round_evidence\.py gate-reuse ([^\n]+)", reference)
        assert consumer is not None
        for flag in ("--implementation-report", "--gate", "--command", "--measured"):
            with self.subTest(flag=flag):
                self.assertIn(flag, consumer[1])

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_boundary_names_the_consumer_declaration_and_wave_repair_route(
        self,
    ) -> None:
        reference = REFERENCE.read_text(encoding="utf-8")
        boundary = reference.split("**Boundary.**", 1)[1].split(
            "**What it does not prove.**", 1
        )[0]
        collapsed_boundary = " ".join(boundary.split())
        for required in (
            "the planner of the first guide",
            "The coordinator commits it alone before `open-cycle`",
            "the planner cannot tell, there is no file and the gate runs again",
            "A boundary changed during a wave enters through the integration owner's "
            "`--integration-path`/`--integration-repair`.",
        ):
            with self.subTest(required=required):
                self.assertIn(required, collapsed_boundary)

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_a_block_that_runs_the_sweep_is_recorded_and_reused_as_one_command(
        self,
    ) -> None:
        # The block's one record names every label the code knows, and the
        # sweep's reuse names the block's own argv, never a sweep-only command.
        reference = REFERENCE.read_text(encoding="utf-8")
        block = reference.split("**A block that runs the sweep.**", 1)[1]
        block = block.split("**Boundary.**", 1)[0]
        produced = re.search(r"round_evidence\.py gate-run (.+?) -- (.+)", block)
        consumed = re.search(r"round_evidence\.py gate-reuse (.+)", block)
        assert produced is not None and consumed is not None
        self.assertEqual(
            sorted(round_evidence.FULL_GATE_NAMES),
            sorted(re.findall(r'--gate "([^"]+)"', produced[1])),
        )
        self.assertIn('--gate "acceptance sweep"', consumed[1])
        command = re.search(r"--command '([^']+)'", consumed[1])
        assert command is not None
        self.assertEqual(produced[2].strip(), command[1])
        sweep = collapsed(markdown_subsection(reference, "## Acceptance sweep"))
        self.assertNotIn("gate names of the block that contains it", sweep)
        self.assertIn(
            '`gate-reuse --gate "acceptance sweep"` to exit 0 with `--command` naming, '
            "as the guide or target documents it and never copied from the record, the "
            "same argv the record ran.",
            sweep,
        )
        self.assertIn(
            "the target gate the owner rule names, never the command in the guide's "
            "`**Acceptance sweep:**` row, which runs the sweep alone.",
            " ".join(block.split()),
        )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_owner_and_verifier_cite_the_identity_checked_reuse(self) -> None:
        owner = collapsed(
            markdown_subsection(
                text("references/protected-delivery-evidence.md"),
                "## Full-gate evidence",
            )
        )
        verifier = collapsed(text("impl-verify/SKILL.md"))
        flags = "`--implementation-report <I> --gate <check> --command <cmd>`"
        for body in (owner, verifier):
            with self.subTest(body=body[:40]):
                self.assertIn(flags, body)
        for required in (
            "an implementer-owned acceptance sweep's record is gate evidence too, its "
            "at-target verdicts the verifier's",
            "recorded by `round_evidence.py gate-run` in the report's `## Full-gate runs`",
            "Without `--implementation-report`, `gate-reuse` compares committed trees only.",
            "draft preflight refuses the reuse claim",
        ):
            with self.subTest(required=required):
                self.assertIn(required, owner)
        reference = collapsed(REFERENCE.read_text(encoding="utf-8"))
        for required in (
            "The consumer never runs the recorded argv.",
            "stored as SHA-256 digests, never as values",
            "a lockfile names a version and never proves the one that ran",
            "It is never a blanket `docs/` exemption.",
            "A report without `## Full-gate runs` stays valid history.",
        ):
            with self.subTest(required=required):
                self.assertIn(required, reference)


class RoundBoundAmendmentTests(unittest.TestCase):
    """The bound is fixed for a run; only an explicit operator amendment moves it."""

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_no_text_calls_the_bound_immutable_or_frozen(self) -> None:
        cycle = collapsed(text("review-cycle/SKILL.md"))
        for stale in ("immutable for that run", "frozen in the plan"):
            with self.subTest(stale=stale):
                self.assertNotIn(stale, cycle)
        self.assertIn(
            "plan-selected positive integer `N` is cycle-wide, default 5; only an operator "
            "budget amendment (`references/package-intake.md`) changes it.",
            cycle,
        )
        self.assertIn("operator-amendable only", cycle)
        loop = collapsed(text("references/goal-loop.md"))
        self.assertIn(
            "needs an explicit operator budget amendment (`references/package-intake.md`) "
            "or a new operator-bounded run; nothing raises `N` automatically.",
            loop,
        )

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_the_amendment_keeps_identity_attempts_and_decisions(self) -> None:
        intake = collapsed(
            text("references/package-intake.md").split("**Budget amendment.**", 1)[1]
        )
        for required in (
            "only the operator's explicit approval changes it; no driver, agent, stall "
            "or default raises it.",
            "the whole `**Round bound:** N` line in the Goal and in its parent plan",
            "changes no other Goal byte",
            "`**Budget decision:**` and the decision register",
            "The package identity, spent rounds, verified and dirty cards, open IVs and "
            "earlier decisions carry over unchanged.",
            "A bound below the `n` any verification recorded in `Delivery round: i of n` "
            "refuses, so an amendment never lowers the bound below an earlier recorded one.",
            "emit it again from the amended Goal before the next attempt",
        ):
            with self.subTest(required=required):
                self.assertIn(required, intake)

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_immutable_budget_decisions_are_replayed_in_order_on_both_commands(
        self,
    ) -> None:
        intake = collapsed(text("references/package-intake.md"))
        for field in (
            "Status",
            "Goal doc",
            "First guide",
            "Cycle plan",
            "New round bound",
            "New stall window",
        ):
            self.assertIn(f"**{field}:**", intake)
        self.assertIn("**Status:** approved", intake)
        self.assertIn("leave both files untouched", intake)
        self.assertIn("For legacy editable packages only", intake)
        cycle = text("review-cycle/SKILL.md")
        for action in ("resume", "observe"):
            self.assertRegex(
                cycle,
                rf"round_close\.py {action} .*--budget-amendment <first> --budget-amendment <second>",
            )


class ExplicitLaunchSelectorTests(unittest.TestCase):
    """An orchestrator-facing launch passes model and effort after the preflight."""

    @assertion_subject(PROSE_CONTRACT_SUBJECT)
    def test_every_orchestrator_facing_launch_text_requires_both_selectors(
        self,
    ) -> None:
        cycle = collapsed(text("review-cycle/SKILL.md"))
        self.assertIn(
            "A `Fresh session: yes` row runs in a launched **no-history** agent. Its launch "
            "call passes explicit model and effort once the admission preflight reads "
            "`ready`; omitted, both inherit the session and admission refuses.",
            cycle,
        )
        self.assertIn(
            "| preflight verification; mint/validate protected admission | "
            "`<resolved-toolkit>/tools/protected_runtime_record.py` |",
            cycle,
        )
        loop = text("references/goal-loop.md")
        self.assertIn(
            "Its launch call passes explicit model and effort, never omitted to inherit "
            "the session, and a protected verifier launches only after "
            "`protected_runtime_record.py --preflight` reads `ready`",
            collapsed(loop),
        )
        condition = loop.split("## Condition-string template", 1)[1]
        self.assertIn(
            "osobny no-history agent z jawnym model+effort i validated", condition
        )
        runtime = collapsed(text("references/runtime-execution.md"))
        for required in (
            "Both `agent()` options are optional there and inherit the session when "
            "omitted; a protected launch passes both.",
            "retain its launch receipt. Pass both even where the call makes them optional.",
            "`python3 <resolved-toolkit>/tools/protected_runtime_record.py --preflight "
            "<inventory.json> [--selected-call <id>]`, prints that result and exits 0 for "
            "`ready` and `blocked` alike: read `status`; a malformed inventory exits 1.",
            "An omitted model or effort (silent inheritance) is `ROUTING_EXPLICIT_PAIR_REQUIRED`, a refusal,",
        ):
            with self.subTest(required=required):
                self.assertIn(required, runtime)

    def test_the_documented_inventory_is_ready_and_blocks_without_its_selectors(
        self,
    ) -> None:
        # Behavioural: the example the text gives passes the live preflight as
        # written, only its two placeholders substituted, and the same call without
        # explicit model and effort, the DIX shape, is the accepted_model refusal
        # admission already gives. LCR-13: the documented `parameters` object is read,
        # never overwritten, so a `default`/`inherited` example fails here. OP-03: the
        # model is the canonical ID the resolver selected from current enumeration.
        # Its retained evidence accompanies the launch arguments.
        import json

        from tools.launch_preconditions import resolve_cardless_rung
        from tests.claude_model_fixture import write_cache
        import tempfile
        from tools.protected_runtime_record import preflight_launch

        contract = text("references/runtime-execution.md")
        runtime = collapsed(contract)
        documented = re.search(r"`(\{\"launch_calls\": .*?\]\}\]\})`", runtime)
        assert documented is not None
        literal = documented[1]
        placeholders = ("<canonical model ID>", "<resolved effort>")
        self.assertEqual([1, 1], [literal.count(name) for name in placeholders])
        self.assertEqual([], re.findall(r"claude-(?!code\b)[\w.-]*", literal))
        with tempfile.TemporaryDirectory() as directory:
            rung = resolve_cardless_rung(
                contract,
                task_class="semantic review",
                runtime=json.loads(literal)["launch_calls"][0]["runtime"],
                selectors="model,effort",
                catalogue=write_cache(Path(directory) / "models.json"),
            )
        arguments = rung["arguments"]
        for name, value in zip(
            placeholders, (arguments["model"], arguments["effort"]), strict=True
        ):
            literal = literal.replace(name, value)
        inventory = json.loads(literal)
        self.assertEqual(
            inventory["launch_calls"][0]["model_evidence"], "<enumeration evidence>"
        )
        inventory["launch_calls"][0]["model_evidence"] = rung["model_evidence"]
        self.assertEqual(
            rung["resolved"]["model"],
            inventory["launch_calls"][0]["parameters"]["model"],
        )
        self.assertEqual("ready", preflight_launch(inventory)["status"])
        del inventory["launch_calls"][0]["parameters"]
        blocked = preflight_launch(inventory)
        self.assertEqual("blocked", blocked["status"])
        self.assertEqual(
            "accepted_model", blocked["handoff"]["missing_admission_coordinate"]
        )

    def test_the_documented_preflight_cli_is_the_live_one(self) -> None:
        # Behavioural: the documented invocation runs, and a blocked route still
        # exits 0 with its status in the output, exactly as the text now says.
        import json
        import tempfile

        from tools import protected_runtime_record

        with tempfile.TemporaryDirectory() as scratch:
            inventory = Path(scratch) / "inventory.json"
            inventory.write_text(
                json.dumps(
                    {
                        "launch_calls": [
                            {
                                "id": "workflow-agent",
                                "selected": True,
                                "command": "agent(prompt, {label, phase})",
                                "accepted_parameters": {},
                                "proves": [],
                            }
                        ]
                    }
                ),
                encoding="utf-8",
            )
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                status = protected_runtime_record._cli(
                    ["--preflight", str(inventory), "--selected-call", "workflow-agent"]
                )
        self.assertEqual(0, status)
        result = json.loads(output.getvalue())
        self.assertEqual("blocked", result["status"])
        self.assertIn("accepted_model", json.dumps(result))


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
