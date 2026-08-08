'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const test = require('node:test');

const {
  ImplementationSpecError,
  assertGeneratedJsonFresh,
  build: buildImplementationSpec,
  contractMetadata,
  mergeWorkshopContracts,
  projectionDigest,
  stableIds,
} = require('../../build-implementation-spec.js');
const implementationTools = require('../../build-implementation-spec.js');
const usecaseTools = require('../../build-usecases.js');
const { assertProductProjectionFresh, build: buildUsecases, projectContractMatrix } = usecaseTools;
const { digestContract, normaliseContract, validateContract } = require('../../product-contract.js');
const {
  RefreshError,
  assertMarkdownFresh,
  canonicalContract,
  refreshFig,
  refreshUsecases,
  writePackageHistory,
} = require('../../refresh.js');

const TOOLS = path.resolve(__dirname, '..', '..');
const FIXTURE = path.join(TOOLS, 'test', 'product-contract', 'fixtures', 'api-backed-v1', 'product-contract.json');

function copy(value) {
  return JSON.parse(JSON.stringify(value));
}

function fixture() {
  return JSON.parse(fs.readFileSync(FIXTURE, 'utf8'));
}

function root(t) {
  const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'product-contract-projection-'));
  t.after(() => fs.rmSync(directory, { recursive: true, force: true }));
  fs.writeFileSync(path.join(directory, 'product-contract.json'), fs.readFileSync(FIXTURE));
  fs.writeFileSync(path.join(directory, 'checkout.html'), '<!doctype html><title>Checkout</title>\n');
  return directory;
}

function writeCompleteCaptures(directory, contract) {
  const capture = path.join(directory, 'docs', 'usecases', 'USECASE-BOOKING-CREATE-checkout.png');
  fs.mkdirSync(path.dirname(capture), { recursive: true });
  fs.writeFileSync(capture, 'synthetic capture');
  const compatibility = projectContractMatrix(contract);
  const view = compatibility.view;
  const manifest = usecaseTools.captureManifest(
    contract,
    new Map([['USECASE-BOOKING-CREATE\0checkout.html', capture]]),
    directory,
    true,
    view
  );
  fs.writeFileSync(
    path.join(directory, 'docs', 'usecases', 'captures.manifest.json'),
    JSON.stringify(manifest, null, 2) + '\n'
  );
  const product = JSON.parse(fs.readFileSync(path.join(directory, 'usecases.built.json'), 'utf8'));
  const markdownFile = path.join(directory, 'docs', 'usecases.md');
  fs.writeFileSync(
    markdownFile,
    usecaseTools.expectedProductMarkdown(contract, directory, markdownFile, product, manifest)
  );
}

function source(id, name) {
  return {
    id,
    name,
    epistemicStatus: 'observed',
    lifecycle: 'active',
    material: false,
    evidence: [{ sourceId: 'SOURCE-OPERATOR-1', locator: `${id} workshop evidence` }],
    decision: {
      state: 'accepted',
      sourceId: 'SOURCE-OPERATOR-1',
      rationale: `${name} was accepted in the workshop.`,
    },
    retirement: null,
    kind: 'operator',
    locator: `workshop://${id.toLowerCase()}`,
    revision: '2026-08-08',
    observedAt: '2026-08-08T12:30:00Z',
  };
}

function branch(base, changeId, records) {
  const next = copy(base);
  next.revision = '1.1.0';
  next.lineage = {
    previousRevision: base.revision,
    previousDigest: digestContract(base),
    changeId,
    evidence: ['SOURCE-OPERATOR-1'],
  };
  next.sources.push(...records);
  return validateContract(next, { previous: base });
}

