'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const test = require('node:test');

const { build, ToolError } = require('../../build-changelog.js');

function entry(sha, files, subject = sha) {
  return {
    body: 'Details for ' + subject,
    date: '2026-07-30',
    files,
    sha,
    short: sha.slice(0, 7),
    subject,
  };
}

function logRecord(record) {
  return `\x1e${record.sha}\0${record.short}\0${record.date}\0${record.subject}\0${record.body}\0${record.files.join('\0')}\0`;
}

function tagRecord({ tag, target, annotated = false }) {
  return annotated
    ? [tag, 'tag', 'tag-object-' + tag, 'commit', target].join('\0')
    : [tag, 'commit', target, '', ''].join('\0');
}

function graphRecord(sha, ...parents) {
  return [sha, ...parents].join(' ');
}

function createFakeGit({
  history = [],
  merges = [],
  origin = null,
  root = '/fake/repository',
  shallow = 'false',
  tags = [],
  graph = [],
}) {
  const calls = [];
  const runner = {
    calls,
    run(args, cwd, message, input) {
      calls.push({ args, cwd, input, kind: 'run', message });
      if (args[0] === 'rev-parse' && args[1] === '--is-shallow-repository') return shallow;
      if (args[0] === 'log') {
        const count = Number(args.find(argument => argument.startsWith('--max-count=')).slice('--max-count='.length));
        const skip = Number(args.find(argument => argument.startsWith('--skip=')).slice('--skip='.length));
        const source = args.includes('--no-merges') ? history : [...merges, ...history];
        return source
          .slice(skip, skip + count)
          .map(logRecord)
          .join('');
      }
      if (args[0] === 'for-each-ref') return tags.map(tagRecord).join('\n');
      if (args[0] === 'rev-list') return graph.join('\n');
      throw new Error('unexpected Git command: ' + args.join(' '));
    },
    tryRun(args, cwd) {
      calls.push({ args, cwd, kind: 'tryRun' });
      if (args[0] === 'rev-parse' && args[1] === '--show-toplevel') return root;
      if (args[0] === 'remote' && args[1] === 'get-url' && args[2] === 'origin') return origin;
      throw new Error('unexpected optional Git command: ' + args.join(' '));
    },
  };
  return runner;
}

function callsFor(runner, command) {
  return runner.calls.filter(call => call.args[0] === command);
}

function runFixture(t, gitRunner, options, historyBatchSize) {
  const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'build-changelog-test-'));
  t.after(() => fs.rmSync(directory, { force: true, recursive: true }));
  const result = build(options, directory, {
    gitRunner,
    historyBatchSize,
    now: () => new Date('2026-07-30T12:00:00.000Z'),
  });
  return { directory, result };
}

test('batches non-merge history, filters generated-only commits before the visible limit, and keeps no-origin output atomic', t => {
  const gitRunner = createFakeGit({
    history: [
      entry('generated-new', ['changelog.json']),
      entry('useful-new', ['changelog.json', 'index.html'], 'add a real screen'),
      entry('generated-old', ['docs/usecases.md']),
      entry('useful-old', ['checkout.html'], 'improve checkout'),
    ],
    merges: [entry('merge-commit', ['merge.html'], 'Merge side branch')],
  });
  const { directory, result } = runFixture(t, gitRunner, { limit: 2, out: 'nested/changelog.json' }, 2);

  assert.deepEqual(
    result.document.entries.map(({ sha, subject, screens, round, url }) => ({ sha, subject, screens, round, url })),
    [
      {
        sha: 'useful-new',
        subject: 'add a real screen',
        screens: ['index.html'],
        round: 'unreleased',
        url: null,
      },
      {
        sha: 'useful-old',
        subject: 'improve checkout',
        screens: ['checkout.html'],
        round: 'unreleased',
        url: null,
      },
    ]
  );
  assert.equal(result.document.repository, null);
  assert.deepEqual(JSON.parse(fs.readFileSync(result.output, 'utf8')), result.document);
  assert.deepEqual(
    fs.readdirSync(path.dirname(result.output)).filter(name => name.includes('.tmp-')),
    []
  );

  const logCalls = callsFor(gitRunner, 'log');
  assert.equal(logCalls.length, 2);
  assert.deepEqual(
    logCalls.map(call =>
      call.args.filter(argument => argument.startsWith('--skip=') || argument.startsWith('--max-count='))
    ),
    [
      ['--max-count=2', '--skip=0'],
      ['--max-count=2', '--skip=2'],
    ]
  );
  assert.ok(logCalls.every(call => call.args.includes('--no-merges')));
  assert.equal(callsFor(gitRunner, 'for-each-ref').length, 1);
  assert.equal(callsFor(gitRunner, 'rev-list').length, 0);
  assert.equal(callsFor(gitRunner, 'merge-base').length, 0);
});

