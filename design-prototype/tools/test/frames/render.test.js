'use strict';

const assert = require('node:assert/strict');
const test = require('node:test');
const path = require('node:path');

const { renderFrames, esc, cssNum, cssStr } = require('../../render.js');

function createRenderFs() {
  const calls = { mkdir: [], symlink: [], readFile: [], writeFile: [] };
  return {
    calls,
    existsSync(file) {
      // Symlink doesn't exist initially
      return false;
    },
    mkdirSync(dir, options) {
      calls.mkdir.push(dir);
    },
    symlinkSync(target, linkPath) {
      calls.symlink.push({ target, linkPath });
    },
    readFileSync(file) {
      calls.readFile.push(file);
      // Return minimal valid nodes.jsonl content as a Buffer
      // jsonlLines expects a Buffer with subarray method
      const content = '{"_id":"test-frame","_type":"FRAME","name":"Test"}';
      return Buffer.from(content);
    },
    writeFileSync(file, content) {
      calls.writeFile.push({ file, size: content.length });
    },
  };
}

function createRenderPath(basePath = '/test-project') {
  const realPath = path;
  return {
    join: (...args) => realPath.join(...args),
    resolve: (...args) => realPath.resolve(...args),
  };
}

test('render image link resolves relative directory to absolute symlink target', () => {
  const fs = createRenderFs();
  const pathModule = createRenderPath('/absolute/base');

  // Simulate rendering with a relative directory — the documented invocation
  renderFrames('relative/dir', ['test-frame'], {
    fs,
    path: pathModule,
    writeFileAtomically: (output, html) => {
      fs.writeFileSync(output, html);
    },
    assertSafeIdentifier: id => id,
    error: () => {},
    log: () => {},
    warn: () => {},
  });

  // Find the symlink call
  const symlinkCall = fs.calls.symlink[0];
  assert.ok(symlinkCall, 'symlink should be created');

  // The target should be an absolute path (resolved from the relative directory)
  // With resolve(), it should start with / or a drive letter on Windows
  const target = symlinkCall.target;
  assert.ok(path.isAbsolute(target), `symlink target should be absolute, got: ${target}`);

  // The target should end with 'images'
  assert.ok(target.endsWith('images'), `symlink target should end with 'images', got: ${target}`);
});

test('render image link works with absolute directory argument', () => {
  const fs = createRenderFs();
  const pathModule = createRenderPath();

  renderFrames('/absolute/dir', ['test-frame'], {
    fs,
    path: pathModule,
    writeFileAtomically: (output, html) => {
      fs.writeFileSync(output, html);
    },
    assertSafeIdentifier: id => id,
    error: () => {},
    log: () => {},
    warn: () => {},
  });

  const symlinkCall = fs.calls.symlink[0];
  assert.ok(symlinkCall, 'symlink should be created');

  // The target should be absolute
  const target = symlinkCall.target;
  assert.ok(path.isAbsolute(target), `symlink target should be absolute, got: ${target}`);
  assert.equal(target, '/absolute/dir/images', `expected absolute path, got: ${target}`);
});

test('render image link skips creation when link already exists', () => {
  const fs = createRenderFs();
  // Mock existsSync to return true for the symlink path
  fs.existsSync = file => {
    return file.includes('/render/images');
  };
  const pathModule = createRenderPath();

  renderFrames('/absolute/dir', ['test-frame'], {
    fs,
    path: pathModule,
    writeFileAtomically: (output, html) => {
      fs.writeFileSync(output, html);
    },
    assertSafeIdentifier: id => id,
    error: () => {},
    log: () => {},
    warn: () => {},
  });

  // Symlink should not be created since it already exists
  assert.equal(fs.calls.symlink.length, 0, 'symlink should not be created when it already exists');
});

// ---------- CR-64: esc must escape quotes; style values must not be hand-quoted ----------