test('canonical contract produces product and technical views with one revision, digest and stable-ID set', async t => {
  const directory = root(t);
  const implementation = buildImplementationSpec(
    { contract: null, out: 'docs/implementation-spec.md', json: 'implementation-spec.built.json' },
    directory
  );
  const usecases = await buildUsecases(
    { out: 'docs/usecases.md', json: 'usecases.built.json', capture: false, only: null },
    directory
  );

  const expectedMeta = contractMetadata(implementation.contract);
  const expectedIds = stableIds(implementation.contract);
  const technical = JSON.parse(fs.readFileSync(path.join(directory, 'implementation-spec.built.json'), 'utf8'));
  const generatedTests = JSON.parse(fs.readFileSync(path.join(directory, 'implementation-tests.built.json'), 'utf8'));
  const product = JSON.parse(fs.readFileSync(path.join(directory, 'usecases.built.json'), 'utf8'));
  const compatibility = JSON.parse(fs.readFileSync(path.join(directory, 'usecases.json'), 'utf8'));
  const captures = JSON.parse(
    fs.readFileSync(path.join(directory, 'docs', 'usecases', 'captures.manifest.json'), 'utf8')
  );

  for (const payload of [technical, generatedTests, product, compatibility, captures]) {
    assert.equal(payload._generated, true);
    assert.deepEqual(payload.contract, expectedMeta);
    assert.deepEqual(payload.stableIds, expectedIds);
  }
  const normal = normaliseContract(implementation.contract);
  assert.deepEqual(technical.canonicalContract, normal);
  assert.equal(generatedTests.tests[0].acceptanceId, 'ACCEPTANCE-BOOKING-CONFIRMED');
  assert.equal(generatedTests.tests[0].actions[0].actionId, 'ACTION-BOOKING-SUBMIT');
  assert.deepEqual(generatedTests.tests[0].actions[0].transport, {
    endpointId: 'ENDPOINT-BOOKING-CREATE',
    integrationId: 'INTEGRATION-BOOKING-API',
    kind: 'endpoint',
  });
  assert.deepEqual(
    technical.records,
    Object.fromEntries(Object.keys(technical.records).map(collection => [collection, normal[collection]]))
  );
  assert.equal(usecases.entries[0].id, 'USECASE-BOOKING-CREATE');
  assert.ok(usecases.entries[0].stableIds.includes('ACTION-BOOKING-SUBMIT'));
  assert.equal(captures.captureMode, 'skipped');
  assert.deepEqual(captures.captures, []);

  const productMarkdown = fs.readFileSync(path.join(directory, 'docs', 'usecases.md'), 'utf8');
  const technicalMarkdown = fs.readFileSync(path.join(directory, 'docs', 'implementation-spec.md'), 'utf8');
  for (const output of [productMarkdown, technicalMarkdown]) {
    assert.match(output, new RegExp(expectedMeta.revision.replaceAll('.', '\\.')));
    assert.ok(output.includes(expectedMeta.digest));
    assert.ok(output.includes('ACTION-BOOKING-SUBMIT'));
  }
});

test('generated output validation fails closed for stale digest and dropped stable IDs', async t => {
  const directory = root(t);
  const result = await buildUsecases(
    { out: 'docs/usecases.md', json: 'usecases.built.json', capture: false, only: null },
    directory
  );
  const file = path.join(directory, 'usecases.built.json');
  const stale = JSON.parse(fs.readFileSync(file, 'utf8'));
  stale.contract.digest = 'sha256:' + '0'.repeat(64);
  stale.projectionDigest = projectionDigest(stale);
  fs.writeFileSync(file, JSON.stringify(stale));
  assert.throws(
    () => assertGeneratedJsonFresh(result.contract, file),
    error => error instanceof ImplementationSpecError && error.code === 'GENERATED_OUTPUT_STALE'
  );

  stale.contract = contractMetadata(result.contract);
  stale.stableIds.actions = [];
  stale.projectionDigest = projectionDigest(stale);
  fs.writeFileSync(file, JSON.stringify(stale));
  assert.throws(
    () => assertGeneratedJsonFresh(result.contract, file),
    error => error instanceof ImplementationSpecError && /dropped or changed stable IDs/.test(error.message)
  );
});

