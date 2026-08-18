#!/usr/bin/env node
'use strict';

// Refresh every derived prototype artifact from one command.
//
//   node tools/refresh.js [--fast] [--only changelog|usecases|previews|fig]
//
// This script deliberately orchestrates the existing generators instead of growing
// another browser/capture implementation. A prototype may opt into hub-preview
// regeneration by declaring a script in prototype.json:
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
// A prototype manifest is data, never an instruction, so it names the *script* and
// never the program: the leading "node" is a required declaration tag, the process
// actually spawned is always this Node executable (process.execPath), and the script
// must resolve inside the prototype root through the same converter-policy
// containment every other manifest-derived value in this file goes through. That
// containment limits what can run; the invocation-level opt-in decides whether any
// project-supplied script runs at all.
//
// Alternatively it can expose an existing `refresh:previews` npm script (in the
// prototype root or tools/). That route cannot be contained the same way — npm hands
// the script string to a shell. Both routes read executable choices from the same
// untrusted prototype root, so either one runs only when the operator says so in the
// invocation: --allow-package-scripts, or REFRESH_ALLOW_PACKAGE_SCRIPTS in the
// environment. Without it the step is skipped and the summary identifies the source
// it refused to run. converter-policy.js owns that decision and its reasoning.
//
// There is intentionally no fallback capture path here: the project that owns its hub
// previews owns the existing renderer too.

const crypto = require('crypto');
const fs = require('fs');
const path = require('path');
const { spawn } = require('child_process');
const {
  EXECUTION_OPT_IN,
  describeUntrustedValue,
  executionOptInGranted,
  resolveContainedPath,
} = require('./converter-policy.js');
class RefreshError extends Error {}

const ROOT = path.resolve(__dirname, '..');
const DEFAULT_TIMEOUT_MS = 5 * 60 * 1000;
const ARTIFACTS = ['changelog', 'usecases', 'previews', 'fig'];

const HELP = `Usage: node tools/refresh.js [--fast] [${EXECUTION_OPT_IN.flag}] [--only changelog|usecases|previews|fig]

Regenerates derived prototype artifacts in dependency order:
  changelog -> usecases -> hub previews -> Figma export

Options:
  --fast        Skip every browser-dependent step (use-case captures, hub previews, Figma export).
  --only <name> Refresh exactly one logical artifact; it does not run the other steps.
  ${EXECUTION_OPT_IN.flag}
                Allow a preview command read out of the prototype root to run. A
                prototype.json command is pinned to this Node executable and
                contained inside the root; npm hands a package.json script to a
                shell. Both are project-supplied execution and need this opt-in (or
                ${EXECUTION_OPT_IN.env} in the environment).
  --help        Show this help.

Use cases are opt-in for legacy prototypes. A configured product-contract.json
always regenerates the product and technical projections; usecases.json is then a
generated compatibility view. The Figma export needs prototype.json and its schema donor.
Hub preview generation must call a renderer already provided by the prototype:
declare refresh.previews.command in prototype.json as ["node", "<script inside the
prototype root>", ...arguments], or add a refresh:previews script to package.json or
tools/package.json. Pass ${EXECUTION_OPT_IN.flag} for either route. The manifest
names the script, never the program: the leading "node" is a declaration tag, this
Node executable is what actually runs, and the script must resolve inside the
prototype root.
`;

