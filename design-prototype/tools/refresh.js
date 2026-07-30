#!/usr/bin/env node
'use strict';

// Refresh every derived prototype artifact from one command.
//
//   node tools/refresh.js [--fast] [--only changelog|usecases|previews|fig]
//
// This script deliberately orchestrates the existing generators instead of growing
// another browser/capture implementation. A prototype may opt into hub-preview
// regeneration by declaring a safe command array in prototype.json:
//
//   {
//     "refresh": {
//       "previews": {
//         "command": ["node", "tools/capture-previews.js"],
//         "timeoutMs": 120000
//       }
//     }
//   }
//
// Alternatively it can expose an existing `refresh:previews` npm script (in the
// prototype root or tools/). There is intentionally no fallback capture path here:
// the project that owns its hub previews owns the existing renderer too.

const crypto = require('crypto');
const fs = require('fs');
const path = require('path');
const { spawn } = require('child_process');

class RefreshError extends Error {}

const ROOT = path.resolve(__dirname, '..');
const DEFAULT_TIMEOUT_MS = 5 * 60 * 1000;
const ARTIFACTS = ['changelog', 'usecases', 'previews', 'fig'];

const HELP = `Usage: node tools/refresh.js [--fast] [--only changelog|usecases|previews|fig]

Regenerates derived prototype artifacts in dependency order:
  changelog -> usecases -> hub previews -> Figma export

Options:
  --fast        Skip every browser-dependent step (use-case captures, hub previews, Figma export).
  --only <name> Refresh exactly one logical artifact; it does not run the other steps.
  --help        Show this help.

Use cases are opt-in: without usecases.json that step is reported as skipped. The
Figma export is also opt-in: it needs prototype.json and its declared schema donor.
Hub preview generation must call a renderer already provided by the prototype:
declare refresh.previews.command as a JSON argument array in prototype.json, or add
a refresh:previews script to package.json or tools/package.json.
`;

function parseArgs(argv) {
  const options = { fast: false, only: null };
  for (let index = 0; index < argv.length; index++) {
    const arg = argv[index];
    if (arg === '--help' || arg === '-h') return { help: true };
    if (arg === '--fast') {
      options.fast = true;
      continue;
    }
    if (arg === '--only') {
      const value = argv[++index];
      if (!ARTIFACTS.includes(value)) {
        throw new RefreshError('--only must name one of: ' + ARTIFACTS.join(', '));
      }
      options.only = value;
      continue;
    }
    throw new RefreshError('unknown option: ' + arg + ' (use --help)');
  }
  return options;
}

function isPlainObject(value) {
  return Boolean(value) && typeof value === 'object' && !Array.isArray(value);
}

function relativePath(value, label) {
  if (typeof value !== 'string' || !value.trim()) {
    throw new RefreshError(label + ' must be a non-empty relative path');
  }
  if (path.isAbsolute(value)) throw new RefreshError(label + ' must be relative to the prototype root');
  const resolved = path.resolve(ROOT, value);
  if (resolved !== ROOT && !resolved.startsWith(ROOT + path.sep)) {
    throw new RefreshError(label + ' escapes the prototype root');
  }
  return resolved;
}

function loadJson(file, label) {
  try {
    return JSON.parse(fs.readFileSync(file, 'utf8'));
  } catch (error) {
    throw new RefreshError('could not parse ' + label + ': ' + error.message);
  }
}

function loadManifest() {
  const file = path.join(ROOT, 'prototype.json');
  if (!fs.existsSync(file)) return null;
  const manifest = loadJson(file, 'prototype.json');
  if (!isPlainObject(manifest)) throw new RefreshError('prototype.json must contain an object');
  return { file, manifest };
}

function positiveTimeout(value, label) {
  if (value == null || value === '') return DEFAULT_TIMEOUT_MS;
  const timeout = Number(value);
  if (!Number.isFinite(timeout) || timeout <= 0)
    throw new RefreshError(label + ' must be a positive number of milliseconds');
  return Math.floor(timeout);
}

function scriptPath(name) {
  const script = path.join(__dirname, name);
  if (!fs.existsSync(script)) {
    throw new RefreshError('required generator is missing: tools/' + name);
  }
  return script;
}

function hashFile(file) {
  return crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex');
}

