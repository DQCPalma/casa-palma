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
const format = mode === 'video' ? opt('--format', 'png') : 'png';
if (!['png', 'jpeg'].includes(format)) throw new Error('--format: use png ou jpeg');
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
const cdp = format === 'jpeg' ? await page.context().newCDPSession(page) : null;
page.on('console', (m) => { if (m.type() !== 'debug') console.log(`[page:${m.type()}] ${m.text()}`); });
page.on('pageerror', (e) => console.log(`[page:error] ${e.message}`));

const url = baseUrl + (baseUrl.includes('?') ? '&' : '?') + 'capture=1' + (mode === 'reflections' ? '&bake-reflections' : '');
const t0 = Date.now();
await page.goto(url, { waitUntil: 'load', timeout: 600000 });
await page.waitForFunction(() => window.__cp && window.__cp.ready, null, { timeout: 600000 });
await page.evaluate(() => window.__cp.ready);
await page.waitForFunction(() => parseFloat(getComputedStyle(document.getElementById('loader')).opacity) === 0);
const gl = await page.evaluate(() => {
  const c = document.createElement('canvas').getContext('webgl2');
  const ext = c && c.getExtension('WEBGL_debug_renderer_info');
  return ext ? c.getParameter(ext.UNMASKED_RENDERER_WEBGL) : 'desconhecido';
});
console.log(`pronto em ${((Date.now() - t0) / 1000).toFixed(1)} s · renderer: ${gl}`);

async function shot(p, file) {
  const t = Date.now();
  await page.evaluate((v) => window.__cp.render(v), p);
  if (cdp) {
    const { data } = await cdp.send('Page.captureScreenshot', { format, quality: 96, optimizeForSpeed: true });
    fs.writeFileSync(file, Buffer.from(data, 'base64'));
  } else {
    await page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))));
    await page.screenshot({ path: file });
  }
  return Date.now() - t;
}

