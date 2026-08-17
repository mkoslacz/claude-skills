# Operator decisions — neutralisation docstring evidence figure

**Generated:** 2026-08-17 15:21:00
**Source:** operator instruction in session, 2026-08-17 — "Zrob i domknij formalnie iv 03 i 04"
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills`

## Context

`IV-04` was emitted by
`docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247.md`
against `_filter_neutralization_config`'s docstring, which recorded "the ambient checkout wrote 40
bytes" for an 18-byte blob where the source report, the guide card and the result commit message all
recorded **43**. One of the four was wrong, and the docstring is the copy a reader of the mechanism
meets first.

The subject was repaired by the same direct commit that fixed `IV-01` and `IV-02`, before this
finding was decided: the docstring now carries 43 **and names the fixture it was measured on** —
`.gitattributes` declaring `a.txt filter=expando` with `sed s/RAW/SMUDGED-XXXXXXXXXXXXXXXXXXXX/`
against an 18-byte blob. Naming the fixture is what the finding's recommendation asked for in
substance: a derivation must not contradict the evidence it cites, and a byte figure whose fixture is
unstated cannot be re-measured by anyone, which is how the two numbers diverged in the first place.

No card plans `IV-04`, so it cannot reach `verified`, and it would otherwise read
`unplanned … no guide` indefinitely. The independent verification of the repair re-derived the
fixture itself and measured the same 43 bytes ambient, 18 bytes neutralised.

The reading below was run by the author of this report, at this commit, immediately before writing
it — not recalled from an earlier artifact.

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247.md#IV-04` | landed | operator | The docstring justifying why filter neutralisation is trusted contradicted the three other records of the same single measurement. It now carries the measured 43 bytes and names the fixture, so the derivation and the evidence it cites agree and a third party can re-run it. Repaired by direct commit alongside the two guard defects it shipped with, and no card planned it. | a byte figure in this module's docstrings disagrees with the artifact that measured it again, or is stated without its fixture | `5bb0b5da6a426fb9e48620da359555ad751c9a45` | from the repository root: `python3 -c "import re,sys;sys.path.insert(0,'references');import scratch_workspace as s;print(re.findall(r'ambient\s+checkout\s+wrote\s+(\d+)\s+bytes', s._filter_neutralization_config.__doc__))"` | `['43']` — matching the source report, the guide card and the commit message; the value at emission was `['40']` |

## Handoff

- Source: `operator instruction in session, 2026-08-17`
- Scope: `docs/impl-guides/operator-findings-20260817-0929-probe-repo-shapes-and-coverage-impl-guide-20260817-0932-verify-report-20260817-1247.md#IV-04`
- State: `reviewed`
- Evidence: `5bb0b5da6a426fb9e48620da359555ad751c9a45`; reading re-run at this commit by the author, and independently re-derived from the fixture by the repair's verification
- Next: none — this ref is closed by decision
