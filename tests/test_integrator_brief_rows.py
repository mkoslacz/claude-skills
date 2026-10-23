"""Delegated integrator briefs allow no-test-owed rows for documentation cards."""

from __future__ import annotations

import re
from pathlib import Path

from tests.test_workflow_codex import DelegatedRunFixture


NO_TEST_SENTENCE = (
    "A card with no test of its own (a documentation or configuration card) gets a `no-test-owed` row "
    "whose Command / reading cell names the card DoD's reason; its `reading` row stays required."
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

    def test_disposable_copy_guidance_is_only_in_integrator_brief(self):
        prepared = self.prepare()
        agent = prepared["agents"][0]
        briefs = {
            stage["role"]: Path(stage["brief"]).read_text(encoding="utf-8")
            for stage in agent["stages"]
        }
        instructions = (
            "git clone --shared",
            "never copy",
            "vendor",
            "remove every disposable",
        )
        for instruction in instructions:
            with self.subTest(instruction=instruction):
                self.assertEqual(briefs["integrator"].lower().count(instruction), 1)
                self.assertEqual(instruction in briefs["launcher"].lower(), False)
                self.assertEqual(instruction in briefs["fix"].lower(), False)
