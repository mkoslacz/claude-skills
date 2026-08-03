# Operator decisions — five v10 lows closed by explicit rejection

*claude-skills v5.6.0*

The 1430 guide's Triage decisions table
(`docs/impl-guides/code-review-report-v10-impl-guide-20260803-1430.md`) rejected `CR-27`, `CR-30`,
`CR-35`, `CR-41`, and `CR-43` with written reasons that created no state — the measured gap
`docs/audits/operator-findings-20260803-1454.md#OP-01` named, and `IMPL-33` gave it a mechanism to
close through. This report is that mechanism's first use: the operator confirmed exactly these
five, in this conversation, and no others.

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when |
|---|---|---|---|---|
| `docs/audits/code-review-report-v10.md#CR-27` | rejected | Mateusz Koślacz, 2026-08-03 | Three first-party GitHub actions and a workflow token scoped `contents: read`; manual SHA bumps or a Dependabot config are a standing cost for zero risk reduction. | A third-party action enters the workflow, or the token gains a write scope. |
| `docs/audits/code-review-report-v10.md#CR-30` | rejected | Mateusz Koślacz, 2026-08-03 | 5.8 s on a crafted 885 KB row against 0.08 s on the real 4.3 MB corpus; the input is this repository's own commits, not attacker-supplied data. | The guard starts parsing a corpus supplied by an untrusted party. |
| `docs/audits/code-review-report-v10.md#CR-35` | rejected | Mateusz Koślacz, 2026-08-03 | The race needs two concurrent installs, and this is a script run by hand after a clone or a move; the window is one syscall pair on a local filesystem. | `install.sh` enters an automated provisioning path. |
| `docs/audits/code-review-report-v10.md#CR-41` | rejected | Mateusz Koślacz, 2026-08-03 | Two occurrences, not three — the same Rule of Three IMPL-21 deliberately applied when it left `die`/`note`/`plan`/`temp_near`/`backup_once` standing; using the properties would require constructing an `Analysis` that `analyze()` is still populating. | A third occurrence of this derivation appears. |
| `docs/audits/code-review-report-v10.md#CR-43` | rejected | Mateusz Koślacz, 2026-08-03 | The finding itself calls this "purely a size observation"; archiving pre-5.0 entries turns history into two places to search instead of one. | The file starts to actually cost — it enters a skill's mandatory reading path, or a tool has to parse it. |

## Boundary

Exactly these five close — no more, matching the operator's confirmed list one for one. Every
other open finding, in this report's source file and elsewhere, is untouched.

## Handoff
- Source: `operator request`
- Scope: `docs/audits/code-review-report-v10.md#{CR-27,CR-30,CR-35,CR-41,CR-43}`
- State: `reviewed`
- Evidence: `uncommitted`
- Next: `none`
