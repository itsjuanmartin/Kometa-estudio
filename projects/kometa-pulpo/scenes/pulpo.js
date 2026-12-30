// pulpo.js — KOMETA · «El pulpo (y no te lo creerás)». Reel 9:16 con presentador que habla + giro final:
// «este video también lo hice con Kometa». Fondo marino para el dato, pantalla de prompt para el giro, cierre dorado de Kometa.
import { E, registerShot, ease, clamp, lerp, prog, alpha, shade, rng, noise } from '/engine/core.js';
import { toonBigFace } from '/engine/toon2d.js';

const W = 1080, H = 1920;

// ---------- fonts ----------
await Promise.all([['Anton', '/assets/fonts/Anton-Regular.ttf'], ['Bebas', '/assets/fonts/BebasNeue-Regular.ttf']].map(async ([n, u]) => {
  try { const b = await (await fetch(u)).arrayBuffer(); const f = new FontFace(n, b); await f.load(); document.fonts.add(f); } catch (e) { console.log('font', n, e.message); }
}));

// ---------- real lip-sync ----------
const MOUTH = await (await fetch('/project/timeline/mouth.json')).json().catch(() => ({ fps: 100, v: [] }));
const mouthAt = (gt) => { const i = gt * MOUTH.fps, a = Math.floor(i), k = i - a; const v0 = MOUTH.v[a] || 0, v1 = MOUTH.v[a + 1] || 0; return v0 + (v1 - v0) * k; };
const talk = (gt) => Math.min(0.9, mouthAt(gt) * 0.95);
const blinkAt = (gt) => { const p = (gt * 0.37 + 0.13) % 1; return p > 0.965; };

// ---------- palette ----------
const INK = '#14101a', GOLD1 = '#ff9d2e', GOLD2 = '#ffc24a', GOLD3 = '#fff0c2', SEA1 = '#0a3a5c', SEA2 = '#052338', SEA3 = '#02111f';
const OCT = '#ff6f7d', OCT_D = '#d9485a', OCT_L = '#ffb0b6', BLOOD = '#3fa9ff';
const HOST = { top: 'hoodie', color: '#d9820f', hair: 'messy', hairColor: '#2a1d16' };

// ---------- helpers ----------
const pop = (t, a, d = 0.35) => { const k = clamp((t - a) / d); if (k <= 0) return 0; return k >= 1 ? 1 : 1 + Math.sin(k * Math.PI) * 0.25 * (1 - k) + (ease.out(k) - 1) * 0 ; };
const popS = (t, a, d = 0.3) => { if (t < a) return 0; const k = clamp((t - a) / d); return ease.outBack ? ease.outBack(k) : 1 - Math.pow(1 - k, 3) * (1 - 2.2 * k); };
function T(g, s, x, y, size, col = '#fff', o = {}) {
  g.save(); g.font = `${o.weight || ''} ${size}px "${o.font || 'Anton'}"`; g.textAlign = o.align || 'center'; g.textBaseline = 'middle';
  if (o.alpha != null) g.globalAlpha *= o.alpha; if (o.ls) g.letterSpacing = o.ls + 'px';
  const sw = o.stroke ?? size * 0.14; if (sw) { g.lineJoin = 'round'; g.strokeStyle = o.sc || INK; g.lineWidth = sw; g.strokeText(s, x, y); }
  if (o.grad) { const m = g.measureText(s).width; const gr = g.createLinearGradient(x - m / 2, y - size / 2, x + m / 2, y + size / 2); o.grad.forEach((c, i) => gr.addColorStop(i / (o.grad.length - 1), c)); g.fillStyle = gr; } else g.fillStyle = col;
  g.fillText(s, x, y); g.restore();
}
function scaleAt(g, x, y, s, fn) { if (s <= 0) return; g.save(); g.translate(x, y); g.scale(s, s); fn(); g.restore(); }
function rr(g, x, y, w, h, r, fill, stroke, lw = 6) { g.beginPath(); g.roundRect(x, y, w, h, r); if (fill) { g.fillStyle = fill; g.fill(); } if (stroke) { g.strokeStyle = stroke; g.lineWidth = lw; g.stroke(); } }
function heart(g, x, y, s, fill, o = {}) {
  g.save(); g.translate(x, y); g.scale(s, s); g.beginPath();
  g.moveTo(0, 30); g.bezierCurveTo(-50, -5, -30, -45, 0, -20); g.bezierCurveTo(30, -45, 50, -5, 0, 30); g.closePath();
  g.fillStyle = fill; g.fill(); g.lineWidth = 5; g.strokeStyle = INK; g.stroke();
  g.fillStyle = 'rgba(255,255,255,.45)'; g.beginPath(); g.ellipse(-14, -16, 7, 4, -0.6, 0, Math.PI * 2); g.fill(); g.restore();
}
const goldGrad = (g, x0, y0, x1, y1) => { const gr = g.createLinearGradient(x0, y0, x1, y1); gr.addColorStop(0, GOLD1); gr.addColorStop(0.55, GOLD2); gr.addColorStop(1, GOLD3); return gr; };

