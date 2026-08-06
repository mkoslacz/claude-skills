# Operator findings — the two review pages a reviewer could read but not comment on

**Toolkit version:** 6.0.1
**Generated:** 2026-08-06 12:38
**Source:** operator request (working session, 2026-08-06)
**Artifacts under review:** `design-prototype/templates/` and `design-prototype/SKILL.md` at `2d39e38`

The comment layer answers "what is wrong with this element" on every screen. The round that
shipped `changelog.html` and `usecases.html` gave a reviewer two more surfaces to have an opinion
about — a use case's rules, a round's reasoning — and no way to record one on either. The operator
asked for that, and the three rows below are what stood between the request and a working layer.

`OP-03` is the one that matters for whether the feature survives contact with the workflow: both
pages are **regenerated**, so an anchor derived from position is guaranteed to detach.

## Findings

| ID | Severity | Subject | Finding |
|----|----------|---------|---------|
| OP-01 | ⚠️ med. | `templates/changelog.html`, `templates/usecases.html` | Neither page loads the comment layer at all — `grep -c "proto-comments" templates/changelog.html templates/usecases.html` → `0` each. A reviewer reading a use case's rules or a round's reasoning has no way to record an opinion where the opinion belongs; the only comment surface is a screen. Loading it is not by itself enough: both pages build their content from a sibling JSON file **after** load, so a layer mounted at load time sweeps a document with no entries in it, finds every stored anchor unresolvable, takes the detached branch and writes `orphaned: true` for each thread — the reviewer's comments would detach themselves on every visit, and the store would record it. |
| OP-02 | ⚠️ med. | `templates/proto-comments.js` | `selectorFor()` falls straight from "no `data-c`, no `id`" to `nthPath(element)`, a positional selector. On a screen that is acceptable — the markup is hand-written and stable. On a page rendered from data it is not: a click on the text inside an entry resolves to a path through generated siblings. The layer has no notion of "the element the reviewer meant" beyond the exact node under the cursor. |
| OP-03 | ⚠️ med. | `templates/changelog.html`, `templates/usecases.html` | Neither generated entry carries a stable identifier. `changelog.json` is rebuilt by `node tools/build-changelog.js` on every commit and `usecases.built.json` by `node tools/build-usecases.js`, so an entry's position among its siblings is the one property certain to change between visits, while its commit sha and its declared use-case id never do. `grep -c "data-c" templates/changelog.html templates/usecases.html` → `0` each: nothing in either file offers the anchor resolver anything but position. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260806-1238.md#OP-01` | whether a review page mounts the comment layer, and whether it does so after its own render | `grep -c "proto-comments" design-prototype/templates/changelog.html design-prototype/templates/usecases.html`, then `grep -c "then(startComments)"` on each | `0` and `0` for both files — the layer is absent, so the ordering question does not yet arise |
| `docs/audits/operator-findings-20260806-1238.md#OP-02` | the selector a click inside a marked block produces | build a marked block with a child, call `anchorFor(child, event, {})`, read `.selector` and `.selectorKind` | a positional `nthPath` of kind `path`, not the block's `[data-c="…"]` |
| `docs/audits/operator-findings-20260806-1238.md#OP-03` | stable per-entry anchors in the generated pages | `grep -c "data-c" design-prototype/templates/changelog.html design-prototype/templates/usecases.html` | `0` in both, against 1 rebuild of each file per commit |

## Handoff
- Source: `operator request`
- Scope: `OP-01, OP-02, OP-03`
- State: `reviewed`
- Evidence: `uncommitted` — measured against `2d39e38`; `OP-02` driven through the template in a `node:vm` harness, `OP-01` and `OP-03` by grep against the named files
- Next: `/impl-guide docs/audits/operator-findings-20260806-1238.md`
