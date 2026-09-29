# Writer checks that follow the sandbox, and one full gate block per host

Branch `repair/cycle-bootstrap-gates-routing`, continuing from `8ec4376`. Two execution gaps the
Asystent successor round exposed. Evidence is outside the repository and quoted, not copied:
`~/.local/share/plumbrule/delivery-evidence/asystent-flow-20260929-1250/` (`flow-summary.json`,
`verifier-flow.json`), the `IMPL-135` writer rollout
`~/.codex/sessions/2026/09/29/rollout-2026-09-29T12-13-50-01a0eca8-0702-70f3-94a0-b3f525f11983.jsonl`,
and the successor verification report `67994da` in Asystent.

## 1. A writer runs only the checks its own sandbox can execute

**Measured failure.** The `IMPL-135` writer ran under Codex `workspace-write`,
`network_access: false`, macOS. At 10:41:19Z its API tests met `socket.bind` →
`PermissionError: [Errno 1] Operation not permitted`. It then ran the card's 20 teardown
repetitions (10:42, all failing in the shared bootstrap, 14.8 s) and `tests.test_heading_parts`
(10:48, 21 of 38 failing in the same bootstrap, 2.3 s). The bootstrap exited 5 with an empty
stderr, so the refusal was not visible in that output. The generated `Test scope` named cards,
files and `final-integration` but nothing about the environment, so the writer had no way to
route a check before running it.

**What executes the existing rule now.** `references/execution-cost-controls.md` → `Writer test
scope` already sent unavailable targeted execution to integration. `tools/writer_checks.py` is
how a writer keeps that split:

- `run --family F [--requires loopback-listen|process-inspection] [--repeat N] -- argv`.
- A declared capability is probed inside the writer's own sandbox: a bind and listen on
  `127.0.0.1:0`, and `ps -p` of the writer's own pid. `codex sandbox -P :workspace` denies both
  on this host (measured 2026-09-29, codex-cli 0.157.1); `:danger-full-access` allows both. No
  setting such as `network_access` is read, so a host where the listen works runs the check.
- A check that needs a denied capability is not started.
- A run that fails with the process's own EPERM form (`[Errno 1] Operation not permitted`, or
  libuv's `EPERM: operation not permitted`) is a refusal. The rest of its repetitions and every
  later check of that family are not started. Other families keep running. A quoted phrase in an
  assertion message is not that form and stays the check's own result.
- A refusal the output cannot show, such as the exit-5 bootstrap, is recorded with `refused`.
- `pending` prints each unrun check as JSON: `owner: final-integration`, status `not run in the
  writer's sandbox; pending, never a pass`, exact command, cwd, repetitions, reason.

The runner never widens a sandbox and never executes a pending check itself. Integration treats
the list as a claim, runs the admitted commands on the integrated tree outside the sandbox, and
records their exit status in the implementation report. That status is integration evidence,
never a verification verdict.

**Generation.** `tools/wave_driver.py` `writer_test_scope(agent, brief)` adds `checks_ledger` and
`pending_owner` to the one structured scope. The ledger is named for the brief path under
`/tmp/plumbrule-writer-checks/`. Every prepared run writes its briefs into its own run directory,
so two guides, two waves or a relaunch never share one, and a new launch measures its sandbox
again. The brief's Test scope text gives the runner's exact command lines. The return shape adds
`Pending integration checks:`. `render_brief` takes the brief path, and `validate_writer_call`
regenerates the same bytes from the transported `writer_dispatch.brief` on every route.

**Limits.**
- Which checks need which capability, and which family a check belongs to, is the writer's
  declaration. A check with no declaration that fails without the EPERM form still runs once.
- Only two capabilities are probed. Others are learned from a first refusal or recorded with
  `refused`.
- Writer compliance is instructed by the brief, not enforced: a writer can run a command
  directly. The ledger is a claim set like the rest of a writer's return.

## 2. One full gate block per host

**Measured failure.** During the successor verification, another session's
`tools/concurrent_test_run.py` (12 workers) and two further groups overlapped the verifier's
whole-set sweep, with load up to 221 on 12 logical CPUs. The sweep took 3,504 s, and its OP-01
arm was re-measured for another 2,382 s. The failing assertion of the contaminated control arm
was not retained, so load is not shown to be its cause. What was measured is the overlap:
`references/runtime-execution.md` → `## Cross-invocation concurrency` already said "two full gate
blocks never run at once regardless of checkout", and nothing executed it.

**Mechanism.** `tools/host_gate_lock.py`: one advisory `flock` on
`${XDG_STATE_HOME:-~/.local/state}/plumbrule/host-gate.lock` (`PLUMBRULE_HOST_GATE_LOCK`
overrides it). The process running a whole block holds it for as long as that process lives.

| Launch point | Holds the lock around |
|---|---|
| `tools/concurrent_test_run.py --depth full` | the whole run, shards to combine |
| dispatcher `--internal-python-integration`, toolkit root | the published Python block |
| dispatcher `--internal-python-integration`, consumer root | the consumer's declared gate |
| dispatcher `--internal-node-integration` | `npm ci`, audit and the scripts |
| `round_evidence.py gate-run` | clean-tree read, identity, run, post-run read |
| `plumbrule_workspace` `acceptance` / `gate` measurement | the measurement, bounded by its own timeout |
| `host_gate_lock.py run -- <argv>` | a gate or sweep started from a shell |