test('esc escapes all five HTML-significant characters', () => {
  assert.equal(esc('&'), '&amp;');
  assert.equal(esc('<'), '&lt;');
  assert.equal(esc('>'), '&gt;');
  assert.equal(esc('"'), '&quot;');
  assert.equal(esc("'"), '&#39;');
  assert.equal(esc(`&<>"'`), '&amp;&lt;&gt;&quot;&#39;');
});

test('esc replaces "&" exactly once, so it does not re-escape the entities it just introduced', () => {
  // '&quot;' here is six literal characters (no real quote among them) — a
  // second pass over '&' would turn the leading '&' into '&amp;' a second time.
  assert.equal(esc('&quot;'), '&amp;quot;');
});

test('cssNum passes a legitimate finite number through with unchanged formatting', () => {
  assert.equal(cssNum(0), 0);
  assert.equal(cssNum(12.5), 12.5);
  assert.equal(cssNum(-3), -3);
});

test('cssNum falls back to the default for a value that is not actually a number', () => {
  assert.equal(cssNum('12px;}body{display:none}/*', 0), 0);
  assert.equal(cssNum('evil" onmouseover="alert(1)', 7), 7);
  assert.equal(cssNum(undefined, 3), 3);
  assert.equal(cssNum({}, 5), 5);
  assert.equal(cssNum([1, 2], 9), 9);
});

test('cssStr escapes a lone single quote so it cannot close the CSS string it is embedded in', () => {
  assert.equal(cssStr("Arial';}body{display:none}/*"), "Arial\\';}body{display:none}/*");
});

test('cssStr escapes a double quote as an HTML entity so it cannot close the HTML attribute', () => {
  assert.equal(cssStr('foo"bar'), 'foo&quot;bar');
});

test('cssStr doubles an existing backslash before adding its own escape, so the two do not combine', () => {
  const input = 'a' + '\\' + "'" + 'b'; // the 4 characters: a \ ' b
  const expected = 'a' + '\\\\' + '\\' + "'" + 'b'; // a, then 3 backslashes, then ' b
  assert.equal(cssStr(input), expected);
});

// ---------- IV-04: cssStr must escape '&' FIRST, mirroring esc, so the HTML
// attribute decoder cannot turn a character reference into a live CSS quote ----------

// Models exactly what a browser's HTML attribute-value decoder does: ONE
// left-to-right pass over the raw attribute text, decoding named, decimal and
// hex character references. Crucially this is a single pass — like
// String.prototype.replace, it never re-scans its own substituted output for
// further entities. That single-pass behaviour is what makes '&' -> '&amp;'
// as the FIRST cssStr replacement sufficient: a reference that itself begins
// with a literal '&' (e.g. '&amp;#39;') decodes its leading '&amp;' back to
// '&' and stops there, leaving the remaining '#39;' as inert literal text
// rather than decoding it a second time into an apostrophe.
function decodeHtmlAttributeOnce(value) {
  const NAMED = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'" };
  return String(value).replace(/&(#x[0-9a-fA-F]+|#[0-9]+|[a-zA-Z]+);/g, (match, body) => {
    if (body[0] === '#') {
      const isHex = body[1] === 'x' || body[1] === 'X';
      const codePoint = parseInt(body.slice(isHex ? 2 : 1), isHex ? 16 : 10);
      return Number.isFinite(codePoint) ? String.fromCodePoint(codePoint) : match;
    }
    return body in NAMED ? NAMED[body] : match;
  });
}

test('cssStr replaces a literal "&" exactly like esc, so a plain ampersand round-trips through one HTML decode', () => {
  assert.equal(cssStr('&'), '&amp;');
  assert.equal(decodeHtmlAttributeOnce(cssStr('Stan & Sons')), 'Stan & Sons');
});

test('cssStr does not double-escape a value that legitimately already contains the literal text "&amp;"', () => {
  const input = 'Foo &amp; Bar Sans';
  // Escaping must transform it (the lone '&' still needs protecting) …
  assert.notEqual(cssStr(input), input);
  // … but exactly one HTML decode must restore the original text unchanged,
  // not leave a residual "&amp;amp;" nor collapse to a bare "&".
  assert.equal(decodeHtmlAttributeOnce(cssStr(input)), input);
});

