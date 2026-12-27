"""A card that waits for the operator's answer never strands its guide's other cards."""

from __future__ import annotations

import json
from collections.abc import Callable
from pathlib import Path
from typing import Any
from unittest.mock import patch

from tests import test_consumer_chain_e2e as chain
from tests import test_delivery_flow_e2e as base
from tests.artifact_layout import identity

QUESTION = "Which third output does the operator want?"
DECISIONS = "docs/audits/operator-decisions-20261130-1300-held-card.md"
EXPECTED = "implementation attempt must equal the repair selection"


class HeldDecisionChainCell(base.DeliveryFlowFixture):
    """Three cards in three waves; the guide holds the last for the operator."""

    question_wave = 3
    question_line = f"**Decision needed:** {QUESTION}\n"
    question_files = "`src/c.py`"
    package_cards = (
        *base.TWO_CARD_PACKAGE,
        base.FixtureCard("IMPL-3", "OP-03", 3, "src/c.py"),
    )

    @classmethod
    def setUpClass(cls) -> None:
        package: Callable[..., None] = base._fixture_package
        package_facts: Callable[..., dict[str, Any]] = base._package_facts

        def held_package(root: Path, artifact_root: str, cards: tuple) -> None:
            package(root, artifact_root, cards)
            for name in (base.GUIDE, base.GOAL, base.PLAN):
                path = root / base.rooted(artifact_root, name)
                text = path.read_text(encoding="utf-8")
                path.write_text(
                    text.replace("**Round bound:** 2", "**Round bound:** 3").replace(
                        f"**Wave:** {cls.question_wave}\n",
                        f"**Wave:** {cls.question_wave}\n{cls.question_line}",
                    ),
                    encoding="utf-8",
                )
            guide = root / base.rooted(artifact_root, base.GUIDE)
            guide.write_text(
                guide.read_text(encoding="utf-8")
                .replace("files: `src/c.py` —", f"files: {cls.question_files} —")
                .replace("- Files: `src/c.py`\n", f"- Files: {cls.question_files}\n"),
                encoding="utf-8",
            )

        def held_facts(*arguments: Any) -> dict[str, Any]:
            facts = package_facts(*arguments)
            facts["pointers"]["round_bound"] = 3
            return facts

        with (
            patch.object(base, "_fixture_package", held_package),
            patch.object(base, "_package_facts", held_facts),
        ):
            super().setUpClass()

    def refs(self, *cards: str) -> list[str]:
        return [identity(f"{self.guide}#{card}") for card in cards]

    def targets(self, *findings: str) -> tuple[str, ...]:
        return tuple(identity(f"{self.source}#{finding}") for finding in findings)

    def preflight(self, path: str, verification: str, *cards: str) -> dict[str, Any]:
        return self.step(
            path,
            "repair-preflight",
            "round_evidence.py",
            "repair-preflight",
            *("--root", str(self.root), "--guide", self.guide),
            *("--verification", verification),
            *("--ledger", str(self.root / self.ledger), "--cards", ",".join(cards)),
        )

    def observed(
        self, path: str, previous: dict[str, Any], number: int, *findings: str
    ) -> dict[str, Any]:
        """Commit O(number) after delivery round *number*."""
        return self.observe_outcomes(
            path,
            (),
            previous["snapshot"],
            iteration=number,
            delivery_round=number,
            targets=self.targets(*findings),
        )

    def first_attempt(
        self,
        path: str,
        *,
        second_outcome: str = "verified",
    ) -> tuple[str, str, tuple[Path, ...]]:
        """Close and verify the first two waves while omitting the question in wave 3."""
        runs = (f"{path}-run-1", f"{path}-run-2")
        for wave, run_id in enumerate(runs, 1):
            self.prepare(path, run_id, wave=wave)
            self.writer_commits(run_id)
            self.close_round(path, run_id, wave, final=wave == 2)
        self.retain_final_writer_captures(runs[-1])
        attempted = ("IMPL-1", "IMPL-2")
        implementation = self.stub_implementation_report(
            path,
            runs,
            cards=attempted,
            delivery_round="1 of 3",
            wave_status="wave 1: blocked — the fixture closes this wave before final "
            "integration; wave 2: 0 (marker present, log 13B); "
            "wave 3: blocked — IMPL-3 awaits the operator's answer",
        )
        collections = tuple(self.records / run / "collect.json" for run in runs)
        self.launch_verify(
            path, implementation, collections=collections, cards=attempted
        )
        verification = self._verification_report(
            implementation,
            card_outcomes={
                "IMPL-1": "partial",
                "IMPL-2": second_outcome,
                "IMPL-3": "not checked",
            },
            log_path=path,
            delivery_round="1 of 3",
        )
        return implementation, verification, collections

    # `repair_chain_card` stamps every repair alike; the answered round is later.
    def stub_implementation_report(self, path: str, *args: Any, **options: Any) -> str:
        if path.endswith("-answered"):
            options["report"] = options["report"].replace("-1200.md", "-1400.md")
        return super().stub_implementation_report(path, *args, **options)

    def _verification_report(self, implementation: str, **options: Any) -> str:
        if options["log_path"].endswith("-answered"):
            options["path"] = options["path"].replace("-1210.md", "-1410.md")
        return super()._verification_report(implementation, **options)

    def answer(self, card: str = "") -> None:
        relative = base.rooted(self.artifact_root, DECISIONS)
        reference = card or f"{self.guide}#IMPL-{self.question_wave}"
        identifier = reference.rpartition("#")[2]
        base._write(
            self.root / relative,
            "# Operator decisions — the held card\n\n## Decisions\n\n"
            "| Decision | Question | Answer | Approved scope | Operator | Status |\n"
            "|---|---|---|---|---|---|\n"
            f"| G-1 | `{identifier}`: {QUESTION} | the planned one | `{reference}` "
            "| operator | approved |\n",
        )
        base.git(self.root, "add", "--", relative)
        base.git(self.root, "commit", "--quiet", "--message", "record the answer")

    def refused_close(self, path: str, run_id: str, wave: int, reason: str) -> None:
        self.step(
            path,
            "close-round-final",
            "wave_driver.py",
            "close-round",
            str(wave),
            run_id,
            "--root",
            str(self.root),
            "--records-root",
            str(self.records),
            "--toolkit",
            str(base.ROOT),
            "--final",
            "--skip",
            "retain=fixture writer did not launch a Workflow",
            "--gate-command",
            "python3 -c 'print(7)'",
            refusal=(2, reason),
        )
        self.assertFalse((self.records / run_id / "close-round").exists())

    def final_reading_cards(self, run_id: str) -> list[str]:
        path = self.records / run_id / "close-round" / "required-readings.json"
        return [row["card"].rpartition("#")[2] for row in json.loads(path.read_text())]


