# Attributed refusals; a replan's first-pass head, checked and correctable

Branch `codex/toolkit-writer-result-repair-20260929`, from `d6425093`; message
`dual-followup-20260930-toolkit`. It repairs two findings of the independent review of `d6425093`
and Asystent `d7e4f47`
(`~/Documents/Codex/2026-09-29/sprawdz-fixy-skjilli-w-ogole-widze/review-d6425093-asystent-d7e4f47-20260930.md`).
The evidence is quoted rather than copied, from `~/.local/share/plumbrule/delivery-evidence/`:
- `toolkit-d6425093-review/t01-remaining-limits-cli-repro.json`
- `asystent-audit-defects-followup-20260930/public-preflight-resume.json`
- `asystent-audit-defects-followup-20260930/existing-supersession-control.json`
- `asystent-audit-defects-followup-20260930/closure-eligibility-and-metadata-control.json`

## T-01: a refusal counts only as the runtime or runner reports it

**Measured failure.** Both public runs are the review's exact argv, each followed by
`print('CHECK DID RUN')` in the same family.

| Program | `d6425093` | This change |
|---|---|---|
| A kernel EPERM caught and printed with `traceback.print_exc()`, then `sys.exit("actual product regression: wrong output")` | 75, family cut | 1, `ran`; next check 0 |
| A Node `Error` for a wrong result carrying a caught `kill EPERM` as its `cause` | 75, family cut | 1, `ran`; next check 0 |

`d6425093` read every refusal-shaped record. It had no record of the program's own failure in
either case, so the lone refusal decided. The Node reader also returned a `[cause]` before asking
whether the outer error was the runtime's.

**Rule.** Pending stays for refusals a runtime or runner reports as the failure. A refusal counts
only in one of these positions:
- inside a runner's own framing: a unittest `ERROR:`/`FAIL:` block (its header after the `=` rule,
  at most one docstring line, then its `-` rule), a section under pytest's `FAILURES` or `ERRORS`
  banner up to the next `=` separator, a pytest `E` line, a `node --test` entry or TAP point;
- in the report that ends the output of a process that exited with status 1: what it printed as it
  died. For CPython that means tracebacks, chain sentences and group prints up to the end. For Node
  it means nothing after `Node.js v…`. Some reports are not the process's death, with every link
  of their chain and every line of their group:
  - one CPython prints after `Exception ignored…` or `Exception in thread …`;
  - one whose first frame is `weakref.py`'s `_exitfunc`: a finalizer run at exit;
  - one asyncio's exception handler logs, after its context line (`future: <Task …>`,
    `handle: <Handle …>`).

  Nor is anything printed after a signal or another exit status. A group print opens at its own
  header, even straight after another group's.

A refusal the program printed and then failed past is not a record. It no longer excuses the exit.
Any other failure record still decides as before. An error's `[cause]` is never read: whoever
raised the wrapper, its own failure is what the output records.

**Retention.** Corpus 7 ran every probe through three CLIs: `d6425093`, this change before the
fourth review, and this change as committed:
- corpus A, 79 real runs;
- the three review rounds' own probes: 58, 38 and 26;
- the 13 public controls of the review.

All 214 rows read the same on the last two. Against `d6425093` five rows differ, all by design:
the two reproductions, `node-error-cause` and two round-1 `[cause]` wrappers now fail. Every real
refusal still pends: plain, unittest, pytest (long, native), groups, asyncio, `node --test` spec and
TAP on Node 22 and 26, uncaught, workers and ESM.

Ten further real runs cover the fourth review's cases, and the re-review's three (below):

| Run | `d6425093` | Before review 4 | This change |
|---|---|---|---|
| unittest refusal, test with a docstring | 75 | 1 | 75 |
| pytest `--tb=native` refusal, a title wider than the line | 75 | 1 | 75 |
| pytest default, the same test | 75 | 75 | 75 |
| unittest docstring test: handled refusal, then an assertion | 1 | 1 | 1 |
| `atexit` refusal CPython ignored after `sys.exit("…")` | 75 | 75 | 1 |
| a thread died of a refusal, then `sys.exit(1)` | 75 | 75 | 1 |
| `print_exc()` of a refusal, then `os._exit(2)` | 75 | 75 | 2 |
| `print_exc()` of a refusal, then SIGKILL | 75 | 75 | 247 (-9) |
| `os.kill(1, 0)` uncaught | 75 | 75 | 75 |
| a thread's refusal, then the main thread's uncaught one | 75 | 75 | 75 |
| a `weakref.finalize` refusal at exit, after `sys.exit("…")` | 75 | 75 | 1 |
| asyncio's "Task exception was never retrieved" at shutdown, after `sys.exit("…")` | 75 | 75 | 1 |
| a thread's refused `TaskGroup`, then the main thread's, no blank line between | 75 | 75 | 75 |

