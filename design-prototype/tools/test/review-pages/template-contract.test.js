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

  const section = fs
    .readFileSync(SKILL, 'utf8')
    .split(/^### /m)
    .find(part => part.startsWith('The overview page'));
  assert.ok(section, 'SKILL.md still documents the overview page');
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
  assert.equal(
    [...overview.matchAll(/<script\s+src=/g)].length,
    1,
    'one script tag, the layer itself — a second would be a second client'
  );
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
