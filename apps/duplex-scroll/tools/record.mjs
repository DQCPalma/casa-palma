// Gravação determinística da página: avança o scroll frame a frame via window.__cp.render(p).
//
// Ferramenta de desenvolvimento, não dependência da página. Requer playwright-core instalado
// fora do projeto (variável PLAYWRIGHT_CORE com o caminho do index.mjs) e um Chrome/Chromium.
//
// Windows com GPU: Chrome em headless, ANGLE sobre D3D11 (por omissão).
// Linux sem GPU: CHROMIUM=/usr/bin/chromium HEADED=1 ANGLE=gl DISPLAY=:99 (Mesa no ecrã virtual).
//
//   node tools/record.mjs stills  http://127.0.0.1:8731/ out/ 0 0.2 0.5 0.8 1
//   node tools/record.mjs video   http://127.0.0.1:8731/ out/ --frames 360 --size 1280x720
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const WIN = process.platform === 'win32';
const PW = process.env.PLAYWRIGHT_CORE
  || path.join(WIN ? os.tmpdir() : '/tmp', WIN ? 'cp-tools' : 'tools', 'node_modules', 'playwright-core', 'index.mjs');
const { chromium } = await import(pathToFileURL(PW).href);

const [mode, baseUrl, outDir, ...rest] = process.argv.slice(2);
const opt = (name, def) => { const i = rest.indexOf(name); return i >= 0 ? rest[i + 1] : def; };
const [W, H] = opt('--size', '1280x720').split('x').map(Number);
fs.mkdirSync(outDir, { recursive: true });

const browser = await chromium.launch({
  executablePath: process.env.CHROMIUM
    || (WIN ? 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe' : '/usr/bin/chromium'),
  headless: !process.env.HEADED,
  args: [`--use-angle=${process.env.ANGLE || (WIN ? 'd3d11' : 'gl')}`, '--ignore-gpu-blocklist', '--enable-gpu',
    `--window-size=${W},${H}`, '--hide-scrollbars'],
  env: { ...process.env, DISPLAY: process.env.DISPLAY || ':99', LP_NUM_THREADS: process.env.LP_NUM_THREADS || '8' },
});
const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
page.on('console', (m) => { if (m.type() !== 'debug') console.log(`[page:${m.type()}] ${m.text()}`); });
page.on('pageerror', (e) => console.log(`[page:error] ${e.message}`));

const url = baseUrl + (baseUrl.includes('?') ? '&' : '?') + 'capture=1';
const t0 = Date.now();
await page.goto(url, { waitUntil: 'load', timeout: 600000 });
await page.waitForFunction(() => window.__cp && window.__cp.ready, null, { timeout: 600000 });
await page.evaluate(() => window.__cp.ready);
const gl = await page.evaluate(() => {
  const c = document.createElement('canvas').getContext('webgl2');
  const ext = c && c.getExtension('WEBGL_debug_renderer_info');
  return ext ? c.getParameter(ext.UNMASKED_RENDERER_WEBGL) : 'desconhecido';
});
console.log(`pronto em ${((Date.now() - t0) / 1000).toFixed(1)} s · renderer: ${gl}`);

async function shot(p, file) {
  const t = Date.now();
  await page.evaluate((v) => window.__cp.render(v), p);
  await page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))));
  await page.screenshot({ path: file });
  return Date.now() - t;
}

if (mode === 'stills') {
  for (const v of rest.filter((x) => !x.startsWith('--') && !isNaN(Number(x)))) {
    const p = Number(v);
    const f = path.join(outDir, `still-${p.toFixed(3)}.png`);
    const ms = await shot(p, f);
    console.log(`${f} (${ms} ms)`);
  }
} else if (mode === 'video') {
  // --frames N: frames de movimento; --hold-start/--hold-end: frames parados no início/fim
  const n = Number(opt('--frames', '360'));
  const from = Number(opt('--from', '0'));
  const to = Number(opt('--to', '1'));
  const h0 = Number(opt('--hold-start', '0'));
  const h1 = Number(opt('--hold-end', '0'));
  const framesDir = path.join(outDir, 'frames');
  fs.mkdirSync(framesDir, { recursive: true });
  const name = (i) => path.join(framesDir, `${String(i).padStart(5, '0')}.png`);
  for (let i = 0; i < n; i++) {
    const p = from + (to - from) * (i / (n - 1));
    const f = name(h0 + i);
    if (fs.existsSync(f)) continue; // retomável
    const ms = await shot(p, f);
    if (i % 20 === 0) console.log(`frame ${i}/${n} p=${p.toFixed(3)} (${ms} ms)`);
  }
  for (let i = 0; i < h0; i++) fs.copyFileSync(name(h0), name(i));
  for (let i = 0; i < h1; i++) fs.copyFileSync(name(h0 + n - 1), name(h0 + n + i));
  console.log(`${h0 + n + h1} frames em ${framesDir}`);
}
await browser.close();
