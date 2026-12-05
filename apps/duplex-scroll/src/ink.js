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
    uTime: { value: 0 },
    uMaskRect: { value: new THREE.Vector4(0, 0, 1, 1) },
    uReveal: { value: new Array(MAX_ROOMS).fill(0) },
    uOrigin: { value: Array.from({ length: MAX_ROOMS }, () => new THREE.Vector2()) },
    uRadius: { value: new Array(MAX_ROOMS).fill(1) },
    uPaper: { value: PAPER_SRGB.clone() },
    uInk: { value: INK_SRGB.clone() },
    uEdge: { value: EDGE_SRGB.clone() },
    // folhas de porta reposicionadas no vértice (ver setDoorMoves)
    uDoorMin: { value: [new THREE.Vector3(1, 1, 1), new THREE.Vector3(1, 1, 1)] },
    uDoorMax: { value: [new THREE.Vector3(), new THREE.Vector3()] },
    uDoorPivot: { value: [new THREE.Vector2(), new THREE.Vector2()] },
    uDoorRot: { value: [0, 0] },
    uDoorShift: { value: [new THREE.Vector2(), new THREE.Vector2()] },
  };
}

/**
 * Até duas folhas de porta do mobiliário de um piso, reposicionadas no vertex shader: a caixa
 * (planta do Blender: x0, y0, z0, x1, y1, z1) escolhe os vértices, que rodam `rot` radianos
 * em torno de `pivot` e se deslocam `shift`. As folhas estão juntas a outras peças do mesmo
 * material no GLB, por isso a seleção é geométrica e só se aplica ao mobiliário.
 */
export function setDoorMoves(U, moves) {
  moves.forEach((m, k) => {
    const [x0, y0, z0, x1, y1, z1] = m.box;
    U.uDoorMin.value[k].set(x0, z0, -y1); // Blender (x, y, z) -> three (x, z, -y)
    U.uDoorMax.value[k].set(x1, z1, -y0);
    U.uDoorPivot.value[k].set(...(m.pivot || [0, 0]));
    U.uDoorRot.value[k] = m.rot || 0;
    U.uDoorShift.value[k].set(...(m.shift || [0, 0]));
  });
}

