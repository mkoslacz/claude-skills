# Antigravity runtime adapter

Read on demand, only from `references/runtime-execution.md` Step 1 when this session is Antigravity
(`agy`). Everything that file says still applies; this file adds the three things it leaves to
"any other runtime": the launch call, how Step 2 resolves a tier, and the route each protected
step takes here.

## Detection

This session is Antigravity when both hold:

1. the skill was loaded from an Antigravity skills directory — `~/.gemini/config/skills/…` (App and
   CLI), `~/.gemini/antigravity-cli/skills/…` or `~/.gemini/skills/…` (CLI), or a workspace
   `.agents/skills/…`; a symlinked skill can be read from several, so this is corroboration only;
2. the session exposes the `swarm` tool (`status`, `models`, `add`, `model`, `kill`, `title`).

There is no Claude Code `Workflow`/`Agent` tool and no Claude transcript here. Record the
enumeration exactly as Step 1 asks.

## Launch call

The launch call is `swarm{action:"add", name, brief, model, workspace}`. Record its selectors as
Step 1 asks:

- **model:** `model` takes an agy model ID. The ID carries the effort (`gemini-4-neon-high`), so
  one value sets both Step 2 coordinates and there is no separate effort selector.
- **workspace isolation:** `workspace:"share"` gives an author its own working copy;
  `"branch"` is a fully isolated clone; readers and verifiers stay on `inherit`. Step 3 still
  decides the mode.
- **brief:** the brief is public on the swarm board and is everything the worker gets; pass
  exact paths and the original requirements, as for any sub-agent.

`swarm{action:"models"}` (or `agy models` in a shell) lists the IDs this account can run right now.

A protected role launches through one route, in this order:

1. **The toolkit renders the plan.** `python3 <toolkit>/tools/agy_models.py plan` writes one
   `agy-swarm-launch-plan-v1` per role: each member's exact `swarm add` call, its model resolved
   through the mapping below (the verifier, the outcome owner and the terminal owner take the
   judgment model), `share` for a writer and `inherit` for every other role, and the code-owned
   brief by path and SHA-256 with the terminal protocol and the operator-model exception. A
   member name must pass agy's own rule (lowercase letters, digits, `-` or `_`, starting with a
   letter or digit); any other name is refused before a plan is written.
2. **The coordinator executes its calls in order**, exactly as rendered.
3. **`collect-heads` runs before any `kill`.** It checks each `add` against the coordinator's
   transcript and `members.json`, then carries each `share` writer's work into the worktree
   `prepare` provisioned: uncommitted work byte for byte, or a commit by moving that worktree,
   detached, to it. A `share` writer works only in the worktree agy gives it, so the provisioned
   worktree stays clean at the base until this step; one with changes refuses by name. `kill`
   deletes the `share` worktree and its branch.
4. **`retain` runs after `kill`.** It copies and hashes each member's records into one
   `agy-swarm-collection-v1` per member, with the member's and the coordinator's
   `conversation_summaries` rows exported read-only.

A mismatched or missing `add`, a head that does not descend from the plan's base, or a member
killed before collection refuses that role by name.

## Step 2 under Antigravity

Resolve the tier to a Claude model and effort exactly as Step 2 and the advisory calibration say,
then translate that pair once:

```bash
python3 <toolkit>/tools/agy_models.py resolve --model <claude model or family> --effort <effort> \
  --models-file <saved `agy models` output>
```

It prints the agy ID to pass as `model`, or refuses by line and effort when the live listing lacks
it. `python3 <toolkit>/tools/agy_models.py table` prints the whole mapping. The mapping is the
operator's decision and lives only in that module: it resolves Google models only, never the
`claude-*` IDs agy also lists. The operator asked for these models, which is the exception the
`swarm` skill's "run every worker on your own model" rule allows; state it when you add a worker.
Record the Claude pair and the agy ID per agent, and a step-down as Step 2's degradation.
Planning, review and verdict owners resolve to the floor `gemini-4-neon-xhigh` only, refused by
name when the live listing lacks it.

## Protected-step boundary

Review, advisory and guide skills run natively here, with sub-agents through `swarm add` at mapped
models: code, pragmatic, product, UX and tests reviews, `guide-me`, `impl-guide` planning,
`toolkit-help`, `session-wrap-up`, `brain-memory`, `open-threads` and `progress-status`.

Every protected step takes the launch route above: the toolkit writes the plan, the coordinator
executes its `swarm add` calls, `collect-heads` runs before `kill` for a `share` writer, `retain`
runs after it, and the `antigravity` adapter admits each member's `agy-swarm-collection-v1`. The
verifier, the outcome owner and the terminal owner are one `inherit` member each, at the judgment
floor `gemini-4-neon-xhigh`, briefed by the protected dispatch payload's path and SHA-256:

| Step | Plan written by | Admitted by |
|---|---|---|
| writer wave | `wave_driver.py prepare --orchestrator-runtime antigravity --agy-models <listing>` | `close-round`, through `read_writers` |
| report signing | `round_close.py report-route`/`report-kit --runtime antigravity --agy-models <listing>` | `report-author` |
| `launch-verify` and the protected verifier | `wave_driver.py launch-verify --orchestrator-runtime antigravity --agy-models <listing>` | the same `launch-verify` with `--collect`, after `retain --records-dir <launch out>/agy`; it runs `protected_runtime_record.py --runtime antigravity` on the collection; `--preflight` reads the `swarm add` call at the floor |
| the protected outcome owner | `wave_driver.py launch-outcome --runtime antigravity --agy-models <listing>` | the same `launch-outcome` with `--collect` |
| the terminal owner | `round_close.py terminal --context <context>` whose runtime is `antigravity`, whose `catalogue` is the listing and whose `record` is `<records-dir>/terminal-owner/collection.json` | `round_close.py terminal --context <context> --collect`, after `retain --records-dir <records-dir>` |

A writer member is named by its brief's agent slug in agy's lowercase grammar
(`agent1-workstream-a`). Its brief is the Claude route's, at the same path, less the provisioned
worktree: the `share` member works where agy puts it, and `collect-heads` carries that work into
the provisioned worktree before `kill`.

A judgment member's collection must name the plan bytes its launch wrote and that member's
`add_brief_sha256`; a later plan, another brief, or a model below the floor refuses by name.

A judgment member's admission record exists only once `retain` has run after `kill`, so the
member never admits itself before reading. The verifier's and the outcome owner's payload
envelope says so in `native_admission`: the member reads, judges and drafts, leaves its
`## Protected independent admission` fence as `{}` and its `Protected admission` field for the
host, and posts the draft's path, byte count and SHA-256. The host then kills the member, runs
`retain`, and runs the launch's `collect` command: the same invocation with `--collect`. It
checks that the post names the draft's SHA-256, derives the admitted state from the launch's own
collections, and produces the record floored against the launch context. It writes the record
into the fence and the field of `report-admitted.md` beside the draft. That bound report is what
publication stages and gates.
A blocked post, an altered draft, or a record that does not admit refuses publication by name. The
terminal owner already works this way: `terminal --collect` admits after `retain`.

## Install

`./install.sh` links every skill into `~/.gemini/config/skills/<skill>` when `agy` is on `PATH` or
`~/.gemini/config` exists (`SKIP_ANTIGRAVITY=1` skips it); `./uninstall.sh` removes those links.
