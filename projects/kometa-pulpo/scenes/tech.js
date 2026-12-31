// tech.js — KOMETA · «El pulpo (y no te lo creerás)» en estilo INTERFAZ TECH: fondo casi negro con rejilla,
// tipografía grande, monitores, gráficos, onda de voz en directo y el pulpo como plano de líneas luminosas.
// Subtítulos propios (palabra a palabra, la actual en dorado). Giro final: el pipeline real de Kometa.
import { E, registerShot, ease, clamp, lerp, prog, rng, noise } from '/engine/core.js';

const W = 1080, H = 1920;
await Promise.all([['Anton', '/assets/fonts/Anton-Regular.ttf'], ['Bebas', '/assets/fonts/BebasNeue-Regular.ttf']].map(async ([n, u]) => {
  try { const b = await (await fetch(u)).arrayBuffer(); const f = new FontFace(n, b); await f.load(); document.fonts.add(f); } catch (e) { console.log('font', n, e.message); }
}));
const MOUTH = await (await fetch('/project/timeline/mouth.json')).json().catch(() => ({ fps: 100, v: [] }));
const amp = (gt) => { const i = gt * MOUTH.fps, a = Math.floor(i), k = i - a; const v0 = MOUTH.v[a] || 0, v1 = MOUTH.v[a + 1] || 0; return v0 + (v1 - v0) * k; };

// ---------- design tokens ----------
const BG = '#06070b', GRID = 'rgba(120,160,255,.06)', TXT = '#f2f4f8', DIM = '#7d8597', CYAN = '#4fe3ff', GOLD1 = '#ff9d2e', GOLD2 = '#ffc24a', GOLD3 = '#fff0c2', RED = '#ff3b4e', GREEN = '#37f29a', BLUE = '#3f8cff';
const MONO = '"Bebas"';

