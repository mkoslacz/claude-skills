IMPL-9 (`docs/audits/outcome-review-operator-findings-20260905-1922-delegation-routing-and-admission-coverage-20260905-2357.md#EFF-01`) —
one more read of the `EFF-01` row's own `Read how` cell, run verbatim from the repository root,
2026-09-06.

Command:

```text
python3 -c "import pathlib,sys;sys.path.insert(0,'references');import finding_guard as G;from markdown_it import MarkdownIt;p=pathlib.Path('docs/audits/operator-findings-20260905-1922-delegation-routing-and-admission-coverage.md');t=p.read_text();md=MarkdownIt('commonmark').enable('table');cells=[x.content for x in md.parse('## Expected effects'+t.split('## Expected effects')[1].split('## Execution preview')[0]) if x.type=='inline'];i=[n for n,c in enumerate(cells) if c.count('#OP-05')][0];print({'op05_rendered_value_at_emission':cells[i+3],'guard_report_errors':G.parse_artifact(pathlib.Path('.'),p).errors})"
```

Output:

```text
{'op05_rendered_value_at_emission': 'prior to)[^.]{0,80}(launch', 'guard_report_errors': []}
```

This equals the recorded `Value at emission` in
`docs/audits/outcome-review-operator-findings-20260905-1922-delegation-routing-and-admission-coverage-20260905-2357.md#EFF-01`
byte for byte. The ref stays open at `⚠️ med.`; the verifier re-runs this cell and closes it on the
union — this file is the reading, not the closure.
