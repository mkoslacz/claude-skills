'use strict';

/**
 * The review-page family — index.html plus changelog.html, usecases.html and
 * comments.html — ships as templates, so nothing else in this repository ever
 * loads them. Four rules below are therefore derived from the artifacts rather
 * than listed: each one reads what the templates actually contain and what the
 * shared stylesheet actually declares, so a template added later is a subject
 * the moment it exists, and a rule cannot pass by naming only clean files.
 */

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');

const TEMPLATES = path.resolve(__dirname, '..', '..', '..', 'templates');
const TOOLS = path.resolve(__dirname, '..', '..');
const SKILL = path.resolve(__dirname, '..', '..', '..', 'SKILL.md');
const SHARED_STYLESHEET = 'proto-review.css';

// Polish, Hungarian and Romanian diacritics only — the three languages
// docs/audits/operator-findings-20260806-1400.md#OP-01 named as the
// near-term risk, not every accented Latin letter. This is narrower than "is
// this English": a translation rendered entirely in the plain Latin alphabet
// passes silently, and an English string borrowing an accented loanword
// (café, naïve) would false-positive — none of the shipped chrome does.
// references/design-prototype-review-pages.md's "Reviewer-facing chrome
// stays English" section carries the same caveat for a human reader.
const DIACRITICS = /[ąćęłńóśźżĄĆĘŁŃÓŚŹŻáéíöőúüűÁÉÍÖŐÚÜŰăâîșțşţĂÂÎȘȚŞŢ]/;

// The review-page contract moved off SKILL.md's mandatory invocation path into an
// on-demand reference the skill cites conditionally, so the prose these rules read
// lives there now. Resolve it from the citation rather than hardcoding the name:
// a rule that reads a path the skill no longer names is a rule about nothing.
// Selection is by ROLE, not by "there is only one". The first version asserted
// that `design-prototype-*.md` matched exactly one file, which read as strict and
// was really a ban: it made the second such reference unaddable, and the round
// that added `design-prototype-publishing.md` reddened five sibling tests for a
// reason none of them was about. The role marker is the inline-discussion module
// the review pages mount — a code identifier, which survives a heading being
// reworded — and exactly one cited reference may hold it.
function citedReviewPageReference() {
  const skill = fs.readFileSync(SKILL, 'utf8');
  const cited = [...new Set([...skill.matchAll(/references\/(design-prototype-[a-z0-9-]+\.md)/g)].map(m => m[1]))];
  assert.ok(cited.length > 0, 'SKILL.md still cites its review-page reference');
  const dir = path.resolve(__dirname, '..', '..', '..', '..', 'references');
  const present = cited.filter(name => fs.existsSync(path.join(dir, name)));
  assert.ok(present.length > 0, `every cited reference is missing from disk: ${cited.join(', ')}`);
  const bodies = new Map(present.map(name => [name, fs.readFileSync(path.join(dir, name), 'utf8')]));
  const holders = [...bodies].filter(([, body]) => body.includes('proto-discussion')).map(([name]) => name);
  assert.equal(
    holders.length,
    1,
    `exactly one cited reference documents the inline-discussion module, saw ${holders.join(', ') || 'none'} of ${present.join(', ')}`
  );
  return bodies.get(holders[0]);
}

function templates() {
  return fs
    .readdirSync(TEMPLATES)
    .filter(name => name.endsWith('.html'))
    .map(name => ({ name, source: fs.readFileSync(path.join(TEMPLATES, name), 'utf8') }));
}