const DOOR_GLSL = /* glsl */ `
uniform vec3 uDoorMin[2];
uniform vec3 uDoorMax[2];
uniform vec2 uDoorPivot[2];
uniform float uDoorRot[2];
uniform vec2 uDoorShift[2];
int cpDoor(vec3 p) {
  for (int k = 0; k < 2; k++) if (all(greaterThan(p, uDoorMin[k])) && all(lessThan(p, uDoorMax[k]))) return k;
  return -1;
}
// rotação na planta do Blender (x, y = -z do three), anti-horária vista de cima
vec2 cpRot(vec2 v, float a) { float c = cos(a), s = sin(a); return vec2(c * v.x - s * v.y, s * v.x + c * v.y); }
`;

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
  // As paredes ficam entre retângulos: as ombreiras e os topos dos vãos não pertenciam a
  // nenhuma divisão e ficavam em papel, sem luz, a cintilar em ângulo rasante. Cada píxel
  // livre herda a divisão mais próxima, até DILATE metros (propagação em largura).
  const DILATE = 0.3;
  const steps = Math.ceil((DILATE / Math.max(w, h)) * size);
  let front = [];
  for (let i = 0; i < data.length; i++) if (data[i]) front.push(i);
  for (let s = 0; s < steps && front.length; s++) {
    const next = [];
    for (const i of front) {
      const x = i % size, y = (i - x) / size;
      for (const j of [x > 0 ? i - 1 : -1, x < size - 1 ? i + 1 : -1, y > 0 ? i - size : -1, y < size - 1 ? i + size : -1]) {
        if (j >= 0 && !data[j]) { data[j] = data[i]; next.push(j); }
      }
    }
    front = next;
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
uniform float uTime;
#ifdef CP_TRI
uniform sampler2D uTriMap;
uniform sampler2D uTriRough;
uniform float uTriScale;
uniform vec3 uTriTint;
uniform float uTriRoughMul;
uniform float uTriStrength;
uniform sampler2D uTriNor;
uniform float uTriNorStrength;
uniform float uTriGray;   // 1: só a trama/relevo da textura (tecidos, pedra); a cor é a do material
uniform float uTriMean;   // luminância média da textura, para o modo cinza não escurecer
vec3 cpTriWeights(vec3 n) { vec3 w = pow(abs(n), vec3(4.0)); return w / (w.x + w.y + w.z + 1e-5); }
vec4 cpTri(sampler2D t, vec3 p, vec3 n, float s) {
  vec3 w = cpTriWeights(n);
  vec4 cx = texture2D(t, p.zy / s);
  vec4 cy = texture2D(t, p.xz / s);
  vec4 cz = texture2D(t, p.xy / s);
  return cx * w.x + cy * w.y + cz * w.z;
}
// normais em projeção triplanar, mistura "whiteout" (B. Golus); devolve a normal no mundo
vec3 cpTriNormal(vec3 p, vec3 n, float s) {
  vec3 w = cpTriWeights(n);
  vec3 tx = texture2D(uTriNor, p.zy / s).xyz * 2.0 - 1.0;
  vec3 ty = texture2D(uTriNor, p.xz / s).xyz * 2.0 - 1.0;
  vec3 tz = texture2D(uTriNor, p.xy / s).xyz * 2.0 - 1.0;
  tx.xy *= uTriNorStrength; ty.xy *= uTriNorStrength; tz.xy *= uTriNorStrength;
  tx = vec3(tx.xy + n.zy, abs(tx.z) * n.x);
  ty = vec3(ty.xy + n.xz, abs(ty.z) * n.y);
  tz = vec3(tz.xy + n.xy, abs(tz.z) * n.z);
  return normalize(tx.zyx * w.x + ty.xzy * w.y + tz.xyz * w.z);
}
#endif
#ifdef CP_AO
varying float vCpAO;
uniform float uAoStrength;
#endif
`;

/**
 * Converte um material standard em "tinta ↔ material".
 * kind: 'arch' (paredes/lajes: poché negro nas faces de trás), 'furn', 'ceiling'.
 */
// Grade de cor final (revisão 5, calibrada contra as renders do Vizmaker): depois do AgX, em
// espaço de ecrã, contraste em S, sombras e altas luzes tingidas e saturação. Partilhada por todos
// os materiais da casa; com os uniformes a zero a imagem fica igual ao AgX (revisão 4).
export const GRADE = {
  cpGrade: { value: new THREE.Vector3(0.25, -0.05, 0.12) }, // contraste, saturação, gama (deltas)
  cpGain: { value: new THREE.Vector3(-0.03, -0.08, -0.15) }, // altas luzes: ganho - 1 por canal
  cpLift: { value: new THREE.Vector3(0.04, 0.025, 0) }, // sombras: elevação por canal
};
THREE.ShaderChunk.tonemapping_pars_fragment = THREE.ShaderChunk.tonemapping_pars_fragment.replace(
  'vec3 CustomToneMapping( vec3 color ) { return color; }', `uniform vec3 cpGrade;
uniform vec3 cpGain;
uniform vec3 cpLift;
vec3 CustomToneMapping( vec3 color ) {
  vec3 g = pow( AgXToneMapping( color ), vec3( 1.0 / 2.2 ) );
  g = pow( g, vec3( 1.0 + cpGrade.z ) );
  g += cpGrade.x * ( 2.0 * g - 1.0 ) * g * ( 1.0 - g ) * 2.0;
  g = g * ( 1.0 + cpGain ) + cpLift * ( 1.0 - g );
  float l = dot( g, vec3( 0.2126, 0.7152, 0.0722 ) );
  g = l + ( g - l ) * ( 1.0 + cpGrade.y );
  return pow( clamp( g, 0.0, 1.0 ), vec3( 2.2 ) );
}`);

export function inkify(material, U, { kind = 'furn', tri = null, fill = null, aoStrength = 0.76 } = {}) {
  material.side = THREE.DoubleSide;
  material.clippingPlanes = [U.cutPlane];
  material.polygonOffset = true;
  material.polygonOffsetFactor = 0;
  // Nos encontros coplanares do CAD, a guarnição e o revestimento têm precedência sobre o suporte.
  material.polygonOffsetUnits = kind === 'arch' ? 5 : /stone_floor|spandrel|limestone/i.test(material.name) ? -3 : 0;
  if (tri) {
    material.defines = { ...(material.defines || {}), CP_TRI: '' };
  }
  // oclusão ambiente do Cycles, guardada por vértice no export (atributo cpAO)
  material.defines = { ...(material.defines || {}), CP_AO: '' };
  if (kind === 'furn') material.defines.CP_DOORS = '';
  if (/pool_water/i.test(material.name)) material.defines.CP_WATER = '';
  if (/porcelanico_limestone_areia/i.test(material.name)) material.defines.CP_BASIN = '';
  material.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, {
      uMask: U.uMask, uMaskRect: U.uMaskRect, uReveal: U.uReveal, uOrigin: U.uOrigin, uRadius: U.uRadius,
      uPaper: U.uPaper, uInk: U.uInk, uEdge: U.uEdge, uTime: U.uTime,
      uDoorMin: U.uDoorMin, uDoorMax: U.uDoorMax, uDoorPivot: U.uDoorPivot, uDoorRot: U.uDoorRot, uDoorShift: U.uDoorShift,
    }, GRADE);
    // preenchimento das faces da frente enquanto é desenho: papel, ou cinza-quente nos estofados
    shader.uniforms.uFillCol = { value: fill ? hexToSRGB(fill) : U.uPaper.value };
    shader.uniforms.uAoStrength = { value: aoStrength };
    if (tri) {
      shader.uniforms.uTriMap = { value: tri.map };
      shader.uniforms.uTriRough = { value: tri.rough };
      shader.uniforms.uTriScale = { value: tri.scale };
      shader.uniforms.uTriTint = { value: tri.tint };
      shader.uniforms.uTriRoughMul = { value: tri.roughMul ?? 1.0 };
      shader.uniforms.uTriStrength = { value: tri.strength ?? 1.0 };
      shader.uniforms.uTriNor = { value: tri.nor };
      shader.uniforms.uTriNorStrength = { value: tri.norStrength ?? 1.0 };
      shader.uniforms.uTriGray = { value: tri.gray ? 1.0 : 0.0 };
      shader.uniforms.uTriMean = tri.mean; // partilhado: atualiza quando a imagem carrega
    }
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\n#ifdef CP_DOORS\n' + DOOR_GLSL + '\n#endif\nvarying vec3 vObjPos;\nvarying vec3 vObjNrm;\n#ifdef CP_AO\nattribute float cpAO;\nvarying float vCpAO;\n#endif')
      .replace('#include <beginnormal_vertex>', `#include <beginnormal_vertex>
#ifdef CP_DOORS
  { int k = cpDoor(position); if (k >= 0) { vec2 nb = cpRot(vec2(objectNormal.x, -objectNormal.z), uDoorRot[k]); objectNormal.xz = vec2(nb.x, -nb.y); } }
#endif`)
      // vObjPos fica na posição original: a máscara de varrimento é a da planta
      .replace('#include <begin_vertex>', `#include <begin_vertex>
vObjPos = position;
vObjNrm = normal;
#ifdef CP_AO
vCpAO = cpAO;
#endif
#ifdef CP_DOORS
  { int k = cpDoor(position); if (k >= 0) {
    vec2 b = cpRot(vec2(transformed.x, -transformed.z) - uDoorPivot[k], uDoorRot[k]) + uDoorPivot[k] + uDoorShift[k];
    transformed.xz = vec2(b.x, -b.y);
  } }
#endif`);
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', '#include <common>\n' + REVEAL_GLSL + TRI_GLSL)
      .replace('#include <map_fragment>', `#include <map_fragment>
#ifdef CP_TRI
  {
    vec3 tc = cpTri(uTriMap, vObjPos, normalize(vObjNrm), uTriScale).rgb;
    vec3 det = uTriGray > 0.5 ? vec3(dot(tc, vec3(0.2126, 0.7152, 0.0722)) / max(uTriMean, 0.02)) : tc * uTriTint;
    diffuseColor.rgb *= mix(vec3(1.0), det, uTriStrength);
  }
#endif
#ifdef CP_BASIN
  // Apenas o revestimento submerso do tanque v34. A profundidade modula a cor do fundo.
  if (vObjPos.x >= 2.92 && vObjPos.x <= 5.17 && vObjPos.z >= 5.41 && vObjPos.z <= 7.26 && vObjPos.y < 3.98) {
    vec2 p = vObjPos.xz;
    float h = clamp((3.98 - vObjPos.y) / 0.72, 0., 1.);
    float waves = sin(dot(p, vec2(10.0, 4.0)) + uTime * 0.48)
                + sin(dot(p, vec2(-5.0, 13.0)) - uTime * 0.32 + 1.2 * sin(p.x * 4.));
    float light = 1.0 - smoothstep(0.025, 0.24 + fwidth(waves), abs(waves - 0.35));
    diffuseColor.rgb *= mix(vec3(1.), vec3(0.32,0.82,0.9) * (0.88 + 0.5 * light), h);
  }
#endif`)
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
#ifdef CP_TRI
    float scanned = cpTri(uTriRough, vObjPos, normalize(vObjNrm), uTriScale).g;
    roughnessFactor = clamp(roughnessFactor * mix(0.63, 1.35, scanned) * uTriRoughMul, 0.14, 1.0);
#endif`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
#ifdef CP_WATER
  if (abs(vObjNrm.y) > 0.8) {
    vec2 p = vObjPos.xz;
    vec2 slope = 1.5 * vec2(0.037, 0.015) * cos(dot(p, vec2(13.1, 5.3)) + uTime * 0.48)
               + vec2(-0.013, 0.032) * cos(dot(p, vec2(-7.5, 19.0)) - uTime * 0.32 + 1.4)
               + vec2(0.017, 0.010) * cos(dot(p, vec2(30.1, 18.6)) + 0.9);
    normal = normalize(mat3(viewMatrix) * vec3(-slope.x, 1.0, -slope.y)) * faceDirection;
  }
#endif
#ifdef CP_TRI
  if (uTriNorStrength > 0.0) {
    vec3 cpWn = cpTriNormal(vObjPos, normalize(vObjNrm), uTriScale);
    normal = normalize((viewMatrix * vec4(cpWn, 0.0)).xyz) * faceDirection;
  }
#endif`)
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
#ifdef CP_AO
  {
    float occlusion = (1.0 - clamp(vCpAO, 0.0, 1.0)) * uAoStrength;
    reflectedLight.indirectDiffuse *= 1.0 - occlusion;
    reflectedLight.indirectSpecular *= 1.0 - 0.6 * occlusion;
  }
#endif`)
      .replace('#include <fog_fragment>', `#include <fog_fragment>
  {
    vec3 n = normalize(vObjNrm);
    vec2 pxy = vec2(vObjPos.x, -vObjPos.z);
    vec2 rv = max(cpReveal(pxy), cpReveal(pxy + vec2(n.x, -n.z) * 0.12));
    vec3 inkCol = uFillCol;
    gl_FragColor.rgb = mix(inkCol, gl_FragColor.rgb, rv.x);
    gl_FragColor.rgb = mix(gl_FragColor.rgb, uEdge, rv.y * 0.85);
    gl_FragColor.a = ${material.transparent ? 'gl_FragColor.a * mix(0.12, 1.0, rv.x)' : '1.0'};
  }`);
  };
  material.customProgramCacheKey = () => `cp2-${kind}-${tri ? 'tri' : 'plain'}-${material.transparent ? 't' : 'o'}-${fill || 'paper'}`;
  material.needsUpdate = true;
  return material;
}