test('cssStr neutralizes every character-reference encoding of a single quote, across the whole class, not just the audited literals', () => {
  const ENCODED_QUOTES = [
    '&#39;', // decimal
    '&apos;', // named
    '&#x27;', // hex
    '&#0000039;', // zero-padded decimal
    '&amp;#39;', // double-encoded: a literal '&' followed by '#39;'
  ];
  for (const quote of ENCODED_QUOTES) {
    const payload = `x${quote};color:red;font-family:${quote}y`;
    const escaped = cssStr(payload);
    assert.notEqual(escaped, payload, `cssStr must transform a payload containing ${quote}, not pass it through`);
    const decodedOnce = decodeHtmlAttributeOnce(escaped);
    // The whole point of the fix: after the ONE decode pass a real browser
    // performs on the attribute, none of these must have turned into a live
    // apostrophe. Round-tripping to the exact original literal text is the
    // strongest form of that assertion — it also proves nothing else in the
    // payload (the injected `color:red;` etc.) was altered or dropped.
    assert.equal(decodedOnce, payload, `${quote} must decode back to inert literal text, not a live apostrophe`);
  }
});

test('cssStr keeps the two round-1 literal payloads inert exactly as before', () => {
  assert.equal(cssStr("Arial';}body{display:none}/*"), "Arial\\';}body{display:none}/*");
  assert.equal(cssStr('foo"bar'), 'foo&quot;bar');
});

function createJsonlFs(content) {
  const calls = { mkdir: [], symlink: [], readFile: [], writeFile: [] };
  return {
    calls,
    existsSync() {
      return false;
    },
    mkdirSync(dir) {
      calls.mkdir.push(dir);
    },
    symlinkSync(target, linkPath) {
      calls.symlink.push({ target, linkPath });
    },
    readFileSync(file) {
      calls.readFile.push(file);
      return Buffer.from(content, 'utf8');
    },
    writeFileSync(file, htmlContent) {
      calls.writeFile.push({ file, htmlContent });
    },
  };
}

// Renders one frame from an in-memory node list through the real renderFrames
// pipeline (loadNodes -> renderNodeClean -> writeFileAtomically) and returns
// the generated HTML string, so these tests exercise the actual production
// code path rather than calling esc/cssNum/cssStr directly.
function renderCraftedFrame(nodes, frameId) {
  const content = nodes.map(n => JSON.stringify(n)).join('\n') + '\n';
  const fs = createJsonlFs(content);
  let html = null;
  renderFrames('/proj', [frameId], {
    fs,
    path,
    writeFileAtomically: (output, htmlContent) => {
      html = htmlContent;
    },
    assertSafeIdentifier: id => id,
    error: () => {},
    log: () => {},
    warn: () => {},
  });
  return html;
}

test('a node name of evil" onmouseover="alert(1) renders with no live attribute', () => {
  const CRAFTED_NAME = 'evil" onmouseover="alert(1)';
  const frame = { _id: '0:1', type: 'FRAME', name: CRAFTED_NAME, size: { x: 100, y: 100 } };

  const html = renderCraftedFrame([frame], '0:1');

  // The report's probe: an unescaped '"' in the title attribute closes it early
  // and the following text is parsed as a new, live 'onmouseover' attribute.
  assert.ok(!html.includes('" onmouseover="'), `title attribute must not break out into a new attribute:\n${html}`);
  // Positive signal that the quote was escaped rather than silently dropped.
  assert.ok(html.includes('&quot;'), `escaped quote entity must be present in the title:\n${html}`);
});

