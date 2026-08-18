'use strict';

const assert = require('node:assert/strict');
const { execFileSync } = require('node:child_process');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');

const { ESLint } = require('eslint');
const prettier = require('prettier');

const TOOLS_ROOT = path.join(__dirname, '..', '..');
// The lint and format contract is rooted one level above `tools/`: both configs
// live at `design-prototype/` so that `tools/` and `templates/` sit inside one
// flat-config base path. A config rooted at `tools/` cannot reach `templates/`
// at all, which is the state CR-14 measured.
const DESIGN_ROOT = path.resolve(TOOLS_ROOT, '..');
const TEMPLATES_ROOT = path.join(DESIGN_ROOT, 'templates');
const PACKAGE_PATH = path.join(TOOLS_ROOT, 'package.json');

function packageManifest() {
  return JSON.parse(fs.readFileSync(PACKAGE_PATH, 'utf8'));
}

// The globs a script actually names, read out of the script string rather than
// restated here. CR-11's whole mechanism was a config whose `files` no longer
// matched what the script passed it, so a hand-written list in this file could
// drift the same way and report success while the gate reached nothing.
function scriptGlobs(scriptName) {
  const script = packageManifest().scripts[scriptName];
  assert.ok(script, `package.json must still declare a \`${scriptName}\` script`);
  return [...script.matchAll(/"([^"]+)"/g)].map(match => match[1]);
}

// `git ls-files` is the authority on what is shipped, so an untracked scratch
// file cannot make the gate look wider than it is and a tracked file cannot
// hide from it. Absolute paths throughout: a glob written `../templates/*.js`
// and a listing written `templates/proto-tools.js` are the same file.
function trackedUnder(directory) {
  return execFileSync('git', ['ls-files', '-z', '--', '.'], { cwd: directory, encoding: 'utf8' })
    .split('\0')
    .filter(Boolean)
    .map(relative => path.join(directory, relative));
}

function globToRegExp(glob) {
  // `**/` crosses directory separators, a single `*` does not, and every other
  // regex metacharacter is literal.
  let pattern = '';
  for (let index = 0; index < glob.length; index += 1) {
    if (glob[index] === '*' && glob[index + 1] === '*') {
      const slashed = glob[index + 2] === '/';
      pattern += slashed ? '(?:.*/)?' : '.*';
      index += slashed ? 2 : 1;
      continue;
    }
    if (glob[index] === '*') {
      pattern += '[^/]*';
      continue;
    }
    pattern += glob[index].replace(/[.+?^${}()|[\]\\]/g, '\\$&');
  }
  return new RegExp(`^${pattern}$`);
}

// A glob in the npm scripts is written relative to `tools/`, and several of them
// reach upward with `../`.
function expandGlob(glob, files) {
  const matcher = globToRegExp(path.resolve(TOOLS_ROOT, glob));
  return files.filter(file => matcher.test(file));
}

function templateSources() {
  return trackedUnder(TEMPLATES_ROOT).filter(file => file.endsWith('.js'));
}

function reachedBy(scriptName, files) {
  return new Set(scriptGlobs(scriptName).flatMap(glob => expandGlob(glob, files)));
}

async function ruleCountFor(eslint, file) {
  const config = await eslint.calculateConfigForFile(file);
  const rules = config && config.rules;
  return rules && typeof rules === 'object' ? Object.keys(rules).length : 0;
}

// CR-14 (v11): the shipped browser runtime under `design-prototype/templates/`
// is embedded verbatim into every generated prototype, and was outside both
// gates -- eslint refused it as "outside of base path" and prettier resolved no
// config for it at all, while `npm run format:check` still exited 0. The subject
// set is derived from git, never listed, so a fourth template joins the contract
// the moment it is committed.
test('every shipped template resolves a formatter config and a non-empty lint rule set', async () => {
  const templates = templateSources();
  assert.ok(templates.length > 0, 'the derived template set must not be empty');
  const eslint = new ESLint({ cwd: TOOLS_ROOT });
  for (const template of templates) {
    const name = path.relative(DESIGN_ROOT, template);
    const configPath = await prettier.resolveConfigFile(template);
    assert.ok(configPath, `prettier must resolve a config for ${name}`);
    assert.ok(fs.existsSync(configPath), `the config prettier resolved for ${name} must exist on disk`);
    assert.ok((await ruleCountFor(eslint, template)) > 0, `eslint must apply a non-empty rule set to ${name}`);
  }
});

// CR-14 from the other side: resolving a config is not the same as being handed
// to the gate. Both formatter scripts and the lint script must actually name the
// templates, or relocating the config buys nothing -- widening `files` alone
// still leaves them unreached.
test('the lint and format scripts all reach the shipped templates', () => {
  const templates = templateSources();
  assert.ok(templates.length > 0, 'the derived template set must not be empty');
  const tracked = [...trackedUnder(TOOLS_ROOT), ...trackedUnder(DESIGN_ROOT)];
  for (const scriptName of ['lint', 'format', 'format:check']) {
    const reached = reachedBy(scriptName, tracked);
    const unreached = templates.filter(template => !reached.has(template));
    assert.deepEqual(
      unreached.map(file => path.relative(DESIGN_ROOT, file)),
      [],
      `these shipped templates are outside \`npm run ${scriptName}\``
    );
  }
});

// CR-11 (v12): `files: ['*.js', 'test/**/*.js']` matched the top level only, so
// every file under `quality/` -- the npm-audit gate and the coverage ratchet --
// received zero rules and zero globals while `--debug` still printed "Linting
// code for quality/...". The invariant is a property of the whole derived set:
// every path the `lint` script names carries rules. No count of files and no
// count of rules appears here, so the assertion cannot go stale as either grows.
test('every file the lint script names receives a non-empty eslint rule set', async () => {
  const tracked = [...trackedUnder(TOOLS_ROOT), ...trackedUnder(DESIGN_ROOT)];
  const linted = [...reachedBy('lint', tracked)];
  assert.ok(linted.length > 0, 'the expanded lint subject set must not be empty');
  const eslint = new ESLint({ cwd: TOOLS_ROOT });
  const unruled = [];
  for (const file of linted) {
    if ((await ruleCountFor(eslint, file)) === 0) unruled.push(path.relative(DESIGN_ROOT, file));
  }
  assert.deepEqual(unruled.sort(), [], 'these files are named by `npm run lint` but match no rule-carrying config');
});