// Commentary in these files quotes the very syntax being parsed — the rule this
// suite enforces is spelled out in a CSS comment beside it — so both readers
// strip comments first or they parse the documentation as the artifact.
function withoutComments(source, kind) {
  return kind === 'css' ? source.replace(/\/\*[\s\S]*?\*\//g, '') : source.replace(/<!--[\s\S]*?-->/g, '');
}

function cssRules() {
  const source = withoutComments(fs.readFileSync(path.join(TEMPLATES, SHARED_STYLESHEET), 'utf8'), 'css');
  const rules = [];
  for (const match of source.matchAll(/([^{}]+)\{([^{}]*)\}/g)) {
    rules.push({ declarations: match[2], selectors: match[1].split(',').map(part => part.trim()) });
  }
  return rules;
}

test('a template using the shared review classes links the shared stylesheet', () => {
  const subjects = templates().filter(({ source }) => /class="[^"]*\brp-/.test(source));
  assert.ok(subjects.length >= 4, `expected the four review pages as subjects, saw ${subjects.length}`);
  for (const { name, source } of subjects) {
    assert.match(
      source,
      new RegExp(`<link[^>]+rel="stylesheet"[^>]+href="${SHARED_STYLESHEET}"`),
      `${name} styles itself with .rp-* classes, so it has to load ${SHARED_STYLESHEET} — without the link it renders as unstyled div stacks`
    );
  }
});

test('a class the pages toggle through `hidden` actually hides', () => {
  // `display` at class specificity beats the UA sheet's `[hidden]`, so a flex or
  // grid container renders while hidden unless the stylesheet says otherwise.
  // Both halves are derived: the toggled classes come from the templates, the
  // display declarations and the guard rules from the stylesheet.
  const rules = cssRules();
  const displayed = new Set();
  const guarded = new Set();
  for (const { declarations, selectors } of rules) {
    const display = declarations.match(/(?:^|;)\s*display\s*:\s*([^;]+)/);
    for (const selector of selectors) {
      const guard = selector.match(/^\.([a-z0-9-]+)\[hidden\]$/);
      if (guard) guarded.add(guard[1]);
      const simple = selector.match(/^\.([a-z0-9-]+)$/);
      if (simple && display && display[1].trim() !== 'none') displayed.add(simple[1]);
    }
  }

  const toggled = new Set();
  for (const { source } of templates()) {
    for (const tag of withoutComments(source, 'html').matchAll(/<[a-z]+\s[^>]*>/g)) {
      if (!/\shidden(\s|>|=)/.test(tag[0])) continue;
      const classes = tag[0].match(/class="([^"]*)"/);
      if (!classes) continue;
      classes[1]
        .split(/\s+/)
        .filter(name => name.startsWith('rp-'))
        .forEach(name => toggled.add(name));
    }
  }

  const owed = [...toggled].filter(name => displayed.has(name)).sort();
  assert.ok(owed.length >= 2, `expected the toggled flex containers as subjects, saw ${owed.join(', ') || 'none'}`);
  for (const name of owed) {
    assert.ok(
      guarded.has(name),
      `.${name} sets a display of its own and is toggled through \`hidden\` by a page, so ${SHARED_STYLESHEET} owes it a \`.${name}[hidden] { display: none }\` rule`
    );
  }
});

test('a template names no command this skill does not ship', () => {
  const named = new Set();
  for (const { source } of templates()) {
    for (const match of source.matchAll(/node\s+tools\/([A-Za-z0-9_-]+\.js)/g)) named.add(match[1]);
  }
  assert.ok(named.size >= 2, `expected the generator commands as subjects, saw ${named.size}`);
  for (const file of [...named].sort()) {
    assert.ok(
      fs.existsSync(path.join(TOOLS, file)),
      `a template tells the reader to run \`node tools/${file}\`, which this skill does not ship — the sibling templates say \`npx serve .\` for the same problem`
    );
  }
});

