// Casa Palma — Duplex. Checkpoint 1: a folha, as paredes a subir e a entrada no hall.
//
// A planta não é uma imagem: é o master v34 exportado do Blender, cortado a 1,20 m e visto
// de muito alto com uma lente muito longa. Direção A: os dois pisos começam lado a lado
// na folha, como no DXF; o piso 1 só sobe para cima do piso 0 num checkpoint seguinte.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
import { HDRLoader } from 'three/addons/loaders/HDRLoader.js';
import { RectAreaLightUniformsLib } from 'three/addons/lights/RectAreaLightUniformsLib.js';
import Lenis from 'lenis';
import { makeFloorUniforms, buildRoomMask, inkify, inkLines, PAPER } from './ink.js';
import { SheetOverlay } from './overlay.js';

const CAPTURE = new URLSearchParams(location.search).has('capture');
if (CAPTURE) document.body.classList.add('capture');

const DEG = Math.PI / 180;
const clamp01 = (x) => Math.min(1, Math.max(0, x));
const lerp = (a, b, t) => a + (b - a) * t;
const loglerp = (a, b, t) => Math.exp(lerp(Math.log(a), Math.log(b), t));
const smooth = (a, b, x) => { const t = clamp01((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const easeInOut = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
const seg = (p, a, b) => clamp01((p - a) / (b - a));
// Blender (x, y, z) -> three.js (x, z, -y)
const b2t = (x, y, z = 0) => new THREE.Vector3(x, z, -y);

// ---------------------------------------------------------------- renderer e cena
const canvas = document.getElementById('gl');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(CAPTURE ? 1 : Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.localClippingEnabled = true;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.AgXToneMapping;
renderer.toneMappingExposure = 1.35;
RectAreaLightUniformsLib.init();

const scene = new THREE.Scene();
scene.background = PAPER.clone();
scene.fog = new THREE.Fog(PAPER.clone(), 1e5, 2e5);
const camera = new THREE.PerspectiveCamera(1.6, window.innerWidth / window.innerHeight, 0.05, 4000);

// papel infinito: a folha é o chão onde o edifício assenta
const paperMat = new THREE.MeshBasicMaterial({ color: PAPER, toneMapped: false });
const paper = new THREE.Mesh(new THREE.PlaneGeometry(600, 600), paperMat);
paper.rotation.x = -Math.PI / 2;
paper.position.y = -0.004;
scene.add(paper);

const U0 = makeFloorUniforms(1.2); // piso 0
const U1 = makeFloorUniforms(1.2); // piso 1 (ao lado, na folha)

// ---------------------------------------------------------------- materiais CC0
const texLoader = new THREE.TextureLoader();
const maxAniso = renderer.capabilities.getMaxAnisotropy();
function loadSet(slug) {
  const ld = (f, srgb) => {
    const t = texLoader.load(`assets/tex/${slug}/${f}.jpg`);
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.anisotropy = maxAniso;
    t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
    return t;
  };
  return { map: ld('diff', true), rough: ld('rough', false) };
}
const SETS = {
  floorOak: loadSet('laminate_floor_02'),
  oak: loadSet('oak_veneer_01'),
  plaster: loadSet('painted_plaster_wall'),
  concrete: loadSet('brushed_concrete'),
};

const srgb = (hex) => new THREE.Color(hex);

// Tecidos e fibras: no master partilham a mesma textura de chenille cinzenta e recebem o tom
// num nó de mistura, por isso a cor vem daqui, tirada das renders v35 (model/visual-v35).
const FABRIC_COLORS = {
  V17_ivory_cotton: '#eee8de', V27_cotton_cream: '#e8e0d2', V21_outdoor_cream_chenille: '#ddd5c6',
  V26_sand_chenille: '#cdbfa8', V26_sage_chenille: '#a8ab95', V17_Poliigon_chenille_taupe: '#8d8276',
  Poliigon_BoucleFabricBubbly_7827_4K: '#e6dfd3', V08_V05_C_Linho_areia: '#d9cdb9',
  V30_muted_caramel_textile: '#b48b65', V08_C_taupe_textile: '#8d8276', V08_sheer_linen: '#f1ece2',
  V18_natural_rattan: '#b8925f', V27_woven_fibre: '#a98d6a', V18_dark_thread: '#4a4038',
  V18_warm_paper: '#efe6d6', V08_woven_lampshade: '#e4d8c3',
};
// Materiais orgânicos: a malha decimada dá milhares de arestas; só se desenham as vivas.
const ORGANIC =/chenille|boucle|linen|linho|cotton|textile|fabric|wool|rug|tapete|rattan|woven|thread|paper|lampshade|pear|ceramic|glaze/i;

// Regras por nome de material do Blender. A cor de base vem do próprio modelo; as texturas
// Poliigon (não CC0) são substituídas por scans CC0 do Poly Haven, em projeção triplanar.
function materialRecipe(name, info) {
  const n = name.toLowerCase();
  if (FABRIC_COLORS[name]) return { color: srgb(FABRIC_COLORS[name]), roughness: 0.95, sheen: true };
  const fromModel = () => {
    const c = info?.image_mean ? new THREE.Color().setRGB(...info.image_mean, THREE.SRGBColorSpace)
      : info ? new THREE.Color().setRGB(...info.base_color, THREE.LinearSRGBColorSpace) : srgb('#d8d2c8');
    return c;
  };
  if (/vidro|glass|guard|guarda/.test(n)) return { color: srgb('#eef2f1'), roughness: 0.03, metalness: 0, opacity: 0.07 };
  if (/mirror|espelho/.test(n)) return { color: srgb('#cfd4d6'), roughness: 0.02, metalness: 1 };
  if (/estuque|gesso|plaster|ceiling_white|ivory_wall/.test(n)) return { color: srgb('#f4f1ec'), roughness: 0.92, tri: { set: 'plaster', scale: 2.4, tint: srgb('#ffffff'), roughMul: 1.0, strength: 0.18 } };
  if (/pilot_oak|web_wood|riga|floor|soalho|pavimento/.test(n)) return { color: srgb('#ffffff'), roughness: 0.55, tri: { set: 'floorOak', scale: 2.4, tint: srgb('#f3e3cf'), roughMul: 0.9 } };
  if (/oak|veneer|carvalho|walnut|wood/.test(n)) return { color: srgb('#ffffff'), roughness: 0.5, tri: { set: 'oak', scale: 1.6, tint: srgb('#f1dcc2'), roughMul: 0.8 } };
  if (/porcelanico|limestone|sintered|neolith|stone|pedra|sill/.test(n)) return { color: fromModel(), roughness: 0.6, tri: { set: 'concrete', scale: 1.8, tint: srgb('#ffffff'), roughMul: 1.0 } };
  if (/lacado|mdf|ivory|lacquer/.test(n)) return { color: fromModel(), roughness: 0.38 };
  if (/black|antracite|negro|satin/.test(n)) return { color: srgb('#1b1b1c'), roughness: 0.42, metalness: 0.4 };
  if (/chrome|steel|aluminio|aluminum/.test(n)) return { color: srgb('#c9ccce'), roughness: 0.25, metalness: 1 };
  if (/brass|bronze|latao/.test(n)) return { color: srgb('#b08d57'), roughness: 0.35, metalness: 1 };
  if (/led|light|emiss/.test(n)) return { color: srgb('#fff3dd'), roughness: 1, emissive: srgb('#ffe9c4'), emissiveIntensity: 2.2 };
  if (/chenille|boucle|linen|linho|cotton|textile|fabric|wool|rug|tapete/.test(n)) return { color: fromModel(), roughness: 0.95 };
  return { color: fromModel(), roughness: info?.roughness ?? 0.6, metalness: info?.metallic ?? 0 };
}

const matCache = new Map();
function buildMaterial(srcMat, U, kind, floorKey, infoByName) {
  const key = `${floorKey}|${kind}|${srcMat.name}`;
  if (matCache.has(key)) return matCache.get(key);
  const info = infoByName[srcMat.name];
  // o teto do piso 0 é a face de baixo da laje do piso 1, que traz o material do soalho
  const r = kind === 'ceiling'
    ? { color: srgb('#f6f3ee'), roughness: 0.95, tri: { set: 'plaster', scale: 2.6, tint: srgb('#ffffff'), roughMul: 1.0, strength: 0.12 } }
    : materialRecipe(srcMat.name, info);
  const params = {
    color: r.color, roughness: r.roughness, metalness: r.metalness ?? 0,
    emissive: r.emissive ?? new THREE.Color(0), emissiveIntensity: r.emissiveIntensity ?? 0,
    transparent: r.opacity !== undefined, opacity: r.opacity ?? 1, depthWrite: r.opacity === undefined,
  };
  // tecidos: brilho de veludo rasante (sheen), como o Principled BSDF do Blender
  const m = r.sheen
    ? new THREE.MeshPhysicalMaterial({ ...params, sheen: 0.7, sheenRoughness: 0.75, sheenColor: r.color.clone().lerp(new THREE.Color(1, 1, 1), 0.35) })
    : new THREE.MeshStandardMaterial(params);
  m.name = srcMat.name;
  const tri = r.tri ? { map: SETS[r.tri.set].map, rough: SETS[r.tri.set].rough, scale: r.tri.scale, tint: r.tri.tint, roughMul: r.tri.roughMul, strength: r.tri.strength ?? 1 } : null;
  inkify(m, U, { kind, tri, fill: kind === 'furn' && ORGANIC.test(srcMat.name) ? '#e0d8cb' : null });
  matCache.set(key, m);
  return m;
}

// ---------------------------------------------------------------- carregamento
const loaderEl = document.getElementById('loader');
const loaderBar = document.getElementById('loader-bar');
const loaderText = document.getElementById('loader-text');
const progress = { model: 0 };
const setProgress = (v, text) => { loaderBar.style.width = `${Math.round(v * 100)}%`; if (text) loaderText.textContent = text; };

const draco = new DRACOLoader().setDecoderPath('vendor/three/addons/libs/draco/gltf/');
const gltfLoader = new GLTFLoader().setDRACOLoader(draco);
const json = (u) => fetch(u).then((r) => r.json());

function kindOf(obj) {
  for (let o = obj; o; o = o.parent) if (o.userData && o.userData.cp_kind) return o.userData.cp_kind;
  return 'furn';
}

async function loadFloor(url, U, floorKey, infoByName, onProgress) {
  const gltf = await gltfLoader.loadAsync(url, (e) => e.total && onProgress(e.loaded / e.total));
  const group = gltf.scene;
  const lineMat = inkLines(U, floorKey === 'P0' ? 0.9 : 0.75);
  const meshes = [];
  group.traverse((o) => { if (o.isMesh) meshes.push(o); });
  for (const mesh of meshes) {
    const kind = kindOf(mesh);
    const srcName = mesh.material.name;
    mesh.material = buildMaterial(mesh.material, U, kind, floorKey, infoByName);
    mesh.frustumCulled = true;
    if (kind === 'ceiling') continue;
    const organic = ORGANIC.test(srcName);
    const edges = new THREE.EdgesGeometry(mesh.geometry, kind === 'arch' ? 20 : organic ? 78 : 33);
    const tris = mesh.geometry.index ? mesh.geometry.index.count / 3 : mesh.geometry.attributes.position.count / 3;
    // tecido com demasiadas arestas vivas vira mancha negra na planta: fica só o papel
    if (organic && edges.attributes.position.count / 2 > tris * 0.35) { edges.dispose(); continue; }
    const lines = new THREE.LineSegments(edges, lineMat);
    lines.renderOrder = 2;
    mesh.add(lines);
  }
  return { group, meshes };
}

// ---------------------------------------------------------------- luzes do modelo (só piso 0 neste checkpoint)
function addModelLights(lights) {
  const grp = new THREE.Group();
  for (const L of lights) {
    if (L.pos[2] > 2.6) continue; // piso 1 e terraço: noutro checkpoint
    const color = new THREE.Color().setRGB(...L.color, THREE.LinearSRGBColorSpace);
    if (L.type === 'AREA') {
      const w = L.size, h = L.shape === 'RECTANGLE' || L.shape === 'ELLIPSE' ? L.size_y : L.size;
      const light = new THREE.RectAreaLight(color, L.energy * 0.55 / Math.max(0.05, w * h), w, h);
      const p = b2t(...L.pos);
      light.position.copy(p);
      light.lookAt(p.clone().add(b2t(...L.dir)));
      grp.add(light);
    } else if (L.type === 'POINT') {
      const light = new THREE.PointLight(color, L.energy * 0.25, 4, 2);
      light.position.copy(b2t(...L.pos));
      grp.add(light);
    }
  }
  return grp;
}

// ---------------------------------------------------------------- percurso
const P1_SHEET = new THREE.Vector3(); // definido a partir do plan.json
const tmp = { pos: new THREE.Vector3(), target: new THREE.Vector3(), up: new THREE.Vector3() };

function sheetFraming(plan, aspect) {
  const [x0, y0, x1, y1] = plan.sheet.bounds;
  const vh = Math.max((y1 - y0) * 1.07, ((x1 - x0) * 1.07) / aspect);
  return { cx: (x0 + x1) / 2, cy: (y0 + y1) / 2, vh };
}
function p0Framing(aspect) {
  // piso 0 (9,77 × 5,91 m) com folga para as cotas
  return { cx: 6.25, cy: 0.55, vh: Math.max(9.4, 13.6 / aspect) };
}

const DOOR = { x: 9.21, y: -2.27 };
const TOP_FOV = 1.6;

/** Estado da cena em função do progresso de scroll p (0..1). Puro e determinístico. */
function stateAt(p, plan, aspect) {
  const S = sheetFraming(plan, aspect);
  const F0 = p0Framing(aspect);
  const out = { fov: TOP_FOV, cut0: 1.2, cut1: 1.2, overlay: 1, hall: 0, caption: 0, fogNear: 1e5, fogFar: 2e5, hint: 1 - seg(p, 0, 0.04) };

  // 1) folha -> aproximação ao piso 0, enquanto as paredes sobem
  const a = easeInOut(seg(p, 0.08, 0.34));
  let cx = lerp(S.cx, F0.cx, a), cy = lerp(S.cy, F0.cy, a);
  let vh = loglerp(S.vh, F0.vh, a);
  out.cut0 = lerp(1.2, 2.4, easeInOut(seg(p, 0.12, 0.34)));
  out.overlay = 1 - smooth(0.36, 0.47, p);

  // 2) descida em dolly-zoom até à porta de entrada
  const s = seg(p, 0.34, 0.72);
  const sTarget = smooth(0.0, 0.8, s);
  const sFrame = smooth(0.0, 0.78, s);
  const sFov = smooth(0.05, 0.86, s);
  const sPitch = smooth(0.42, 1.0, s);
  const T = new THREE.Vector3(lerp(cx, DOOR.x, sTarget), lerp(cy, DOOR.y, sTarget), lerp(0, 1.4, sTarget));
  vh = loglerp(vh, 3.2, sFrame);
  out.fov = loglerp(TOP_FOV, 58, sFov);
  const pitch = lerp(-89.9, -4, sPitch) * DEG;
  const dist = vh / (2 * Math.tan((out.fov * DEG) / 2));
  // direção de vista em coordenadas Blender: norte = +y
  let dir = new THREE.Vector3(0, Math.cos(pitch), Math.sin(pitch));
  let pos = T.clone().sub(dir.clone().multiplyScalar(dist));

  // 3) atravessar a porta (0,90 m) e 4) parar no hall, a olhar a escada
  const w = easeInOut(seg(p, 0.72, 0.84));
  const h = easeInOut(seg(p, 0.82, 1.0));
  if (p > 0.72) {
    const start = pos.clone();
    const doorIn = new THREE.Vector3(DOOR.x, -1.98, 1.55);
    pos = start.lerp(doorIn, w);
    const hallStop = new THREE.Vector3(9.12, -1.72, 1.55);
    pos.lerp(hallStop, h);
    const look0 = new THREE.Vector3(0, 0.9976, -0.07).normalize();
    const look1 = new THREE.Vector3(0.43, 0.9, -0.09).normalize();
    dir = look0.lerp(look1, h).normalize();
  }
  out.pos = pos;
  out.dir = dir;
  // up: de "norte para cima no ecrã" (vista de topo) para vertical
  out.up = new THREE.Vector3(0, 1, 0).lerp(new THREE.Vector3(0, 0, 1), smooth(0.2, 0.9, sPitch)).normalize();

  // o corte desaparece quando a câmara desce abaixo do topo das paredes, já fora do edifício
  if (pos.z < 2.33 && s > 0.5) out.cut0 = 1e4;

  // nevoeiro de papel só ao nível dos olhos
  const eye = smooth(0.55, 0.95, s);
  out.fogNear = lerp(1e5, 7, eye);
  out.fogFar = lerp(2e5, 48, eye);

  // varrimento de materiais no hall, a partir da soleira
  out.hall = smooth(0.80, 0.97, p);
  out.caption = smooth(0.9, 0.97, p);
  return out;
}

function applyState(st) {
  // Blender -> three
  camera.fov = st.fov;
  camera.position.set(st.pos.x, st.pos.z, -st.pos.y);
  camera.up.set(st.up.x, st.up.z, -st.up.y);
  const tgt = st.pos.clone().add(st.dir);
  camera.lookAt(tgt.x, tgt.z, -tgt.y);
  // plano próximo dinâmico: a vista de topo está a centenas de metros
  const hgt = Math.max(0, st.pos.z);
  camera.near = Math.max(0.05, (hgt - 14) * 0.9);
  camera.far = hgt + 400;
  camera.updateProjectionMatrix();
  U0.cutPlane.constant = st.cut0;
  U1.cutPlane.constant = st.cut1;
  U0.uReveal.value[1] = st.hall;
  scene.fog.near = st.fogNear;
  scene.fog.far = st.fogFar;
}

// ---------------------------------------------------------------- arranque
let plan, overlay, ready = false;
const ui = { hint: document.getElementById('hint'), caption: document.getElementById('caption'), grain: document.querySelector('.grain'), brand: document.querySelector('.brand') };
ui.caption.innerHTML = 'Hall<small>Entrada · piso 0</small>';

const TITLE_BLOCK = {
  rows: [
    { k: 'PROJETO', v: 'CASA PALMA — DUPLEX', big: true },
    { k: 'FRAÇÃO', v: 'L · T2 em dois pisos · Lisboa' },
    { k: 'DESENHO', v: 'Plantas do piso 0 e do piso 1' },
    { k: 'CORTE', v: 'Plano horizontal a 1,20 m do pavimento' },
    { k: 'ESCALA · FOLHA', v: '1:50 · A2 · 01' },
    { k: 'DATA', v: 'Novembro 2026 · estudo, não para execução' },
  ],
};

async function boot() {
  const [planJ, mats, lights] = await Promise.all([
    json('assets/plan.json'), json('assets/model/materials.json'), json('assets/model/lights.json'),
  ]);
  plan = planJ;
  const off = plan.p1_sheet_offset; // [dx, dy, dz] Blender

  buildRoomMask(plan.rooms, U0);
  buildRoomMask([], U1);

  const pr = [0, 0];
  const upd = () => setProgress(0.08 + 0.8 * (pr[0] * 0.6 + pr[1] * 0.4), 'A desenhar a folha…');
  const [f0, f1] = await Promise.all([
    loadFloor('assets/model/p0.glb', U0, 'P0', mats, (v) => { pr[0] = v; upd(); }),
    loadFloor('assets/model/p1.glb', U1, 'P1', mats, (v) => { pr[1] = v; upd(); }),
  ]);
  scene.add(f0.group);
  P1_SHEET.copy(b2t(off[0], off[1], off[2]));
  f1.group.position.copy(P1_SHEET);
  scene.add(f1.group);
  scene.add(addModelLights(lights));
  scene.add(new THREE.HemisphereLight(0xfff0dc, 0xcdb89c, 0.45));

  setProgress(0.9, 'A preparar a luz…');
  const hdr = await new HDRLoader().loadAsync('assets/hdri/brown_photostudio_02_1k.hdr');
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromEquirectangular(hdr).texture;
  scene.environmentIntensity = 0.7;
  hdr.dispose();

  overlay = new SheetOverlay(document.getElementById('sheet'), plan, TITLE_BLOCK);
  await renderer.compileAsync(scene, camera);
  setProgress(1, '');
  ready = true;
  loaderEl.classList.add('is-done');
  window.__cp.resolveReady();
}

// ---------------------------------------------------------------- frame
const state = { p: 0 };
function frame() {
  if (!ready) return;
  const w = window.innerWidth, h = window.innerHeight;
  const aspect = w / h;
  camera.aspect = aspect;
  const st = stateAt(state.p, plan, aspect);
  applyState(st);
  renderer.render(scene, camera);
  const pxPerMeter = h / Math.max(1e-3, 2 * Math.tan((st.fov * DEG) / 2) * Math.max(0.5, camera.position.y));
  overlay.update(camera, w, h, st.overlay, pxPerMeter, { P1: { x: 0, y: 0, z: 0 } });
  ui.hint.style.opacity = st.hint.toFixed(3);
  ui.caption.style.opacity = st.caption.toFixed(3);
  // na folha, quem identifica o projeto é o carimbo; o cabeçalho só aparece dentro da casa
  ui.brand.style.opacity = (1 - st.overlay).toFixed(3);
  ui.grain.style.opacity = (0.32 - 0.22 * (1 - st.overlay)).toFixed(3);
}

window.addEventListener('resize', () => {
  renderer.setSize(window.innerWidth, window.innerHeight);
  frame();
});

// hooks para gravação determinística (tools/record.mjs)
let resolveReady;
window.__cp = {
  ready: new Promise((r) => { resolveReady = r; }),
  resolveReady: () => resolveReady(),
  render(p) { state.p = p; frame(); return true; },
  get scene() { return scene; },
  info() { return { renderer: renderer.getContext().getParameter(renderer.getContext().VERSION), calls: renderer.info.render.calls, tris: renderer.info.render.triangles }; },
};

if (!CAPTURE) {
  const lenis = new Lenis({ lerp: 0.075, wheelMultiplier: 0.9 });
  gsap.registerPlugin(ScrollTrigger);
  lenis.on('scroll', ScrollTrigger.update);
  gsap.ticker.add((t) => { lenis.raf(t * 1000); frame(); });
  gsap.ticker.lagSmoothing(0);
  ScrollTrigger.create({
    trigger: '#scroll', start: 'top top', end: 'bottom bottom', scrub: true,
    onUpdate: (self) => { state.p = self.progress; },
  });
}

boot().catch((e) => { console.error(e); loaderText.textContent = `Erro: ${e.message}`; });