function fingerprint(file) {
  if (!fs.existsSync(file)) return 'missing';
  const stat = fs.statSync(file);
  if (stat.isFile()) return 'file:' + hashFile(file);
  if (!stat.isDirectory()) return 'other:' + stat.size + ':' + stat.mtimeMs;
  const parts = [];
  const walk = current => {
    for (const name of fs.readdirSync(current).sort()) {
      const child = path.join(current, name);
      const childStat = fs.statSync(child);
      const rel = path.relative(file, child).split(path.sep).join('/');
      if (childStat.isDirectory()) {
        parts.push('dir:' + rel);
        walk(child);
      } else if (childStat.isFile()) {
        parts.push('file:' + rel + ':' + hashFile(child));
      }
    }
  };
  walk(file);
  return 'dir:' + crypto.createHash('sha256').update(parts.join('\n')).digest('hex');
}

function fingerprintPreviews() {
  const previews = fs
    .readdirSync(ROOT)
    .filter(name => /^preview-.*\.png$/i.test(name))
    .sort()
    .map(name => name + ':' + hashFile(path.join(ROOT, name)));
  return crypto.createHash('sha256').update(previews.join('\n')).digest('hex');
}

function stateChanged(before, after) {
  return before === after ? 'unchanged' : 'changed';
}

function spawnStep(label, command, args, timeoutMs, cwd = ROOT) {
  return new Promise((resolve, reject) => {
    let settled = false;
    let timedOut = false;
    let killTimer = null;
    let timer = null;
    let child;
    const finish = error => {
      if (settled) return;
      settled = true;
      clearTimeout(timer);
      if (killTimer) clearTimeout(killTimer);
      if (error) reject(error);
      else resolve();
    };
    try {
      child = spawn(command, args, { cwd, stdio: 'inherit', shell: false });
    } catch (error) {
      finish(new RefreshError(label + ' could not start: ' + error.message));
      return;
    }
    timer = setTimeout(() => {
      timedOut = true;
      child.kill('SIGTERM');
      killTimer = setTimeout(() => child.kill('SIGKILL'), 5000);
    }, timeoutMs);
    child.once('error', error => finish(new RefreshError(label + ' could not start: ' + error.message)));
    child.once('close', (code, signal) => {
      if (timedOut) {
        finish(new RefreshError(label + ' timed out after ' + timeoutMs + ' ms'));
      } else if (code !== 0) {
        finish(
          new RefreshError(label + ' failed with exit code ' + (code == null ? String(signal || 'unknown') : code))
        );
      } else {
        finish();
      }
    });
  });
}

function shouldRun(options, artifact) {
  return !options.only || options.only === artifact;
}

function skip(summary, artifact, reason) {
  summary[artifact] = { status: 'skipped', reason };
}

function packagePreviewCommand() {
  for (const directory of [ROOT, __dirname]) {
    const file = path.join(directory, 'package.json');
    if (!fs.existsSync(file)) continue;
    const manifest = loadJson(file, path.relative(ROOT, file) || 'package.json');
    if (
      !isPlainObject(manifest) ||
      !isPlainObject(manifest.scripts) ||
      typeof manifest.scripts['refresh:previews'] !== 'string'
    )
      continue;
    if (directory === ROOT)
      return { command: 'npm', args: ['run', 'refresh:previews'], cwd: ROOT, timeoutMs: DEFAULT_TIMEOUT_MS };
    return {
      command: 'npm',
      args: ['--prefix', __dirname, 'run', 'refresh:previews'],
      cwd: ROOT,
      timeoutMs: DEFAULT_TIMEOUT_MS,
    };
  }
  return null;
}

function declaredPreviewCommand(manifest) {
  const refresh = manifest && manifest.refresh;
  const previews = refresh && refresh.previews;
  if (previews == null) return null;
  if (!isPlainObject(previews)) throw new RefreshError('prototype.json refresh.previews must be an object');
  if (
    !Array.isArray(previews.command) ||
    previews.command.length === 0 ||
    previews.command.some(part => typeof part !== 'string' || !part)
  ) {
    throw new RefreshError('prototype.json refresh.previews.command must be a non-empty array of command arguments');
  }
  return {
    command: previews.command[0],
    args: previews.command.slice(1),
    cwd: ROOT,
    timeoutMs: positiveTimeout(previews.timeoutMs, 'prototype.json refresh.previews.timeoutMs'),
  };
}

async function refreshChangelog(options, summary) {
  if (!shouldRun(options, 'changelog')) return skip(summary, 'changelog', 'not selected by --only');
  const output = path.join(ROOT, 'changelog.json');
  const before = fingerprint(output);
  await spawnStep(
    'changelog generator',
    process.execPath,
    [scriptPath('build-changelog.js')],
    positiveTimeout(process.env.REFRESH_CHANGELOG_TIMEOUT_MS, 'REFRESH_CHANGELOG_TIMEOUT_MS')
  );
  summary.changelog = { status: stateChanged(before, fingerprint(output)) };
}

