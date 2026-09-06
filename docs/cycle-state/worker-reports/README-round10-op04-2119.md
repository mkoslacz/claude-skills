IMPL-14 (`docs/audits/operator-findings-20260806-2119.md#OP-04`) — the card's own reading,
re-run verbatim from the repository root, 2026-09-06:

```text
python3 -c "import pathlib;ts=[p.name for p in pathlib.Path('tests').glob('test_*.py') if 'prototype-refresh' in p.read_text()];print({'a_test_reads_the_refresh_workflow_template':len(ts)>0,'modules':ts})"
```

Output:

```text
{'a_test_reads_the_refresh_workflow_template': True, 'modules': ['test_design_prototype_stakeholder_loop.py', 'test_prototype_refresh_workflow_contract.py']}
```

This equals the `Value at emission` recorded on the card byte for byte: two modules, in the same
order, `test_prototype_refresh_workflow_contract.py` present as `CLAUDE.md` says it should be
("the first test that ever read it").

**What each module parses:**

- `tests/test_design_prototype_stakeholder_loop.py` reads the template as **raw text** — one
  substring reference at line 40 (`REPOSITORY_ROOT / "design-prototype" / "templates" /
  "prototype-refresh.yml"`) feeding assertions unrelated to the workflow's own structure. This is
  the pre-existing reference OP-04 already knew about; it does not parse YAML and asserts nothing
  about `permissions`, jobs, or the absence of `git push`.
- `tests/test_prototype_refresh_workflow_contract.py` (455 lines, adding commit `16d54ff`,
  `2026-08-06T23:01:26+02:00`) is the module OP-04's finding asked for. Its own module docstring
  states the fact directly: "Before this module nothing in the repository parsed it: the only prior
  reference, `tests/test_design_prototype_stakeholder_loop.py`, read it as text for assertions a
  substring match happens to satisfy." It loads the workflow with `yaml.safe_load` and walks the
  parsed structure — trigger keys (`_trigger_keys`, correcting the PyYAml 1.1 bareword-`on` gotcha),
  per-scope effective permissions across workflow- and job-level blocks including the `write-all` /
  `read-all` shorthand (`_permission_for_scope`, `_effective_permission`), a `GIT_MUTATION` regex
  guarding against a reintroduced `git commit`/`git push`, and a `_FORBIDDEN_PACKAGE_ROOTS` tuple
  (`.git`, `tools`, `node_modules`, `research`, `comments`) that the packaged Pages artifact must
  never include. Two exceptions stay literal substring checks by the module's own stated design —
  the `environment: github-pages` name and the exact include-list entries — because "the literal
  *is* the contract" there.

**Gate run:**

```text
python3 -m unittest tests.test_prototype_refresh_workflow_contract
```

```text
Ran 7 tests in 1.443s

OK
```

Exit 0, 7 tests, all green — the module the finding asked for exists, parses the shipped template
structurally, and passes.