test('resealing cannot hide dropped canonical records or generated action traces', t => {
  const directory = root(t);
  const result = buildImplementationSpec({}, directory);
  const specificationFile = path.join(directory, 'implementation-spec.built.json');
  const specification = JSON.parse(fs.readFileSync(specificationFile, 'utf8'));
  specification.records.fields.pop();
  specification.canonicalContract.fields.pop();
  fs.writeFileSync(specificationFile, JSON.stringify(implementationTools.sealGeneratedPayload(specification), null, 2));
  assert.throws(
    () => assertGeneratedJsonFresh(result.contract, specificationFile),
    error =>
      error instanceof ImplementationSpecError &&
      /dropped or changed canonical records despite matching self-declared metadata/.test(error.message)
  );

  const testsFile = path.join(directory, 'implementation-tests.built.json');
  const generatedTests = JSON.parse(fs.readFileSync(testsFile, 'utf8'));
  generatedTests.tests[0].actions.pop();
  fs.writeFileSync(testsFile, JSON.stringify(implementationTools.sealGeneratedPayload(generatedTests), null, 2));
  assert.throws(
    () => assertGeneratedJsonFresh(result.contract, testsFile),
    error =>
      error instanceof ImplementationSpecError &&
      /dropped or changed generated behavior tests or action traces/.test(error.message)
  );
});

test('an --only build is explicitly scoped and cannot satisfy complete package readiness', async t => {
  const directory = root(t);
  const canonical = canonicalContract(null, directory, () => implementationTools);
  buildImplementationSpec({}, directory);
  await buildUsecases(
    {
      out: 'docs/usecases.md',
      json: 'usecases.built.json',
      capture: false,
      only: 'USECASE-BOOKING-CREATE',
    },
    directory
  );
  const file = path.join(directory, 'usecases.built.json');
  const payload = JSON.parse(fs.readFileSync(file, 'utf8'));
  assert.equal(payload.view.scope, 'scoped');
  assert.deepEqual(payload.view.selectedUsecaseIds, ['USECASE-BOOKING-CREATE']);
  assert.throws(
    () =>
      assertProductProjectionFresh(canonical.contract, file, 'usecases.built.json', {
        root: directory,
        requireFull: true,
      }),
    /is scoped; complete refresh\/package readiness requires a full projection/
  );
  assert.throws(
    () =>
      writePackageHistory(
        canonical,
        null,
        { fast: true, only: null },
        { root: directory, contractTools: () => implementationTools, usecaseTools: () => usecaseTools }
      ),
    /is scoped; complete refresh\/package readiness requires a full projection/
  );
});

test('an editable legacy usecases source cannot silently replace the canonical contract', async t => {
  const directory = root(t);
  fs.writeFileSync(
    path.join(directory, 'usecases.json'),
    JSON.stringify({
      states: { invented: { doc: 'Invented', options: { yes: { doc: 'Invented option' } } } },
      usecases: [
        {
          id: 'UC-INVENTED',
          name: 'Invented',
          story: 'Not in the product contract.',
          rules: [],
          screens: ['checkout.html'],
          state: { invented: 'yes' },
        },
      ],
    })
  );
  await assert.rejects(
    buildUsecases({ out: 'docs/usecases.md', json: 'usecases.built.json', capture: false, only: null }, directory),
    /editable legacy source.*migrate its stable IDs and prose/
  );
});

test('the product compatibility matrix retains transitions and action-to-effect stable IDs', () => {
  const contract = validateContract(fixture());
  const projected = projectContractMatrix(contract);
  const usecase = projected.usecases[0];
  assert.deepEqual(usecase.stateIds, ['STATE-BOOKING-CONFIRMED', 'STATE-BOOKING-DRAFT']);
  assert.equal(usecase.state.booking, 'confirmed');
  assert.equal(usecase.steps[0].actionId, 'ACTION-BOOKING-SUBMIT');
  assert.ok(usecase.stableIds.includes('ACCEPTANCE-BOOKING-CONFIRMED'));
  assert.deepEqual(projected.stableIds, stableIds(contract));
});

