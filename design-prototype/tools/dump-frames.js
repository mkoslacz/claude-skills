// Dump every frame listed in the manifest, ready for generate-fig.js.
//
//   node dump-frames.js [prototype.json] [frame-id ...]
//
// Each frame is rendered with `?nopanel=1` appended — export mode: the prototype
// settings panel is not built and fixed bars join the normal flow. Without it the
// bars are captured at the bottom edge of the capture window, which lands in the
// middle of a several-thousand-pixel-tall frame.
//
// Pass frame ids to re-dump only those (the slow part is Chrome, ~2-6 s per frame).
const fs = require('fs');
const path = require('path');
const { spawn } = require('child_process');

const args = process.argv.slice(2);
const manifestPath = path.resolve(args[0] && args[0].endsWith('.json') ? args.shift() : 'prototype.json');
if (!fs.existsSync(manifestPath)) {
  console.error('manifest not found: ' + manifestPath + '  (see prototype.example.json)');
  process.exit(1);
}
const M = JSON.parse(fs.readFileSync(manifestPath, 'utf8'));
const ROOT = path.dirname(manifestPath);
const only = new Set(args);

const DUMPS = path.resolve(ROOT, M.dumpDir || 'tools/dumps');
const PAGES = path.resolve(ROOT, M.pagesDir || '.');
const JOBS = +(process.env.JOBS || M.jobs || 3);
// A frame takes ~2-6 s of Chrome, and dump-dom.js already bounds its own navigation at
// 60 s (dump-dom.js:22); 90 s is that inner bound plus headroom for browser launch, the
// font-settle wait and the JSON write, so this fires only when the child has failed to
// honour its own timeout — never on a merely slow render.
const FRAME_TIMEOUT_MS = +(process.env.FRAME_TIMEOUT_MS || M.frameTimeoutMs || 90000);
fs.mkdirSync(DUMPS, { recursive: true });

const queue = [];
for (const row of (M.rows || [])) {
  for (const fr of (row.frames || [])) {
    if (only.size && !only.has(fr.id)) continue;
    const sep = fr.page.includes('?') ? '&' : '?';
    queue.push({
      id: fr.id,
      url: 'file://' + path.join(PAGES, fr.page) + sep + 'nopanel=1',
      width: fr.width || M.width || 1440,
      out: path.join(DUMPS, 'dump-' + fr.id + '.json'),
    });
  }
}
if (!queue.length) { console.error('nothing to dump'); process.exit(1); }

let ok = 0, fail = 0;
function runOne(job) {
  return new Promise(resolve => {
    const p = spawn(process.execPath, [path.join(__dirname, 'dump-dom.js'), job.url, job.out, String(job.width)], { stdio: 'ignore' });
    let timedOut = false;
    const timer = setTimeout(() => { timedOut = true; p.kill('SIGKILL'); }, FRAME_TIMEOUT_MS);
    p.on('close', code => {
      // Clear first: an uncleared timer keeps the event loop alive past the last frame.
      clearTimeout(timer);
      // `timedOut` is checked before the exit code, not alongside it. A killed child
      // exits with a null code so it would already fail the test below, but it may also
      // have left a truncated dump behind, and a child that races the kill could still
      // report 0 — neither may ever be counted as ok.
      if (timedOut) {
        fail++;
        console.log('  FAIL ' + job.id + '  (' + job.url + ')  timed out after ' + FRAME_TIMEOUT_MS + ' ms, killed');
      } else if (code === 0 && fs.existsSync(job.out)) { ok++; console.log('  ok   ' + job.id); }
      else { fail++; console.log('  FAIL ' + job.id + '  (' + job.url + ')'); }
      resolve();
    });
  });
}

(async () => {
  const running = new Set();
  for (const job of queue) {
    const p = runOne(job).then(() => running.delete(p));
    running.add(p);
    if (running.size >= JOBS) await Promise.race(running);
  }
  await Promise.all(running);
  console.log(ok + ' dumped, ' + fail + ' failed → ' + DUMPS);
  process.exit(fail ? 1 : 0);
})();
