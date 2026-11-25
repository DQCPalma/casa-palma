// A folha impressa: cotas reais do DXF, nomes das divisões, títulos dos pisos, escala
// gráfica e legenda. Tudo está ancorado em coordenadas do modelo e é projetado pela câmara,
// por isso aumenta e diminui como tinta sobre o papel.
import * as THREE from 'three';

const NS = 'http://www.w3.org/2000/svg';
const el = (tag, attrs = {}, parent) => {
  const n = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v);
  if (parent) parent.appendChild(n);
  return n;
};

export class SheetOverlay {
  constructor(svg, plan, titleBlock) {
    this.svg = svg;
    this.plan = plan;
    this.v = new THREE.Vector3();
    this.items = [];
    this.root = el('g', {}, svg);
    // g0: folha, piso 0, carimbo; g1: cotas e rótulos do piso 1, que voam com a planta
    this.g0 = el('g', {}, this.root);
    this.g1 = el('g', {}, this.root);
    this.build(titleBlock);
  }

  // ponto do modelo (x, y) do Blender -> ponto 3D em three.js, no chão
  static w(x, y, z = 0.004) { return new THREE.Vector3(x, z, -y); }

  build(tb) {
    const { plan } = this;
    const g = this.g0;
    const gOf = (floor) => (floor === 'P1' ? this.g1 : this.g0);
    const s = plan.sheet;

    // moldura da folha (margem de 10 mm à escala = 0,5 m)
    const m = s.margin;
    const [bx0, by0, bx1, by1] = s.bounds;
    this.frame = el('polygon', { class: 'frame', 'stroke-width': 1.2 }, g);
    this.frameInner = el('polygon', { class: 'frame', 'stroke-width': 0.5 }, g);
    this.items.push({ kind: 'poly', node: this.frame, pts: [[bx0, by0], [bx1, by0], [bx1, by1], [bx0, by1]] });
    this.items.push({ kind: 'poly', node: this.frameInner,
      pts: [[bx0 + m, by0 + m], [bx1 - m, by0 + m], [bx1 - m, by1 - m], [bx0 + m, by1 - m]] });

    // cotas
    for (const d of plan.dims) {
      const grp = el('g', { class: 'dim' }, gOf(d.floor));
      const ext1 = el('line', { class: 'ext' }, grp);
      const ext2 = el('line', { class: 'ext' }, grp);
      const ln = el('line', {}, grp);
      const t1 = el('line', {}, grp);
      const t2 = el('line', {}, grp);
      const tx = el('text', { 'text-anchor': 'middle' }, grp);
      tx.textContent = d.text;
      this.items.push({ kind: 'dim', d, nodes: { ext1, ext2, ln, t1, t2, tx }, floor: d.floor });
    }

    // nomes das divisões
    for (const l of plan.labels) {
      const t = el('text', { class: 'room', 'text-anchor': 'middle', 'dominant-baseline': 'middle' }, gOf(l.floor));
      t.textContent = l.text;
      this.items.push({ kind: 'label', node: t, pos: l.pos, size: 0.24, floor: l.floor });
    }

    // títulos dos pisos
    for (const ti of s.titles) {
      const t = el('text', { class: 'plan-title' }, g);
      t.textContent = ti.text;
      const sub = el('text', { class: 'plan-sub' }, g);
      sub.textContent = ti.sub;
      this.items.push({ kind: 'label', node: t, pos: ti.pos, size: 0.62, anchor: 'start' });
      this.items.push({ kind: 'label', node: sub, pos: [ti.pos[0], ti.pos[1] - 0.62], size: 0.26, anchor: 'start' });
    }

    // escala gráfica, em metros reais
    const sb = s.scale_bar;
    const marks = sb.marks;
    for (let i = 0; i < marks.length - 1; i++) {
      const r = el('polygon', { fill: i % 2 ? 'none' : '#171614', stroke: '#171614', 'stroke-width': 0.6 }, g);
      const a = marks[i], b = marks[i + 1];
      this.items.push({ kind: 'poly', node: r, pts: [[sb.origin[0] + a, sb.origin[1]], [sb.origin[0] + b, sb.origin[1]],
        [sb.origin[0] + b, sb.origin[1] + 0.12], [sb.origin[0] + a, sb.origin[1] + 0.12]] });
    }
    for (const mk of marks) {
      const t = el('text', { 'text-anchor': 'middle' }, g);
      t.textContent = mk === marks[marks.length - 1] ? `${mk} m` : `${mk}`;
      this.items.push({ kind: 'label', node: t, pos: [sb.origin[0] + mk, sb.origin[1] - 0.36], size: 0.2 });
    }

    // legenda (carimbo)
    const [x0, y0, x1, y1] = s.title_block;
    const box = el('polygon', { class: 'frame', 'stroke-width': 0.9 }, g);
    this.items.push({ kind: 'poly', node: box, pts: [[x0, y0], [x1, y0], [x1, y1], [x0, y1]] });
    const rowH = (y1 - y0) / tb.rows.length;
    tb.rows.forEach((row, i) => {
      const yTop = y1 - i * rowH;
      if (i > 0) {
        const ln = el('polygon', { class: 'frame', 'stroke-width': 0.4 }, g);
        this.items.push({ kind: 'poly', node: ln, pts: [[x0, yTop], [x1, yTop]] });
      }
      // campo em cima, pequeno; valor em baixo, na mesma linha de base para todas as linhas
      const k = el('text', { class: 'k' }, g); k.textContent = row.k;
      this.items.push({ kind: 'label', node: k, pos: [x0 + 0.22, yTop - 0.2], size: 0.12, anchor: 'start' });
      const v = el('text', { class: `v ${row.big ? 'big' : ''}` }, g); v.textContent = row.v;
      this.items.push({ kind: 'label', node: v, pos: [x0 + 0.22, yTop - rowH + 0.16], size: row.big ? 0.27 : 0.2, anchor: 'start' });
    });
  }

