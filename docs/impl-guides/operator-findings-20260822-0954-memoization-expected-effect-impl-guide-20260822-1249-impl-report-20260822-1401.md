# Implementation Report — OP-01 memoized-reader observation

**Delivery round:** 1 of 5

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20260822-0954-memoization-expected-effect-impl-guide-20260822-1249.md`
- **Source report:** `docs/audits/operator-findings-20260822-0954-memoization-expected-effect.md`
- **Goal doc:** `docs/impl-guides/operator-findings-20260822-0954-memoization-expected-effect-impl-guide-20260822-1249-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260822-0954-memoization-expected-effect-impl-guide-20260822-1249.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260822-1249.md`
- **Severity floor:** medium
- **Start profile:** promoted
- **Invocation mode:** initial/full
- **Verification feedback:** none — initial/full attempt
- **Previous verification-chain head:** none — initial/full attempt
- **Newest prior implementation evidence:** none — initial/full attempt
- **Attempted card subset:** `docs/impl-guides/operator-findings-20260822-0954-memoization-expected-effect-impl-guide-20260822-1249.md#IMPL-01`
- **Result commit:** `d8fe5349a7b4f307d051e09dbb1212945fe1a1e5`
- **Toolkit version:** 10.0.0
- **Runtime and workspace mode:** protected implementation owner in the shared working directory; the later verifier must use a fresh detached worktree for the paired observation.
- **Reasoning tier applied:** IMPL-01 used `standard` with the package's `promoted` profile, resolved to `gpt-5.6-terra` at `high` effort, per agent. The implementation owner may count parser calls but cannot own a D2, verification, outcome, or default-route verdict.
- **Agent bases:** the implementation owner began from clean `67d1dc6cf127fc671ee375c7f7bdf4e9eca757f6`, the committed package; the test-only change landed at clean `d8fe5349a7b4f307d051e09dbb1212945fe1a1e5`. No writable worker base diverged.
- **Routing receipt:** one source and one card assertion; expected base `67d1dc6cf127fc671ee375c7f7bdf4e9eca757f6`; started HEAD `67d1dc6cf127fc671ee375c7f7bdf4e9eca757f6`; workspace shared; implementation owner executed and owned the test result; fresh protected verification owns the paired-shadow interpretation. Default route is `full-no-cache-v2`; fallback and escalation remain `full-no-cache-v2` and fresh independent verification. No elapsed time, price, or token reading selected a tier.
- **Cost vector:** tokens `unavailable`; money `unavailable`; wall clock: the one pre-report full control completed in 16.492 s and the staged executable integration block in 1,061.887 s; coordination: one test-file commit, one full staged integration run, zero D2 candidate arms, zero retries, and no unrecorded read/action.
- **Baseline tests:** source expected-effect reading: 1/1 passed at guide emission; the one full B0 control passed before this report was staged.
- **Final tests:** focused reader/default and same-seed contract 3/3 (+1 new); `tests.test_finding_guard` 257/257; full staged integration: Python 1,522/1,522 and Node 22 block green.
- **Branch coverage (changed files):** N/A — this implementation changes a test contract; the full integration run retained `references/finding_guard.py` 92%, `tools/*` 88%, `references/scratch_workspace.py` 83%, and `references/review-cycle-phase-contract.py` 86%.
- **Mutation score (changed files):** N/A — no repository mutation-score gate is configured; the new contract reversibly changes route, staged seed, parity, and count relationships.
- **Managed-probe capacity evidence:** not applicable — no managed mutable workspace was used.
- **Managed-probe owner closeout:** not applicable — no managed mutation owner was launched.
- **Source-integrity evidence:** 3 total worktrees (2 beyond the primary checkout): `git worktree list --porcelain | rg '^worktree ' | wc -l`; 0 saved implementation tags: `git tag -l 'impl-save/*' | wc -l`; 0 workflow branches: `git branch --list 'worktree-wf_*' | wc -l`. Before the report, `git ls-tree -rl HEAD` totalled 19,621,980 tracked B; the staged index totals 19,635,093 B; `git ls-files --others --exclude-standard -z` totals 0 untracked B. Local Git config was 12 rows/SHA-256 `27d3e06bc3a3e94fd0973382fc8ffc79474325c8d94206cf7b64fe54f23be4f0`; shared config 6 rows/SHA-256 `61466bfb34c8cd8139aa4c73fe9742400c4dd198bbd305499b1ecb161213b62a`; refs were 65/SHA-256 `8779beed3da313ee937be879b96484c8dd776ea5dfe7bdefe8ad7d694fc9b92e`; `.git` had 3,253 loose objects and 7 packs before its report gate. `git status --porcelain=v1 -uall` was empty before staging this report; no unrelated residue is admitted.
- **Final post-join global audit:** `python3 references/finding_guard.py check --root . --base HEAD` was green at `d8fe5349a7b4f307d051e09dbb1212945fe1a1e5`; the report itself must pass its exact staged role gate before commit.
- **Total cards:** 1 | ✅ 1 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none.

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260822-0954-memoization-expected-effect-impl-guide-20260822-1249.md#IMPL-01` | implemented | `d8fe5349a7b4f307d051e09dbb1212945fe1a1e5`; actual `finding_guard.main()` test covers omitted default, explicit candidate, the same staged defect, output parity, parser-call ordering, and route restoration. |