// ---------- primitives ----------
function T(g, s, x, y, size, col = TXT, o = {}) {
  g.save(); g.font = `${size}px ${o.font || '"Anton"'}`; g.textAlign = o.align || 'center'; g.textBaseline = 'middle';
  if (o.alpha != null) g.globalAlpha *= o.alpha; if (o.ls) g.letterSpacing = o.ls + 'px';
  if (o.glow) { g.shadowColor = o.glow; g.shadowBlur = o.blur || 30; }
  if (o.grad) { const m = g.measureText(s).width; const gr = g.createLinearGradient(x - m / 2, y - size / 2, x + m / 2, y + size / 2); o.grad.forEach((c, i) => gr.addColorStop(i / (o.grad.length - 1), c)); g.fillStyle = gr; } else g.fillStyle = col;
  g.fillText(s, x, y); g.restore();
}
const GOLD = [GOLD1, GOLD2, GOLD3];
const tIn = (t, a, d = 0.35) => (t < a ? 0 : ease.out(clamp((t - a) / d)));
const slideUp = (g, t, a, fn, d = 0.35) => { const k = tIn(t, a, d); if (k <= 0) return; g.save(); g.globalAlpha *= k; g.translate(0, (1 - k) * 40); fn(); g.restore(); };
function panel(g, x, y, w, h, o = {}) {
  g.save(); g.beginPath(); g.roundRect(x, y, w, h, o.r ?? 22); g.fillStyle = o.fill || 'rgba(14,17,26,.88)'; g.fill();
  g.strokeStyle = o.stroke || 'rgba(120,160,255,.22)'; g.lineWidth = o.lw || 2; g.stroke();
  if (o.label) T(g, o.label, x + 26, y + 34, 30, o.labelCol || DIM, { font: MONO, align: 'left', ls: 3 });
  g.restore();
}
function glowLine(g, pts, col, w = 4, blur = 18) {
  g.save(); g.lineJoin = 'round'; g.lineCap = 'round'; g.shadowColor = col; g.shadowBlur = blur; g.strokeStyle = col; g.lineWidth = w;
  g.beginPath(); pts.forEach(([a, b], i) => (i ? g.lineTo(a, b) : g.moveTo(a, b))); g.stroke(); g.restore();
}
function bg(g, t, o = {}) {
  g.fillStyle = BG; g.fillRect(-40, -40, W + 80, H + 80);
  const rg = g.createRadialGradient(W / 2, H * 0.38, 60, W / 2, H * 0.4, H * 0.75); rg.addColorStop(0, o.tint || 'rgba(40,70,140,.35)'); rg.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = rg; g.fillRect(0, 0, W, H);
  g.strokeStyle = GRID; g.lineWidth = 1.5; const off = (t * 24) % 90;
  for (let x = -90 + off * 0; x < W + 90; x += 90) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, H); g.stroke(); }
  for (let y = -90 + off; y < H + 90; y += 90) { g.beginPath(); g.moveTo(0, y); g.lineTo(W, y); g.stroke(); }
}
// HUD frame on every shot
function hud(g, gt, label) {
  g.save();
  const c = (x, y, dx, dy) => { g.beginPath(); g.moveTo(x, y + dy * 46); g.lineTo(x, y); g.lineTo(x + dx * 46, y); g.strokeStyle = 'rgba(255,194,74,.7)'; g.lineWidth = 4; g.stroke(); };
  c(40, 40, 1, 1); c(W - 40, 40, -1, 1); c(40, H - 40, 1, -1); c(W - 40, H - 40, -1, -1);
  const rec = Math.floor(gt * 2) % 2 === 0; g.fillStyle = rec ? RED : 'rgba(255,59,78,.35)'; g.beginPath(); g.arc(86, 96, 11, 0, Math.PI * 2); g.fill();
  T(g, 'KOMETA', 110, 98, 34, TXT, { font: MONO, align: 'left', ls: 4 });
  T(g, label || '', W - 80, 98, 34, GOLD2, { font: MONO, align: 'right', ls: 4 });
  const tc = `00:${String(Math.floor(gt)).padStart(2, '0')}:${String(Math.floor((gt % 1) * 30)).padStart(2, '0')}`;
  T(g, tc, W - 80, H - 92, 32, DIM, { font: MONO, align: 'right', ls: 3 });
  T(g, `FRAME ${String(Math.floor(gt * 30)).padStart(4, '0')}`, 80, H - 92, 32, DIM, { font: MONO, align: 'left', ls: 3 });
  g.restore();
}
// live voice waveform (bars) centred at y
function wave(g, gt, y, o = {}) {
  const n = o.n || 46, w = o.w || 760, x0 = (W - w) / 2, bw = w / n;
  for (let i = 0; i < n; i++) {
    const tt = gt - (n - 1 - i) * 0.035; const a = amp(Math.max(0, tt)); const h = 6 + a * (o.h || 120) * (0.6 + 0.4 * Math.abs(Math.sin(i * 1.7)));
    g.fillStyle = i > n - 4 ? GOLD2 : (o.col || 'rgba(79,227,255,.8)'); g.beginPath(); g.roundRect(x0 + i * bw + bw * 0.2, y - h / 2, bw * 0.6, h, bw * 0.3); g.fill();
  }
}
// our own captions: Anton, current word gold, 3 words at a time
function caps(g, gt, y = 1500) {
  const words = E.words; if (!words?.length) return; let i = -1;
  for (let k = words.length - 1; k >= 0; k--) if (gt >= words[k].start - 0.04) { if (gt <= words[k].end + 0.3) i = k; break; } if (i < 0) return;
  const max = 3, st = Math.floor(i / max) * max, grp = words.slice(st, st + max), strs = grp.map(w => w.word.replace(/[¿?…:,.]/g, '').toUpperCase());
  g.save(); let size = 92; g.font = `${size}px "Anton"`; const gap = 26;
  let tot = strs.reduce((a, s) => a + g.measureText(s).width, 0) + gap * (strs.length - 1); if (tot > W * 0.86) { size *= (W * 0.86) / tot; g.font = `${size}px "Anton"`; tot = strs.reduce((a, s) => a + g.measureText(s).width, 0) + gap * (strs.length - 1); }
  let x = W / 2 - tot / 2; g.textBaseline = 'middle'; g.textAlign = 'left';
  strs.forEach((s, k) => { const cur = st + k === i, wd = g.measureText(s).width; const pk = cur ? 1 + 0.1 * (1 - clamp((gt - grp[k].start) / 0.15)) : 1;
    g.save(); g.translate(x + wd / 2, y); g.scale(pk, pk); g.lineJoin = 'round'; g.strokeStyle = '#000'; g.lineWidth = size * 0.16; g.strokeText(s, -wd / 2, 0);
    if (cur) { g.shadowColor = GOLD1; g.shadowBlur = 24; } g.fillStyle = cur ? GOLD2 : TXT; g.fillText(s, -wd / 2, 0); g.restore(); x += wd + gap; });
  g.restore();
}
function shot(id, label, fn, o = {}) { registerShot(id, { draw(g, t, info) { const gt = info.globalT; fn(g, t, gt, info); hud(g, gt, label); if (o.caps !== false) caps(g, gt, o.capY); } }); }

