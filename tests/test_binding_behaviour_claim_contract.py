"""Differential guard for CLAUDE.md's checkout-estimator disposition claims.

IMPL-07 (source `docs/audits/code-review-report-v14.md#CR-04`): CLAUDE.md's `## Current
state` claimed custom filters, LFS smudge, `working-tree-encoding` and
`core.sparseCheckout` "still refuse by name" — none of the four is refused at HEAD, and the
claim was falsified by the very next commit of the session that wrote it. This is the
fourth cycle on the same class ("a rule lives in repository prose and no code derives it
from the artifact it describes" — see the recurrence table in
`docs/impl-guides/code-review-report-v14-impl-guide-20260817-2209.md`); three earlier
cycles each closed one hand-copied instance and the class returned under a fresh one every
time, because each guard compared a hand-written doc list against a hand-written fixture
list that could shrink in lockstep. This guard is built the other way: the subject set is
read from *production*, by AST, never copied — the same idiom
`tests/test_skill_behaviour.py::guard_outcome_vocabularies()` already uses for the guard's
own outcome vocabulary — and the derived set is floored, so a parser or a production
constant that quietly moves is a named failure instead of a silently empty comparison.

Same four-vector defense as `AbsoluteLineRangeInExpectedEffectsTests` in
`tests/test_report_content_contract.py` (see the module comment above
`LINE_RANGE_RULE_COMMIT` there for the pattern this mirrors):

  subject set  Every shape `references/scratch_workspace.py` actually reads for the
               checkout estimate — the five-element `checkout_attributes` tuple inside
               `_estimate_checkout_capacity` plus the three `_checkout_config_values` call
               sites — derived by AST from the live module, never a copied list.
  boundary     None. This is a live differential re-measurement against the *current*
               tree on every run, not a corpus of past immutable reports; nothing here
               freezes at a commit the way the report-content guards do.
  exception    Deliberately absent, not merely empty — the same stance
               `AbsoluteLineRangeInExpectedEffectsTests` records above
               `LINE_RANGE_RULE_COMMIT`. A binding-instruction claim production does not
               back is a real defect and earns a finding, not a suppressed row.
  remedy       CLAUDE.md is corrected before it is committed; going forward, this module is
               what turns a stale disposition claim into a red suite instead of a fifth
               cycle on the same class.
"""

from __future__ import annotations

import ast
import re
import subprocess
import tempfile
import unittest
from collections.abc import Callable
from pathlib import Path

from references import scratch_workspace
from references.scratch_workspace import (
    CheckoutEstimate,
    RepositoryIdentity,
    ScratchWorkspaceSafetyError,
    resolve_repository,
)


ROOT = Path(__file__).resolve().parents[1]
SCRATCH_WORKSPACE_SOURCE = ROOT / "references" / "scratch_workspace.py"
CLAUDE_MD = ROOT / "CLAUDE.md"

CURRENT_STATE_HEADING = "## Current state"
DISPOSITIONS_HEADING = "### Checkout estimator dispositions"
DISPOSITION_BULLET = re.compile(r"^- `([^`]+)`: (\w+)$")

# Measured at this round's own base: production reads exactly 8 shapes. Floored, not
# pinned, so a ninth shape widens the subject set instead of reddening this test; only a
# derived set *shrinking* below 8 is the failure this guards against — the parser or the
# `checkout_attributes`/`_checkout_config_values` constants it reads have moved and the
# guard is reading nothing.
DERIVED_SHAPE_FLOOR = 8


