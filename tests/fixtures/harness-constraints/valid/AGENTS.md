# Foreign verifier fixture

## Harness constraints

| Constraint | Exact refusal evidence | Safe route / limit | Revisit condition |
|---|---|---|---|
| managed-probe | The managed-probe runner records a refusal when the target resource limit is unavailable. | Use the installed toolkit `run-probes` route; otherwise stop before probe allocation. | Revisit when the target's resource limit or platform capability changes. |