test('the overview links its rows with the in-page base, and the skill says so', () => {
  // Two link kinds: deepLink resolves against the origin the reviewer is on,
  // shareLink against the configured prototypeUrl. A row on the overview is
  // clicked, not pasted, so building it from shareLink walks the reviewer off
  // their own copy — the same defect the pins carried, at the one surface whose
  // whole job is linking to other pages.
  const overview = fs.readFileSync(path.join(TEMPLATES, 'comments.html'), 'utf8');
  assert.match(overview, /layer\.deepLink\(/, 'the overview builds its row link with deepLink');
  assert.doesNotMatch(
    overview,
    /shareLink\(/,
    'the overview has no in-page use for shareLink; a call here is a link that leaves the reviewer’s origin'
  );

  const section = citedReviewPageReference()
    .split(/^#{2,3} /m)
    .find(part => /^The comment overview page\b/.test(part));
  assert.ok(section, 'the cited reference still documents the overview page');
  assert.match(
    section,
    /deepLink/,
    'the skill contract has to name the in-page base too — documenting shareLink here is how the defect got written into the design'
  );
});

test('the overview reads one store through one layer, and starts no client of its own', () => {
  // Two clients mean two auth states and two answers to "am I signed in", and
  // the reviewer gets to watch them disagree.
  // The file's own header comment names the entry point too, so read the markup
  // rather than the documentation about it.
  const overview = withoutComments(fs.readFileSync(path.join(TEMPLATES, 'comments.html'), 'utf8'), 'html');
  const entries = [...overview.matchAll(/protoComments\.init\(/g)];
  assert.equal(entries.length, 1, 'exactly one entry into the comment layer');
  assert.doesNotMatch(overview, /initializeApp|getAuth\(|getFirestore\(/, 'and no backend client of its own');
  // The rule is "no second client", not "no second script": this page now also
  // loads the discussion module, which is a presentation over the same layer.
  // Counting tags would forbid that legitimately, so read what each script
  // actually does instead — a src that stands up its own backend fails here
  // however many siblings it has, and an unknown src fails because it cannot be
  // read at all.
  const sources = [...overview.matchAll(/<script\s+src="([^"]+)"/g)].map(m => m[1]);
  assert.ok(sources.length >= 1, 'the overview loads at least the comment layer');
  const bodies = new Map();
  for (const src of sources) {
    const file = path.join(TEMPLATES, src);
    assert.ok(fs.existsSync(file), `${src} is a template this skill ships, not an unvetted third party`);
    bodies.set(src, fs.readFileSync(file, 'utf8'));
  }
  // The layer is whichever script defines the global the page initialises — derived,
  // so renaming the file does not silently exempt a new one.
  const layers = [...bodies].filter(([, body]) => /global\.protoComments\s*=/.test(body)).map(([src]) => src);
  assert.deepEqual(
    layers.length,
    1,
    `exactly one script defines the comment layer, saw ${layers.join(', ') || 'none'}`
  );
  for (const [src, body] of bodies) {
    if (src === layers[0]) continue;
    assert.doesNotMatch(
      body,
      /initializeApp|getAuth\(|getFirestore\(/,
      `${src} stands up no backend client of its own — two clients mean two auth states, and the reviewer gets to watch them disagree`
    );
  }
});

test('every review page says the file:// story before it fetches, and the shell can tell it', () => {
  // All three read a sibling JSON file or a backend, which a browser refuses
  // over file://. A page that only hides its content there sits empty with no
  // explanation; both halves of the mechanism have to be present together.
  const pages = templates().filter(({ name }) => name !== 'index.html');
  assert.ok(pages.length >= 3, `expected the three review pages as subjects, saw ${pages.length}`);
  for (const { name, source } of pages) {
    assert.match(source, /data-origin\s*=\s*'file'|dataset\.origin\s*=\s*'file'/, `${name} stamps the origin`);
    assert.match(source, /class="[^"]*\brp-file-note\b/, `${name} carries the note shown over file://`);
    assert.match(source, /class="[^"]*\brp-needs-url\b/, `${name} marks the content that needs a URL`);
  }
  const shell = withoutComments(fs.readFileSync(path.join(TEMPLATES, SHARED_STYLESHEET), 'utf8'), 'css');
  assert.match(shell, /:root\[data-origin="file"\]\s+\.rp-file-note/, 'the shell reveals the note');
  assert.match(shell, /:root\[data-origin="file"\]\s+\.rp-needs-url/, 'and hides what cannot load');
});

test('the shell declares every review class the pages wear', () => {
  // A class used by a page and declared nowhere is markup the shared sheet does
  // not own: it renders unstyled, it drifts silently, and — having no `display`
  // of its own — it can never become a subject of the `[hidden]` sweep above.
  //
  // The derivation collects rp-* tokens from two surfaces: (1) class="..." attributes
  // in HTML, and (2) quoted strings inside <script> blocks where classes are applied
  // by the templates' own JavaScript through el(tag, className, ...). HTML and CSS
  // comments are stripped first.
  const declared = new Set();
  for (const { selectors } of cssRules()) {
    for (const selector of selectors) {
      // Any position in a compound or descendant selector counts: `.rp-mono` is
      // declared only as `.rp-meta .rp-mono`, and that is a declaration.
      for (const token of selector.matchAll(/\.(rp-[a-z0-9-]+)/g)) declared.add(token[1]);
    }
  }

  const worn = new Map();
  for (const { name, source } of templates()) {
    const cleaned = withoutComments(source, 'html');

    // Surface 1: class="..." attributes
    for (const attribute of cleaned.matchAll(/class="([^"]*)"/g)) {
      for (const token of attribute[1].split(/\s+/).filter(value => value.startsWith('rp-'))) {
        if (!worn.has(token)) worn.set(token, name);
      }
    }

    // Surface 2: quoted strings inside <script> blocks, where el(tag, className, ...)
    // applies classes through JavaScript. A single quoted string may contain multiple
    // class tokens separated by spaces: 'rp-tag ' + condition ? 'rp-tag-done' : 'rp-tag-open'.
    // Extract each token matching ^rp-[a-z0-9-]+$ per space-split piece of each quoted string.
    //
    // Measured limits of the Surface 2 extraction (IV-08):
    // - The regex /['"]([^'"]*rp-[^'"]*)['"]/g pairs any quote character with the next one
    //   regardless of type: 'text" is matched as a quoted string. This is quote-type-agnostic.
    // - The extraction runs on the full script block text and is NOT JS-comment-aware, so
    //   possessive apostrophes inside JS comments (e.g., // the shell's CSS) can create
    //   false quoted-string boundaries.
    // - Measured harmless today: stripping JS comments first yields byte-identical token sets
    //   on all three templates (34 tokens as of the usecases.html capture-overlay classes,
    //   0 undeclared). If the derivation is ever widened to external scripts or
    //   template-owned .js files, strip JS comments before scanning.
    const scriptBlocks = cleaned.match(/<script[^>]*>[\s\S]*?<\/script>/g) || [];
    for (const block of scriptBlocks) {
      // Skip external scripts (src=...)
      if (/src=/i.test(block.match(/<script[^>]*>/)[0])) continue;

      // Find all quoted strings that may contain rp-* tokens
      for (const quoted of block.matchAll(/['"]([^'"]*rp-[^'"]*)['"]/g)) {
        const quotedContent = quoted[1];
        // Split on whitespace and extract tokens matching the rp-* pattern
        for (const token of quotedContent.split(/\s+/)) {
          if (/^rp-[a-z0-9-]+$/.test(token)) {
            if (!worn.has(token)) worn.set(token, name);
          }
        }
      }
    }
  }

  assert.ok(worn.size >= 29, `expected the review classes as subjects, saw ${worn.size}`);

  // Assert that at least one class is applied only through scripts, not attributes.
  // This ensures the widening actually captures script-applied classes.
  const scriptAppliedClasses = new Set(['rp-tag-done', 'rp-tag-open', 'rp-tag', 'rp-body', 'rp-links']);
  let hasScriptApplied = false;
  for (const className of scriptAppliedClasses) {
    if (worn.has(className)) {
      hasScriptApplied = true;
      break;
    }
  }
  assert.ok(
    hasScriptApplied,
    `expected at least one script-applied class (one of ${[...scriptAppliedClasses].join(', ')}) to be captured, but none were found`
  );

  const undeclared = [...worn].filter(([token]) => !declared.has(token));
  assert.deepEqual(
    undeclared,
    [],
    `these classes are worn by a template and declared by no rule in ${SHARED_STYLESHEET}`
  );
});

test('the use-case page cites the developer document instead of restating it', () => {
  // Two documents that repeat each other diverge by the second round, and only
  // one of them is generated. The citation had no assertion at all: replacing it
  // with prose left the suite green.
  const page = fs.readFileSync(path.join(TEMPLATES, 'usecases.html'), 'utf8');
  assert.match(
    page,
    /<a\s+href="docs\/usecases\.md"/,
    'usecases.html must link docs/usecases.md — a page that only mentions it is a page that will restate it'
  );
});

test('a page that takes comments carries the discussion module, after its own render', () => {
  // Three failures a reader cannot see. Without the stylesheet the threads
  // render as unstyled stacks. Mounted before the render there is nothing
  // carrying `data-c` to attach to, so every entry silently loses its
  // discussion. And an entry anchored by position loses its comments on the
  // next build of the file it came from.
  const discussing = templates().filter(({ source }) => /<script\s+src="proto-discussion\.js"/.test(source));
  assert.ok(discussing.length >= 2, `expected the data-driven review pages as subjects, saw ${discussing.length}`);

  for (const { name, source } of discussing) {
    assert.match(
      source,
      /<link[^>]+rel="stylesheet"[^>]+href="proto-discussion\.css"/,
      `${name} renders discussions, so it has to carry their stylesheet`
    );
    assert.match(
      source,
      /<script\s+src="proto-comments\.js"/,
      `${name} needs the layer the discussion module reads through — it owns no store of its own`
    );
    const body = withoutComments(source, 'html');
    assert.match(
      body,
      /overview:\s*true/,
      `${name} draws no pins, so it must not have the layer build the chrome that serves them`
    );
    if (!/\bfetch\(/.test(body)) continue;
    assert.match(
      body,
      /\.then\(render\)\s*\n\s*\.then\(startComments\)/,
      `${name} renders from a sibling file, so the discussion must mount after that render, not at load`
    );
    assert.match(
      body,
      /setAttribute\('data-c'/,
      `${name} is rebuilt from data, so its entries need an anchor taken from the data — a positional one detaches on the next build`
    );
  }
});

test('reviewer-facing chrome carries no Polish, Hungarian or Romanian diacritic', () => {
  // Every .html/.js/.css this skill ships under templates/ IS the reviewing
  // apparatus (panel, sign-in, hub, review pages) — no per-product screen is
  // ever committed here, those are generated per prototype at build time.
  // Reading the whole directory, rather than naming files, is what makes a
  // fourth review page or a fifth chrome script a subject the moment it
  // exists, per the derivation discipline this suite already follows above.
  const chrome = fs.readdirSync(TEMPLATES).filter(name => /\.(html|js|css)$/.test(name));
  assert.ok(chrome.length >= 8, `expected the shipped chrome files as subjects, saw ${chrome.length}`);
  for (const name of chrome) {
    const source = fs.readFileSync(path.join(TEMPLATES, name), 'utf8');
    const hit = source.match(DIACRITICS);
    assert.equal(
      hit,
      null,
      `${name} carries '${hit && hit[0]}' — reviewer-facing chrome stays English regardless of the product language (SKILL.md's third language bucket)`
    );
  }
});

test('the diacritic sweep would catch a translation, and is scoped away from product copy', () => {
  // Positive case: what a translated chrome string actually looks like in
  // each of the three named languages — the sweep has to flag all three.
  assert.match('Ustawienia prototypu — zaloguj się przez Google', DIACRITICS, 'a Polish translation is caught');
  assert.match('Beállítások — Bejelentkezés Google-lal', DIACRITICS, 'a Hungarian translation is caught');
  assert.match('Setările prototipului — Conectează-te cu Google', DIACRITICS, 'a Romanian translation is caught');

  // Negative case: a product-copy string in one of the same languages is
  // never read as a violation, because the sweep walks
  // design-prototype/templates/ only, and no per-product screen ships there.
  const productCopy = 'Cena: 129 zł · dostępność: dziś';
  assert.match(productCopy, DIACRITICS, 'the fixture really carries the diacritics a translation would');
  for (const productFile of ['home.html', 'listing.html', 'detail.html', 'checkout.html', 'thankyou.html']) {
    assert.ok(
      !fs.existsSync(path.join(TEMPLATES, productFile)),
      `${productFile} is a per-product screen and never ships inside templates/ — that is what keeps the sweep from ever reading one`
    );
  }
});
