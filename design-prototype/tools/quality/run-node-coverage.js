'use strict';

const crypto = require('crypto');
const fs = require('fs');
const os = require('os');
const path = require('path');
const { spawnSync } = require('child_process');
const {
  assertInventoryFloored,
  assertNodeCoverage,
  listExecutableInventory,
  parseCoverageReport,
} = require('./check-node-coverage.js');

const FAILURE_TAIL_BYTES = 2048;

class NodeCoverageEvidenceError extends Error {
  constructor(code, message) {
    super(`${code}: ${message}`);
    this.name = 'NodeCoverageEvidenceError';
    this.code = code;
  }
}

function toBuffer(value) {
  if (value === undefined || value === null) return Buffer.alloc(0);
  return Buffer.isBuffer(value) ? value : Buffer.from(String(value));
}

function digest(buffer) {
  return `sha256:${crypto.createHash('sha256').update(buffer).digest('hex')}`;
}

function inside(directory, candidate) {
  const relative = path.relative(directory, candidate);
  return relative === '' || (!relative.startsWith(`..${path.sep}`) && relative !== '..' && !path.isAbsolute(relative));
}

function realDirectory(directory, label) {
  try {
    const resolved = fs.realpathSync(directory);
    if (!fs.statSync(resolved).isDirectory()) {
      throw new NodeCoverageEvidenceError('EVIDENCE_PATH_INVALID', `${label} is not a directory`);
    }
    return resolved;
  } catch (error) {
    if (error instanceof NodeCoverageEvidenceError) throw error;
    throw new NodeCoverageEvidenceError('EVIDENCE_PATH_INVALID', `${label} is unavailable`);
  }
}

function repositoryRoot(root) {
  let candidate = realDirectory(root, 'coverage root');
  while (true) {
    if (fs.existsSync(path.join(candidate, '.git'))) return candidate;
    const parent = path.dirname(candidate);
    if (parent === candidate) return realDirectory(root, 'coverage root');
    candidate = parent;
  }
}

function externalEvidencePath(root, requested) {
  const repository = repositoryRoot(root);
  let candidate;
  if (requested === undefined) {
    const temporaryRoot = realDirectory(os.tmpdir(), 'temporary directory');
    if (inside(repository, temporaryRoot)) {
      throw new NodeCoverageEvidenceError(
        'EVIDENCE_PATH_INVALID',
        'temporary directory must be outside the repository'
      );
    }
    candidate = path.join(
      fs.mkdtempSync(path.join(temporaryRoot, 'design-prototype-node-coverage-')),
      'transcript.log'
    );
  } else {
    if (typeof requested !== 'string' || !path.isAbsolute(requested)) {
      throw new NodeCoverageEvidenceError('EVIDENCE_PATH_INVALID', '--evidence-file must be an absolute path');
    }
    candidate = path.resolve(requested);
  }
  const parent = realDirectory(path.dirname(candidate), 'evidence parent');
  const output = path.join(parent, path.basename(candidate));
  if (inside(repository, output)) {
    throw new NodeCoverageEvidenceError('EVIDENCE_PATH_INVALID', 'evidence file must be outside the repository');
  }
  return output;
}

function openEvidence(root, requested) {
  const file = externalEvidencePath(root, requested);
  try {
    return { descriptor: fs.openSync(file, 'wx', 0o600), file };
  } catch (error) {
    throw new NodeCoverageEvidenceError('EVIDENCE_OUTPUT_UNWRITABLE', 'could not create fresh evidence');
  }
}

function persistEvidence(evidence, transcript) {
  let failure;
  try {
    fs.writeFileSync(evidence.descriptor, transcript);
    fs.fsyncSync(evidence.descriptor);
  } catch (error) {
    failure = error;
  }
  try {
    fs.closeSync(evidence.descriptor);
  } catch (error) {
    failure ||= error;
  }
  if (failure) {
    throw new NodeCoverageEvidenceError('EVIDENCE_OUTPUT_UNWRITABLE', 'could not persist evidence');
  }
  return { bytes: transcript.length, digest: digest(transcript), file: evidence.file };
}

