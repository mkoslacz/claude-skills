# Documentation integrity

## Heading citations

A citation to a section in another repository document is an exact pair: the
backticked heading includes its visible text and its Markdown level, and the
same paragraph names one relative Markdown target. Write one of the two forms
shown below; the repository-wide integrity test resolves the pair rather than
matching a substring or a line number.

```markdown
`### Exact target heading` in [`relative/path.md`](relative/path.md)
[`relative/path.md`](relative/path.md) (`### Exact target heading`)
```

For a section in the same file, quote the full heading and say `below` or
`above`. Code fences and ordinary backticked values are not citations. If a
target has duplicate heading text, make the surrounding prose point to a unique
heading before relying on it.
