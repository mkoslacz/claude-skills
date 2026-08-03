# SKILL.md byte budget

`SKILL.md` is paid at invocation, so measure its raw UTF-8 size with:

```bash
python3 tools/skill_payload_budget.py
```

The default target is 30,000 bytes and the hard cap is 50,000 bytes. A skill above the target
should justify the extra instruction cost through unique behavior. A skill above the cap fails CI.
There are no waivers or transition manifests.

When a multi-area review grows, keep the procedure, safety rules, area index, and output contract
in `SKILL.md`; move detailed checklists to contiguous on-demand files named
`references/{skill}-areas-{NN}-{NN}.md`. The skill reads only the ranges needed for the invocation.

The checker intentionally measures the guaranteed skill body, not a fictional compiled payload.
For dynamically loaded references or worker prompts, inspect what the invocation actually reads or
dispatches. Add machinery only if measured failures show raw bytes are an insufficient signal.
