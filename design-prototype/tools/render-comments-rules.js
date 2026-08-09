#!/usr/bin/env node
'use strict';

const crypto = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');

const comments = require('./comments.js');

const TEMPLATE_MARKER = 'PROTO_COMMENTS_RULES_TEMPLATE_V1 — NON-DEPLOYABLE INPUT.';
const DOMAIN_PLACEHOLDER = '@@REVIEWER_DOMAIN_PREDICATE@@';
const GENERATED_MARKER = 'PROTO_COMMENTS_RULES_GENERATED_V1';
const DEPLOY_RULES_PATH = 'generated/comments.rules';
const PREDEPLOY_COMMAND =
  'node render-comments-rules.js --config ../comments.config.json --schema ../comments.config.schema.json ' +
  '--template ../templates/comments.rules --output generated/comments.rules --firebase-config firebase.json';

function fail(code, detail) {
  throw new Error(`${code}: ${detail}`);
}

function readJson(filePath, label, fileSystem = fs) {
  let source;
  try {
    source = fileSystem.readFileSync(filePath, 'utf8');
  } catch (error) {
    fail('COMMENTS_RULES_INPUT_UNREADABLE', `${label} ${filePath}: ${error.message}`);
  }
  try {
    return JSON.parse(source);
  } catch (error) {
    fail('COMMENTS_RULES_INPUT_INVALID_JSON', `${label} ${filePath}: ${error.message}`);
  }
}

function validateDeployConfig(value) {
  const firestore = value && value.firestore;
  if (!firestore || firestore.rules !== DEPLOY_RULES_PATH) {
    fail(
      'COMMENTS_RULES_DEPLOY_CONFIG_INVALID',
      `firestore.rules must be ${DEPLOY_RULES_PATH}; templates and alternate outputs are not deploy inputs.`
    );
  }
  if (
    !Array.isArray(firestore.predeploy) ||
    firestore.predeploy.length !== 1 ||
    firestore.predeploy[0] !== PREDEPLOY_COMMAND
  ) {
    fail(
      'COMMENTS_RULES_DEPLOY_CONFIG_INVALID',
      'firestore.predeploy must run the canonical renderer command immediately before deployment.'
    );
  }
  return value;
}