- **Waiting.** The process polls the lock, never a model. It prints one line naming the holder,
  a progress line every 300 s, and refuses after `PLUMBRULE_HOST_GATE_WAIT_SECONDS` (default
  3,600 s): `HOST_GATE_BUSY`, exit 75, the gate did not run. `HOST_GATE_UNAVAILABLE` (exit 78)
  means no lock could be taken. `HOST_GATE_INTERRUPTED` (exit 130) means the wait was stopped.
  None of them is a gate result, and load average classifies nothing.
- **Nesting.** A holder exports its token and the lock path. A gate it starts passes through
  only if its inherited token is the live holder's recorded one. That check opens the file
  read-only, so it also works from a protected measurement's sandbox. A stale or foreign token
  waits.
- **Release.** The kernel releases the lock with the holder on exit, exception or any signal,
  so no ending leaves a durable lock.
- **Stops.** The gate stays in its holder's process group, so a terminal's Ctrl-C, Ctrl-\ and
  Ctrl-Z reach it as before and a pager still works. While holding (and when nested),
  SIGTERM and SIGHUP end a process through `SystemExit(128 + signal)`, keeping an inherited
  `SIG_IGN` such as `nohup`'s. `spawn` installs no handler. When a stop reaches the holder, it
  gives its gate 5 s to end on a stop the gate received itself, so a group-wide signal is
  never delivered twice. Then it sends SIGTERM, and 5 s later SIGKILL. It then raises the stop
  again, so a stopped dispatcher does not go on to commit and a stopped `gate-run` records
  nothing. The dispatcher's plan launcher, which holds no lock, allows 30 s, so a nested
  holder ends its gate first. A stopped runner starts no further module and terminates the
  running ones. `gate-run` refusals keep their `HOST_GATE_*` line and status.
- **Scope.** A shallower runner depth, a single module, a targeted reading and ordinary coding
  take no lock. The test suite run outside a real gate uses its own temporary lock
  (`tests/__init__.py`), so a light module run neither waits for nor delays a real gate.
  `references/full-measurements.md` → `One gate block per host` is the one textual pointer. The
  rule's own text in `runtime-execution.md` is unchanged.
- **Step table.** `review-cycle/SKILL.md` → `Which tool performs each step of a round` names both
  new tools, as its reader requires of every shipped tool. That is the one mandatory-path edit:
  137 B shortened to 97 B to stay under the 48,000 B skill target (47,978 B). No family maximum
  moved, so `context-budget.json` needed no re-record.

**Limits.**
- Sessions on the old pin `3f886a5` take no lock. The Asystent session running now does not
  serialize against this one until activation.
- A gate started from a shell without the wrapper is not serialized; on the native Claude
  verifier route the wrap is procedural.
- `kill -9` of a holder releases the lock while its gate keeps running. After a stop,
  processes the gate started itself (a shell gate's suite, say) may still run when the lock
  is released.
- A process a stopped runner's module started, and which keeps that module's output pipe,
  holds the runner and the lock until it ends.
- Two gates configured with different lock paths do not serialize.

## 3. Independent review

A four-lens adversarial review confirmed 17 findings and refuted none: lock correctness at Opus
5.5/xhigh; Repair A semantics, contracts and readers, and completeness at Sonnet 5/xhigh. Every
one was repaired, each with a regression:

- a nested gate in a protected measurement's sandbox could not open the lock;
- existing modules took the real lock when run alone;
- a stop released the lock beside a shell gate's descendants;
- a holder record over 4 KiB broke nesting;
- exit 2 was ambiguous;
- a quoted phrase was read as a refusal;
- `datetime.UTC` needs Python 3.11;
- ledgers collided across guides and survived a relaunch;
- shallow depths were serialized;
- the lock directory was unchecked;
- an interrupted wait gave a traceback;
- two documentation gaps.

A second round re-ran every reproduction on the repaired tree. All 17 were fixed. It also found
that the first repair for stops (a separate process group per gate) had broken terminal use:
- a pager or `tcsetattr` stopped the gate while its holder kept the lock;
- Ctrl-\ and Ctrl-Z no longer reached the gate;
- an ignored stop never escalated;
- `nohup` lost its ignored hangup;
- the dispatcher's `subprocess.run` killed a nested holder 0.25 s after Ctrl-C.

The gate therefore stays in its holder's group, a stop has a 10 s bound and `SIG_IGN` is kept.
A third round confirmed those fixes. It found that forwarding stops inside `spawn` swallowed
them: a stopped dispatcher went on to commit when its gate exited 0. It also found
double-delivered group signals, and one grace shared by nested levels. `spawn` now installs no
handler and raises the stop again after ending its gate. The launcher grace is longer than the
holder's, and a nested runner converts SIGTERM too. The same round made
`gate-run` keep its `HOST_GATE_*` status and made an interrupted protected wait cancel the
broker. It also dropped a stale inherited token in the suite, and stopped the `ps` probe from
reading a quoted phrase. Two more repairs from that round: a re-prepared brief discards its
earlier ledger, and the resolved lock and ledger directories must be the user's own.
A regression test of the new wait caught one more defect before commit: blocking stop signals
across the fork left the gate starting with its stops blocked.