class MiddleQuestionTests(HeldDecisionChainCell):
    question_wave = 2

    def test_final_close_collects_the_replacement_of_an_abandoned_wave(self) -> None:
        path = "replacement"
        self.prepare(path, "unlaunched")
        self.prepare(
            path,
            "replacement",
            abandons={
                "dispatch": "unlaunched",
                "run": str(self.records / "unlaunched"),
                "reason": "prepare was interrupted before launch",
            },
        )
        self.writer_commits("replacement")
        self.close_round(path, "replacement", 1)
        self.prepare(path, "last-wave", wave=3)
        self.writer_commits("last-wave")
        self.close_round(path, "last-wave", 3, final=True)
        self.assertEqual(["IMPL-1", "IMPL-3"], self.final_reading_cards("last-wave"))

    def test_final_close_collects_earlier_writer_across_a_waiting_wave(self) -> None:
        path = "middle_question"
        first, final = f"{path}-1", f"{path}-3"
        self.prepare(path, first)
        self.writer_commits(first)
        self.close_round(path, first, 1)
        self.prepare(path, final, wave=3)
        self.writer_commits(final)
        collected = self.records / first / "collect.json"
        retained = collected.rename(collected.with_suffix(".retained"))
        self.refused_close(path, final, 3, f"wave 1 ({first}) has no collect.json")
        retained.rename(collected)
        self.close_round(path, final, 3, final=True)
        self.assertEqual(["IMPL-1", "IMPL-3"], self.final_reading_cards(final))


