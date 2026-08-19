"""Contract tests for the optional stakeholder loop in ``design-prototype``.

These assertions read the shipped template files rather than requiring Node, a
browser, Firebase, or credentials.  Every text assertion is scoped to its
phase so a later cross-reference cannot satisfy a deleted instruction.
"""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

import yaml


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
SKILL_PATH = REPOSITORY_ROOT / "design-prototype" / "SKILL.md"
COMMENTS_LAYER = (
    REPOSITORY_ROOT / "design-prototype" / "templates" / "proto-comments.js"
)
COMMENTS_RULES = REPOSITORY_ROOT / "design-prototype" / "templates" / "comments.rules"
COMMENTS_CONFIG = (
    REPOSITORY_ROOT / "design-prototype" / "templates" / "comments.config.example.json"
)
COMMENTS_CONFIG_SCHEMA = (
    REPOSITORY_ROOT / "design-prototype" / "templates" / "comments.config.schema.json"
)
COMMENTS_TOOL = REPOSITORY_ROOT / "design-prototype" / "tools" / "comments.js"
COMMENTS_RULES_RENDERER = (
    REPOSITORY_ROOT / "design-prototype" / "tools" / "render-comments-rules.js"
)
FIREBASE_CONFIG = REPOSITORY_ROOT / "design-prototype" / "tools" / "firebase.json"
CHANGELOG_TOOL = REPOSITORY_ROOT / "design-prototype" / "tools" / "build-changelog.js"
PANEL_TEMPLATE = REPOSITORY_ROOT / "design-prototype" / "templates" / "proto-tools.js"
USECASES_TOOL = REPOSITORY_ROOT / "design-prototype" / "tools" / "build-usecases.js"
USECASES_PAGE = REPOSITORY_ROOT / "design-prototype" / "templates" / "usecases.html"
REFRESH_WORKFLOW = (
    REPOSITORY_ROOT / "design-prototype" / "templates" / "prototype-refresh.yml"
)


def section(raw: str, opening: str, closing: str) -> str:
    """Return one named SKILL phase, excluding the next phase's references."""

    start = raw.index(opening)
    return raw[start : raw.index(closing, start + len(opening))]


def normalized(text: str) -> str:
    return " ".join(text.split())


