# R5-node-runtime — repair round 1

- Guide: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md`
- Verification consumed: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md`
- Base: `51ef0356816d40529305eb813971adf33ca52c94`
- Repair commit: `fa5a7f4825fd689d3278f8949fd5ad563211b1b6` (worktree branch `worktree-wf_9c42ab6d-952-5`)
- Cards: `IMPL-29`

## IMPL-29 — Split the Node runtime floor from the coverage measurement contract

### The bullet that was unmet

DoD 3: **"No identifier in the changed code encodes a version number in its name"** — recorded
NOT MET in the verification (`…-verify-report-20260903-2044.md:2529-2537`):
`tests/node_runtime.py:125` still defined `resolve_node_22 = resolve_supported_node`, with two
live callers (`tests/test_design_prototype_product_contract.py:10,32` and
`tests/test_prototype_delivery_handoff_contract.py:11,485`). The card's step 2 says "rename it so
it does not, and update every caller"; the previous implementation kept the alias with a comment
arguing the two caller modules sat outside the card's declared file scope.

DoD 8 (`npm run test` / `test:coverage` / `lint` / `format:check` on the coverage major) was
recorded **NOT MEASURED**, not failed — sweep-owned, host default `node` is v26.0.0 and the
coverage major is 22. It is unchanged by this repair and I make no claim about it. The other six
bullets were `verified` and are untouched.

### What I changed

1. `tests/node_runtime.py` — deleted the `resolve_node_22` alias and the comment block that
   deferred the caller rename. Nothing else in the module moved: the constants, the frozenset,
   the parser, the fail/skip branches and both named codes are byte-identical.
2. `tests/test_design_prototype_product_contract.py` — `resolve_node_22` → `resolve_supported_node`
   at the import (`:10`) and the call (`:32`).
3. `tests/test_prototype_delivery_handoff_contract.py` — same rename at `:11` and `:485`.
4. `tests/test_node_runtime_contract.py` — added `resolver_identifiers()` (AST walk over
   `tests/node_runtime.py` collecting every bound name: `Assign` targets, `def`/`class` names,
   parameters, import aliases) and one test,
   `ResolverNamingTests.test_no_defined_identifier_carries_a_version_number`, asserting no such
   identifier carries a digit. This is the reader for DoD 3, which until now was held only by
   inspection.

Both ends are covered by construction: a caller can only import a name `node_runtime` exports —
the pre-existing `NodeShellOutSitesTests.test_neither_module_contains_a_bare_node_argv_literal`
resolves the imported name with `getattr(node_runtime, name)` — and the new test forbids that
module from defining a digit-bearing name at all.

### Interpretation recorded (Think Before Coding)

The guard is scoped to `tests/node_runtime.py`, the resolver module the card's step 2 names
("Its resolver name encodes a version"). It deliberately does **not** sweep
`tests/test_node_runtime_contract.py`, where `HOMEBREW_NODE_22_PATH` and
`test_markdown_toolkit_pins_node_22` / `test_prototype_tools_still_pins_node_22` name, in order,
the forbidden Homebrew path literal `/opt/homebrew/opt/node@22` and the two CI pins DoD bullet 5
requires to stay at `22`. Renaming those would either make them less accurate or touch pins the
card explicitly orders left alone. The verification measured DoD 3 against `resolve_node_22` alone
and recorded the related edge case ("no literal `22` restated as the supported-set contents") as
already met, so this is the reading its own measurement supports.

One prose mention of `resolve_node_22` remains, inside the `resolver_identifiers()` docstring that
explains why the guard exists. It is a string literal, not an identifier; the AST reader that
enforces the bullet does not see it.

### Mutations applied, and the measured reddened sets

Command for every row: `python3 -m unittest tests.test_node_runtime_contract`
(24 tests at this tree state; baseline `Ran 24 tests in 0.219s OK`, exit 0).

| # | Byte-exact mutation | Measured red set |
|---|---|---|
| 1 | `tests/node_runtime.py`: append `resolve_node_22 = resolve_supported_node` (the exact alias this repair deleted) | `ResolverNamingTests.test_no_defined_identifier_carries_a_version_number` — **1 of 24**, exit 1. Message: `Lists differ: ['resolve_node_22'] != []` |
| 2 | `tests/test_design_prototype_product_contract.py`: both `resolve_supported_node` occurrences → `resolve_node_22` (the pre-repair caller state) | `NodeShellOutSitesTests.test_neither_module_contains_a_bare_node_argv_literal` (subTest `module='test_design_prototype_product_contract.py'`) — **1 of 24**, exit 1; and the caller module itself: `python3 -m unittest tests.test_design_prototype_product_contract` → `Ran 1 test … FAILED (errors=1)` (ImportError, the name no longer exists) |

Neither is a green control: both mutations are the exact regression the bullet forbids and both
reddened a named test.

### Restore proof

Post-repair digests, taken before mutation 2 and re-taken after restore, byte-identical
(`diff` of the two digest files was empty — `RESTORE BYTE-IDENTICAL`):

```
2c8dc0b5b41b08b0d0ff51418741ac06498de397177a0d72efa41e62fa9c78ef  tests/node_runtime.py
7195967ef0b4d4bac2ab4ff33cb483b691fe38dc91dda68a4a56b25bedb79977  tests/test_node_runtime_contract.py
1230663aa4cf908df22ef9cfc8eaba7c3ea1ca8512da994b1e0a4a7c7f6d6c7b  tests/test_design_prototype_product_contract.py
d2da4609ce5e01f39bded3c1f23ca5a31719608fdf2112fb1afdc4eb16b1a2dd  tests/test_prototype_delivery_handoff_contract.py
```

Mutation 1's restore is worth naming: `git checkout -- tests/node_runtime.py` restores the file to
**HEAD**, which still carried the alias — it reverted the repair, not the mutation. The deletion
was re-applied from the same exact old-block match and re-verified before mutation 2 ran. On a
dirty-card repair, `git checkout --` is not a restore.

### Final state, run once each

- `python3 -m unittest tests.test_node_runtime_contract` → `Ran 24 tests in 0.134s OK`, exit 0
- `python3 -m unittest tests.test_design_prototype_product_contract
  tests.test_prototype_delivery_handoff_contract` → `Ran 24 tests in 6.497s OK`, exit 0
  (host `node --version` = `v26.0.0`, inside the supported set, so both modules really shelled out)
- `python3 -m ruff format --check <the four files>` → `4 files already formatted`, exit 0
- `python3 -m ruff check <the four files>` → `All checks passed!`, exit 0
- `python3 -m mypy` → `Success: no issues found in 17 source files`, exit 0

Not run, by instruction: `tools/concurrent_test_run.py` and the coverage floors.

### Card observable, re-read after the change

```
$ python3 -c "…engines / REQUIRED_NODE_MAJOR reader, verbatim from the card…"
{'engines': '>=22', 'engines_accepts': [22, 24, 26], 'gate_accepts': [22, 24, 26]}
$ python3 -c "from tests.node_runtime import SUPPORTED_NODE_MAJORS; print(sorted(SUPPORTED_NODE_MAJORS))"
[22, 24, 26]
```

Reader and resolver agree, so DoD 1 is unchanged by this repair. No live caller of
`resolve_node_22` remains outside `docs/`.
