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
import { makeFloorUniforms, buildRoomMask, inkify, inkLines, inkSegments, edgeLines, wallSection, setDoorMoves, PAPER, GRADE } from './ink.js';
import { SheetOverlay } from './overlay.js';
import { buildJourney, stateAt } from './journey.js';
import { makePhotoLayer } from './photo.js';

const QUERY = new URLSearchParams(location.search);
const CAPTURE = QUERY.has('capture');
// Perfil leve para ecrãs táteis (telemóvel, tablet) ou ?lite: GPU e memória muito menores. Menos
// luzes simultâneas, sombra a 2048, texturas até 1024 px, resolução mínima 0,5× e alvo de 60 fps.
const LITE = !CAPTURE && (QUERY.has('lite') || matchMedia('(pointer: coarse)').matches);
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
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, stencil: true, powerPreference: 'high-performance' });
// Resolução: na gravação, supersampling 2× contra o serrilhado e o cintilar de linhas finas. Ao
// vivo, a mais alta que a GPU aguenta a ~120 fps (calibrate): no máximo a nativa (até 2×, e nunca
// abaixo de 1,25× para as linhas finas), no mínimo 0,75×.
const PR_MAX = CAPTURE ? 2 : Math.min(2, Math.max(1.25, window.devicePixelRatio || 1));
const PR_MIN = LITE ? 0.5 : 0.75;
renderer.setPixelRatio(PR_MAX);
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.localClippingEnabled = true;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.CustomToneMapping; // AgX + grade (GRADE, em ink.js)
// A luz difusa do céu e o ressalto do pavimento iluminam paredes e tetos. As fontes de
// área junto aos vãos e luminárias dão direção e mantêm os brancos perto do neutro.
const LOOK = {
  exposure: 1.03, hemi: 0.26, env: 0.25, hemiP1: 0.46, envP1: 0.30,
  hemiOut: 0.17, envOut: 0.2, area: 0.2, point: 0.3, sun: 3.2, sunOut: 0.6, glowOut: 0.8, skyOut: 0.9, expOut: 0.84,
};
renderer.toneMappingExposure = LOOK.exposure;
RectAreaLightUniformsLib.init();

// Sem aceleração gráfica (desligada no browser ou GPU bloqueada), o WebGL corre no processador:
// cerca de 1 s por frame nesta casa. Avisa-se logo ao abrir e desenha-se na resolução mínima.
const GPU_NAME = (() => {
  const gl = renderer.getContext(), ext = gl.getExtension('WEBGL_debug_renderer_info');
  return ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER);
})();
const SOFTWARE = /swiftshader|basic render|llvmpipe|softpipe|software/i.test(GPU_NAME);
if (SOFTWARE && !CAPTURE) document.getElementById('gpu-off').hidden = false;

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
// Portas do master que o percurso atravessaria: a de entrada (aberta a 90°, de través no
// corredor) abre até encostar à parede sul do corredor; a de correr do WC das crianças
// recolhe 0,30 m na parede e deixa o vão livre com o puxador à vista. O master não muda.
setDoorMoves(U0, [
  { box: [8.69, -2.19, -0.01, 8.87, -1.28, 2.01], pivot: [8.76, -2.188], rot: Math.PI / 2 },
  { box: [7.99, 1.73, -0.01, 8.17, 2.76, 2.01], shift: [0, -0.30] },
]);

// ---------------------------------------------------------------- materiais CC0
const texLoader = new THREE.TextureLoader();
const maxAniso = renderer.capabilities.getMaxAnisotropy();
// luminância média (linear) de uma imagem, para o modo "só trama" não escurecer o material
function meanLuma(img) {
  const c = document.createElement('canvas');
  c.width = c.height = 16;
  const g = c.getContext('2d');
  g.drawImage(img, 0, 0, 16, 16);
  const d = g.getImageData(0, 0, 16, 16).data;
  let s = 0;
  const lin = (v) => Math.pow(v / 255, 2.2);
  for (let i = 0; i < d.length; i += 4) s += 0.2126 * lin(d[i]) + 0.7152 * lin(d[i + 1]) + 0.0722 * lin(d[i + 2]);
  return s / (d.length / 4);
}
// reduz a imagem antes de ir para a GPU (perfil leve: um quarto da memória nas texturas de 2048)
function shrink(tx, max) {
  const img = tx.image;
  if (Math.max(img.width, img.height) <= max) return;
  const k = max / Math.max(img.width, img.height), c = document.createElement('canvas');
  c.width = Math.round(img.width * k);
  c.height = Math.round(img.height * k);
  c.getContext('2d').drawImage(img, 0, 0, c.width, c.height);
  tx.image = c;
  tx.needsUpdate = true;
}
const texPending = [];
function loadSet(slug) {
  const mean = { value: 0.5 };
  const ld = (f, srgb, onLoad) => {
    const url = `assets/tex/${slug}/${f}.jpg`;
    let done, failed;
    texPending.push(new Promise((resolve, reject) => { done = resolve; failed = reject; }));
    const t = texLoader.load(url, (tx) => { if (LITE) shrink(tx, 1024); if (onLoad) onLoad(tx); done(); }, undefined, () => failed(new Error(url)));
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.anisotropy = LITE ? Math.min(4, maxAniso) : maxAniso;
    t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
    return t;
  };
  return {
    map: ld('diff', true, (tx) => { mean.value = meanLuma(tx.image); }),
    rough: ld('rough', false), nor: ld('nor', false), mean,
  };
}
const SETS = {
  floorOak: loadSet('laminate_floor_02'),
  oak: loadSet('oak_veneer_01'),
  plaster: loadSet('painted_plaster_wall'),
  concrete: loadSet('brushed_concrete'),
  knit: loadSet('knitted_fleece'),
  cotton: loadSet('cotton_jersey'),
  linen: loadSet('rough_linen'),
  wool: loadSet('poly_wool_herringbone'),
  waffle: loadSet('waffle_pique_cotton'),
  marble: loadSet('marble_01'),
  walnut: loadSet('natural_walnut_veneer'),
  boucle: loadSet('wool_boucle'),
  mineral: loadSet('granite_tile_03'),
  travertine: loadSet('travertine_009'),
};

const srgb = (hex) => new THREE.Color(hex);

