# design-prototype — the review pages and their discussion layer

On-demand companion to `design-prototype/SKILL.md`. It holds the contract for the
reviewer-facing pages the hub links — `changelog.html`, `usecases.html`,
`comments.html` — and for the inline-discussion module the first two mount. The
build spine, the phases and the gotchas stay in `SKILL.md`; nothing here is
needed by a run that builds none of these pages.

Every page here is **opt-in and paired with a data source**: `changelog.html` with
`changelog.json`, `usecases.html` with `usecases.built.json`, `comments.html` with
a configured comment layer. PHASE 0's contract-gap inventory counts a page as
present only together with its data source, and an absent opt-in is not a gap.

---

## Shared chrome

All three come from the templates of those names over the shared
`templates/proto-review.css` — one back-link, one nav strip, one look.

They are **pages, not panel sheets**. A sheet previews the newest few entries in
the screen you are already on; a page carries all of them for someone who came to
read. So each sheet links to its page **beside** the sheet, where the link
survives every redraw and failure path.

All three read a sibling file, which `file://` forbids, so each says so *before*
it fetches — the boot line stamps `data-origin="file"`, `.rp-file-note` and
`.rp-needs-url` do the rest. The screens themselves still open from `file://`.

`usecases.html` is the reviewer-facing page over the same `usecases.built.json`
payload the panel's use-case sheet reads: every declared case with its story,
rules, resolved state, per-screen deep links and its capture, then the complete
state reference. It **cites** `docs/usecases.md` rather than restating it — two
documents that repeat each other diverge by the second round, and only one of
them is generated.

---

## Inline discussion on the changelog and use-case pages

`templates/proto-discussion.js` and `templates/proto-discussion.css` are the
**inline-discussion module**: a second presentation over the comment layer's own
data, for pages that are documents rather than screens. On a document a
reviewer's opinion is about an *entry* — this round, that use case — not about a
point on a picture, so the thread belongs under the entry where it is read. No
pins, no pointing, no popover.

The module owns no store, no auth and no configuration. Everything it writes goes
through `protoComments`' own seam (`threadsAt`, `loadDetail`, `startThread`,
`replyTo`, `resolveThread`), so one prototype has exactly one comment backend, one
signed-in reviewer and one set of threads — the same ones `comments.html` lists
and the same ones a `#c=` deep link opens.

### Mounting it

```js
protoComments
  .init({ overview: true })
  .then(function (layer) {
    if (layer) protoDiscussion.mount(layer);
  });
```

- **`mount(layer)` takes the elements carrying `data-c`.** It sweeps the document
  for `[data-c]` and attaches one thread section under each marked element; with
  no marked element it mounts nothing and returns `null`. A click inside a marked
  block anchors to the block.
- **The layer is started `overview: true` beside it.** These pages draw no pins,
  and the flag stops the layer building pin chrome it would never use. Hiding that
  chrome in CSS is not the same thing: a pin that fails to place writes
  `orphaned: true`, so a read-only page would issue a write.
- **Start the layer *after* the render.** A layer that sweeps an empty document
  marks every stored thread orphaned, and the reviewer's comments detach
  themselves on every visit. Starting after the render is the whole mechanism;
  there is no second one to keep in step with it.
- Absent configuration and `file://` stay silent no-ops inside `init()`: the page
  remains a readable document either way, exactly as the screens do.

### `data-c` comes from the data, never from the position

Anchor each entry with a `data-c` **taken from the data**: `changelog.html` marks
each card with `'cl-' + entry.sha`, `usecases.html` marks each item with
`'uc-' + usecase.id`, and `comments.html` marks each row with
`'th-' + thread.id`. Never derive it from the entry's position, because every one
of these pages is regenerated from its data source on every round — a positional
identity is a comment with an expiry date, and it breaks silently: the thread is
not lost, it simply reappears under the wrong entry or as an orphan.

---

## The comment overview page

`comments.html`, from `templates/comments.html`: every thread in one place,
grouped by page, filtered open/resolved, each linking to its pin. It answers the
question a workshop round opens with, which no single screen can.

It goes through the same `protoComments.init()` — **never a second backend
client**, because two clients mean two auth states and the reviewer gets to watch
them disagree — and passes `overview: true`, for the same reason the document
pages do.

**Two link kinds, and they must not share a base.** `pageBase()`/`deepLink()`
resolve against the origin the reviewer is on, and every in-page consumer takes
them: `history.replaceState`, `location.assign`, the `needsRestore` comparison,
and any `<a href>` a reviewer clicks, the overview's rows included.
`shareBase()`/`shareLink()` resolve against the configured `prototypeUrl` and are
for a link pasted elsewhere, nothing more.

**A DoD bullet phrased as a universal over a queried set must also assert the set
is non-empty, because the empty set satisfies every universal** — this page's
rendered card is `.rp-card`, not `.cm-thread`, and
`document.querySelectorAll('.cm-thread a')` against it returns an empty NodeList
that vacuously passes "every link is same-origin" on a page that rendered nothing
at all.
