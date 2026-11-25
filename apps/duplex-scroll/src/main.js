// Casa Palma — Duplex. Landing page de scroll: da folha do arquiteto à casa, divisão a divisão.
//
// A planta não é uma imagem: é o master v34 exportado do Blender, cortado a 1,20 m e visto
// de muito alto com uma lente muito longa. Direção A: os dois pisos começam lado a lado na
// folha, como no DXF; ao subir a escada, o piso 1 levanta-se da folha e assenta sobre o piso 0.
// O percurso está em src/journey.js; a tinta e o varrimento de materiais em src/ink.js.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
import { HDRLoader } from 'three/addons/loaders/HDRLoader.js';
import { RectAreaLightUniformsLib } from 'three/addons/lights/RectAreaLightUniformsLib.js';
import Lenis from 'lenis';
import { makeFloorUniforms, buildRoomMask, inkify, inkLines, PAPER } from './ink.js';
import { SheetOverlay } from './overlay.js';
import { buildJourney, stateAt } from './journey.js';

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
  if (/water|agua/.test(n)) return { color: srgb('#3e7b82'), roughness: 0.03, metalness: 0.05, envI: 1.8 };
  if (/vidro|glass|guard|guarda|clear_panel/.test(n)) return { color: srgb('#eef2f1'), roughness: 0.03, metalness: 0, opacity: 0.07 };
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
    : kind === 'veg'
      // folhagem do master: geometria real, cor de base do próprio material (linear)
      ? { color: info ? new THREE.Color().setRGB(...info.base_color, THREE.LinearSRGBColorSpace).multiplyScalar(1.25) : srgb('#6f7a50'), roughness: 0.62 }
      : materialRecipe(srcMat.name, info);
  const params = {
    color: r.color, roughness: r.roughness, metalness: r.metalness ?? 0,
    emissive: r.emissive ?? new THREE.Color(0), emissiveIntensity: r.emissiveIntensity ?? 0,
    transparent: r.opacity !== undefined, opacity: r.opacity ?? 1, depthWrite: r.opacity === undefined,
    envMapIntensity: r.envI ?? 1,
  };
  // tecidos: brilho de veludo rasante (sheen), como o Principled BSDF do Blender
  const m = r.sheen
    ? new THREE.MeshPhysicalMaterial({ ...params, sheen: 0.7, sheenRoughness: 0.75, sheenColor: r.color.clone().lerp(new THREE.Color(1, 1, 1), 0.35) })
    : new THREE.MeshStandardMaterial(params);
  m.name = srcMat.name;
  const tri = r.tri ? { map: SETS[r.tri.set].map, rough: SETS[r.tri.set].rough, scale: r.tri.scale, tint: r.tri.tint, roughMul: r.tri.roughMul, strength: r.tri.strength ?? 1 } : null;
  const soft = kind === 'veg' || (kind === 'furn' && ORGANIC.test(srcMat.name));
  inkify(m, U, { kind, tri, fill: soft ? '#e0d8cb' : null });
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
  const ceilings = [];
  group.traverse((o) => { if (o.isMesh) meshes.push(o); });
  for (const mesh of meshes) {
    const kind = kindOf(mesh);
    const srcName = mesh.material.name;
    mesh.material = buildMaterial(mesh.material, U, kind, floorKey, infoByName);
    mesh.frustumCulled = true;
    mesh.receiveShadow = true;
    mesh.castShadow = !mesh.material.transparent;
    if (kind === 'ceiling') { ceilings.push(mesh); continue; }
    if (kind === 'veg') continue; // folhagem: sem traço; na planta fica o preenchimento suave
    const organic = ORGANIC.test(srcName);
    const edges = new THREE.EdgesGeometry(mesh.geometry, kind === 'arch' ? 20 : organic ? 78 : 33);
    const tris = mesh.geometry.index ? mesh.geometry.index.count / 3 : mesh.geometry.attributes.position.count / 3;
    // tecido com demasiadas arestas vivas vira mancha negra na planta: fica só o papel
    if (organic && edges.attributes.position.count / 2 > tris * 0.35) { edges.dispose(); continue; }
    const lines = new THREE.LineSegments(edges, lineMat);
    lines.renderOrder = 2;
    mesh.add(lines);
  }
  return { group, meshes, ceilings };
}