// Cor de base: o albedo que o Cycles calcula para cada material do master
// (scripts/blender_albedo_duplex_scroll.py), com as misturas e correções de tom dos nós.
// As texturas CC0 entram só como detalhe: veio, trama e relevo, normalizados à média.
const albedoOf = (info) => (info?.albedo ? new THREE.Color().setRGB(...info.albedo, THREE.LinearSRGBColorSpace) : null);
// Tecidos e fibras (sem albedo: cor das renders v35)
const FABRIC_COLORS = {
  V17_ivory_cotton: '#ddd6c8', V27_cotton_cream: '#cfc8ba', V21_outdoor_cream_chenille: '#cfc8ba',
  V26_sand_chenille: '#897b66', V26_sage_chenille: '#5b5e43', V17_Poliigon_chenille_taupe: '#655745',
  Poliigon_BoucleFabricBubbly_7827_4K: '#b0a394', V08_V05_C_Linho_areia: '#c4bdac',
  V30_muted_caramel_textile: '#a4836a', V08_C_taupe_textile: '#948373', V08_sheer_linen: '#e9e4d8',
  V18_natural_rattan: '#ad8f60', V27_woven_fibre: '#a0825c', V18_dark_thread: '#342b20',
  V18_warm_paper: '#dbcdae', V08_woven_lampshade: '#dbd2bf',
};
// Materiais orgânicos: a malha decimada dá milhares de arestas; só se desenham as vivas.
const ORGANIC =/chenille|boucle|linen|linho|cotton|textile|fabric|wool|rug|tapete|rattan|woven|thread|paper|lampshade|pear|ceramic|glaze/i;

// Regras por nome de material do Blender. A cor de base vem do próprio modelo; as texturas
// Poliigon (não CC0) são substituídas por scans CC0 do Poly Haven, em projeção triplanar.
// Trama/relevo CC0 de cada tecido: [conjunto, escala em metros, força do relevo]
const FABRIC_WEAVE = {
  V17_ivory_cotton: ['cotton', 0.35, 0.6], V27_cotton_cream: ['cotton', 0.35, 0.6],
  V21_outdoor_cream_chenille: ['knit', 0.3, 0.9], V26_sand_chenille: ['knit', 0.3, 0.9],
  V26_sage_chenille: ['knit', 0.3, 0.9], V17_Poliigon_chenille_taupe: ['knit', 0.3, 0.9],
  Poliigon_BoucleFabricBubbly_7827_4K: ['boucle', 0.64, 1.0], V08_V05_C_Linho_areia: ['linen', 0.52, 0.8],
  V30_muted_caramel_textile: ['waffle', 0.3, 0.9], V08_C_taupe_textile: ['knit', 0.3, 0.9],
  V08_sheer_linen: ['linen', 0.5, 0.5], V18_natural_rattan: ['wool', 0.25, 1.0], V27_woven_fibre: ['wool', 0.3, 1.0],
  V18_dark_thread: ['wool', 0.3, 0.8], V08_woven_lampshade: ['linen', 0.25, 0.6],
};

function materialRecipe(name, info) {
  const n = name.toLowerCase(), dye = name.replace(/_piping$|_rug_weave$/, '');
  if (n.endsWith('_rug_weave')) return {
    color: (albedoOf(info) ?? srgb('#bdb09d')).multiplyScalar(0.9), roughness: 0.96, sheen: 0.22,
    tri: { set: 'wool', scale: 0.82, gray: true, strength: 0.86, norStrength: 0.85 },
  };
  if (FABRIC_COLORS[dye]) {
    const w = FABRIC_WEAVE[dye];
    return {
      color: (albedoOf(info) ?? srgb(FABRIC_COLORS[dye])).multiplyScalar(n.endsWith('_piping') ? 0.78 : 1),
      roughness: 0.9, sheen: w?.[0] === 'knit' || w?.[0] === 'boucle' ? 0.52 : 0.28,
      tri: w ? { set: w[0], scale: w[1] * 1.2, gray: true, strength: 0.81, norStrength: w[2] } : undefined,
    };
  }
  const fromModel = () => albedoOf(info)
    ?? (info?.image_mean ? new THREE.Color().setRGB(...info.image_mean, THREE.SRGBColorSpace)
      : info ? new THREE.Color().setRGB(...info.base_color, THREE.LinearSRGBColorSpace) : srgb('#d8d2c8'));
  // metais: o albedo difuso é ~0; a cor do reflexo é a base do material
  const metalColor = () => (info ? new THREE.Color().setRGB(...info.base_color, THREE.LinearSRGBColorSpace) : srgb('#888888'));
  if (/water|agua/.test(n)) return { color: srgb('#3fb4c4'), roughness: 0.08, metalness: 0.2, envI: 1.25,
    opacity: n.includes('interfaces') ? 0.2 : 0.48 };
  // ecrã desligado: vidro negro polido, reflexo discreto
  if (/tv_glass/.test(n)) return { color: srgb('#08090b'), roughness: 0.2, coat: 1.0, coatRough: 0.04, envI: 0.28, flat: true };
  if (/fridge_glass/.test(n)) return { color: fromModel(), roughness: 0.12, coat: 0.7, coatRough: 0.06, envI: 0.5 };
  if (/vidro|glass|guard|guarda|clear_panel/.test(n)) return { color: srgb('#eef2f1'), roughness: 0.03, metalness: 0, opacity: 0.07 };
  if (/mirror|espelho/.test(n)) return { color: srgb('#cfd4d6'), roughness: 0.02, metalness: 1 };
  if (/gesso|ceiling_white/.test(n)) return {
    color: fromModel(), roughness: 0.94, ao: 0.05,
    tri: { set: 'plaster', scale: 2.4, strength: 0.035, norStrength: 0.08 },
  };
  if (/estuque|plaster|ivory_wall/.test(n)) return {
    color: fromModel(), roughness: 0.92, ao: 0.23,
    tri: { set: 'plaster', scale: 2.4, strength: 0.10, norStrength: 0.18 },
  };
  if (/riga|soalho|pavimento/.test(n)) return { color: fromModel(), roughness: 0.5, coat: 0.12, coatRough: 0.3, tri: { set: 'floorOak', scale: 2.4, gray: true, strength: 0.9, roughMul: 1.05, norStrength: 0.4 } };
  if (/walnut/.test(n)) return { color: fromModel(), roughness: 0.45, coat: 0.27, coatRough: 0.34, tri: { set: 'walnut', scale: 1.55, gray: true, strength: 0.9, norStrength: 0.36 } };
  if (/oak|veneer|carvalho|wood/.test(n)) return { color: fromModel(), roughness: 0.47, coat: 0.22, coatRough: 0.32, tri: { set: 'oak', scale: 1.35, gray: true, strength: 0.88, norStrength: 0.46 } };
  // lajeado do terraço: pedra calcária em placas
  if (/porcelanico_limestone|limestone_areia/.test(n)) return { color: fromModel(), roughness: 0.78, tri: { set: 'marble', scale: 2.2, gray: true, strength: 0.46, norStrength: 0.43 } };
  if (/limestone|kitchen_stone_floor/.test(n)) return { color: fromModel(), roughness: 0.65, tri: { set: 'mineral', scale: 1.6, gray: true, strength: 0.38, norStrength: 0.49 } };
  if (/porcelanico|sintered|neolith|stone|pedra|sill/.test(n)) return { color: fromModel(), roughness: 0.44, tri: { set: 'marble', scale: 1.45, gray: true, strength: 0.61, norStrength: 0.32 } };
  if (/enamel|porcelain|ceramic|glaze/.test(n)) return { color: fromModel(), roughness: 0.32, coat: 0.75, coatRough: 0.15 };
  // lacado acetinado: com verniz brilhante refletia as softboxes do HDRI de estúdio em manchas
  if (/lacado|mdf|lacquer/.test(n)) return { color: fromModel(), roughness: 0.52, coat: 0.08, coatRough: 0.45, ao: 0.34 };
  if (/brass|bronze|latao|brushed|steel|chrome/.test(n)) return { color: metalColor(), roughness: /chrome/.test(n) ? 0.18 : 0.34, metalness: 0.9 };
  if (/black|antracite|negro|satin/.test(n)) return { color: srgb('#2a2927'), roughness: 0.42, metalness: 0.4 };
  if (/warm_led|led2700k|opal_globe|warm_paper/.test(n)) return {
    color: fromModel(), roughness: 0.68, emissive: srgb('#ffdaa9'),
    emissiveIntensity: /paper/.test(n) ? 0.6 : /opal/.test(n) ? 1.2 : 3.4,
  };
  if (/chenille|boucle|linen|linho|cotton|textile|fabric|wool|rug|tapete/.test(n)) return { color: fromModel(), roughness: 0.95 };
  const metal = (info?.metallic ?? 0) > 0.5;
  return { color: metal ? metalColor() : fromModel(), roughness: info?.roughness ?? 0.6, metalness: info?.metallic ?? 0 };
}