// ---------- wireframe octopus (blueprint) ----------
function octoWire(g, x, y, s, t, o = {}) {
  g.save(); g.translate(x, y); g.scale(s, s);
  const col = o.col || CYAN;
  for (let i = 0; i < 8; i++) {
    const side = i < 4 ? -1 : 1, k = i % 4, bx = side * (24 + k * 22), by = 110; const pts = [];
    for (let j = 0; j <= 16; j++) { const u = j / 16; let ax, ay;
      if (o.mode === 'swim') { ax = bx + side * u * 30 + Math.sin(t * 7 + u * 5 + i) * 22 * u; ay = by + u * 300; }
      else if (o.mode === 'walk') { const st = Math.sin(t * 6 + i * 1.3); ax = bx + side * u * (120 + k * 50) + st * 20 * u; ay = by + u * 160 - Math.max(0, st) * 36 * Math.sin(u * Math.PI); }
      else { ax = bx + side * u * (80 + k * 45) + Math.sin(t * 2 + u * 6 + i) * 24 * u; ay = by + u * 230 + Math.cos(t * 1.8 + i) * 14 * u; }
      pts.push([ax, ay]); }
    glowLine(g, pts, col, 5, 16);
    if (o.nodes) for (let j = 4; j <= 16; j += 4) { const [a, b] = pts[j]; const p = 0.5 + 0.5 * Math.sin(t * 9 + i + j); g.save(); g.shadowColor = GOLD2; g.shadowBlur = 30 * o.nodes; g.fillStyle = GOLD2; g.globalAlpha = o.nodes; g.beginPath(); g.arc(a, b, (7 + 5 * p), 0, Math.PI * 2); g.fill(); g.restore(); }
  }
  const bob = Math.sin(t * 2.2) * 6, M = [];
  for (let k = 0; k <= 48; k++) { const a = (k / 48) * Math.PI * 2; M.push([Math.cos(a) * 130, -20 + bob + Math.sin(a) * 160 * (Math.sin(a) < 0 ? 1 : 0.8)]); }
  glowLine(g, M, col, 5, 18);
  // contour lines on mantle
  for (const r of [0.75, 0.5]) { const P = []; for (let k = 0; k <= 30; k++) { const a = Math.PI + (k / 30) * Math.PI; P.push([Math.cos(a) * 130 * r, -20 + bob + Math.sin(a) * 160 * r]); } glowLine(g, P, 'rgba(79,227,255,.35)', 2, 0); }
  for (const ex of [-48, 48]) { g.save(); g.strokeStyle = col; g.lineWidth = 4; g.shadowColor = col; g.shadowBlur = 14; g.beginPath(); g.ellipse(ex, 60 + bob, 22, 16, 0, 0, Math.PI * 2); g.stroke(); g.fillStyle = col; g.beginPath(); g.arc(ex + (o.look || 0) * 8, 62 + bob, 6, 0, Math.PI * 2); g.fill(); g.restore(); }
  if (o.brain) { g.save(); g.globalCompositeOperation = 'lighter'; const rg = g.createRadialGradient(0, -60 + bob, 0, 0, -60 + bob, 120); rg.addColorStop(0, `rgba(255,194,74,${0.7 * o.brain})`); rg.addColorStop(1, 'rgba(255,194,74,0)'); g.fillStyle = rg; g.beginPath(); g.arc(0, -60 + bob, 120, 0, Math.PI * 2); g.fill(); g.restore(); }
  if (o.hearts) o.hearts.forEach(([hx, hy, on], i) => { g.save(); const c = on ? RED : '#5a6070'; g.shadowColor = c; g.shadowBlur = on ? 26 : 0; g.fillStyle = c; const p = on ? 1 + 0.18 * Math.max(0, Math.sin(t * 10 + i)) : 1; g.translate(hx, hy + bob); g.scale(p, p); heartPath(g, 0, 0, 0.42); g.fill(); g.restore(); });
  g.restore();
}
function heartPath(g, x, y, s) { g.beginPath(); g.moveTo(x, y + 30 * s); g.bezierCurveTo(x - 50 * s, y - 5 * s, x - 30 * s, y - 45 * s, x, y - 20 * s); g.bezierCurveTo(x + 30 * s, y - 45 * s, x + 50 * s, y - 5 * s, x, y + 30 * s); g.closePath(); }
function callout(g, t, at, x0, y0, x1, y1, label, col = GOLD2) {
  const k = tIn(t, at, 0.4); if (k <= 0) return; const xm = lerp(x0, x1, k), ym = lerp(y0, y1, k);
  g.save(); g.strokeStyle = col; g.lineWidth = 3; g.beginPath(); g.moveTo(x0, y0); g.lineTo(xm, ym); g.stroke(); g.fillStyle = col; g.beginPath(); g.arc(x0, y0, 8, 0, Math.PI * 2); g.fill(); g.restore();
  if (k > 0.9) T(g, label, x1 + (x1 > x0 ? 14 : -14), y1, 44, col, { font: MONO, align: x1 > x0 ? 'left' : 'right', ls: 2 });
}
// ECG trace
function ecg(g, x, y, w, h, t, flatAt = 1e9, col = GREEN) {
  const pts = []; for (let i = 0; i <= 120; i++) { const u = i / 120, tt = t - (1 - u) * 1.6; let v = 0;
    if (tt < flatAt) { const ph = ((tt * 1.4) % 1 + 1) % 1; v = ph > 0.42 && ph < 0.46 ? -1 : ph > 0.46 && ph < 0.5 ? 0.6 : ph > 0.6 && ph < 0.7 ? -0.18 * Math.sin((ph - 0.6) / 0.1 * Math.PI) : 0; }
    pts.push([x + u * w, y + v * h]); }
  glowLine(g, pts, tt_col(t, flatAt, col), 4, 14);
}
const tt_col = (t, f, c) => (t >= f ? RED : c);