## B0 prospective control declaration

This is a prospective declaration, not a candidate result. `R1` means the first immutable commit
containing this exact report path and bytes. The verifier may run the paired shadow only when its
detached checkout is exactly `R1`, its report path is present there, and its index contains exactly
the one temporary seed below. Historical B1/B2 observations do not supply this receipt. The
operator's current request authorizes one replacement observation of unchanged `D2-MEMO-v2`; it
does not authorize admission, a default change, a role-aware-gate retry, or a performance claim.

**Fixed subject.** The source is
`docs/audits/operator-findings-20260822-0954-memoization-expected-effect.md#OP-01`; the selected
assertion is `tests.test_finding_guard.MarkdownReaderCandidateDefaultTests.test_full_no_cache_is_the_actual_default_and_candidate_is_explicit`; the global open set at package activation was 93 of 721;
the source tree is the clean `R1` tree. The report-stage pre-control was exactly the unflagged
`python3 references/finding_guard.py check --root . --base HEAD` on clean
`d8fe5349a7b4f307d051e09dbb1212945fe1a1e5`, exit 0 in 16.492 s. It is implementation evidence
only, not one arm of the same-commit pair.

**Fixed same-defect seed.** In a detached clean `R1` worktree, stage only
`docs/impl-guides/d2-memo-op01-shadow.md` with these 356 UTF-8 bytes, SHA-256
`9faf69d9211525f488a0d8757e1a2538498ef64196fd7279355877bfc2089f7d`:

```markdown
# D2 memoized-reader shadow

### IMPL-01: Intentional Handoff scope mismatch
**Source:** `docs/audits/operator-findings-20260822-0954-memoization-expected-effect.md#OP-01`

## Handoff
- Source: `docs/audits/operator-findings-20260822-0954-memoization-expected-effect.md`
- Scope: none
- State: planned
- Evidence: temporary same-defect seed
- Next: `none`
```

The predeclared index state is a clean `R1` index plus exactly that staged addition; the verifier
records its resulting `git write-tree` SHA. Both fresh Python children load `R1`'s
`references/finding_guard.py`, wrap canonical CommonMark `core.process`, invoke its real `main()`
once, and use the same `check --root <detached-worktree> --base HEAD` arguments. The control omits
`--reader-route`; the candidate adds only `--reader-route candidate-memoized-v2`. The expected
lossless defect is `Handoff Scope exact refs differ`.

**Fixed launcher.** The fresh verifier runs this exact one-shot launcher from a clean primary
checkout at `R1`; it emits facts only. It defines normalization as replacing the detached absolute
path with `<WORKTREE>` and CRLF with LF before hashing diagnostics. It creates no repository artifact
and removes only its exact temporary worktree and seed after recording restoration.

```bash
REPO=/Users/botmateusz/workspaces/claude/claude-skills
REPORT=docs/impl-guides/operator-findings-20260822-0954-memoization-expected-effect-impl-guide-20260822-1249-impl-report-20260822-1401.md
R1="$(git -C "$REPO" rev-parse --verify HEAD^{commit})"
python3 - "$REPO" "$R1" "$REPORT" <<'PY'
from __future__ import annotations