def derive_checkout_shapes(source: str) -> frozenset[str]:
    """Every shape `_estimate_checkout_capacity` reads, read from source by AST.

    Two distinct code shapes carry the subject set: the `checkout_attributes` tuple
    assigned inside `_estimate_checkout_capacity` (Git attribute names, declared as bytes
    literals), and every `_checkout_config_values(identity, "<key>")` call site (Git config
    keys, declared as string literals). Reading both by AST instead of copying today's
    names into this module means a ninth shape production starts reading becomes a named
    failure — "production reads a shape no instruction file claims" — rather than a stale
    test nobody notices.
    """
    tree = ast.parse(source)
    shapes: set[str] = set()
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Assign)
            and len(node.targets) == 1
            and isinstance(node.targets[0], ast.Name)
            and node.targets[0].id == "checkout_attributes"
            and isinstance(node.value, ast.Tuple)
        ):
            for element in node.value.elts:
                if isinstance(element, ast.Constant) and isinstance(
                    element.value, bytes
                ):
                    shapes.add(element.value.decode("ascii"))
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "_checkout_config_values"
            and len(node.args) >= 2
            and isinstance(node.args[1], ast.Constant)
            and isinstance(node.args[1].value, str)
        ):
            shapes.add(node.args[1].value)
    return frozenset(shapes)


DERIVED_SHAPES = derive_checkout_shapes(
    SCRATCH_WORKSPACE_SOURCE.read_text(encoding="utf-8")
)