**Tests.** `tests.test_writer_checks` has 27 tests. The table has rows on both sides of every
condition, and one test reads the same closing report under exit statuses 1, 2, 75, -9 and a framed
one under 2 and -15. The real-process test runs seven programs: the two reproductions, the ignored
`atexit` refusal, the dying thread, the SIGKILL, the `weakref.finalize` refusal and the task never
retrieved. At `d6425093` 37 cases fail or error, and the retention rows pass. 39 single mutations
of this change's conditions and 40 earlier ones are all killed; two earlier patterns were
re-targeted at their moved lines.

## F-01: the head a report names is its own guide's, checked before it costs a verifier

**Measured failure.** Asystent `c601786` published
`…-iv-impl-guide-20260930-0533-impl-report-20260930-0608.md`, the first report of a target-IV
replan guide.
- It named the replan source verification `0521` as its Source second member and as its `Previous
  verification-chain head`.
- `preflight` and publication passed it (`mechanically_valid: true`).
- The paid verifier ran and wrote `0733`, previous head `none`.
- `resume` then refused: `implementation guide or feedback differs from verification`.

The same-attempt supersession could not carry a correction, because it required an identical
Source tuple, and `_guide_links` read `0608` straight from `0733`.

Two roles shared one word:
- **Chain head.** The contract resets it to `none` on a replan (`_reset_for_replanned_guide`).
- **Execution feedback.** `inner_redispatch` and `round_evidence declare` require it to be the
  replan source on that first pass.

**Prevention.**
- **`report_preflight.chain_head_errors`.** It binds Source[1] to the guide's own chain, read from
  what is committed at HEAD. A staged file is not history, and an unborn branch has none.
  - It reads the chain as `progress` does. A verification is a report whose content (`## Card
    verification`) or name makes it one, and it belongs to the first guide it links. Its previous
    head is `_previous_head`: the field, else a three-member Source, bold or Handoff. Its attempt
    is `_named_attempts`. So a pre-admission-blocked head, which carries its lineage only in the
    Handoff, is the head its same-guide repair names (`start-impl`,
    `recover_pre_admission_block`). A legacy two-member Source beside the field counts too.
  - More than one chain tip refuses, even where a verification names the report.
  - The first verification that names the report, or a report it provably replaces, fixes the head.
    A re-measurement names the report again after it and changes nothing.
  - Before any verification names it, the chain's tip fixes the head: `none` while the guide has
    none, which covers a replan's first pass. The tip counts only while the attempt is newer than
    it. An attempt no verification names, at or before the tip's stamp, is one the chain moved past,
    and it refuses by name.
  - A `## Superseded report` claim counts only once proven (`attempt_lineage`), and each step back
    is checked. The replaced report must be committed, earlier and the same attempt
    (`_same_attempt`). No other report may already replace it, whether committed, written or
    staged. A head correction must correct to the head this rule reads for the original, and
    progress applies the same condition.
  - When a committed report already supersedes the one checked, the refusal names it: "verify that
    one".
- **Where the check runs.** `draft_errors` runs it whenever a root is given: `preflight`,
  publication through `report`/`render_draft`, and `--before-verifier`. It also runs in
  `verifier_readiness_errors`, which `codex_thread` repeats before a thread. It runs in
  `context_packet.protected-payload` too, for every `/impl-verify <guide> <report>` payload. Every
  protected verifier route builds that payload, the Claude `Workflow.agent` route included, whose
  inventory need not carry `execution_context`. So `0608` is refused before it is written, and
  before a verifier would start.
- **`inner_redispatch.admit`.** It now feeds a replan guide's later passes by its own verification
  head. Before this change it refused that head, so only the replan source could feed any pass.
  `initial` and foreign feedback still refuse.
- **Documentation.** `references/report-draft-preflight.md` (`## Previous head and execution
  feedback`) and `references/execution-cost-controls.md` name the two roles. `start-impl/SKILL.md`
  is unchanged byte for byte: its rule "the first pass records `none`" and its repair rule (the
  admitted head, a blocked one included) already hold, and it has 12 B of payload headroom.