test("a font family of Arial';}body{display:none}/* produces no CSS rule break-out", () => {
  const CRAFTED_FAMILY = "Arial';}body{display:none}/*";
  const frame = { _id: '0:1', type: 'FRAME', name: 'root', size: { x: 100, y: 100 } };
  const text = {
    _id: '0:2',
    _parent: '0:1',
    type: 'TEXT',
    name: 'label',
    characters: 'hi',
    fontName: { family: CRAFTED_FAMILY, style: 'Regular' },
    size: { x: 50, y: 20 },
  };

  const html = renderCraftedFrame([frame, text], '0:1');

  // The report's probe: an unescaped "'" closes the font-family string right
  // after "Arial", turning ";}body{display:none}/*" into live, unquoted CSS.
  assert.ok(!html.includes("font-family:'Arial';"), `font-family string must not close after "Arial":\n${html}`);
  // Positive signal that the quote was escaped rather than silently dropped.
  assert.ok(html.includes("Arial\\';"), `escaped apostrophe must be present in font-family:\n${html}`);
});

test('a font family of x&#39;;position:fixed;...;font-family:&#39;y produces no live declaration once the browser decodes the attribute', () => {
  // The exact class of payload from IV-04: cssStr alone is byte-identical
  // whether it escapes '&' or not — the injection only becomes visible after
  // the SAME HTML-attribute decode a real browser performs, which is why this
  // test decodes the rendered attribute instead of pattern-matching the raw
  // HTML (the raw HTML looks "safe" — containing only the literal characters
  // '&', '#', '3', '9', ';' — in both the fixed and the vulnerable version).
  const HOSTILE_FAMILY =
    'x&#39;;position:fixed;width:100vw;height:100vh;background:url(https://evil.example/pixel);z-index:99999;font-family:&#39;y';
  const frame = { _id: '0:1', type: 'FRAME', name: 'root', size: { x: 100, y: 100 } };
  const text = {
    _id: '0:2',
    _parent: '0:1',
    type: 'TEXT',
    name: 'label',
    characters: 'hi',
    fontName: { family: HOSTILE_FAMILY, style: 'Regular' },
    size: { x: 50, y: 20 },
  };

  const html = renderCraftedFrame([frame, text], '0:1');
  const styleMatch = html.match(/style="([^"]*font-family[^"]*)"/);
  assert.ok(styleMatch, `expected a style attribute carrying font-family:\n${html}`);
  const decodedStyle = decodeHtmlAttributeOnce(styleMatch[1]);

  // The structural invariant: reading the CSS single-quoted string forward
  // from its opening quote, the content up to the FIRST real (decoded)
  // apostrophe must be the entire hostile family — i.e. no real apostrophe
  // appears anywhere inside it, so `position:fixed`, the `url(...)` and the
  // second `font-family:` never escape into live, unquoted CSS. Reverting the
  // fix makes '&#39;' decode into a real "'" right after "x", so this capture
  // would shrink to just "x" and the assertion below would fail.
  const stringMatch = decodedStyle.match(/font-family:'([^']*)'/);
  assert.ok(stringMatch, `expected an intact single-quoted font-family CSS string:\n${decodedStyle}`);
  assert.equal(
    stringMatch[1],
    HOSTILE_FAMILY,
    `the CSS string must swallow the whole hostile family as inert text, not close early:\n${decodedStyle}`
  );
});

test('render keeps well-formed numeric styling unchanged after the cssNum sweep', () => {
  const root = {
    _id: 'f:1',
    type: 'FRAME',
    name: 'ok',
    size: { x: 200, y: 100 },
    cornerRadius: 8,
    strokeWeight: 2,
    strokePaints: [{ visible: true, type: 'SOLID', color: { r: 0, g: 0, b: 0, a: 1 } }],
    opacity: 0.5,
  };
  const child = {
    _id: 'f:2',
    _parent: 'f:1',
    type: 'FRAME',
    name: 'child',
    size: { x: 10, y: 10 },
    transform: { m00: 1, m01: 0, m02: 12.5, m10: 0, m11: 1, m12: 4 },
  };

  const html = renderCraftedFrame([root, child], 'f:1');

  assert.ok(html.includes('width:200px;height:100px;'), html);
  assert.ok(html.includes('border-radius:8px;'), html);
  assert.ok(html.includes('box-shadow:inset 0 0 0 2px'), html);
  assert.ok(html.includes('opacity:0.5;'), html);
  assert.ok(html.includes('transform:translate(12.5px,4px);'), html);
});