// ---------- backgrounds ----------
function sea(g, t, o = {}) {
  const gr = g.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, o.top || SEA1); gr.addColorStop(0.6, SEA2); gr.addColorStop(1, SEA3); g.fillStyle = gr; g.fillRect(-60, -60, W + 120, H + 120);
  // light shafts
  g.save(); g.globalCompositeOperation = 'lighter';
  for (let i = 0; i < 5; i++) { const x = 120 + i * 220 + Math.sin(t * 0.4 + i) * 40; const gr2 = g.createLinearGradient(x, 0, x + 120, H * 0.8); gr2.addColorStop(0, 'rgba(120,210,255,.10)'); gr2.addColorStop(1, 'rgba(120,210,255,0)');
    g.fillStyle = gr2; g.beginPath(); g.moveTo(x - 30, -10); g.lineTo(x + 50, -10); g.lineTo(x + 240, H * 0.85); g.lineTo(x + 60, H * 0.85); g.closePath(); g.fill(); }
  g.restore();
  // bubbles
  const r = rng(o.seed || 7);
  for (let i = 0; i < 38; i++) { const bx = r() * W, sp = 60 + r() * 120, sz = 4 + r() * 14, ph = r() * 40; const by = H + 40 - ((t * sp + ph * 50) % (H + 120)); const wob = Math.sin(t * 2 + i) * 8;
    g.beginPath(); g.arc(bx + wob, by, sz, 0, Math.PI * 2); g.strokeStyle = 'rgba(190,235,255,.45)'; g.lineWidth = 2.5; g.stroke(); g.fillStyle = 'rgba(190,235,255,.08)'; g.fill(); }
  if (o.floor) { // sandy floor with rocks and weed
    g.fillStyle = '#c8a46a'; g.beginPath(); g.moveTo(-60, o.floor); for (let x = -60; x <= W + 60; x += 40) g.lineTo(x, o.floor + Math.sin(x * 0.01) * 18); g.lineTo(W + 60, H + 60); g.lineTo(-60, H + 60); g.closePath(); g.fill();
    g.fillStyle = 'rgba(0,0,0,.18)'; g.fillRect(-60, o.floor + 40, W + 120, H);
    for (const [x, s] of [[110, 1], [880, 1.3], [520, 0.7]]) { g.fillStyle = '#5b6470'; g.beginPath(); g.ellipse(x, o.floor + 10, 80 * s, 46 * s, 0, Math.PI, 0); g.fill(); g.lineWidth = 5; g.strokeStyle = INK; g.stroke(); }
    for (const x of [60, 210, 760, 1000]) { g.strokeStyle = '#2f9e6a'; g.lineWidth = 14; g.lineCap = 'round'; g.beginPath(); g.moveTo(x, o.floor + 20); for (let k = 1; k <= 6; k++) g.lineTo(x + Math.sin(t * 1.6 + k + x) * 18, o.floor + 20 - k * 45); g.stroke(); }
  }
}
function studio(g, t) { // presenter background: deep blue with gold comet streak (Kometa colours)
  const gr = g.createRadialGradient(W / 2, H * 0.42, 50, W / 2, H * 0.45, H * 0.8); gr.addColorStop(0, '#24345a'); gr.addColorStop(1, '#0b0f1e'); g.fillStyle = gr; g.fillRect(-60, -60, W + 120, H + 120);
  g.save(); g.globalCompositeOperation = 'lighter';
  for (let i = 0; i < 70; i++) { const r = rng(i + 3); const x = r() * W, y = r() * H, s = 1 + r() * 2.5, tw = 0.5 + 0.5 * Math.sin(t * 2 + i); g.fillStyle = `rgba(255,236,190,${0.25 + 0.5 * tw})`; g.beginPath(); g.arc(x, y, s, 0, Math.PI * 2); g.fill(); }
  const cx = ((t * 260) % (W + 900)) - 400, cy = 260 + ((t * 260) % (W + 900)) * 0.18;
  const cg = g.createLinearGradient(cx - 420, cy - 80, cx, cy); cg.addColorStop(0, 'rgba(255,157,46,0)'); cg.addColorStop(1, 'rgba(255,214,120,.8)');
  g.strokeStyle = cg; g.lineWidth = 10; g.lineCap = 'round'; g.beginPath(); g.moveTo(cx - 420, cy - 76); g.lineTo(cx, cy); g.stroke();
  g.fillStyle = '#fff3d0'; g.beginPath(); g.arc(cx, cy, 9, 0, Math.PI * 2); g.fill(); g.restore();
}