if (mode === 'reflections') {
  const maps = await page.evaluate(() => window.__cp.reflections);
  for (const [name, data] of Object.entries(maps)) fs.writeFileSync(path.join(outDir, name + '.hdr'), Buffer.from(data, 'base64'));
} else if (mode === 'stills') {
  for (const v of rest.filter((x) => !x.startsWith('--') && !isNaN(Number(x)))) {
    const p = Number(v);
    const f = path.join(outDir, `still-${p.toFixed(3)}.png`);
    const ms = await shot(p, f);
    console.log(`${f} (${ms} ms)`);
  }
} else if (mode === 'angles') {
  // Enquadramentos de base para renders de IA: todas as divisões com materiais, sem legendas,
  // cabeçalho nem grão. Cada paragem dá
  // início, meio e fim da panorâmica; cada ligação dá um plano a cada --step unidades do percurso.
  // Ficam em ordem de percurso, com o tempo no vídeo (mesma gravação: --hold-start 45, 4 230 frames).
  // --only 3,7,52: só esses números (comparação com as renders do Vizmaker).
  await page.addStyleTag({ content: '.caption,.brand,.grain,.hint{display:none!important}' });
  await page.evaluate(() => { window.__cp.revealAll = true; });
  const step = Number(opt('--step', '1'));
  const J = await page.evaluate(() => window.__cp.journey);
  const NAMES = { hall: 'hall', quarto: 'quarto-criancas', wcQuarto: 'wc-criancas', suiteTV: 'suite-tv',
    suite: 'suite-cama', wcSuite: 'wc-suite', topo: 'topo-escada', salaCozinha: 'sala-cozinha', cozinha: 'cozinha',
    wcSocial: 'wc-social', escritorio: 'escritorio', terracoL: 'terraco-banco-l', grelhador: 'terraco-grelhador',
    final: 'terraco-piscina' };
  const list = [];
  let prev = 'hall';
  for (const s of J.segs) {
    const at = (f) => (s.u0 + (s.u1 - s.u0) * f) / J.total;
    if (s.kind === 'intro') {
      // só a parte dentro de casa: a entrada pela porta e a chegada ao hall
      for (const f of [0.78, 0.86, 0.93, 1]) list.push({ p: at(f), kind: 'ligacao', name: 'entrada-hall' });
    } else if (s.kind === 'hold') {
      for (const [f, k] of [[0.02, 'a'], [0.5, 'b'], [0.98, 'c']]) list.push({ p: at(f), kind: 'paragem', name: `${NAMES[s.at]}-${k}` });
      prev = s.at;
    } else if (s.kind === 'leg' || s.kind === 'stairs') {
      const to = s.kind === 'stairs' ? 'escada' : NAMES[s.to];
      const n = Math.max(2, Math.round((s.u1 - s.u0) / step));
      for (let i = 1; i < n; i++) list.push({ p: at(i / n), kind: 'ligacao', name: `${NAMES[prev] ?? prev}--${to}` });
    } else {
      // interlúdio aéreo (piso 1 a assentar): poucos planos, é maqueta e não interior
      for (const f of [0.5, 1]) list.push({ p: at(f), kind: 'aereo', name: `aereo-${s.kind}` });
      if (s.kind === 'descend') prev = 'topo';
    }
  }
  const index = [];
  const only = opt('--only', '') ? new Set(opt('--only').split(',').map(Number)) : null;
  for (const [i, it] of list.entries()) {
    if (only && !only.has(i + 1)) continue;
    const t = (45 + it.p * 4229) / 30;
    const tc = `${Math.floor(t / 60)}m${(t % 60).toFixed(1).padStart(4, '0')}s`;
    const file = `${String(i + 1).padStart(3, '0')}_${it.kind}_${it.name}_${tc}.jpg`;
    await page.evaluate((v) => window.__cp.render(v), it.p);
    await page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))));
    await page.screenshot({ path: path.join(outDir, file), type: 'jpeg', quality: 95 });
    index.push({ n: i + 1, file, kind: it.kind, name: it.name, p: +it.p.toFixed(5), video_s: +t.toFixed(2) });
    console.log(file);
  }
  fs.writeFileSync(path.join(outDir, 'index.json'), JSON.stringify({ size: [W, H], video: 'revisao-4', items: index }, null, 1));
} else if (mode === 'overlay') {
  // Legendas, cabeçalho e grão da página sobre fundo transparente (PNG), frame a frame, para
  // compor por cima dos frames Cycles. Mesma numeração da gravação: --frames N, --from/--to índices.
  const n = Number(opt('--frames', '4230'));
  const i0 = Number(opt('--from', '0')), i1 = Number(opt('--to', String(n)));
  await page.addStyleTag({ content: 'html,body{background:transparent!important}#gl,#sheet,.hint,.loader{visibility:hidden!important}' });
  await page.evaluate(() => { window.__cp.uiOnly = true; });
  for (let i = i0; i < Math.min(i1, n); i++) {
    const f = path.join(outDir, `${String(i).padStart(5, '0')}.png`);
    if (fs.existsSync(f)) continue;
    await page.evaluate((v) => window.__cp.render(v), i / (n - 1));
    await page.screenshot({ path: f, omitBackground: true });
    if (i % 200 === 0) console.log(`overlay ${i}`);
  }
} else if (mode === 'video') {
  // --frames N: frames de movimento; --hold-start/--hold-end: frames parados no início/fim
  // --indices início:fim,início:fim: captura apenas os intervalos indicados (fim exclusivo).
  const n = Number(opt('--frames', '360'));
  const from = Number(opt('--from', '0'));
  const to = Number(opt('--to', '1'));
  const h0 = Number(opt('--hold-start', '0'));
  const h1 = Number(opt('--hold-end', '0'));
  const framesDir = path.join(outDir, 'frames');
  fs.mkdirSync(framesDir, { recursive: true });
  const name = (i) => path.join(framesDir, `${String(i).padStart(5, '0')}.${format}`);
  const ranges = opt('--indices', `0:${n}`).split(',').map(range => range.split(':').map(Number));
  for (const [start, end] of ranges) {
    if (!Number.isInteger(start) || !Number.isInteger(end) || start < 0 || end > n || start >= end) {
      throw new Error(`Intervalo de captura inválido: ${start}:${end}`);
    }
    for (let i = start; i < end; i++) {
      const p = from + (to - from) * (i / (n - 1));
      const f = name(h0 + i);
      if (fs.existsSync(f)) continue;
      const ms = await shot(p, f);
      if (i % 20 === 0) console.log(`frame ${i}/${n} p=${p.toFixed(3)} (${ms} ms)`);
    }
  }
  for (let i = 0; i < h0; i++) fs.copyFileSync(name(h0), name(i));
  for (let i = 0; i < h1; i++) fs.copyFileSync(name(h0 + n - 1), name(h0 + n + i));
  console.log(`${fs.readdirSync(framesDir).length} frames em ${framesDir}`);
}
await browser.close();
