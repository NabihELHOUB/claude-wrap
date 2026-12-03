// Claude Wrap — by Nabih (github.com/NabihELHOUB/claude-wrap)
// Films the story frame by frame with headless Chrome, then encodes with ffmpeg.
//   node render.mjs <page-dir> video <out.mp4> [fps=30]
//   node render.mjs <page-dir> stills <out-dir> 0.5 2.1 6.3 ...
//   MB=4 node render.mjs ...   motion blur (4 sub-frames per frame) for pages that support it (ultimate/story.html)
import { chromium } from 'playwright-core';
import { spawn } from 'node:child_process';
import { writeFileSync, mkdirSync } from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
const [dir, mode, out, ...rest] = process.argv.slice(2);
if (!dir || !mode || !out) { console.error('usage: node render.mjs <page-dir> video|stills <out> ...'); process.exit(1); }
let browser;
try { browser = await chromium.launch({ channel: 'chrome', headless: true, args: ['--allow-file-access-from-files'] }); }
catch { browser = await chromium.launch({ headless: true, args: ['--allow-file-access-from-files'] }); }
const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
page.on('pageerror', e => console.error('PAGE ERROR', e.message));
await page.goto(pathToFileURL(path.resolve(dir, 'story.html')).href + '?render' + (process.env.MB ? '&mb=' + process.env.MB : ''));
await page.evaluate(() => window.ready);
const info = await page.evaluate(() => window.TIMELINE);
const grab = async (t) => Buffer.from(await page.evaluate((t) => { window.render(t); return document.getElementById('c').toDataURL('image/jpeg', 0.93).slice(23); }, t), 'base64');
if (mode === 'stills') {
  mkdirSync(out, { recursive: true });
  for (const t of rest.map(Number)) writeFileSync(path.join(out, `t${t.toFixed(2).padStart(5, '0')}.jpg`), await grab(t));
} else {
  const fps = Number(rest[0] || 30), n = Math.round(info.DURATION * fps);
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let i = 0; i < n; i++) {
    const buf = await grab(i / fps);
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r));
}
console.log(JSON.stringify(info));
await browser.close();