// ---------- the octopus ----------
// o: {x,y,s,t,mood:'happy'|'tired'|'smart', arms:'swim'|'walk'|'idle', hearts:[n visible 0..3], dead: index of stopped heart, stopT, brain:0..1, sweat}
function octopus(g, o) {
  const { x, y, s = 1, t = 0 } = o;
  g.save(); g.translate(x, y); g.scale(s, s); if (o.rot) g.rotate(o.rot);
  // arms
  for (let i = 0; i < 8; i++) {
    const side = i < 4 ? -1 : 1, k = i % 4, baseX = side * (30 + k * 26), baseY = 120;
    g.lineCap = 'round'; g.lineJoin = 'round';
    const pts = [];
    for (let j = 0; j <= 12; j++) {
      const u = j / 12; let ax, ay;
      if (o.arms === 'swim') { ax = baseX + side * u * 40 * (1 + k * 0.2) + Math.sin(t * 7 + u * 4 + i) * 26 * u; ay = baseY + u * 260; }
      else if (o.arms === 'walk') { const step = Math.sin(t * 6 + i * 1.3); ax = baseX + side * u * (110 + k * 55) + step * 22 * u; ay = baseY + u * 150 - Math.max(0, step) * 40 * Math.sin(u * Math.PI) + u * u * 40; }
      else { ax = baseX + side * u * (70 + k * 40) + Math.sin(t * 2.2 + u * 5 + i) * 22 * u; ay = baseY + u * 210 + Math.cos(t * 2 + i) * 12 * u; }
      pts.push([ax, ay]);
    }
    const glowN = o.neurons && o.neurons > 0;
    g.strokeStyle = INK; g.lineWidth = 40; g.beginPath(); pts.forEach(([a, b], j) => j ? g.lineTo(a, b) : g.moveTo(a, b)); g.stroke();
    g.strokeStyle = OCT_D; g.lineWidth = 31; g.stroke(); g.strokeStyle = OCT; g.lineWidth = 22; g.stroke();
    // suckers
    for (let j = 2; j < 12; j += 2) { const [a, b] = pts[j]; g.fillStyle = OCT_L; g.beginPath(); g.arc(a, b, 5.5 * (1 - j / 16), 0, Math.PI * 2); g.fill(); }
    if (glowN) { // neuron clusters along the arm
      g.save(); g.globalCompositeOperation = 'lighter';
      for (let j = 3; j <= 11; j += 4) { const [a, b] = pts[j]; const pulse = 0.5 + 0.5 * Math.sin(t * 8 + i + j); const r = (16 + 10 * pulse) * o.neurons;
        const rg = g.createRadialGradient(a, b, 0, a, b, r * 2.2); rg.addColorStop(0, 'rgba(255,240,140,.95)'); rg.addColorStop(1, 'rgba(255,190,60,0)'); g.fillStyle = rg; g.beginPath(); g.arc(a, b, r * 2.2, 0, Math.PI * 2); g.fill(); }
      g.restore();
    }
  }
  // mantle (head)
  const bob = Math.sin(t * 2.4) * 6;
  g.beginPath(); g.ellipse(0, -10 + bob, 150, 175, 0, 0, Math.PI * 2); g.fillStyle = OCT; g.fill(); g.lineWidth = 9; g.strokeStyle = INK; g.stroke();
  g.fillStyle = 'rgba(255,255,255,.28)'; g.beginPath(); g.ellipse(-55, -95 + bob, 38, 22, -0.6, 0, Math.PI * 2); g.fill();
  for (const [sx, sy, sr] of [[60, -70, 12], [85, -20, 8], [-80, -30, 9], [30, -120, 7]]) { g.fillStyle = OCT_D; g.beginPath(); g.arc(sx, sy + bob, sr, 0, Math.PI * 2); g.fill(); }
  // brain glow in the head
  if (o.brain) { g.save(); g.globalCompositeOperation = 'lighter'; const rg = g.createRadialGradient(0, -60 + bob, 0, 0, -60 + bob, 110); rg.addColorStop(0, `rgba(255,240,150,${0.85 * o.brain})`); rg.addColorStop(1, 'rgba(255,200,80,0)'); g.fillStyle = rg; g.beginPath(); g.arc(0, -60 + bob, 110, 0, Math.PI * 2); g.fill(); g.restore(); }
  // face
  const ey = 55 + bob, tired = o.mood === 'tired';
  for (const ex of [-52, 52]) {
    g.beginPath(); g.ellipse(ex, ey, 34, tired ? 22 : 38, 0, 0, Math.PI * 2); g.fillStyle = '#fff'; g.fill(); g.lineWidth = 6; g.strokeStyle = INK; g.stroke();
    const lx = (o.look?.[0] || 0) * 10, ly = (o.look?.[1] || 0) * 10;
    g.fillStyle = INK; g.beginPath(); g.arc(ex + lx, ey + 4 + ly, 15, 0, Math.PI * 2); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.arc(ex + lx - 5, ey - 2 + ly, 5, 0, Math.PI * 2); g.fill();
    if (tired) { g.fillStyle = OCT; g.fillRect(ex - 40, ey - 30, 80, 22); g.lineWidth = 6; g.strokeStyle = INK; g.beginPath(); g.moveTo(ex - 36, ey - 9); g.lineTo(ex + 36, ey - 9); g.stroke(); }
  }
  g.lineWidth = 7; g.strokeStyle = INK; g.lineCap = 'round'; g.beginPath();
  if (tired) { g.moveTo(-26, 118 + bob); g.quadraticCurveTo(0, 104 + bob, 26, 118 + bob); }
  else { g.moveTo(-30, 106 + bob); g.quadraticCurveTo(0, 132 + bob, 30, 106 + bob); }
  g.stroke();
  // blush
  g.fillStyle = 'rgba(255,90,110,.45)'; for (const bx of [-96, 96]) { g.beginPath(); g.ellipse(bx, 100 + bob, 20, 11, 0, 0, Math.PI * 2); g.fill(); }
  if (o.sweat) { for (let i = 0; i < 3; i++) { const k = ((t * 1.2 + i / 3) % 1); g.globalAlpha = 1 - k; g.fillStyle = '#9fe0ff'; g.beginPath(); const sx = 150 + i * 14, sy = -60 + k * 90; g.moveTo(sx, sy - 20); g.quadraticCurveTo(sx + 14, sy, sx, sy + 8); g.quadraticCurveTo(sx - 14, sy, sx, sy - 20); g.fill(); g.lineWidth = 3; g.strokeStyle = INK; g.stroke(); g.globalAlpha = 1; } }
  g.restore();
}
// three hearts badge above the octopus
function hearts3(g, x, y, t, n, deadIdx = -1, deadT = 0) {
  for (let i = 0; i < 3; i++) {
    const sc = popS(t, n[i] ?? 99, 0.35); if (sc <= 0) continue;
    const dead = i === deadIdx && t >= deadT; const beat = dead ? 1 : 1 + 0.12 * Math.max(0, Math.sin(t * 9 + i));
    const shake = dead && t - deadT < 0.4 ? Math.sin((t - deadT) * 80) * 8 : 0;
    heart(g, x + (i - 1) * 170 + shake, y, 1.6 * sc * beat, dead ? '#6b6f7a' : '#ff3b5c');
    if (dead) T(g, 'OFF', x + (i - 1) * 170, y + 95, 46, '#c8ccd6', { font: 'Bebas', stroke: 8 });
  }
}