// Revisão 5: aparência calibrada contra as 23 renders do Vizmaker sobre planos da própria visita.
// Medido por material (passe de identificação, cor média Lab): fator sobre a cor de base e, para as
// pedras, o travertino CC0 como veio. A geometria e as cores do master não mudam.
const REV5 = {
  V08_V05_A_Estuque_pintado: { mul: [1.0, 0.975, 0.93], tri: { set: 'plaster', scale: 2.0, strength: 0.14, norStrength: 0.24 } },
  V08_V05_A_Gesso_cartonado: { mul: [0.84, 0.8, 0.73], tri: { set: 'plaster', scale: 2.4, strength: 0.05, norStrength: 0.1 } },
  V20_ceiling_white: { mul: [0.82, 0.78, 0.71], tri: { set: 'plaster', scale: 2.4, strength: 0.05, norStrength: 0.1 } },
  V08_V05_A_MDF_hidrofugo_lacado: { mul: [0.74, 0.7, 0.64] },
  V08_V04_ivory: { mul: [0.86, 0.82, 0.76] },
  Poliigon_WoodVeneerOak_7760_4K: { mul: [0.72, 0.66, 0.6] },
  V08_V05_A_Riga_estratificada: { mul: [1.12, 1.08, 1.0] },
  // degraus: nogueira média, como nas renders (antes saíam alaranjados)
  V08_WEB_wood_fdb0a40b: { color: '#5b3f2b', tri: { set: 'walnut', scale: 1.4, gray: true, strength: 0.9, norStrength: 0.4 }, coat: 0.25, roughness: 0.42 },
  V08_V05_A_Pedra_sinterizada_tipo_Neolith: { mul: [0.8, 0.7, 0.54], tri: { set: 'travertine', scale: 1.6, gray: true, strength: 0.75, norStrength: 0.25 }, roughness: 0.38 },
  V27_sintered_stone_visual_sand: { mul: [1.08, 1.03, 0.94], tri: { set: 'travertine', scale: 1.9, gray: true, strength: 0.8, norStrength: 0.3 }, roughness: 0.5 },
  V08_V05_B_Porcelanico_limestone_areia: { mul: [0.98, 0.97, 1.08], tri: { set: 'travertine', scale: 2.2, gray: true, strength: 0.6, norStrength: 0.4 } },
  V22_greige_limestone: { mul: [0.98, 0.98, 1.2], tri: { set: 'travertine', scale: 2.0, gray: true, strength: 0.6, norStrength: 0.4 } },
  V19_decorative_limestone: { mul: [0.74, 0.71, 0.68], tri: { set: 'travertine', scale: 1.5, gray: true, strength: 0.7, norStrength: 0.3 } },
  V20_kitchen_stone_floor: { mul: [0.86, 0.8, 0.7], tri: { set: 'travertine', scale: 2.2, gray: true, strength: 0.55, norStrength: 0.3 } },
  V08_V05_C_Linho_areia: { mul: [1.15, 1.13, 1.08] },
  V08_WEB_ivory_c4700921: { mul: [1.12, 1.1, 1.04] },
  V17_ivory_cotton: { mul: [0.7, 0.68, 0.64] },
  Poliigon_BoucleFabricBubbly_7827_4K: { mul: [0.78, 0.75, 0.7] },
  V21_outdoor_cream_chenille: { mul: [1.04, 1.0, 1.06] },
  V26_sand_chenille: { mul: [1.55, 1.5, 1.45] }, // espreguiçadeira: creme claro, como nas renders
  // cortinas de linho translúcidas: claras, com a luz do vão a atravessá-las
  V08_sheer_linen: { color: '#e9e2d6', emissive: '#ffe9cf', emissiveIntensity: 0.2, opacity: 0.82 },
};

