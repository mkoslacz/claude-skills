'use strict';

/**
 * This package intentionally stays dependency-light: Node's native test runner
 * supplies the behavioral lane, while this focused rule set catches unsafe
 * JavaScript states without imposing a style migration on copied prototypes.
 *
 * The config sits at `design-prototype/`, not at `design-prototype/tools/`, and
 * that placement is the enforcement boundary rather than a tidiness choice. A
 * flat config ignores every file outside its own base path, so a config rooted
 * at `tools/` cannot reach `templates/` at all — the shipped browser runtime
 * embedded into every generated prototype reported "File ignored because
 * outside of base path" and received no rules. Rooting it one level up puts
 * `tools/` and `templates/` inside the same base path, which is what lets one
 * rule set cover both. Moving it back down silently un-lints the templates.
 *
 * The `files` entry is likewise load-bearing. Flat config's bare `*.js` matches
 * the top level only, so the previous two-entry list — top-level scripts plus a
 * recursive entry under `test` — gave the `quality` directory (the npm-audit
 * gate and the coverage ratchet) zero rules and zero globals, while `--debug`
 * still printed "Linting code for quality/…" so the run looked complete. A
 * single recursive entry is what reaches every directory. Any narrowing here
 * must be a reviewed decision, and `test/quality/lint-scope.test.js` asserts
 * the reach independently.
 */
module.exports = [
  {
    // Matched at any depth: the base path is now `design-prototype/`, so the
    // installed dependencies live at `tools/node_modules/`, not at the config's
    // own level.
    ignores: ['**/node_modules/**'],
  },
  {
    files: ['**/*.js'],
    languageOptions: {
      ecmaVersion: 'latest',
      sourceType: 'commonjs',
      globals: {
        AbortController: 'readonly',
        Buffer: 'readonly',
        Image: 'readonly',
        URL: 'readonly',
        URLSearchParams: 'readonly',
        XMLSerializer: 'readonly',
        __dirname: 'readonly',
        __filename: 'readonly',
        btoa: 'readonly',
        clearTimeout: 'readonly',
        console: 'readonly',
        document: 'readonly',
        getComputedStyle: 'readonly',
        history: 'readonly',
        localStorage: 'readonly',
        location: 'readonly',
        module: 'writable',
        process: 'readonly',
        require: 'readonly',
        setTimeout: 'readonly',
        unescape: 'readonly',
        window: 'readonly',
      },
    },
    rules: {
      'no-dupe-else-if': 'error',
      'no-dupe-keys': 'error',
      'no-redeclare': 'error',
      'no-undef': 'error',
      'no-unreachable': 'error',
      'no-unsafe-finally': 'error',
      'valid-typeof': 'error',
    },
  },
];