import hashlib
import importlib.util
import io
import json
import os
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path, PurePosixPath
import subprocess
import sys
import tempfile
import time
from unittest.mock import patch

repo = Path(sys.argv[1]).resolve()
r1 = sys.argv[2]
report = PurePosixPath(sys.argv[3])
seed_rel = "docs/impl-guides/d2-memo-op01-shadow.md"
seed = b"""# D2 memoized-reader shadow

### IMPL-01: Intentional Handoff scope mismatch
**Source:** `docs/audits/operator-findings-20260822-0954-memoization-expected-effect.md#OP-01`

## Handoff
- Source: `docs/audits/operator-findings-20260822-0954-memoization-expected-effect.md`
- Scope: none
- State: planned
- Evidence: temporary same-defect seed
- Next: `none`
"""
expected = "Handoff Scope exact refs differ"
env = {**os.environ, "GIT_NO_LAZY_FETCH": "1", "PYTHONDONTWRITEBYTECODE": "1"}

def git(cwd: Path, *args: str, check: bool = True) -> str:
    run = subprocess.run(["git", "-C", str(cwd), *args], text=True, capture_output=True, env=env)
    if check and run.returncode:
        raise RuntimeError(f"git {' '.join(args)}: {run.stderr}")
    return run.stdout

if not repo.is_dir() or report.is_absolute() or ".." in report.parts:
    raise SystemExit("invalid repository or report path")
if git(repo, "rev-parse", "HEAD").strip() != r1:
    raise SystemExit("primary HEAD differs from R1")
if git(repo, "status", "--porcelain=v1", "-z", "--untracked-files=all"):
    raise SystemExit("primary checkout is dirty")
if f"A\t{report.as_posix()}" not in git(repo, "diff-tree", "--no-commit-id", "--name-status", "-r", r1):
    raise SystemExit("R1 does not add the declared implementation report")
git(repo, "cat-file", "-e", f"{r1}:{report.as_posix()}")

child = r'''
import hashlib, importlib.util, io, json, sys, time
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch
root, requested = Path(sys.argv[1]).resolve(), sys.argv[2]
path = root / "references" / "finding_guard.py"
spec = importlib.util.spec_from_file_location("op01_d2_guard", path)
if spec is None or spec.loader is None: raise RuntimeError("guard import refused")
guard = importlib.util.module_from_spec(spec); sys.modules[spec.name] = guard; spec.loader.exec_module(guard)
argv = [str(path), "check", "--root", str(root), "--base", "HEAD"]
if requested != "full-no-cache-v2": argv += ["--reader-route", requested]
out, err = io.StringIO(), io.StringIO(); cache_before = len(guard._MARKDOWN_CONTENT_CACHE); started = time.monotonic_ns()
with patch.object(guard._CANONICAL_BLOCK_ONLY.core, "process", wraps=guard._CANONICAL_BLOCK_ONLY.core.process) as parse, patch.object(sys, "argv", argv), redirect_stdout(out), redirect_stderr(err): code = guard.main()
def normalized(value): return value.replace(str(root), "<WORKTREE>").replace("\r\n", "\n")
raw_out, raw_err = out.getvalue(), err.getvalue()
digest = lambda value: hashlib.sha256(value.encode("utf-8")).hexdigest()
print(json.dumps({"requested": requested, "selected": guard._MARKDOWN_READER_ROUTE.value, "argv": [item.replace(str(root), "<WORKTREE>") for item in argv], "exit": code, "stdout": raw_out, "stderr": raw_err, "stdout_sha256": digest(raw_out), "stderr_sha256": digest(raw_err), "normalized_stdout_sha256": digest(normalized(raw_out)), "normalized_stderr_sha256": digest(normalized(raw_err)), "parse_calls": parse.call_count, "cache_before": cache_before, "cache_after": len(guard._MARKDOWN_CONTENT_CACHE), "elapsed_ns": time.monotonic_ns() - started}, sort_keys=True))
'''