// ---------- the presenter ----------
function host(g, gt, x, y, r, o = {}) {
  const tl = talk(gt); const bounce = Math.sin(gt * 3.1) * 6 + tl * 10;
  toonBigFace(g, x, y + bounce, r, { outfit: HOST, expr: o.expr || 'happy', talk: tl, mouth2: true, vowel: 0.5 + 0.5 * noise(gt * 7, 4), blink: blinkAt(gt), look: o.look || [0, 0], tilt: (o.tilt || 0) + Math.sin(gt * 1.7) * 0.03, t: gt });
}
function chip(g, s, x, y, size, bg, col = '#fff', sc = 1) {
  scaleAt(g, x, y, sc, () => { g.font = `${size}px "Anton"`; const w = g.measureText(s).width + size * 0.9; rr(g, -w / 2, -size * 0.75, w, size * 1.5, size * 0.4, bg, INK, 7); T(g, s, 0, 2, size, col, { stroke: 0 }); });
}

// ======================= SHOTS =======================
// s1 — hook: presenter + «3 ❤️» + «SANGRE AZUL»
registerShot('s1', { draw(g, t, info) {
  const gt = info.globalT; studio(g, t);
  const z = 1 + t * 0.02; g.save(); g.translate(W / 2, H / 2); g.scale(z, z); g.translate(-W / 2, -H / 2);
  host(g, gt, W / 2, 900, 230, { expr: t > 1.5 ? 'surprised' : 'happy' });
  g.restore();
  // little octopus peeking at bottom-left
  const pk = ease.out(prog(t, 0.6, 1.2)); octopus(g, { x: 900, y: 1990 - pk * 170, s: 0.5, t, arms: 'idle', look: [0.6, -0.6] });
  const s3 = popS(t, 1.6); scaleAt(g, 830, 430, s3, () => { heart(g, 0, 0, 2.4, '#ff3b5c'); T(g, '×3', 0, 0, 96, '#fff', { stroke: 14 }); });
  const sb = popS(t, 3.3); if (sb > 0) chip(g, 'SANGRE AZUL', W / 2, 300, 92, BLOOD, '#fff', sb);
} });

