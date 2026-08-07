'use strict';

const fs = require('fs');
const path = require('path');
const { isPlainObject } = require('./evidence-utils.js');

class ExecutableQualityError extends Error {
  constructor(code, message) {
    super(`${code}: ${message}`);
    this.name = 'ExecutableQualityError';
    this.code = code;
  }
}

// The inventory root: every repository .js the coverage ratchet must floor,
// from design-prototype/ down — tools/ and templates/ alike, so a file the
// ratchet cannot see stays closed as a class rather than one instance at a
// time. run-node-coverage.js's `run` assembles the same check independently
// and must resolve to this same directory; a second, narrower root there
// would silently reopen the gap this constant closes.
const INVENTORY_ROOT = path.resolve(__dirname, '..', '..');

// The one explicit list of paths the executable-coverage inventory
// deliberately ignores, matched at any depth under the inventory root: a
// directory entry excludes its whole subtree wherever it sits, and a file
// entry excludes every file sharing that exact name. Depth-agnostic matching
// is what lets these three entries keep meaning the same thing whether they
// are encountered directly under tools/ (a fixture standing in for the tree
// on its own) or one level deeper under design-prototype/ (the real,
// widened root) — the entries never needed to spell out `tools/`, and doing
// so would have made them mean something narrower than intended. Every
// addition here widens the ratchet's blind spot and must be a reviewed
// decision.
const INVENTORY_EXCLUSIONS = [
  'eslint.config.js', // lint configuration, not pipeline code
  'node_modules/', // third-party dependencies, never ratcheted
  'test/', // test files do the measuring; they are not measured
];

function excludedFromInventory(relative) {
  const segments = relative.split('/');
  const name = segments[segments.length - 1];
  return INVENTORY_EXCLUSIONS.some(entry =>
    entry.endsWith('/') ? segments.includes(entry.slice(0, -1)) : name === entry
  );
}

function listExecutableInventory(root) {
  const inventory = [];
  const walk = relative => {
    for (const entry of fs.readdirSync(relative === '' ? root : path.join(root, relative), { withFileTypes: true })) {
      const child = relative === '' ? entry.name : `${relative}/${entry.name}`;
      if (excludedFromInventory(child)) continue;
      if (entry.isDirectory()) walk(child);
      else if (entry.isFile() && child.endsWith('.js')) inventory.push(child);
    }
  };
  walk('');
  return inventory.sort();
}

function assertInventoryFloored(baseline, inventory) {
  const node = requireObject(requireObject(baseline, 'baseline').node, 'baseline.node');
  const requiredFiles = requireObject(node.required_files, 'baseline.node.required_files');
  const floored = new Set(Object.keys(requiredFiles));
  // The native coverage table nests files under directory rows, so the parser
  // above keys reports by base name. The inventory must therefore be
  // unambiguous per base name — fail loudly the day two tools files collide.
  const seen = new Map();
  const missing = [];
  for (const file of inventory) {
    const key = file.slice(file.lastIndexOf('/') + 1);
    if (seen.has(key)) {
      throw new ExecutableQualityError('INVENTORY_AMBIGUOUS', `${seen.get(key)} and ${file} share one report name`);
    }
    seen.set(key, file);
    if (!floored.has(key)) missing.push(file);
  }
  if (missing.length > 0) {
    throw new ExecutableQualityError(
      'INVENTORY_UNFLOORED',
      `executable files on disk without a baseline floor: ${missing.join(', ')}`
    );
  }
}

function numericMetric(value) {
  const parsed = Number(value);
  return Number.isFinite(parsed) ? parsed : null;
}