function parseArguments(argv) {
  const tests = [];
  let evidenceFile;
  for (let index = 0; index < argv.length; index += 1) {
    const value = argv[index];
    if (value !== '--evidence-file') {
      tests.push(value);
      continue;
    }
    if (evidenceFile !== undefined || index + 1 >= argv.length) {
      throw new NodeCoverageEvidenceError(
        'USAGE',
        'node run-node-coverage.js [--evidence-file /absolute/path] [test arguments...]'
      );
    }
    evidenceFile = argv[(index += 1)];
  }
  return { evidenceFile, tests };
}

function writeFailure(evidence, transcript, stderr) {
  const tail = transcript.subarray(Math.max(0, transcript.length - FAILURE_TAIL_BYTES));
  stderr.write(
    `Node coverage failed (evidence ${evidence.digest}; ${evidence.bytes} bytes; ` +
      `showing last ${tail.length} transcript bytes).\n`
  );
  if (tail.length > 0) stderr.write(tail);
}

function successReceipt(report, evidence) {
  return JSON.stringify({
    schema: 'design-prototype/node-coverage-receipt/v1',
    status: 'passed',
    tests: report.tests,
    evidence_path: evidence.file,
    evidence_digest: evidence.digest,
    evidence_bytes: evidence.bytes,
  });
}

function run(argv = process.argv.slice(2), overrides = {}) {
  const runtime = overrides.execPath || process.execPath;
  const spawn = overrides.spawnSync || spawnSync;
  const root = overrides.root || path.resolve(__dirname, '..');
  const stdout = overrides.stdout || process.stdout;
  const stderr = overrides.stderr || process.stderr;
  const { evidenceFile, tests } = parseArguments(argv);
  const destination = openEvidence(root, evidenceFile);
  let result;
  try {
    result = spawn(runtime, ['--experimental-test-coverage', '--test', ...tests], {
      cwd: root,
    });
  } catch (error) {
    const evidence = persistEvidence(destination, Buffer.alloc(0));
    writeFailure(evidence, Buffer.alloc(0), stderr);
    throw error;
  }
  if (!result || typeof result !== 'object') {
    const transcript = Buffer.alloc(0);
    const evidence = persistEvidence(destination, transcript);
    writeFailure(evidence, transcript, stderr);
    throw new NodeCoverageEvidenceError('CHILD_RESULT_INVALID', 'Node test process returned no result');
  }
  const transcript = Buffer.concat([toBuffer(result.stdout), toBuffer(result.stderr)]);
  const evidence = persistEvidence(destination, transcript);
  if (result.error) {
    writeFailure(evidence, transcript, stderr);
    throw result.error;
  }
  if (result.status !== 0) {
    writeFailure(evidence, transcript, stderr);
    process.exitCode = result.status || 1;
    return null;
  }
  try {
    const baseline = JSON.parse(fs.readFileSync(path.join(__dirname, 'executable-quality-baseline.json'), 'utf8'));
    assertInventoryFloored(baseline, listExecutableInventory(path.resolve(__dirname, '..')));
    const report = assertNodeCoverage(parseCoverageReport(transcript.toString('utf8')), baseline);
    stdout.write(`${successReceipt(report, evidence)}\n`);
    return report;
  } catch (error) {
    writeFailure(evidence, transcript, stderr);
    throw error;
  }
}

if (require.main === module) {
  try {
    run();
  } catch (error) {
    console.error(error && error.message ? error.message : String(error));
    process.exitCode = 1;
  }
}

module.exports = {
  NodeCoverageEvidenceError,
  digest,
  externalEvidencePath,
  parseArguments,
  repositoryRoot,
  run,
};