**Recovery, the existing path extended.**
- **The successor.** A same-attempt successor may now correct only the previous head. It must be
  the same bytes apart from the Source second member, the Summary field and one added
  `## Superseded report` section (`head_correction`).
- **`_guide_links`.** It reads the attempt through that committed successor when the named report's
  Source disagrees with the verification. It refuses when there is no successor, more than one, a
  cycle, an earlier stamp, any other changed byte, or another wrong head.
- **Progress.** It accepts the correction and counts the verification that names the original as
  completing its successor. It refuses two successors of one report, and a "correction" to any head
  but the one the chain rule reads, so it never reads an attempt resume does not.
- **`round_close.py correct-head`.** It writes the successor for a committed report. It never
  stages or commits it. It refuses in three cases:
  - a report that already has a successor, committed, written or staged, so a repeated recovery
    cannot create the second successor that would block resume for good;
  - a forked chain;
  - an attempt the chain moved past, whose head would otherwise be a verification written after it.
- **What does not change.** The attempt identity, guide, cards, result commit, round, cost and
  outcomes stay as they were; no card is verified and no round is added. The phase contract and
  `finding_guard` are unchanged.

**Committed history, read by the check.** Every committed implementation report went through
`chain_head_errors` in two versions: before the fourth review and in this change.

| Repository | Reports | Before review 4 | This change |
|---|---|---|---|
| this toolkit at `d6425093` | 162 | 12 refused | 3 refused |
| Asystent proof copy at `6198cbd` | 32 | 2 refused | 2 refused |

Ten reports are admitted only now. For nine of them the first verification was
pre-admission-blocked, so their lineage sat only in its Handoff. The tenth, `round-28 … 2211`, was
re-measured by a second verification. The five refused are right to be:
- toolkit `merged-review-v5 … 0424`, superseded in prose by `0445`, which `0527` verified: the
  chain moved past it;
- toolkit `learning-ingest … iv-guide … 1016`, which named its replan source, the F-01 class
  itself; `1952` replaced it and the chain moved past it;
- toolkit `code-review-report-v12 … 0720`, a first-pass report written a month after the fact.
  Its guide's head `1147`, which predates it, now counts as a verification, because its field is
  read as progress reads it;
- Asystent `i1-alpha-recovery … 0152`, which the chain moved past; the committed successor `0215`
  replaced it;
- Asystent `0608`, the incident, which names the replan source; the refusal names `0945`.

A verifier started on any of the five would record a head the report does not name. One
`git cat-file --batch` per call reads the committed Markdown; the 162-report sweep takes 73 s,
about 0.45 s a report.

**Asystent, on an isolated copy.** The live repository is at `89c8b87`: after `d7e4f47` it changed
only its context and handover documents, and it still holds the uncorrected `0608`. A
`--no-checkout --shared` clone of it at `89c8b87` was read with this change's toolkit. The real
repository was not written.

| Command | `d6425093` | This change |
|---|---|---|
| `preflight` of `0608` | exit 0, valid | exit 1: "its guide's own chain had no verification before this attempt: record `none`" |
| `resume --guide 0533 --verification 0733` | exit 1 | exit 1, the same refusal: `implementation guide or feedback differs from verification` |
| `correct-head --report …0608.md --output …-0945.md` | — | writes the successor. The diff against `0608` is lines 3 and 17 → `none`, plus the section; the same bytes as an earlier copy at `d7e4f47` produced |
| `correct-head` again, the first successor still untracked | — | exit 1: "`…-0945.md` already supersedes `…-0608.md`"; nothing written |
| `preflight` of the successor | — | exit 0 |
| after a local commit of the successor: `finding_guard check --base HEAD~1` | — | ok, 15 open |
| `resume` | exit 1 | exit 0: `verify dirty`, IMPL-142 dirty, 2/2, `exhausted`, `next_attempt: null`, `launch_admitted: false`. Equal field by field to the review's in-memory projection |
| `repair-preflight --cards IMPL-142` | exit 1 | exit 1, `launch_admitted: false`, `reason: BOUND` |
| `progress` | exit 1 (supersession) | exit 0, no round running |
| `terminal_owner._subject` (what the terminal attests, no launch) | — | blocked, round bound, 2/2, IMPL-142 dirty, nothing verified, the successor in the report inventory |
| `preflight` of `0608` | exit 0 | exit 1, the same refusal plus "committed `…-0945.md` supersedes this report: verify that one" |
| `correct-head` again | — | exit 1, the same refusal; nothing written |
| `protected-payload` for `/impl-verify 0533 0608`, then `0945` | both built | `PROTECTED_CHAIN_HEAD_INVALID` (blocking), then built |