/** Secção horizontal das paredes do CAD. As faces laterais escrevem o número de
 * atravessamentos no stencil e só a zona maciça recebe tinta no plano de corte. */
export function wallSection(mesh, U, order) {
  const group = new THREE.Group();
  for (const [side, op] of [[THREE.BackSide, THREE.IncrementWrapStencilOp], [THREE.FrontSide, THREE.DecrementWrapStencilOp]]) {
    const material = new THREE.MeshBasicMaterial({
      side, clippingPlanes: [U.cutPlane], colorWrite: false, depthWrite: false, depthTest: false,
      stencilWrite: true, stencilFunc: THREE.AlwaysStencilFunc,
      stencilFail: op, stencilZFail: op, stencilZPass: op,
    });
    const pass = new THREE.Mesh(mesh.geometry, material);
    pass.renderOrder = order;
    group.add(pass);
  }
  const cap = new THREE.Mesh(new THREE.PlaneGeometry(32, 32), new THREE.MeshBasicMaterial({
    color: INK, side: THREE.DoubleSide, toneMapped: false, stencilWrite: true, stencilRef: 0,
    stencilFunc: THREE.NotEqualStencilFunc, stencilZPass: THREE.KeepStencilOp,
  }));
  cap.renderOrder = order + 1;
  cap.rotation.x = -Math.PI / 2;
  cap.position.x = 5;
  cap.frustumCulled = false;
  cap.onAfterRender = (renderer) => renderer.clearStencil();
  group.add(cap);
  mesh.add(group);
  return { group, cap };
}