class LastQuestionTests(HeldDecisionChainCell):
    def test_repair_prepare_requires_explicit_cards(self) -> None:
        path = "explicit_repair"
        _, verification, _ = self.first_attempt(path)
        self.commit_observation(
            self.observe_verify(path, self.targets("OP-01", "OP-03"))
        )
        self.prepare(
            path,
            "implicit-repair",
            verification=verification,
            refusal=(2, "repair dispatch requires explicit nonempty --cards"),
        )

    def verify_with_preflight_scope(self, *, launched: bool) -> None:
        path = "verify_repair"
        prior, verification, _ = self.first_attempt(path)
        self.commit_observation(
            self.observe_verify(path, self.targets("OP-01", "OP-03"))
        )
        if not launched:
            self.answer()
        context = self.directory / "attempt-context.json"
        before = ("IMPL-1",) if launched else ("IMPL-1", "IMPL-3")
        context.write_text(json.dumps(self.preflight(path, verification, *before)))
        first, joined = "repair-first", "repair-joined"
        self.prepare(
            path,
            first,
            cards="IMPL-1",
            verification=verification,
            attempt_context=context,
        )
        self.writer_commits(first, suffix="-repair")
        if launched:
            self.close_round(path, first, 1)
            self.answer()
            self.prepare(
                path,
                joined,
                wave=3,
                cards="IMPL-3",
                verification=verification,
                attempt_context=context,
            )
            self.writer_commits(joined, suffix="-joined")
            self.close_round(
                path,
                joined,
                3,
                final=True,
                extra=("--collection", str(self.records / first / "collect.json")),
            )
            runs, cards, wave = (first, joined), ("IMPL-1", "IMPL-3"), 3
        else:
            self.close_round(path, first, 1, final=True)
            runs, cards, wave = (first,), ("IMPL-1",), 1
        implementation = self.stub_implementation_report(
            path,
            runs,
            cards=cards,
            delivery_round="2 of 3",
            report=base.rooted(
                self.artifact_root,
                "docs/impl-guides/fixture-repair-impl-report-20261130-1400.md",
            ),
            wave_status="wave 1: 0 (marker present, log 13B); "
            "wave 2: blocked — this repair does not include it; wave 3: "
            + (
                "0 (marker present, log 13B)"
                if launched
                else "blocked — optional card omitted"
            ),
            summary={
                "Invocation mode": "same-guide selective repair",
                "Verification feedback": f"`{verification}`",
                "Previous verification-chain head": f"`{verification}`",
                "Newest prior implementation evidence": f"`{prior}`",
            },
        )
        self.launch_verify(
            path,
            implementation,
            collections=tuple(self.records / run / "collect.json" for run in runs),
            cards=cards,
            wave=wave,
            verification=verification,
            attempt_context=context,
            suffix="-repair",
        )

    def test_launch_verify_accepts_a_late_join_after_the_report(self) -> None:
        self.verify_with_preflight_scope(launched=True)

    def test_launch_verify_accepts_an_omitted_optional_card_after_the_report(
        self,
    ) -> None:
        self.verify_with_preflight_scope(launched=False)

    def test_final_close_reads_a_card_answered_and_launched_mid_repair(self) -> None:
        path = "late_join"
        _, verification, _ = self.first_attempt(path)
        self.commit_observation(
            self.observe_verify(path, self.targets("OP-01", "OP-03"))
        )
        first, joined = f"{path}-r", f"{path}-j"
        self.prepare(path, first, cards="IMPL-1", verification=verification)
        self.writer_commits(first, suffix="-repair")
        self.close_round(path, first, 1)
        self.answer()
        self.prepare(path, joined, wave=3, cards="IMPL-3", verification=verification)
        self.writer_commits(joined, suffix="-joined")
        self.close_round(
            path,
            joined,
            3,
            final=True,
            extra=("--collection", str(self.records / first / "collect.json")),
        )
        self.assertEqual(["IMPL-1", "IMPL-3"], self.final_reading_cards(joined))

    def test_omitting_an_answered_card_keeps_the_cycle_open_until_verified(
        self,
    ) -> None:
        path = "decision_debt"
        self.answer()
        implementation, verification, _ = self.first_attempt(path)
        observation = self.observe_verify(path, self.targets("OP-01", "OP-03"))
        self.commit_observation(observation)
        self.assertEqual(
            self.refs("IMPL-1", "IMPL-3"),
            self.resume(path, verification)["repair_selection"],
        )
        self.preflight(path, verification, "IMPL-1")
        implementation, verification, _ = self.repair_chain_card(
            f"{path}-other",
            "IMPL-1",
            implementation,
            verification,
            delivery_rounds=("2 of 3", "2 of 3"),
        )
        observation = self.observed(path, observation, 2, "OP-03")
        resumed = self.resume(path, verification)
        self.assertEqual(
            (self.refs("IMPL-3"), False),
            (
                resumed["repair_selection"],
                resumed["cycle_complete"],
            ),
        )
        self.assertIn(
            f"{self.refs('IMPL-3')[0]}: no verification has measured it",
            resumed["owed"],
        )
        _, verification, collections = self.repair_chain_card(
            f"{path}-answered",
            "IMPL-3",
            implementation,
            verification,
            delivery_rounds=("3 of 3", "3 of 3"),
        )
        observation = self.observed(path, observation, 3)
        final = self.records / f"verify-{path}-answered-repair" / "collect-final.json"
        self.launch_outcome(
            path, verification, (*collections, final), include_ledger=False
        )
        outcome = self.publish_outcome(path, verification)
        self.observe_outcomes(
            path,
            (outcome,),
            observation["snapshot"],
            iteration=4,
            delivery_round=3,
        )
        self.assertIs(
            self.resume_outcomes(path, verification, (outcome,))["cycle_complete"], True
        )

    def test_context_does_not_authorize_closing_only_one_required_card(self) -> None:
        path = "incomplete_repair"
        _, verification, _ = self.first_attempt(path, second_outcome="partial")
        self.commit_observation(
            self.observe_verify(path, self.targets("OP-01", "OP-02", "OP-03"))
        )
        context = self.directory / "attempt-context.json"
        context.write_text(
            json.dumps(self.preflight(path, verification, "IMPL-1", "IMPL-2"))
        )
        run = f"{path}-r"
        self.prepare(
            path,
            run,
            wave=2,
            cards="IMPL-2",
            verification=verification,
            attempt_context=context,
        )
        self.writer_commits(run, suffix="-repair")
        self.refused_close(path, run, 2, EXPECTED)