// ======================= SHOTS =======================
// s1 — hook: «3 corazones» counter + «sangre azul»
shot('s1', 'DATO 01', (g, t, gt) => {
  bg(g, t);
  // big counter rolling to 3
  const roll = t < 1.6 ? Math.floor(t * 14) % 10 : 3; const k = tIn(t, 0.0, 0.3);
  T(g, String(roll), W / 2, 640, 520, TXT, { alpha: k, glow: t >= 1.6 ? RED : null, blur: 60, grad: t >= 1.6 ? ['#ff6b7a', RED, '#ff9aa5'] : null });
  slideUp(g, t, 1.7, () => { T(g, 'CORAZONES', W / 2, 960, 120, TXT, { ls: 6 }); for (let i = 0; i < 3; i++) { g.save(); g.fillStyle = RED; g.shadowColor = RED; g.shadowBlur = 24; const p = 1 + 0.15 * Math.max(0, Math.sin(gt * 10 + i * 2)); g.translate(W / 2 + (i - 1) * 120, 1090); g.scale(p, p); heartPath(g, 0, 0, 0.9); g.fill(); g.restore(); } });
  slideUp(g, t, 3.1, () => { panel(g, 200, 1170, 680, 150, { stroke: 'rgba(63,140,255,.7)', fill: 'rgba(10,25,55,.9)' }); T(g, 'SANGRE AZUL', W / 2, 1230, 78, BLUE, { glow: BLUE }); T(g, 'HEMOCIANINA · COBRE', W / 2, 1290, 34, DIM, { font: MONO, ls: 4 }); });
  wave(g, gt, 1420, { h: 90, n: 40, w: 640 });
  T(g, '¿SABÍAS QUE…', W / 2, 230, 46, DIM, { font: MONO, ls: 6, alpha: tIn(t, 0, 0.3) });
}, { capY: 1560 });