test('maps each retained commit to the closest containing round tag with annotated, case-insensitive, and tie behavior', t => {
  const gitRunner = createFakeGit({
    history: [entry('newer', ['newer.html']), entry('entry', ['entry.html']), entry('older', ['older.html'])],
    tags: [
      { tag: 'RAlpha', target: 'round-alpha', annotated: true },
      { tag: 'rBeta', target: 'round-beta' },
      { tag: 'r-old', target: 'older' },
      { tag: 'release', target: 'round-alpha' },
    ],
    graph: [
      graphRecord('newer', 'entry'),
      graphRecord('round-alpha', 'entry'),
      graphRecord('round-beta', 'entry'),
      graphRecord('entry', 'older'),
      graphRecord('older'),
    ],
  });
  const { result } = runFixture(t, gitRunner, { limit: 3, out: 'changelog.json' }, 10);

  assert.deepEqual(
    result.document.entries.map(({ sha, round }) => ({ sha, round })),
    [
      { sha: 'newer', round: 'unreleased' },
      { sha: 'entry', round: 'RAlpha' },
      { sha: 'older', round: 'r-old' },
    ]
  );
  assert.equal(callsFor(gitRunner, 'for-each-ref').length, 1);
  assert.equal(callsFor(gitRunner, 'rev-list').length, 1);
  assert.equal(callsFor(gitRunner, 'merge-base').length, 0);
  assert.deepEqual(
    callsFor(gitRunner, 'rev-list')[0].input.trim().split('\n').sort(),
    ['entry', 'newer', 'older', 'round-alpha', 'round-beta'].sort()
  );
});

test('preserves rev-list distance semantics through a merged future round without a per-entry subprocess', t => {
  const gitRunner = createFakeGit({
    history: [entry('base', ['base.html'])],
    tags: [
      { tag: 'R-heavy', target: 'heavy-tip' },
      { tag: 'r-chain', target: 'chain-3' },
    ],
    graph: [
      graphRecord('heavy-tip', 'merge'),
      graphRecord('merge', 'direct', 'side-3'),
      graphRecord('direct', 'base'),
      graphRecord('side-3', 'side-2'),
      graphRecord('side-2', 'side-1'),
      graphRecord('side-1', 'base'),
      graphRecord('chain-3', 'chain-2'),
      graphRecord('chain-2', 'chain-1'),
      graphRecord('chain-1', 'base'),
      graphRecord('base'),
    ],
  });
  const { result } = runFixture(t, gitRunner, { limit: 1, out: 'changelog.json' }, 1);

  // `R-heavy` has the same shortest parent path length as `r-chain`, but its
  // legacy `git rev-list --count base..tag` distance includes the merged side
  // branch. The old tool therefore chose r-chain, which the batched map keeps.
  assert.equal(result.document.entries[0].round, 'r-chain');
  assert.equal(callsFor(gitRunner, 'rev-list').length, 1);
  assert.equal(callsFor(gitRunner, 'merge-base').length, 0);
});

test('keeps Git call growth proportional to history batches instead of retained entries times tags', t => {
  const history = [
    entry('c11', ['changelog.json']),
    entry('c10', ['c10.html']),
    entry('c9', ['docs/usecases.md']),
    entry('c8', ['preview-c8.png']),
    entry('c7', ['c7.html']),
    entry('c6', ['usecases.built.json']),
    entry('c5', ['c5.html']),
    entry('c4', ['c4.html']),
    entry('c3', ['c3.html']),
  ];
  const tags = Array.from({ length: 24 }, (_, index) => ({
    tag: 'r' + String(index).padStart(2, '0'),
    target: 'round-tip',
  }));
  const graph = [graphRecord('round-tip', 'c11')];
  for (let index = 11; index > 0; index -= 1) graph.push(graphRecord('c' + index, 'c' + (index - 1)));
  graph.push(graphRecord('c0'));
  const gitRunner = createFakeGit({ history, tags, graph });
  const { result } = runFixture(t, gitRunner, { limit: 4, out: 'changelog.json' }, 3);

  assert.deepEqual(
    result.document.entries.map(({ sha, round }) => ({ sha, round })),
    [
      { sha: 'c10', round: 'r00' },
      { sha: 'c7', round: 'r00' },
      { sha: 'c5', round: 'r00' },
      { sha: 'c4', round: 'r00' },
    ]
  );
  assert.equal(callsFor(gitRunner, 'log').length, 3);
  assert.equal(callsFor(gitRunner, 'for-each-ref').length, 1);
  assert.equal(callsFor(gitRunner, 'rev-list').length, 1);
  assert.equal(callsFor(gitRunner, 'merge-base').length, 0);
  assert.equal(callsFor(gitRunner, 'rev-list').filter(call => call.args.includes('--count')).length, 0);
  assert.equal(gitRunner.calls.filter(call => call.kind === 'run').length, 6);
});

test('writes the established empty changelog shape without asking Git for round relationships', t => {
  const gitRunner = createFakeGit({ history: [] });
  const { result } = runFixture(t, gitRunner, { limit: 2, out: 'changelog.json' }, 2);

  assert.deepEqual(result.document.entries, []);
  assert.equal(callsFor(gitRunner, 'log').length, 1);
  assert.equal(callsFor(gitRunner, 'for-each-ref').length, 0);
  assert.equal(callsFor(gitRunner, 'rev-list').length, 0);
});

test('refuses shallow history before it can read batches or write output', () => {
  const gitRunner = createFakeGit({ shallow: 'true' });

  assert.throws(
    () => build({ limit: 1, out: 'changelog.json' }, '/fake/output', { gitRunner }),
    error =>
      error instanceof ToolError &&
      error.message === 'Git history is shallow; fetch full history before generating the changelog'
  );
  assert.equal(callsFor(gitRunner, 'log').length, 0);
});
