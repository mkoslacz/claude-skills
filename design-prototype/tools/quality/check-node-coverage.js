'use strict';

const fs = require('fs');
const path = require('path');

class ExecutableQualityError extends Error {
  constructor(code, message) {
    super(`${code}: ${message}`);
    this.name = 'ExecutableQualityError';
    this.code = code;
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
    const line = rawLine.replace(/^\s*ℹ\s?/, '').trim();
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
  const match = output.match(/(?:^|\n)\s*ℹ?\s*tests\s+(\d+)\s*$/m);
  if (!match) throw new ExecutableQualityError('COVERAGE_REPORT_INVALID', 'missing Node test count');
  return { files, tests: Number(match[1]) };
}

function requireObject(value, label) {
  if (!value || typeof value !== 'object' || Array.isArray(value)) {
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
  const report = parseCoverageReport(fs.readFileSync(reportPath, 'utf8'));
  assertNodeCoverage(report, readBaseline(baselinePath));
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
  assertNodeCoverage,
  main,
  parseCoverageReport,
};
