'use strict';

const assert = require('node:assert/strict');
const { EventEmitter } = require('node:events');
const test = require('node:test');

const {
  DEFAULT_FRAME_TIMEOUT_MS,
  FRAME_TERMINATION_GRACE_MS,
  FrameDumpError,
  MAX_FRAME_TIMEOUT_MS,
  MAX_JOBS,
  main,
  resolveConfig,
  runOne,
  runQueue,
} = require('../../dump-frames.js');

// `process.kill(-pid, ...)` needs a real POSIX process group signal; skip the group-specific
// assertions on Windows, matching GROUP_SIGNALS_SUPPORTED in dump-frames.js itself.
const GROUP_SIGNALS_SUPPORTED = process.platform !== 'win32';

const JOB = {
  id: 'home',
  url: 'file:///prototype.html?nopanel=1',
  width: 1440,
  out: '/dumps/dump-home.json',
};

function createFrameFs({ temporaryOutput = true, renameError } = {}) {
  const calls = { rename: [], unlink: [] };
  return {
    calls,
    existsSync(file) {
      return temporaryOutput && file.includes('.tmp-');
    },
    renameSync(source, target) {
      calls.rename.push([source, target]);
      if (renameError) throw renameError;
      temporaryOutput = false;
    },
    unlinkSync(file) {
      calls.unlink.push(file);
      if (!temporaryOutput) throw new Error('ENOENT');
      temporaryOutput = false;
    },
  };
}

function createManifestFs(manifest) {
  const calls = { mkdir: 0 };
  return {
    calls,
    existsSync(file) {
      return file.endsWith('prototype.json');
    },
    readFileSync() {
      return JSON.stringify(manifest);
    },
    mkdirSync() {
      calls.mkdir++;
    },
  };
}

function createChild({ pid = 4321 } = {}) {
  const child = new EventEmitter();
  child.pid = pid;
  child.killSignals = [];
  child.kill = signal => {
    child.killSignals.push(signal);
  };
  return child;
}

function createProcessKill() {
  const calls = [];
  const processKill = (pid, signal) => {
    calls.push([pid, signal]);
  };
  processKill.calls = calls;
  return processKill;
}

function createTimers() {
  const entries = [];
  const cleared = [];
  return {
    cleared,
    entries,
    clearTimeout(timer) {
      timer.cleared = true;
      cleared.push(timer);
    },
    setTimeout(callback, delay) {
      const timer = { callback, delay, cleared: false };
      entries.push(timer);
      return timer;
    },
  };
}

function frameDependencies({ child, fs, timers, logs = [], processKill = createProcessKill() }) {
  return {
    clearTimeout: timers.clearTimeout,
    fs,
    log: message => logs.push(message),
    pid: 123,
    processKill,
    random: () => 0.5,
    setTimeout: timers.setTimeout,
    spawn: () => child,
    timeoutMs: 2_000,
  };
}

async function flushPromises() {
  for (let index = 0; index < 5; index++) await Promise.resolve();
}

test('resolveConfig applies environment precedence and rejects non-finite, non-integer, and out-of-range settings', () => {
  assert.deepEqual(resolveConfig({ JOBS: '2', FRAME_TIMEOUT_MS: '2000' }, { jobs: 4, frameTimeoutMs: 4000 }), {
    jobs: 2,
    frameTimeoutMs: 2000,
  });
  assert.deepEqual(resolveConfig({}, { jobs: 4, frameTimeoutMs: 4000 }), { jobs: 4, frameTimeoutMs: 4000 });
  assert.deepEqual(resolveConfig({}, {}), { jobs: 3, frameTimeoutMs: DEFAULT_FRAME_TIMEOUT_MS });

  for (const invalid of ['NaN', 'Infinity', '0', '-1', '1.5', ' ', String(MAX_JOBS + 1)]) {
    assert.throws(() => resolveConfig({ JOBS: invalid }, {}), FrameDumpError);
  }
  for (const invalid of ['NaN', 'Infinity', '0', '-1', '1.5', ' ', String(MAX_FRAME_TIMEOUT_MS + 1)]) {
    assert.throws(() => resolveConfig({ FRAME_TIMEOUT_MS: invalid }, {}), FrameDumpError);
  }
  assert.throws(() => resolveConfig({}, { jobs: 1.5 }), FrameDumpError);
  assert.throws(() => resolveConfig({}, { frameTimeoutMs: Infinity }), FrameDumpError);
  assert.throws(() => resolveConfig({}, { jobs: true }), FrameDumpError);
});