const matCache = new Map();
function buildMaterial(srcMat, U, kind, floorKey, infoByName) {
  const key = `${floorKey}|${kind}|${srcMat.name}`;
  if (matCache.has(key)) return matCache.get(key);
  const info = infoByName[srcMat.name];
  // o teto do piso 0 é a face de baixo da laje do piso 1, que traz o material do soalho
  const r = kind === 'ceiling'
    ? { color: srgb('#e6dccd'), roughness: 0.95, ao: 0.06,
        tri: { set: 'plaster', scale: 2.6, strength: 0.04 } }
    : kind === 'veg'
      // folhagem do master: geometria real, cor de base do próprio material (linear)
      ? { color: info ? new THREE.Color().setRGB(...info.base_color, THREE.LinearSRGBColorSpace).multiplyScalar(1.25) : srgb('#6f7a50'), roughness: 0.62 }
      : materialRecipe(srcMat.name, info);
  const v5 = kind === 'ceiling' ? null : REV5[srcMat.name];
  if (v5) {
    if (v5.color) r.color = srgb(v5.color);
    if (v5.mul) r.color = r.color.clone().multiply(new THREE.Color().setRGB(...v5.mul, THREE.LinearSRGBColorSpace));
    for (const k of ['tri', 'roughness', 'coat', 'emissive', 'emissiveIntensity', 'opacity']) if (v5[k] !== undefined) r[k] = k === 'emissive' ? srgb(v5[k]) : v5[k];
  }
  const params = {
    color: r.color, roughness: r.roughness, metalness: r.metalness ?? 0,
    emissive: r.emissive ?? new THREE.Color(0), emissiveIntensity: r.emissiveIntensity ?? 0,
    transparent: r.opacity !== undefined, opacity: r.opacity ?? 1, depthWrite: r.opacity === undefined,
    envMapIntensity: r.envI ?? 1,
  };
  // tecidos: brilho de veludo rasante (sheen), como o Principled BSDF do Blender
  const m = r.sheen || r.coat
    ? new THREE.MeshPhysicalMaterial({ ...params, sheen: r.sheen || 0, sheenRoughness: 0.82, sheenColor: r.color,
        clearcoat: r.coat || 0, clearcoatRoughness: r.coatRough || 0 })
    : new THREE.MeshStandardMaterial(params);
  m.name = srcMat.name;
  if (r.flat) m.flatShading = true; // vidro plano: as normais da malha estão partidas
  const S = r.tri ? SETS[r.tri.set] : null;
  const tri = r.tri ? {
    map: S.map, rough: S.rough, nor: S.nor, mean: S.mean, scale: r.tri.scale,
    tint: r.tri.tint ?? new THREE.Color(1, 1, 1), roughMul: r.tri.roughMul ?? 1, strength: r.tri.strength ?? 1,
    norStrength: r.tri.norStrength ?? 0, gray: !!r.tri.gray,
  } : null;
  const soft = kind === 'veg' || (kind === 'furn' && ORGANIC.test(srcMat.name));
  inkify(m, U, { kind, tri, fill: soft ? '#e0d8cb' : null, aoStrength: r.ao });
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

// oclusão do Cycles (COLOR_0, um canal basta)
function aoAttribute(attr) {
  const ao = new Float32Array(attr.count);
  for (let i = 0; i < attr.count; i++) ao[i] = attr.getX(i);
  return new THREE.BufferAttribute(ao, 1);
}

async function loadFloor(url, U, floorKey, infoByName, onProgress) {
  const gltf = await gltfLoader.loadAsync(url, (e) => e.total && onProgress(e.loaded / e.total));
  const group = gltf.scene;
  // P1 tinha menor opacidade e microarestas de um único píxel; durante a aproximação eram
  // percebidas como conteúdo a piscar. A largura constante em ecrã estabiliza os dois pisos.
  const lineMat = inkLines(U, floorKey === 'P0' ? 0.92 : 0.88, 1.18);
  const meshes = [];
  const ceilings = [];
  const sections = [];
  group.traverse((o) => { if (o.isMesh) meshes.push(o); });
  for (const mesh of meshes) {
    const kind = kindOf(mesh);
    const srcName = mesh.material.name;
    // oclusão do Cycles: vem como COLOR_0; passa a cpAO para não tingir o albedo
    const geo = mesh.geometry;
    if (geo.attributes.color) {
      geo.setAttribute('cpAO', aoAttribute(geo.attributes.color));
      geo.deleteAttribute('color');
    } else if (!geo.attributes.cpAO) {
      geo.setAttribute('cpAO', new THREE.BufferAttribute(new Float32Array(geo.attributes.position.count).fill(1), 1));
    }
    mesh.material = buildMaterial(mesh.material, U, kind, floorKey, infoByName);
    mesh.frustumCulled = true;
    mesh.receiveShadow = true;
    mesh.castShadow = !mesh.material.transparent;
    if (kind === 'arch' && /estuque/i.test(srcName))
      sections.push(wallSection(mesh, U, floorKey === 'P0' ? 3 : 6));
    if (kind === 'ceiling') { ceilings.push(mesh); continue; }
    if (kind === 'veg') continue; // folhagem: sem traço; na planta fica o preenchimento suave
    const organic = ORGANIC.test(srcName);
    const edges = edgeLines(mesh.geometry, kind === 'arch' ? 20 : organic ? 78 : 33);
    const tris = mesh.geometry.index ? mesh.geometry.index.count / 3 : mesh.geometry.attributes.position.count / 3;
    // tecido com demasiadas arestas vivas vira mancha negra na planta: fica só o papel
    if (organic && edges.attributes.position.count / 2 > tris * 0.35) { edges.dispose(); continue; }
    mesh.add(inkSegments(edges, lineMat));
  }
  return { group, meshes, ceilings, sections, lineMat };
}

// ---------------------------------------------------------------- luzes do modelo
// As luzes de área do Blender não passam em glTF: recriam-se aqui, nas posições do master.
// Em tempo real cada luz custa em todos os píxeis e entra em todos os shaders: as 38 do master
// davam ~25 ms por frame em 4K e ~45 s de compilação. Um conjunto fixo de luzes recebe, a cada
// frame, as do master mais importantes junto ao que a câmara vê; a última da lista entra e sai
// em transição contínua. O número de luzes nunca muda, por isso nada recompila durante o scroll.
// A gravação usa todas as fontes. As luminárias abaixo completam as que têm geometria
// no master mas não tinham fonte exportada (ou tinham emissores separados na mesma calha).
const LIGHT_BUDGET = CAPTURE ? null : LITE ? { area: 4, point: 2 } : { area: 8, point: 3 };
const AHEAD = 0.5; // m à frente dos olhos
const BAND = 0.5;  // a luz que sai/entra só está inteira com 50 % mais importância que a seguinte
const areaLight = (pos, dir, size, size_y, energy, color, up) => ({
  type: 'AREA', shape: 'RECTANGLE', pos, dir, size, size_y, energy, color, up,
});
const WARM_WHITE = [1, 0.80, 0.60];
const WEB_LIGHTS = [
  // Luz difusa escorada nos vãos do terraço e da fachada oposta.
  areaLight([6.0, -2.22, 4.10], [0.23, 1, -0.30], 3.3, 1.35, 80, [1, 0.89, 0.75]),
  areaLight([7.1, 3.43, 4.25], [0, -1, -0.24], 4.6, 0.9, 100, [0.83, 0.91, 1]),
  // Difusores do candeeiro da ilha, da mesa de jantar e da secretária.
  areaLight([3.79, 1.87, 4.738], [0, 0, -1], 0.08, 1.0, 26, WARM_WHITE, [0, 1, 0]),
  areaLight([5.34, 1.36, 4.736], [0, 0, -1], 0.46, 0.46, 34, WARM_WHITE),
  areaLight([9.03, -1.63, 4.389], [0, 0, -1], 1.0, 0.08, 25, WARM_WHITE, [0, 1, 0]),
  areaLight([10.70, -1.30, 4.30], [-0.45, 0, -1], 0.09, 0.95, 11, WARM_WHITE, [0, 1, 0]),
  // Calha única no lado inferior dos armários, no lugar das três luzes do master.
  areaLight([2.04, 1.50, 4.323], [-0.4, 0, -1], 0.16, 2.5, 140, WARM_WHITE, [0, 1, 0]),
  // Revisão 5: luz subaquática da piscina (as renders mostram a água acesa ao entardecer).
  areaLight([4.05, -6.33, 3.45], [0, 0, 1], 2.0, 1.6, 60, [0.72, 0.95, 1], [0, 1, 0]),
  // Revisão 5: fita LED na parede nascente da escada, paralela aos degraus (como nas renders).
  areaLight([10.86, -0.2, 1.57], [-1, 0, 0], 0.04, 4.5, 26, WARM_WHITE, [0, 0.806, 0.592]),
  areaLight([7.35, 0.32, 1.98], [0, 0, -1], 0.32, 0.32, 20, WARM_WHITE),
];

function makeLightPool(lights) {
  const cands = { area: [], point: [] };
  for (const L of [...lights.filter((l) => !l.name.startsWith('V19_under_cabinet')), ...WEB_LIGHTS]) {
    if (L.type !== 'AREA' && L.type !== 'POINT') continue;
    const local = b2t(...L.pos);
    // A fonte do WC social ficava acima da cobertura inclinada neste export.
    if (L.name === 'V27_ceiling_soft.002') local.y = 4.89;
    const window = L.name?.startsWith('V08_window');
    // revisão 5: fitas LED e acentos do terraço mais fortes, como nas renders do Vizmaker
    const boost = L.name?.startsWith('V29_LED') ? 4 : L.name?.match(/^V21_(bench_light|wall_wash)/) ? 6 : L.name?.startsWith('V23_plant') ? 3.5 : 1;
    const energy = L.energy * boost * (window ? 0.76 : L.name?.match(/^V08_(hall|corridor|master|children)$/) ? 1.24 : 1);
    const c = { local, world: local.clone(), p1: L.pos[2] >= 2.6, imp: 0,
      color: new THREE.Color().setRGB(...(window ? [0.95, 0.97, 1] : L.color), THREE.LinearSRGBColorSpace) };
    if (L.type === 'AREA') {
      c.w = L.size; c.h = L.shape === 'RECTANGLE' || L.shape === 'ELLIPSE' ? L.size_y : L.size;
      c.base = energy / Math.max(0.05, c.w * c.h);
      c.energy = energy;
      const aim = new THREE.RectAreaLight(); // lookAt das luzes olha por -Z, como a câmara
      aim.position.copy(local);
      if (L.up) aim.up.copy(b2t(...L.up));
      aim.lookAt(local.clone().add(b2t(...L.dir)));
      c.quat = aim.quaternion.clone();
      cands.area.push(c);
    } else {
      c.base = c.energy = energy;
      cands.point.push(c);
    }
  }
  const group = new THREE.Group();
  const slots = {
    area: cands.area.slice(0, LIGHT_BUDGET?.area ?? Infinity).map(() => new THREE.RectAreaLight(0xffffff, 0, 1, 1)),
    point: cands.point.slice(0, LIGHT_BUDGET?.point ?? Infinity).map(() => new THREE.PointLight(0xffffff, 0, 4, 2)),
  };
  group.add(...slots.area, ...slots.point);
  const focus = new THREE.Vector3(), look = new THREE.Vector3();
  function update() {
    // ponto de interesse: os olhos (sem sombras, a luz de trás também ilumina o que se vê) com
    // AHEAD m de antecipação, para que rodar a câmara não troque luzes; vista de cima, o centro da
    // planta no chão (transição contínua com a altura)
    camera.getWorldDirection(look);
    const toGround = look.y < -1e-3 ? Math.min(2000, camera.position.y / -look.y) : 2000;
    const aerial = smooth(6, 9, camera.position.y);
    focus.copy(camera.position).addScaledVector(look, lerp(Math.min(AHEAD, toGround), toGround, aerial));
    // preferência pelas luzes do piso onde a câmara está; vista aérea: ambos os pisos
    // antes de assentar, o piso 1 está ao lado na folha e a câmara anda no piso 0
    const stacked = floors.P1.group.position.lengthSq() < 1e-4;
    const onP1 = stacked ? smooth(2.3, 3.5, camera.position.y) : 0;
    // A laje não bloqueia de todo: a luz do outro piso fazia de luz refletida na calibração.
    const reach = [lerp(lerp(1, 0.25, onP1), 1, aerial), lerp(lerp(0.25, 1, onP1), 1, aerial)];
    for (const type of ['area', 'point']) {
      const list = cands[type], pool = slots[type];
      for (const c of list) {
        c.world.copy(c.local);
        if (c.p1) c.world.add(floors.P1.group.position);
        c.imp = (c.energy * reach[c.p1 ? 1 : 0]) / (c.world.distanceToSquared(focus) + 1);
      }
      if (pool.length < list.length) list.sort((a, b) => b.imp - a.imp);
      const next = pool.length < list.length ? list[pool.length].imp : 0;
      pool.forEach((light, i) => {
        const c = list[i];
        const w = next > 0 ? smooth(0, BAND, (c.imp - next) / next) : 1;
        light.color.copy(c.color);
        light.position.copy(c.world);
        if (type === 'area') {
          light.quaternion.copy(c.quat);
          light.width = c.w;
          light.height = c.h;
        }
        // ao entardecer no terraço, a casa acesa por dentro ganha peso (como nas renders)
        light.intensity = c.base * LOOK[type] * w * (1 + LOOK.glowOut * outdoorNow);
      });
    }
  }
  return { group, update };
}

// ---------------------------------------------------------------- sol, sombra no papel e céu
// O mesmo sol rasante ao longo de toda a visita. O ângulo é de apresentação.
const SUN_DIRECTION = b2t(-0.48, -0.82, 0.28).normalize();
const SUN_TARGET = new THREE.Vector3(2.0, -2.0, 0.0);
const sun = new THREE.DirectionalLight('#ffc794', LOOK.sun);
sun.target.position.copy(b2t(SUN_TARGET.x, SUN_TARGET.y, SUN_TARGET.z));
sun.position.copy(sun.target.position).addScaledVector(SUN_DIRECTION, 40);
sun.castShadow = true;
sun.shadow.mapSize.setScalar(LITE ? 2048 : 4096);
Object.assign(sun.shadow.camera, { left: -17, right: 17, top: 17, bottom: -17, near: 1, far: 90 });
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.03;
sun.shadow.radius = 3;
scene.add(sun, sun.target);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;
// A sombra (4,2 M triângulos) só se refaz quando muda o que a projeta: sol, piso 1, teto.
// O corte não conta: os materiais não recortam a sombra (clipShadows desligado).
renderer.shadowMap.autoUpdate = false;
let shadowKey = '';

// a casa projeta sombra na própria folha, só enquanto é vista de fora (interlúdio do piso 1)
const catcher = new THREE.Mesh(new THREE.PlaneGeometry(160, 160), new THREE.ShadowMaterial({ color: 0x3b3025, opacity: 0 }));
catcher.material.depthWrite = false;
catcher.rotation.x = -Math.PI / 2;
catcher.position.y = -0.002;
catcher.receiveShadow = true;
scene.add(catcher);

// Céu atrás dos vãos e do terraço. Na folha, a mesma camada mostra a cor do papel.
const skyMat = new THREE.ShaderMaterial({
  depthWrite: false, depthTest: false, toneMapped: false, fog: false,
  uniforms: {
    uInvProj: { value: new THREE.Matrix4() }, uCamWorld: { value: new THREE.Matrix4() },
    uSky: { value: 0 }, uSunDir: { value: SUN_DIRECTION }, uGain: { value: 1 },
    uPaper: { value: new THREE.Vector3(0xf1 / 255, 0xec / 255, 0xe2 / 255) },
  },
  vertexShader: /* glsl */ `varying vec2 vNdc; void main() { vNdc = position.xy; gl_Position = vec4(position.xy, 1.0, 1.0); }`,
  fragmentShader: /* glsl */ `
    uniform mat4 uInvProj; uniform mat4 uCamWorld; uniform float uSky; uniform vec3 uSunDir; uniform vec3 uPaper; uniform float uGain;
    varying vec2 vNdc;
    void main() {
      vec4 v = uInvProj * vec4(vNdc, 1.0, 1.0); v /= v.w;
      vec3 d = normalize((uCamWorld * vec4(v.xyz, 0.0)).xyz);
      vec3 zen = vec3(0.44, 0.53, 0.68), hor = vec3(0.98, 0.72, 0.52), low = vec3(0.8, 0.68, 0.58);
      vec3 col = mix(hor, zen, smoothstep(0.0, 0.38, d.y));
      col = mix(low, col, smoothstep(-0.12, 0.02, d.y));
      float s = max(dot(d, uSunDir), 0.0);
      col += vec3(1.0, 0.78, 0.52) * (pow(s, 1400.0) * 0.9 + pow(s, 80.0) * 0.22 + pow(s, 6.0) * 0.12);
      gl_FragColor = vec4(mix(uPaper, min(col * uGain, 1.0), uSky), 1.0);
    }`,
});
const skyQuad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), skyMat);
skyQuad.frustumCulled = false;
skyQuad.renderOrder = -1000;
scene.add(skyQuad);
scene.background = null;
const HORIZON = new THREE.Color().setRGB(0.98, 0.74, 0.55, THREE.SRGBColorSpace); // = horizonte do céu
// chão ao longe com o céu visível: tom de cidade ao entardecer, em vez do papel claro
const GROUND = new THREE.Color().setRGB(0.6, 0.5, 0.43, THREE.SRGBColorSpace);