function escapeRulesRegexLiteral(domain) {
  const regex = domain.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  return regex.replace(/\\/g, '\\\\').replace(/'/g, "\\'");
}

function reviewerDomainPredicate(domains) {
  if (!domains.length) return 'false';
  const alternatives = domains.map(escapeRulesRegexLiteral).join('|');
  return `request.auth.token.email.lower().matches('^[^@]+@(${alternatives})$')`;
}

function digestFor(domains, template) {
  return crypto.createHash('sha256').update(JSON.stringify({ domains, template })).digest('hex');
}

function renderSource(config, schema, template) {
  const validated = comments.validateCommentsConfig(config, schema);
  const domains = (validated.allowedEmailDomains || []).slice().sort();
  if (typeof template !== 'string' || !template.includes(TEMPLATE_MARKER)) {
    fail('COMMENTS_RULES_TEMPLATE_INVALID', 'the non-deployable template marker is missing.');
  }
  if (template.split(DOMAIN_PLACEHOLDER).length !== 2) {
    fail('COMMENTS_RULES_TEMPLATE_INVALID', 'the reviewer-domain placeholder must occur exactly once.');
  }
  const digest = digestFor(domains, template);
  const generatedHeader = `// ${GENERATED_MARKER}; config-template-sha256=${digest}.\n`;
  const body = template
    .replace(`// ${TEMPLATE_MARKER}\n`, '')
    .replace(DOMAIN_PLACEHOLDER, () => reviewerDomainPredicate(domains));
  if (body.includes(TEMPLATE_MARKER) || body.includes(DOMAIN_PLACEHOLDER)) {
    fail('COMMENTS_RULES_RENDER_INCOMPLETE', 'template-only content survived rendering.');
  }
  return { digest, domains, source: generatedHeader + body };
}

function verifyRenderedSource(source, config, schema, template) {
  const expected = renderSource(config, schema, template);
  if (source !== expected.source) {
    fail('COMMENTS_RULES_OUTPUT_STALE', 'generated rules do not match the current validated config and template.');
  }
  return expected;
}

function writeAtomically(outputPath, source, fileSystem = fs) {
  fileSystem.mkdirSync(path.dirname(outputPath), { recursive: true });
  const temporary = `${outputPath}.tmp-${process.pid}`;
  try {
    fileSystem.writeFileSync(temporary, source, 'utf8');
    fileSystem.renameSync(temporary, outputPath);
  } finally {
    if (fileSystem.existsSync(temporary)) fileSystem.rmSync(temporary, { force: true });
  }
}

function renderRules(options = {}) {
  const fileSystem = options.fileSystem || fs;
  const configPath = path.resolve(options.configPath || '../comments.config.json');
  const schemaPath = path.resolve(options.schemaPath || '../comments.config.schema.json');
  const templatePath = path.resolve(options.templatePath || '../templates/comments.rules');
  const outputPath = path.resolve(options.outputPath || DEPLOY_RULES_PATH);
  const firebaseConfigPath = path.resolve(options.firebaseConfigPath || 'firebase.json');
  if (templatePath === outputPath) {
    fail('COMMENTS_RULES_OUTPUT_INVALID', 'the generated output must not overwrite or reuse the template path.');
  }
  const deployConfig = validateDeployConfig(readJson(firebaseConfigPath, 'Firebase config', fileSystem));
  const configuredOutputPath = path.resolve(path.dirname(firebaseConfigPath), deployConfig.firestore.rules);
  if (outputPath !== configuredOutputPath) {
    fail('COMMENTS_RULES_OUTPUT_INVALID', `output must be the configured deploy artifact ${configuredOutputPath}.`);
  }
  const config = readJson(configPath, 'comments config', fileSystem);
  const schema = readJson(schemaPath, 'comments schema', fileSystem);
  let template;
  try {
    template = fileSystem.readFileSync(templatePath, 'utf8');
  } catch (error) {
    fail('COMMENTS_RULES_INPUT_UNREADABLE', `rules template ${templatePath}: ${error.message}`);
  }
  const rendered = renderSource(config, schema, template);
  writeAtomically(outputPath, rendered.source, fileSystem);
  verifyRenderedSource(fileSystem.readFileSync(outputPath, 'utf8'), config, schema, template);
  return { ...rendered, outputPath };
}

function parseArgs(argv) {
  const names = new Map([
    ['--config', 'configPath'],
    ['--schema', 'schemaPath'],
    ['--template', 'templatePath'],
    ['--output', 'outputPath'],
    ['--firebase-config', 'firebaseConfigPath'],
  ]);
  const options = {};
  const args = [...argv];
  while (args.length) {
    const argument = args.shift();
    const name = names.get(argument);
    if (!name) fail('COMMENTS_RULES_ARGUMENT_INVALID', `unknown argument ${argument}.`);
    const value = args.shift();
    if (!value || value.startsWith('--')) {
      fail('COMMENTS_RULES_ARGUMENT_INVALID', `${argument} requires a path.`);
    }
    options[name] = value;
  }
  return options;
}

function main(argv = process.argv.slice(2)) {
  const result = renderRules(parseArgs(argv));
  process.stdout.write(`Rendered ${result.domains.length} reviewer domain(s) to ${result.outputPath}.\n`);
}

if (require.main === module) {
  try {
    main();
  } catch (error) {
    console.error(error.message);
    process.exitCode = 1;
  }
}

module.exports = {
  DEPLOY_RULES_PATH,
  DOMAIN_PLACEHOLDER,
  GENERATED_MARKER,
  PREDEPLOY_COMMAND,
  TEMPLATE_MARKER,
  digestFor,
  escapeRulesRegexLiteral,
  main,
  parseArgs,
  renderRules,
  renderSource,
  reviewerDomainPredicate,
  validateDeployConfig,
  verifyRenderedSource,
};
