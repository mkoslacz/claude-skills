#!/usr/bin/env node
'use strict';

// Build the static prototype's changelog after a workshop change has been
// committed. A generated file cannot contain the SHA of the commit that adds
// it, so refresh.js deliberately invokes this script after the useful commit.
//
// Usage: node tools/build-changelog.js [--limit 50] [--out changelog.json]

const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

class ToolError extends Error {}

const HELP = `Usage: node tools/build-changelog.js [--limit 50] [--out changelog.json]

Writes a static changelog from non-merge Git commits, newest first.

Run this after the workshop change has been committed. A file cannot contain
the SHA of the same commit that writes it; the refresh workflow runs this step
after the commit so the newest useful entry has its real SHA.

Options:
  --limit <n>  Maximum number of non-generated entries to write (default: 50)
  --out <path> Output JSON path, relative to the prototype root (default: changelog.json)
  --help       Show this help
`;

function parseArgs(argv) {
  const options = { limit: 50, out: 'changelog.json' };
  for (let i = 0; i < argv.length; i++) {
    const arg = argv[i];
    if (arg === '--help' || arg === '-h') return { help: true };
    if (arg === '--limit') {
      const value = argv[++i];
      if (!/^[1-9]\d*$/.test(value || '')) throw new ToolError('--limit must be a positive integer');
      options.limit = Number(value);
      continue;
    }
    if (arg === '--out') {
      const value = argv[++i];
      if (!value) throw new ToolError('--out requires a path');
      options.out = value;
      continue;
    }
    throw new ToolError('unknown option: ' + arg + ' (use --help)');
  }
  return options;
}

function git(args, cwd, message) {
  try {
    return execFileSync('git', args, {
      cwd,
      encoding: 'utf8',
      stdio: ['ignore', 'pipe', 'pipe'],
    }).trim();
  } catch (error) {
    const detail = error && error.stderr ? String(error.stderr).trim() : '';
    throw new ToolError(message + (detail ? ': ' + detail : ''));
  }
}

function tryGit(args, cwd) {
  try {
    return execFileSync('git', args, {
      cwd,
      encoding: 'utf8',
      stdio: ['ignore', 'pipe', 'pipe'],
    }).trim();
  } catch (_) {
    return null;
  }
}

function repositoryRoot(cwd) {
  const root = tryGit(['rev-parse', '--show-toplevel'], cwd);
  if (!root) throw new ToolError('not inside a Git repository');
  return root;
}

function normaliseGitHubRemote(remote) {
  if (!remote) return null;
  const scp = remote.match(/^(?:[^@]+@)?github\.com:([^/]+)\/(.+)$/i);
  if (scp) return normaliseRepositoryPath(scp[1], scp[2]);
  try {
    const url = new URL(remote);
    if (url.hostname.toLowerCase() !== 'github.com') return null;
    const [owner, ...rest] = url.pathname.replace(/^\/+/, '').split('/');
    return normaliseRepositoryPath(owner, rest.join('/'));
  } catch (_) {
    return null;
  }
}

function normaliseRepositoryPath(owner, repository) {
  const repo = String(repository || '')
    .replace(/\.git$/i, '')
    .replace(/\/+$/, '');
  if (!owner || !repo || repo.includes('/')) return null;
  return 'https://github.com/' + owner + '/' + repo;
}

function parseLog(output) {
  return output
    .split('\x1e')
    .slice(1)
    .map(record => {
      const fields = record.split('\0');
      const [sha, short, date, subject, body, ...files] = fields;
      return {
        sha: sha || '',
        short: short || '',
        date: date || '',
        subject: subject || '',
        body: (body || '').trim(),
        // Git inserts the normal log-record newline before the first --name-only
        // path even with -z. It is presentation whitespace, not part of a path.
        files: files.map(file => file.replace(/^\r?\n/, '')).filter(Boolean),
      };
    })
    .filter(entry => entry.sha);
}

