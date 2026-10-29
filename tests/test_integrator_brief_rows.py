"""Delegated integrator briefs allow no-test-owed rows for documentation cards."""

from __future__ import annotations

import re
from pathlib import Path

from tests import test_wave_driver as fixtures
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

    def test_corpus_sweep_is_absent_without_a_test_module_and_test_scope(self):
        control = self.prepare(run_id="corpus-control")
        self.assertEqual(
            sum(
                Path(stage["brief"])
                .read_text(encoding="utf-8")
                .count("python3 -m unittest tests.test_lightweight_contract")
                for stage in control["agents"][0]["stages"]
            ),
            0,
        )

    def test_corpus_sweep_is_added_when_test_module_and_test_scope_exist(self):
        test_module = self.root / "tests/test_lightweight_contract.py"
        test_module.parent.mkdir(parents=True, exist_ok=True)
        test_module.write_text("class Fixture: pass\n", encoding="utf-8")
        changed_test = self.root / "tests/changed.py"
        changed_test.write_text("value = 1\n", encoding="utf-8")
        guide = self.root / fixtures.GUIDE_PATH
        guide_text = guide.read_text(encoding="utf-8")
        guide_text = guide_text.replace(
            "- Files: `src/a.py`", "- Files: `tests/changed.py`", 1
        )
        guide_text = guide_text.replace(
            "files: `src/a.py`", "files: `tests/changed.py`", 1
        )
        guide.write_text(guide_text, encoding="utf-8")
        fixtures.git(
            self.root,
            "add",
            fixtures.GUIDE_PATH,
            "tests/test_lightweight_contract.py",
            "tests/changed.py",
        )
        fixtures.git(self.root, "commit", "-qm", "add test path fixture")
        self.base = fixtures.git(self.root, "rev-parse", "HEAD")

        prepared = self.prepare(run_id="corpus-test-scope")
        agent = next(
            item
            for item in prepared["agents"]
            if any(str(path).startswith("tests/") for path in item.get("files", ()))
        )
        briefs = {
            stage["role"]: Path(stage["brief"]).read_text(encoding="utf-8")
            for stage in agent["stages"]
        }
        self.assertEqual(
            briefs["integrator"].count(
                "python3 -m unittest tests.test_lightweight_contract"
            ),
            1,
        )
        self.assertEqual(
            briefs["launcher"].count(
                "python3 -m unittest tests.test_lightweight_contract"
            ),
            0,
        )
        # A committing fix stage moves the final commit, so it re-runs the sweep (IV-01).
        self.assertEqual(
            briefs["fix"].count("python3 -m unittest tests.test_lightweight_contract"),
            1,
        )