async function refreshUsecases(options, summary) {
  if (!shouldRun(options, 'usecases')) return skip(summary, 'usecases', 'not selected by --only');
  if (!fs.existsSync(path.join(ROOT, 'usecases.json')))
    return skip(summary, 'usecases', 'usecases.json is not configured');
  const files = [
    path.join(ROOT, 'usecases.built.json'),
    path.join(ROOT, 'docs', 'usecases.md'),
    path.join(ROOT, 'docs', 'usecases'),
  ];
  const before = files.map(fingerprint).join('|');
  const args = [scriptPath('build-usecases.js')];
  if (options.fast) args.push('--no-capture');
  await spawnStep(
    'use-case generator',
    process.execPath,
    args,
    positiveTimeout(process.env.REFRESH_USECASES_TIMEOUT_MS, 'REFRESH_USECASES_TIMEOUT_MS')
  );
  summary.usecases = {
    status: stateChanged(before, files.map(fingerprint).join('|')),
    detail: options.fast ? 'captures skipped by --fast' : undefined,
  };
}

async function refreshPreviews(options, summary, manifest) {
  if (!shouldRun(options, 'previews')) return skip(summary, 'previews', 'not selected by --only');
  if (options.fast) return skip(summary, 'previews', '--fast skips browser work');
  const command = declaredPreviewCommand(manifest && manifest.manifest) || packagePreviewCommand();
  if (!command) return skip(summary, 'previews', 'no preview command configured');
  const before = fingerprintPreviews();
  await spawnStep('hub preview generator', command.command, command.args, command.timeoutMs, command.cwd);
  summary.previews = { status: stateChanged(before, fingerprintPreviews()) };
}

async function refreshFig(options, summary, manifest) {
  if (!shouldRun(options, 'fig')) return skip(summary, 'fig', 'not selected by --only');
  if (options.fast) return skip(summary, 'fig', '--fast skips browser work');
  if (!manifest) return skip(summary, 'fig', 'prototype.json is not configured');
  const schemaFrom = manifest.manifest.schemaFrom == null ? 'tools/.schema/canvas.fig' : manifest.manifest.schemaFrom;
  const donor = relativePath(schemaFrom, 'prototype.json schemaFrom');
  if (!fs.existsSync(donor))
    return skip(summary, 'fig', 'schema donor is not configured at ' + path.relative(ROOT, donor));
  const out = manifest.manifest.out == null ? 'prototype.fig' : manifest.manifest.out;
  const output = relativePath(out, 'prototype.json out');
  const before = fingerprint(output);
  await spawnStep(
    'frame dump',
    process.execPath,
    [scriptPath('dump-frames.js'), path.relative(ROOT, manifest.file)],
    positiveTimeout(process.env.REFRESH_DUMP_TIMEOUT_MS, 'REFRESH_DUMP_TIMEOUT_MS')
  );
  await spawnStep(
    'Figma generator',
    process.execPath,
    [scriptPath('generate-fig.js'), path.relative(ROOT, manifest.file), path.relative(ROOT, output)],
    positiveTimeout(process.env.REFRESH_FIG_TIMEOUT_MS, 'REFRESH_FIG_TIMEOUT_MS')
  );
  summary.fig = { status: stateChanged(before, fingerprint(output)) };
}

function printSummary(summary) {
  console.log('\nRefresh summary:');
  for (const artifact of ARTIFACTS) {
    const entry = summary[artifact] || { status: 'skipped', reason: 'not reached after a previous failure' };
    const extra = entry.reason || entry.detail;
    console.log('  ' + artifact + ': ' + entry.status + (extra ? ' (' + extra + ')' : ''));
  }
}

async function main() {
  let options;
  const summary = {};
  try {
    options = parseArgs(process.argv.slice(2));
    if (options.help) {
      process.stdout.write(HELP);
      return;
    }
    const manifest = loadManifest();
    await refreshChangelog(options, summary);
    await refreshUsecases(options, summary);
    await refreshPreviews(options, summary, manifest);
    await refreshFig(options, summary, manifest);
    printSummary(summary);
  } catch (error) {
    const target = options && options.only;
    if (target && !summary[target]) summary[target] = { status: 'failed', reason: error.message };
    else {
      const incomplete = ARTIFACTS.find(artifact => shouldRun(options || {}, artifact) && !summary[artifact]);
      if (incomplete) summary[incomplete] = { status: 'failed', reason: error.message };
    }
    printSummary(summary);
    console.error('refresh: ' + (error && error.message ? error.message : String(error)));
    process.exitCode = 1;
  }
}

if (require.main === module) main();

module.exports = {
  RefreshError,
  parseArgs,
  declaredPreviewCommand,
  fingerprint,
  fingerprintPreviews,
};