function generatedArtifactOnly(files) {
  return (
    files.length > 0 &&
    files.every(file => {
      const name = file.replace(/\\/g, '/');
      return (
        name === 'changelog.json' ||
        name.endsWith('/changelog.json') ||
        name === 'usecases.built.json' ||
        name.endsWith('/usecases.built.json') ||
        name === 'docs/usecases.md' ||
        name.endsWith('/docs/usecases.md') ||
        /(^|\/)docs\/usecases(?:\/|$)/.test(name) ||
        /(^|\/)preview-[^/]+\.png$/i.test(name) ||
        /\.fig$/i.test(name)
      );
    })
  );
}

function rTags(root) {
  const raw = git(['for-each-ref', '--format=%(refname:short)', 'refs/tags'], root, 'could not read Git tags');
  return raw.split(/\r?\n/).filter(tag => /^r[^\s]*$/i.test(tag));
}

function closestRound(root, sha, tags) {
  let best = null;
  for (const tag of tags) {
    const target = tag + '^{}';
    // `merge-base --is-ancestor` uses status 1 for false and no stdout for true.
    let count = null;
    try {
      execFileSync('git', ['merge-base', '--is-ancestor', sha, target], { cwd: root, stdio: 'ignore' });
      count = Number(git(['rev-list', '--count', sha + '..' + target], root, 'could not measure round distance'));
    } catch (_) {
      // This r* tag is older than, or unrelated to, the commit.
    }
    if (
      count !== null &&
      Number.isFinite(count) &&
      (!best || count < best.distance || (count === best.distance && tag < best.tag))
    ) {
      best = { tag, distance: count };
    }
  }
  return best ? best.tag : 'unreleased';
}

function loadEntries(root, repository, limit) {
  // Unit and record separators keep multi-line bodies and punctuation in subjects intact.
  const raw = git(
    ['log', '--no-merges', '--date=short', '--format=%x1e%H%x00%h%x00%ad%x00%s%x00%b%x00', '--name-only', '-z'],
    root,
    'could not read Git history'
  );
  const tags = rTags(root);
  return parseLog(raw)
    .filter(entry => !generatedArtifactOnly(entry.files))
    .slice(0, limit)
    .map(entry => ({
      sha: entry.sha,
      short: entry.short,
      date: entry.date,
      subject: entry.subject,
      body: entry.body,
      screens: entry.files.filter(file => /\.html$/i.test(file)),
      round: closestRound(root, entry.sha, tags),
      url: repository ? repository + '/commit/' + entry.sha : null,
    }));
}

function writeAtomic(file, contents) {
  fs.mkdirSync(path.dirname(file), { recursive: true });
  const temporary = file + '.tmp-' + process.pid + '-' + Math.random().toString(36).slice(2, 8);
  try {
    fs.writeFileSync(temporary, contents);
    fs.renameSync(temporary, file);
  } finally {
    try {
      fs.unlinkSync(temporary);
    } catch (_) {
      /* promoted or already absent */
    }
  }
}

function build(options, cwd = process.cwd()) {
  const root = repositoryRoot(cwd);
  if (git(['rev-parse', '--is-shallow-repository'], root, 'could not inspect Git history') === 'true') {
    throw new ToolError('Git history is shallow; fetch full history before generating the changelog');
  }
  const repository = normaliseGitHubRemote(tryGit(['remote', 'get-url', 'origin'], root));
  const output = path.resolve(cwd, options.out);
  const entries = loadEntries(root, repository, options.limit);
  const document = {
    generatedAt: new Date().toISOString(),
    repository,
    limited: true,
    limit: options.limit,
    entries,
  };
  writeAtomic(output, JSON.stringify(document, null, 2) + '\n');
  return { output, document };
}

function main() {
  try {
    const options = parseArgs(process.argv.slice(2));
    if (options.help) {
      process.stdout.write(HELP);
      return;
    }
    const result = build(options);
    console.log('wrote ' + result.document.entries.length + ' changelog entries → ' + result.output);
  } catch (error) {
    console.error('build-changelog: ' + (error && error.message ? error.message : String(error)));
    process.exitCode = 1;
  }
}

if (require.main === module) main();

module.exports = {
  ToolError,
  parseArgs,
  normaliseGitHubRemote,
  parseLog,
  generatedArtifactOnly,
  build,
};