// s2 — three heart monitors, one flatlines on «se para»
shot('s2', 'MONITOR', (g, t, gt) => {
  bg(g, t, { tint: 'rgba(20,90,80,.25)' });
  const FL = 9.0 - 4.28; // flatline moment (local)
  octoWire(g, W / 2, 360, 0.75, t, { mode: 'swim', hearts: [[-40, -40, true], [0, -70, t < FL], [40, -40, true]] });
  T(g, 'MODO: NADAR', W / 2, 130 + 70, 40, CYAN, { font: MONO, ls: 5 });
  for (let i = 0; i < 3; i++) {
    const y = 760 + i * 210, dead = i === 1 && t >= FL;
    slideUp(g, t, 0.3 + i * 0.25, () => {
      panel(g, 90, y, 900, 180, { label: `CORAZÓN ${i + 1}`, stroke: dead ? 'rgba(255,59,78,.8)' : 'rgba(55,242,154,.35)' });
      ecg(g, 300, y + 100, 520, 55, t, i === 1 ? FL : 1e9, GREEN);
      const bpm = dead ? 0 : Math.round(40 + 4 * Math.sin(t * 2 + i)); T(g, String(bpm), 930, y + 105, 80, dead ? RED : GREEN, { align: 'right', glow: dead ? RED : GREEN, blur: 20 }); T(g, 'BPM', 930, y + 150, 26, DIM, { font: MONO, align: 'right' });
    });
  }
  if (t >= FL) { const k = tIn(t, FL, 0.2); const sh = t - FL < 0.3 ? Math.sin((t - FL) * 90) * 10 : 0; g.save(); g.globalAlpha = k; g.translate(sh, 0); panel(g, 160, 1395, 760, 120, { fill: 'rgba(60,0,8,.92)', stroke: RED, lw: 4 }); T(g, '⚠ SE DETIENE AL NADAR', W / 2, 1457, 62, RED, { glow: RED }); g.restore(); }
}, { capY: 1640 });

// s3 — locomotion selector: swim vs walk, energy battery
shot('s3', 'LOCOMOCIÓN', (g, t, gt) => {
  bg(g, t);
  T(g, 'MODO DE MOVIMIENTO', W / 2, 230, 50, DIM, { font: MONO, ls: 6 });
  const sel = t > 1.2; // walk selected
  const opt = (x, label, on, icon) => { panel(g, x, 300, 420, 150, { stroke: on ? GOLD2 : 'rgba(120,160,255,.25)', lw: on ? 5 : 2, fill: on ? 'rgba(60,40,5,.85)' : 'rgba(14,17,26,.88)' }); T(g, label, x + 210, 375, 76, on ? GOLD2 : DIM, { glow: on ? GOLD1 : null }); if (on) T(g, '✓', x + 380, 335, 42, GOLD2, { font: MONO }); };
  opt(90, 'NADAR', !sel); opt(570, 'CAMINAR', sel);
  // octopus walking on a line floor
  glowLine(g, [[80, 1010], [1000, 1010]], 'rgba(79,227,255,.5)', 3, 8);
  const x = lerp(220, 860, clamp(t / 5.4));
  octoWire(g, x, 760, 0.62, t, { mode: sel ? 'walk' : 'swim' });
  // energy comparison
  slideUp(g, t, 2.3, () => {
    panel(g, 90, 1090, 900, 300, { label: 'GASTO DEL CORAZÓN' });
    const bar = (y, label, v, col) => { T(g, label, 130, y, 46, TXT, { align: 'left', font: MONO, ls: 3 }); g.fillStyle = 'rgba(255,255,255,.08)'; g.beginPath(); g.roundRect(380, y - 26, 560, 52, 26); g.fill();
      const k = ease.out(clamp((t - 2.5) / 0.9)); g.fillStyle = col; g.shadowColor = col; g.shadowBlur = 18; g.beginPath(); g.roundRect(380, y - 26, 560 * v * k, 52, 26); g.fill(); g.shadowBlur = 0; };
    bar(1200, 'NADAR', 0.95, RED); bar(1310, 'CAMINAR', 0.32, GREEN);
  });
}, { capY: 1560 });

