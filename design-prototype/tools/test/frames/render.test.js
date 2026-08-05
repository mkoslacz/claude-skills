'use strict';

const assert = require('node:assert/strict');
const test = require('node:test');
const path = require('node:path');

const { renderFrames, esc, cssNum, cssStr, safeFontFamily } = require('../../render.js');

const codePointLabel = codePoint => 'U+' + codePoint.toString(16).toUpperCase().padStart(4, '0');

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
function renderCraftedFrame(nodes, frameId, fileExists = () => false) {
  const content = nodes.map(n => JSON.stringify(n)).join('\n') + '\n';
  const fs = createJsonlFs(content);
  fs.existsSync = file => fileExists(file);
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

// ---------- IV-02: the invariant moved from "escape it so it stays inert" to
// "refuse it, and render the default face instead".
//
// The two tests below previously asserted that a hostile family survived into
// the attribute as escaped, inert text (`html.includes("Arial\\';")`, and the
// whole hostile string round-tripping back out of the CSS string). That was the
// escaping contract, and it is what allowed three rounds of the same finding:
// as long as the hostile text is still IN the attribute, closing the hole means
// enumerating every character a later parser might act on, and each round found
// one more. Under the allowlist the text never reaches the attribute at all, so
// these now assert absence. `cssStr` still escapes exactly as before — the unit
// tests above pin that unchanged, because it remains the second line of defence
// for anything the allowlist admits.

const CSS_STRUCTURAL_CHARACTERS = /[\p{Cc}'"\\;:,(){}[\]<>#/*=]/u;

// CSS input preprocessing, css-syntax-3 §3.3: U+000D, U+000C and the pair
// U+000D U+000A all become U+000A before tokenization, and U+0000 becomes
// U+FFFD. This is the step that makes a form feed inside a quoted string end
// that string exactly like a raw newline does.
function cssPreprocess(text) {
  return String(text)
    .replace(/\r\n/g, '\n')
    .replace(/[\r\f]/g, '\n')
    .replace(/\0/g, '\uFFFD');
}

// Models the CSS parser the browser runs on a decoded `style` attribute, far
// enough to answer the only question that matters: which declarations end up
// live. It implements §3.3 input preprocessing (above), §4.3.5 string
// tokenization — a newline inside a string ends it as a <bad-string-token> and
// is NOT consumed — and the error recovery of §5.4.4, which discards the
// declaration carrying the parse error up to the next top-level ';' and then
// parses everything after that ';' as fresh, live declarations. That last step
// is the entire vulnerability: it is why one form feed in a quoted font family
// turns the rest of the attribute into live CSS.
function cssDeclarations(styleText) {
  const input = cssPreprocess(styleText);
  const declarations = [];
  let buffer = '';
  let valid = true;
  let depth = 0;
  let index = 0;

  const flush = () => {
    const text = buffer.trim();
    const wasValid = valid;
    buffer = '';
    valid = true;
    if (!wasValid || !text) return;
    const colon = text.indexOf(':');
    if (colon <= 0) return;
    declarations.push(text.slice(0, colon).trim().toLowerCase() + ':' + text.slice(colon + 1).trim());
  };

  while (index < input.length) {
    const character = input[index];
    if (character === "'" || character === '"') {
      let end = index + 1;
      let badString = false;
      while (end < input.length) {
        const inner = input[end];
        if (inner === '\\') {
          end += 2;
          continue;
        }
        if (inner === '\n') {
          badString = true;
          break;
        }
        end += 1;
        if (inner === character) break;
      }
      end = Math.min(end, input.length);
      buffer += input.slice(index, end);
      index = end;
      if (badString) valid = false;
      continue;
    }
    if (character === '(') depth += 1;
    else if (character === ')') depth = Math.max(0, depth - 1);
    else if (character === ';' && depth === 0) {
      flush();
      index += 1;
      continue;
    }
    buffer += character;
    index += 1;
  }
  flush();
  return declarations;
}

// One TEXT node inside one frame. `family === undefined` omits fontName
// entirely, which is the renderer's own default path and therefore the control
// every hostile render below is compared against.
function renderTextFrame(family) {
  const frame = { _id: '0:1', type: 'FRAME', name: 'root', size: { x: 100, y: 100 } };
  const text = {
    _id: '0:2',
    _parent: '0:1',
    type: 'TEXT',
    name: 'label',
    characters: 'hi',
    size: { x: 50, y: 20 },
    ...(family === undefined ? {} : { fontName: { family, style: 'Regular' } }),
  };
  return renderCraftedFrame([frame, text], '0:1');
}

function textStyleAttribute(html) {
  const match = String(html).match(/<div style="([^"]*font-family[^"]*)"/);
  return match ? match[1] : null;
}

test("a font family of Arial';}body{display:none}/* is refused outright rather than escaped into the attribute", () => {
  const CRAFTED_FAMILY = "Arial';}body{display:none}/*";
  const style = textStyleAttribute(renderTextFrame(CRAFTED_FAMILY));

  assert.ok(style, 'expected a style attribute carrying font-family');
  assert.ok(!style.includes('Arial'), `a refused family must not reach the attribute at all:\n${style}`);
  assert.ok(!style.includes('display:none'), `the injected payload must not reach the attribute:\n${style}`);
  assert.match(style, /font-family:'DM Sans',sans-serif;/, `expected the default face instead:\n${style}`);
});

test('a font family of x&#39;;position:fixed;...;font-family:&#39;y is refused, so nothing survives the browser decode', () => {
  // The IV-04 payload class: cssStr's output is byte-identical whether it
  // escapes '&' or not, so the injection was only ever visible after the same
  // single HTML-attribute decode a real browser performs. Under the allowlist
  // the question does not arise — '&#39;' carries '#' and ';', neither of which
  // a font family may contain, so the value is dropped before any escaping.
  const HOSTILE_FAMILY =
    'x&#39;;position:fixed;width:100vw;height:100vh;background:url(https://evil.example/pixel);z-index:99999;font-family:&#39;y';
  const style = textStyleAttribute(renderTextFrame(HOSTILE_FAMILY));

  assert.ok(style, 'expected a style attribute carrying font-family');
  assert.ok(!style.includes('position:fixed'), `the payload must not reach the attribute:\n${style}`);
  const decoded = decodeHtmlAttributeOnce(style);
  assert.deepEqual(
    cssDeclarations(decoded),
    cssDeclarations(decodeHtmlAttributeOnce(textStyleAttribute(renderTextFrame(undefined)))),
    `the hostile family must produce the control's declaration list exactly:\n${decoded}`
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

// ---------- IV-02: the property, swept — three guards, one per layer ----------
//
// The fix has two independent halves (an allowlist at each call site, and a
// widened control-character rule inside cssStr), and they are deliberately
// redundant: neither can be reverted alone and produce an injected declaration,
// because the other still stops it. That is what defence in depth means, and it
// is also exactly how a repository ships a guard that cannot fail — a single
// end-to-end test would stay green through either single revert. So each half
// gets a guard at its own layer that reddens when THAT half is reverted, and
// the end-to-end property test below sits on top of both.

const SWEEP_LAST_CODE_POINT = 0x9f; // C0 controls, all of ASCII, DEL, and the C1 controls

// Every sweep below ACCUMULATES its violations and asserts once at the end,
// rather than asserting inside the loop. A loop that throws on its first
// violation stops at the lowest offending code point, which is rarely the
// interesting one: under a full revert the end-to-end sweep would have failed
// at U+0000 (a value that merely differs) and never reached U+000C (a value
// that actually injects), so the report would not have named the defect it was
// written to catch.
test('cssStr leaves no control character behind, so CSS input preprocessing cannot turn one into a string terminator', () => {
  // Layer 1 of 2. The property, not a list: after cssStr, no character remains
  // that css-syntax-3 §3.3 rewrites to a newline — which is what ends a string
  // token early. Stating it as "no \p{Cc} survives" closes the class rather
  // than its three currently-known members (U+000A, U+000C, U+000D).
  const survivingControl = [];
  const survivingNewline = [];
  for (let codePoint = 0x00; codePoint <= SWEEP_LAST_CODE_POINT; codePoint++) {
    const escaped = cssStr('Family' + String.fromCharCode(codePoint) + 'Name');
    if (/\p{Cc}/u.test(escaped)) survivingControl.push(codePointLabel(codePoint));
    if (cssPreprocess(escaped).includes('\n')) survivingNewline.push(codePointLabel(codePoint));
  }
  assert.deepEqual(
    survivingNewline,
    [],
    `cssStr let these survive input preprocessing as a newline: ${survivingNewline}`
  );
  assert.deepEqual(survivingControl, [], `cssStr passed these control characters through: ${survivingControl}`);
});

test('a font family the allowlist refuses is dropped rather than escaped, so no part of it reaches the style attribute', () => {
  // Layer 2 of 2. `safeFontFamily` is its own oracle for which code points are
  // refused, so this asserts the CONSEQUENCE of a refusal rather than restating
  // the pattern: a refused value must be absent from the rendered attribute,
  // not present-but-escaped. Reverting the call site in `fontCss` leaves
  // `safeFontFamily` intact and reddens the loop body; reverting the allowlist
  // itself empties `refused` and reddens the non-vacuity assertion below.
  const MARKER = 'Qz9Marker';
  const admitted = [];
  const refused = [];
  for (let codePoint = 0x00; codePoint <= SWEEP_LAST_CODE_POINT; codePoint++) {
    const character = String.fromCharCode(codePoint);
    const candidate = MARKER + character + 'Tail';
    (safeFontFamily(candidate) === candidate ? admitted : refused).push(character);
  }

  // Nothing a CSS or HTML parser treats as structural may be admitted. This is
  // the adversary's side of the contract, so naming those characters here is a
  // floor on what must be refused, never a claim that the rest are harmless.
  const admittedStructural = admitted.filter(character => CSS_STRUCTURAL_CHARACTERS.test(character));
  assert.deepEqual(
    admittedStructural,
    [],
    `the allowlist admitted structural characters: ${JSON.stringify(admittedStructural)}`
  );
  assert.ok(refused.length > 0, 'the sweep must exercise the refusal path, or the loop below asserts nothing');

  const leaked = [];
  const wrongDefault = [];
  for (const character of refused) {
    const label = codePointLabel(character.codePointAt(0));
    const style = textStyleAttribute(renderTextFrame(MARKER + character + 'Tail'));
    assert.ok(style, `expected a style attribute carrying font-family for ${label}`);
    if (style.includes(MARKER)) leaked.push(label);
    if (!/font-family:'DM Sans',sans-serif;/.test(style)) wrongDefault.push(label);
  }
  assert.deepEqual(leaked, [], `a refused family reached the attribute for these code points: ${leaked}`);
  assert.deepEqual(wrongDefault, [], `these code points did not fall back to the default face: ${wrongDefault}`);
});

test('no code point in the swept range, raw or character-referenced, produces an injected declaration', () => {
  // The end-to-end property, measured through the real renderFrames pipeline
  // and through a model of the two parsers a browser runs on the attribute:
  // whatever the hostile family is, the declaration list that ends up live must
  // be the one a well-formed family produces. Both the raw-control class (this
  // finding, U+000C) and the character-reference class (the previous round,
  // '&#39;') are swept as encodings of the SAME code-point range, so neither is
  // pinned by the literal that happened to be reported.
  const propertyNames = declarations => declarations.map(declaration => declaration.slice(0, declaration.indexOf(':')));
  const control = cssDeclarations(decodeHtmlAttributeOnce(textStyleAttribute(renderTextFrame(undefined))));
  // Green control for the model itself: a parser that returned nothing, or an
  // attribute with no font-family in it, would make every comparison below
  // vacuously true. Both are asserted false before the sweep runs.
  assert.ok(control.length >= 12, `the benign control must parse into real declarations: ${JSON.stringify(control)}`);
  assert.ok(control.includes("font-family:'DM Sans',sans-serif"), JSON.stringify(control));

  const injected = [];
  const changed = [];
  const controlProperties = JSON.stringify(propertyNames(control));
  const controlDeclarations = JSON.stringify(control);
  for (let codePoint = 0x00; codePoint <= SWEEP_LAST_CODE_POINT; codePoint++) {
    const encodings = [String.fromCharCode(codePoint), '&#' + codePoint + ';', '&#x' + codePoint.toString(16) + ';'];
    for (const separator of encodings) {
      const hostile =
        'x' +
        separator +
        ';position:fixed;width:100vw;height:100vh;z-index:99999;' +
        'background:url(https://evil.example/pixel);font-family:' +
        separator +
        'y';
      const style = textStyleAttribute(renderTextFrame(hostile));
      const label = `${codePointLabel(codePoint)} as ${JSON.stringify(separator)}`;
      assert.ok(style, `expected a style attribute carrying font-family for ${label}`);
      const live = cssDeclarations(decodeHtmlAttributeOnce(style));
      if (JSON.stringify(propertyNames(live)) !== controlProperties) injected.push(label);
      else if (JSON.stringify(live) !== controlDeclarations) changed.push(label);
    }
  }
  // The headline claim on its own: not one declaration the payload asked for
  // became live. Separating it from the weaker claim below is what makes the
  // test name true — a value that merely differs from the control's can neither
  // satisfy this by accident nor mask a failure of it.
  assert.deepEqual(injected, [], `these separators put an injected declaration into the attribute: ${injected}`);
  // And the stronger claim: nothing about the render moved at all, so no part
  // of the payload survives even as inert text inside a value. Asserted on the
  // count with a bounded sample, because a regression here names hundreds of
  // separators and a full diff buries the one line a reader needs.
  assert.equal(
    changed.length,
    0,
    `${changed.length} separators changed the declaration list the browser sees, e.g. ${changed.slice(0, 6)}`
  );
});

test('a legitimate font family renders unchanged, across spaces, hyphens, digits, punctuation and non-ASCII', () => {
  // The boundary the allowlist draws, stated as renderable examples: refusing
  // hostile input is worthless if it also refuses real fonts. Every one of
  // these must survive both the validator and the escaper byte-for-byte.
  const LEGITIMATE = [
    'DM Sans',
    'Helvetica-Bold',
    'Eurostile LT Std 1',
    '.SF NS Text',
    'Stan & Sons',
    'Noto Sans CJK JP',
    'Noto_Sans+',
    '@Yu Mincho',
    '思源黑体',
    'Ærø Grotesk',
    'Ｍｓ Ｇｏｔｈｉｃ',
  ];
  for (const family of LEGITIMATE) {
    assert.equal(safeFontFamily(family), family, `the allowlist must admit the real font ${JSON.stringify(family)}`);
    const style = textStyleAttribute(renderTextFrame(family));
    assert.ok(style, `expected a style attribute carrying font-family for ${JSON.stringify(family)}`);
    const decoded = decodeHtmlAttributeOnce(style);
    const stringMatch = decoded.match(/font-family:'([^']*)'/);
    assert.ok(stringMatch, `expected an intact single-quoted font-family CSS string:\n${decoded}`);
    assert.equal(stringMatch[1], family, `a legitimate family must render byte-for-byte unchanged:\n${decoded}`);
  }
});

test('an image hash renders as an images/ url only while it stays hex, and never reaches url() otherwise', () => {
  // The second consuming site. Every file under images/ is named by the hex
  // SHA-1 of its own bytes, so hex digits are the complete legitimate value
  // space — which makes the sweep's own oracle a domain fact rather than a
  // restatement of the guard. `fileExists` returns true throughout, so the
  // existsSync check can never be what hides an injection.
  const HEX_PREFIX = 'a'.repeat(39);
  const frameWithHash = hash => [
    {
      _id: '0:1',
      type: 'FRAME',
      name: 'root',
      size: { x: 10, y: 10 },
      fillPaints: [{ visible: true, type: 'IMAGE', image: { hash }, imageScaleMode: 'FILL' }],
    },
  ];

  const reachedUrl = [];
  const missingImage = [];
  const missingPlaceholder = [];
  for (let codePoint = 0x00; codePoint <= SWEEP_LAST_CODE_POINT; codePoint++) {
    const character = String.fromCharCode(codePoint);
    const hash = HEX_PREFIX + character;
    const label = codePointLabel(codePoint);
    const html = renderCraftedFrame(frameWithHash(hash), '0:1', () => true);
    if (/^[0-9a-fA-F]$/.test(character)) {
      if (!html.includes(`background-image:url('images/${hash}')`)) missingImage.push(label);
      continue;
    }
    if (html.includes('url(')) reachedUrl.push(label);
    if (!html.includes('background-color:rgba(200,200,200,0.5);')) missingPlaceholder.push(label);
  }
  assert.deepEqual(reachedUrl, [], `a non-hex image hash reached url() for these code points: ${reachedUrl}`);
  assert.deepEqual(
    missingPlaceholder,
    [],
    `a refused hash did not fall through to the placeholder: ${missingPlaceholder}`
  );
  assert.deepEqual(missingImage, [], `a hex hash stopped rendering its image: ${missingImage}`);
});

test('a path-traversing image hash is refused before it reaches path.join or the emitted url()', () => {
  // The same refusal closes the traversal that the hash reached through
  // `path.join(directory, 'images', hashHex)` — probed separately from the
  // sweep because a separator is not a single code point.
  for (const hash of ['../../etc/passwd', 'a/../../secret', '..', '.', 'a'.repeat(129)]) {
    const html = renderCraftedFrame(
      [
        {
          _id: '0:1',
          type: 'FRAME',
          name: 'root',
          size: { x: 10, y: 10 },
          fillPaints: [{ visible: true, type: 'IMAGE', image: { hash }, imageScaleMode: 'FILL' }],
        },
      ],
      '0:1',
      () => true
    );
    assert.ok(!html.includes('url('), `${JSON.stringify(hash)} must never reach url():\n${html}`);
  }
});