class PrototypeStakeholderLoopContractTests(unittest.TestCase):
    """The documented loop and its drop-in contracts stay mutually consistent."""

    def setUp(self) -> None:
        self.skill = SKILL_PATH.read_text(encoding="utf-8")
        self.phase_six = section(
            self.skill,
            "\n## PHASE 6 — The prototype settings panel\n",
            "\n## PHASE 7 — The review hub\n",
        )
        self.phase_nine = section(
            self.skill,
            "\n## PHASE 9 — Publish\n",
            "\n## PHASE 10 — Verify\n",
        )
        self.phase_eleven = section(
            self.skill,
            "\n## PHASE 11 — Stakeholder comments\n",
            "\n## PHASE 12 — Product use-case documentation\n",
        )
        self.phase_twelve = section(
            self.skill,
            "\n## PHASE 12 — Product use-case documentation\n",
            "\n## WORKSHOP MODE (re-running on an existing prototype)\n",
        )
        self.comments_layer = COMMENTS_LAYER.read_text(encoding="utf-8")
        self.comments_rules = COMMENTS_RULES.read_text(encoding="utf-8")
        self.comments_config = COMMENTS_CONFIG.read_text(encoding="utf-8")
        self.comments_schema = json.loads(
            COMMENTS_CONFIG_SCHEMA.read_text(encoding="utf-8")
        )
        self.comments_tool = COMMENTS_TOOL.read_text(encoding="utf-8")
        self.comments_rules_renderer = COMMENTS_RULES_RENDERER.read_text(
            encoding="utf-8"
        )
        self.firebase_config = json.loads(FIREBASE_CONFIG.read_text(encoding="utf-8"))
        self.changelog_tool = CHANGELOG_TOOL.read_text(encoding="utf-8")
        self.panel = PANEL_TEMPLATE.read_text(encoding="utf-8")
        self.usecases_tool = USECASES_TOOL.read_text(encoding="utf-8")
        self.usecases_page = USECASES_PAGE.read_text(encoding="utf-8")
        self.workflow = REFRESH_WORKFLOW.read_text(encoding="utf-8")

    def test_new_phases_follow_phase_ten_without_renumbering_it(self) -> None:
        phase_ten = "\n## PHASE 10 — Verify\n"
        phase_eleven = "\n## PHASE 11 — Stakeholder comments\n"
        phase_twelve = "\n## PHASE 12 — Product use-case documentation\n"
        for marker in (phase_ten, phase_eleven, phase_twelve):
            with self.subTest(marker=marker):
                self.assertEqual(1, self.skill.count(marker))
        self.assertLess(self.skill.index(phase_ten), self.skill.index(phase_eleven))
        self.assertLess(self.skill.index(phase_eleven), self.skill.index(phase_twelve))

    def test_comment_export_guard_and_opt_in_are_pinned_in_code_and_skill(self) -> None:
        init = self.comments_layer[self.comments_layer.index("async function init") :]
        self.assertIn("const EXPORT = qp.has('nopanel');", self.comments_layer)
        self.assertIn("if (EXPORT) return null;", init)
        self.assertLess(
            init.index("if (EXPORT) return null;"), init.index("new CommentLayer")
        )
        phase = normalized(self.phase_eleven)
        self.assertIn("`?nopanel=1` is export mode for this layer too", phase)
        self.assertIn(
            "returns before building a pin, detached tray or sign-in control", phase
        )
        self.assertIn(
            "Missing `comments.config.json` and `file://` are intentional quiet no-ops",
            phase,
        )

    def test_comment_dump_is_untrusted_private_and_outside_the_lineage_graph(
        self,
    ) -> None:
        phase = normalized(self.phase_eleven)
        self.assertIn("follow `references/untrusted-content.md`", phase)
        self.assertIn("A comment dump is **not a review** and opens no case.", phase)
        self.assertIn(
            "`design-prototype` records no lineage event; a dump is not an `/impl-guide` source.",
            phase,
        )
        self.assertIn(
            "Keep them in the gitignored `comments/` directory, never commit them or put them in `research/`",
            phase,
        )
        self.assertIn("function pathUsesResearchDirectory", self.comments_tool)
        self.assertIn(
            "dump: refusing to write stakeholder comment data into research/",
            self.comments_tool,
        )

    def test_comment_backend_template_starts_closed_and_has_no_live_project_id(
        self,
    ) -> None:
        thread_rules = self.comments_rules.split(
            "match /prototypes/{prototypeId}/threads/{threadId} {", 1
        )[1]
        thread_rules = thread_rules.split("match /messages/{messageId} {", 1)[0]
        self.assertIn("return request.auth != null", self.comments_rules)
        self.assertIn(
            "return signedInWithEmail() && (hostedDomain() || explicitlyAllowed());",
            self.comments_rules,
        )
        self.assertIn("allow read: if reviewer();", thread_rules)
        self.assertIn("allow read, write: if false;", self.comments_rules)
        self.assertIn('"projectId": "replace-with-project-id"', self.comments_config)
        self.assertNotRegex(
            self.comments_config,
            r'"projectId"\s*:\s*"(?!replace-with-project-id")[^"]+"',
        )

    def test_comments_configuration_is_inert_json_without_global_fallbacks(
        self,
    ) -> None:
        config_fields = set(json.loads(self.comments_config))
        self.assertTrue(config_fields <= set(self.comments_schema["properties"]))
        self.assertFalse(self.comments_schema["additionalProperties"])
        self.assertFalse(
            self.comments_schema["properties"]["firebase"]["additionalProperties"]
        )
        self.assertIn("comments.config.schema.json", self.comments_layer)
        self.assertIn("comments.config.schema.json", self.comments_tool)
        self.assertNotIn("protoCommentsConfig", self.comments_layer)
        self.assertNotIn("PROTO_COMMENTS_CONFIG", self.comments_layer)
        self.assertIn("comments.config.json", self.phase_eleven)
        self.assertIn(
            'Remove every old `<script src="comments.config.js">` tag',
            self.phase_eleven,
        )

    def test_reviewer_domains_have_one_validated_rendered_deploy_path(self) -> None:
        domains = self.comments_schema["properties"]["allowedEmailDomains"]
        self.assertNotIn("minItems", domains)
        self.assertEqual("literal-dns-domain", domains["items"]["format"])
        self.assertIn("function literalDnsDomain", self.comments_tool)
        self.assertIn("function literalDnsDomain", self.comments_layer)
        self.assertIn("PROTO_COMMENTS_RULES_TEMPLATE_V1", self.comments_rules)
        self.assertIn("@@REVIEWER_DOMAIN_PREDICATE@@", self.comments_rules)
        self.assertEqual(
            "generated/comments.rules", self.firebase_config["firestore"]["rules"]
        )
        predeploy = self.firebase_config["firestore"]["predeploy"]
        self.assertEqual(1, len(predeploy))
        self.assertIn("render-comments-rules.js", predeploy[0])
        self.assertIn("--template ../templates/comments.rules", predeploy[0])
        self.assertTrue(COMMENTS_RULES.exists())
        self.assertIn("validateDeployConfig", self.comments_rules_renderer)
        phase = normalized(self.phase_eleven)
        self.assertIn("Missing or `[]` grants no domain access.", phase)
        self.assertIn(
            "Reviewer-domain matching alone is case-insensitive and exact", phase
        )
        self.assertIn("owner lookup remains exact and case-sensitive", phase)

    def test_publishing_instructions_disclose_comment_privacy(self) -> None:
        phase = normalized(self.phase_nine)
        self.assertIn("Before the first public push that invites reviewers", phase)
        self.assertIn("configured third-party backend stores their threads", phase)
        self.assertIn("dump contains names and email addresses", phase)
        self.assertIn("Keep every dump private and never commit it.", phase)

    def test_documented_anchor_fields_are_contained_in_both_comment_implementations(
        self,
    ) -> None:
        """Derive fields from the contract and source; do not pin a drifting literal list."""

        contract = section(
            self.phase_eleven,
            "\n#### Anchor contract\n",
            "\n### The workshop loop and its boundary\n",
        )
        documented = set(
            re.findall(r"^- `([A-Za-z][A-Za-z0-9]*)`$", contract, flags=re.MULTILINE)
        )
        builder = self.comments_layer[
            self.comments_layer.index("function anchorFor") : self.comments_layer.index(
                "function elementFor"
            )
        ]
        layer_fields = set(
            re.findall(r"^\s{6}([A-Za-z][A-Za-z0-9]*):", builder, flags=re.MULTILINE)
        )
        tool_fields = {
            field
            for field in documented
            if re.search(rf"\b{re.escape(field)}\b", self.comments_tool)
        }

        self.assertTrue(
            documented, "the anchor-contract matcher found no documented fields"
        )
        self.assertTrue(
            layer_fields, "the layer anchor matcher found no emitted fields"
        )
        self.assertTrue(
            layer_fields <= documented,
            f"the skill stopped documenting layer fields: {sorted(layer_fields - documented)}",
        )
        self.assertTrue(
            documented <= tool_fields,
            f"the tool stopped carrying documented fields: {sorted(documented - tool_fields)}",
        )

    def test_anchor_validation_and_rules_gap_are_documented_as_one_contract(
        self,
    ) -> None:
        phase = normalized(self.phase_eleven)
        self.assertIn(
            "Every anchor contains exactly all ten fields and no others.", phase
        )
        self.assertIn("validate this contract before any write", phase)
        self.assertIn(
            "Rules cannot universally type-check values under dynamic map keys",
            phase,
        )
        self.assertIn("anchor.keys().hasOnly", self.comments_rules)
        self.assertIn("anchor.keys().hasAll", self.comments_rules)
        self.assertIn(
            "data.anchor = validateCommentAnchor(data.anchor);", self.comments_tool
        )
        self.assertIn(
            "const anchor = validateCommentAnchor(thread && thread.anchor);",
            self.comments_layer,
        )

    def test_owner_role_rollout_and_deletion_lifecycle_are_explicit(self) -> None:
        phase = normalized(self.phase_eleven)
        for fragment in (
            '`allowed/{verified-email}` with `{ "user": "owner" }`',
            "Owner is a Firebase-project-wide role, not scoped by `prototypeId`",
            "smoke-test one owner and one ordinary reviewer",
            "one-way `open|resolved → deleting` transition",
            "messages are deleted in bounded batches and the parent is deleted last",
            "authoritative listener on that thread document",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, phase)
        self.assertIn(".data.user == 'owner'", self.comments_rules)
        self.assertIn("request.resource.data.status == 'deleting'", self.comments_rules)
        self.assertIn("resource.data.status == 'deleting'", self.comments_rules)

    def test_selection_is_documented_as_a_distinct_pre_composer_state(self) -> None:
        phase = normalized(self.phase_eleven)
        self.assertIn(
            "no composer opens until the reviewer clicks one valid point",
            phase,
        )
        self.assertIn("Cancel, Escape, sign-out, an error", phase)

    def test_panel_options_and_one_page_link_path_are_pinned(self) -> None:
        """The panel reaches each review page; it no longer renders one itself.

        This pinned the opposite until `…-1400#OP-04`: the panel lazily fetched
        `changelog.json` and `usecases.built.json` and re-rendered them in a
        drawer, a second cramped copy of content that already had a page. The
        invariant kept here is what replaced it — one normaliser, one button per
        configured page, and **no fetch at all** — because a fetch creeping back
        is how the second rendering returns.
        """

        phase = normalized(self.phase_six)
        for fragment in (
            # `normalized()` collapses the alignment padding these lines carry.
            "changelog: true,",
            "usecases: { label:'Use cases' },",
            "comments: true,",
            "each state and option has `doc`",
            "An option without `doc` is an incomplete state",
            "Keep the matching `usecases.json` beside this `protoTools.init` call",
            '"out": { "label": "Guest", "doc":',
            "The review-page rows are **links, not fake switches and not sheets**.",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, phase)
        for row in ("changelog", "usecases", "comments"):
            with self.subTest(row=row):
                self.assertIn(f"const {row} = pageLinkConfig(cfg.{row}", self.panel)
        self.assertEqual(
            1, self.panel.count("function pageLinkConfig(value, defaults)")
        )
        self.assertIsNone(
            re.search(r"\b(?:global\.)?fetch\s*\(", self.panel),
            "the panel fetches nothing: a fetch here is the in-panel rendering "
            "returning, which is the whole subject of the finding that removed it",
        )
        for gone in ("addContentSheet", "renderChangelog", "renderUsecases"):
            with self.subTest(removed=gone):
                self.assertNotIn(gone, self.panel)

    def test_screen_comment_controls_have_one_closed_panel_capability(self) -> None:
        phase = normalized(self.phase_six)
        for fragment in (
            "closed `comments` reviewer-control capability",
            "accepts no HTML or product UI",
            "create no fallback toolbar",
            "ordinary carried-state link to `comments.html`",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, phase)
        self.assertEqual(
            1, self.panel.count("function mountReviewerControls(type, callbacks)")
        )
        # Single-quoted since the shipped templates joined the tools under one
        # prettier config, whose `singleQuote` rewrote this literal. The
        # assertion still pins the exact source line on purpose: the closed
        # capability is the point, and a looser match would pass on a set that
        # had grown a second control type.
        self.assertIn(
            "const REVIEWER_CONTROL_TYPES = new Set(['comments']);", self.panel
        )
        self.assertNotIn("proto-comments-tools", self.comments_layer)

    def test_documented_usecase_schema_is_contained_in_the_generator_and_page(
        self,
    ) -> None:
        """The skill may grow the schema; the code must grow with every documented key.

        The second consumer was the panel until `…-1400#OP-04` removed its
        renderer. `usecases.html` is the renderer now, so the containment moved
        with the responsibility rather than being dropped — a documented key no
        code reads is exactly what this test exists to catch.
        """

        schema = section(
            self.phase_twelve,
            "\n#### `usecases.json` schema\n",
            "\nTwo validation rules keep the result as documentation rather than an optional\nconfig file:",
        )
        documented = set(
            re.findall(r"^- `([A-Za-z][A-Za-z0-9]*)`$", schema, flags=re.MULTILINE)
        )
        generator_fields = {
            field
            for field in documented
            if re.search(rf"\b{re.escape(field)}\b", self.usecases_tool)
        }
        page_fields = {
            field
            for field in documented
            if re.search(rf"\b{re.escape(field)}\b", self.usecases_page)
        }

        self.assertGreater(
            len(documented), 6, "the use-case schema matcher is vacuously small"
        )
        self.assertTrue(
            documented <= generator_fields,
            f"the generator misses documented keys: {sorted(documented - generator_fields)}",
        )
        self.assertTrue(
            documented <= page_fields,
            f"the use-case page misses documented keys: {sorted(documented - page_fields)}",
        )

    def test_use_cases_remain_an_opt_in_documentation_layer(self) -> None:
        phase = normalized(self.phase_twelve)
        self.assertIn("Use cases are opt-in: without `usecases.json`", phase)
        self.assertIn(
            "`node tools/refresh.js` reports the use-case step as skipped", phase
        )
        self.assertIn("the panel has no use-case button", phase)
        self.assertIn("the static screens continue to work normally", phase)
        self.assertIn("every state axis and every option has `doc`", phase)

    def test_the_built_usecase_payload_feeds_the_page_not_the_panel(self) -> None:
        """`usecases.built.json` is consumed by `usecases.html`, not the panel.

        IMPL-6 of a previous round removed the panel's use-case renderer
        (`design-prototype/templates/proto-tools.js` carries zero
        `global.fetch(` call sites, pinned by
        ``test_panel_options_and_one_page_link_path_are_pinned`` above), but
        PHASE 12 kept naming the panel as the built payload's consumer for two
        rounds after that removal (`…-1948#IV-05`). Pin what the payload
        **feeds** — never incidental wording — so the next renderer move
        cannot leave this phase behind again the same way.
        """
        phase = normalized(self.phase_twelve)
        self.assertIn("`usecases.built.json` for `usecases.html`", phase)
        self.assertIn(
            "`usecases.html` uses the compact payload to explain a switch and "
            "open a documented situation",
            phase,
        )
        self.assertIn(
            "let the generator and `usecases.html` consume the same file", phase
        )
        for stale in (
            "for the panel",
            "the panel uses the compact payload",
            "let the generator and panel consume the same file",
        ):
            with self.subTest(stale=stale):
                self.assertNotIn(stale, phase)

    def test_changelog_excludes_commits_with_only_generated_artifacts(self) -> None:
        self.assertIn("function generatedArtifactOnly(files)", self.changelog_tool)
        for fragment in (
            "name === 'changelog.json'",
            "name === 'usecases.built.json'",
            "name === 'docs/usecases.md'",
            "docs\\/usecases",
            "preview-[^/]+\\.png",
            "\\.fig",
            ".filter(entry => !generatedArtifactOnly(entry.files))",
        ):
            with self.subTest(fragment=fragment):
                self.assertIn(fragment, self.changelog_tool)

    def test_refresh_workflow_publishes_once_from_one_process_and_keeps_full_history(
        self,
    ) -> None:
        """OP-01/OP-04 (IMPL-3): the self-push this test used to pin is gone.

        `fetch-depth: 0` is the one loop-guard-era fragment that survives —
        `build-changelog.js` still refuses a shallow history — so it is
        asserted present while everything that guarded the retired
        self-triggering commit is asserted absent. The structural half of
        this contract (permissions, jobs, the Pages actions, the package
        contents) lives in `tests/test_prototype_refresh_workflow_contract.py`;
        this module stays scoped to text this repository authors and executes,
        matching `tests/test_npm_audit_workflow_contract.py`'s precedent.
        """
        self.assertIn("fetch-depth: 0", self.workflow)
        for fragment in (
            "contents: write",
            "[skip ci]",
            "paths-ignore:",
            'git commit -m "chore(prototype): refresh generated artifacts [skip ci]"',
        ):
            with self.subTest(fragment=fragment):
                self.assertNotIn(fragment, self.workflow)
        phase = normalized(self.phase_nine)
        self.assertIn("The workflow publishes; it never pushes.", phase)
        self.assertIn("There are two valid changelog orders.", phase)
        self.assertNotIn("Keep its three loop guards intact", phase)

    def test_refresh_workflow_and_skill_documentation_describe_the_same_architecture(
        self,
    ) -> None:
        """DoD 6 (IMPL-3): the template and PHASE 9 must not describe two
        different architectures after OP-01/OP-02/OP-03 land in one file and
        OP-04's documentation half lands in another — four paired facts,
        each read structurally off the template and textually off PHASE 9.

        The fourth pair is IV-03's: the shipped template runs `refresh.js`, whose
        project-supplied preview routes require an explicit operator opt-in, and a
        prototype declaring `refresh:previews` without it silently regenerates no hub
        previews while the job exits 0. The env key is read off the step that actually
        invokes `refresh.js`, so moving the opt-in to a different step, or to a
        workflow-level `env:` the step does not inherit in the reader's mind, is not
        credited.
        """
        data = yaml.safe_load(self.workflow)
        jobs = data.get("jobs", {})
        phase = normalized(self.phase_nine)

        # 1. The template deploys with the official Pages actions, and PHASE 9
        #    tells the operator to point Pages at GitHub Actions.
        uses = {
            step.get("uses")
            for job in jobs.values()
            for step in job.get("steps", [])
            if isinstance(step, dict) and step.get("uses")
        }
        self.assertTrue(
            any(str(u).startswith("actions/deploy-pages") for u in uses),
            "the template no longer deploys with actions/deploy-pages",
        )
        self.assertIn("set the Pages source to GitHub Actions", phase)

        # 2. The template writes nothing back to the repository, and PHASE 9
        #    says so in the operator's own words.
        for job in jobs.values():
            for step in job.get("steps", []) if isinstance(job, dict) else []:
                run = step.get("run") if isinstance(step, dict) else None
                if isinstance(run, str):
                    self.assertNotRegex(run, r"\bgit\s+(commit|push)\b")
        self.assertIn("The workflow publishes; it never pushes.", phase)

        # 3. The template packages the generated `.fig`, and PHASE 9 states
        #    where it ends up.
        include_entries: list[str] = []
        for job in jobs.values():
            for step in job.get("steps", []) if isinstance(job, dict) else []:
                env = step.get("env") if isinstance(step, dict) else None
                if not isinstance(env, dict):
                    continue
                for value in env.values():
                    if isinstance(value, str) and "\n" in value:
                        include_entries.extend(
                            line.strip() for line in value.splitlines() if line.strip()
                        )
        self.assertIn("*.fig", include_entries)
        self.assertIn(
            "The generated `.fig` is one of those include entries, so it "
            "lands at a stable URL beside the hub",
            phase,
        )

        # 4. The step that runs refresh.js grants the package-scripts opt-in, and
        #    PHASE 9 names it.
        refresh_steps = [
            step
            for job in jobs.values()
            for step in (job.get("steps", []) if isinstance(job, dict) else [])
            if isinstance(step, dict) and "refresh.js" in str(step.get("run", ""))
        ]
        self.assertTrue(
            refresh_steps, "the template no longer runs tools/refresh.js at all"
        )
        for step in refresh_steps:
            env = step.get("env")
            self.assertIsInstance(
                env,
                dict,
                f"the {step.get('name')!r} step runs refresh.js with no env: block",
            )
            self.assertIn(
                "REFRESH_ALLOW_PACKAGE_SCRIPTS",
                env,
                f"the {step.get('name')!r} step runs refresh.js without granting the "
                "package-scripts opt-in, so a prototype declaring refresh:previews "
                "regenerates nothing and the job still exits 0",
            )
        self.assertIn("REFRESH_ALLOW_PACKAGE_SCRIPTS", phase)


if __name__ == "__main__":  # pragma: no cover - convenience entry point
    unittest.main()