// s4 — neuron distribution: 2/3 in the arms
shot('s4', 'NEURONAS', (g, t, gt) => {
  bg(g, t, { tint: 'rgba(120,80,20,.22)' });
  const nodes = ease.out(prog(t, 1.4, 2.6));
  octoWire(g, W / 2, 520, 0.95, t, { mode: 'idle', nodes, brain: 0.3 + 0.2 * Math.sin(t * 3), look: Math.sin(t) });
  // donut 2/3
  const cx = W / 2, cy = 1190, R = 170, k = ease.inOut(clamp((t - 1.0) / 1.4));
  g.save(); g.lineWidth = 46; g.lineCap = 'round'; g.strokeStyle = 'rgba(255,255,255,.08)'; g.beginPath(); g.arc(cx, cy, R, 0, Math.PI * 2); g.stroke();
  g.strokeStyle = GOLD2; g.shadowColor = GOLD1; g.shadowBlur = 30; g.beginPath(); g.arc(cx, cy, R, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * 0.667 * k); g.stroke(); g.restore();
  T(g, `${Math.round(67 * k)}%`, cx, cy - 10, 120, TXT, { grad: GOLD });
  T(g, 'EN LOS BRAZOS', cx, cy + 75, 34, DIM, { font: MONO, ls: 4 });
  callout(g, t, 2.0, 640, 760, 870, 680, 'NEURONAS');
  callout(g, t, 2.3, 520, 430, 220, 330, 'CEREBRO');
  if (t > 4.6) { const lab = ['ARRIBA', 'NO', 'COMIDA', '¿?']; lab.forEach((s, i) => slideUp(g, t, 4.7 + i * 0.22, () => { const x = [150, 930, 170, 910][i], y = [700, 720, 860, 880][i]; panel(g, x - 90, y - 34, 180, 68, { r: 34, fill: 'rgba(60,40,5,.9)', stroke: GOLD2 }); T(g, s, x, y + 2, 40, GOLD2, { font: MONO }); })); }
}, { capY: 1560 });

