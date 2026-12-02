"""In-artifact reader cells: a Probe-defect IV whose reader is the guide's own Read how.

`docs/audits/pragmatic-review-report-v161.md#CR-01` (abdiag, 16.12.60). The
verification adjudicated a reader inside the committed guide. Supplement
admission, `repair-preflight` and `prepare` admitted it, the projection put the
guide in the writer's files and the brief said "admits editing its reader only
within this scope". The writer edited one token of the guide; `collect` refused
the rewritten immutable artifact, and the integration restore met the writer-union
check. Each cell drives the consumer's route, attempt context included, and reads
every point agreeing before any writer runs: the reader is named, the guide joins
no writer, the round closes with the code-only writer and the verifier records the
adopted reading as checked. The fixture is reached through
`tests.test_delivery_flow_e2e` by attribute.
"""

from __future__ import annotations

import json
from pathlib import Path

from tests import test_consumer_chain_e2e as chain
from tests import test_delivery_flow_e2e as base
from tools.round_evidence import IMMUTABLE_READER_RULE

PRESERVED = "source requirement; at_target; all other acceptance conjuncts"


class InArtifactReaderCell(base.DeliveryFlowFixture):
    package_cards = base.TWO_CARD_PACKAGE

    def exercise_in_artifact_reader(self, path: str) -> None:
        initial_verification = base.rooted(self.artifact_root, base.VERIFICATION_REPORT)
        source_ref = f"{base.alias(self.artifact_root, self.source)}#OP-01"
        card_ref = f"{self.guide}#IMPL-1"
        iv_ref = f"{initial_verification}#IV-01"
        location = (
            f"`{self.guide}` IMPL-1 Read how (the fixture print of its Reading at"
            " guide time)"
        )
        findings = {
            "Findings": {
                "columns": [
                    "ID",
                    "Type",
                    "Severity",
                    "Source",
                    "Location",
                    "Problem",
                    "Recommendation",
                ],
                "rows": [
                    [
                        "IV-01",
                        "Probe defect",
                        "⚠️ med.",
                        "IMPL-1",
                        location,
                        "The guide's own reading reads the wrong fixture token. First"
                        " found by: review — verifier. Class: singular — one named"
                        " in-guide reading; Reach: pipeline; trigger: fixture reading;"
                        " evidence: fixture",
                        "Read IMPL-1's Read how with the token fixture-read in place"
                        " of fixture; the source requirement, at_target and every"
                        " other conjunct are unchanged.",
                    ]
                ],
            },
            "Reader adjudications": {
                "columns": [
                    "Finding",
                    "Source",
                    "Card",
                    "Reader scope",
                    "Preserved acceptance",
                ],
                "rows": [[iv_ref, source_ref, card_ref, location, PRESERVED]],
            },
            "Expected effects": {
                "columns": ["Finding", "Observable", "Read how", "Value at emission"],
                "rows": [
                    [
                        iv_ref,
                        "fixture reader",
                        '`python3 -c "print(1)"`',
                        "probe rejected",
                    ]
                ],
            },
        }
        initial_impl, verification, _collections, observed, resumed = (
            self.first_chain_round(
                path,
                card_outcomes={"IMPL-1": "partial", "IMPL-2": "verified"},
                findings=findings,
            )
        )
        assert observed is not None and resumed is not None
        self.assertEqual("verify dirty", resumed["phase"])

        supplement = f"docs/impl-guides/{path}-measurement-repair-20261130-1240.md"
        physical_supplement = base.rooted(self.artifact_root, supplement)
        base._write(
            self.root / physical_supplement,
            "# Measurement repair supplement\n\n"
            "## Repair measurement corrections\n\n"
            "| Source | Card | Adjudication | Reader scope | Preserved acceptance |\n"
            "|---|---|---|---|---|\n"
            f"| `{source_ref}` | `{card_ref}` | `{iv_ref}` | {location} | {PRESERVED} |\n",
        )
        self.dispatcher_commit(physical_supplement, "commit reader repair supplement")
        named = [
            {
                "adjudication": base.alias(self.artifact_root, iv_ref),
                "card": base.alias(self.artifact_root, card_ref),
                "reader": self.guide,
                "rule": IMMUTABLE_READER_RULE,
            }
        ]
        admitted = self.step(
            path,
            "measurement-repair",
            "round_evidence.py",
            "measurement-repair",
            "--root",
            str(self.root),
            "--guide",
            self.guide,
            "--verification",
            verification,
            "--supplement",
            supplement,
        )
        preflight = self.step(
            path,
            "repair-preflight",
            "round_evidence.py",
            "repair-preflight",
            "--root",
            str(self.root),
            "--guide",
            self.guide,
            "--verification",
            verification,
            "--ledger",
            str(self.root / self.ledger),
            "--supplement",
            supplement,
            "--cards",
            "IMPL-1",
        )
        self.assertEqual(
            (named, named, True),
            (
                admitted.get("immutable_readers"),
                preflight.get("immutable_readers"),
                preflight["launch_admitted"],
            ),
        )
        context = self.directory / "attempt-context.json"
        context.write_text(json.dumps(preflight), encoding="utf-8")
        guide_before = base.git(self.root, "rev-parse", f"HEAD:{self.guide}")

        # The verifier checks the adopted reading; the IV stays carried.
        repair_findings = {
            "Carried target IVs": {
                "columns": ["Finding", "Card"],
                "rows": [[f"`{iv_ref}`", f"`{card_ref}`"]],
            },
            "Repair measurement verification": {
                "columns": ["Adjudication", "Outcome", "Evidence"],
                "rows": [
                    [
                        iv_ref,
                        "checked",
                        "The guide is unchanged; IV-01's Recommendation read the card"
                        " at the result commit, at_target and all other acceptance"
                        " readings preserved.",
                    ]
                ],
            },
        }
        _repair, repair_verification, _repair_collections = self.repair_chain_card(
            path,
            "IMPL-1",
            initial_impl,
            verification,
            supplement=supplement,
            verification_findings=repair_findings,
            attempt_context=context,
        )
        launch = json.loads(
            (self.records / f"{path}-repair-run" / "launch-input.json").read_text(
                encoding="utf-8"
            )
        )
        brief = Path(launch["agents"][0]["brief"]).read_text(encoding="utf-8")
        supplement_lines = [
            line for line in brief.splitlines() if line.startswith("- Supplement ")
        ]
        self.assertEqual(
            (
                launch["agents"][0]["files"],
                1,
                True,
                False,
                guide_before,
            ),
            (
                ["src/a.py"],
                len(supplement_lines),
                f"admits no edit of its reader: `{self.guide}` is an immutable "
                "lifecycle artifact, so edit no byte of it;" in supplement_lines[0],
                "admits editing its reader" in brief,
                base.git(self.root, "rev-parse", f"HEAD:{self.guide}"),
            ),
        )
        iv = base.alias(self.artifact_root, iv_ref)
        chain.LayoutNewChainTests.observe_round(
            self, path, self.guide, 2, observed["snapshot"], iv
        )
        resumed = self.resume(path, repair_verification)
        self.assertEqual(
            ([], True, [iv]),
            (
                resumed["dirty"],
                base.alias(self.artifact_root, card_ref) in resumed["verified"],
                resumed["open_target_ivs"],
            ),
        )


class LegacyInArtifactReaderTests(InArtifactReaderCell):
    def test_a_reader_inside_the_guide_joins_no_writer(self) -> None:
        self.exercise_in_artifact_reader("legacy_in_artifact_reader")


class NewInArtifactReaderTests(InArtifactReaderCell):
    artifact_root = base.LAYOUT_NEW_ROOT

    def test_a_reader_inside_the_guide_joins_no_writer(self) -> None:
        self.exercise_in_artifact_reader("new_in_artifact_reader")
