// Tinta e papel: o mesmo modelo é desenho ou edifício conforme o varrimento de cada divisão.
//
// Coordenadas: a geometria vem do Blender já em coordenadas do mundo, exportada em Y-up.
// Em espaço do objeto, o ponto da planta (x, y) do Blender é (position.x, -position.z).
import * as THREE from 'three';

export const MAX_ROOMS = 8;

export const INK = new THREE.Color('#171614');
export const PAPER = new THREE.Color('#f1ece2');

// Os tons de tinta/papel entram no shader depois da conversão para sRGB (fog_fragment),
// por isso vão já em sRGB, sem passar pela gestão de cor do three.
const hexToSRGB = (hex) => {
  const n = parseInt(hex.slice(1), 16);
  return new THREE.Vector3(((n >> 16) & 255) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255);
};
const PAPER_SRGB = hexToSRGB('#f1ece2');
const INK_SRGB = hexToSRGB('#171614');
const EDGE_SRGB = hexToSRGB('#fff4e2');

/** Uniformes partilhados por todos os materiais de um piso. */
export function makeFloorUniforms(cutHeight) {
  return {
    cutPlane: new THREE.Plane(new THREE.Vector3(0, -1, 0), cutHeight),
    uMask: { value: null },
    uMaskRect: { value: new THREE.Vector4(0, 0, 1, 1) },
    uReveal: { value: new Array(MAX_ROOMS).fill(0) },
    uOrigin: { value: Array.from({ length: MAX_ROOMS }, () => new THREE.Vector2()) },
    uRadius: { value: new Array(MAX_ROOMS).fill(1) },
    uPaper: { value: PAPER_SRGB.clone() },
    uInk: { value: INK_SRGB.clone() },
    uEdge: { value: EDGE_SRGB.clone() },
  };
}

/** Máscara de divisões vista de cima: cada pixel guarda o id da divisão (0 = nenhuma). */
export function buildRoomMask(rooms, U, size = 512) {
  if (!rooms.length) {
    const tex = new THREE.DataTexture(new Uint8Array(4), 2, 2, THREE.RedFormat, THREE.UnsignedByteType);
    tex.needsUpdate = true;
    U.uMask.value = tex;
    U.uMaskRect.value.set(0, 0, 1, 1);
    return tex;
  }
  // cada divisão tem um ou mais retângulos ("rects"); "rect" isolado ainda é aceite
  const entries = rooms.flatMap((r) => (r.rects || [r.rect]).map((rect) => ({ id: r.id, rect })));
  let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
  for (const { rect } of entries) {
    minX = Math.min(minX, rect[0]); minY = Math.min(minY, rect[1]);
    maxX = Math.max(maxX, rect[2]); maxY = Math.max(maxY, rect[3]);
  }
  minX -= 0.5; minY -= 0.5; maxX += 0.5; maxY += 0.5;
  const w = maxX - minX, h = maxY - minY;
  const data = new Uint8Array(size * size);
  // ordem: os retângulos mais pequenos por cima (WC dentro de quarto, escada dentro do hall)
  const ordered = [...entries].sort((a, b) => area(b.rect) - area(a.rect));
  for (const { id, rect } of ordered) {
    const x0 = Math.max(0, Math.floor(((rect[0] - minX) / w) * size));
    const x1 = Math.min(size, Math.ceil(((rect[2] - minX) / w) * size));
    const y0 = Math.max(0, Math.floor(((rect[1] - minY) / h) * size));
    const y1 = Math.min(size, Math.ceil(((rect[3] - minY) / h) * size));
    for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) data[y * size + x] = id;
  }
  const tex = new THREE.DataTexture(data, size, size, THREE.RedFormat, THREE.UnsignedByteType);
  tex.magFilter = THREE.NearestFilter;
  tex.minFilter = THREE.NearestFilter;
  tex.needsUpdate = true;
  U.uMask.value = tex;
  U.uMaskRect.value.set(minX, minY, w, h);
  for (const r of rooms) {
    U.uOrigin.value[r.id].set(r.origin[0], r.origin[1]);
    let radius = 0;
    for (const rect of r.rects || [r.rect]) {
      const corners = [[rect[0], rect[1]], [rect[2], rect[1]], [rect[0], rect[3]], [rect[2], rect[3]]];
      radius = Math.max(radius, ...corners.map(([x, y]) => Math.hypot(x - r.origin[0], y - r.origin[1])));
    }
    U.uRadius.value[r.id] = radius + 0.9;
  }
  return tex;
}

