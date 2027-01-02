# Full measurements: one owner, one run per round

Read on demand when a round records, reuses or owns a whole-tree gate run or a whole-set acceptance
sweep. `references/protected-delivery-evidence.md` → `## Full-gate evidence` stays the owner of
full-gate reuse; this file carries the producer and consumer mechanics it points to.

Measured in a consumer's round 18: the implementer ran the target's 78-probe acceptance sweep at
integration (2,032 s) and the verifier ran the identical sweep again (2,014 s), while between the two
commits only the implementation report changed. Every card's Definition of Done said "stays 78 of
78" and no text named who runs it. The same round's ten-minute whole-tree gate was rerun too, because
no report field recorded the run's command, runtime, tool versions or environment.

`wave_driver.py close-round` gives a consumer repository its own gate. Without `--gate-command` it
takes the command the repository declares (`## The gate declaration`) as committed at the round's
oldest base, so no work of the round chooses its own gate, and passes that base to `gate-run` as
`--declared-at`, which applies the declared class. It runs that command only with
`PLUMBRULE_ALLOW_PROJECT_GATE=1` or `REFRESH_ALLOW_PACKAGE_SCRIPTS=1`. `--gate-command '<argv>'`
names the command instead: it is parsed once with shell-word rules and passed as an argv vector to
`round_evidence.py gate-run` with that same `--declared-at`, so a typed argv takes the declared class
and limit only when it equals the argv declared at that base. A final close keeps its ordinary
sequence and runs either command in the final clean clone under the host gate lock. Its
`full-gate-run-v1` record, complete log and environment file are retained and named in the handover; the follow-up `launch-verify` command
carries the environment file and required readings.

## Acceptance sweep

A **whole-set acceptance sweep** is one target command that measures the entire product acceptance
set at once, such as `python3 acceptance/run.py --strict`. It is not a card's own `Read how` or a
per-probe selector such as `--op OP-27`, not the `Final tests:` whole-tree command, and not the
quality-gate block; those keep their owners.

- **The verifier owns it by default.** `/impl-verify` runs the sweep once per round, at the verified
  commit after integration, and records its command, exit status and at-target count under
  `## Holistic audit` → `### Regressions`, apart from test totals and never as a `## Global checks`
  row. Every card bullet naming the sweep is read from that one run, never run per card.
- **The implementer never runs a verifier-owned sweep.** `/start-impl` and its workers run each
  card's targeted reproduction (its own `Read how`, or the sweep's per-probe selector), the tests
  their change reaches, and the round's `Final tests:` run and quality gates once at final
  integration. A Definition of Done bullet naming the whole sweep is recorded as verifier-owned: the
  card's figure is `DoD k/M` with that bullet counted in `M` and never in `k`, the card can still be
  `implemented`, and when the bullet names a probe the report adds `{card} — no probe owed, DoD
  {that bullet's ordinal}: verifier-owned acceptance sweep`.
- **A project requirement moves the sweep; it never adds a run by itself.** Only when the guide's
  `**Acceptance sweep:**` row names `implementer`, the target's own gate runs the sweep before an
  implementation report or commit, or a Definition of Done bullet explicitly requires its run before
  the report does the orchestrator run it. A total such as "stays 78 of 78" is not such a
  requirement; it is verifier-owned. The orchestrator runs it once, at the result commit, never per
  wave or per card and never in a worker, through `gate-run` below with `--gate "acceptance sweep"`.
  A larger block that runs the sweep is recorded once, with `--gate "acceptance sweep"` beside the
  block's own gate names (see **A block that runs the sweep**).
- **The verifier reuses that run only when the evidence is admissible.** Reuse needs
  `gate-reuse --gate "acceptance sweep"` to exit 0 with `--command` naming, as the guide or target
  documents it and never copied from the record, the same argv the record ran. That requires the
  target's committed boundary, an exit-0 record and a matching identity, and it needs a sweep whose
  probes read no live, time- or load-sensitive input. A red `--strict` run is never reused, and
  neither is a probe the target itself marks load-sensitive. Otherwise the verifier's own single run
  is the round's measurement, and the report says which condition failed. A reuse is written under
  `### Regressions` with the command, ``reused from `<R>` `` and the gate-reuse exit status; draft
  preflight checks such claims only in `## Global checks`, so this one is the verifier's attested
  reading.