// ---------------------------------------------------------------- estado → cena
const floors = { P0: null, P1: null };
let journey;
let bathroomMirrors;

// Capturas do próprio duplex para o vidro fumado, os espelhos e a água. Cada cubo é
// filtrado uma vez, com os materiais revelados e a luz da altura do percurso desse piso.
async function roomReflections(pmrem) {
  const p0 = floors.P0.meshes, p1 = floors.P1.meshes;
  const reflective = [...p0, ...p1].filter(m => /mirror|tv_glass|fridge_glass|pool_water|grill_enamel|brushed_steel/i.test(m.material.name));
  const names = ['tv', 'suite', 'kids', 'social', 'pool', 'grill'];
  if (!new URLSearchParams(location.search).has('bake-reflections')) {
    const [tv, suite, kids, social, pool, grill] = await Promise.all(names.map(async name => {
      const hdr = await new HDRLoader().loadAsync(`assets/reflections/${name}.hdr`);
      const env = pmrem.fromEquirectangular(hdr).texture;
      hdr.dispose();
      return env;
    }));
    for (const m of reflective) {
      const n = m.material.name.toLowerCase();
      m.material.envMap = n.includes('mirror') ? (p0.includes(m) ? suite : social)
        : n.includes('tv_glass') ? tv : n.includes('pool_water') ? pool : grill;
    }
    bathroomMirrors = { materials: p0.filter(m => /mirror/i.test(m.material.name)).map(m => m.material), suite, kids };
    return;
  }
  const { panoramaBaker } = await import('../tools/reflection-bake.js');
  const baker = panoramaBaker(renderer), files = {};
  reflective.forEach(m => { m.visible = false; });
  const lines = [floors.P0.lineMat, floors.P1.lineMat];
  lines.forEach(m => { m.visible = false; });
  skyQuad.visible = false;
  const cube = new THREE.WebGLCubeRenderTarget(256, { type: THREE.HalfFloatType });
  const probe = new THREE.CubeCamera(0.06, 42, cube);
  function capture(key, x, y, z) {
    probe.position.copy(b2t(x, y, z));
    probe.update(renderer, scene);
    files[key] = baker.read(cube.texture);
  }
  function light(p) {
    const st = stateAt(journey, p, plan, 16 / 9);
    st.p1Offset.set(0, 0, 0);
    st.cut0 = st.cut1 = 1e4;
    st.ceiling0 = st.hideP0 = false;
    st.reveal.P0.fill(1); st.reveal.P1.fill(1);
    applyState(st);
  }
  light(0.28);
  scene.background = new THREE.Color('#e6e2d9');
  capture('tv', 2.0, 1.56, 1.42);
  capture('suite', 3.4, -0.79, 1.59);
  capture('kids', 8.76, 1.59, 1.59);
  light(1);
  scene.background = new THREE.Color('#f1d5bb');
  capture('social', 3.54, -1.82, 4.39);
  capture('pool', 4.04, -6.33, 4.08);
  capture('grill', 3.1, -3.04, 4.1);
  reflective.forEach(m => { m.visible = true; });
  window.__cp.reflections = files;
  baker.dispose();
  cube.dispose();
  scene.background = null;
  skyQuad.visible = true;
  lines.forEach(m => { m.visible = true; });
}

