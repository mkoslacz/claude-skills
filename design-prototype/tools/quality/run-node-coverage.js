'use strict';

const fs = require('fs');
const path = require('path');
const { spawnSync } = require('child_process');
const { assertNodeCoverage, parseCoverageReport } = require('./check-node-coverage.js');

function run(argv = process.argv.slice(2), overrides = {}) {
  const runtime = overrides.execPath || process.execPath;
  const spawn = overrides.spawnSync || spawnSync;
  const root = overrides.root || path.resolve(__dirname, '..');
  const result = spawn(runtime, ['--experimental-test-coverage', '--test', ...argv], {
    cwd: root,
    encoding: 'utf8',
  });
  const output = `${result.stdout || ''}${result.stderr || ''}`;
  if (result.stdout) process.stdout.write(result.stdout);
  if (result.stderr) process.stderr.write(result.stderr);
  if (result.error) throw result.error;
  if (result.status !== 0) {
    process.exitCode = result.status || 1;
    return null;
  }
  const baseline = JSON.parse(fs.readFileSync(path.join(__dirname, 'executable-quality-baseline.json'), 'utf8'));
  const report = assertNodeCoverage(parseCoverageReport(output), baseline);
  console.log(`Node coverage ratchet passed (${report.tests} tests).`);
  return report;
}

if (require.main === module) run();

module.exports = { run };