- **The verifier's independent checks never move.** Its own readings, negative controls,
  falsifiability samples, holistic audit, at-target verdicts and semantic verdict run whoever owns the
  sweep. An author's `PASS` replaces none of them.

A new guide records `**Acceptance sweep:** {exact command} — owner {verifier | implementer — the
target rule requiring it}`, or `none` when the target declares no whole-set command, and its cards
do not repeat the sweep's total. A guide without that row is never edited: the implementation report
states the resolution once in `## Full-gate runs`, as `Acceptance sweep: verifier (guide names no
owner)` or `Acceptance sweep: implementer — {exact target gate or explicit DoD requirement}`, and the
verifier reads it there.

## Fresh measurements from a protected verifier

The owner and reuse rules above decide whether a protected verifier runs an ordinary
fresh reading, the verifier-owned acceptance sweep, or a gate that cannot be reused.
Its runtime decides only the mechanism. Verification never leaves the host's runtime
family (`references/runtime-execution.md` → `### Delegated capability floor`), and
both routes keep the same direct admission record, writer barrier, gate-reuse rules
and report fields.

A protected verification that publishes no report has a zero verdict: retry it fresh
against the same implementation report with a new launch context, keeping its cost only
in retained evidence. SPA's interrupted protected Astra/ultra verifier had a measured
need of 10,134 s.

**Protected Codex verifier** — a fresh app-server launched by
`tools/codex_thread.py --task-class verification`, whose shell is read-only. After
protected admission, use the generated `plumbrule_workspace` tool's
`run-measurement` action for those runs. Set `kind` to `reading`, `acceptance`, or
`gate` and pass the target's exact argv as `command`, with explicit capacity,
timeout and output bounds described in `managed-probe-worktrees.md`. The toolkit
runs that command in a disposable checkout of the admitted commit; by default,
temporary, cache and build writes stay there. No probe specification or mutation overlay is
needed, and the protected source checkout remains read-only.

The returned `protected-measurement-v1` evidence preserves the native exit status,
stdout/stderr, admitted base, verifier identity, snapshot integrity and cleanup.
Captured command evidence survives a later process-group cleanup refusal: native argv,
bounded stdout/stderr and any actually observed termination status remain available in
the host evidence and broker preview. Timeout, output-limit or interruption remains the
primary failure beside the separate cleanup failure. Available PGID/status observations
are diagnostics, never permission to signal a process whose ownership is unproved.
Retained output does not make the measurement valid. Unobserved status and an unperformed
snapshot check stay unknown; clean workspace removal does not prove process closeout.
Record the command's own results, including failure or timeout; do not invent
unittest totals for an acceptance JSONL or convert a reading into a mutation probe.
This evidence is a fresh run, never a reusable `full-gate-run-v1` record. The owner
and reuse rules above still decide whether to run it; redirected runtime state
does not establish the producer's executable/environment identity for gate reuse.

### Cheap protected prerequisite preflight

Before costly consumer selectors or whole-tree gates that depend on native temp
and process observation, run this exact bounded `reading` through the public
`plumbrule_workspace` handler after protected admission. It creates, writes, reads
and removes a real temporary file and directory; requires the actual `git -C
<temp> rev-parse --show-toplevel` to fail specifically because no Git repository
was found; and executes root-owned system `/bin/ps` to observe its own Python PID.
Any failed prerequisite exits nonzero. Do not start dependent gates after failure;
retain native stdout, stderr, exit status and the saved evidence.