function applyState(st) {
  if (bathroomMirrors) {
    const env = st.pos.x > 6 ? bathroomMirrors.kids : bathroomMirrors.suite;
    for (const m of bathroomMirrors.materials) m.envMap = env;
  }
  // Blender -> three
  camera.fov = st.fov;
  camera.position.set(st.pos.x, st.pos.z, -st.pos.y);
  camera.up.set(st.up.x, st.up.z, -st.up.y);
  const tgt = st.pos.clone().add(st.dir);
  camera.lookAt(tgt.x, tgt.z, -tgt.y);
  // plano próximo dinâmico: a vista de topo está a centenas de metros
  const hgt = Math.max(0, st.pos.z);
  camera.near = Math.max(0.085, (hgt - 7) * 0.75);
  camera.far = hgt + 95;
  camera.updateProjectionMatrix();
  camera.updateMatrixWorld();

  U0.cutPlane.constant = st.cut0;
  U1.cutPlane.constant = st.cut1;
  U1.uTime.value = st.u;
  for (let i = 1; i < 8; i++) { U0.uReveal.value[i] = st.reveal.P0[i]; U1.uReveal.value[i] = st.reveal.P1[i]; }
  floors.P1.group.position.copy(b2t(st.p1Offset.x, st.p1Offset.y, st.p1Offset.z));
  for (const [floor, cut] of [[floors.P0, st.cut0], [floors.P1, st.cut1]]) {
    floor.lineMat.uniforms.uViewport.value.set(window.innerWidth, window.innerHeight);
    for (const { group, cap } of floor.sections) {
      group.visible = cut < 100 && camera.position.y > cut;
      cap.position.y = cut - floor.group.position.y;
    }
  }
  for (const m of floors.P0.ceilings) m.visible = st.ceiling0;
  floors.P0.group.visible = !st.hideP0;
  outdoorNow = st.outdoor;
  lightPool.update();

  // sol
  const sk = `${st.p1Offset.x}|${st.p1Offset.y}|${st.p1Offset.z}|${st.ceiling0}|${st.hideP0}`;
  if (sk !== shadowKey) { shadowKey = sk; renderer.shadowMap.needsUpdate = true; }
  // no terraço o sol já vai rente ao horizonte: menos sol direto, e os LED ganham presença
  sun.intensity = LOOK.sun * lerp(1, LOOK.sunOut, st.outdoor);
  hemi.intensity = lerp(lerp(LOOK.hemi, LOOK.hemiP1, st.upperLight), LOOK.hemiOut, st.outdoor);
  scene.environmentIntensity = lerp(lerp(LOOK.env, LOOK.envP1, st.upperLight), LOOK.envOut, st.outdoor);
  catcher.material.opacity = st.shadowCatcher;
  catcher.visible = st.shadowCatcher > 0.001;

  // céu e nevoeiro
  skyMat.uniforms.uSky.value = st.sky;
  // no terraço, céu e exposição baixam: entardecer, com os LED e a casa acesa a ganhar peso
  skyMat.uniforms.uGain.value = lerp(1, LOOK.skyOut, st.outdoor);
  renderer.toneMappingExposure = LOOK.exposure * lerp(1, LOOK.expOut, st.outdoor);
  skyMat.uniforms.uInvProj.value.copy(camera.projectionMatrixInverse);
  skyMat.uniforms.uCamWorld.value.copy(camera.matrixWorld);
  scene.fog.color.copy(PAPER).lerp(HORIZON, st.sky).multiplyScalar(skyMat.uniforms.uGain.value);
  paperMat.color.copy(PAPER).lerp(GROUND, st.sky);
  scene.fog.near = st.fogNear;
  scene.fog.far = st.fogFar;
}

