# Measurement retention and historical EFF replay repair

**Implemented and activated locally.** Source commit `c8170aa05c96e9387d7744798c13985a366f6e6d` passed all twelve published local gate stages and fresh independent validation of the three authorized scopes. Consumer adoption and terminal attestation remain outside this delivery.

## Authorization and boundary

Direct repair authorized by D1-A in the Asystent acceptance conversation
`01a0f7c8-671f-70e2-a0e4-576bf446050f`, carried out in toolkit conversation
`01a0fc98-cfa7-7d80-8466-ca339f816675`. Baseline:
`174b506bfe7df45c4dbf3455d9af2bea0c2c1f24`. The three required repairs are
measurement evidence retention, authentic observation/outcome reconstruction,
and protected BLOCKED attestation for a consumed one-measurement permission.

The historical Asystent outcome commit `c2383d0bb2e4e120bd649eb9ba26c84dad7883de`
was read-only evidence. Its later documentation HEAD
`41dd5b312d53514b1dc07c657fe8ed815134bac5` and consumer pin are outside this repair.
No Asystent sweep, check.sh, product edit, cycle metadata change, deployment,
push, release, tag or version bump is authorized by this task. The lost O6
output/exit cannot be recovered by the repair, and its one-use permission
remains consumed. Test fixture terminal artifacts are not consumer attestations.

## Resulting behavior

- The measurement broker retains bounded stdout/stderr, native argv and genuinely
  observed process status before subsequent cleanup can fail. A missing command
  result stays null; a later termination observed during cleanup is separately
  labeled. Primary interruption/timeout/output-limit and cleanup failures remain
  distinct. PGID/status diagnostics retain the actual available observation.
  Failed closeout or unperformed snapshot integrity still invalidates the reading.
- Public resume accepts ordered committed closing outcomes and exact EFF accounting.
  It reconstructs each old observation from its original committed snapshot/row,
  validates existing digests, deltas and corrections, replays protected outcomes
  through the phase oracle and reconciles the complete current guard set. Costs and
  original roots remain intact; root completion with pending effects reaches
  EFFECT_PLAN, never SUCCESS.
- Public terminal context can bind a consumed one-measurement authorization, actual
  original native question/reply and later user input, consumed measurement and
  admitted outcome. A fresh independent native owner must adjudicate single-use
  scope, consumption and lack of a later extension. Caller stop text cannot prove
  BLOCKED. Full source/writer/owner/head/rung integrity and normal SUCCESS remain.

## Validation

The initial integrated candidate was `1bd87c5ee7eb17a0d4b81443ac1ccc6c31130171`.
A fresh Astra/ultra reader, without implementation history and using an isolated
checkout, reproduced three boundary defects despite passing author controls:
failed group cleanup reached the previous signal handler; a cleanup-time waitid
exit observation was lost; and cumulative EFF accounting disappeared from the
native task after a later root completed. Corrections are committed in
`c8170aa05c96e9387d7744798c13985a366f6e6d` and have direct regressions.

The first full published block ran 4555 tests across 89 modules in 976.3 seconds
(runner total), with three failing modules. Those failures concerned two
unqualified executable recipe paths, new prose-presence assertions and an older
STALL fixture whose rewritten O(0) now fails earlier provenance validation.
The recipe paths now resolve the toolkit, assertions parse actual output fields,
and the old fixture separately proves STALL before expecting the stronger
history refusal. No detector, integrity rule or payload limit was relaxed.
All other eleven stages of that original block passed.

The final published block at the clean corrected commit passed all **12/12 stages**:

| Check | Result |
|---|---|
| Full concurrent suite | 4558 tests, 89 modules, 0 failed; 1069.4 s runner total |
| finding_guard coverage, floor 91% | 93% |
| tools coverage, floor 83% | 87% |
| scratch_workspace coverage, floor 83% | 87% |
| phase-contract coverage, floor 85% | 88% |
| learning_report_guard coverage, floor 95% | 98% |
| Lossless check | PASS; 1224 findings, 1282 cards, 45 open, 1056 artifacts; no lifecycle changes |
| Skill payload | PASS; largest 47,990 B; target 48,000 B and hard cap 50,000 B unchanged |
| Ruff format / lint, mypy, shellcheck | All PASS |

Commands were the published AGENTS.md block, serialized by `tools/host_gate_lock.py`.
`final-full-gate/results.json` retains each exact argv, exit status, wall time and
original log SHA256. All twelve log hashes were rechecked. The measurement context
binds the exact clean commit, changed-file hashes, Python 3.14.5 and dependency versions.
The required clean-environment probe could not import markdown_it, so the inherited
`PYTHONPATH` supplying the installed pinned dependencies was retained, as instructed.
No CI outcome is claimed.

The fresh independent reader issued **PASS for all three code/behavior scopes** after
44 tests in 634.822 s, with no skips, plus two separate real-child/accounting
assertion probes. It independently reproduced the original defects and verified the
corrections; it did not author implementation files. See
[the verbatim independent report](toolkit-measurement-eff-repair-independent-20261002.md).
Its SHA256 is `8bfe6702fbbe71cfac892d9707eb5aa8c9ec2edb805d1b48cbdc4d3a14ffcdff`.
This is direct code validation, not a new lifecycle impl-verify or consumer receipt.

## Local delivery and retained evidence

The primary checkout on `codex/round12-toolkit-repairs` was fast-forwarded from
`174b506bfe7df45c4dbf3455d9af2bea0c2c1f24` to the tested code commit.
`./install.sh` exited 0; all **60/60** Claude/Codex skill links and their shared
references resolve to that primary checkout. The four pre-existing unrelated
untracked files retain their original SHA256s. No version, tag or remote ref changed.
The report-only follow-up commit adds this document and the independent report,
without changing the measured source bytes.

Original logs, reproducers, workstream evidence, activation checks and both
independent verdicts remain at:

`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/toolkit-measurement-eff-repair-20261002`

Evidence filenames in the independent report refer to that directory. Its original
failed-candidate report and raw data remain unchanged. The final gate records are
`final-full-gate/measurement-context.json`, `final-full-gate/results.json`,
`final-full-gate/stage-01.log` through `stage-12.log`, and `coverage.data`.
The earlier block is retained separately under `full-gate/`; neither its failures
nor the independent candidate rejection were overwritten. Activation evidence is
`activation.json` and `install-activation.log`.


## Consumer continuation boundary

The implementation is toolkit capability, not permission to resume Asystent or
repeat its measurement. Prospective adoption must preserve its original O4 and
snapshot bytes, metadata correction provenance, O6 admission, exact emitted EFF
accounting and the real one-use authorization/consumption. No synthetic observation,
empty prospective set, reset attempt count, invented STALL/BOUND or handwritten
terminal substitutes for those originals. The supported operator-gate adapter is
finite; other authorization forms need a supported evidence route and independent
semantic assessment.