```python
command = [
    "python3",
    "-B",
    "-c",
    "import os, pathlib, stat, subprocess, tempfile\n"
    "with tempfile.TemporaryDirectory(prefix='plumbrule-prerequisite-') as value:\n"
    " p=pathlib.Path(value).resolve(); f=p/'write-check.txt'; f.write_text('ok')\n"
    " if f.read_text()!='ok': raise SystemExit('TEMP_WRITE_FAILED')\n"
    " g=subprocess.run(['git','-C',str(p),'rev-parse','--show-toplevel'],capture_output=True,text=True)\n"
    " if g.returncode==0 or 'not a git repository' not in g.stderr.lower(): raise SystemExit('GIT_NO_ROOT_FAILED:'+g.stderr)\n"
    " ps_path=pathlib.Path('/bin/ps'); ps_info=ps_path.stat()\n"
    " if ps_info.st_uid!=0 or not stat.S_ISREG(ps_info.st_mode): raise SystemExit('PS_SYSTEM_BINARY_FAILED')\n"
    " q=subprocess.run(['/bin/ps','-p',str(os.getpid()),'-o','pid=,ppid=,command='],capture_output=True,text=True)\n"
    " if q.returncode or not any(row.split() and row.split()[0]==str(os.getpid()) for row in q.stdout.splitlines()): raise SystemExit('PS_OWN_PID_FAILED:'+q.stderr+q.stdout)\n"
    " print('TEMP_OUTSIDE_GIT_AND_PS_OWN_PID_OK')\n"
    " f.unlink()",
]
arguments = {
    "action": "run-measurement",
    "kind": "reading",
    "capabilities": ["external-temporary-storage", "process-inspection"],
    "command": command,
    "timeout": 30,
    "max_output_bytes": 16384,
    "max_live_owners": 1,
    "max_managed_bytes": 1000000000,
    "min_free_bytes": 100000000,
}
```

Send `arguments` to the generated tool. `TemporaryDirectory` removes its tree on
normal exit; the managed owner removes its complete external temp resource on
bounded success, failure and timeout and records that absence. The process rule is
only `(allow process-exec (literal "/bin/ps") (with no-sandbox))`: the Python
caller stays sandboxed, and a shell or another executable cannot write source,
shared Git, evidence or unrelated paths. The capability list is closed and
validated before allocation. Omit it from measurements that need neither
prerequisite.

### Fresh same-HEAD gate evidence when the gate exercises the sandbox

A gate that exercises the native sandbox itself — or a toolchain that writes outside the
profile's writable roots into Darwin's per-user directories (`DARWIN_USER_TEMP_DIR` or
`DARWIN_USER_CACHE_DIR`, such as SwiftPM/Xcode item replacement or clang module cache) — cannot
run inside that same non-reentrant sandbox. Record a write-boundary denial (`PermissionError`
errno 1 outside writable roots) as `NOT RUN` with this host-evidence route, never `FAIL`. Do not
give `sandbox-exec`, a shell, an interpreter, or the whole gate a protected `no-sandbox`
capability. The existing authorized host integration actor may produce the exact
published full gate after every implementation/report writer is terminal, on the final committed
implementation-report HEAD. The protected model gains no host executor. Its independent verdict,
readings, negative controls, falsifiability and report-staging gate remain its own work.

`tools/protected_gate_evidence.py` is the read-only bridge for that fresh measurement, not reuse
of an earlier `Final tests:` result. Before the existing `round_evidence.py gate-run`, its
`snapshot` command captures the physical cwd/Git-dir, HEAD/tree/index, every tracked path's mode
and bytes, complete collected writer union and evidence-only producer identity. A pre-existing
empty external directory is named for interpreter identity reads; the reader creates no temp
directory and executes only the existing code-owned identity snippet. The ordinary producer owns
the host gate lock and complete native output. `bind` then requires an unchanged snapshot and
exit-zero native result, checks its complete log and bounds, and emits an ephemeral descriptor.
Neither command runs a gate, edits the source, stages a report or creates lifecycle authority.

Put that descriptor in `protected_dispatch.envelope.same_head_gate_evidence` before dispatch.
The existing plaintext payload binding binds its exact paths and hashes to the native admission.
After admission, the verifier calls `read` with the actual broker-owned `admission.json` and its
independently selected published command. The launch context's ready commands carry the gate,
interpreter, tool and selector names of the digest-bound record; the verifier checks those names
against the published gate.
The reader recomputes the dispatch binding and current tracked bytes, requires precisely the
admitted complete/clean writer union to have joined before the native run, and keeps the producer
distinct from the protected execution/verdict owner. It rereads the record and full log, verifies
their bound hashes, byte count, last line, native exit and chronological bounds, and re-probes
the named runtime/tool/environment identity. It never executes recorded gate argv, and runs only
the code-owned identity snippet, in an interpreter named like `python*`. Its complete log and mechanical evidence output
still require the protected owner's direct reading and interpretation.