/** Traços com cobertura contínua em píxeis CSS.
 *
 * A largura é calculada depois da projeção, por isso não afina durante o dolly-zoom da folha.
 * Segmentos sub-píxel desaparecem ao longo de uma janela larga (0,7–3,2 px), em vez de
 * alternarem entre um píxel preto e nenhum — era a principal origem do cintilar nas plantas.
 */
export function inkLines(U, opacity, width = 1) {
  return new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, clipping: true, clippingPlanes: [U.cutPlane],
    uniforms: { ...U, uOpacity: { value: opacity }, uWidth: { value: width }, uViewport: { value: new THREE.Vector2() } },
    vertexShader: `#include <common>
#include <clipping_planes_pars_vertex>
attribute vec3 lineStart;
attribute vec3 lineEnd;
uniform vec2 uViewport;
uniform float uWidth;
varying vec3 vObjPos;
varying float vAcross;
varying float vCoverage;
void main() {
  vec4 a = modelViewMatrix * vec4(lineStart, 1.), b = modelViewMatrix * vec4(lineEnd, 1.);
  float nearZ = -projectionMatrix[3][2] / (projectionMatrix[2][2] - 1.);
  vec3 start = lineStart, end = lineEnd;
  if (a.z > nearZ && b.z > nearZ) { gl_Position = vec4(2., 2., 2., 1.); return; }
  if (a.z > nearZ) { float t = (nearZ - a.z) / (b.z - a.z); a = mix(a,b,t); start = mix(start,end,t); }
  if (b.z > nearZ) { float t = (nearZ - b.z) / (a.z - b.z); b = mix(b,a,t); end = mix(end,start,t); }
  vec4 ca = projectionMatrix * a, cb = projectionMatrix * b;
  vec2 delta = (cb.xy / cb.w - ca.xy / ca.w) * uViewport * 0.5;
  float len = length(delta);
  vec2 perp = vec2(-delta.y, delta.x) / max(len, 0.0001);
  vec4 mvPosition = mix(a, b, position.x);
  gl_Position = mix(ca, cb, position.x);
  gl_Position.xy += 2. * position.y * uWidth * perp / uViewport * gl_Position.w;
  // Arestas e superfícies partilham os mesmos vértices. Um viés em NDC, e não em metros,
  // mantém o traço à frente tanto na folha vista de muito alto como dentro das divisões.
  gl_Position.z -= 8e-5 * gl_Position.w;
  vAcross = position.y; vCoverage = smoothstep(0.7, 3.2, len);
  vObjPos = mix(start, end, position.x);
  #include <clipping_planes_vertex>
}`,
    fragmentShader: `#include <clipping_planes_pars_fragment>
${REVEAL_GLSL}
uniform float uOpacity;
varying float vAcross;
varying float vCoverage;
void main() {
  #include <clipping_planes_fragment>
  vec2 p = vec2(vObjPos.x, -vObjPos.z);
  float s = max(max(cpReveal(p + vec2(0.13, 0.)).x, cpReveal(p - vec2(0.13, 0.)).x),
                max(cpReveal(p + vec2(0., 0.13)).x, cpReveal(p - vec2(0., 0.13)).x));
  float coverage = (1.0 - smoothstep(0., 1., abs(vAcross))) * vCoverage;
  gl_FragColor = vec4(uInk, uOpacity * coverage * (1.0 - s));
}`,
    side: THREE.DoubleSide, forceSinglePass: true,
  });
}