function area(rc) { return (rc[2] - rc[0]) * (rc[3] - rc[1]); }

const REVEAL_GLSL = /* glsl */ `
uniform sampler2D uMask;
uniform vec4 uMaskRect;
uniform float uReveal[${MAX_ROOMS}];
uniform vec2 uOrigin[${MAX_ROOMS}];
uniform float uRadius[${MAX_ROOMS}];
uniform vec3 uPaper;
uniform vec3 uInk;
uniform vec3 uEdge;
uniform vec3 uFillCol;
varying vec3 vObjPos;
varying vec3 vObjNrm;

// devolve (revelação 0..1, intensidade da frente de varrimento)
vec2 cpReveal(vec2 pxy) {
  vec2 uv = (pxy - uMaskRect.xy) / uMaskRect.zw;
  if (uv.x < 0.0 || uv.y < 0.0 || uv.x > 1.0 || uv.y > 1.0) return vec2(0.0);
  int id = int(texture2D(uMask, uv).r * 255.0 + 0.5);
  if (id <= 0 || id >= ${MAX_ROOMS}) return vec2(0.0);
  float rv = uReveal[id];
  if (rv <= 0.0) return vec2(0.0);
  float front = rv * uRadius[id];
  float d = distance(pxy, uOrigin[id]);
  float shown = 1.0 - smoothstep(front - 0.55, front, d);
  float edge = smoothstep(front - 0.10, front - 0.02, d) * (1.0 - smoothstep(front - 0.02, front + 0.03, d));
  if (rv >= 1.0) { shown = 1.0; edge = 0.0; }
  return vec2(shown, edge);
}
`;

const TRI_GLSL = /* glsl */ `
#ifdef CP_TRI
uniform sampler2D uTriMap;
uniform sampler2D uTriRough;
uniform float uTriScale;
uniform vec3 uTriTint;
uniform float uTriRoughMul;
uniform float uTriStrength;
vec3 cpTriWeights(vec3 n) { vec3 w = pow(abs(n), vec3(4.0)); return w / (w.x + w.y + w.z + 1e-5); }
vec4 cpTri(sampler2D t, vec3 p, vec3 n, float s) {
  vec3 w = cpTriWeights(n);
  vec4 cx = texture2D(t, p.zy / s);
  vec4 cy = texture2D(t, p.xz / s);
  vec4 cz = texture2D(t, p.xy / s);
  return cx * w.x + cy * w.y + cz * w.z;
}
#endif
`;

/**
 * Converte um material standard em "tinta ↔ material".
 * kind: 'arch' (paredes/lajes: poché negro nas faces de trás), 'furn', 'ceiling'.
 */