class WriterlessQuestionTests(HeldDecisionChainCell):
    question_files = "none"

    def test_explicit_answered_card_without_files_starts_no_writer(self) -> None:
        path = "writerless_question"
        self.answer()
        self.prepare(
            path,
            "no-writer",
            wave=3,
            cards="IMPL-3",
            refusal=(2, "repair cards contain duplicates or unknown guide cards"),
        )
        self.assertFalse((self.records / "no-writer" / "launch-input.json").exists())


class NewMiddleQuestionTests(MiddleQuestionTests):
    artifact_root = base.LAYOUT_NEW_ROOT


class SiblingClosureTests(base.DeliveryFlowFixture):
    package_cards = chain.THREE_CARD_PACKAGE

    def test_sibling_closure_covers_a_due_card_without_an_extra_writer(self) -> None:
        run = "sibling_closure"
        self.prepare(run, run, cards="IMPL-1,IMPL-3")
        self.writer_commits(run)
        self.close_round(
            run,
            run,
            1,
            final=True,
            extra=("--cards", "IMPL-1,IMPL-2,IMPL-3", "--closed-by", "IMPL-2=IMPL-1"),
        )
        collection = json.loads((self.records / run / "collect.json").read_text())
        self.assertEqual({"IMPL-2": "IMPL-1"}, collection["closed"])
        read = self.records / run / "close-round" / "required-readings.json"
        self.assertEqual(
            ["IMPL-1", "IMPL-3"],
            [row["card"].rpartition("#")[2] for row in json.loads(read.read_text())],
        )


class LateAnswerInReplanTests(chain.LayoutNewChainTests):
    test_target_iv_replan = None  # type: ignore[assignment]

    def test_a_replans_first_pass_answered_while_it_runs_closes(self) -> None:
        path = "late_replan"
        implementation, _collections = self.first_round(path, "late-replan-run-1")
        head = base.rooted(self.artifact_root, base.VERIFICATION_REPORT)
        self._verification_report(
            implementation,
            card_outcomes=dict.fromkeys(chain.THREE_CARDS, "verified"),
            log_path=path,
            findings=self.iv_finding(head, "IMPL-1"),
        )
        iv = f"{base.alias(self.artifact_root, head)}#IV-01"
        self.observe_round(path, self.guide, 1, str(self.initial_snapshot_path), iv)
        commit = self.dispatcher_commit

        def marked(relative: str, message: str) -> dict[str, Any]:
            guide = self.root / relative
            before, mark, after = guide.read_text("utf-8").partition("### IMPL-2:")
            question = f"**Wave:** 1\n**Decision needed:** {QUESTION}\n"
            after = after.replace("**Wave:** 1\n", question, 1)
            guide.write_text(before + mark + after, encoding="utf-8")
            return commit(relative, message)

        self.dispatcher_commit = marked  # type: ignore[method-assign]
        cards = {"IMPL-1": "src/b.py", "IMPL-2": "src/c.py"}
        replan = self.replan_guide(head, cards)
        run_id = "late-replan-run-2"
        self.prepare(path, run_id, guide=replan, verification=head)
        self.writer_commits(run_id)
        HeldDecisionChainCell.answer(self, f"{replan}#IMPL-2")
        self.close_round(path, run_id, 1, final=True)


class NewSiblingClosureTests(SiblingClosureTests):
    artifact_root = base.LAYOUT_NEW_ROOT