A different physical checkout, any changed HEAD (including a docs-only commit), changed tracked
bytes/index, dirty state, missing or unfinished writer, changed selector/command/log, red gate,
late run or unbound external pointer refuses. No `.plumbrule/full-gate-boundary.json` or unread
prefix is introduced. An inadmissible reading is `BLOCKED`, not a PASS, a sandbox exception or
permission to run another suite. Record a successful reading in Global checks as fresh host
producer evidence at the exact Verification moment commit, with the reader command/status and
log path/hash; never label it `reused from` an earlier result. The subsequent report is independently
staged and checked as usual. This descriptor and reader output are ephemeral evidence, not a
second registry, persisted lifecycle store, terminal verdict or closure.

The descriptor schema is `same-head-gate-evidence-v2`; `before.state` stores
`tracked_input_count` and `tracked_inputs_sha256` (a digest of the tracked-input
inventory), not the inventory itself. The reader accepts v1 descriptors for one
release. Protected re-probes run under the run's recorded environment via
`recorded_environ(values)`.

macOS refuses nesting its native sandbox, including a full toolkit suite whose tests
exercise `sandbox-exec`. Keep the protected model and `run-measurement` boundary intact.
`protected-delivery-evidence.md` → `Fresh same-HEAD host gate evidence` owns the supported
alternative: the already-authorized host integration actor executes the normal producer;
the fresh protected owner independently reads mechanically bound evidence at that same HEAD.
This grants no dynamic host runner and reuses no old implementation result.

After committing the final implementation report and collecting all terminal writers, the
host actor creates one empty external identity directory, then runs these commands serially.
Every output path is outside source and shared Git; stdout redirection below creates evidence,
not another authority. Use the actual declared tools/interpreters/selectors on both sides.

```text
python3 <toolkit>/tools/protected_gate_evidence.py snapshot --root <repo> --collection <complete-union.json> --producer <actual-host-producer-id> --identity-directory <existing-empty-directory> --card <attempted-card> > <before.json>
python3 <toolkit>/tools/round_evidence.py gate-run --root <repo> --gate "full regression" --gate "quality gates" --python <python> --executable <tool> [--env <NAME>] --log <full.log> -- <exact-published-full-block-argv> > <native-record.json>
python3 <toolkit>/tools/protected_gate_evidence.py bind --root <repo> --snapshot <before.json> --record <native-record.json> --log <full.log> > <descriptor.json>
```

The producer runs once under its existing host gate lock. Do not synthesize a pre-run snapshot
from a finished run or change/commit the tree afterward. Retain red results as failures; `bind`
refuses them. Put the exact descriptor object in the launch request's
`protected_dispatch.envelope.same_head_gate_evidence`, before its payload is generated.
The protected owner first establishes native admission, then uses the launch context's
`protected_execution.gate_evidence_read` commands in its read-only shell. Replace each
`--command` placeholder with the published gate command you read independently.

```text
python3 -B <toolkit>/tools/protected_gate_evidence.py read --context <absolute-launch-context.json> --admission <protected-evidence-directory>/admission.json --gate "full regression" --command '<published gate command you read yourself>' --python <python> --executable <tool> [--env <NAME>]
```

There is one read per recorded gate, with no rerun of the block. Check the producer's
`--python`, `--executable` and `--env` names against the published gate before reading; they are
repeatable and must match the producer's full declarations. The output includes the complete log and its hash,
native exit, exact measured HEAD and separate execution/verdict owners. Exit zero admits only
mechanical evidence, never semantic correctness or an independent verdict. Every own reading,
negative control, falsifiability sample and report-staged gate remains required. Any mismatch
blocks this route; it does not authorize unsandboxing or a fabricated PASS.

**Native Claude protected verifier** — a `Workflow` `agent()` launch in the isolated
worktree its runtime provides
(`references/runtime-execution.md` → `## Step 3 — choose the workspace mode`). No
`plumbrule_workspace` tool exists on this route, so the verifier runs the same exact
commands through its own shell inside that worktree, at the admitted commit its
admission record names; never in the source checkout and never inline in the
orchestrator's tree. The checkout stays frozen once measurement starts: a change to
tracked inputs or HEAD invalidates the measurement, as on the Codex route. Mutation
probes still use the ordinary `run-probes` entry point in `managed-probe-worktrees.md`
under a `verifier:` owner, with `--generated-specs` for its own specifications. The
report records each command, its exit status and the result it read, and the native
agent record is their provenance. This route produces no `protected-measurement-v1`
evidence, and a report from it is not deficient for lacking that schema.