// ---------------------------------------------------------------- luzes do modelo
// As luzes de área do Blender não passam em glTF: recriam-se aqui, nas posições do master.
function makeModelLights(lights, test) {
  const grp = new THREE.Group();
  for (const L of lights) {
    if (L.type === 'SUN' || !test(L)) continue;
    const color = new THREE.Color().setRGB(...L.color, THREE.LinearSRGBColorSpace);
    if (L.type === 'AREA') {
      const w = L.size, h = L.shape === 'RECTANGLE' || L.shape === 'ELLIPSE' ? L.size_y : L.size;
      const light = new THREE.RectAreaLight(color, (L.energy * 0.55) / Math.max(0.05, w * h), w, h);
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

// ---------------------------------------------------------------- sol, sombra no papel e céu
// Sol do master (de manhã, vindo de nordeste) nos quartos; pôr do sol de oés-sudoeste no piso 1.
const SUN_MORNING = new THREE.Vector3(0.333, 0.667, 0.667).normalize();   // Blender, para o sol
const SUN_SUNSET = new THREE.Vector3(-0.88, -0.42, 0.2).normalize();
const SUN_COL_A = new THREE.Color('#fff1dd'), SUN_COL_B = new THREE.Color('#ffb06c');
const SUN_TARGET = new THREE.Vector3(2.0, -2.0, 0.0);
const sun = new THREE.DirectionalLight(0xffffff, 2.0);
sun.castShadow = true;
sun.shadow.mapSize.set(4096, 4096);
Object.assign(sun.shadow.camera, { left: -17, right: 17, top: 17, bottom: -17, near: 1, far: 90 });
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.03;
sun.shadow.radius = 3;
scene.add(sun, sun.target);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;

// a casa projeta sombra na própria folha, só enquanto é vista de fora (interlúdio do piso 1)
const catcher = new THREE.Mesh(new THREE.PlaneGeometry(160, 160), new THREE.ShadowMaterial({ color: 0x3b3025, opacity: 0 }));
catcher.rotation.x = -Math.PI / 2;
catcher.position.y = -0.002;
catcher.receiveShadow = true;
scene.add(catcher);

// céu: triângulo de ecrã inteiro no plano mais distante; papel liso até ao piso 1
const skyMat = new THREE.ShaderMaterial({
  depthWrite: false, depthTest: false, toneMapped: false, fog: false,
  uniforms: {
    uInvProj: { value: new THREE.Matrix4() }, uCamWorld: { value: new THREE.Matrix4() },
    uSky: { value: 0 }, uSunDir: { value: new THREE.Vector3(0, 1, 0) },
    uPaper: { value: new THREE.Vector3(0xf1 / 255, 0xec / 255, 0xe2 / 255) },
  },
  vertexShader: /* glsl */ `varying vec2 vNdc; void main() { vNdc = position.xy; gl_Position = vec4(position.xy, 1.0, 1.0); }`,
  fragmentShader: /* glsl */ `
    uniform mat4 uInvProj; uniform mat4 uCamWorld; uniform float uSky; uniform vec3 uSunDir; uniform vec3 uPaper;
    varying vec2 vNdc;
    void main() {
      vec4 v = uInvProj * vec4(vNdc, 1.0, 1.0); v /= v.w;
      vec3 d = normalize((uCamWorld * vec4(v.xyz, 0.0)).xyz);
      vec3 zen = vec3(0.55, 0.63, 0.73), hor = vec3(0.98, 0.79, 0.60), low = vec3(0.94, 0.87, 0.79);
      vec3 col = mix(hor, zen, smoothstep(0.0, 0.6, d.y));
      col = mix(low, col, smoothstep(-0.12, 0.02, d.y));
      float s = max(dot(d, uSunDir), 0.0);
      col += vec3(1.0, 0.78, 0.52) * (pow(s, 1400.0) * 0.9 + pow(s, 80.0) * 0.22 + pow(s, 6.0) * 0.12);
      gl_FragColor = vec4(mix(uPaper, min(col, 1.0), uSky), 1.0);
    }`,
});
const skyQuad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), skyMat);
skyQuad.frustumCulled = false;
skyQuad.renderOrder = -1000;
scene.add(skyQuad);
scene.background = null;
const HORIZON = new THREE.Color().setRGB(0.98, 0.79, 0.60, THREE.SRGBColorSpace);

// ---------------------------------------------------------------- estado → cena
const floors = { P0: null, P1: null };
let journey;
const tmpV = new THREE.Vector3();

function applyState(st) {
  // Blender -> three
  camera.fov = st.fov;
  camera.position.set(st.pos.x, st.pos.z, -st.pos.y);
  camera.up.set(st.up.x, st.up.z, -st.up.y);
  const tgt = st.pos.clone().add(st.dir);
  camera.lookAt(tgt.x, tgt.z, -tgt.y);
  // plano próximo dinâmico: a vista de topo está a centenas de metros
  const hgt = Math.max(0, st.pos.z);
  camera.near = hgt > 7 ? Math.max(0.05, (hgt - 7) * 0.5) : 0.05;
  camera.far = hgt + 400;
  camera.updateProjectionMatrix();
  camera.updateMatrixWorld();

  U0.cutPlane.constant = st.cut0;
  U1.cutPlane.constant = st.cut1;
  for (let i = 1; i < 8; i++) { U0.uReveal.value[i] = st.reveal.P0[i]; U1.uReveal.value[i] = st.reveal.P1[i]; }
  floors.P1.group.position.copy(b2t(st.p1Offset.x, st.p1Offset.y, st.p1Offset.z));
  for (const m of floors.P0.ceilings) m.visible = st.ceiling0;

  // sol
  const toSun = SUN_MORNING.clone().lerp(SUN_SUNSET, st.sunset).normalize();
  sun.target.position.copy(b2t(SUN_TARGET.x, SUN_TARGET.y, SUN_TARGET.z));
  sun.position.copy(sun.target.position).add(b2t(toSun.x, toSun.y, toSun.z).multiplyScalar(40));
  sun.color.copy(SUN_COL_A).lerp(SUN_COL_B, st.sunset);
  sun.intensity = lerp(2.0, 2.7, st.sunset);
  catcher.material.opacity = st.shadowCatcher;

  // céu e nevoeiro
  skyMat.uniforms.uSky.value = st.sky;
  skyMat.uniforms.uInvProj.value.copy(camera.projectionMatrixInverse);
  skyMat.uniforms.uCamWorld.value.copy(camera.matrixWorld);
  skyMat.uniforms.uSunDir.value.copy(b2t(toSun.x, toSun.y, toSun.z)).normalize();
  scene.fog.color.copy(PAPER).lerp(HORIZON, st.sky);
  scene.fog.near = st.fogNear;
  scene.fog.far = st.fogFar;
}

// ---------------------------------------------------------------- arranque
let plan, overlay, ready = false;
const ui = {
  hint: document.getElementById('hint'), caption: document.getElementById('caption'),
  grain: document.querySelector('.grain'), brand: document.querySelector('.brand'),
};
let captionKey = '';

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
  journey = buildJourney();
  document.getElementById('scroll').style.height = `${Math.round(journey.total * 85)}vh`;

  buildRoomMask(plan.rooms, U0);
  buildRoomMask(plan.rooms_p1, U1);

  const pr = [0, 0];
  const upd = () => setProgress(0.08 + 0.8 * (pr[0] * 0.3 + pr[1] * 0.7), 'A desenhar a folha…');
  const [f0, f1] = await Promise.all([
    loadFloor('assets/model/p0.glb', U0, 'P0', mats, (v) => { pr[0] = v; upd(); }),
    loadFloor('assets/model/p1.glb', U1, 'P1', mats, (v) => { pr[1] = v; upd(); }),
  ]);
  floors.P0 = f0;
  floors.P1 = f1;
  scene.add(f0.group);
  f1.group.position.copy(b2t(...plan.p1_sheet_offset));
  scene.add(f1.group);
  scene.add(makeModelLights(lights, (L) => L.pos[2] < 2.6));
  f1.group.add(makeModelLights(lights, (L) => L.pos[2] >= 2.6)); // viajam com o piso 1
  scene.add(new THREE.HemisphereLight(0xfff0dc, 0xcdb89c, 0.45));

  setProgress(0.9, 'A preparar a luz…');
  const hdr = await new HDRLoader().loadAsync('assets/hdri/brown_photostudio_02_1k.hdr');
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromEquirectangular(hdr).texture;
  scene.environmentIntensity = 0.7;
  hdr.dispose();

  overlay = new SheetOverlay(document.getElementById('sheet'), plan, TITLE_BLOCK);
  applyState(stateAt(journey, 0, plan, window.innerWidth / window.innerHeight));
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
  const st = stateAt(journey, state.p, plan, aspect);
  applyState(st);
  renderer.render(scene, camera);

  const tanHalf = 2 * Math.tan((st.fov * DEG) / 2);
  const ppm0 = h / Math.max(1e-3, tanHalf * Math.max(0.5, camera.position.y));
  const p1Centre = floors.P1.group.position.clone().add(new THREE.Vector3(6.2, 2.8, -1.0));
  const ppm1 = h / Math.max(1e-3, tanHalf * camera.position.distanceTo(p1Centre));
  const sheetOff = plan.p1_sheet_offset;
  overlay.update(camera, w, h, {
    o0: st.overlay, o1: st.overlayP1, ppm0, ppm1,
    offsets: { P1: { x: st.p1Offset.x - sheetOff[0], y: st.p1Offset.y - sheetOff[1], z: st.p1Offset.z - sheetOff[2] } },
  });

  ui.hint.style.opacity = st.hint.toFixed(3);
  const key = st.caption ? st.caption.join('|') : '';
  if (key !== captionKey) {
    captionKey = key;
    ui.caption.innerHTML = st.caption ? `${st.caption[0]}<small>${st.caption[1]}</small>` : '';
  }
  ui.caption.style.opacity = st.captionOpacity.toFixed(3);
  // na folha, quem identifica o projeto é o carimbo; o cabeçalho só aparece dentro da casa
  ui.brand.style.opacity = (1 - Math.max(st.overlay, st.overlayP1)).toFixed(3);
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
  get journey() { return journey && { total: journey.total, segs: journey.segs.map((s) => ({ kind: s.kind, to: s.to, at: s.at, u0: s.u0, u1: s.u1 })) }; },
  info() { return { calls: renderer.info.render.calls, tris: renderer.info.render.triangles }; },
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
