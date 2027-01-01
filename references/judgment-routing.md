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

Coordination dispatches skills, checks paths and cycle readings, waits, transports exact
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
findings of the plan's own source reports that clear the severity filter and are open as `unplanned`,
or as a `known limitation` of an earlier cycle; a replan's target `IV-nn` included, unless its `Reach:` is
`pipeline`. Leave out outcomes the operator asked for, the rest of a `narrowed` finding, which the
operator already answered, and every `EFF-nn`. Commit the source reports
first: the script reads one commit. Its `--model` is a Claude model.
What `known limitation` does, and how the operator restores a finding:
`references/review-lifecycle.md` → `## Finding decisions`.

```text
<resolved-toolkit>/tools/triage-run.sh --root <repository> --commit <HEAD> --model <model> --effort <effort> --out <new directory> --ref <report path#ID> [--ref ...] [--traces <file or directory>] [--limits <file>]
```

`--limits` is the operator's bans and limits for this run, which the agent gets word for word; without it
the script takes the repository's `.plumbrule/limits.md`, when there is one
(`references/runtime-execution.md` → **Operator limits.**).
`--traces` names places, never conclusions: logs, stored data and settings that Git does not hold.
When the script refuses or may not start, give `references/finding-triage.md` to an ordinary no-history
agent and forbid trials: what needs one stays `repair`. Then there is no copy and no `second-reader`, so
no second reading: every rejected finding goes back to `repair`, as without a second model.

A second model, of the other family, reads the `known limitation` rows once, before the planner starts or
the operator is asked. Fill `references/triage-second-reader.md` with the paths of the printed copy and
add those rows. After a Claude agent that reader is Codex. The first command takes a Codex pair of
`references/runtime-execution.md` → `### Advisory calibration` and prints the `binary`; the second prints
the `model` and `effort` for the third. `tools/codex exec` refuses this class.

```text
python3 <resolved-toolkit>/tools/launch_preconditions.py codex-preflight --model <model> --effort <effort> > <catalogue>
python3 <resolved-toolkit>/tools/launch_preconditions.py rung --task-class "semantic review" --runtime codex --selectors model,effort --catalogue <catalogue>
<triage copy>/second-reader <binary> <model> <effort> <answer file> < <filled question>
```

Its commands read the copy and the system's tools, write nothing and have no network; it runs no `probe`.
After a Codex agent a Claude agent reads, without this fence: add "Open nothing outside {copy}." to the
question.

The rows it disputes go back through the same script. Its `--traces` then add what the reader ran and what
it saw, never its verdict or that a reader exists. This second table is final for those rows. Without a
second model, every `known limitation` row becomes `repair`: a machine without Codex gets more repairs.

The guide names each of these rows on one line between the two tables. `finding_guard.py check` refuses a
new guide that rejects something and has no such line, two of them, one in another shape or one that
leaves out a rejected row. A row counts as judged again only when the line lists it under `repair`.
A missing model is `no second model`, an empty list `none`. Where two source reports share an ID, write
the exact `path#ID`:

```text
**Second reading:** <model>; agrees: <ID>, <ID>; repair: <ID>
```

Once the guide is committed, the coordinator removes each copy by the path the script printed.
Known limitation: the agent tends to reject a finding about an ordinary edit of a template that no test
guards.

After implementation verification confirms every card, the closing second reader uses
`references/second-model.md` for one regression pass by the other model family.

## Native protected launch inputs

The selected call names its runtime (or uses `execution_context.execution_runtime`); Codex also
names its live native/CLI capability file as `catalogue` on that call or execution context.
Preflight checks the explicit pair against independent judgment routing before launch.
The existing protected envelope carries any stronger judged tier/profile; transport and historical
receipt validation remain separate from this current-launch policy.