test('workshop merge keeps the branch union and rejects a divergent same-ID addition', () => {
  const base = validateContract(fixture());
  const published = branch(base, 'CHANGE-PUBLISHED-1', [source('SOURCE-PUBLISHED-1', 'Published evidence')]);
  const local = branch(base, 'CHANGE-LOCAL-1', [source('SOURCE-LOCAL-1', 'Local evidence')]);
  const merged = mergeWorkshopContracts(base, published, local, {
    revision: '2.0.0',
    changeId: 'CHANGE-MERGED-1',
    evidence: ['SOURCE-OPERATOR-1'],
  });
  assert.ok(merged.sources.some(record => record.id === 'SOURCE-PUBLISHED-1'));
  assert.ok(merged.sources.some(record => record.id === 'SOURCE-LOCAL-1'));

  const publishedConflict = branch(base, 'CHANGE-PUBLISHED-2', [source('SOURCE-SHARED-1', 'Published name')]);
  const localConflict = branch(base, 'CHANGE-LOCAL-2', [source('SOURCE-SHARED-1', 'Local name')]);
  assert.throws(
    () =>
      mergeWorkshopContracts(base, publishedConflict, localConflict, {
        revision: '2.0.0',
        changeId: 'CHANGE-MERGED-2',
        evidence: ['SOURCE-OPERATOR-1'],
      }),
    error => error instanceof ImplementationSpecError && error.code === 'WORKSHOP_DIVERGENCE'
  );
});

test('workshop removal is represented by a decision-sourced retirement, never a dropped record', () => {
  const base = fixture();
  base.sources.push(source('SOURCE-RETIRABLE-1', 'Retirable evidence'));
  const validBase = validateContract(base);
  const published = copy(validBase);
  published.revision = '1.1.0';
  published.lineage = {
    previousRevision: validBase.revision,
    previousDigest: digestContract(validBase),
    changeId: 'CHANGE-RETIRE-1',
    evidence: ['SOURCE-OPERATOR-1'],
  };
  const retiring = published.sources.find(record => record.id === 'SOURCE-RETIRABLE-1');
  retiring.lifecycle = 'retired';
  retiring.retirement = {
    decisionSourceId: 'SOURCE-OPERATOR-1',
    rationale: 'The source was explicitly retired in the merge workshop.',
    supersededById: null,
  };
  const local = branch(validBase, 'CHANGE-LOCAL-3', []);
  const merged = mergeWorkshopContracts(validBase, published, local, {
    revision: '2.0.0',
    changeId: 'CHANGE-MERGED-3',
    evidence: ['SOURCE-OPERATOR-1'],
  });
  assert.equal(merged.sources.find(record => record.id === 'SOURCE-RETIRABLE-1').lifecycle, 'retired');

  const dropped = copy(local);
  dropped.sources = dropped.sources.filter(record => record.id !== 'SOURCE-RETIRABLE-1');
  assert.throws(
    () =>
      mergeWorkshopContracts(validBase, published, dropped, {
        revision: '2.0.0',
        changeId: 'CHANGE-MERGED-4',
        evidence: ['SOURCE-OPERATOR-1'],
      }),
    /silently dropped|disappeared/
  );
});

test('in-process refresh rebuilds and verifies all canonical views through its injectable runner', async t => {
  const directory = root(t);
  const canonical = canonicalContract(null, directory, () => implementationTools);
  assert.equal(canonical.contract.revision, '1.0.0');
  assert.equal(
    canonicalContract(null, path.join(directory, 'absent'), () => implementationTools),
    null
  );

  const calls = [];
  const run = async (label, _command, args, _timeout, cwd) => {
    calls.push(label);
    if (label === 'implementation-spec generator') {
      buildImplementationSpec({}, cwd);
    } else if (label === 'use-case generator') {
      await buildUsecases(
        {
          out: 'docs/usecases.md',
          json: 'usecases.built.json',
          capture: !args.includes('--no-capture'),
          only: null,
        },
        cwd
      );
    } else {
      throw new Error('unexpected refresh step ' + label);
    }
  };
  const summary = {};
  await refreshUsecases({ fast: true, only: 'usecases' }, summary, canonical, {
    root: directory,
    run,
    contractTools: () => implementationTools,
  });
  assert.deepEqual(calls, ['implementation-spec generator', 'use-case generator']);
  assert.equal(summary.usecases.status, 'changed');
  assert.equal(summary.usecases.detail, 'captures skipped by --fast');

  const skipped = {};
  await refreshUsecases({ fast: true, only: 'fig' }, skipped, canonical, { root: directory, run });
  assert.match(skipped.usecases.reason, /not selected/);
});

