// Claude Wrap posters — by Nabih. Renders every NN-*.html of a folder to a 1080x1920 PNG.
// usage: node shot.mjs wrap/posters
import { chromium } from '../scripts/node_modules/playwright-core/index.mjs';
import { pathToFileURL } from 'node:url'; import path from 'node:path'; import fs from 'node:fs';
const dir = path.resolve(process.argv[2] || '.');
const pages = fs.readdirSync(dir).filter(f => /^\d\d-.*\.html$/.test(f)).sort();
let b; try { b = await chromium.launch({ channel: 'chrome' }); } catch { b = await chromium.launch(); }
const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
for (const f of pages) {
  await p.goto(pathToFileURL(path.join(dir, f)).href); await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: path.join(dir, f.replace(/\.html$/, '.png')) }); console.log(f.replace(/\.html$/, '.png'));
}
await b.close();
