// O percurso completo, em coordenadas do modelo Blender (x, y no chão; z para cima; metros).
//
// O tempo do percurso conta-se em "unidades": cada segmento tem uma duração e o scroll total
// é dividido por elas. stateAt(p) é puro: o mesmo p dá sempre a mesma imagem (gravação).
//
//   intro      folha → paredes a subir → descida até à porta → hall (= checkpoint 1)
//   piso 0     quarto das crianças → WC → suite → WC da suite → regresso ao hall → escada
//   piso 1     direção A: a câmara sobe pelo vazio da escada, o piso 1 levanta-se da folha e
//              assenta sobre o piso 0; a câmara desce pelo vazio até ao topo da escada
//   piso 1     sala → cozinha → escritório → terraço, ao pôr do sol
import * as THREE from 'three';

const DEG = Math.PI / 180;
const clamp01 = (x) => Math.min(1, Math.max(0, x));
const lerp = (a, b, t) => a + (b - a) * t;
const loglerp = (a, b, t) => Math.exp(lerp(Math.log(a), Math.log(b), t));
const smooth = (a, b, x) => { const t = clamp01((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const smoother = (t) => { t = clamp01(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const easeInOut = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
const seg = (p, a, b) => clamp01((p - a) / (b - a));
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const N = (x, y, z) => new THREE.Vector3(x, y, z).normalize();
const UP = V(0, 0, 1);

export const EYE = 1.55;
const P1_FLOOR = 2.8;
const P1_EYE = P1_FLOOR + EYE;

// escada do master: 18 degraus de 0,20 m, espelho 0,1555 m, primeiro em y = -1,988
const STAIR_X = 10.35;
const treadTop = (y) => {
  const i = Math.floor((y + 1.988) / 0.2);
  if (i < 0) return 0;
  return Math.min(P1_FLOOR, 0.1555 * (i + 1));
};
// a laje do piso 1 só abre o vazio a partir de y = -0,30: antes disso a altura livre sobre
// a escada é inferior a 1,55 m (pendência do modelo, DECISION_LOG). A câmara fica sob a laje.
const stairEye = (y) => (y < -0.28 ? Math.min(2.42, treadTop(y) + EYE) : treadTop(y) + EYE);

function slerpDir(a, b, t) {
  if (t <= 0) return a.clone();
  if (t >= 1) return b.clone();
  const q = new THREE.Quaternion().setFromUnitVectors(a, b);
  const qt = new THREE.Quaternion().slerp(q, t);
  return a.clone().applyQuaternion(qt).normalize();
}
const yaw = (d, ang) => d.clone().applyAxisAngle(UP, ang).normalize();

// ---------------------------------------------------------------- paragens
// dir: para onde se olha à chegada; drift: deslocação lenta durante a pausa; sway: rotação (graus)
const STOPS = {
  hall: { pos: V(9.12, -1.72, EYE), dir: N(0.43, 0.9, -0.09), sway: 0, drift: 0 },
  quarto: { pos: V(7.55, -0.32, 1.5), dir: N(-0.52, 0.84, -0.12), sway: 10, drift: 0.22,
    caption: ['Quarto das crianças', 'Piso 0'] },
  wcQuarto: { pos: V(8.42, 2.74, 1.5), dir: N(0.8, -0.56, -0.2), sway: 5, drift: 0.08,
    caption: ['WC das crianças', 'Piso 0'] },
  suite: { pos: V(2.6, 0.22, 1.5), dir: N(0.86, 0.5, -0.1), sway: 9, drift: 0.2,
    caption: ['Suite principal', 'Piso 0'] },
  wcSuite: { pos: V(4.38, -1.72, 1.5), dir: N(-0.95, 0.24, -0.16), sway: 5, drift: 0.1,
    caption: ['WC da suite', 'Piso 0'] },
  escadaPe: { pos: V(9.45, -1.86, EYE), dir: N(0.55, 0.8, 0.22), sway: 0, drift: 0.05,
    caption: ['Escada', 'Para o piso 1 · 18 degraus'] },
  topo: { pos: V(STAIR_X, 1.42, P1_EYE), dir: N(-1, -0.05, -0.08), sway: 0, drift: 0 },
  sala: { pos: V(9.2, 1.55, P1_EYE), dir: N(-0.95, -0.22, -0.1), sway: 8, drift: 0.25,
    caption: ['Sala · jantar', 'Piso 1'] },
  cozinha: { pos: V(6.45, -0.95, P1_EYE + 0.05), dir: N(-0.84, 0.54, -0.13), sway: 8, drift: 0.25,
    caption: ['Cozinha', 'Piso 1'] },
  escritorio: { pos: V(7.7, 0.55, 4.3), dir: N(0.76, -0.62, -0.2), sway: 6, drift: 0.15,
    caption: ['Escritório', 'Piso 1'] },
  terraco: { pos: V(5.25, -3.4, P1_FLOOR + 0.36 + EYE), dir: N(-0.45, -0.87, -0.18), sway: 10, drift: 0.65,
    caption: ['Terraço', 'Piso 1 · piscina'] },
};
for (const s of Object.values(STOPS)) {
  const a = (s.sway * DEG) / 2;
  s.dirIn = yaw(s.dir, -a);
  s.dirOut = yaw(s.dir, a);
  s.posOut = s.pos.clone().add(V(s.dir.x, s.dir.y, 0).normalize().multiplyScalar(s.drift));
}

// ---------------------------------------------------------------- pernas (caminhar entre paragens)
// via: pontos de passagem (portas). reveals: [piso, id, t0, t1] em tempo local da perna.
function leg(from, to, via, dur, reveals = [], opts = {}) {
  const A = STOPS[from], B = STOPS[to];
  const pts = [A.posOut, ...via.map((v) => V(...v)), B.pos];
  const curve = new THREE.CatmullRomCurve3(pts, false, 'centripetal', 0.5);
  curve.arcLengthDivisions = 600;
  return { kind: 'leg', from, to, A, B, curve, dur, reveals, opts };
}
function hold(at, dur) { return { kind: 'hold', at, S: STOPS[at], dur }; }

// subir a escada: pontos ao longo do eixo do lanço, olhos 1,55 m acima de cada cobertor
const climbVia = [];
for (const y of [-1.55, -1.2, -0.85, -0.5]) climbVia.push([STAIR_X, y, stairEye(y)]);

// fim da subida: já dentro do vazio da laje (y > -0,30), logo abaixo do seu topo (2,80 m)
const STAIR_MID = V(STAIR_X, -0.12, 2.74);
const CLIMB_DIR = N(0, 0.98, 0.2);

export function buildJourney() {
  const segs = [];
  segs.push({ kind: 'intro', dur: 10 });
  segs.push(leg('hall', 'quarto', [[8.95, -1.63, EYE], [7.75, -1.63, EYE], [7.55, -1.25, EYE]], 3.0,
    [['P0', 2, 0.0, 0.55], ['P0', 3, 0.45, 1.0]]));
  segs.push(hold('quarto', 1.6));
  segs.push(leg('quarto', 'wcQuarto', [[7.5, 1.0, 1.52], [7.62, 2.45, 1.52], [7.95, 2.62, 1.5]], 2.4,
    [['P0', 4, 0.45, 1.0]]));
  segs.push(hold('wcQuarto', 1.1));
  segs.push(leg('wcQuarto', 'suite', [[7.7, 2.6, 1.52], [7.45, 1.2, 1.52], [7.55, -0.55, EYE], [7.55, -1.3, EYE],
    [7.1, -1.63, EYE], [5.2, -1.63, EYE], [4.58, -1.35, EYE], [4.55, -0.8, EYE], [4.0, -0.22, 1.52], [3.25, 0.02, 1.5]], 4.8,
  [['P0', 5, 0.62, 1.0], ['P0', 7, 0.75, 1.0]]));
  segs.push(hold('suite', 1.6));
  segs.push(leg('suite', 'wcSuite', [[3.4, 0.0, 1.52], [4.3, -0.3, 1.52], [4.55, -0.85, 1.52], [4.5, -1.45, 1.5]], 2.6, [['P0', 6, 0.45, 1.0]]));
  segs.push(hold('wcSuite', 1.1));
  segs.push(leg('wcSuite', 'escadaPe', [[4.9, -1.63, EYE], [7.0, -1.63, EYE], [8.8, -1.66, EYE]], 3.0));
  segs.push(hold('escadaPe', 0.8));
  // subida até meio do lanço
  {
    const A = STOPS.escadaPe;
    const pts = [A.posOut, V(9.95, -1.82, 1.62), ...climbVia.map((v) => V(...v)), STAIR_MID];
    const curve = new THREE.CatmullRomCurve3(pts, false, 'centripetal', 0.5);
    curve.arcLengthDivisions = 600;
    segs.push({ kind: 'climb', curve, A, dur: 2.2 });
  }
  // direção A: o piso 1 assenta sobre o piso 0
  segs.push({ kind: 'rise', dur: 2.0 });
  segs.push({ kind: 'overview', dur: 2.0 });
  segs.push({ kind: 'lift', dur: 3.4 });
  segs.push({ kind: 'grow', dur: 1.6 });
  segs.push({ kind: 'descend', dur: 2.6 });
  // piso 1
  segs.push(leg('topo', 'sala', [[9.9, 1.48, P1_EYE]], 1.6, [['P1', 1, 0.0, 1.0]], { roof: true }));
  segs.push(hold('sala', 1.6));
  segs.push(leg('sala', 'cozinha', [[8.1, 1.0, P1_EYE], [7.0, -0.45, P1_EYE]], 2.4, [['P1', 2, 0.3, 1.0]]));
  segs.push(hold('cozinha', 1.6));
  segs.push(leg('cozinha', 'escritorio', [[6.75, -0.45, P1_EYE], [7.2, 0.25, 4.32]], 2.4, [['P1', 3, 0.35, 1.0]]));
  segs.push(hold('escritorio', 1.6));
  segs.push(leg('escritorio', 'terraco', [[7.0, -0.55, P1_EYE], [6.05, -1.2, P1_EYE],
    [6.05, -1.7, P1_EYE + 0.12], [6.05, -1.96, P1_EYE + 0.24], [6.0, -2.3, P1_EYE + 0.36], [5.6, -2.95, P1_EYE + 0.36]], 3.8,
  [['P1', 5, 0.42, 1.0]]));
  segs.push(hold('terraco', 3.4));

  let u = 0;
  for (const s of segs) { s.u0 = u; u += s.dur; s.u1 = u; }
  const total = u;

  // calendário global de varrimentos e legendas
  const reveals = [];
  const captions = [];
  for (const s of segs) {
    if (s.kind === 'leg') for (const [fl, id, t0, t1] of s.reveals) reveals.push({ fl, id, u0: lerp(s.u0, s.u1, t0), u1: lerp(s.u0, s.u1, t1) });
    if (s.kind === 'hold' && s.S.caption) captions.push({ text: s.S.caption, u0: s.u0 - 0.25, u1: s.u1 + (s.at === 'escadaPe' ? 2.4 : 0.15) });
  }
  const find = (k) => segs.find((s) => s.kind === k);
  const sRise = find('rise'), sOver = find('overview'), sLift = find('lift'), sGrow = find('grow'), sDesc = find('descend');
  const sSalaLeg = segs.find((s) => s.kind === 'leg' && s.to === 'sala');
  const sTerrLeg = segs.find((s) => s.kind === 'leg' && s.to === 'terraco');
  captions.unshift({ text: ['Hall', 'Entrada · piso 0'], u0: 9.0, u1: segs[1].u0 + 0.6 });
  reveals.push({ fl: 'P0', id: 1, u0: 8.0, u1: 9.7 }); // o hall, varrido na introdução, fica
  captions.push({ text: ['Piso 1', 'A planta assenta a +2,80 m'], u0: sLift.u0 + 0.4, u1: sGrow.u1 - 0.2 });

  const climbEndDir = CLIMB_DIR.clone();
  return { segs, total, reveals, captions, marks: { sRise, sOver, sLift, sGrow, sDesc, sSalaLeg, sTerrLeg, climbEndDir } };
}

// ---------------------------------------------------------------- estado
function introState(p, plan, aspect, out) {
  // = checkpoint 1, aprovado: folha → aproximação → paredes → dolly-zoom até à porta → hall
  const [x0, y0, x1, y1] = plan.sheet.bounds;
  const S = { cx: (x0 + x1) / 2, cy: (y0 + y1) / 2, vh: Math.max((y1 - y0) * 1.07, ((x1 - x0) * 1.07) / aspect) };
  const F0 = { cx: 6.25, cy: 0.55, vh: Math.max(9.4, 13.6 / aspect) };
  const DOOR = { x: 9.21, y: -2.27 };
  out.hint = 1 - seg(p, 0, 0.04);
  const a = easeInOut(seg(p, 0.08, 0.34));
  const cx = lerp(S.cx, F0.cx, a), cy = lerp(S.cy, F0.cy, a);
  let vh = loglerp(S.vh, F0.vh, a);
  out.cut0 = lerp(1.2, 2.4, easeInOut(seg(p, 0.12, 0.34)));
  out.overlay = 1 - smooth(0.36, 0.47, p);
  const s = seg(p, 0.34, 0.72);
  const sTarget = smooth(0.0, 0.8, s), sFrame = smooth(0.0, 0.78, s), sFov = smooth(0.05, 0.86, s), sPitch = smooth(0.42, 1.0, s);
  const T = V(lerp(cx, DOOR.x, sTarget), lerp(cy, DOOR.y, sTarget), lerp(0, 1.4, sTarget));
  vh = loglerp(vh, 3.2, sFrame);
  out.fov = loglerp(1.6, 58, sFov);
  const pitch = lerp(-89.9, -4, sPitch) * DEG;
  const dist = vh / (2 * Math.tan((out.fov * DEG) / 2));
  let dir = V(0, Math.cos(pitch), Math.sin(pitch));
  let pos = T.clone().sub(dir.clone().multiplyScalar(dist));
  const w = easeInOut(seg(p, 0.72, 0.84));
  const h = easeInOut(seg(p, 0.82, 1.0));
  if (p > 0.72) {
    pos = pos.clone().lerp(V(DOOR.x, -1.98, EYE), w).lerp(STOPS.hall.pos, h);
    dir = V(0, 0.9976, -0.07).normalize().lerp(STOPS.hall.dir, h).normalize();
  }
  out.pos = pos;
  out.dir = dir;
  out.up = V(0, 1, 0).lerp(V(0, 0, 1), smooth(0.2, 0.9, sPitch)).normalize();
  if (pos.z < 2.33 && s > 0.5) out.cut0 = 1e4;
  const eye = smooth(0.55, 0.95, s);
  out.fogNear = lerp(1e5, 7, eye);
  out.fogFar = lerp(2e5, 48, eye);
}

function legState(sg, t, out) {
  const { A, B, curve } = sg;
  const e = smoother(t);
  out.pos = curve.getPointAt(e);
  const tan = curve.getTangentAt(Math.min(0.999, Math.max(0.001, e))).clone();
  tan.z *= 0.35; // olhar para a frente, não para os pés
  tan.normalize();
  if (t < 0.5) out.dir = slerpDir(A.dirOut, tan, smooth(0.0, 0.38, t));
  else out.dir = slerpDir(tan, B.dirIn, smooth(0.62, 1.0, t));
  out.fov = 58;
}

function holdState(sg, t, out) {
  const S = sg.S;
  const e = smooth(0, 1, t);
  out.pos = S.pos.clone().lerp(S.posOut, e);
  out.dir = slerpDir(S.dirIn, S.dirOut, e);
  out.fov = 58;
}

const OVER_POS = V(8.5, -19.5, 18.0), OVER_LOOK = V(0.2, -1.6, 0.0);

export function stateAt(J, p, plan, aspect) {
  const u = clamp01(p) * J.total;
  const out = {
    u, fov: 60, cut0: 1e4, cut1: 1.2, overlay: 0, overlayP1: 0, hint: 0,
    p1Offset: V(...plan.p1_sheet_offset), ceiling0: true, shadowCatcher: 0,
    fogNear: 7, fogFar: 48, sky: 0, sunset: 0, up: V(0, 0, 1),
    reveal: { P0: new Array(8).fill(0), P1: new Array(8).fill(0) }, caption: null, captionOpacity: 0,
  };
  // varrimentos já feitos ficam feitos
  for (const r of J.reveals) out.reveal[r.fl][r.id] = Math.max(out.reveal[r.fl][r.id], smooth(r.u0, r.u1, u));
  for (const c of J.captions) {
    const o = Math.min(smooth(c.u0, c.u0 + 0.35, u), 1 - smooth(c.u1 - 0.35, c.u1, u));
    if (o > out.captionOpacity) { out.captionOpacity = o; out.caption = c.text; }
  }

  const sg = J.segs.find((s) => u < s.u1) || J.segs[J.segs.length - 1];
  const t = clamp01((u - sg.u0) / sg.dur);
  const M = J.marks;

  if (sg.kind === 'intro') {
    introState(t, plan, aspect, out);
    out.reveal.P0[1] = smooth(0.80, 0.97, t);
  } else if (sg.kind === 'leg') {
    legState(sg, t, out);
  } else if (sg.kind === 'hold') {
    holdState(sg, t, out);
  } else if (sg.kind === 'climb') {
    const e = smoother(t);
    out.pos = sg.curve.getPointAt(e);
    const tan = sg.curve.getTangentAt(Math.min(0.999, Math.max(0.001, e))).normalize();
    // olhar sempre escada acima (a tangente vira para a parede ao entrar no lanço)
    out.dir = slerpDir(sg.A.dirOut, CLIMB_DIR, smooth(0, 0.55, t));
    out.fov = 58;
  } else if (sg.kind === 'rise') {
    // pelo vazio da escada acima da laje, a olhar para baixo
    const e = smoother(t);
    out.pos = STAIR_MID.clone().lerp(V(STAIR_X, 0.05, 10.5), e);
    const look = V(6.5, 0.6, 0).sub(out.pos).normalize();
    out.dir = slerpDir(M.climbEndDir, look, smooth(0.0, 0.42, t));
    out.fov = lerp(58, 48, e);
  } else if (sg.kind === 'overview' || sg.kind === 'lift') {
    const e = sg.kind === 'overview' ? smoother(t) : 1;
    const start = V(STAIR_X, 0.05, 10.5);
    const pos = start.clone().lerp(OVER_POS, e);
    if (sg.kind === 'lift') pos.add(V(-0.8 * smooth(0, 1, t), 0.6 * smooth(0, 1, t), -0.6 * smooth(0, 1, t)));
    out.pos = pos;
    const lookA = V(6.5, 0.6, 0);
    const look = lookA.clone().lerp(OVER_LOOK, e);
    out.dir = look.sub(pos).normalize();
    out.fov = loglerp(48, 32, e);
  } else if (sg.kind === 'grow') {
    const e = smoother(t);
    out.pos = OVER_POS.clone().add(V(-0.8, 0.6, -0.6)).lerp(V(12.2, -7.5, 12.5), e);
    const look = OVER_LOOK.clone().lerp(V(8.2, 1.2, 3.0), e);
    out.dir = look.sub(out.pos).normalize();
    out.fov = lerp(32, 40, e);
  } else if (sg.kind === 'descend') {
    const e = smoother(t);
    const c = new THREE.CatmullRomCurve3([V(12.2, -7.5, 12.5), V(11.0, -1.8, 9.2), V(10.45, 0.9, 6.6), STOPS.topo.pos], false, 'centripetal');
    out.pos = c.getPointAt(e);
    const lookStart = V(8.2, 1.2, 3.0).sub(V(12.2, -7.5, 12.5)).normalize();
    out.dir = slerpDir(lookStart, STOPS.topo.dir, smooth(0.35, 1.0, t));
    out.fov = lerp(40, 58, smooth(0.2, 1, t));
  }

  // ---- direção A: o piso 1 sai da folha e assenta sobre o piso 0
  const sheetOff = V(...plan.p1_sheet_offset);
  if (u >= M.sLift.u0) {
    const t2 = clamp01((u - M.sLift.u0) / M.sLift.dur);
    // sobe 4,2 m acima da folha, desliza e pousa: z final = 0 (piso 1 a +2,80 m)
    const zUp = smooth(0.0, 0.32, t2) * 4.2 - smooth(0.7, 1.0, t2) * (4.2 + sheetOff.z);
    const slide = smooth(0.22, 0.78, t2);
    out.p1Offset = V(lerp(sheetOff.x, 0, slide), lerp(sheetOff.y, 0, slide), sheetOff.z + zUp);
    if (t2 >= 1) out.p1Offset.set(0, 0, 0);
  }
  // corte do piso 1 em coordenadas do mundo: chão do piso 1 + altura local
  const p1Floor = P1_FLOOR + out.p1Offset.z;
  let cutLocal = 1.2;
  // paredes até 1,85 m: o teto inclinado do piso 1 desce a 1,90 m e taparia a vista de cima
  if (u >= M.sGrow.u0) cutLocal = lerp(1.2, 1.85, smooth(M.sGrow.u0, M.sGrow.u1, u));
  if (u >= M.sSalaLeg.u0) cutLocal = lerp(1.85, 9.0, smooth(M.sSalaLeg.u0, M.sSalaLeg.u0 + 1.2, u));
  out.cut1 = u >= M.sSalaLeg.u0 + 1.2 ? 1e4 : p1Floor + cutLocal;

  // piso 0 visto de cima durante o interlúdio: tampa aberta acima do teto
  if (u >= M.sRise.u0 && u < M.sSalaLeg.u0) {
    if (out.pos.z > 2.84) { out.cut0 = 2.45; out.ceiling0 = false; }
  }
  if (u >= M.sLift.u1) out.ceiling0 = false; // a laje do piso 1 já lá está
  // cotas do piso 1 viajam com a planta enquanto voa
  out.overlayP1 = Math.min(smooth(M.sOver.u0 + 0.4, M.sOver.u1, u), 1 - smooth(M.sLift.u0 + 0.6 * M.sLift.dur, M.sLift.u1 - 0.2, u));
  out.shadowCatcher = Math.min(smooth(M.sRise.u0 + 0.8, M.sOver.u1, u), 1 - smooth(M.sDesc.u0, M.sDesc.u1, u)) * 0.38;
  // nevoeiro e céu
  if (u >= M.sRise.u0 && u < M.sDesc.u1) {
    const away = Math.min(smooth(M.sRise.u0, M.sRise.u1, u), 1 - smooth(M.sDesc.u0 + 0.6, M.sDesc.u1, u));
    out.fogNear = lerp(7, 1e4, away);
    out.fogFar = lerp(48, 2e4, away);
  }
  out.sunset = smooth(M.sLift.u0, M.sDesc.u1, u);
  out.sky = Math.max(smooth(M.sDesc.u0, M.sSalaLeg.u1, u) * 0.45, smooth(M.sTerrLeg.u0, M.sTerrLeg.u1, u));
  if (u > M.sTerrLeg.u0) { out.fogNear = lerp(7, 14, out.sky); out.fogFar = lerp(48, 140, out.sky); }
  if (sg.kind !== 'intro') out.up = V(0, 0, 1);
  return out;
}