temp = Path(tempfile.mkdtemp(prefix="op01-d2-memo-")); worktree = temp / "worktree"; staged = worktree / seed_rel
record = {"R1": r1, "report": report.as_posix(), "seed_sha256": hashlib.sha256(seed).hexdigest(), "seed_bytes": len(seed), "retries": 0}
try:
    git(repo, "worktree", "add", "--detach", str(worktree), r1)
    if git(worktree, "status", "--porcelain=v1", "-z", "--untracked-files=all"):
        raise RuntimeError("detached worktree is dirty")
    staged.parent.mkdir(parents=True, exist_ok=True); staged.write_bytes(seed); git(worktree, "add", "--", seed_rel)
    if [p for p in git(worktree, "diff", "--cached", "--name-only", "-z").split("\0") if p] != [seed_rel]:
        raise RuntimeError("seed is not the only staged path")
    record["index_tree"] = git(worktree, "write-tree").strip()
    record["guard_sha256"] = hashlib.sha256((worktree / "references/finding_guard.py").read_bytes()).hexdigest()
    arms = {}
    for route in ("full-no-cache-v2", "candidate-memoized-v2"):
        run = subprocess.run([sys.executable, "-c", child, str(worktree), route], text=True, capture_output=True, env=env)
        if run.returncode or run.stderr: raise RuntimeError(f"{route} launcher failed: {run.stderr}")
        arms[route] = json.loads(run.stdout)
    full, candidate = arms["full-no-cache-v2"], arms["candidate-memoized-v2"]
    tolerance = max(1_000_000_000, full["elapsed_ns"] // 4)
    record["arms"] = arms
    record["facts"] = {"same_exit": full["exit"] == candidate["exit"], "same_normalized_stdout": full["normalized_stdout_sha256"] == candidate["normalized_stdout_sha256"], "same_normalized_stderr": full["normalized_stderr_sha256"] == candidate["normalized_stderr_sha256"], "same_expected_defect": expected in full["stderr"] and expected in candidate["stderr"], "candidate_calls_lower": candidate["parse_calls"] < full["parse_calls"], "parse_call_delta": full["parse_calls"] - candidate["parse_calls"], "wall_delta_ns": candidate["elapsed_ns"] - full["elapsed_ns"], "wall_tolerance_ns": tolerance, "within_wall_tolerance": candidate["elapsed_ns"] - full["elapsed_ns"] <= tolerance, "fresh_children": 2, "main_invocations_per_arm": 1}
finally:
    if worktree.exists():
        git(worktree, "reset", "--", seed_rel, check=False)
        if staged.exists(): staged.unlink()
        if git(worktree, "status", "--porcelain=v1", "-z", "--untracked-files=all"):
            raise RuntimeError("temporary worktree did not restore cleanly")
        git(repo, "worktree", "remove", "--force", str(worktree))
    temp.rmdir()
print(json.dumps(record, indent=2, sort_keys=True))
PY
```

| Dimension | Predeclared rule |
|---|---|
| Primary: parser calls | Candidate must make strictly fewer canonical `core.process` calls; noise is 0 calls. |
| Correctness | Both arms must have the same exit and normalized stdout/stderr digests and contain the fixed scope-mismatch defect. |
| Tokens and money | `unavailable` unless the runtime reports literal values; neither field may be estimated, mask another dimension, or select a route. |
| Wall clock | Record monotonic child timings only. Candidate may be at most `max(1.0 s, 25% of control)` slower; wall clock never selects a tier or claims a faster gate. |
| Coordination | Exactly one fresh Python process and one `main()` invocation per arm; zero retries, hidden reads, or unrecorded actions. |

Any missing arm, parity mismatch, seed/index mismatch, cache carried between children, retry, or
material wall regression retains `full-no-cache-v2`. A favorable observation also retains both
`full-no-cache-v2` and `full-staged-v2`, because OP-01 does not authorize cutover. The raw paired
facts and that retention result belong only in the fresh verification report.

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| `edge 1` | `docs/impl-guides/operator-findings-20260822-0954-memoization-expected-effect-impl-guide-20260822-1249.md#IMPL-01` | `tests.test_finding_guard.MarkdownReadMemoizationTests.test_parse_artifact_treats_lf_to_crlf_as_changed_bytes` | byte-normalized cache key → raw-byte-distinct key | match — LF/CRLF change required a second canonical parse; restore retained the two-key result. |
| `edge 2` | `docs/impl-guides/operator-findings-20260822-0954-memoization-expected-effect-impl-guide-20260822-1249.md#IMPL-01` | `tests.test_finding_guard.MarkdownReadMemoizationTests.test_content_cache_bypasses_lookup_and_fill_for_parser_differentials` | patched parser reuses canonical cache → patched parser bypasses it | match — parser differential remained observable and restoration preserved corpus equivalence. |
| `edge 3` | `docs/impl-guides/operator-findings-20260822-0954-memoization-expected-effect-impl-guide-20260822-1249.md#IMPL-01` | `tests.test_finding_guard.MarkdownReadMemoizationTests.test_a_fresh_guard_module_starts_with_no_markdown_content_cache` | retained process cache → fresh module has empty cache | match — fresh process started empty; restoration left no persistent cache. |
| `unit` | `docs/impl-guides/operator-findings-20260822-0954-memoization-expected-effect-impl-guide-20260822-1249.md#IMPL-01` | `tests.test_finding_guard.MarkdownReaderCandidateDefaultTests.test_full_no_cache_is_the_actual_default_and_candidate_is_explicit` | implicit cached default → unflagged full/no-cache and explicit candidate | match — default made two parses and explicit candidate one; defaults remained unchanged. |
| `integration` | `docs/impl-guides/operator-findings-20260822-0954-memoization-expected-effect-impl-guide-20260822-1249.md#IMPL-01` | `tests.test_finding_guard.MemoizedReaderD2ShadowContractTests.test_same_staged_defect_exercises_default_and_explicit_candidate_once` | direct helper-only count → real staged `main()` path with matched failure | match — both arms returned the same lossless defect; full made 3 calls and explicit candidate 2 in the isolated fixture. |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

## Architectural changes

Added a test-only reproducibility contract around the real guard CLI selection path. It adds no
reader cache service, route default, dispatcher behavior, lifecycle state, or persistent evidence
store. The candidate stays an explicit arm; the defaults stay full/no-cache and full-staged.

## Warnings

Fewer parser calls are not the same claim as a faster review cycle. This package does not measure
or compare a reduced number of executed lifecycle gates, and it does not run the role-aware
candidate again.

## CLAUDE.md Changes Made

None.

## Deviations from plan

None. The candidate execution shown by the isolated test is a test fixture, not the D2 observation:
it does not use `R1`, the fixed production seed, or a verification owner. The only admissible pair
remains pending for the fresh verifier after this report is committed.

## Failed / skipped cards

None. `implemented` means the test-only mechanism and prospective declaration are present; it does
not mean verified, achieved, admitted, cut over, or faster.

## Follow-up

- Commit this report only after the exact staged report gate is green.
- Then a fresh protected verifier runs the one paired `D2-MEMO-v2` observation on `R1`, records
  facts and default retention, and independently checks this card.
- **Verify next:** `/impl-verify docs/impl-guides/operator-findings-20260822-0954-memoization-expected-effect-impl-guide-20260822-1249.md docs/impl-guides/operator-findings-20260822-0954-memoization-expected-effect-impl-guide-20260822-1249-impl-report-20260822-1401.md`

## Handoff

- Source: `docs/impl-guides/operator-findings-20260822-0954-memoization-expected-effect-impl-guide-20260822-1249.md`
- Scope: `docs/impl-guides/operator-findings-20260822-0954-memoization-expected-effect-impl-guide-20260822-1249.md#IMPL-01`
- State: implemented
- Evidence: `d8fe5349a7b4f307d051e09dbb1212945fe1a1e5`; reader/default and same-seed contract green; B0 declaration precedes the only D2 candidate observation.
- Next: `/impl-verify docs/impl-guides/operator-findings-20260822-0954-memoization-expected-effect-impl-guide-20260822-1249.md docs/impl-guides/operator-findings-20260822-0954-memoization-expected-effect-impl-guide-20260822-1249-impl-report-20260822-1401.md`