**One gate block per host.** `references/runtime-execution.md` → `## Cross-invocation
concurrency` serializes whole gate blocks across checkouts; `tools/host_gate_lock.py` executes
it. `gate-run`, the dispatcher's integration gates, the toolkit's runner at `--depth full` and
the `plumbrule_workspace` `acceptance`/`gate` measurements take its lock themselves. So does any
other pool of test modules the runner starts (a shallower depth, `--module`, a wave close's reach
steps, the targeted gate), by how many modules run at once; one no wider than a single slot takes
none, nor does a targeted reading. A `HOST_GATE_UNHELD` line means the pool ran without a slot
because its sandbox cannot open the lock files. A whole-tree gate or whole-set
sweep started from a shell, as on the native route above, runs as
`python3 <resolved-toolkit>/tools/host_gate_lock.py run --lock-class heavy -- <exact argv>`; nothing enforces
that wrap on this route, so a gate started from a shell without it is not serialized. A gate
started under a holder passes through instead of waiting for it. A verifier or
orchestrator that runs both whole-tree gates itself puts the two `gate-run` calls in one script and
starts that script once through this wrapper; started apart, the short second gate queues behind every gate that came in
during the first. A `HOST_GATE_BUSY` (exit
75), `HOST_GATE_UNAVAILABLE` (exit 78) or `HOST_GATE_INTERRUPTED` (exit 130) line means the
gate did not run: record `blocked — {that line}`, never a result. A stopped holder ends the
gate it started within 10 s, and the stop then ends the holder, so it records and commits
nothing. Processes a stopped gate started
itself can outlive the lock, as can a gate whose holder got `kill -9`.

`round_close.py resume` reads committed gate results. Its read spends no measurement and
returns the next action when a gate stops the cycle.

## The gate declaration

A repository names its own gate, and what that gate weighs, in one committed file,
`.plumbrule/integration-gate.json`:

```json
{"schema": "plumbrule-integration-gate-v1", "argv": ["./check.sh"], "reason": "why this is the gate", "lock_class": "medium"}
```

`schema`, `argv` and `reason` are required. `lock_class` (`light`, `medium` or `heavy`; absent,
the class `host_gate_lock.whole_gate_class` gives the command, where an unrecognised one is
`medium`) is the share of the host gate pool the gate holds. Any other key or
value is refused by name.

It is read from a commit, never from the index or the worktree, so a change to it takes effect
once committed. No gate can check the first declaration, so commit it with
`lifecycle_gate_dispatch.py --commit-index --message-file <file>`:

- **The staged gate** (`lifecycle_gate_dispatch.py --execute`) and **the targeted gate** of an
  index commit (`inline-repair.md`) read it at HEAD and run `argv` with its class. Both
  run the repository's own code, so they need the opt-in: `--allow-project-gate` or
  `--allow-package-scripts`, or `PLUMBRULE_ALLOW_PROJECT_GATE=1` or
  `REFRESH_ALLOW_PACKAGE_SCRIPTS=1`.
- **`gate-run`** (below) reads it at HEAD, or with `--declared-at <commit>` at that ancestor of
  HEAD, and applies the class only when the typed argv equals `argv` element by element.
  A typed command that differs is undeclared: its own `whole_gate_class`. No option
  sets the class.
- **A final close by Codex** (`codex_wave.py close --integration --final`) reads it at the first
  writer's base. Keep the earlier waves' close journals in their original records directories
  under the same wave evidence root.

## The comparison of versions

Tests answer what somebody thought to ask. A repository that keeps real data (past editions, exports,
stored documents) may also commit one command that shows how two versions of it differ on that data, in
`.plumbrule/version-comparison.json`:

```json
{"schema": "plumbrule-version-comparison-v1", "argv": ["python3", "tools/compare.py"], "reason": "what it compares"}
```