export function inkify(material, U, { kind = 'furn', tri = null, fill = null } = {}) {
  material.side = THREE.DoubleSide;
  material.clippingPlanes = [U.cutPlane];
  material.polygonOffset = true;
  material.polygonOffsetFactor = 1;
  material.polygonOffsetUnits = 1;
  if (tri) {
    material.defines = { ...(material.defines || {}), CP_TRI: '' };
  }
  const isArch = kind === 'arch';
  material.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, {
      uMask: U.uMask, uMaskRect: U.uMaskRect, uReveal: U.uReveal, uOrigin: U.uOrigin, uRadius: U.uRadius,
      uPaper: U.uPaper, uInk: U.uInk, uEdge: U.uEdge,
    });
    // preenchimento das faces da frente enquanto é desenho: papel, ou cinza-quente nos estofados
    shader.uniforms.uFillCol = { value: fill ? hexToSRGB(fill) : U.uPaper.value };
    if (tri) {
      shader.uniforms.uTriMap = { value: tri.map };
      shader.uniforms.uTriRough = { value: tri.rough };
      shader.uniforms.uTriScale = { value: tri.scale };
      shader.uniforms.uTriTint = { value: tri.tint };
      shader.uniforms.uTriRoughMul = { value: tri.roughMul ?? 1.0 };
      shader.uniforms.uTriStrength = { value: tri.strength ?? 1.0 };
    }
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vObjPos;\nvarying vec3 vObjNrm;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvObjPos = position;\nvObjNrm = normal;');
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', '#include <common>\n' + REVEAL_GLSL + TRI_GLSL)
      .replace('#include <map_fragment>', `#include <map_fragment>
#ifdef CP_TRI
  diffuseColor.rgb *= mix(vec3(1.0), cpTri(uTriMap, vObjPos, normalize(vObjNrm), uTriScale).rgb * uTriTint, uTriStrength);
#endif`)
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
#ifdef CP_TRI
  roughnessFactor = clamp(roughnessFactor * cpTri(uTriRough, vObjPos, normalize(vObjNrm), uTriScale).g * uTriRoughMul, 0.04, 1.0);
#endif`)
      .replace('#include <fog_fragment>', `#include <fog_fragment>
  {
    vec3 n = normalize(vObjNrm);
    vec2 pxy = vec2(vObjPos.x, -vObjPos.z) + vec2(n.x, -n.z) * 0.12;
    vec2 rv = cpReveal(pxy);
    vec3 inkCol = gl_FrontFacing ? uFillCol : ${isArch ? 'uInk' : 'uPaper'};
    gl_FragColor.rgb = mix(inkCol, gl_FragColor.rgb, rv.x);
    gl_FragColor.rgb = mix(gl_FragColor.rgb, uEdge, rv.y * 0.85);
    gl_FragColor.a = mix(1.0, gl_FragColor.a, rv.x);
  }`);
  };
  material.customProgramCacheKey = () => `cp-${kind}-${tri ? 'tri' : 'plain'}-${material.transparent ? 't' : 'o'}-${fill || 'paper'}`;
  material.needsUpdate = true;
  return material;
}

/** Linhas de tinta (arestas vivas) que se apagam quando a divisão ganha materiais. */
export function inkLines(U, opacity = 1) {
  const m = new THREE.LineBasicMaterial({ color: INK, transparent: true, opacity, depthWrite: false });
  m.clippingPlanes = [U.cutPlane];
  m.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, {
      uMask: U.uMask, uMaskRect: U.uMaskRect, uReveal: U.uReveal, uOrigin: U.uOrigin, uRadius: U.uRadius,
      uPaper: U.uPaper, uInk: U.uInk, uEdge: U.uEdge,
    });
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vObjPos;\nvarying vec3 vObjNrm;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvObjPos = position;\nvObjNrm = vec3(0.0, 1.0, 0.0);');
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', '#include <common>\n' + REVEAL_GLSL)
      .replace('#include <fog_fragment>', `#include <fog_fragment>
  {
    vec2 p = vec2(vObjPos.x, -vObjPos.z);
    float s = max(max(cpReveal(p + vec2(0.13, 0.0)).x, cpReveal(p - vec2(0.13, 0.0)).x),
                  max(cpReveal(p + vec2(0.0, 0.13)).x, cpReveal(p - vec2(0.0, 0.13)).x));
    gl_FragColor.a *= 1.0 - s * 0.92;
  }`);
  };
  m.customProgramCacheKey = () => 'cp-lines';
  return m;
}
