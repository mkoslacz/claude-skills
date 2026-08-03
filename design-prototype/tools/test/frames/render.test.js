'use strict';

const assert = require('node:assert/strict');
const test = require('node:test');
const path = require('node:path');

const { renderFrames } = require('../../render.js');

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