// s5 — «grupo de chat de nueve cerebros»: network graph + dark chat
const MSGS = [['CEREBRO', 'Vamos a por ese cangrejo', 0], ['BRAZO 3', 'Yo me quedo aquí', 1], ['BRAZO 7', 'Yo ya me fui', 1], ['BRAZO 1', '¿Qué cangrejo?', 1], ['CEREBRO', '…¿alguien me escucha?', 0]];
shot('s5', 'RED NEURONAL', (g, t, gt) => {
  bg(g, t);
  // 9-node graph
  const C = [W / 2, 450], pts = [C, ...Array.from({ length: 8 }, (_, i) => { const a = -Math.PI / 2 + (i / 8) * Math.PI * 2; return [W / 2 + Math.cos(a) * 300, 450 + Math.sin(a) * 230]; })];
  pts.slice(1).forEach((p, i) => { const on = Math.sin(gt * 4 + i * 1.7) > 0.2; glowLine(g, [C, p], on ? 'rgba(255,194,74,.7)' : 'rgba(79,227,255,.25)', on ? 3 : 2, on ? 12 : 0); });
  pts.forEach((p, i) => { const k = tIn(t, 0.1 + i * 0.06, 0.25); if (k <= 0) return; g.save(); g.translate(p[0], p[1]); g.scale(k, k); g.fillStyle = i ? 'rgba(14,17,26,1)' : 'rgba(60,40,5,1)'; g.strokeStyle = i ? CYAN : GOLD2; g.lineWidth = 4; g.shadowColor = g.strokeStyle; g.shadowBlur = 20; g.beginPath(); g.arc(0, 0, i ? 42 : 62, 0, Math.PI * 2); g.fill(); g.stroke(); g.restore(); T(g, i ? String(i) : '🧠', p[0], p[1] + 2, i ? 40 : 54, i ? CYAN : GOLD2, { font: i ? MONO : '"Anton"', alpha: k }); });
  T(g, '9 CEREBROS · 0 ACUERDOS', W / 2, 760, 52, GOLD2, { font: MONO, ls: 4, alpha: tIn(t, 2.6) });
  // chat
  panel(g, 90, 830, 900, 600, { label: 'CHAT · PULPO (9)' });
  let y = 920; MSGS.forEach(([who, msg, side], i) => { const at = 0.9 + i * 0.7; const k = tIn(t, at, 0.25); if (k <= 0) return; g.save(); g.globalAlpha = k;
    g.font = '42px "Bebas"'; const w = Math.min(640, g.measureText(msg).width + 70); const x = side ? 950 - w : 130;
    g.fillStyle = side ? 'rgba(79,227,255,.12)' : 'rgba(255,194,74,.14)'; g.strokeStyle = side ? 'rgba(79,227,255,.5)' : 'rgba(255,194,74,.6)'; g.lineWidth = 2; g.beginPath(); g.roundRect(x, y, w, 92, 20); g.fill(); g.stroke();
    T(g, who, x + 24, y + 26, 24, side ? CYAN : GOLD2, { font: MONO, align: 'left', ls: 3 }); T(g, msg, x + 24, y + 62, 42, TXT, { font: MONO, align: 'left' }); g.restore(); y += 102; });
}, { capY: 1580 });

// s6 — the turn: black, typewriter, glitch on «Kometa»
shot('s6', 'TRANSMISIÓN', (g, t, gt) => {
  const KT = 31.84 - 27.30;
  g.fillStyle = '#000'; g.fillRect(0, 0, W, H);
  if (t < KT) {
    const s = 'Y NO TE LO VAS A CREER…'; const n = Math.floor(clamp((t - 0.6) / 1.4) * s.length);
    T(g, s.slice(0, n) + (Math.floor(t * 3) % 2 ? '▌' : ''), W / 2, 820, 76, TXT, { font: MONO, ls: 4 });
    wave(g, gt, 1100, { h: 160, n: 50, w: 800, col: 'rgba(255,255,255,.55)' });
  } else {
    const lt = t - KT, r = rng(Math.floor(t * 30));
    // RGB-split slices
    bg(g, t, { tint: 'rgba(140,90,20,.35)' });
    if (lt < 0.6) for (let i = 0; i < 16; i++) { const y = r() * H, h = 12 + r() * 80, c = [RED, CYAN, GOLD2][i % 3]; g.fillStyle = c; g.globalAlpha = (0.25 + r() * 0.35) * (1 - lt / 0.6); g.fillRect((r() - 0.5) * 200, y, W, h); g.globalAlpha = 1; }
    const k = ease.outBack ? ease.outBack(clamp(lt / 0.35)) : clamp(lt / 0.35);
    g.save(); g.translate(W / 2, 760); g.scale(k, k);
    const off = lt < 0.5 ? (1 - lt / 0.5) * 14 : 0;
    T(g, 'KOMETA', -off, 0, 250, RED, { alpha: 0.6 }); T(g, 'KOMETA', off, 0, 250, CYAN, { alpha: 0.6 }); T(g, 'KOMETA', 0, 0, 250, TXT, { grad: GOLD, glow: GOLD1, blur: 50 });
    g.restore();
    slideUp(g, t, KT + 0.3, () => T(g, 'ESTE VIDEO LO HIZO UNA IA', W / 2, 960, 62, TXT, { font: MONO, ls: 5 }));
  }
}, { capY: 1500 });

