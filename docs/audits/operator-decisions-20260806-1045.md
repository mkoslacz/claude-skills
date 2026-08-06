# Operator decision — a guard whose shape is weaker than its DoD asked, over a property already measured true

*claude-skills v6.0.1*

`docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-0935.md#IV-05`
says that `IMPL-11`'s second DoD bullet prescribed a test driving a delivery through an
overview-mounted layer "with a store that records every write", asserting the count is `0`, and that
the shipped guard instead asserts `renderDetached` and `positionPins` were never called.

Both halves of that are true. What matters for the decision is what the same verification did next:
it **built the recording store and measured the property itself** — `0` writes on an overview mount
against `3` on a screen mount. So the finding does not report a defect in the artifact. It reports
that a guard proves the right thing by a proxy rather than directly.

The proxy's actual gap is narrow and nameable: it covers orphan writes issued from inside
`renderThreads`, and would pass an orphan write added somewhere else. There is no such call site —
`grep -n "privateOrphanUpdate" design-prototype/templates/proto-comments.js` returns two, both inside
`renderThreads` — so the coverage being bought is coverage of code that does not exist. That is the
line between a guard that is too weak and a guard that is merely indirect, and this one is on the
indirect side.

The rejection is recorded rather than left silent because the next round would otherwise re-read
`IV-05` as open work and spend a card on it. `Revisit when` is what makes that safe: the moment the
gap stops being hypothetical, the finding comes back.

This decision closes work no active guide plans —
`docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-0935-impl-guide-20260806-1025.md`
deliberately omits `IV-05` and says so in its own text, so no card is being overridden here.

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when |
|---|---|---|---|---|
| `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-0935.md#IV-05` | rejected | Mateusz Koślacz | The property the DoD cares about is measured true, by the verification that raised this: a real recording store issued `0` orphan writes on an overview mount against `3` on a screen mount. What the finding reports is that the shipped guard reaches that conclusion through a proxy — `renderDetached` and `positionPins` were not called — rather than by counting writes. The proxy's gap is that an orphan write issued outside `renderThreads` would pass it, and there is no such call site: both `privateOrphanUpdate` calls in `design-prototype/templates/proto-comments.js` are inside it. Rewriting the guard would buy coverage of code that does not exist, and the round already carries six findings whose defects are real. | A `privateOrphanUpdate` call site appears in `design-prototype/templates/proto-comments.js` outside `renderThreads`, or any other store write becomes reachable from a mount carrying `overview: true` — at that point the proxy stops implying the property and the direct assertion is owed. |

## Handoff
- Source: `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-0935.md#IV-05`
- Scope: `docs/impl-guides/operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-0935.md#IV-05`
- State: `reviewed`
- Evidence: `uncommitted` — the property re-measured with a recording store in the `…-1005` verification round (0 writes on an overview mount, 3 on a screen mount); `grep -n "privateOrphanUpdate" design-prototype/templates/proto-comments.js` → 2 call sites, both inside `renderThreads`
- Next: `none`