test('contract-bound Figma refresh emits a digest binding and refuses a missing donor', async t => {
  const directory = root(t);
  const canonical = canonicalContract(null, directory, () => implementationTools);
  const manifestFile = path.join(directory, 'prototype.json');
  const manifest = {
    file: manifestFile,
    manifest: {
      productContract: 'product-contract.json',
      schemaFrom: 'tools/.schema/canvas.fig',
      out: 'booking.fig',
    },
  };
  fs.writeFileSync(manifestFile, JSON.stringify(manifest.manifest));
  const summary = {};
  await assert.rejects(
    refreshFig({ fast: false, only: 'fig' }, summary, manifest, canonical, { root: directory }),
    /refusing a contract-bound refresh with a stale \.fig/
  );

  const donor = path.join(directory, 'tools', '.schema', 'canvas.fig');
  fs.mkdirSync(path.dirname(donor), { recursive: true });
  fs.writeFileSync(donor, 'synthetic donor');
  const calls = [];
  await refreshFig({ fast: false, only: 'fig' }, summary, manifest, canonical, {
    root: directory,
    contractTools: () => implementationTools,
    run: async label => {
      calls.push(label);
      if (label === 'Figma generator') fs.writeFileSync(path.join(directory, 'booking.fig'), 'generated fig');
    },
  });
  assert.deepEqual(calls, ['frame dump', 'Figma generator']);
  assert.equal(summary.fig.detail, 'bound to booking.fig.contract.json');
  const binding = JSON.parse(fs.readFileSync(path.join(directory, 'booking.fig.contract.json'), 'utf8'));
  assert.deepEqual(binding.contract, contractMetadata(canonical.contract));

  const fast = {};
  await refreshFig({ fast: true, only: 'fig' }, fast, manifest, canonical, { root: directory });
  assert.match(fast.fig.reason, /fast skips/);
});

