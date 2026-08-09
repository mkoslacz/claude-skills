#!/usr/bin/env node
'use strict';

const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { spawnSync } = require('node:child_process');
const renderer = require('../render-comments-rules.js');

const ROOT = path.resolve(__dirname, '..');
const SUITES = Object.freeze({
  anchor: [
    path.join(ROOT, 'test', 'comments', 'comment-authoring.test.js'),
    path.join(ROOT, 'test', 'comments', 'anchor-rules.emulator.js'),
  ],
  owner: [
    path.join(ROOT, 'test', 'comments', 'owner-deletion.test.js'),
    path.join(ROOT, 'test', 'comments', 'owner-rules.emulator.js'),
  ],
  domain: [path.join(ROOT, 'test', 'comments', 'domain-rules.emulator.js')],
});

const FIXTURE_CONFIG = Object.freeze({
  prototypeId: 'prototype-comments-emulator',
  firebase: {
    apiKey: 'public-test-key',
    authDomain: 'prototype-comments-emulator.firebaseapp.com',
    projectId: 'prototype-comments-emulator',
    appId: '1:123:web:abc',
  },
  allowedEmailDomains: ['acme.example'],
});

function run(suiteName, overrides = {}) {
  const suite = SUITES[suiteName];
  if (!suite) throw new Error(`Unknown comments emulator suite: ${suiteName || '(missing)'}.`);
  const sourceConfig = JSON.parse(fs.readFileSync(path.join(ROOT, 'firebase.json'), 'utf8'));
  const temporary = fs.mkdtempSync(
    path.join(overrides.temporaryRoot || os.tmpdir(), `prototype-comments-${suiteName}-`)
  );
  const processId = overrides.processId || process.pid;
  const port = 8200 + (processId % 1000);
  const projectId = `demo-prototype-comments-${suiteName}-${processId}`;
  const firebaseBin = path.join(
    ROOT,
    'node_modules',
    '.bin',
    process.platform === 'win32' ? 'firebase.cmd' : 'firebase'
  );
  const spawn = overrides.spawnSync || spawnSync;
  const stdout = overrides.stdout || process.stdout;
  const stderr = overrides.stderr || process.stderr;
  let result;
  let cleanupError = null;
  try {
    renderer.validateDeployConfig(sourceConfig);
    const configPath = path.join(temporary, 'comments.config.json');
    const schemaPath = path.join(temporary, 'comments.config.schema.json');
    const templatePath = path.join(temporary, 'comments.rules.template');
    const outputPath = path.join(temporary, 'generated', 'comments.rules');
    const firebaseConfigPath = path.join(temporary, 'firebase.json');
    fs.writeFileSync(configPath, JSON.stringify(overrides.fixtureConfig || FIXTURE_CONFIG), 'utf8');
    fs.copyFileSync(path.resolve(ROOT, '..', 'templates', 'comments.config.schema.json'), schemaPath);
    fs.copyFileSync(path.resolve(ROOT, '..', 'templates', 'comments.rules'), templatePath);
    fs.writeFileSync(
      firebaseConfigPath,
      JSON.stringify(
        {
          firestore: sourceConfig.firestore,
          emulators: {
            firestore: { host: '127.0.0.1', port, websocketPort: port + 1 },
            hub: { host: '127.0.0.1', port: port + 2 },
            logging: { host: '127.0.0.1', port: port + 3 },
            singleProjectMode: true,
            ui: { enabled: false },
          },
        },
        null,
        2
      )
    );
    renderer.renderRules({ configPath, firebaseConfigPath, outputPath, schemaPath, templatePath });
    const testCommand = [
      JSON.stringify(process.execPath),
      '--test',
      '--test-concurrency=1',
      ...suite.map(file => JSON.stringify(file)),
    ].join(' ');
    result = spawn(
      firebaseBin,
      ['emulators:exec', '--only', 'firestore', '--project', projectId, '--config', 'firebase.json', testCommand],
      {
        cwd: temporary,
        encoding: 'utf8',
        env: { ...process.env, COMMENT_EMULATOR_PROJECT: projectId },
        stdio: ['ignore', 'pipe', 'pipe'],
      }
    );
    stdout.write(result.stdout || '');
    stderr.write(result.stderr || '');
  } finally {
    try {
      fs.rmSync(temporary, { force: true, recursive: true });
    } catch (error) {
      cleanupError = error;
    }
  }
  if (cleanupError) throw new Error(`Comments emulator cleanup failed: ${cleanupError.message}`);
  if (result.error) throw result.error;
  if (result.status !== 0) {
    throw new Error(`Comments emulator suite ${suiteName} failed with exit ${result.status}.`);
  }
}

if (require.main === module) {
  try {
    run(process.argv[2]);
  } catch (error) {
    console.error(error.message);
    process.exitCode = 1;
  }
}

module.exports = { run, SUITES };