// s7 — the real pipeline: phrase → script → voice → animation → reel
const STEPS = [['GUION', 'escrito'], ['VOZ', '39 s'], ['SUBTÍTULOS', 'palabra a palabra'], ['ANIMACIÓN', '1.218 fotogramas'], ['REEL', '1080 × 1920']];
const PROMPT = 'Haz un reel con un dato loco del pulpo y al final di que lo hice con Kometa';
shot('s7', 'ASÍ SE HIZO', (g, t, gt) => {
  bg(g, t);
  panel(g, 90, 190, 900, 330, { label: 'TU FRASE', stroke: 'rgba(255,194,74,.6)' });
  const n = Math.floor(clamp((t - 0.1) / 1.3) * PROMPT.length), sh = PROMPT.slice(0, n);
  g.save(); g.font = '50px "Bebas"'; g.fillStyle = TXT; g.textAlign = 'left'; g.textBaseline = 'top'; let line = '', ly = 260;
  for (const w of sh.split(' ')) { const tst = line ? line + ' ' + w : w; if (g.measureText(tst).width > 820) { g.fillText(line, 130, ly); line = w; ly += 62; } else line = tst; }
  g.fillText(line + (n < PROMPT.length && Math.floor(t * 3) % 2 ? '▌' : ''), 130, ly); g.restore();
  STEPS.forEach(([a, b], i) => { const at = 1.5 + i * 0.32; slideUp(g, t, at, () => { const y = 580 + i * 150; panel(g, 90, y, 900, 124, {});
    const k = clamp((t - at) / 0.4); g.fillStyle = 'rgba(255,255,255,.07)'; g.beginPath(); g.roundRect(120, y + 92, 840, 12, 6); g.fill(); g.fillStyle = k >= 1 ? GREEN : GOLD2; g.beginPath(); g.roundRect(120, y + 92, 840 * k, 12, 6); g.fill();
    T(g, a, 130, y + 48, 58, TXT, { align: 'left' }); T(g, b, 950, y + 50, 40, DIM, { font: MONO, align: 'right', ls: 2 }); if (k >= 1) T(g, '✓', 60 + 0, y + 48, 0.001, GREEN), T(g, '✓', 455, y + 48, 50, GREEN, { font: MONO, glow: GREEN }); }); });
}, { caps: false });

// s8 — end card
shot('s8', 'KOMETA', (g, t, gt) => {
  bg(g, t, { tint: 'rgba(160,100,20,.35)' });
  const k = ease.outBack ? ease.outBack(clamp((t - 0.1) / 0.45)) : 1;
  g.save(); g.translate(W / 2, 640); g.scale(k, k); T(g, 'KOMETA', 0, 0, 240, TXT, { grad: GOLD, glow: GOLD1, blur: 60 }); g.restore();
  slideUp(g, t, 0.5, () => T(g, 'VIDEOS COMPLETOS CON UNA FRASE', W / 2, 800, 52, TXT, { font: MONO, ls: 4 }));
  slideUp(g, t, 0.9, () => { const p = 1 + 0.04 * Math.sin(t * 6); g.save(); g.translate(W / 2, 1000); g.scale(p, p); panel(g, -330, -70, 660, 140, { r: 70, fill: 'rgba(255,194,74,.95)', stroke: GOLD3, lw: 3 }); T(g, 'LINK EN MI BIO', 0, 4, 76, '#14100a'); g.restore(); });
  slideUp(g, t, 1.4, () => T(g, 'kometasym.com', W / 2, 1150, 56, GOLD3, { font: MONO, ls: 3 }));
  wave(g, gt, 1400, { h: 120, n: 40, w: 640, col: 'rgba(255,194,74,.6)' });
}, { caps: false });