// s2 — swimming octopus, one heart stops («se para»)
registerShot('s2', { draw(g, t, info) {
  sea(g, t, { seed: 3 });
  const sw = Math.sin(t * 2) * 30;
  octopus(g, { x: W / 2 + sw, y: 900 - t * 30, s: 1.25, t, arms: 'swim', mood: t > 4.75 ? 'tired' : 'happy', rot: Math.sin(t * 1.5) * 0.06 });
  hearts3(g, W / 2, 330, t, [0.2, 0.35, 0.5], 1, 4.72);
  if (t > 4.72) { const k = popS(t, 4.72); chip(g, '¡SE PARA!', W / 2, 520, 84, '#e8364e', '#fff', k); }
  else { const k = popS(t, 2.2); chip(g, 'CUANDO NADA…', W / 2, 520, 70, '#0e2c44', '#9fe0ff', k); }
} });

// s3 — walking on the sea floor: «prefiere caminar» / «nadar le cansa el corazón»
registerShot('s3', { draw(g, t, info) {
  sea(g, t, { seed: 9, floor: 1450 });
  const x = lerp(-120, W + 40, t / 6.2);
  octopus(g, { x, y: 1180 + Math.abs(Math.sin(t * 6)) * -14, s: 0.95, t, arms: 'walk', mood: t > 2.3 ? 'tired' : 'happy', sweat: t > 2.3 });
  const k1 = popS(t, 0.9); if (k1 > 0) { scaleAt(g, W / 2, 380, k1, () => { T(g, 'PREFIERE', 0, -60, 110, '#fff'); T(g, 'CAMINAR', 0, 70, 150, GOLD2); }); }
  const k2 = popS(t, 2.3); if (k2 > 0) { chip(g, 'NADAR LE CANSA EL ❤', W / 2, 650, 64, '#e8364e', '#fff', k2); }
} });

