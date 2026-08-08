#!/usr/bin/env node
'use strict';

// Emit the deterministic implementation-readiness manifest and reviewer
// handoff. Product/data/API facts remain owned by product-contract.json; this
// file binds their current projections and delivery evidence without creating
// another editable source or any review-lifecycle identity.

const fs = require('node:fs');
const path = require('node:path');
const { writeAtomic } = require('./build-implementation-spec.js');
const {
  ImplementationPackageError,
  handoffMarkdown,
  packageFromInspection,
  readinessInspection,
  validatePackage,
} = require('./validate-implementation-package.js');

const HELP =
  `Usage: node tools/build-implementation-package.js [--require-ready]\n\n` +
  `Reads prototype.json and the canonical product contract, then writes the paths\n` +
  `declared by implementationPackage.out and implementationPackage.handoff. A\n` +
  `SPEC_COMPLETE package records blockers; --require-ready fails unless target/API\n` +
  `observations and every artifact prove IMPLEMENTATION_READY.\n`;

function parseArgs(argv) {
  const options = { requireReady: false };
  for (const arg of argv) {
    if (arg === '--help' || arg === '-h') return { help: true };
    if (arg === '--require-ready') {
      options.requireReady = true;
      continue;
    }
    throw new ImplementationPackageError('USAGE', `unexpected argument ${JSON.stringify(arg)}`);
  }
  return options;
}

function build(options = {}, cwd = process.cwd()) {
  const inspection = readinessInspection(cwd);
  const pkg = packageFromInspection(inspection);
  writeAtomic(inspection.packageFile, JSON.stringify(pkg, null, 2) + '\n');
  writeAtomic(inspection.handoffFile, handoffMarkdown(pkg));
  validatePackage(pkg, { root: inspection.root, requireReady: options.requireReady === true });
  return {
    package: pkg,
    packageFile: inspection.packageFile,
    handoffFile: inspection.handoffFile,
  };
}

function main(argv = process.argv.slice(2), cwd = process.cwd(), streams = {}) {
  const options = parseArgs(argv);
  if (options.help) {
    (streams.stdout || process.stdout).write(HELP);
    return null;
  }
  const result = build(options, cwd);
  (streams.stdout || process.stdout).write(
    `wrote ${result.package.status} ${result.package.contract.contractId}@${result.package.contract.revision} -> ` +
      `${path.relative(cwd, result.packageFile)}, ${path.relative(cwd, result.handoffFile)}\n`
  );
  return result;
}

if (require.main === module) {
  try {
    main();
  } catch (error) {
    console.error('build-implementation-package: ' + (error && error.message ? error.message : String(error)));
    process.exitCode = 1;
  }
}

module.exports = { HELP, build, main, parseArgs };
