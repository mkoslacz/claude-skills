'use strict';

const crypto = require('crypto');
const fs = require('fs');
const path = require('path');

// Evidence and path helpers shared by the quality checkers. Each checker owns
// its own error taxonomy, so the helpers that can fail take the caller's error
// class and code instead of inventing a third one — the logic lives here once,
// the diagnosis stays where the reader expects it.

function digest(buffer) {
  return `sha256:${crypto.createHash('sha256').update(buffer).digest('hex')}`;
}

// True when `candidate` is `directory` itself or lies beneath it.
function inside(directory, candidate) {
  const relative = path.relative(directory, candidate);
  return relative === '' || (!relative.startsWith(`..${path.sep}`) && relative !== '..' && !path.isAbsolute(relative));
}

// The object shape every baseline and report node must have: not null, not an
// array, not a primitive.
function isPlainObject(value) {
  return Boolean(value) && typeof value === 'object' && !Array.isArray(value);
}

function realDirectory(directory, label, ErrorClass, code) {
  try {
    const resolved = fs.realpathSync(directory);
    if (!fs.statSync(resolved).isDirectory()) {
      throw new ErrorClass(code, `${label} is not a directory`);
    }
    return resolved;
  } catch (error) {
    if (error instanceof ErrorClass) throw error;
    throw new ErrorClass(code, `${label} is unavailable`);
  }
}

// The nearest ancestor holding a .git entry; the resolved root itself when the
// walk reaches the filesystem root without finding one.
function repositoryRoot(root, label, ErrorClass, code) {
  let candidate = realDirectory(root, label, ErrorClass, code);
  while (true) {
    if (fs.existsSync(path.join(candidate, '.git'))) return candidate;
    const parent = path.dirname(candidate);
    if (parent === candidate) return realDirectory(root, label, ErrorClass, code);
    candidate = parent;
  }
}

module.exports = {
  digest,
  inside,
  isPlainObject,
  realDirectory,
  repositoryRoot,
};
