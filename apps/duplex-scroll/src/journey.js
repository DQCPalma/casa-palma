// O percurso completo, em coordenadas do modelo Blender (x, y no chão; z para cima; metros).
//
// O tempo do percurso conta-se em "unidades": cada segmento tem uma duração e o scroll total
// é dividido por elas. stateAt(p) é puro: o mesmo p dá sempre a mesma imagem (gravação).
//
//   intro      folha → paredes a subir → descida até à porta → hall (= checkpoint 1)
//   piso 0     quarto das crianças → WC → suite → WC da suite → regresso ao hall → escada
//   piso 1     direção A: a câmara sobe pelo vazio da escada, o piso 1 levanta-se da folha e
//              assenta sobre o piso 0; a câmara desce pelo vazio até ao topo da escada
//   piso 1     sala e cozinha → cozinha → WC social → escritório → terraço, ao pôr do sol
import * as THREE from 'three';

const DEG = Math.PI / 180;
const clamp01 = (x) => Math.min(1, Math.max(0, x));
const lerp = (a, b, t) => a + (b - a) * t;
const loglerp = (a, b, t) => Math.exp(lerp(Math.log(a), Math.log(b), t));
const smooth = (a, b, x) => { const t = clamp01((x - a) / (b - a)); return t * t * (3 - 2 * t); };
// limitado: perto de 1 o arredondamento dava 1,0000000000000002 e a curva devolvia NaN (frame perdido)
const smoother = (t) => { t = clamp01(t); return clamp01(t * t * t * (t * (t * 6 - 15) + 10)); };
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
// dir: para onde se olha à chegada; drift: deslocação lenta durante a pausa; sway: rotação
// (graus) durante a pausa; pan: [de, para] substitui o sway por uma panorâmica explícita.
const T_EYE = P1_FLOOR + 0.36 + EYE; // terraço: +0,36 m sobre o piso 1
const STOPS = {
  hall: { pos: V(9.12, -1.72, EYE), dir: N(0.43, 0.9, -0.09), sway: 0, drift: 0 },
  quarto: { pos: V(7.55, -0.32, 1.5), dir: N(-0.52, 0.84, -0.12), sway: 12, drift: 0.25,
    caption: ['Quarto das crianças', 'Piso 0'] },
  // primeiro o lado da janela (fachada norte), depois o resto do WC
  wcQuarto: { pos: V(8.45, 2.72, 1.5), pan: [N(0.33, 0.93, -0.1), N(0.82, -0.52, -0.2)], drift: 0.1,
    caption: ['WC das crianças', 'Piso 0'] },
  // primeiro a parede em frente à cama (TV, a poente), depois rodar para a cama e a cabeceira
  suiteTV: { pos: V(4.25, 0.42, 1.5), dir: N(-0.97, 0.22, -0.08), sway: 8, drift: 0.15,
    caption: ['Suite principal', 'Piso 0'], captionUntil: 'suite' },
  suite: { pos: V(2.6, 0.32, 1.5), dir: N(0.86, 0.5, -0.1), sway: 10, drift: 0.22 },
  wcSuite: { pos: V(4.38, -1.72, 1.5), dir: N(-0.95, 0.24, -0.16), sway: 6, drift: 0.12,
    caption: ['WC da suite', 'Piso 0'] },
  // último degrau, encostado à parede direita (nascente), a olhar a saída a norte do móvel da TV
  topo: { pos: V(10.6, 1.4, P1_EYE), dir: N(-0.36, 0.93, -0.06), sway: 0, drift: 0 },
  // open space: sala e cozinha vistas e reveladas de uma vez
  salaCozinha: { pos: V(9.25, 3.35, P1_EYE), dir: N(-0.94, -0.34, -0.1), sway: 16, drift: 0.4,
    caption: ['Sala · cozinha', 'Piso 1 · open space'] },
  cozinha: { pos: V(6.3, 0.55, P1_EYE), dir: N(-0.92, 0.39, -0.14), sway: 12, drift: 0.3,
    caption: ['Cozinha', 'Piso 1'] },
  wcSocial: { pos: V(4.6, -0.95, P1_EYE), dir: N(-0.93, -0.28, -0.18), sway: 6, drift: 0.12,
    caption: ['WC social', 'Piso 1'] },
  escritorio: { pos: V(7.7, 0.55, 4.3), dir: N(0.76, -0.62, -0.2), sway: 8, drift: 0.18,
    caption: ['Escritório', 'Piso 1'] },
  terracoL: { pos: V(5.55, -2.95, T_EYE), dir: N(0.84, -0.5, -0.2), sway: 0, drift: 0,
    caption: ['Terraço', 'Banco em L'] },
  grelhador: { pos: V(4.55, -3.75, T_EYE), dir: N(-0.86, 0.47, -0.22), sway: 0, drift: 0,
    caption: ['Terraço', 'Bancada do grelhador'] },
  // fim: da plataforma da piscina, a piscina, o terraço e o interior do piso 1 ao fundo
  // (mais alto e recuado do que na revisão 2: a espreguiçadeira sai do primeiro plano)
  final: { pos: V(2.45, -7.6, 5.5), dir: N(0.5, 0.86, -0.25), sway: 0, drift: 0, fov: 62,
    caption: ['Terraço', 'Piscina e sala do piso 1'] },
};
for (const s of Object.values(STOPS)) {
  if (s.pan) {
    [s.dirIn, s.dirOut] = s.pan;
    s.dir = s.pan[0];
  } else {
    const a = (s.sway * DEG) / 2;
    s.dirIn = yaw(s.dir, -a);
    s.dirOut = yaw(s.dir, a);
  }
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
for (const y of [-1.55, -1.2, -0.85, -0.5]) climbVia.push([STAIR_X, y, Math.min(2.4, stairEye(y))]);

// fim da subida: já dentro do vazio da laje (y > -0,30), logo abaixo do seu topo (2,80 m).
// A câmara passa a aresta da laje por baixo (2,40 m) e só sobe depois: antes atravessava-a.
const STAIR_MID = V(STAIR_X, -0.06, 2.74);
const CLIMB_DIR = N(0, 0.98, 0.2);
const RISE_TOP = V(STAIR_X, 0.05, 10.5);
const RISE_LOOK = V(6.5, 0.6, 0);
const STAIR_RAMP = 0.13;
const INTRO = 13; // a introdução aprovada no checkpoint 1, ~30 % mais lenta

function stairLeg() {
  const points = [
    STOPS.wcSuite.posOut, V(4.9, -1.63, EYE), V(7, -1.63, EYE), V(8.3, -1.6, EYE),
    V(8.95, -1.55, EYE), V(9.45, -1.86, EYE), V(9.95, -1.82, 1.62),
    ...climbVia.map((p) => V(...p)), V(STAIR_X, -0.24, 2.4), STAIR_MID,
    V(STAIR_X, 0.02, 3.22), V(STAIR_X, 0.05, 4.1), RISE_TOP,
  ];
  const curve = new THREE.CatmullRomCurve3(points, false, 'centripetal');
  const samplesPerSpan = 80;
  curve.arcLengthDivisions = (points.length - 1) * samplesPerSpan;
  const lengths = curve.getLengths();
  const length = lengths.at(-1);
  return { kind: 'stairs', curve, dur: 9.4, foot: lengths[5 * samplesPerSpan] / length,
    shaft: lengths[points.indexOf(STAIR_MID) * samplesPerSpan] / length };
}

function stairState(sg, t, out) {
  // Velocidade de marcha constante entre duas rampas curtas. A passagem da escada ao vazio
  // usa a mesma curva e o mesmo relógio, por isso não há travagem ao pé do lanço nem na laje.
  const ramp = STAIR_RAMP;
  const distance = t < ramp ? t * t / (2 * ramp) : t > 1 - ramp
    ? 1 - ramp - (1 - t) ** 2 / (2 * ramp) : t - ramp / 2;
  const e = clamp01(distance / (1 - ramp));
  out.pos = sg.curve.getPointAt(e);
  const aim = V(STAIR_X, -0.85, 1.7).sub(out.pos).normalize();
  const approach = slerpDir(STOPS.wcSuite.dirOut, aim, smooth(0, sg.foot * 0.77, e));
  const climb = slerpDir(approach, CLIMB_DIR, smooth(sg.foot * 0.80, sg.shaft - 0.04, e));
  const rise = smooth(sg.shaft - 0.035, sg.shaft + 0.112, e);
  out.dir = slerpDir(climb, RISE_LOOK.clone().sub(out.pos).normalize(), rise);
  out.fov = lerp(58, 48, rise);
}

export function buildJourney() {
  const segs = [];
  segs.push({ kind: 'intro', dur: INTRO });
  // ---- piso 0
  segs.push(leg('hall', 'quarto', [[8.95, -1.63, EYE], [7.75, -1.63, EYE], [7.55, -1.25, EYE]], 3.9,
    [['P0', 2, 0.0, 0.55], ['P0', 3, 0.45, 1.0]]));
  segs.push(hold('quarto', 2.2));
  // pela parede norte: a planta da prateleira (x 7,73-7,93, y 2,40-2,56, a 1,5 m) fica a 0,2 m
  segs.push(leg('quarto', 'wcQuarto', [[7.5, 1.0, 1.52], [7.5, 2.4, 1.52], [7.72, 2.78, 1.5], [8.1, 2.77, 1.5]], 3.0,
    [['P0', 4, 0.45, 1.0]]));
  segs.push(hold('wcQuarto', 2.6));
  segs.push(leg('wcQuarto', 'suiteTV', [[7.9, 2.8, 1.52], [7.55, 2.76, 1.52], [7.42, 2.3, 1.52], [7.45, 1.2, 1.52], [7.55, -0.55, EYE], [7.55, -1.3, EYE],
    [7.1, -1.63, EYE], [5.2, -1.63, EYE], [4.58, -1.35, EYE], [4.55, -0.75, EYE], [4.45, -0.1, 1.52]], 5.8,
  [['P0', 5, 0.7, 1.0], ['P0', 7, 0.8, 1.0]]));
  segs.push(hold('suiteTV', 1.8));
  segs.push(leg('suiteTV', 'suite', [[3.35, 0.4, 1.5]], 2.4));
  segs.push(hold('suite', 2.0));
  segs.push(leg('suite', 'wcSuite', [[3.4, 0.4, 1.52], [4.4, 0.1, 1.52], [4.55, -0.85, 1.52], [4.5, -1.45, 1.5]], 3.2,
    [['P0', 6, 0.45, 1.0]]));
  segs.push(hold('wcSuite', 1.6));
  // Do corredor ao vazio da laje em movimento contínuo.
  const stairs = stairLeg();
  segs.push(stairs);
  // ---- direção A: o piso 1 assenta sobre o piso 0
  segs.push({ kind: 'overview', dur: 2.6 });
  segs.push({ kind: 'lift', dur: 4.2 });
  segs.push({ kind: 'grow', dur: 2.0 });
  segs.push({ kind: 'descend', dur: 3.2 });
  // ---- piso 1 (open space): do último degrau, a norte do móvel da TV, sala e cozinha de uma vez
  segs.push(leg('topo', 'salaCozinha', [[10.55, 2.4, P1_EYE], [10.35, 3.3, P1_EYE]], 3.0, [['P1', 1, 0.05, 1.0]]));
  segs.push(hold('salaCozinha', 2.6));
  segs.push(leg('salaCozinha', 'cozinha', [[8.0, 2.45, P1_EYE], [7.0, 1.25, P1_EYE]], 3.0));
  segs.push(hold('cozinha', 2.2));
  segs.push(leg('cozinha', 'wcSocial', [[5.6, -0.3, P1_EYE]], 2.6, [['P1', 4, 0.4, 1.0]]));
  segs.push(hold('wcSocial', 1.6));
  segs.push(leg('wcSocial', 'escritorio', [[5.8, -0.7, P1_EYE], [7.0, 0.0, 4.32]], 3.0, [['P1', 3, 0.35, 1.0]]));
  segs.push(hold('escritorio', 2.0));
  // ---- terraço, mais devagar: banco em L, cozinha exterior, piscina e o fecho
  // a cobertura inclinada desce a 4,70 m no beiral (y -2,38): a câmara passa-o a 4,56 m e só
  // depois sobe à altura dos olhos do terraço (antes atravessava a cobertura na porta)
  segs.push(leg('escritorio', 'terracoL', [[7.0, -0.55, P1_EYE], [6.05, -1.2, P1_EYE],
    [6.05, -1.7, P1_EYE + 0.1], [6.05, -1.96, P1_EYE + 0.18], [6.0, -2.3, 4.56], [5.85, -2.55, 4.62]], 4.8,
  [['P1', 5, 0.4, 1.0]]));
  segs.push(hold('terracoL', 2.6));
  segs.push(leg('terracoL', 'grelhador', [[5.0, -3.4, T_EYE]], 4.8, [], { turn: -1 }));
  segs.push(hold('grelhador', 2.6));
  segs.push(leg('grelhador', 'final', [[4.65, -4.25, T_EYE], [3.4, -4.75, T_EYE],
    [2.35, -5.3, 5.04], [2.2, -6.4, 5.18]], 9.2, [], { turn: 1, dip: 0.22 }));
  segs.push(hold('final', 2.4));

  let u = 0;
  for (const s of segs) { s.u0 = u; u += s.dur; s.u1 = u; }
  const total = u;

  // calendário global de varrimentos e legendas
  const reveals = [];
  const captions = [];
  for (const s of segs) {
    if (s.kind === 'leg') for (const [fl, id, t0, t1] of s.reveals) reveals.push({ fl, id, u0: lerp(s.u0, s.u1, t0), u1: lerp(s.u0, s.u1, t1) });
    if (s.kind === 'hold' && s.S.caption) {
      let u1 = s.u1 + 0.15;
      if (s.S.captionUntil) u1 = segs.find((x) => x.kind === 'hold' && x.at === s.S.captionUntil).u1 + 0.15;
      captions.push({ text: s.S.caption, u0: s.u0 - 0.25, u1 });
    }
  }
  const find = (k) => segs.find((s) => s.kind === k);
  const stairTime = (fraction) => stairs.u0 + (fraction * (1 - STAIR_RAMP) + STAIR_RAMP / 2) * stairs.dur;
  const sRise = { u0: stairTime(stairs.shaft), u1: stairs.u1 };
  const sOver = find('overview'), sLift = find('lift'), sGrow = find('grow'), sDesc = find('descend');
  const sSalaLeg = segs.find((s) => s.kind === 'leg' && s.to === 'salaCozinha');
  const sTerrLeg = segs.find((s) => s.kind === 'leg' && s.to === 'terracoL');
  captions.unshift({ text: ['Hall', 'Entrada · piso 0'], u0: 0.9 * INTRO, u1: segs[1].u0 + 0.6 });
  captions.push({ text: ['Escada', 'Para o piso 1'], u0: stairTime(stairs.foot) - 0.45, u1: sRise.u0 + 0.55 });
  reveals.push({ fl: 'P0', id: 1, u0: 0.8 * INTRO, u1: 0.97 * INTRO }); // o hall, varrido na introdução, fica
  captions.push({ text: ['Piso 1', 'A planta assenta a +2,80 m'], u0: sLift.u0 + 0.4, u1: sGrow.u1 - 0.2 });

  return { segs, total, reveals, captions, marks: { sRise, sOver, sLift, sGrow, sDesc, sSalaLeg, sTerrLeg } };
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
  const { A, B, curve, opts } = sg;
  const e = smoother(t);
  out.pos = curve.getPointAt(e);
  if (opts.turn) {
    const a = Math.atan2(A.dirOut.y, A.dirOut.x), b = Math.atan2(B.dirIn.y, B.dirIn.x);
    const arc = opts.turn * THREE.MathUtils.euclideanModulo(opts.turn * (b - a), 2 * Math.PI);
    // Rampas curtas nas pontas mantêm uma velocidade de leitura regular na passagem pela água.
    const ramp = 0.16;
    const q = t < ramp ? t * t / (2 * ramp) : t > 1 - ramp
      ? (1 - ramp) - (1 - t) ** 2 / (2 * ramp) : t - ramp / 2;
    const f = q / (1 - ramp);
    const heading = a + arc * f;
    const pitch = lerp(Math.asin(A.dirOut.z), Math.asin(B.dirIn.z), f) - (opts.dip || 0) * Math.sin(f * Math.PI) ** 2;
    out.dir = V(Math.cos(heading) * Math.cos(pitch), Math.sin(heading) * Math.cos(pitch), Math.sin(pitch));
    out.fov = lerp(A.fov ?? 58, B.fov ?? 58, smooth(0.18, 0.92, t));
    return;
  }
  let dir = opts.lookTarget?.clone().sub(out.pos).normalize() ?? opts.lookDirection;
  if (!dir) {
    // Olhar 1,1 m à frente no caminho para antecipar as esquinas.
    dir = curve.getPointAt(Math.min(1, e + 1.1 / Math.max(1, curve.getLength()))).sub(out.pos);
    if (dir.lengthSq() < 1e-6) dir = curve.getTangentAt(Math.min(0.999, Math.max(0.001, e)));
    dir.z *= 0.35;
    dir.normalize();
  }
  if (t < 0.5) out.dir = slerpDir(A.dirOut, dir, smooth(0.0, 0.38, t));
  else out.dir = slerpDir(dir, B.dirIn, smooth(0.62, 1.0, t));
  out.fov = lerp(A.fov ?? 58, B.fov ?? 58, smooth(0.62, 1, t));
}

function holdState(sg, t, out) {
  const S = sg.S;
  const e = smooth(0, 1, t);
  out.pos = S.pos.clone().lerp(S.posOut, e);
  out.dir = slerpDir(S.dirIn, S.dirOut, e);
  out.fov = S.fov ?? 58;
}

const OVER_POS = V(8.5, -19.5, 18.0), OVER_LOOK = V(0.2, -1.6, 0.0);

export function stateAt(J, p, plan, aspect) {
  const u = clamp01(p) * J.total;
  const out = {
    u, fov: 60, cut0: 1e4, cut1: 1.2, overlay: 0, overlayP1: 0, hint: 0,
    p1Offset: V(...plan.p1_sheet_offset), ceiling0: true, shadowCatcher: 0,
    fogNear: 7, fogFar: 48, sky: 0, upperLight: 0, outdoor: 0, up: V(0, 0, 1),
    reveal: { P0: new Array(8).fill(0), P1: new Array(8).fill(0) }, caption: null, captionOpacity: 0,
    hideP0: false,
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
  } else if (sg.kind === 'stairs') {
    stairState(sg, t, out);
  } else if (sg.kind === 'overview' || sg.kind === 'lift') {
    const e = sg.kind === 'overview' ? smoother(t) : 1;
    const pos = RISE_TOP.clone().lerp(OVER_POS, e);
    if (sg.kind === 'lift') pos.add(V(-0.8 * smooth(0, 1, t), 0.6 * smooth(0, 1, t), -0.6 * smooth(0, 1, t)));
    out.pos = pos;
    const look = RISE_LOOK.clone().lerp(OVER_LOOK, e);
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
  // já no piso 1: o piso 0 fica por baixo da laje e não se vê (comparado píxel a píxel em todo
  // o percurso do piso 1); deixa de ser desenhado, o que poupa 2 a 8 ms por frame em 4K
  out.hideP0 = u >= M.sDesc.u1;
  // cotas do piso 1 viajam com a planta enquanto voa
  out.overlayP1 = Math.min(smooth(M.sOver.u0 + 0.4, M.sOver.u1, u), 1 - smooth(M.sLift.u0 + 0.6 * M.sLift.dur, M.sLift.u1 - 0.2, u));
  out.shadowCatcher = Math.min(smooth(M.sRise.u0 + 0.8, M.sOver.u1, u), 1 - smooth(M.sDesc.u0, M.sDesc.u1, u)) * 0.38;
  // nevoeiro e céu
  if (u >= M.sRise.u0 && u < M.sDesc.u1) {
    const away = Math.min(smooth(M.sRise.u0, M.sRise.u1, u), 1 - smooth(M.sDesc.u0 + 0.6, M.sDesc.u1, u));
    out.fogNear = lerp(7, 1e4, away);
    out.fogFar = lerp(48, 2e4, away);
  }
  out.upperLight = smooth(M.sLift.u0, M.sDesc.u1, u);
  out.outdoor = smooth(lerp(M.sTerrLeg.u0, M.sTerrLeg.u1, 0.57), M.sTerrLeg.u1, u);
  const lowerSky = 0.55 * smooth(INTRO * 0.85, INTRO, u) * (1 - smooth(M.sRise.u0 - 0.2, M.sRise.u0 + 0.9, u));
  const upperSky = 0.84 * smooth(M.sDesc.u0, M.sSalaLeg.u1, u);
  out.sky = Math.max(lowerSky, lerp(upperSky, 1, out.outdoor));
  if (u > M.sTerrLeg.u0) { out.fogNear = lerp(7, 14, out.outdoor); out.fogFar = lerp(48, 140, out.outdoor); }
  if (sg.kind !== 'intro') out.up = V(0, 0, 1);
  return out;
}