def _section_body(text: str, heading: str) -> str:
    """The body of a top-level `## heading` section, ending before the next `## `.

    A missing heading is a named `AssertionError`, never an empty parse — a routine
    cleanup that drops or renames the heading must not silently disarm every guard that
    depends on it.
    """
    lines = text.splitlines()
    try:
        start = lines.index(heading)
    except ValueError:
        raise AssertionError(
            f"CLAUDE.md carries no {heading!r} heading — the disposition-claim guard has "
            "nothing to parse"
        ) from None
    end = next(
        (i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")),
        len(lines),
    )
    return "\n".join(lines[start + 1 : end])


def _subsection_body(body: str, heading: str) -> str:
    """The body of a `### heading` nested inside an already-located `## ` section body."""
    lines = body.splitlines()
    try:
        start = lines.index(heading)
    except ValueError:
        raise AssertionError(
            f"{CURRENT_STATE_HEADING!r} carries no {heading!r} subheading — the "
            "disposition-claim guard has nothing to parse"
        ) from None
    end = next(
        (
            i
            for i in range(start + 1, len(lines))
            if lines[i].startswith("## ") or lines[i].startswith("### ")
        ),
        len(lines),
    )
    return "\n".join(lines[start + 1 : end])


def claimed_dispositions(text: str) -> dict[str, str]:
    """CLAUDE.md's per-shape disposition claims, located by heading before parsing.

    `## Current state` is the highest-churn narrative section in the file; a routine
    cleanup that sweeps loose sub-bullets and drops the `### Checkout estimator
    dispositions` subsection would otherwise disarm this guard silently, because a subset
    assertion over an empty parse is vacuous. Both headings are therefore located by name
    first, each raising a named failure when absent, before any bullet is parsed.
    """
    body = _section_body(text, CURRENT_STATE_HEADING)
    dispositions_body = _subsection_body(body, DISPOSITIONS_HEADING)
    claims: dict[str, str] = {}
    for line in dispositions_body.splitlines():
        match = DISPOSITION_BULLET.match(line.strip())
        if match:
            claims[match.group(1)] = match.group(2)
    return claims


def classify(shaped: CheckoutEstimate, control: CheckoutEstimate) -> str:
    """One shape's disposition, differentially against a control measurement.

    Branch order is a precedence *decision*, documented here rather than left to fall out
    of assertion order, because `neutralized` and `bounded` are not disjoint: measured, the
    `filter` shape satisfies both. Declaring any attribute at all requires a committed
    `.gitattributes`, and that file is one more tracked blob the control repository (which
    carries none) lacks — so the shaped estimate is larger than control purely from that
    overhead, independent of whether the declared shape itself changes a materialized
    size. Checking `neutralized_filters` before the size comparison is what keeps `filter`
    classified as `neutralized`, the disposition CLAUDE.md's prose already uses for it
    ("removed", never "bounded").
    """
    if shaped.neutralized_filters:
        return "neutralized"
    if shaped.allocated_bytes > control.allocated_bytes:
        return "bounded"
    if shaped.allocated_bytes == control.allocated_bytes:
        return "admitted"
    raise AssertionError(
        "shaped estimate is smaller than control — the estimator's own documented "
        "invariant ('never smaller than what lands on disk') is broken"
    )


def differential_disposition(
    control: CheckoutEstimate, estimate: Callable[[], CheckoutEstimate]
) -> str:
    """`refused` on a raise, else `classify`'s reading of the successful estimate."""
    try:
        shaped = estimate()
    except ScratchWorkspaceSafetyError:
        return "refused"
    return classify(shaped, control)


class HeadingLocationTests(unittest.TestCase):
    """A missing heading is a named failure, never an empty parse (cheap, no fixtures)."""

    def test_a_missing_current_state_heading_names_itself(self) -> None:
        with self.assertRaisesRegex(AssertionError, r"no '## Current state' heading"):
            claimed_dispositions("# doc\n\nsome other content\n")

    def test_a_missing_dispositions_subheading_names_itself(self) -> None:
        text = "## Current state\n\n- some other bullet\n\n## Gotchas\n"
        with self.assertRaisesRegex(
            AssertionError, r"no '### Checkout estimator dispositions' subheading"
        ):
            claimed_dispositions(text)

    def test_a_well_formed_fixture_parses_every_bullet(self) -> None:
        text = (
            "## Current state\n\n"
            "- unrelated bullet\n\n"
            "### Checkout estimator dispositions\n\n"
            "prose line\n\n"
            "- `filter`: neutralized\n"
            "- `text`: bounded\n\n"
            "## Gotchas\n"
        )
        self.assertEqual(
            claimed_dispositions(text), {"filter": "neutralized", "text": "bounded"}
        )


class BindingBehaviourClaimTests(unittest.TestCase):
    """Measures every derived shape once, against real disposable repositories."""

    _TARGET_CONTENT = b"binding-behaviour-probe line\n" * 800  # 24,000 bytes

    @classmethod
    def setUpClass(cls) -> None:
        cls.temporary = tempfile.TemporaryDirectory(prefix="binding-behaviour-claim-")
        cls.temp_root = Path(cls.temporary.name)
        cls.platform_temp = cls.temp_root / "platform-temp"
        cls.platform_temp.mkdir()
        (
            cls.control_repository,
            cls.control_identity,
            cls.control_base,
        ) = cls._build_repository("control", attributes=None)
        cls.control_estimate = scratch_workspace._estimate_checkout_capacity(
            cls.control_identity, cls.control_base, cls.platform_temp
        )
        cls.dispositions = cls._measure_all_shapes()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.temporary.cleanup()

    @staticmethod
    def _git(*args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["git", *args],
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

    @classmethod
    def _build_repository(
        cls,
        name: str,
        *,
        attributes: str | None,
        content: bytes | None = None,
    ) -> tuple[Path, RepositoryIdentity, str]:
        repository = cls.temp_root / name
        cls._git("init", "-q", str(repository))
        cls._git("-C", str(repository), "config", "user.email", "tests@example.invalid")
        cls._git(
            "-C", str(repository), "config", "user.name", "Binding Behaviour Tests"
        )
        (repository / "target.bin").write_bytes(
            content if content is not None else cls._TARGET_CONTENT
        )
        if attributes is not None:
            (repository / ".gitattributes").write_text(attributes, encoding="utf-8")
        cls._git("-C", str(repository), "add", ".")
        cls._git("-C", str(repository), "commit", "-qm", "base")
        base = cls._git("-C", str(repository), "rev-parse", "HEAD").stdout.strip()
        return repository, resolve_repository(repository), base

    # Every derived shape needs a concrete fixture recipe: an attribute shape gets its own
    # committed repository (Git attributes are read `--source=<sha>`, so a control-vs-shaped
    # comparison needs two commits); a config shape reuses the control repository's own
    # commit and mutates live, per-repository config instead (`_checkout_config_values`
    # reads current config, not a pinned tree). `working-tree-encoding` alone needs its
    # working-tree content actually encoded UTF-16 — Git re-encodes the declared way at
    # `add` time and refuses a mismatched byte stream, which every other shape's plain
    # ASCII content would trip.
    _ATTRIBUTE_SHAPES: dict[str, str] = {
        "filter": "target.bin filter=binding-behaviour-probe\n",
        "text": "target.bin text=auto\n",
        "eol": "target.bin eol=crlf\n",
        "working-tree-encoding": "target.bin working-tree-encoding=UTF-16\n",
        "ident": "target.bin ident\n",
    }
    _CONFIG_SHAPES: dict[str, tuple[str, str]] = {
        "core.autocrlf": ("core.autocrlf", "true"),
        "core.eol": ("core.eol", "crlf"),
        "core.sparseCheckout": ("core.sparseCheckout", "true"),
    }

    @classmethod
    def _shape_content(cls, shape: str) -> bytes:
        if shape == "working-tree-encoding":
            return cls._TARGET_CONTENT.decode("ascii").encode("utf-16")
        return cls._TARGET_CONTENT

    @classmethod
    def _measure_all_shapes(cls) -> dict[str, str]:
        results: dict[str, str] = {}
        for shape, attributes in cls._ATTRIBUTE_SHAPES.items():
            _repository, identity, base = cls._build_repository(
                f"shape-{shape}",
                attributes=attributes,
                content=cls._shape_content(shape),
            )
            results[shape] = differential_disposition(
                cls.control_estimate,
                lambda identity=identity, base=base: (
                    scratch_workspace._estimate_checkout_capacity(
                        identity, base, cls.platform_temp
                    )
                ),
            )
        for shape, (key, value) in cls._CONFIG_SHAPES.items():
            cls._git("-C", str(cls.control_repository), "config", key, value)
            try:
                results[shape] = differential_disposition(
                    cls.control_estimate,
                    lambda: scratch_workspace._estimate_checkout_capacity(
                        cls.control_identity, cls.control_base, cls.platform_temp
                    ),
                )
            finally:
                cls._git(
                    "-C", str(cls.control_repository), "config", "--unset-all", key
                )
        return results

    # --- the guard itself ------------------------------------------------------------

    def test_the_derived_shape_set_is_floored(self) -> None:
        self.assertGreaterEqual(
            len(DERIVED_SHAPES),
            DERIVED_SHAPE_FLOOR,
            "references/scratch_workspace.py now reads fewer than "
            f"{DERIVED_SHAPE_FLOOR} checkout shapes — the AST parser or the "
            "`checkout_attributes`/`_checkout_config_values` constants it reads have "
            "moved, and this guard is reading nothing",
        )

    def test_every_derived_shape_has_a_fixture_recipe(self) -> None:
        recipe_shapes = frozenset(self._ATTRIBUTE_SHAPES) | frozenset(
            self._CONFIG_SHAPES
        )
        missing = DERIVED_SHAPES - recipe_shapes
        self.assertEqual(
            missing,
            set(),
            f"production reads a shape this test has no differential-fixture recipe for: "
            f"{sorted(missing)}",
        )

    def test_claude_md_claims_exactly_the_shapes_production_reads(self) -> None:
        claimed = claimed_dispositions(CLAUDE_MD.read_text(encoding="utf-8"))
        missing_claim = DERIVED_SHAPES - claimed.keys()
        stale_claim = claimed.keys() - DERIVED_SHAPES
        self.assertEqual(
            missing_claim,
            set(),
            f"production reads a shape no instruction file claims: {sorted(missing_claim)}",
        )
        self.assertEqual(
            stale_claim,
            set(),
            f"CLAUDE.md claims a shape production does not read: {sorted(stale_claim)}",
        )
        no_recipe = claimed.keys() - (
            frozenset(self._ATTRIBUTE_SHAPES) | frozenset(self._CONFIG_SHAPES)
        )
        self.assertEqual(
            no_recipe,
            set(),
            f"CLAUDE.md claims a shape with no fixture recipe: {sorted(no_recipe)}",
        )

    def test_claude_md_dispositions_match_the_live_differential_measurement(
        self,
    ) -> None:
        claimed = claimed_dispositions(CLAUDE_MD.read_text(encoding="utf-8"))
        mismatched = {
            shape: (claimed.get(shape), self.dispositions[shape])
            for shape in DERIVED_SHAPES
            if claimed.get(shape) != self.dispositions[shape]
        }
        self.assertEqual(
            mismatched,
            {},
            "CLAUDE.md's claimed disposition disagrees with the live differential "
            f"measurement (claimed, measured): {mismatched}",
        )

    def test_no_instruction_file_still_claims_a_refusal(self) -> None:
        # CR-04's own emitted-effect observable, re-read as a guard: none of the four
        # shapes it named (filter, working-tree-encoding, LFS smudge, sparseCheckout) is
        # refused at HEAD, and no instruction file may say otherwise.
        for name in ("CLAUDE.md", "AGENTS.md", "README.md"):
            with self.subTest(document=name):
                text = (ROOT / name).read_text(encoding="utf-8")
                self.assertNotRegex(text, re.compile(r"refuse[sd]? by name"))

    def test_the_filter_shape_is_both_neutralized_and_larger_than_control(self) -> None:
        # Non-vacuity for `classify`'s documented precedence decision: if the filter shape
        # were only `neutralized` and never actually larger, the branch order this guard
        # pins would be untested rather than load-bearing.
        _repository, identity, base = self._build_repository(
            "precedence-check-filter", attributes=self._ATTRIBUTE_SHAPES["filter"]
        )
        shaped = scratch_workspace._estimate_checkout_capacity(
            identity, base, self.platform_temp
        )
        self.assertTrue(shaped.neutralized_filters)
        self.assertGreater(
            shaped.allocated_bytes, self.control_estimate.allocated_bytes
        )
        self.assertEqual(classify(shaped, self.control_estimate), "neutralized")

    # --- non-vacuity companions -------------------------------------------------------

    def test_a_wrong_disposition_planted_in_turn_is_caught(self) -> None:
        for shape in sorted(DERIVED_SHAPES):
            with self.subTest(shape=shape):
                wrong = next(
                    verdict
                    for verdict in ("refused", "neutralized", "bounded", "admitted")
                    if verdict != self.dispositions[shape]
                )
                claimed = dict(self.dispositions)
                claimed[shape] = wrong
                mismatched = {
                    name: (claimed[name], self.dispositions[name])
                    for name in DERIVED_SHAPES
                    if claimed[name] != self.dispositions[name]
                }
                self.assertEqual(mismatched, {shape: (wrong, self.dispositions[shape])})

    def test_an_all_matching_fixture_produces_no_mismatch(self) -> None:
        claimed = dict(self.dispositions)
        mismatched = {
            name: (claimed[name], self.dispositions[name])
            for name in DERIVED_SHAPES
            if claimed[name] != self.dispositions[name]
        }
        self.assertEqual(mismatched, {})

    def test_flipping_the_classifier_reddens_both_companions(self) -> None:
        # "Flipping the production classifier must redden them": swap `classify`'s module
        # global for a constant-returning stub, re-derive dispositions with it, and prove
        # both companions above now disagree with the live CLAUDE.md claim — restored in
        # `finally` so no state leaks into the rest of the suite.
        import tests.test_binding_behaviour_claim_contract as module

        original = module.classify
        module.classify = lambda shaped, control: "admitted"  # type: ignore[assignment]
        try:
            broken = {
                shape: differential_disposition(
                    self.control_estimate,
                    lambda shape=shape: scratch_workspace._estimate_checkout_capacity(
                        *self._identity_and_base(shape)
                    ),
                )
                for shape in self._ATTRIBUTE_SHAPES
            }
        finally:
            module.classify = original
        claimed = claimed_dispositions(CLAUDE_MD.read_text(encoding="utf-8"))
        disagreement = {
            shape: (claimed[shape], broken[shape])
            for shape in broken
            if claimed[shape] != broken[shape]
        }
        self.assertNotEqual(
            disagreement,
            {},
            "flipping the classifier to a constant must disagree with at least one "
            "real CLAUDE.md claim, or the companions above are vacuous",
        )

    def _identity_and_base(self, shape: str) -> tuple[RepositoryIdentity, str, Path]:
        _repository, identity, base = self._build_repository(
            f"flip-check-{shape}",
            attributes=self._ATTRIBUTE_SHAPES[shape],
            content=self._shape_content(shape),
        )
        return identity, base, self.platform_temp


if __name__ == "__main__":
    unittest.main()
