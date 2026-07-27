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
    p.on('close', code => {
      if (code === 0 && fs.existsSync(job.out)) { ok++; console.log('  ok   ' + job.id); }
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