The form, the optional `lock_class` and the opt-in are the gate declaration's. `close-round --final` runs
the command once, after the last wave is integrated and the gate passed, in a clean clone of the integrated
head, with the paths of the old and the new checkout as its last two arguments. The old one is the round's
base, whose own declaration is used: commit it before the first wave. The command prints one line per
difference and exits 0 whether or not it found any.

- **The list** goes to `version-comparison.txt` in a folder inside the repository's `.git`, which no
  `git add` reaches, numbered `D1`, `D2`, …: it may hold private data, so no cycle document copies its content. Read it before the
  report; a wrong difference is repaired like any other red finding of the close, and the close run again.
- **The verifier** receives it through `launch-verify --comparison`, which the handover's command carries,
  accounts for every number (intended, with its card, or a defect, with its `IV-nn`), and says what the old
  version did and the new one no longer does. `publish` names the numbers a report left out as
  `comparison_warning`, and stops nothing.
- **Nothing is refused.** Without a declaration no step runs and the cycle is as it was. A comparison that
  cannot run is a skipped step with its reason, and one of other versions than this round's, or of a
  round whose start no launch record names, counts as not run; the verifier says so.

The planner of the first guide, who reads the gate anyway, may propose such a command in one sentence
beside the Goal draft when HEAD declares none and the repository holds data to compare. Codex's own close
does not run it.

## Full-gate runs

**Producer.** At the final integration commit, on a clean checkout, the orchestrator runs each
whole-tree gate through the producer instead of calling it directly:

```text
python3 <resolved-toolkit>/tools/round_evidence.py gate-run --root <repo> --gate "full regression" [--gate "quality gates"] [--python <interpreter>] [--executable <tool>] [--env <NAME>] --log <log path outside the repository> -- <exact gate argv>
```

The argv is the guide's recorded whole-tree command (its cards' `Test baseline`) byte for byte, or
the target's documented quality command; the verifier later copies the same command from the guide,
never from the record. A block of several commands is recorded once as `sh -c '<commands joined with
&&>'` on one line. A command containing `|` cannot be cited in a Global checks cell, so its verifier
reruns it.

The producer runs the argv itself, refuses a dirty checkout and a gate that changes the checkout, and
prints one canonical `full-gate-run-v1` record: `gates`, `argv`, `measured`, `exit`, start and end
times, the log's SHA-256, byte count and last line, and the identity a verifier compares. That
identity is `executables` (argv[0] and every `--executable`: its real path, repository-relative
inside the repository, and file SHA-256), `pythons` (every `--python`, and argv[0] itself when it is
an interpreter: `sys.version` plus a digest of its installed distributions) and `environment` (a
fixed set of selectors, `PATH` included, plus every `--env`, stored as SHA-256 digests, never as
values). Declare the interpreter and every tool the gate invokes; a lockfile names a version and never
proves the one that ran. An interpreter is named like `python`, `python3` or `python3.12`, bare,
repository-relative (a virtual environment's `.venv/bin/python`) or absolute. It exits 0 only when
the gate exited 0. A printed record with exit 1 is a red run to record as well; exit 1 with no
record is a refusal, named on stderr. Paste each record verbatim as one `json` fence under the
implementation report's `## Full-gate runs`. A round without a record writes `none — {reason}`
there, and its verifier reruns both gates.

**Consumer.** The verifier reuses a record whenever

```text
python3 <resolved-toolkit>/tools/round_evidence.py gate-reuse --root <repo> --measured <R> --implementation-report <I> --gate <check> --command '<exact command it would run>'
```

exits 0. That requires three things. No gate input changed between the committed trees (see
**Boundary**). `<I>` is committed and holds exactly one exit-0 `<check>` record at `<R>` with the same
argv. When no record there names `<check>`, a run of that same argv answers it, for `full regression` and
`quality gates` only: a repository whose one command is both gates runs it once. A second command needs
its own record. Re-probing the recorded executables, interpreters and environment selectors returns identical
values: `gate-run` writes the producer's selector values beside its log as `<log>.environment.json`,
the launch hands that file over, and `--environment <file>` makes `gate-reuse` check each value against
the record's digest and re-probe under exactly those values, so a session with another `PATH`, such as
a runtime that prepends its own directory, still reads the recorded run. The verifier runs a gate
itself only for a reason it records in that row. The consumer never runs the recorded argv. It starts only a recorded
interpreter named like `python*`, through its own path, from an empty directory, with the toolkit's
identity snippet; draft preflight does the same. The Global checks cell then names that command, the
`tests N/N` of the report's `Final tests:` (or the `stages N/N` the gate's own summary printed) and
``reused from `<R>` under environment `<file>` SHA-256 `<sha256>` `` per gate-reuse. Draft preflight
rereads that file, refuses it missing or with another digest, repeats the comparison under its values
from the Verification moment's `Implementation report`, and refuses the claim when anything is missing
or differs. A record also binds `git`, `node` and `shellcheck` when they resolve, and every argv file
outside the repository, so a changed tool or gate script refuses reuse.