// s4 — neurons in the arms: «2/3 de sus neuronas»
registerShot('s4', { draw(g, t, info) {
  sea(g, t, { seed: 13, top: '#0b2f55' });
  const z = 1 + t * 0.015; g.save(); g.translate(W / 2, 1000); g.scale(z, z); g.translate(-W / 2, -1000);
  octopus(g, { x: W / 2, y: 980, s: 1.35, t, arms: 'idle', brain: 0.35 + 0.25 * Math.sin(t * 3), neurons: ease.out(prog(t, 1.6, 2.6)), look: [Math.sin(t) * 0.8, 0.5] });
  g.restore();
  const k = popS(t, 1.4); if (k > 0) scaleAt(g, W / 2, 360, k, () => { T(g, '2/3', 0, -40, 230, '#fff', { grad: [GOLD1, GOLD2, GOLD3], stroke: 22 }); T(g, 'DE SUS NEURONAS', 0, 120, 70, '#fff'); });
  const k2 = popS(t, 3.6); if (k2 > 0) chip(g, '¡EN LOS BRAZOS!', W / 2, 1720, 80, '#e8a10e', INK, k2);
  // arms «decide» labels
  if (t > 4.6) { const lab = ['ME VOY', 'NO', 'COMIDA', '¿QUÉ?']; lab.forEach((s, i) => { const kk = popS(t, 4.7 + i * 0.25); if (kk > 0) chip(g, s, [180, 900, 220, 860][i], [1280, 1260, 1480, 1460][i], 44, '#fff', INK, kk); }); }
} });

