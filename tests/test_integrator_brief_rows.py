"""Delegated integrator briefs require tests even for documentation cards."""

from __future__ import annotations

import re
from pathlib import Path

from tests.test_workflow_codex import DelegatedRunFixture


NO_TEST_SENTENCE = (
    "A card with no test of its own (a documentation or configuration card) still gets a `test` row: "
    "the existing-tests-pass command its DoD names, or else the existing tests its Test scenarios keep green, "
    "run at the card's commit."
)


class IntegratorBriefRowsTests(DelegatedRunFixture):
    def test_no_test_guidance_is_only_in_integrator_brief(self):
        prepared = self.prepare()
        agent = prepared["agents"][0]
        briefs = {
            stage["role"]: Path(stage["brief"]).read_text(encoding="utf-8")
            for stage in agent["stages"]
        }
        sentence = re.compile(r"A card with no test of its own[^.]*\.")
        self.assertEqual(sentence.findall(briefs["integrator"]), [NO_TEST_SENTENCE])
        self.assertEqual(sentence.findall(briefs["fix"]), [])
        self.assertEqual(sentence.findall(briefs["launcher"]), [])