  /**
   * Atualiza as posições. o0: opacidade da folha inteira; o1: só do piso 1 (quando voa);
   * ppm0/ppm1: píxeis por metro para o tamanho do texto; offsets.P1 desloca o piso 1.
   */
  update(camera, width, height, { o0, o1 = 0, ppm0, ppm1 = ppm0, offsets = {} }) {
    const a1 = Math.max(o0, o1);
    this.g0.setAttribute('opacity', o0.toFixed(3));
    this.g1.setAttribute('opacity', a1.toFixed(3));
    if (a1 <= 0.001) return;
    const flying = o1 > o0;
    const P = (x, y, floor) => {
      const o = floor && offsets[floor];
      const v = this.v.set(x + (o ? o.x : 0), (o ? o.z : 0) + 0.004, -(y + (o ? o.y : 0))).project(camera);
      return [(v.x * 0.5 + 0.5) * width, (-v.y * 0.5 + 0.5) * height, v.z];
    };
    for (const it of this.items) {
      if (it.floor !== 'P1' && o0 <= 0.001) continue;
      const pxPerMeter = it.floor === 'P1' && flying ? ppm1 : ppm0;
      if (it.kind === 'poly') {
        it.node.setAttribute('points', it.pts.map(([x, y]) => P(x, y).slice(0, 2).map((n) => n.toFixed(1)).join(',')).join(' '));
      } else if (it.kind === 'label') {
        const [px, py] = P(it.pos[0], it.pos[1], it.floor);
        it.node.setAttribute('x', px.toFixed(1));
        it.node.setAttribute('y', py.toFixed(1));
        it.node.setAttribute('font-size', Math.max(0.1, it.size * pxPerMeter).toFixed(2));
        if (it.anchor) it.node.setAttribute('text-anchor', it.anchor);
      } else if (it.kind === 'dim') {
        const { d, nodes, floor } = it;
        const [a, b] = d.line;
        const [e1, e2] = d.ext;
        const A = P(a[0], a[1], floor), B = P(b[0], b[1], floor);
        const E1 = P(e1[0], e1[1], floor), E2 = P(e2[0], e2[1], floor);
        const set = (n, p, q) => { n.setAttribute('x1', p[0].toFixed(1)); n.setAttribute('y1', p[1].toFixed(1)); n.setAttribute('x2', q[0].toFixed(1)); n.setAttribute('y2', q[1].toFixed(1)); };
        set(nodes.ln, A, B);
        set(nodes.ext1, E1, A);
        set(nodes.ext2, E2, B);
        // traços oblíquos de cota (45°), com 0,12 m
        const dx = B[0] - A[0], dy = B[1] - A[1];
        const L = Math.hypot(dx, dy) || 1;
        const ux = dx / L, uy = dy / L;
        const k = 0.09 * pxPerMeter;
        const tick = (p) => [[p[0] - (ux - uy) * k, p[1] - (uy + ux) * k], [p[0] + (ux - uy) * k, p[1] + (uy + ux) * k]];
        const [ta, tb] = tick(A); set(nodes.t1, ta, tb);
        const [tc, td] = tick(B); set(nodes.t2, tc, td);
        let ang = Math.atan2(dy, dx) * 180 / Math.PI;
        if (ang > 90) ang -= 180;
        if (ang < -90) ang += 180;
        const mx = (A[0] + B[0]) / 2, my = (A[1] + B[1]) / 2;
        const off = 0.1 * pxPerMeter;
        const nx = Math.sin(ang * Math.PI / 180) * off, ny = -Math.cos(ang * Math.PI / 180) * off;
        nodes.tx.setAttribute('x', (mx + nx).toFixed(1));
        nodes.tx.setAttribute('y', (my + ny).toFixed(1));
        nodes.tx.setAttribute('font-size', Math.max(0.1, 0.17 * pxPerMeter).toFixed(2));
        nodes.tx.setAttribute('transform', `rotate(${ang.toFixed(2)} ${(mx + nx).toFixed(1)} ${(my + ny).toFixed(1)})`);
      }
    }
  }
}