test('package history fails stale Markdown and then binds product, test, capture and Figma outputs', async t => {
  const directory = root(t);
  const canonical = canonicalContract(null, directory, () => implementationTools);
  buildImplementationSpec({}, directory);
  await buildUsecases({ out: 'docs/usecases.md', json: 'usecases.built.json', capture: false, only: null }, directory);
  const usecasesMarkdown = path.join(directory, 'docs', 'usecases.md');
  const correctMarkdown = fs.readFileSync(usecasesMarkdown, 'utf8');
  fs.writeFileSync(usecasesMarkdown, '# stale\n');
  assert.throws(
    () => assertMarkdownFresh(canonical.contract, usecasesMarkdown, 'docs/usecases.md', () => implementationTools),
    error => error instanceof RefreshError && /stale/.test(error.message)
  );
  const metadata = contractMetadata(canonical.contract);
  fs.writeFileSync(usecasesMarkdown, metadata.contractId);
  assert.throws(
    () => assertMarkdownFresh(canonical.contract, usecasesMarkdown, 'docs/usecases.md', () => implementationTools),
    /stale/
  );
  fs.writeFileSync(usecasesMarkdown, metadata.contractId + metadata.revision);
  assert.throws(
    () => assertMarkdownFresh(canonical.contract, usecasesMarkdown, 'docs/usecases.md', () => implementationTools),
    /stale/
  );
  fs.writeFileSync(usecasesMarkdown, correctMarkdown);

  fs.writeFileSync(usecasesMarkdown, correctMarkdown.replace(/## USECASE-BOOKING-CREATE[\s\S]*$/, ''));
  assert.throws(
    () => assertMarkdownFresh(canonical.contract, usecasesMarkdown, 'docs/usecases.md', () => implementationTools),
    /structurally stale/
  );
  fs.writeFileSync(usecasesMarkdown, correctMarkdown);

  const technicalMarkdown = path.join(directory, 'docs', 'implementation-spec.md');
  const correctTechnicalMarkdown = fs.readFileSync(technicalMarkdown, 'utf8');
  fs.writeFileSync(
    technicalMarkdown,
    correctTechnicalMarkdown.replace(/## fields[\s\S]*?## relationships/, '## relationships')
  );
  assert.throws(
    () =>
      assertMarkdownFresh(
        canonical.contract,
        technicalMarkdown,
        'docs/implementation-spec.md',
        () => implementationTools
      ),
    /structurally stale/
  );
  fs.writeFileSync(technicalMarkdown, correctTechnicalMarkdown);

  writeCompleteCaptures(directory, canonical.contract);

  const donor = path.join(directory, 'tools', '.schema', 'canvas.fig');
  const fig = path.join(directory, 'booking.fig');
  fs.mkdirSync(path.dirname(donor), { recursive: true });
  fs.writeFileSync(donor, 'synthetic donor');
  fs.writeFileSync(fig, 'generated fig');
  implementationTools.writeArtifactBinding(canonical.contract, fig, fig + '.contract.json', directory);
  const manifest = {
    file: path.join(directory, 'prototype.json'),
    manifest: { schemaFrom: 'tools/.schema/canvas.fig', out: 'booking.fig' },
  };
  const historyFile = writePackageHistory(
    canonical,
    manifest,
    { fast: false, only: null },
    {
      root: directory,
      contractTools: () => implementationTools,
    }
  );
  const history = JSON.parse(fs.readFileSync(historyFile, 'utf8'));
  assert.equal(history.contract.digest, digestContract(canonical.contract));
  for (const artifact of [
    'implementation-spec.built.json',
    'implementation-tests.built.json',
    'usecases.built.json',
    'captures.manifest.json',
    'booking.fig',
    'booking.fig.contract.json',
  ]) {
    assert.ok(
      history.artifacts.some(entry => entry.path === artifact),
      artifact
    );
  }

  const bindingFile = fig + '.contract.json';
  const binding = JSON.parse(fs.readFileSync(bindingFile, 'utf8'));
  binding.contract.revision = '0.0.0';
  fs.writeFileSync(bindingFile, JSON.stringify(binding, null, 2));
  assert.throws(
    () =>
      writePackageHistory(
        canonical,
        manifest,
        { fast: false, only: null },
        {
          root: directory,
          contractTools: () => implementationTools,
        }
      ),
    error => error instanceof ImplementationSpecError && error.code === 'ARTIFACT_BINDING_STALE'
  );
  implementationTools.writeArtifactBinding(canonical.contract, fig, bindingFile, directory);
  fs.appendFileSync(fig, ' tampered');
  assert.throws(
    () =>
      writePackageHistory(
        canonical,
        manifest,
        { fast: false, only: null },
        {
          root: directory,
          contractTools: () => implementationTools,
        }
      ),
    error => error instanceof ImplementationSpecError && error.code === 'ARTIFACT_BINDING_STALE'
  );
});

test('refresh skip and failure branches remain explicit for legacy and incomplete packages', async t => {
  const directory = root(t);
  const productionDefaults = {};
  await refreshUsecases({ fast: false, only: 'usecases' }, productionDefaults, null);
  assert.match(productionDefaults.usecases.reason, /not configured/);
  const figDefaults = {};
  await refreshFig({ fast: false, only: 'usecases' }, figDefaults, null, null);
  assert.match(figDefaults.fig.reason, /not selected/);
  const declared = canonicalContract({ manifest: { productContract: 'product-contract.json' } }, directory);
  assert.equal(declared.contract.contractId, 'PC-ACME-BOOKING');

  const noLegacy = fs.mkdtempSync(path.join(os.tmpdir(), 'refresh-no-legacy-'));
  t.after(() => fs.rmSync(noLegacy, { recursive: true, force: true }));
  const absentSummary = {};
  await refreshUsecases({ fast: false, only: 'usecases' }, absentSummary, null, {
    root: noLegacy,
    run: async () => assert.fail('an absent legacy source must not run a generator'),
  });
  assert.match(absentSummary.usecases.reason, /not configured/);

  fs.writeFileSync(path.join(noLegacy, 'usecases.json'), '{}');
  const legacySummary = {};
  const legacyCalls = [];
  await refreshUsecases({ fast: false, only: 'usecases' }, legacySummary, null, {
    root: noLegacy,
    run: async (label, _command, args) => legacyCalls.push([label, args.includes('--no-capture')]),
  });
  assert.deepEqual(legacyCalls, [['use-case generator', false]]);
  assert.equal(legacySummary.usecases.detail, undefined);

  const notSelected = {};
  await refreshFig({ fast: false, only: 'usecases' }, notSelected, null, null, { root: directory });
  assert.match(notSelected.fig.reason, /not selected/);
  const noManifest = {};
  await refreshFig({ fast: false, only: 'fig' }, noManifest, null, null, { root: directory });
  assert.match(noManifest.fig.reason, /prototype\.json is not configured/);

  const missingDonorManifest = {
    file: path.join(directory, 'prototype.json'),
    manifest: { schemaFrom: 'missing.fig' },
  };
  const missingDonor = {};
  await refreshFig({ fast: false, only: 'fig' }, missingDonor, missingDonorManifest, null, { root: directory });
  assert.match(missingDonor.fig.reason, /schema donor is not configured/);

  buildImplementationSpec({}, directory);
  await buildUsecases({ out: 'docs/usecases.md', json: 'usecases.built.json', capture: false, only: null }, directory);
  const canonical = canonicalContract(null, directory, () => implementationTools);
  assert.throws(
    () => writePackageHistory(canonical, null, { fast: true, only: null }),
    /usecases\.built\.json is missing/
  );
  assert.equal(writePackageHistory(null, null, { fast: true, only: null }), null);
  assert.equal(writePackageHistory(canonical, null, { fast: true, only: 'usecases' }), null);
  assert.throws(
    () =>
      writePackageHistory(
        canonical,
        null,
        { fast: false, only: null },
        {
          root: directory,
          contractTools: () => implementationTools,
        }
      ),
    /capture manifest is not complete/
  );
  assert.ok(
    writePackageHistory(
      canonical,
      null,
      { fast: true, only: null },
      {
        root: directory,
        contractTools: () => implementationTools,
      }
    )
  );
  assert.ok(
    writePackageHistory(
      canonical,
      { file: path.join(directory, 'prototype.json'), manifest: {} },
      { fast: true, only: null },
      { root: directory, contractTools: () => implementationTools }
    )
  );
  assert.throws(
    () => assertMarkdownFresh(canonical.contract, path.join(directory, 'missing.md'), 'missing.md'),
    /missing after regeneration/
  );

  writeCompleteCaptures(directory, canonical.contract);
  const defaultDonor = path.join(directory, 'tools', '.schema', 'canvas.fig');
  fs.mkdirSync(path.dirname(defaultDonor), { recursive: true });
  fs.writeFileSync(defaultDonor, 'donor');
  const defaultManifest = { file: path.join(directory, 'prototype.json'), manifest: {} };
  assert.throws(
    () =>
      writePackageHistory(
        canonical,
        defaultManifest,
        { fast: false, only: null },
        {
          root: directory,
          contractTools: () => implementationTools,
        }
      ),
    /\.fig or its binding is missing/
  );
  fs.writeFileSync(path.join(directory, 'prototype.fig'), 'fig without binding');
  assert.throws(
    () =>
      writePackageHistory(
        canonical,
        defaultManifest,
        { fast: false, only: null },
        {
          root: directory,
          contractTools: () => implementationTools,
        }
      ),
    /\.fig or its binding is missing/
  );

  const noBinding = {};
  await refreshFig({ fast: false, only: 'fig' }, noBinding, defaultManifest, null, {
    root: directory,
    run: async label => {
      if (label === 'Figma generator') fs.writeFileSync(path.join(directory, 'prototype.fig'), 'fig');
    },
  });
  assert.equal(noBinding.fig.detail, undefined);
  assert.equal(fs.existsSync(path.join(directory, 'prototype.fig.contract.json')), false);
});