/**
 * O mesmo que THREE.EdgesGeometry (mesma soldadura a 1e-4, mesmas arestas, pela mesma ordem), com
 * chaves numéricas: o original cria ~9 strings por triângulo e levava 3,7 s no arranque.
 */
export function edgeLines(geometry, thresholdAngle) {
  const pos = geometry.attributes.position, idx = geometry.index;
  const n = pos.count, canon = new Int32Array(n), ids = new Map();
  for (let i = 0; i < n; i++) {
    const k = `${Math.round(pos.getX(i) * 1e4)},${Math.round(pos.getY(i) * 1e4)},${Math.round(pos.getZ(i) * 1e4)}`;
    let id = ids.get(k);
    if (id === undefined) { id = ids.size; ids.set(k, id); }
    canon[i] = id;
  }
  const N = ids.size, thresholdDot = Math.cos(THREE.MathUtils.DEG2RAD * thresholdAngle);
  const edges = new Map(), e0 = [], e1 = [], eN = [], out = [];
  const count = idx ? idx.count : n, t = [0, 0, 0], h = [0, 0, 0];
  const push = (i) => out.push(pos.getX(i), pos.getY(i), pos.getZ(i));
  for (let i = 0; i < count; i += 3) {
    for (let j = 0; j < 3; j++) { t[j] = idx ? idx.getX(i + j) : i + j; h[j] = canon[t[j]]; }
    if (h[0] === h[1] || h[1] === h[2] || h[2] === h[0]) continue;
    // normal como Triangle.getNormal: (c - b) × (a - b), normalizada
    const ax = pos.getX(t[0]), ay = pos.getY(t[0]), az = pos.getZ(t[0]);
    const bx = pos.getX(t[1]), by = pos.getY(t[1]), bz = pos.getZ(t[1]);
    const ux = pos.getX(t[2]) - bx, uy = pos.getY(t[2]) - by, uz = pos.getZ(t[2]) - bz;
    const vx = ax - bx, vy = ay - by, vz = az - bz;
    let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
    const l2 = nx * nx + ny * ny + nz * nz;
    if (l2 > 0) { const s = 1 / Math.sqrt(l2); nx *= s; ny *= s; nz *= s; } else nx = ny = nz = 0;
    for (let j = 0; j < 3; j++) {
      const jn = (j + 1) % 3;
      const sib = edges.get(h[jn] * N + h[j]);
      if (sib !== undefined && sib !== -1) {
        if (nx * eN[3 * sib] + ny * eN[3 * sib + 1] + nz * eN[3 * sib + 2] <= thresholdDot) { push(t[j]); push(t[jn]); }
        edges.set(h[jn] * N + h[j], -1);
      } else if (!edges.has(h[j] * N + h[jn])) {
        edges.set(h[j] * N + h[jn], e0.length);
        e0.push(t[j]); e1.push(t[jn]); eN.push(nx, ny, nz);
      }
    }
  }
  for (const s of edges.values()) if (s !== -1) { push(e0[s]); push(e1[s]); }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(out, 3));
  return g;
}

export function inkSegments(edges, material) {
  const g = new THREE.InstancedBufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute([0,-1,0, 1,-1,0, 0,1,0, 1,1,0], 3));
  g.setIndex([0,1,2, 2,1,3]);
  const pairs = new THREE.InstancedInterleavedBuffer(edges.attributes.position.array, 6, 1);
  g.setAttribute('lineStart', new THREE.InterleavedBufferAttribute(pairs, 3, 0));
  g.setAttribute('lineEnd', new THREE.InterleavedBufferAttribute(pairs, 3, 3));
  g.instanceCount = edges.attributes.position.count / 2;
  edges.computeBoundingSphere();
  g.boundingSphere = edges.boundingSphere.clone();
  edges.dispose();
  const strokes = new THREE.Mesh(g, material);
  strokes.renderOrder = 20;
  return strokes;
}