**A block that runs the sweep.** When one command runs the whole-tree tests, the quality stages and
the sweep, such as a `./check.sh` that ends with `python3 acceptance/run.py --strict`, the
orchestrator runs that block once, and its one record names every gate the block measured. Reuse of
any of them names the block's own command: the target gate the owner rule names, never the command in
the guide's `**Acceptance sweep:**` row, which runs the sweep alone.

```text
python3 <resolved-toolkit>/tools/round_evidence.py gate-run --root <repo> --gate "full regression" --gate "quality gates" --gate "acceptance sweep" --python .venv/bin/python --log <log path outside the repository> -- ./check.sh
python3 <resolved-toolkit>/tools/round_evidence.py gate-reuse --root <repo> --measured <R> --implementation-report <I> --gate "acceptance sweep" --command './check.sh'
```

The same record answers `--gate "full regression"` and `--gate "quality gates"` with the same
`--command './check.sh'`. A command that runs the sweep alone never ran under that record and is
refused, and so is the sweep's reuse from a block record that lacks the `acceptance sweep` label. A
red block is reused for none of its gates.

**Boundary.** A commit of cycle documents ends reuse unless the committed
`.plumbrule/full-gate-boundary.json` says the gate does not read them. When HEAD has no such file, the
planner of the first guide, who reads the gate command and its tests anyway, runs these two searches over
the tests, the gate's scripts and its configuration:

```text
git grep -nE 'docs/|plumbrule|audits|impl-guides|cycle-state' -- <those paths>
git grep -nE 'ls-files|ls-tree|git.*(log|show|grep|diff|archive)|glob|walk|iterdir|scandir|readdir|\*\*/' -- <those paths>
```

Each hit is cleared by where it starts: a temporary fixture or another named folder. One that opens, lists
or asks Git about the cycle's artifact directories or `docs/cycle-state/`, also from the repository root
or `docs/`, means the gate uses them. If every hit is cleared, the planner returns the ready file beside the Goal draft: `schema`
`plumbrule-full-gate-boundary-v2`, `unread` (the exact directories, each ending in `/`) and `reason`
naming the command, the paths searched and the hits that start at the repository root. The coordinator commits it alone before `open-cycle`, whose
`full_gate_boundary` field prints `declared`, `missing` or `malformed`. If the gate uses those documents
or the planner cannot tell, there is no file and the gate runs again. It is never a blanket `docs/`
exemption. It covers the Markdown of those directories and the data under their `evidence/`, written or
extended, never removed. `gate-run` checks the claim: `unread_reads` names each such file the gate
opened, and one such file, or a run that could not measure it, refuses reuse. It cannot see a listing of
names, a test of existence, a cloned copy (`cp -c`) or a read through Git, so those rest on the
planner's check. Run the gate in its own clean clone, as `close-round` does: a reader beside it counts.
This toolkit uses `receipt_roles` because its gate reads reports and `ReceiptRoleCensusTests` pins
their whole-tree readers to the staged gates for `implementation` and `verification`. A boundary
changed during a wave enters through the integration owner's `--integration-path`/`--integration-repair`.

**What it does not prove.** The record is the producer's claim that a completed run produced it: the
consumer re-checks the tree and the identity, not the log, and a hand-edited record is a reporting
defect. A report without `## Full-gate runs` stays valid history. Missing data blocks reuse; it never
blocks reading or replaying the report.