test('invalid settings stop before creating the dump directory or spawning a child', async () => {
  const invalidSettings = [
    ['JOBS', 'NaN'],
    ['JOBS', 'Infinity'],
    ['JOBS', '0'],
    ['JOBS', '-1'],
    ['JOBS', '1.5'],
    ['JOBS', String(MAX_JOBS + 1)],
    ['FRAME_TIMEOUT_MS', 'NaN'],
    ['FRAME_TIMEOUT_MS', 'Infinity'],
    ['FRAME_TIMEOUT_MS', '0'],
    ['FRAME_TIMEOUT_MS', '-1'],
    ['FRAME_TIMEOUT_MS', '1.5'],
    ['FRAME_TIMEOUT_MS', String(MAX_FRAME_TIMEOUT_MS + 1)],
  ];

  for (const [setting, value] of invalidSettings) {
    const fs = createManifestFs({ rows: [{ frames: [JOB] }] });
    let spawned = 0;
    await assert.rejects(
      main(['prototype.json'], {
        env: { [setting]: value },
        fs,
        log: () => {},
        spawn: () => {
          spawned++;
          return createChild();
        },
      }),
      FrameDumpError
    );
    assert.equal(fs.calls.mkdir, 0, setting + '=' + value + ' created a directory');
    assert.equal(spawned, 0, setting + '=' + value + ' spawned a child');
  }
});

test('runOne promotes a temporary output only after an ordinary clean close', async () => {
  const child = createChild();
  const fs = createFrameFs();
  const timers = createTimers();
  const logs = [];
  const resultPromise = runOne(JOB, frameDependencies({ child, fs, timers, logs }));

  assert.equal(timers.entries.length, 1);
  assert.equal(timers.entries[0].delay, 2_000);
  child.emit('close', 0);
  const result = await resultPromise;

  assert.deepEqual(result, { ok: true, job: JOB });
  assert.deepEqual(fs.calls.rename, [[JOB.out + '.tmp-123-i', JOB.out]]);
  assert.deepEqual(fs.calls.unlink, []);
  assert.equal(timers.cleared.length, 1);
  assert.deepEqual(logs, ['  ok   home']);
});

test('runOne cleans temporary output when spawn throws synchronously', async () => {
  const fs = createFrameFs();
  const timers = createTimers();
  const logs = [];
  const result = await runOne(JOB, {
    ...frameDependencies({ child: createChild(), fs, timers, logs }),
    spawn: () => {
      throw new Error('spawn denied');
    },
  });

  assert.equal(result.ok, false);
  assert.equal(result.reason, 'error');
  assert.equal(timers.entries.length, 0);
  assert.equal(fs.calls.unlink.length, 1);
  assert.equal(fs.calls.rename.length, 0);
  assert.equal(logs.length, 1);
});

test('runOne settles once when error is followed by close', async () => {
  const child = createChild();
  const fs = createFrameFs();
  const timers = createTimers();
  const logs = [];
  const resultPromise = runOne(JOB, frameDependencies({ child, fs, timers, logs }));

  child.emit('error', new Error('browser unavailable'));
  child.emit('close', 0);
  const result = await resultPromise;

  assert.equal(result.ok, false);
  assert.equal(result.reason, 'error');
  assert.equal(fs.calls.unlink.length, 1);
  assert.equal(fs.calls.rename.length, 0);
  assert.equal(timers.cleared.length, 1);
  assert.equal(logs.length, 1);
});

test('runOne settles once on timeout and ignores a later clean close', async () => {
  const child = createChild();
  const fs = createFrameFs();
  const timers = createTimers();
  const logs = [];
  const resultPromise = runOne(JOB, frameDependencies({ child, fs, timers, logs }));

  timers.entries[0].callback();
  const result = await resultPromise;
  child.emit('close', 0);

  assert.equal(result.ok, false);
  assert.equal(result.reason, 'timeout');
  // The promise settles on the SIGTERM step alone (IMPL-29): the grace-window SIGKILL below is a
  // separate, later timer that this test never fires, so only the softer signal has gone out yet.
  assert.deepEqual(child.killSignals, ['SIGTERM']);
  assert.equal(fs.calls.unlink.length, 1);
  assert.equal(fs.calls.rename.length, 0);
  assert.equal(timers.cleared.length, 1);
  assert.equal(logs.length, 1);
});