// ---------------------------------------------------------------- arranque
let plan, overlay, lightPool, ready = false;
let photo = null; // frames Cycles (src/photo.js); nunca na gravação
let outdoorNow = 0;
// Céu e ressalto da madeira e pedra claras.
const hemi = new THREE.HemisphereLight(0xeef3ff, 0xffead2, LOOK.hemi);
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
  if (!CAPTURE) ScrollTrigger.refresh(); // Recalcular a extensão depois de carregar o percurso.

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
  lightPool = makeLightPool(lights); // as do piso 1 viajam com a planta
  scene.add(lightPool.group);
  scene.add(hemi);

  setProgress(0.9, 'A preparar a luz…');
  const hdr = await new HDRLoader().loadAsync('assets/hdri/brown_photostudio_02_1k.hdr');
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromEquirectangular(hdr).texture;
  scene.environmentIntensity = LOOK.env;
  hdr.dispose();

  overlay = new SheetOverlay(document.getElementById('sheet'), plan, TITLE_BLOCK);
  await Promise.all(texPending); // texturas e médias de luminância antes de compilar e gravar
  await roomReflections(pmrem);
  pmrem.dispose();
  applyState(stateAt(journey, 0, plan, window.innerWidth / window.innerHeight));
  await renderer.compileAsync(scene, camera);
  if (!CAPTURE && SOFTWARE) renderer.setPixelRatio(0.5);
  else if (!CAPTURE) {
    setProgress(0.97, 'A afinar para este ecrã…');
    renderer.setPixelRatio(await calibrate());
  }
  if (!CAPTURE) photo = await makePhotoLayer(document.getElementById('photo'), { lite: LITE, onFrame: () => { frameKey = ''; frame(); } });
  setProgress(1);
  ready = true;
  loaderEl.classList.add('is-done');
  window.__cp.resolveReady();
}

// ---------------------------------------------------------------- frame
const state = { p: 0 };
let frameKey = '';
// Só se desenha quando o scroll, o tamanho ou a resolução mudam: parada, a página não gasta GPU.
function frame(force = false) {
  if (!ready) return;
  tick++;
  const fk = `${state.p}|${window.innerWidth}|${window.innerHeight}|${renderer.getPixelRatio()}`;
  if (fk === frameKey && !force) return;
  frameKey = fk;
  draw(state.p);
  drawn++;
  if (!CAPTURE) governor();
}

