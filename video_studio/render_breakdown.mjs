// Render the prepared /breakdown HyperFrames composition via Playwright + ffmpeg.exe
import { chromium } from './pulselink_explainer/node_modules/playwright/index.mjs';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(HERE, 'breakdown_pulselink', '.work', 'pulselink.breakdown');
const OUT_MP4 = path.resolve(HERE, 'breakdown_pulselink', 'pulselink.breakdown.mp4');
const FFMPEG = path.resolve(HERE, '..', '.agents', 'kit', 'bin', 'ffmpeg.exe');

const types = {
  '.html': 'text/html',
  '.js': 'text/javascript',
  '.woff2': 'font/woff2',
  '.css': 'text/css',
};

const server = http.createServer((req, res) => {
  const rel = decodeURIComponent(req.url.split('?')[0]);
  const p = path.resolve(WORK, '.' + path.posix.normalize('/' + rel));
  if (!p.startsWith(WORK)) { res.writeHead(403); res.end(); return; }
  fs.readFile(p, (e, d) => {
    if (e) { res.writeHead(404); res.end(); return; }
    res.writeHead(200, { 'content-type': types[path.extname(p)] || 'application/octet-stream' });
    res.end(d);
  });
}).listen(0, '127.0.0.1');

await new Promise((ok) => server.once('listening', ok));
const port = server.address().port;

const browser = await chromium.launch({
  channel: 'chrome',
  args: ['--enable-gpu', '--ignore-gpu-blocklist'],
});
const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
await page.goto(`http://127.0.0.1:${port}/index.html`);
await page.evaluate(() => window.__hf.buildReady.breakdown);

const FPS = 30;
const DUR = 16.87; // 31.79 - 14.92
const TOTAL_FRAMES = Math.round(DUR * FPS);

const ff = spawn(FFMPEG, [
  '-y', '-v', 'error',
  '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'png', '-i', '-',
  '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p',
  OUT_MP4,
], { stdio: ['pipe', 'inherit', 'inherit'] });

const t0 = Date.now();
for (let n = 0; n < TOTAL_FRAMES; n++) {
  const t = n / FPS;
  await page.evaluate((time) => {
    window.dispatchEvent(new CustomEvent('hf-seek', { detail: { time } }));
  }, t);
  const buf = await page.screenshot({ clip: { x: 0, y: 0, width: 1080, height: 1920 }, type: 'png' });
  if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
  if (n % 60 === 0) console.log(`breakdown frame ${n}/${TOTAL_FRAMES} (${Math.round((Date.now() - t0) / 1000)}s)`);
}
ff.stdin.end();
await new Promise((r) => ff.on('close', r));
await browser.close();
server.close();
console.log(`Rendered breakdown: ${OUT_MP4}`);