// s5 — group chat of 9 brains that never agree
const MSGS = [['🧠 Cerebro', '¡Vamos a por ese cangrejo!', 0], ['Brazo 3', 'Yo me quedo aquí', 1], ['Brazo 7', 'Yo ya me fui 🏃', 1], ['Brazo 1', '¿Qué cangrejo?', 1], ['Brazo 5', 'Estoy en una cueva', 1], ['🧠 Cerebro', '…¿alguien me escucha?', 0]];
registerShot('s5', { draw(g, t, info) {
  sea(g, t, { seed: 21 });
  // phone
  const ph = ease.out(prog(t, 0, 0.5)); g.save(); g.translate(W / 2, 1000 + (1 - ph) * 900); g.rotate(-0.03);
  rr(g, -400, -760, 800, 1520, 80, '#141418', INK, 10); rr(g, -370, -730, 740, 1460, 60, '#efeae2');
  rr(g, -370, -730, 740, 170, [60, 60, 0, 0], '#1f2c34');
  octopus(g, { x: -270, y: -655, s: 0.22, t, arms: 'idle' });
  T(g, 'Pulpo 🐙 (9)', 10, -670, 46, '#fff', { stroke: 0, font: 'Bebas', align: 'left' }); T(g, '9 cerebros · nadie de acuerdo', -190, -615, 30, '#9fb3bd', { stroke: 0, font: 'Bebas', align: 'left' });
  let yy = -480;
  MSGS.forEach(([who, msg, side], i) => {
    const at = 0.9 + i * 0.62; const k = popS(t, at, 0.25); if (k <= 0) return;
    g.save(); g.translate(side ? 330 : -330, yy); g.scale(k, k);
    g.font = '600 40px "Fredoka"'; const w = Math.min(560, g.measureText(msg).width + 60);
    const bx = side ? -w : 0; rr(g, bx, -20, w, 120, 26, side ? '#d9fdd3' : '#ffffff', 'rgba(0,0,0,.08)', 2);
    g.fillStyle = side ? '#1d8a5c' : '#c2410c'; g.font = '700 28px "Fredoka"'; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText(who, bx + 28, 14);
    g.fillStyle = '#1b1b1f'; g.font = '600 40px "Fredoka"'; g.fillText(msg, bx + 28, 64, w - 50); g.restore();
    yy += 165;
  });
  g.restore();
  const k = popS(t, 2.8); if (k > 0) chip(g, '9 CEREBROS', W / 2, 150, 90, GOLD2, INK, k);
} });

// s6 — the turn: presenter leans in («y no te lo vas a creer…») → glitch on «Kometa»
registerShot('s6', { draw(g, t, info) {
  const gt = info.globalT, KT = 31.84 - 27.30; // «Kometa» at t≈4.54
  studio(g, t * 0.5);
  g.fillStyle = 'rgba(0,0,0,.45)'; g.fillRect(0, 0, W, H);
  const lean = ease.inOut(prog(t, 0, 1.2)); const z = 1 + lean * 0.35 + Math.max(0, t - KT) * 0.03;
  g.save(); g.translate(W / 2, 980); g.scale(z, z); g.translate(-W / 2, -980);
  host(g, gt, W / 2, 980, 250, { expr: t < KT ? 'smirk' : 'shocked', look: t < KT ? [0.5, 0.2] : [0, 0], tilt: -0.08 * lean });
  g.restore();
  // spotlight
  const vg = g.createRadialGradient(W / 2, 900, 200, W / 2, 900, 900); vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,.75)'); g.fillStyle = vg; g.fillRect(0, 0, W, H);
  if (t > 0.9 && t < KT) { const k = popS(t, 0.9); chip(g, 'Y NO TE LO VAS A CREER…', W / 2, 330, 62, '#111', GOLD2, k); }
  if (t >= KT) { // glitch + KOMETA stamp
    const lt = t - KT; const r = rng(Math.floor(t * 30));
    if (lt < 0.5) { for (let i = 0; i < 14; i++) { const y = r() * H, h = 10 + r() * 70, dx = (r() - 0.5) * 140; g.drawImage(g.canvas, 0, y * E.PX, W * E.PX, h * E.PX, dx, y, W, h); } g.fillStyle = `rgba(255,190,60,${0.5 * (1 - lt / 0.5)})`; g.fillRect(0, 0, W, H); }
    const k = popS(t, KT + 0.05, 0.3); scaleAt(g, W / 2, 360, k, () => { g.rotate(-0.05); T(g, 'HECHO CON', 0, -90, 72, '#fff'); T(g, 'KOMETA', 0, 40, 190, '#fff', { grad: [GOLD1, GOLD2, GOLD3], stroke: 20 }); });
  }
} });