test('the frame child is spawned detached so its process group can be signalled', async () => {
  const fs = createFrameFs();
  const timers = createTimers();
  let spawnOptions;
  const resultPromise = runOne(JOB, {
    ...frameDependencies({ child: createChild(), fs, timers }),
    spawn: (execPath, args, options) => {
      spawnOptions = options;
      return createChild();
    },
  });

  assert.equal(spawnOptions.detached, true);
  timers.entries[0].callback();
  await resultPromise;
});

test('a frame timeout sends SIGTERM immediately and, after the grace window, SIGKILLs the child and its process group', async () => {
  const child = createChild({ pid: 4321 });
  const fs = createFrameFs();
  const timers = createTimers();
  const processKill = createProcessKill();
  const resultPromise = runOne(JOB, frameDependencies({ child, fs, timers, processKill }));

  timers.entries[0].callback();
  const result = await resultPromise;

  assert.equal(result.reason, 'timeout');
  assert.deepEqual(child.killSignals, ['SIGTERM']);
  assert.equal(processKill.calls.length, 0, 'the group SIGKILL must wait for the grace window');
  assert.equal(timers.entries.length, 2, 'the grace-window SIGKILL must be its own later timer');
  assert.equal(timers.entries[1].delay, FRAME_TERMINATION_GRACE_MS);

  timers.entries[1].callback();

  assert.deepEqual(child.killSignals, ['SIGTERM', 'SIGKILL']);
  if (GROUP_SIGNALS_SUPPORTED) {
    assert.deepEqual(processKill.calls, [[-4321, 'SIGKILL']]);
  } else {
    assert.deepEqual(processKill.calls, []);
  }
});

test('the grace-window group SIGKILL is refused for an invalid pid and swallows an already-gone group', async () => {
  // A non-positive pid: the guard refuses to signal at all, matching killCoverageProcessGroup's
  // own non-integer/non-positive-pid refusal. (0 rather than undefined: createChild's default
  // parameter would silently substitute its own pid for an explicit `undefined`.)
  {
    const child = createChild({ pid: 0 });
    const fs = createFrameFs();
    const timers = createTimers();
    const processKill = createProcessKill();
    const resultPromise = runOne(JOB, frameDependencies({ child, fs, timers, processKill }));
    timers.entries[0].callback();
    await resultPromise;
    timers.entries[1].callback();
    assert.deepEqual(processKill.calls, []);
  }

  // An already-exited group throws ESRCH, which is swallowed rather than propagated.
  if (GROUP_SIGNALS_SUPPORTED) {
    const child = createChild({ pid: 4322 });
    const fs = createFrameFs();
    const timers = createTimers();
    const esrch = Object.assign(new Error('No such process'), { code: 'ESRCH' });
    const processKill = () => {
      throw esrch;
    };
    const resultPromise = runOne(JOB, frameDependencies({ child, fs, timers, processKill }));
    timers.entries[0].callback();
    await resultPromise;
    assert.doesNotThrow(() => timers.entries[1].callback());
  }
});

test('runQueue enforces the job cap and releases slots as jobs settle', async () => {
  const queue = Array.from({ length: 5 }, (_, index) => ({ ...JOB, id: 'frame-' + index }));
  const pending = [];
  let active = 0;
  let maximumActive = 0;
  let started = 0;
  const completion = runQueue(
    queue,
    { jobs: 2, frameTimeoutMs: 2_000 },
    {
      log: () => {},
      runOne(job, deps) {
        assert.equal(deps.timeoutMs, 2_000);
        active++;
        started++;
        maximumActive = Math.max(maximumActive, active);
        return new Promise(resolve => {
          pending.push(() => {
            active--;
            resolve({ ok: true, job });
          });
        });
      },
    }
  );

  await flushPromises();
  assert.equal(started, 2);
  assert.equal(maximumActive, 2);

  for (let settled = 0; settled < queue.length; settled++) {
    assert.ok(pending.length, 'a running job must be available to settle');
    pending.shift()();
    await flushPromises();
  }

  assert.deepEqual(await completion, { ok: 5, fail: 0 });
  assert.equal(maximumActive, 2);
  assert.equal(active, 0);
});
