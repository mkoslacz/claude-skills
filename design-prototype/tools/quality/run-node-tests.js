'use strict';

const { spawn } = require('child_process');
const path = require('path');

const { pinnedBrowserEnvironment } = require('./browser-executable.js');

// IMPL-03 (docs/impl-guides/…-verify-report-20260830-2318.md#IV-03). `npm run test` used to be a
// bare `node --test`, so the outer command carried no bound of its own at all: the only bound in
// the tree was COVERAGE_PACKAGE_BUDGET_MS, one and two levels in, and the comment that recorded it
// closed by relying on "the `timeout 900 npm run test` wrapper the documented gate block
// publishes" — a wrapper the published block has never carried. An unbounded published gate ends
// in silence, and it did: three `node --experimental-test-coverage --test` processes were found on
// this host reparented to PID 1, idle, 9 h 41 m, 9 h 58 m and 10 h 40 m old. This file is the
// bound, applied where the package command is defined, so it holds for every caller — the
// published block, CI, and an operator typing `npm run test` by hand — with no wrapper to remember.
//
// Sized from a measurement taken on this host, not from the numbers in the comment it replaces.
// Measured 2026-08-31 on macOS 24.6.0, Node v22.22.3, 12 CPUs, the operator's ordinary desktop
// running and load average 6.6 at the start of the sizing window: BUDGET_MEASUREMENT_SECONDS is the
// SLOWER of two whole-command `npm run test` runs through this file, both rc 0 (139 s and 246 s),
// each covering the direct `node --test` suite plus BOTH nested full-suite coverage runs the
// coverage-package test spawns. The spread between two runs minutes apart on the same tree is
// itself the argument against a tight ceiling.
//
// The structural worst case is larger than either measurement and is what the ceiling has to
// clear: two nested spawns each bounded at COVERAGE_PACKAGE_BUDGET_MS (300,000 ms) plus the rest
// of the outer suite, so about 720 s. This budget is 1.7x that and 4.9x the slower measured run —
// and it still catches the pathologies that produced this card, an outer command killed at 900 s
// and an unbounded attempt sitting at 27 minutes. Anything at or below 600,000 ms would shadow the
// two nested bounds and replace their diagnostic with this one; the contract test asserts that
// floor.
//
// Those two nested spawns were checked for redundancy before the budget was sized, and both are
// load-bearing: one asserts that an explicit `--evidence-file` is honoured, the other that the
// default path is a fresh `design-prototype-node-coverage-*` mkdtemp directory, so the receipts
// differ in exactly the value under test and no single run produces both. Collapsing them would
// need a remembered result, which `references/protected-delivery-evidence.md`'s live-input rule and
// CLAUDE.md's decision D6 both forbid.
//
// Like every other bound in this package this is a diagnostic ceiling, not a performance budget:
// it is set well clear of the loaded measurement so ordinary contention never trips it, and its
// only job is to turn an unbounded wait into a named failure. Raise it with a new measurement
// recorded here rather than by taste.
const BUDGET_MEASUREMENT_SECONDS = 246;
const NODE_TEST_BUDGET_MS = 1_200_000;

// SIGTERM before SIGKILL is a correctness limit rather than a courtesy, exactly as in
// `references/scratch_workspace.py`'s `run()`: the direct child is `node --test`, which owns
// worker processes of its own, and it takes those down when it is asked politely. A bare SIGKILL
// on the group races that teardown. SIGKILL still follows the grace, because a child that ignores
// SIGTERM must not become the unbounded wait this bound exists to prevent.
const TERMINATION_GRACE_MS = 5_000;
// `process.kill` returns before the group has actually died, so each signal gets a bounded reap.
// Bounded, because a process wedged uninterruptibly must not stop the bound from returning.
const GROUP_REAP_MS = 2_000;

// `detached: true` puts the child in its own process group so the whole tree can be reached by
// pgid. Process groups are POSIX; Windows has none to signal, so there this degrades to signalling
// the direct child, and a surviving grandchild is a stated limit rather than a silent one. Same
// precedent, and same wording, as GROUP_SIGNALS_SUPPORTED in quality/run-node-coverage.js.
const GROUP_SIGNALS_SUPPORTED = process.platform !== 'win32';

class NodeTestBudgetError extends Error {
  constructor(code, message) {
    super(`${code}: ${message}`);
    this.name = 'NodeTestBudgetError';
    this.code = code;
  }
}

// Signals the child's whole process group where that exists, the direct child where it does not.
// Returns whether a signal was actually delivered; an already-gone group reports ESRCH, which is
// the normal clean-exit case and is swallowed rather than propagated.
function signalProcessTree(pid, signal, processKill) {
  // A pid of 0 — or this process's own — would signal the gate runner's own group.
  if (!Number.isInteger(pid) || pid <= 0 || pid === process.pid) return false;
  try {
    processKill(GROUP_SIGNALS_SUPPORTED ? -pid : pid, signal);
  } catch (error) {
    if (error.code === 'ESRCH') return false;
    throw error;
  }
  return true;
}

// Exit is tracked by this runner's own listener rather than by reading the child's exitCode: a
// child ended by a signal reports `exitCode === null`, so an exitCode probe would call a
// successfully killed tree "still running" and the failure would name the wrong outcome.
function waitForExit(child, milliseconds, state) {
  if (state.exited) return Promise.resolve(true);
  return new Promise(resolve => {
    const onExit = () => {
      clearTimeout(timer);
      resolve(true);
    };
    const timer = setTimeout(() => {
      child.removeListener('exit', onExit);
      resolve(false);
    }, milliseconds);
    child.once('exit', onExit);
  });
}