// s7 — behind the scenes: the phrase typed to the AI, the reel builds itself
const PROMPT = 'Haz un reel con un chico que cuente un dato loco del pulpo… y al final di que lo hice con Kometa';
registerShot('s7', { draw(g, t, info) {
  g.fillStyle = '#0d0f17'; g.fillRect(0, 0, W, H);
  const gr = g.createRadialGradient(W / 2, 700, 50, W / 2, 700, 1100); gr.addColorStop(0, 'rgba(255,170,60,.18)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(0, 0, W, H);
  T(g, 'ASÍ LO HICE 👇', W / 2, 190, 84, GOLD2);
  // chat box
  rr(g, 70, 300, W - 140, 420, 40, '#1b1e2b', 'rgba(255,200,90,.6)', 4);
  T(g, 'Tú', 120, 350, 34, '#9aa3b8', { font: 'Bebas', stroke: 0, align: 'left' });
  const n = Math.floor(clamp((t - 0.2) / 1.6) * PROMPT.length); const shown = PROMPT.slice(0, n);
  g.font = '600 44px "Fredoka"'; g.fillStyle = '#f4f1ea'; g.textAlign = 'left'; g.textBaseline = 'top';
  const words = shown.split(' '); let line = '', ly = 400; for (const w of words) { const test = line ? line + ' ' + w : w; if (g.measureText(test).width > W - 250) { g.fillText(line, 120, ly); line = w; ly += 58; } else line = test; }
  g.fillText(line + ((Math.floor(t * 3) % 2 && n < PROMPT.length) ? '|' : ''), 120, ly);
  // send button + generated frames
  const sent = t > 1.9; rr(g, W - 230, 630, 130, 64, 32, sent ? GOLD2 : '#3a3f52'); T(g, sent ? '✓' : 'ENVIAR', W - 165, 663, sent ? 40 : 28, sent ? INK : '#fff', { stroke: 0, font: 'Bebas' });
  if (sent) {
    const thumbs = ['GUION', 'VOZ', 'ANIMACIÓN', 'SUBTÍTULOS', 'MÚSICA'];
    thumbs.forEach((s, i) => { const k = popS(t, 2.0 + i * 0.22, 0.25); if (k <= 0) return; const x = i < 3 ? 170 + i * 370 : 355 + (i - 3) * 370, y = 900 + Math.floor(i / 3) * 300;
      scaleAt(g, x, y, k, () => { rr(g, -160, -110, 320, 220, 28, '#1b1e2b', GOLD1, 5); T(g, '✓', 0, -30, 70, GOLD2, { stroke: 0 }); T(g, s, 0, 55, 40, '#fff', { stroke: 0, font: 'Bebas' }); }); });
    const k = popS(t, 3.2, 0.3); if (k > 0) chip(g, 'REEL LISTO EN MINUTOS', W / 2, 1600, 66, GOLD2, INK, k);
  }
} });

// s8 — end card: Kometa gold + link in bio
registerShot('s8', { draw(g, t, info) {
  studio(g, t + 3);
  const gt = info.globalT;
  // presenter small, pointing up mood
  host(g, gt, W / 2, 1380, 170, { expr: 'happy' });
  const k = popS(t, 0.15, 0.4);
  scaleAt(g, W / 2, 520, k, () => {
    g.save(); g.globalCompositeOperation = 'lighter'; const rg = g.createRadialGradient(0, 0, 0, 0, 0, 420); rg.addColorStop(0, 'rgba(255,190,80,.45)'); rg.addColorStop(1, 'rgba(255,150,40,0)'); g.fillStyle = rg; g.beginPath(); g.arc(0, 0, 420, 0, Math.PI * 2); g.fill(); g.restore();
    T(g, 'KOMETA', 0, -40, 230, '#fff', { grad: [GOLD1, GOLD2, GOLD3], stroke: 24 });
    T(g, 'CREA VIDEOS CON UNA FRASE', 0, 110, 58, '#fff', { stroke: 10 });
  });
  const k2 = popS(t, 0.9, 0.35); if (k2 > 0) { const pul = 1 + 0.05 * Math.sin(t * 6); chip(g, '🔗 LINK EN MI BIO', W / 2, 860, 78, '#e8364e', '#fff', k2 * pul); }
  const k3 = popS(t, 1.4, 0.3); if (k3 > 0) T(g, 'kometasym.com', W / 2, 990, 54, GOLD3, { font: 'Bebas', stroke: 8, alpha: k3 });
} });
