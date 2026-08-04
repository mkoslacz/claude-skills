#!/usr/bin/env python3
"""Validate a revert-probe spec against the working tree, then measure it.

A revert probe is the admissible form of an expected effect whose observable is
existence rather than a quantity (`references/review-lifecycle.md`, `## Expected
effects`): delete the fix, confirm the named test fails. The specification is
written by whoever implements a card and executed by whoever integrates the
round, so the payload travels between two agents as text and nothing checked it
against the artifact before it ran.

The measured cost of that gap, from one round of eighteen probes: two specs were
not executable as written — one carried a trailing prose paragraph inside its
payload, one named code and test methods its author had since revised — and four
more were reported unexecutable by a hand-written driver rather than by the
invariant under test. Worse, one probe was *vacuous*: its "new" text was
byte-identical to the text already in the file, so it was green before the fix
and green after, exercising neither rule. It was caught by an adversarial audit,
not by execution, because a probe that changes nothing cannot fail.

So this runner refuses first and measures second:

* the target must exist, be a regular file, and live under the root;
* `payload_old` must be present in it **verbatim and exactly once**;
* the mutation must change the file's bytes — `payload_new == payload_old`, and
  any payload whose application leaves the file byte-identical, is refused as
  inert, which is the vacuous-probe case above;
* every predicted test name must resolve to a test defined in the repository;
* a probe predicting *no* reddened test must declare itself a green control and
  say what it demonstrates.

That last pair is the distinction the card asks for. "Changed nothing the
assertion reads" and "expected to stay green" both end in a green run, so
execution can never separate them. The runner separates them before execution
instead: an inert payload is refused outright, and a legitimately green probe
must say so in its spec. A green result then means the file really did change
and the assertion really did not move — evidence rather than an absence.

Nothing here outlives the run. The spec is an input file the caller supplies and
the results go to stdout; no archive, registry, or run history is written. The
tree is restored from a snapshot of the **working tree** taken immediately before
the mutation, never from `HEAD`, because the round under measurement is
uncommitted while its probes run, and the restore is verified byte for byte.

Reddened tests are reported as a set *difference* against a baseline run of the
same command, so a tree carrying known failures reports what this probe broke
rather than a raw total, and a scoped command (one module rather than the suite)
is measured against its own baseline.

Spec format — JSON, one object with a `probes` list:

    {"probes": [{
        "probe_id": "PROBE-1",
        "card": "IMPL-3",
        "target_path": "references/finding_guard.py",
        "payload_old": "    if x:\\n        return 1\\n",
        "payload_new": "",
        "command": "python3 -m unittest tests.test_finding_guard",
        "predicted_reddened_tests": ["test_something"]
    }]}

`payload_new: ""` deletes the payload. `card` is optional provenance. A probe
predicting an empty set adds `"green_control": "<what it demonstrates>"`.

Usage:

    python3 tools/probe_runner.py --spec probes.json [--root .] [--validate-only]

Exit code 0 only when every probe was executable and matched its prediction.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

REQUIRED_FIELDS = (
    "probe_id",
    "target_path",
    "payload_old",
    "payload_new",
    "command",
    "predicted_reddened_tests",
)
# Two fields are legitimately empty and must not read as missing: `payload_new`
# is empty whenever the probe deletes its payload, and an empty prediction is how
# a declared green control says it expects nothing to redden.
NON_EMPTY_FIELDS = ("probe_id", "target_path", "payload_old", "command")
FAILING_TEST = re.compile(r"^(?:FAIL|ERROR):\s+(\S+)(?:\s+\(([\w.]+)\))?")
TEST_DEFINITION = re.compile(r"^\s*def (test_\w+)\s*\(")
RAN_TESTS = re.compile(r"^Ran (\d+) tests?", re.MULTILINE)


@dataclass(frozen=True)
class Probe:
    probe_id: str
    target_path: str
    payload_old: str
    payload_new: str
    command: str
    predicted: tuple[str, ...]
    card: str = ""
    green_control: str = ""


@dataclass(frozen=True)
class Result:
    probe_id: str
    verdict: str
    reasons: tuple[str, ...] = ()
    reddened: tuple[str, ...] = ()
    healed: tuple[str, ...] = ()
    baseline: tuple[str, ...] = ()
    ran: str = ""

    @property
    def ok(self) -> bool:
        return self.verdict in {"match", "green-control"}


@dataclass
class Spec:
    probes: list[Probe] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)


def load_spec(path: Path) -> Spec:
    """Read the spec, reporting one error per unusable probe rather than raising."""
    spec = Spec()
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
        spec.errors.append(f"{path}: unreadable probe spec ({error})")
        return spec
    if not isinstance(raw, dict) or not isinstance(raw.get("probes"), list):
        spec.errors.append(f"{path}: spec must be an object with a `probes` list")
        return spec
    for index, item in enumerate(raw["probes"]):
        if not isinstance(item, dict):
            spec.errors.append(f"{path}: probe {index} is not an object")
            continue
        missing = [
            name
            for name in REQUIRED_FIELDS
            if item.get(name) is None
            or (name in NON_EMPTY_FIELDS and not str(item[name]).strip())
        ]
        if missing:
            named = item.get("probe_id", f"probe {index}")
            spec.errors.append(
                f"{named}: malformed spec; missing {', '.join(missing)}. A probe "
                "needs a target, a byte-exact payload, a command, and a predicted "
                "reddened set"
            )
            continue
        predicted = item["predicted_reddened_tests"]
        if not isinstance(predicted, list):
            spec.errors.append(
                f"{item['probe_id']}: malformed spec; predicted_reddened_tests must "
                "be a list of test names"
            )
            continue
        spec.probes.append(
            Probe(
                probe_id=str(item["probe_id"]),
                target_path=str(item["target_path"]),
                payload_old=str(item["payload_old"]),
                payload_new=str(item["payload_new"]),
                command=str(item["command"]),
                predicted=tuple(str(name) for name in predicted),
                card=str(item.get("card", "")),
                green_control=str(item.get("green_control", "")),
            )
        )
    return spec


def method_name(test: str) -> str:
    """The bare method name of a test id, however the id was written.

    `unittest` prints `FAIL: test_x (module.Class.test_x)` and a ledger may
    record either form, so both sides are compared on the last dotted segment.
    Two classes defining the same method name would be conflated; no such case
    exists here, and the printed result carries the full ids either way.
    """
    return test.rsplit(".", 1)[-1].strip()


def test_inventory(root: Path) -> set[str]:
    """Every `test_*` method defined under `root/tests`, or an empty set.

    An empty inventory disables the predicted-name check rather than failing
    every probe: a repository laying its tests out differently must still be
    able to run one.
    """
    directory = root / "tests"
    if not directory.is_dir():
        return set()
    names: set[str] = set()
    for path in sorted(directory.rglob("*.py")):
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        names.update(
            match.group(1)
            for line in text.splitlines()
            if (match := TEST_DEFINITION.match(line))
        )
    return names


def failing_tests(output: str) -> set[str]:
    """The method names `unittest` reported as FAIL or ERROR in `output`."""
    found: set[str] = set()
    for line in output.splitlines():
        match = FAILING_TEST.match(line.strip())
        if match:
            found.add(method_name(match.group(2) or match.group(1)))
    return found


def ran_count(output: str) -> str:
    match = RAN_TESTS.search(output)
    return match.group(1) if match else "?"


def validate(probe: Probe, root: Path) -> list[str]:
    """Every refusal that must happen before the tree is touched."""
    reasons: list[str] = []
    target = root / probe.target_path
    if not target.is_file() or target.is_symlink():
        return [
            f"target-missing: {probe.target_path} is not a regular file under {root}"
        ]
    try:
        content = target.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return [f"target-missing: {probe.target_path} is not readable UTF-8 text"]
    occurrences = content.count(probe.payload_old)
    if occurrences == 0:
        reasons.append(
            f"payload-absent: payload_old is not present verbatim in "
            f"{probe.target_path}; {_divergence(content, probe.payload_old)}"
        )
    elif occurrences > 1:
        reasons.append(
            f"payload-ambiguous: payload_old occurs {occurrences} times in "
            f"{probe.target_path}; extend it until it names one site"
        )
    elif content.replace(probe.payload_old, probe.payload_new, 1) == content:
        reasons.append(
            "payload-inert: applying this payload leaves "
            f"{probe.target_path} byte-identical, so the probe exercises neither "
            "the old rule nor the new one"
        )
    inventory = test_inventory(root)
    unknown = sorted(
        name
        for name in probe.predicted
        if inventory and method_name(name) not in inventory
    )
    if unknown:
        reasons.append(
            f"predicted-test-unknown: {', '.join(unknown)} names no test defined "
            "under tests/; the prediction describes code that has since been revised"
        )
    if not probe.predicted and not probe.green_control:
        reasons.append(
            "undeclared-green-prediction: a probe predicting no reddened test must "
            "declare `green_control` and say what staying green demonstrates; "
            "otherwise a green run cannot be told from a probe that missed"
        )
    return reasons


def _divergence(content: str, payload: str) -> str:
    """Where a payload stops matching the file — the trailing-prose diagnostic."""
    lines = payload.splitlines()
    matched = 0
    for count in range(1, len(lines) + 1):
        if "\n".join(lines[:count]) in content:
            matched = count
        else:
            break
    if not matched:
        return "no leading line of the payload occurs in the target"
    if matched == len(lines):
        return "every line matches, so the payload's own leading or trailing whitespace is what does not"
    return (
        f"its first {matched} line(s) match, and line {matched + 1} "
        f"({lines[matched].strip()!r}) does not — prose does not belong in a payload"
    )


def measure(probe: Probe, root: Path) -> Result:
    """Run the baseline, mutate, run again, restore, and verify the restore."""
    target = root / probe.target_path
    snapshot = target.read_bytes()
    baseline = failing_tests(_run(probe.command, root))
    try:
        target.write_text(
            target.read_text(encoding="utf-8").replace(
                probe.payload_old, probe.payload_new, 1
            ),
            encoding="utf-8",
        )
        output = _run(probe.command, root)
    finally:
        target.write_bytes(snapshot)
    if target.read_bytes() != snapshot:
        return Result(probe.probe_id, "restore-failed", ("the working tree differs",))
    probed = failing_tests(output)
    reddened = tuple(sorted(probed - baseline))
    healed = tuple(sorted(baseline - probed))
    predicted = {method_name(name) for name in probe.predicted}
    if predicted:
        verdict = "match" if set(reddened) == predicted else "mismatch"
    else:
        verdict = "green-control" if not reddened else "mismatch"
    return Result(
        probe_id=probe.probe_id,
        verdict=verdict,
        reddened=reddened,
        healed=healed,
        baseline=tuple(sorted(baseline)),
        ran=ran_count(output),
    )


def _run(command: str, root: Path) -> str:
    completed = subprocess.run(
        command,
        shell=True,
        cwd=str(root),
        check=False,
        capture_output=True,
        text=True,
    )
    return f"{completed.stdout}\n{completed.stderr}"


def execute(spec: Spec, root: Path, validate_only: bool = False) -> list[Result]:
    results: list[Result] = []
    for probe in spec.probes:
        reasons = validate(probe, root)
        if reasons:
            results.append(Result(probe.probe_id, "refused", tuple(reasons)))
            continue
        if validate_only:
            results.append(Result(probe.probe_id, "valid"))
            continue
        results.append(measure(probe, root))
    return results


def report(results: list[Result], spec: Spec) -> None:
    for error in spec.errors:
        print(f"ERROR: {error}", file=sys.stderr)
    if not spec.probes:
        print("no probes specified; nothing to measure")
        return
    print("| Probe | Verdict | Reddened (set difference) | Detail |")
    print("|---|---|---|---|")
    for result in results:
        reddened = ", ".join(result.reddened) or "—"
        detail = "; ".join(result.reasons) or (
            f"ran={result.ran}"
            + (f"; healed {', '.join(result.healed)}" if result.healed else "")
        )
        print(f"| `{result.probe_id}` | {result.verdict} | {reddened} | {detail} |")


def main() -> int:
    parser = argparse.ArgumentParser(description="Run revert probes against a spec.")
    parser.add_argument("--spec", type=Path, required=True)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument(
        "--validate-only",
        action="store_true",
        help="refuse a stale, inert or malformed payload without running anything",
    )
    args = parser.parse_args()
    root = args.root.resolve()
    if not root.is_dir():
        print(f"ERROR: --root {root} is not an existing directory", file=sys.stderr)
        return 1
    spec = load_spec(args.spec)
    results = execute(spec, root, args.validate_only)
    report(results, spec)
    return (
        0
        if not spec.errors
        and all(result.ok or result.verdict == "valid" for result in results)
        else 1
    )


if __name__ == "__main__":
    raise SystemExit(main())