The local proof commit skips Asystent's own hook; the operator's commit goes through its gate.

**Closing IV-01 later.** This change does not do it. IMPL-142 stays `blocked`. The legal route is
a `landed` decision the operator confirms (`review-lifecycle.md`, abandoned-planning rule). It
names delivery commit `c4c7f74`, IV-01's own Read how, and its reading `True True`. It goes in a
new `operator-decisions-…md`, and a new ledger observation records IV-01 leaving. The correction
alone neither closes IV-01 nor unblocks the card.

**Tests.**
- **`ChainHeadCorrectionTests` (26).**
  - Refused: the malformed first pass.
  - Accepted, with the execution feedback kept: the correct first pass and ordinary retries.
  - Refused before a verifier starts: verifier readiness and the protected payload.
  - Resume keeps the two roles apart, and resume and progress read the corrected history as the
    never-wrong one.
  - Read as the chain:
    - a blocked head from its Handoff;
    - a legacy two-member Source beside its field;
    - a re-measured report;
    - a staged verification, ignored;
    - an unborn repository;
    - a head compared by identity under `docs/plumbrule/`;
    - a revision of a correction.
  - Refused:
    - another byte changed, or more in the supersession section;
    - two successors, including a second while the first is only written or staged;
    - another head, or a correction that makes a right head wrong (in progress too);
    - uncommitted, or an earlier stamp;
    - an unproven supersession claim: another attempt, a later report, a missing one;
    - a forked chain, or an attempt the chain moved past;
    - `correct-head`'s own refusals.
- **Also:** publication refused before any write (`RoundCloseReportCommandTests`), a replan's later
  pass by its own head (`test_inner_redispatch`), and the public terminal over the corrected chain
  (`TerminalOwnerHeadCorrectionTests`).
- **At `d6425093`:** 30 of the new cases fail or error. The retention pins pass.
- **Mutations:** 38 single mutations of the new conditions, all killed.

## Evidence

- **Reviews.** The fourth review's 17 verified findings and a fifth adversarial re-review's 8 were
  repaired, except exception notes, which stay a Limit. Every fix has a test that fails without it.
- **Static checks.** ruff format, ruff check, mypy and the skill payload budget exit 0.
- **Gate.** This commit was written by `tools/lifecycle_gate_dispatch.py --execute
  --then-commit`, which commits only after the staged plan's gates exit 0 under the host gate lock.

## Limits

- **T-01.** Every one of these fails the check with its own status, family open. None pends.
  - A plain script prints to standard output and then dies of a real refusal. Python flushes
    standard output after the traceback, so the refusal no longer ends the output. The writer
    records it with `refused`.
  - Anything printed after an uncaught refusal ends the output instead of it: a shutdown
    diagnostic, a logging handler, `Exception ignored…` at exit.
  - A task runner prints its own exit notice after the refusal (`make: *** … Error 1`,
    `npm ERR!`).
  - A process exits with a status other than 1, or a signal kills it. Only a runner-framed refusal
    pends then.
  - A runtime error carries a refusal as its `[cause]`.
  - A refusal carries an exception note (`add_note`, or the notes CPython 3.14's `pickle` and
    `json` attach). A note cannot be told from output printed past a handled refusal: the first
    reproduction is the same shape. `d6425093` pended it.

  Masking stays possible where an exit-time report carries no mark the reader knows: a custom
  `sys.excepthook`, asyncio in debug mode (its source traceback sits between the context line and
  the report), or a library's own finalization print. A child process's refusal that ends a
  status-1 output still pends: the reader cannot tell whose process printed it. The earlier Limits
  of the `d6425093` record stand, except its Node `[cause]` clause, which this change reverses.
- **F-01.**
  - The check reads verifications committed at HEAD. A guide with two chain tips refuses until the
    fork is resolved, whichever report is checked.
  - A superseded report is checked as itself. A report replaced only in prose has no successor the
    check can name; a declared one is named in the refusal.
  - The successor keeps the original's Handoff `Next` byte for byte, because `head_correction`
    admits no other change. A later verification is given the successor, which the original's
    refusal names.
  - The terminal inventory lists the successor, not the superseded report. The verification that
    names the original stays listed, and the successor names it.
  - A protected launch whose instruction is not `/impl-verify <guide> <report>` builds its payload
    without this check. `--before-verifier` still runs it.
  - Switching a running cycle to this toolkit is the operator's pin decision; nothing here makes
    it.
