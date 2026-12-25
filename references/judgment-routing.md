# Coordination and judgment owners

Read when coordinating a cycle or preparing a final action. `runtime-execution.md` owns the
role table, independent judgment floor and model calibration; this procedure adds no routes.

Every `final` action takes the maximum of its task-class/judged route and this runtime floor.
Resolve it with `tools/launch_preconditions.py`'s `resolve_judgment_route`; the existing advisory
table supplies model and effort. These are judgment floors, not implementation Start profiles.
For a planner, run `launch_preconditions.py rung --task-class planning --variant default --runtime claude-code --selectors model,effort`
(Codex: `--runtime codex --selectors model,effort --catalogue <live catalogue>`) and pass its
generated coordinates to the same-family launch. Use `--variant high` for
architecture/security/lifecycle redesign. After the inline check, use `--variant standard` only
for a replan with a nonempty open target set consisting entirely of low-severity IV findings.
Use `--variant default` for all other planning, including initial planning and replans with an
empty target set, any EFF, or any non-low IV.
Verification/outcome keep their generated protected admission routes.

The operator-selected main-session coordinator is exempt from the `coordination` row's minimum,
which binds a delegated coordination child; it may remain on that model, including a newer cheaper
one, and only coordination itself is exempt. Its model is neither a floor nor a default for
children. Resolve every child by task class and pass explicit model and effort when supported. A
newer model's availability alone proves no judgment capability; preserve the calibrated floor
until it is deliberately updated.

Coordination dispatches skills, checks paths and phase-machine results, waits, transports exact
evidence, and commits approved bytes. Planning, scope/DoD interpretation, semantic review,
mutation design, synthesis, gate interpretation and final verdicts belong to a judgment owner in
the same runtime family. The main session may own a non-planning judgment action only when its observed model
and effort meet that action's resolved floor; otherwise launch a role-specific owner. In
`/review-cycle`, always delegate `/impl-guide` planning (initial and every IV/EFF replan) and
`operator-brief` source authoring to a fresh no-history subagent at the resolved `planning` rung
so planning reads never bloat the coordinator's context, even when the main session already meets
that floor (inline planning is permitted only when the runtime cannot spawn subagents). Delegate
the expert stage, not the whole cycle. Missing capability blocks that stage without a cheaper
substitute. Transporting a strong result does not promote subsequent coordination or mechanics.

Give the owner original requirements, exact source paths and code/evidence, including omissions,
failures and conflicting results; a coordinator's summary cannot replace or narrow them. The
owner checks completeness as well as correctness. Return its artifact and verdict unchanged;
semantic amendments return to that owner. An owner's operator-gate question returns verbatim to
the coordinator, which stops and asks the operator. Independent verification retains its
no-history and writer-separation rules. Mechanical test/mutation execution may use an economy runner or script;
the owner designs the discriminating check and interprets its result.

Use existing launch records and reports for actual role/model/effort and cost. No new state store
or global model switch is needed. This policy governs new launches, not historical evidence reads.

## Triage before a plan

Before the planner starts, launch one fresh owner of class `semantic review`, in one run, on the
findings of the plan's own source reports that clear the severity filter and are open as `unplanned`.
Never hand it an outcome the operator asked for, or an `EFF-nn`, which measured a missing effect
already.
An open target `IV-nn` of a replan goes through it too.

```text
<resolved-toolkit>/tools/triage-run.sh --root <repository> --commit <HEAD> --model <resolved model> --effort <resolved effort> --out <new evidence directory> --ref <report path#ID> [--ref ...] [--traces <file or directory>]
```

`--traces` names places, never conclusions: logs, stored data and settings that Git does not hold.
The script refuses where its sandbox is missing. When it refuses or may not start, give
`references/finding-triage.md` to an ordinary no-history agent and forbid trials: what needs one stays
`repair`. The prompt was examined with trials, so that route rejects less.

A second model reads the `known limitation` rows before the planner starts or the operator is asked:

- **Rows of a review**, while the agent is a pilot: once. A row it refutes with evidence goes back to
  the agent, which issues its table again.
- **`IV-nn` rows, always:** a fresh no-history reader of the same class, from the other model family.
  It answers one question: do ordinary actions lead to this effect, also by another way than the
  finding describes? A row for which it shows a way that it ran is `repair`, without an arbiter; so is
  one whose way it could not run for want of a trial. Without such a reader every `IV-nn` row is
  `repair`: a missing reader never lets a rejection through.

After a Claude agent that reader is Codex, on the same copy, whose path the script prints. Take the
binary and the catalogue from `launch_preconditions.py codex-preflight` and the pair from `rung` for
this class; `tools/codex exec` serves only writers, probes and protected verifiers.

```text
<binary> exec --cd <triage copy>/repo --ignore-user-config --model <model> -c model_reasoning_effort=<effort> -c web_search=disabled --sandbox read-only --output-last-message <answer file> - < <question file>
```

The question file holds the question above, the path of the copy's `findings.md` and the rows to read.
The script's sandbox cannot start inside this one, so the reader runs no `probe` and no trial that
writes, and it is told to open nothing outside the copy. After a Codex agent, an ordinary Claude agent
reads under the same limits.

Give the planner the table unchanged. Below it goes one line per `IV-nn` row the second reader read:
the finding, both verdicts and the way it ran. Where they differ, its `repair` counts.

## Native protected launch inputs

The selected call names its runtime (or uses `execution_context.execution_runtime`); Codex also
names its live native/CLI capability file as `catalogue` on that call or execution context.
Preflight checks the explicit pair against independent judgment routing before launch.
The existing protected envelope carries any stronger judged tier/profile; transport and historical
receipt validation remain separate from this current-launch policy.