function draw(p) {
  const w = window.innerWidth, h = window.innerHeight;
  const aspect = w / h;
  camera.aspect = aspect;
  const st = stateAt(journey, p, plan, aspect);
  if (revealAll) { st.reveal.P0.fill(1); st.reveal.P1.fill(1); }
  // frames Cycles por cima: quando cobrem o ecrã todo, o 3D não precisa de ser desenhado
  const photoWeight = photo ? photo.draw(p) : 0;
  if (!uiOnly && photoWeight < 1) {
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
  }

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

// ---------------------------------------------------------------- resolução adaptativa
// Calibração no arranque, por trás do ecrã de carregamento: mede os planos mais pesados do
// percurso (esperando pela GPU) a duas resoluções, ajusta custo = a + b·resolução² e escolhe a
// maior que cabe no orçamento. Também deixa esses planos aquecidos para a primeira passagem.
// Uma medição por frame, para o browser nunca bloquear; no máximo 4 s. Com a GPU ocupada por
// outro programa (um frame medido acima de 60 ms), desiste e arranca a 1×: o governor ajusta depois.
const HEAVY = [0.03, 0.54, 0.62, 0.97]; // folha com os dois pisos, piso 1 a assentar, sala, terraço
const nextFrame = () => new Promise((r) => requestAnimationFrame(r));
async function calibrate() {
  const t0 = performance.now();
  const ts = [];
  for (let i = 0; i < 13; i++) ts.push(await nextFrame());
  const dts = ts.slice(1).map((t, i) => t - ts[i]).sort((a, b) => a - b);
  vsync = dts[6];
  // ms: ~120 fps em ecrãs rápidos, 60 fps nos de 60 Hz e no perfil leve
  const budget = 1000 / vsync > 90 && !LITE ? 9 : 14;
  const gl = renderer.getContext(), px = new Uint8Array(4);
  const timed = async (p) => {
    await nextFrame();
    const a = performance.now();
    draw(p);
    gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
    return performance.now() - a;
  };
  // custo médio dos planos pesados a uma resolução, ou null se a GPU estiver ocupada/lenta
  // (o aquecimento não conta: o primeiro desenho de cada plano ainda envia texturas para a GPU)
  const cost = async (pr, runs, warmup = false) => {
    renderer.setPixelRatio(pr);
    let sum = 0;
    for (const p of HEAVY) {
      const t = [];
      for (let i = 0; i < runs; i++) {
        const ms = await timed(p);
        if ((ms > 60 && !warmup) || performance.now() - t0 > 4000) return null;
        t.push(ms);
      }
      sum += t.sort((x, y) => x - y)[runs >> 1];
    }
    return sum / HEAVY.length;
  };
  const hi = LITE ? Math.min(PR_MAX, 1.25) : PR_MAX, lo = hi * 0.6;
  const warm = await cost(hi, 2, true); // a GPU sai do repouso
  const cHi = warm === null ? null : await cost(hi, 3);
  const cLo = cHi === null ? null : await cost(lo, 3);
  let pr = Math.min(PR_MAX, LITE ? 0.75 : 1);
  if (cLo !== null) {
    const b = Math.max(1e-3, (cHi - cLo) / (hi * hi - lo * lo)), a = cHi - b * hi * hi;
    pr = Math.floor(Math.sqrt(Math.max(0, budget - a) / b) * 20) / 20;
  }
  pr = Math.min(PR_MAX, Math.max(PR_MIN, pr));
  calibration = { hz: Math.round(1000 / vsync), budget, cost: cLo === null ? 'gpu-ocupada' : [+cHi.toFixed(1), +cLo.toFixed(1)],
    at: [hi, +lo.toFixed(2)], ms: Math.round(performance.now() - t0), pixelRatio: pr };
  return pr;
}
let calibration = null;

// Durante o scroll, em blocos de 60 frames seguidos: se a mediana passar de 22 ms (portátil, GPU
// quente ou partilhada), desce 15 %. Num ecrã rápido, se 90 % dos frames saírem à taxa máxima do
// ecrã (calibração feita com a GPU ocupada, por exemplo), sobe 0,1×. Depois de uma descida não
// volta a subir, para não alternar entre nitidezes.
let tick = 0, lastDrawTick = -9, lastDrawAt = 0, vsync = 1000 / 60, upFrozen = false;
const intervals = [];
function governor() {
  const now = performance.now();
  if (lastDrawTick === tick - 1) {
    intervals.push(now - lastDrawAt);
    if (intervals.length >= 60) {
      intervals.sort((a, b) => a - b);
      const median = intervals[30], p90 = intervals[54];
      intervals.length = 0;
      const pr = renderer.getPixelRatio();
      if (median > 22 && pr > PR_MIN) {
        renderer.setPixelRatio(Math.max(PR_MIN, Math.round(pr * 0.85 * 20) / 20));
        upFrozen = true;
      } else if (!upFrozen && vsync < 11 && p90 <= 1.15 * vsync && pr < PR_MAX) {
        renderer.setPixelRatio(Math.min(PR_MAX, Math.round((pr + 0.1) * 20) / 20));
      }
    }
  }
  lastDrawTick = tick;
  lastDrawAt = now;
}

// ?diag: GPU, perfil, resolução e frames desenhados por segundo, no canto do ecrã (para testar
// noutros aparelhos e mandar uma captura)
let drawn = 0;
if (QUERY.has('diag')) {
  const el = document.createElement('pre');
  el.className = 'diag';
  document.body.append(el);
  setInterval(() => {
    const c = calibration;
    el.textContent = `${GPU_NAME}
${LITE ? 'perfil leve' : 'perfil completo'} · ${renderer.getPixelRatio()}× · `
      + `${innerWidth}×${innerHeight} css · dpr ${+devicePixelRatio.toFixed(2)}
${drawn} frames/s`
      + (c ? ` · ecrã ${c.hz} Hz · calibração ${c.ms} ms ${Array.isArray(c.cost) ? c.cost.join('/') + ' ms' : c.cost}` : '');
    drawn = 0;
  }, 1000);
}

// contexto WebGL recuperado: sombra e imagem têm de ser refeitas
canvas.addEventListener('webglcontextrestored', () => { shadowKey = ''; frameKey = ''; });

window.addEventListener('resize', () => {
  renderer.setSize(window.innerWidth, window.innerHeight);
  frame();
});

// hooks para gravação determinística (tools/record.mjs)
let resolveReady;
let revealAll = false;
let uiOnly = false; // só legendas, cabeçalho e grão (sobreposição dos frames Cycles)
window.__cp = {
  ready: new Promise((r) => { resolveReady = r; }),
  resolveReady: () => resolveReady(),
  render(p) { state.p = p; frame(true); return true; },
  // enquadramentos de base (tools/record.mjs angles): todas as divisões já com materiais
  set revealAll(v) { revealAll = !!v; frameKey = ''; },
  set uiOnly(v) { uiOnly = !!v; frameKey = ''; },
  // calibração contra as renders Cycles da v35: câmara do master, divisões todas reveladas,
  // luz do ponto p do percurso
  view(p, pos, dir, fov) {
    const st = stateAt(journey, p, plan, camera.aspect);
    Object.assign(st, { pos: new THREE.Vector3(...pos), dir: new THREE.Vector3(...dir).normalize(), fov,
      up: new THREE.Vector3(0, 0, 1), cut0: 1e4, cut1: 1e4, ceiling0: true, hideP0: false });
    st.p1Offset.set(0, 0, 0);
    st.reveal.P0.fill(1); st.reveal.P1.fill(1);
    applyState(st);
    renderer.render(scene, camera);
    return true;
  },
  get scene() { return scene; },
  // câmara do percurso em coordenadas do Blender (render Cycles do mesmo percurso)
  cameraAt(p) {
    const st = stateAt(journey, p, plan, camera.aspect);
    const v = (x) => [x.x, x.y, x.z];
    return { p, pos: v(st.pos), dir: v(st.dir), up: v(st.up), fov: st.fov, outdoor: st.outdoor, sky: st.sky,
      p1Offset: v(st.p1Offset), cut0: st.cut0, cut1: st.cut1, ceiling0: st.ceiling0, hideP0: st.hideP0, u: st.u };
  },
  // afinação ao vivo da luz (calibração)
  tune(o) {
    if (o.grade) { const [c, s, gain, lift, gm = 0] = o.grade; GRADE.cpGrade.value.set(c, s, gm); GRADE.cpGain.value.set(...gain); GRADE.cpLift.value.set(...lift); delete o.grade; }
    Object.assign(LOOK, o);
    renderer.toneMappingExposure = LOOK.exposure;
    frameKey = ''; // as intensidades das luzes saem de LOOK no próximo frame
    return { ...LOOK };
  },
  get journey() { return journey && { total: journey.total, segs: journey.segs.map((s) => ({ kind: s.kind, to: s.to, at: s.at, u0: s.u0, u1: s.u1 })) }; },
  info() { return { calls: renderer.info.render.calls, tris: renderer.info.render.triangles, programs: renderer.info.programs?.length, pixelRatio: renderer.getPixelRatio(), calibration, gpu: GPU_NAME, software: SOFTWARE, lite: LITE }; },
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