function parseCoverageReport(output) {
  if (typeof output !== 'string') throw new TypeError('coverage output must be text');
  const files = {};
  for (const rawLine of output.split(/\r?\n/)) {
    const line = rawLine.replace(/^\s*(?:ℹ|#)\s?/, '').trim();
    const columns = line.split('|').map(value => value.trim());
    if (columns.length < 4) continue;
    const [file, lines, branches, functions] = columns;
    const parsed = {
      branches: numericMetric(branches.replace('%', '')),
      functions: numericMetric(functions.replace('%', '')),
      lines: numericMetric(lines.replace('%', '')),
    };
    if (!file || Object.values(parsed).some(value => value === null)) continue;
    files[file] = parsed;
  }
  const match = output.match(/(?:^|\n)\s*(?:ℹ\s*|#\s*)?tests\s+(\d+)\s*$/m);
  if (!match) throw new ExecutableQualityError('COVERAGE_REPORT_INVALID', 'missing Node test count');
  return { files, tests: Number(match[1]) };
}

function requireObject(value, label) {
  if (!isPlainObject(value)) {
    throw new ExecutableQualityError('BASELINE_INVALID', `${label} must be an object`);
  }
  return value;
}

function assertNodeCoverage(report, baseline) {
  const baselineObject = requireObject(baseline, 'baseline');
  if (baselineObject.schema !== 'design-prototype/executable-quality-baseline/v1') {
    throw new ExecutableQualityError('BASELINE_INVALID', 'baseline.schema');
  }
  const node = requireObject(baselineObject.node, 'baseline.node');
  if (!Number.isSafeInteger(node.minimum_tests) || node.minimum_tests < 1) {
    throw new ExecutableQualityError('BASELINE_INVALID', 'baseline.node.minimum_tests');
  }
  if (report.tests < node.minimum_tests) {
    throw new ExecutableQualityError('TEST_COUNT_REGRESSION', `${report.tests} < ${node.minimum_tests}`);
  }
  const requiredFiles = requireObject(node.required_files, 'baseline.node.required_files');
  for (const [file, minimums] of Object.entries(requiredFiles)) {
    const actual = report.files[file];
    if (!actual) throw new ExecutableQualityError('COVERAGE_SCOPE_MISSING', file);
    const requiredMetrics = requireObject(minimums, `baseline.node.required_files.${file}`);
    for (const metric of ['lines', 'branches', 'functions']) {
      const minimum = requiredMetrics[metric];
      if (!Number.isFinite(minimum) || minimum < 0 || minimum > 100) {
        throw new ExecutableQualityError('BASELINE_INVALID', `${file}.${metric}`);
      }
      if (actual[metric] < minimum) {
        throw new ExecutableQualityError(
          'COVERAGE_REGRESSION',
          `${file} ${metric} ${actual[metric].toFixed(2)}% < ${minimum.toFixed(2)}%`
        );
      }
    }
  }
  return report;
}

function readBaseline(file) {
  try {
    return JSON.parse(fs.readFileSync(file, 'utf8'));
  } catch (error) {
    throw new ExecutableQualityError('BASELINE_UNREADABLE', `${file}: ${error.message}`);
  }
}

function main(argv = process.argv.slice(2)) {
  const reportPath = argv[0];
  const baselinePath = argv[1] || path.join(__dirname, 'executable-quality-baseline.json');
  if (!reportPath)
    throw new ExecutableQualityError('USAGE', 'node check-node-coverage.js <coverage-report> [baseline]');
  const baseline = readBaseline(baselinePath);
  assertInventoryFloored(baseline, listExecutableInventory(INVENTORY_ROOT));
  const report = parseCoverageReport(fs.readFileSync(reportPath, 'utf8'));
  assertNodeCoverage(report, baseline);
  console.log(
    `Node executable-quality ratchet: ${report.tests} tests, ${Object.keys(report.files).length} measured files.`
  );
  return report;
}

if (require.main === module) {
  try {
    main();
  } catch (error) {
    console.error(error && error.message ? error.message : String(error));
    process.exitCode = 1;
  }
}

module.exports = {
  ExecutableQualityError,
  INVENTORY_ROOT,
  assertInventoryFloored,
  assertNodeCoverage,
  listExecutableInventory,
  main,
  parseCoverageReport,
};
