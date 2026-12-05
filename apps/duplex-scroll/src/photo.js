// Cycles and Three.js share the same frame indices. Preview WebPs group nearby
// frames so a late high-resolution download cannot pull the view backwards.
const PARALLEL = 6;
const FIRST_FADE_MS = 110;

export async function makePhotoLayer(canvas, { lite = false, onFrame = () => {} } = {}) {
  let manifest;
  try {
    const response = await fetch('assets/cycles/manifest.json');
    if (!response.ok) return null;
    manifest = await response.json();
  } catch {
    return null;
  }

  const preview = manifest.previews;
  const step = manifest.step * (lite && !preview ? 2 : 1);
  const ahead = lite ? 14 : 24;
  const ctx = canvas.getContext('2d');
  const detailed = new Map(), atlases = new Map();
  const loading = new Set(), failed = new Map();
  let focus = 0, direction = 1, previousIndex = 0;
  let shown = null, activeRange = null, firstFrameAt = null, redraw = 0;
  let usePreview = false, motionAt = 0, upgradeTimer = 0;

  const rangeAt = i => manifest.ranges.find(([a, b]) => a <= i && i <= b);
  const file = i => `${String(i).padStart(5, '0')}.${manifest.ext}`;
  const groupAt = i => Math.floor(i / preview.count);
  const groupExists = key => manifest.ranges.some(([a, b]) => groupAt(a) <= key && key <= groupAt(b));

  function scheduleDraw() {
    if (!redraw) redraw = requestAnimationFrame(() => { redraw = 0; onFrame(); });
  }

  function free(key, cache, kind) {
    const id = `${kind}${key}`;
    return !cache.has(key) && !loading.has(id) && (failed.get(id) ?? 0) <= Date.now();
  }

  function request(key, cache, kind) {
    const id = `${kind}${key}`;
    loading.add(id);
    const prefix = kind === 'p' ? 'previews/' : '';
    fetch(`assets/cycles/${prefix}${file(key)}`).then(response => {
      if (!response.ok) throw new Error(`Frame ${key}: HTTP ${response.status}`);
      return response.blob();
    }).then(blob => kind === 'd' && lite
      ? createImageBitmap(blob, { resizeWidth: 1152, resizeQuality: 'medium' })
      : createImageBitmap(blob)
    ).then(bitmap => {
      failed.delete(id);
      cache.set(key, bitmap);
      if (activeRange) scheduleDraw();
    }, () => failed.set(id, Date.now() + 2500)).finally(() => {
      loading.delete(id);
      pump();
    });
  }

  function evict(cache, keep) {
    for (const [key, bitmap] of cache) {
      if (!keep(key) && shown?.bitmap !== bitmap) {
        bitmap.close();
        cache.delete(key);
      }
    }
  }

  function pump() {
    evict(detailed, i => Math.abs(focus - i) <= ahead);
    const group = preview ? groupAt(focus) : 0;
    if (preview) evict(atlases, key => Math.abs(group - key) <= 3);
    while (loading.size < PARALLEL) {
      if (preview) {
        const keys = [group, group + direction, group - direction, group + 2 * direction];
        const key = keys.find(k => groupExists(k) && free(k, atlases, 'p'));
        if (key !== undefined) { request(key, atlases, 'p'); continue; }
        if (loading.size >= PARALLEL - 2) break;
      }
      const center = Math.round(focus / step) * step;
      let next;
      for (let d = 0; d <= ahead && next === undefined; d += step) {
        const candidates = [center + d * direction, center - d * direction];
        next = candidates.find(i => rangeAt(i) && Math.abs(focus - i) <= ahead && free(i, detailed, 'd'));
      }
      if (next === undefined) break;
      request(next, detailed, 'd');
    }
  }

  function weight(index, range) {
    const [a, b, fin, fout] = range;
    const progress = Math.min(1, fin ? (index - a + 1) / (fin + 1) : 1, fout ? (b - index + 1) / (fout + 1) : 1);
    return progress * progress * (3 - 2 * progress);
  }

  function resize() {
    const pr = Math.min(2, window.devicePixelRatio || 1);
    canvas.width = Math.round(window.innerWidth * pr);
    canvas.height = Math.round(window.innerHeight * pr);
    shown = null;
  }
  resize();
  window.addEventListener('resize', resize);

  function previewFrame(index) {
    const bitmap = preview && atlases.get(groupAt(index));
    return bitmap ? { bitmap, index, atlas: true } : null;
  }

  function frameAt(index, range, now) {
    const [a, b] = range;
    const lo = Math.ceil(a / step) * step, hi = Math.floor(b / step) * step;
    const exact = Math.max(lo, Math.min(hi, Math.round(index / step) * step));
    const bitmap = detailed.get(exact);
    const compact = previewFrame(index);
    if (compact && !bitmap) usePreview = true;
    if (usePreview && bitmap) {
      const upcoming = exact + step * direction;
      const bufferReady = detailed.has(upcoming) && detailed.has(upcoming + step * direction);
      if (bufferReady || now - motionAt >= 100 || !compact) usePreview = false;
      else if (!upgradeTimer) {
        upgradeTimer = setTimeout(() => { upgradeTimer = 0; scheduleDraw(); }, 105);
      }
    }
    if (bitmap && !usePreview) return { bitmap, index: exact, atlas: false };
    if (compact) return compact;
    // Irregular arrival may temporarily leave a gap. Hold the last nearby photo
    // in this shot while prefetch catches up, including while scrolling back.
    if (shown && activeRange === range && Math.abs(index - shown.index) <= ahead) return shown;
    return null;
  }

  function paint(frame) {
    const { bitmap, index, atlas } = frame;
    const w = atlas ? preview.width : bitmap.width, h = atlas ? preview.height : bitmap.height;
    const offset = atlas ? index % preview.count : 0;
    const x = atlas ? offset % preview.cols * w : 0;
    const y = atlas ? Math.floor(offset / preview.cols) * h : 0;
    const scale = Math.max(canvas.width / w, canvas.height / h);
    const dw = w * scale, dh = h * scale;
    ctx.drawImage(bitmap, x, y, w, h, (canvas.width - dw) / 2, (canvas.height - dh) / 2, dw, dh);
  }

  function draw(p) {
    const index = Math.round(p * (manifest.n - 1));
    const range = rangeAt(index);
    const now = performance.now();
    if (index !== previousIndex) { direction = Math.sign(index - previousIndex); motionAt = now; }
    previousIndex = index;
    focus = range ? index : (manifest.ranges.find(([a]) => a > index)?.[0] ?? index);
    if (activeRange !== range) { firstFrameAt = null; usePreview = false; shown = null; }
    activeRange = range;
    pump();

    const frame = range && frameAt(index, range, now);
    let opacity = 0;
    if (frame) {
      const planned = weight(index, range);
      if (firstFrameAt === null) firstFrameAt = planned < 0.95 ? now - FIRST_FADE_MS : now;
      opacity = planned * Math.min(1, (now - firstFrameAt) / FIRST_FADE_MS);
      if (now - firstFrameAt < FIRST_FADE_MS) scheduleDraw();
      if (frame.bitmap !== shown?.bitmap || frame.index !== shown?.index) paint(frame);
      shown = frame;
    }
    canvas.style.opacity = opacity.toFixed(3);
    return opacity;
  }

  return { draw };
}