// SIGTERM, a bounded wait, then SIGKILL and a second bounded wait. Reports which signals were
// actually delivered and whether the child was observed to exit, so the failure can name the kill
// instead of claiming one that never landed.
async function endProcessTree(child, processKill, grace, state) {
  const delivered = [];
  for (const [signal, wait] of [
    ['SIGTERM', grace.terminate],
    ['SIGKILL', grace.reap],
  ]) {
    if (!signalProcessTree(child.pid, signal, processKill)) break;
    delivered.push(signal);
    if (await waitForExit(child, wait, state)) return { delivered, exited: true };
  }
  return { delivered, exited: state.exited };
}

// The outer bound's diagnostic. Deliberately worded so it can never be mistaken for
// run-node-coverage.js's COVERAGE_CHILD_TIMEOUT, which bounds the innermost nested run: that one
// says "nested coverage run", this one says "Node package test", and the two codes differ.
function budgetFailureMessage(budget, ended) {
  const subject = GROUP_SIGNALS_SUPPORTED
    ? 'its process group'
    : 'no process group signal is available on this platform, so only the direct child';
  if (ended.delivered.length === 0) {
    return `the Node package test exceeded its ${budget} ms budget and was stopped; ${subject} was already gone when the bound fired.`;
  }
  const signals = ended.delivered.join(' then ');
  const survivor = GROUP_SIGNALS_SUPPORTED ? '' : ', and a grandchild may have survived';
  if (ended.exited) {
    return `the Node package test exceeded its ${budget} ms budget and was stopped; ${subject} was ended by ${signals}${survivor}.`;
  }
  return `the Node package test exceeded its ${budget} ms budget and was stopped; ${subject} was signalled ${signals} and had not exited when the bound returned${survivor}.`;
}

// Resolves on the first of the child's own terminal events; never on the budget, which the caller
// races against this.
function childSettled(child) {
  return new Promise((resolve, reject) => {
    child.once('error', reject);
    child.once('exit', (status, signal) => resolve({ signal, status }));
  });
}

function budgetExpiry(budget) {
  let timer = null;
  const expired = new Promise(resolve => {
    timer = setTimeout(() => resolve({ expired: true }), budget);
  });
  return { cancel: () => clearTimeout(timer), expired };
}

async function run(argv = process.argv.slice(2), overrides = {}) {
  const spawnChild = overrides.spawn || spawn;
  const processKill = overrides.processKill || ((pid, signal) => process.kill(pid, signal));
  const budget = overrides.budget === undefined ? NODE_TEST_BUDGET_MS : overrides.budget;
  const grace = {
    reap: overrides.reapMs === undefined ? GROUP_REAP_MS : overrides.reapMs,
    terminate: overrides.terminationGraceMs === undefined ? TERMINATION_GRACE_MS : overrides.terminationGraceMs,
  };
  const runtime = overrides.execPath || process.execPath;
  const root = overrides.root || path.resolve(__dirname, '..');
  const source = overrides.env || process.env;
  const environment = { ...source, ...pinnedBrowserEnvironment({ ...overrides, env: source }) };
  // The same removal quality/run-node-coverage.js's caller makes, and for the same reason: this
  // spawns a NEW `node --test` process, and an inherited NODE_TEST_CONTEXT would have it report as
  // a worker of whatever outer runner happened to launch this one instead of writing its own
  // transcript. Absent from an ordinary `npm run test`; load-bearing when a test drives this file.
  delete environment.NODE_TEST_CONTEXT;
  // `execPath`/`args` follow the same injection seam quality/run-node-coverage.js::run uses, so the
  // group kill can be measured against a real child with a real descendant in under a second
  // instead of against the multi-minute suite it exists to bound.
  const child = spawnChild(runtime, overrides.args || ['--test', ...argv], {
    cwd: root,
    detached: true,
    env: environment,
    stdio: overrides.stdio || 'inherit',
  });
  const state = { exited: false };
  child.once('exit', () => {
    state.exited = true;
  });

  // `detached` removes the child from this terminal's process group, so a Ctrl-C the operator
  // aims at the gate would otherwise orphan the whole suite — the exact leak this file exists to
  // stop. Take the tree down instead, and let the ordinary exit path report the result.
  const onSignal = () => {
    signalProcessTree(child.pid, 'SIGKILL', processKill);
  };
  const forwarded = overrides.forwardSignals === false ? [] : ['SIGINT', 'SIGTERM'];
  forwarded.forEach(signal => process.on(signal, onSignal));

  const expiry = budgetExpiry(budget);
  try {
    const outcome = await Promise.race([childSettled(child), expiry.expired]);
    if (outcome.expired) {
      throw new NodeTestBudgetError(
        'NODE_TEST_BUDGET_EXCEEDED',
        budgetFailureMessage(budget, await endProcessTree(child, processKill, grace, state))
      );
    }
    // The clean path signals the group too. After an ordinary exit the group is already gone and
    // this reports ESRCH, which costs nothing; when a grandchild outlived the run it is reaped
    // here rather than reparented to PID 1 and left idle for ten hours.
    signalProcessTree(child.pid, 'SIGKILL', processKill);
    return outcome;
  } finally {
    expiry.cancel();
    forwarded.forEach(signal => process.removeListener(signal, onSignal));
  }
}

if (require.main === module) {
  run().then(
    outcome => {
      process.exitCode = outcome.status === 0 ? 0 : outcome.status || 1;
    },
    error => {
      process.stderr.write(`${error && error.message ? error.message : String(error)}\n`);
      process.exitCode = 1;
    }
  );
}

module.exports = {
  BUDGET_MEASUREMENT_SECONDS,
  GROUP_REAP_MS,
  NODE_TEST_BUDGET_MS,
  NodeTestBudgetError,
  TERMINATION_GRACE_MS,
  run,
};