function parseArgs(argv) {
  const options = { allowPackageScripts: false, fast: false, only: null };
  for (let index = 0; index < argv.length; index++) {
    const arg = argv[index];
    if (arg === '--help' || arg === '-h') return { help: true };
    if (arg === '--fast') {
      options.fast = true;
      continue;
    }
    if (arg === EXECUTION_OPT_IN.flag) {
      options.allowPackageScripts = true;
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
  return resolveContainedPath(ROOT, value, label, { fs, path });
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

function contractTools() {
  return require('./build-implementation-spec.js');
}

function usecaseTools() {
  return require('./build-usecases.js');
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

// Every path fingerprint() is handed is one of a fixed set of names (docs/usecases among them,
// CR-33/v12), never a manifest-derived one — the manifest-derived paths already go through
// resolveContainedPath's realpath check. lstatSync (never statSync, which follows symlinks) is
// what makes a symlinked entry visible AS a symlink instead of as whatever it points at, both for
// the walk root itself and for every child the recursive walk considers. Because a symlink is
// never dereferenced here, a symlink cycle cannot recurse in this code at all — there is nothing
// left to stop it with an ELOOP, since the walk never follows one to find out what is on the other
// side.
function fingerprint(file) {
  let stat;
  try {
    stat = fs.lstatSync(file);
  } catch (_error) {
    return 'missing';
  }
  if (stat.isSymbolicLink()) {
    throw new RefreshError('refusing to fingerprint ' + file + ': it is a symlink, not the artifact itself');
  }
  if (stat.isFile()) return 'file:' + hashFile(file);
  if (!stat.isDirectory()) return 'other:' + stat.size + ':' + stat.mtimeMs;
  const parts = [];
  const walk = current => {
    for (const name of fs.readdirSync(current).sort()) {
      const child = path.join(current, name);
      const childStat = fs.lstatSync(child);
      const rel = path.relative(file, child).split(path.sep).join('/');
      if (childStat.isSymbolicLink()) {
        // Recorded by name only, never followed: a symlinked child changes the digest when it
        // appears, moves or disappears, but its target is never read and never walked, so a
        // hostile target outside the root contributes nothing to the hash and costs no IO.
        parts.push('symlink:' + rel);
      } else if (childStat.isDirectory()) {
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

// The lookup discovers, it does not decide: every plan it returns carries the script
// it came from and the requiresOptIn marker, because npm will run that string through
// a shell. refreshPreviews refuses any marked plan the operator did not ask for, so
// the gate sits on the plan rather than on the filename that produced it — the
// package.json under tools/ is inside the same untrusted root as the one above it.
function packagePreviewCommand(directories = [ROOT, __dirname]) {
  for (const directory of directories) {
    const file = path.join(directory, 'package.json');
    if (!fs.existsSync(file)) continue;
    const source = path.relative(ROOT, file) || 'package.json';
    const manifest = loadJson(file, source);
    if (
      !isPlainObject(manifest) ||
      !isPlainObject(manifest.scripts) ||
      typeof manifest.scripts['refresh:previews'] !== 'string'
    )
      continue;
    const plan = {
      command: 'npm',
      args: ['run', 'refresh:previews'],
      cwd: ROOT,
      timeoutMs: DEFAULT_TIMEOUT_MS,
      requiresOptIn: true,
      script: manifest.scripts['refresh:previews'],
      source,
    };
    if (directory === directories[0]) return plan;
    return { ...plan, args: ['--prefix', directory, 'run', 'refresh:previews'] };
  }
  return null;
}

function optInRequiredReason(plan) {
  const declaration =
    plan.source === 'prototype.json'
      ? ' declares refresh.previews.command ' + describeUntrustedValue(plan.script)
      : ' declares refresh:previews ' + describeUntrustedValue(plan.script) + ', which npm would hand to a shell';
  return (
    plan.source + declaration + '; pass ' + EXECUTION_OPT_IN.flag + ' or set ' + EXECUTION_OPT_IN.env + ' to run it'
  );
}

// The declaration tag a manifest must use where a shell would take a program name.
// It is matched exactly and then discarded: process.execPath is what gets spawned.
const DECLARED_INTERPRETER = 'node';

function declaredScriptPath(declared) {
  if (declared.length < 2) {
    throw new RefreshError(
      'prototype.json refresh.previews.command must name a script after "' + DECLARED_INTERPRETER + '"'
    );
  }
  const script = declared[1];
  // A node option is not a script: -e, --eval, -r and friends would hand the manifest
  // back the arbitrary execution the containment below exists to remove.
  if (script.startsWith('-')) {
    throw new RefreshError(
      'prototype.json refresh.previews.command[1] must be a script path inside the prototype root, not the option ' +
        script
    );
  }
  const resolved = relativePath(script, 'prototype.json refresh.previews.command[1]');
  if (!fs.existsSync(resolved) || !fs.statSync(resolved).isFile()) {
    throw new RefreshError(
      'prototype.json refresh.previews.command[1] names no file inside the prototype root: ' + script
    );
  }
  return resolved;
}

function declaredPreviewCommand(manifest) {
  const refresh = manifest && manifest.refresh;
  const previews = refresh && refresh.previews;
  if (previews == null) return null;
  if (!isPlainObject(previews)) throw new RefreshError('prototype.json refresh.previews must be an object');
  const declared = previews.command;
  if (!Array.isArray(declared) || declared.length === 0 || declared.some(part => typeof part !== 'string' || !part)) {
    throw new RefreshError('prototype.json refresh.previews.command must be a non-empty array of command arguments');
  }
  if (declared[0] !== DECLARED_INTERPRETER) {
    throw new RefreshError(
      'prototype.json refresh.previews.command[0] must be exactly "' +
        DECLARED_INTERPRETER +
        '": a prototype manifest declares a script, never the program to run (rejected ' +
        JSON.stringify(declared[0]) +
        ')'
    );
  }
  return {
    command: process.execPath,
    args: [declaredScriptPath(declared), ...declared.slice(2)],
    cwd: ROOT,
    timeoutMs: positiveTimeout(previews.timeoutMs, 'prototype.json refresh.previews.timeoutMs'),
    requiresOptIn: true,
    script: declared[1],
    source: 'prototype.json',
  };
}

function describeCommand(plan) {
  return [plan.command, ...plan.args].join(' ');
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

function canonicalContract(manifest, root = ROOT, loadTools = contractTools) {
  const declared =
    manifest && manifest.manifest && Object.prototype.hasOwnProperty.call(manifest.manifest, 'productContract');
  const defaultFile = path.join(root, 'product-contract.json');
  if (!declared && !fs.existsSync(defaultFile)) return null;
  return loadTools().loadCanonicalContract(root);
}

async function refreshUsecases(options, summary, canonical, dependencies = {}) {
  const root = dependencies.root || ROOT;
  const run = dependencies.run || spawnStep;
  const loadTools = dependencies.contractTools || contractTools;
  const loadUsecaseTools = dependencies.usecaseTools || usecaseTools;
  if (!shouldRun(options, 'usecases')) return skip(summary, 'usecases', 'not selected by --only');
  if (!canonical && !fs.existsSync(path.join(root, 'usecases.json')))
    return skip(summary, 'usecases', 'usecases.json is not configured');
  const files = [
    path.join(root, 'usecases.built.json'),
    path.join(root, 'docs', 'usecases.md'),
    path.join(root, 'docs', 'usecases'),
  ];
  if (canonical) {
    files.push(path.join(root, 'implementation-spec.built.json'));
    files.push(path.join(root, 'implementation-tests.built.json'));
    files.push(path.join(root, 'docs', 'implementation-spec.md'));
  }
  const before = files.map(fingerprint).join('|');
  if (canonical) {
    await run(
      'implementation-spec generator',
      process.execPath,
      [scriptPath('build-implementation-spec.js')],
      positiveTimeout(process.env.REFRESH_IMPLEMENTATION_SPEC_TIMEOUT_MS, 'REFRESH_IMPLEMENTATION_SPEC_TIMEOUT_MS'),
      root
    );
  }
  const args = [scriptPath('build-usecases.js')];
  if (options.fast) args.push('--no-capture');
  await run(
    'use-case generator',
    process.execPath,
    args,
    positiveTimeout(process.env.REFRESH_USECASES_TIMEOUT_MS, 'REFRESH_USECASES_TIMEOUT_MS'),
    root
  );
  if (canonical) {
    const { assertGeneratedJsonFresh } = loadTools();
    loadUsecaseTools().assertProductProjectionFresh(
      canonical.contract,
      path.join(root, 'usecases.built.json'),
      'usecases.built.json',
      { root, requireFull: true }
    );
    assertGeneratedJsonFresh(
      canonical.contract,
      path.join(root, 'implementation-spec.built.json'),
      'implementation-spec.built.json'
    );
    assertGeneratedJsonFresh(
      canonical.contract,
      path.join(root, 'implementation-tests.built.json'),
      'implementation-tests.built.json'
    );
    loadUsecaseTools().assertProductProjectionFresh(
      canonical.contract,
      path.join(root, 'docs', 'usecases', 'captures.manifest.json'),
      'captures.manifest.json',
      { root, requireFull: true }
    );
  }
  summary.usecases = {
    status: stateChanged(before, files.map(fingerprint).join('|')),
    detail: options.fast ? 'captures skipped by --fast' : undefined,
  };
}

async function refreshPreviews(options, summary, manifest, run = spawnStep, lookupPackaged = packagePreviewCommand) {
  if (!shouldRun(options, 'previews')) return skip(summary, 'previews', 'not selected by --only');
  if (options.fast) return skip(summary, 'previews', '--fast skips browser work');
  const command = declaredPreviewCommand(manifest && manifest.manifest) || lookupPackaged();
  if (!command) return skip(summary, 'previews', 'no preview command configured');
  // The single execution site, so the operator gate cannot be walked around by a
  // second caller: every plan carrying a project-supplied command runs only when
  // this invocation asked for it, whether containment can narrow that command or
  // not.
  // options.env is a test seam only: parseArgs never sets it, so a real run always
  // asks the process environment.
  if (command.requiresOptIn && !executionOptInGranted({ flag: options.allowPackageScripts, env: options.env }))
    return skip(summary, 'previews', optInRequiredReason(command));
  const before = fingerprintPreviews();
  await run('hub preview generator', command.command, command.args, command.timeoutMs, command.cwd);
  // A step that executed a program says so: reporting only `unchanged` hides the run
  // itself, which is exactly how an unconstrained declared command stayed invisible.
  summary.previews = {
    status: stateChanged(before, fingerprintPreviews()),
    detail: 'ran ' + describeCommand(command),
  };
}

async function refreshFig(options, summary, manifest, canonical, dependencies = {}) {
  const root = dependencies.root || ROOT;
  const run = dependencies.run || spawnStep;
  const resolve = dependencies.resolve || ((value, label) => resolveContainedPath(root, value, label, { fs, path }));
  const loadTools = dependencies.contractTools || contractTools;
  if (!shouldRun(options, 'fig')) return skip(summary, 'fig', 'not selected by --only');
  if (options.fast) return skip(summary, 'fig', '--fast skips browser work');
  if (!manifest) return skip(summary, 'fig', 'prototype.json is not configured');
  const schemaFrom = manifest.manifest.schemaFrom == null ? 'tools/.schema/canvas.fig' : manifest.manifest.schemaFrom;
  const donor = resolve(schemaFrom, 'prototype.json schemaFrom');
  if (!fs.existsSync(donor)) {
    const message = 'schema donor is not configured at ' + path.relative(root, donor);
    if (canonical) throw new RefreshError(message + '; refusing a contract-bound refresh with a stale .fig');
    return skip(summary, 'fig', message);
  }
  const out = manifest.manifest.out == null ? 'prototype.fig' : manifest.manifest.out;
  const output = resolve(out, 'prototype.json out');
  const before = fingerprint(output);
  await run(
    'frame dump',
    process.execPath,
    [scriptPath('dump-frames.js'), path.relative(root, manifest.file)],
    positiveTimeout(process.env.REFRESH_DUMP_TIMEOUT_MS, 'REFRESH_DUMP_TIMEOUT_MS'),
    root
  );
  await run(
    'Figma generator',
    process.execPath,
    [scriptPath('generate-fig.js'), path.relative(root, manifest.file), path.relative(root, output)],
    positiveTimeout(process.env.REFRESH_FIG_TIMEOUT_MS, 'REFRESH_FIG_TIMEOUT_MS'),
    root
  );
  const bindingFile = output + '.contract.json';
  if (canonical) {
    loadTools().writeArtifactBinding(canonical.contract, output, bindingFile, root);
    loadTools().assertArtifactBindingFresh(canonical.contract, output, bindingFile, root);
  }
  summary.fig = {
    status: stateChanged(before, fingerprint(output)),
    detail: canonical ? 'bound to ' + path.relative(root, bindingFile) : undefined,
  };
}

function assertMarkdownFresh(contract, file, label, loadTools = contractTools, dependencies = {}) {
  if (!fs.existsSync(file)) throw new RefreshError(label + ' is missing after regeneration');
  const text = fs.readFileSync(file, 'utf8');
  let expected;
  if (path.basename(file) === 'implementation-spec.md') {
    expected = loadTools().markdown(contract);
  } else if (path.basename(file) === 'usecases.md') {
    const root = dependencies.root || path.dirname(path.dirname(file));
    const loadUsecaseTools = dependencies.usecaseTools || usecaseTools;
    const product = loadJson(path.join(root, 'usecases.built.json'), 'usecases.built.json');
    const captures = loadJson(path.join(root, 'docs', 'usecases', 'captures.manifest.json'), 'captures.manifest.json');
    expected = loadUsecaseTools().expectedProductMarkdown(contract, root, file, product, captures);
  } else {
    throw new RefreshError(label + ' has no canonical Markdown projection validator');
  }
  if (text !== expected) {
    throw new RefreshError(label + ' is structurally stale or differs from the canonical generated projection');
  }
}

function writePackageHistory(canonical, manifest, options, dependencies = {}) {
  if (!canonical || options.only) return null;
  const root = dependencies.root || ROOT;
  const loadTools = dependencies.contractTools || contractTools;
  const loadUsecaseTools = dependencies.usecaseTools || usecaseTools;
  const resolve = dependencies.resolve || ((value, label) => resolveContainedPath(root, value, label, { fs, path }));
  const contract = canonical.contract;
  const required = [
    ['usecases.built.json', path.join(root, 'usecases.built.json')],
    ['implementation-spec.built.json', path.join(root, 'implementation-spec.built.json')],
    ['implementation-tests.built.json', path.join(root, 'implementation-tests.built.json')],
    ['captures.manifest.json', path.join(root, 'docs', 'usecases', 'captures.manifest.json')],
  ];
  const { assertGeneratedJsonFresh, contractMetadata, fileDigest, sealGeneratedPayload, stableIds, writeAtomic } =
    loadTools();
  for (const [label, file] of required) assertGeneratedJsonFresh(contract, file, label);
  loadUsecaseTools().assertProductProjectionFresh(
    contract,
    path.join(root, 'usecases.built.json'),
    'usecases.built.json',
    { root, requireFull: true }
  );
  loadUsecaseTools().assertProductProjectionFresh(
    contract,
    path.join(root, 'docs', 'usecases', 'captures.manifest.json'),
    'captures.manifest.json',
    { root, requireFull: true }
  );
  const markdownDependencies = { root, usecaseTools: loadUsecaseTools };
  assertMarkdownFresh(
    contract,
    path.join(root, 'docs', 'usecases.md'),
    'docs/usecases.md',
    loadTools,
    markdownDependencies
  );
  assertMarkdownFresh(
    contract,
    path.join(root, 'docs', 'implementation-spec.md'),
    'docs/implementation-spec.md',
    loadTools,
    markdownDependencies
  );
  const captures = loadJson(path.join(root, 'docs', 'usecases', 'captures.manifest.json'), 'captures.manifest.json');
  if (!options.fast && captures.captureMode !== 'complete') {
    throw new RefreshError('capture manifest is not complete after a publishable refresh');
  }

  const artifacts = required.map(([label, file]) => ({ path: label, digest: fileDigest(file) }));
  for (const relative of ['docs/usecases.md', 'docs/implementation-spec.md']) {
    const file = path.join(root, relative);
    artifacts.push({ path: relative, digest: fileDigest(file) });
  }
  if (manifest) {
    const out = manifest.manifest.out == null ? 'prototype.fig' : manifest.manifest.out;
    const fig = resolve(out, 'prototype.json out');
    const donor = resolve(
      manifest.manifest.schemaFrom == null ? 'tools/.schema/canvas.fig' : manifest.manifest.schemaFrom,
      'prototype.json schemaFrom'
    );
    if (!options.fast && fs.existsSync(donor)) {
      if (!fs.existsSync(fig) || !fs.existsSync(fig + '.contract.json')) {
        throw new RefreshError('contract-bound .fig or its binding is missing after regeneration');
      }
      loadTools().assertArtifactBindingFresh(contract, fig, fig + '.contract.json', root);
      artifacts.push({ path: path.relative(root, fig), digest: fileDigest(fig) });
      artifacts.push({ path: path.relative(root, fig + '.contract.json'), digest: fileDigest(fig + '.contract.json') });
    }
  }
  const history = sealGeneratedPayload({
    _generated: true,
    contract: contractMetadata(contract),
    stableIds: stableIds(contract),
    lineage: {
      previousRevision: contract.lineage.previousRevision,
      previousDigest: contract.lineage.previousDigest,
      changeId: contract.lineage.changeId,
      evidence: contract.lineage.evidence,
    },
    artifacts: artifacts.sort((left, right) => left.path.localeCompare(right.path)),
  });
  const output = path.join(root, 'prototype-package-history.json');
  writeAtomic(output, JSON.stringify(history, null, 2) + '\n');
  assertGeneratedJsonFresh(contract, output, 'prototype-package-history.json');
  return output;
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
    const canonical = canonicalContract(manifest);
    await refreshChangelog(options, summary);
    await refreshUsecases(options, summary, canonical);
    await refreshPreviews(options, summary, manifest);
    await refreshFig(options, summary, manifest, canonical);
    writePackageHistory(canonical, manifest, options);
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
  assertMarkdownFresh,
  canonicalContract,
  parseArgs,
  declaredPreviewCommand,
  describeCommand,
  fingerprint,
  fingerprintPreviews,
  packagePreviewCommand,
  refreshFig,
  refreshPreviews,
  refreshUsecases,
  writePackageHistory,
};
