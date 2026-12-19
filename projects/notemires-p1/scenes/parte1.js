// parte1.js — NO TE MIRES · Parte 1. Animación 2D plana (flat), azul noche, lluvia, reloj flotante a la izquierda,
// subtítulos con la palabra clave en caja blanca. Lo único con color fuerte es el peligro: rojo (alerta) y cálido (la vela).
// Tiempos en _edl.js (edl.py). Todo texto dentro de /series/safe.js.
import { E, registerShot, ease, clamp, lerp, text, FONTS } from '/engine/core.js';
import * as Z from '/series/safe.js';
import { EDL } from './_edl.js';
import { wrong, rgbSplit, slices, cracks, dirt, filmGrain } from '/series/creepy.js';
const W = 1080, H = 1920, CX = 540;
const CL = EDL.clips;
const norm = (s) => s.toLowerCase().normalize('NFD').replace(/[^a-z0-9]/g, '');
const C = Object.fromEntries(CL.map((c, i) => [c.id, i]));
const K_ = (id) => CL[C[id]];
const wi = (id, word, nth = 0, end = false) => { const c = K_(id); const ws = c.words.filter(w => norm(w.w) === norm(word)); const w = ws[Math.min(nth, ws.length - 1)]; return w ? (end ? w.e : w.s) : c.t; };
const clipsOf = (shot) => CL.filter(c => c.shot === shot);
const P = { bg: '#0a1030', bg2: '#060a1e', mid: '#16214a', wall: '#1b2856', wall2: '#22336a', line: '#2d4180', glass: '#2a3c78', skin: '#c99d86', skin2: '#a87f6c', hood: '#3d4f86', red: '#ff3b3b', warm: '#ffb347', ink: '#04060f' };
const rr = (g, x, y, w, h, r, col) => { g.fillStyle = col; g.beginPath(); g.roundRect(x, y, w, h, r); g.fill(); };
const circ = (g, x, y, r, col) => { g.fillStyle = col; g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill(); };
const poly = (g, pts, col) => { g.fillStyle = col; g.beginPath(); g.moveTo(...pts[0]); for (const p of pts.slice(1)) g.lineTo(...p); g.closePath(); g.fill(); };
const rng = (s) => () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
const pop = (t, d = 0.3) => ease.outBack(clamp(t / d));

// ---------- capa común ----------
function rain(g, t, a = 1, o = {}) { const r = rng(o.seed || 7); g.save(); g.strokeStyle = `rgba(170,190,255,${0.22 * a})`; g.lineWidth = 2;
  for (let i = 0; i < (o.n || 130); i++) { const x0 = r() * (W + 300), sp = 1500 + r() * 700, len = 40 + r() * 50, ph = r(); const y = ((t * sp + ph * (H + 200)) % (H + 200)) - 100, x = x0 - y * 0.18;
    g.beginPath(); g.moveTo(x, y); g.lineTo(x - len * 0.18, y + len); g.stroke(); } g.restore(); }
function vig(g, a = 0.75) { const v = g.createRadialGradient(CX, H / 2, 300, CX, H / 2, 1150); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, `rgba(0,0,8,${a})`); g.fillStyle = v; g.fillRect(0, 0, W, H); }
function grain(g, t) { const r = rng(Math.floor(t * 24) + 3); g.save(); g.globalAlpha = 0.05; for (let i = 0; i < 300; i++) { g.fillStyle = r() > 0.5 ? '#fff' : '#000'; g.fillRect(r() * W, r() * H, 3, 3); } g.restore(); }
function clock(g, str, gt, o = {}) { const y = o.y ?? 720, x = 200; g.save(); g.globalAlpha = o.alpha ?? 1;
  circ(g, x, y, 9, o.col || '#fff'); text(g, str, x + 24, y + 2, { size: 54, font: FONTS.ui, weight: 900, color: '#fff', align: 'left', spacing: 1 });
  if (o.tag) { g.font = `900 26px "${FONTS.ui}"`; const tw = g.measureText(o.tag).width + 30; rr(g, x - 12, y - 78, tw, 42, 10, o.tagCol || P.red); text(g, o.tag, x + 3, y - 56, { size: 26, font: FONTS.ui, weight: 900, color: '#fff', align: 'left', spacing: 2 }); }
  g.restore(); }
function common(g, t, info, o = {}) { vig(g, o.vig ?? 0.7); filmGrain(g, t); Z.partChip(g, 1);
  if (!o.noCap) for (const c of clipsOf(info.shot.params.scene)) Z.captionClip(g, info.globalT, c, { y: o.capY ?? 560, box: true, hot: '#ffffff', size: 70 });
  Z.watermark(g); const d = info.shot.end - info.shot.start; if (t < 0.12 && info.shot.start > 0) { g.fillStyle = `rgba(0,0,0,${0.6 * (1 - t / 0.12)})`; g.fillRect(0, 0, W, H); } }
const zoom = (g, s, cx = CX, cy = H / 2) => { g.translate(cx, cy); g.scale(s, s); g.translate(-cx, -cy); };
const label = (g, str, y, t, col = P.red, o = {}) => { if (t < 0) return; const k = pop(t); g.save(); g.translate(CX + (o.x || 0), y); g.scale(k, k); g.font = `900 ${o.size || 50}px "${FONTS.ui}"`; const tw = g.measureText(str).width + 56;
  rr(g, -tw / 2, -(o.size || 50) * 0.75, tw, (o.size || 50) * 1.5, 14, col); text(g, str, 0, 2, { size: o.size || 50, font: FONTS.ui, weight: 900, color: o.ink || '#fff', spacing: 2 }); g.restore(); };

// ---------- personajes planos ----------
// person: cuerpo + cabeza; o.side = de perfil hacia la derecha; o.eyes: 'open'|'closed'|'glow'|'none'; o.hair; o.col (ropa)
function person(g, x, y, s, o = {}) { g.save(); g.translate(x, y); g.scale(s * (o.flip ? -1 : 1), s);
  const col = o.col || P.hood, skin = o.skin || P.skin;
  rr(g, -70, -40, 140, 200, 60, col);                                   // torso (y = 0 hombros)
  if (o.arm !== false) { rr(g, -88, -20, 36, 150, 18, col); rr(g, 52, -20, 36, 150, 18, col); }
  rr(g, -18, -62, 36, 30, 8, skin);                                     // cuello
  const hy = -130; circ(g, 0, hy, 62, skin);
  const hc = o.hairCol || '#1c1a24';
  if (o.hair === 'bun') { circ(g, 0, hy - 70, 30, hc); g.fillStyle = hc; g.beginPath(); g.arc(0, hy - 6, 64, Math.PI, 0); g.fill(); }
  else if (o.hair === 'white') { g.fillStyle = hc; g.beginPath(); g.arc(0, hy - 4, 64, Math.PI * 1.05, Math.PI * 1.95); g.fill(); rr(g, -66, hy - 20, 22, 60, 10, hc); rr(g, 44, hy - 20, 22, 60, 10, hc); }
  else if (o.hair !== 'none') { g.fillStyle = hc; g.beginPath(); g.arc(0, hy - 8, 64, Math.PI * 1.02, Math.PI * 1.98); g.fill(); rr(g, -64, hy - 30, 128, 22, 10, hc); }
  const ex = o.side ? [14, 40] : [-22, 22];
  for (const e of ex) { if (o.eyes === 'closed') { g.strokeStyle = '#2a1c18'; g.lineWidth = 5; g.beginPath(); g.moveTo(e - 9, hy - 2); g.lineTo(e + 9, hy - 2); g.stroke(); }
    else if (o.eyes === 'glow') { g.save(); g.shadowColor = '#e8f0ff'; g.shadowBlur = 18; circ(g, e, hy - 2, 9, '#eef4ff'); g.restore(); }
    else if (o.eyes !== 'none') { circ(g, e, hy - 2, 7, '#1a1214'); } }
  if (o.mouth === 'smile') { g.strokeStyle = o.eyes === 'glow' ? '#eef4ff' : '#3a2220'; g.lineWidth = 5; g.beginPath(); g.arc(o.side ? 26 : 0, hy + 18, 22, 0.15 * Math.PI, 0.85 * Math.PI); g.stroke(); }
  if (o.glasses) { g.strokeStyle = '#d9d9e0'; g.lineWidth = 4; for (const e of ex) { g.beginPath(); g.arc(e, hy - 2, 15, 0, 7); g.stroke(); } }
  g.restore(); }
// «el otro»: la cosa del espejo (silueta negra, ojos blancos, sonrisa)
const other = (g, x, y, s, o = {}) => person(g, x, y, s, { col: P.ink, skin: '#05070f', hairCol: '#020308', eyes: 'glow', mouth: o.smile ? 'smile' : null, ...o });

function candle(g, x, y, s, t, a = 1) { g.save(); g.globalAlpha = a; const f = 1 + Math.sin(t * 13) * 0.06 + Math.sin(t * 7.3) * 0.05;
  const gl = g.createRadialGradient(x, y - 40 * s, 10, x, y - 40 * s, 420 * s * f); gl.addColorStop(0, 'rgba(255,190,90,.55)'); gl.addColorStop(1, 'rgba(255,150,60,0)'); g.fillStyle = gl; g.fillRect(x - 500 * s, y - 520 * s, 1000 * s, 1000 * s);
  rr(g, x - 14 * s, y - 30 * s, 28 * s, 70 * s, 6 * s, '#efe6d0'); g.save(); g.translate(x, y - 42 * s); g.scale(f, f); g.fillStyle = '#ffd27a'; g.beginPath(); g.ellipse(0, 0, 10 * s, 22 * s, 0, 0, 7); g.fill(); g.fillStyle = '#fff6d8'; g.beginPath(); g.ellipse(0, 4 * s, 4 * s, 9 * s, 0, 0, 7); g.fill(); g.restore(); g.restore(); }
function mirror(g, x, y, w, h, inner, o = {}) { g.save(); rr(g, x - 18, y - 18, w + 36, h + 36, 16, o.frame || '#3b4a80');
  g.beginPath(); g.roundRect(x, y, w, h, 8); g.clip(); const gr = g.createLinearGradient(x, y, x + w, y + h); gr.addColorStop(0, '#22346e'); gr.addColorStop(1, '#0d1638'); g.fillStyle = gr; g.fillRect(x, y, w, h);
  if (inner) inner(); dirt(g, x, y, w, h, Math.round(x + y)); g.fillStyle = 'rgba(200,220,255,.07)'; g.beginPath(); g.moveTo(x + w * 0.15, y); g.lineTo(x + w * 0.4, y); g.lineTo(x + w * 0.1, y + h); g.lineTo(x - w * 0.15, y + h); g.fill(); g.restore(); }
function phone(g, x, y, s, screen, o = {}) { g.save(); g.translate(x, y); g.scale(s, s); g.rotate(o.rot || 0); rr(g, -150, -300, 300, 600, 44, '#0c0f1c'); g.save(); g.beginPath(); g.roundRect(-136, -286, 272, 572, 34); g.clip(); screen(g); g.restore(); rr(g, -40, -276, 80, 20, 10, '#000'); g.restore(); }

// ---------- escenarios ----------
function hallway(g, o = {}) { // pasillo en perspectiva hacia un espejo grande al fondo
  g.fillStyle = P.bg2; g.fillRect(0, 0, W, H); const vx = CX, vy = 860, mw = o.mw || 300, mh = o.mh || 470;
  poly(g, [[0, 0], [vx - mw / 2, vy - mh / 2], [vx - mw / 2, vy + mh / 2], [0, H]], P.wall); poly(g, [[W, 0], [vx + mw / 2, vy - mh / 2], [vx + mw / 2, vy + mh / 2], [W, H]], P.wall2);
  poly(g, [[0, H], [vx - mw / 2, vy + mh / 2], [vx + mw / 2, vy + mh / 2], [W, H]], '#0e1740'); poly(g, [[0, 0], [vx - mw / 2, vy - mh / 2], [vx + mw / 2, vy - mh / 2], [W, 0]], '#0b1234');
  g.strokeStyle = 'rgba(80,110,190,.25)'; g.lineWidth = 3; for (let i = 1; i < 6; i++) { const k = i / 6, y = lerp(H, vy + mh / 2, k), x0 = lerp(0, vx - mw / 2, k), x1 = lerp(W, vx + mw / 2, k); g.beginPath(); g.moveTo(x0, y); g.lineTo(x1, y); g.stroke(); }
  for (const [k, side] of [[0.35, -1], [0.62, 1]]) { const x = side < 0 ? lerp(0, vx - mw / 2, k) : lerp(W, vx + mw / 2, k), y0 = lerp(0, vy - mh / 2, k) + 120 * (1 - k), y1 = lerp(H, vy + mh / 2, k) - 40 * (1 - k); const wd = 90 * (1 - k) + 25;
    poly(g, [[x, y0 + 60 * (1 - k)], [x - side * wd, y0 + 80 * (1 - k)], [x - side * wd, y1], [x, y1]], '#121c46'); }
  return { vx, vy, mw, mh }; }
function apartment(g) { g.fillStyle = P.wall; g.fillRect(0, 0, W, H); g.fillStyle = '#0f1840'; g.fillRect(0, 1380, W, 540); g.fillStyle = 'rgba(0,0,0,.25)'; g.fillRect(0, 1360, W, 24); }
function door(g, x, y, w, h, o = {}) { rr(g, x - 20, y - 20, w + 40, h + 20, 6, '#2a3a70'); rr(g, x, y, w, h, 4, o.col || '#31447e'); rr(g, x + 40, y + 50, w - 80, h * 0.36, 6, 'rgba(0,0,0,.12)'); rr(g, x + 40, y + h * 0.48, w - 80, h * 0.44, 6, 'rgba(0,0,0,.12)');
  circ(g, x + w - 46, y + h * 0.52, 16, '#c7b98a'); circ(g, x + w / 2, y + 140, 9, '#0b0f20'); if (o.light) { const gl = g.createLinearGradient(0, y + h - 6, 0, y + h + 70); gl.addColorStop(0, `rgba(255,200,130,${o.light})`); gl.addColorStop(1, 'rgba(255,200,130,0)'); g.fillStyle = gl; g.fillRect(x - 60, y + h - 6, w + 120, 80); g.fillStyle = `rgba(255,214,150,${o.light})`; g.fillRect(x, y + h - 6, w, 6); } }

// ---------- planos ----------
const SC = {
  // 0:00 · 04:52 — el espejo del pasillo; adentro, algo se acerca. Gancho: la regla del monstruo.
  espejo: { draw(g, t, info) { const FL = [0.95, 1.85, 2.7, 3.35], fi = FL.filter(f => t > f).length, inF = FL.some(f => t > f && t < f + 0.13), stay = t > 3.85;
      const SZ = [[0.34, true], [0.5, true], [1.05, false], [1.45, false], [2.05, false]];
      g.save(); zoom(g, 1 + t * 0.03 + (stay ? (t - 3.85) * 0.12 : 0)); const hw = hallway(g);
      mirror(g, hw.vx - hw.mw / 2, hw.vy - hw.mh / 2, hw.mw, hw.mh, () => { g.fillStyle = 'rgba(5,8,22,.55)'; g.fillRect(0, 0, W, H); g.fillStyle = 'rgba(60,90,170,.22)'; g.fillRect(0, 0, W, H);
        if (inF || stay) { const [sc, body] = SZ[stay ? 4 : fi]; if (body) wrong(g, hw.vx + 10, hw.vy + 30, sc, { t, seed: 2 }); else wrong(g, hw.vx, hw.vy + 30, sc, { t, body: false, open: stay ? 0.35 + 0.4 * clamp((t - 3.9) / 0.5) : 0.15, tilt: 0.35, seed: 2 }); } });
      g.restore(); if (inF) { g.fillStyle = 'rgba(0,0,0,.55)'; g.fillRect(0, 0, W, H); }
      if (inF || (stay && t < 4.05)) { rgbSplit(g, 9); slices(g, 60, Math.floor(t * 30)); }
      clock(g, '04:52', info.globalT); common(g, t, info, { capY: 1300 });
      if (t < 0.35) { g.fillStyle = `rgba(0,0,0,${1 - t / 0.35})`; g.fillRect(0, 0, W, H); } } },

  // 0:05 · HACE 5 HORAS — el edificio bajo la lluvia; todas las ventanas se encienden en rojo a la vez
  edificio: { draw(g, t, info) { const gt = info.globalT, ts = wi('hace', 'sonó'), ta = wi('hace', 'apagados'); g.fillStyle = '#070c26'; g.fillRect(0, 0, W, H);
      g.save(); zoom(g, 1.05 + t * 0.012, CX, 900); rr(g, 120, 260, 840, 1500, 6, '#141e4a'); rr(g, 100, 230, 880, 50, 4, '#1b2858');
      const r = rng(11); for (let row = 0; row < 8; row++) for (let col = 0; col < 4; col++) { const x = 170 + col * 200, y = 330 + row * 165, lit = r(), late = r() < 0.3;
        const on = gt > ts + col * 0.04 + row * 0.03 && (!late || gt > ta); const pulse = on ? 0.55 + 0.45 * Math.abs(Math.sin((gt - ts) * 4 + row)) : 0;
        rr(g, x, y, 130, 110, 4, on ? `rgba(255,${50 + 30 * (1 - pulse)},60,${0.35 + 0.6 * pulse})` : (lit > 0.75 ? '#2a3a74' : '#0d1436'));
        g.fillStyle = 'rgba(0,0,0,.25)'; g.fillRect(x + 62, y, 6, 110); }
      rr(g, 470, 1630, 140, 130, 4, '#0b1132'); g.restore(); g.fillStyle = '#05081a'; g.fillRect(0, 1760, W, 160); rain(g, t, 1.2);
      const back = ease.inOut(clamp(t / 0.9)); const mins = Math.round(lerp(4 * 60 + 52, -20, back)); const m2 = ((mins % 1440) + 1440) % 1440; const mm = back < 1 ? `${String(Math.floor(m2 / 60)).padStart(2, '0')}:${String(m2 % 60).padStart(2, '0')}` : '23:40';
      clock(g, mm, gt, { tag: 'HACE 5 HORAS' }); common(g, t, info, { capY: 1300 }); } },

  // 0:10 · la alerta en pantalla completa
  alerta: { draw(g, t, info) { const gt = info.globalT, t1 = wi('alerta', 'Tapa'), t2 = wi('alerta', 'no'); const p = 0.5 + 0.5 * Math.abs(Math.sin(t * 5));
      g.fillStyle = `rgb(${40 + 60 * p},8,16)`; g.fillRect(0, 0, W, H); rain(g, t, 0.4);
      phone(g, CX, 960, 1.5 + t * 0.01, (c) => { c.fillStyle = '#12060a'; c.fillRect(-140, -290, 280, 580); text(c, '23:40', 0, -200, { size: 64, font: FONTS.ui, weight: 900, color: '#fff' });
        rr(c, -124, -130, 248, 300, 20, `rgba(${170 + 70 * p},20,30,.95)`); text(c, '⚠ ALERTA DE', 0, -96, { size: 22, font: FONTS.ui, weight: 900, color: '#fff', spacing: 1 }); text(c, 'EMERGENCIA', 0, -68, { size: 22, font: FONTS.ui, weight: 900, color: '#fff', spacing: 1 });
        if (gt > t1) { const k = pop(gt - t1); c.save(); c.translate(0, -10); c.scale(k, k); text(c, 'TAPA TODOS', 0, -12, { size: 27, font: FONTS.ui, weight: 900, color: '#fff' }); text(c, 'LOS ESPEJOS', 0, 20, { size: 27, font: FONTS.ui, weight: 900, color: '#fff' }); c.restore(); }
        if (gt > t2) { const k = pop(gt - t2); c.save(); c.translate(0, 92); c.scale(k, k); text(c, 'NO LE ABRAS', 0, -14, { size: 25, font: FONTS.ui, weight: 900, color: '#ffe0e0' }); text(c, 'LA PUERTA A NADIE', 0, 16, { size: 22, font: FONTS.ui, weight: 900, color: '#ffe0e0' }); c.restore(); } });
      clock(g, '23:40', gt, { col: P.red, y: 520 }); common(g, t, info, { capY: 1450, vig: 0.5 }); } },

  // 0:14 · la vecina del segundo, mirándose en el espejo del ascensor
  ascensor: { draw(g, t, info) { const gt = info.globalT; g.save(); zoom(g, 1 + t * 0.02, 560, 1000); g.fillStyle = '#18234e'; g.fillRect(0, 0, W, H);
      for (let i = 0; i < 6; i++) { g.fillStyle = i % 2 ? '#1c2858' : '#16214c'; g.fillRect(i * 180, 0, 180, H); } g.fillStyle = '#0e1640'; g.fillRect(0, 1500, W, 420);
      mirror(g, 560, 520, 380, 900, () => { person(g, 740, 1010, 1.25, { col: '#7a3b5e', hair: 'bun', hairCol: '#3a2630', side: true, flip: true, mouth: null }); });
      person(g, 330, 1080, 1.5, { col: '#7a3b5e', hair: 'bun', hairCol: '#3a2630', side: true });
      rr(g, 420, 390, 240, 110, 14, '#05081a'); text(g, '2 ▼', 540, 447, { size: 72, font: 'monospace', weight: 900, color: P.red }); g.restore();
      clock(g, '23:41', gt); common(g, t, info, { capY: 1300 }); } },

  // 0:19 · su reflejo parpadeó primero (ella no)
  parpadeo: { draw(g, t, info) { const gt = info.globalT, tb = wi('parpadeo', 'parpadeó'); g.fillStyle = '#121b44'; g.fillRect(0, 0, W, H);
      g.save(); zoom(g, 1 + t * 0.04, CX, 1000); person(g, 300, 1250, 2.6, { col: '#7a3b5e', hair: 'bun', hairCol: '#3a2630' });
      mirror(g, 560, 360, 470, 1240, () => { const bl = gt > tb && gt < tb + 0.28; person(g, 790, 1250, 2.6, { col: '#7a3b5e', hair: 'bun', hairCol: '#3a2630', eyes: bl ? 'closed' : 'open', mouth: gt > tb + 0.6 ? 'smile' : null }); });
      g.restore(); if (gt > tb + 0.05) { label(g, 'ELLA NO PARPADEÓ', 1400, gt - tb - 0.4, P.red, { size: 44 }); }
      common(g, t, info, { capY: 520 }); } },

  // 0:21 · 7 segundos después… planta baja: vacío
  vacio: { draw(g, t, info) { const gt = info.globalT, t0 = K_('siete').t, tpb = wi('siete', 'baja'), tv = K_('vacio').t; g.fillStyle = '#0f1740'; g.fillRect(0, 0, W, H);
      const op = ease.inOut(clamp((gt - tpb + 0.2) / 0.8));
      g.save(); zoom(g, 1 + t * 0.015, CX, 1050); rr(g, 220, 560, 640, 1000, 8, '#1b2856'); g.fillStyle = '#121c46'; g.fillRect(240, 580, 600, 980);
      mirror(g, 330, 680, 420, 640, () => {}); rr(g, 240, 1460, 600, 100, 0, '#0b1234');
      g.fillStyle = '#2d3e7a'; g.fillRect(240 - op * 300, 580, 300, 980); g.fillRect(540 + op * 300, 580, 300, 980); g.fillStyle = 'rgba(0,0,0,.25)'; g.fillRect(538 + op * 300, 580, 4, 980);
      g.fillStyle = '#0a1030'; g.fillRect(0, 560, 220, 1000); g.fillRect(860, 560, 220, 1000); rr(g, 200, 540, 680, 30, 4, '#2a3a70'); g.restore();
      const secs = Math.min(7, Math.max(0, (gt - t0) * 7 / Math.max(0.5, tpb - t0))); const fl = ['2', '1', 'PB'][Math.min(2, Math.floor(secs / 3))];
      rr(g, 420, 380, 240, 110, 14, '#05081a'); text(g, fl, 540, 437, { size: 70, font: 'monospace', weight: 900, color: P.red });
      if (gt < tv) { g.save(); rr(g, CX - 170, 1180, 340, 120, 20, 'rgba(5,8,26,.88)'); text(g, `0:0${Math.floor(secs)}`, CX, 1242, { size: 92, font: 'monospace', weight: 900, color: '#fff' }); g.restore(); }
      if (gt > tv) label(g, 'VACÍO', 1240, gt - tv, P.red, { size: 96 });
      clock(g, '23:41', gt); common(g, t, info, { capY: 1420 }); } },

  // 0:25 · REGLA 1 — se tapan espejo, ventana y tele
  regla1: { draw(g, t, info) { const gt = info.globalT; g.fillStyle = P.bg; g.fillRect(0, 0, W, H);
      label(g, 'REGLA 1', 560, t - 0.05, '#ffffff', { ink: P.bg, size: 54 }); if (t > 0.6) text(g, 'NADA QUE REFLEJE', CX, 680, { size: 64, font: FONTS.ui, weight: 900, color: '#fff', alpha: clamp((t - 0.6) / 0.3) });
      const items = [['espejo', 'ESPEJO'], ['ventana', 'VENTANA'], ['tele', 'TELE']];
      items.forEach(([w, name], i) => { const tw = wi('regla1', w), y = 900 + i * 220, x = CX; const k = pop(gt - tw + 0.15); if (k <= 0) return; g.save(); g.translate(x, y); g.scale(k, k);
        rr(g, -330, -90, 660, 180, 26, '#16214a'); const ix = -230;
        if (i === 0) { rr(g, ix - 48, -70, 96, 140, 12, '#3b4a80'); rr(g, ix - 36, -58, 72, 116, 8, P.glass); }
        if (i === 1) { rr(g, ix - 66, -60, 132, 120, 6, '#3b4a80'); rr(g, ix - 56, -50, 54, 100, 2, P.glass); rr(g, ix + 2, -50, 54, 100, 2, P.glass); }
        if (i === 2) { rr(g, ix - 70, -50, 140, 92, 10, '#3b4a80'); rr(g, ix - 60, -40, 120, 72, 6, '#05070f'); rr(g, ix - 20, 44, 40, 14, 4, '#3b4a80'); }
        const cov = ease.out(clamp((gt - tw - 0.15) / 0.35)); if (cov > 0) { g.fillStyle = '#d9d2c2'; g.beginPath(); g.moveTo(ix - 80, -80); g.lineTo(ix + 80, -80); g.lineTo(ix + 86, -80 + 165 * cov); g.quadraticCurveTo(ix, -60 + 150 * cov, ix - 86, -80 + 165 * cov); g.fill(); }
        text(g, name, 40, 2, { size: 58, font: FONTS.ui, weight: 900, color: '#fff', align: 'left' }); if (cov > 0.6) text(g, '✓', 270, 2, { size: 64, font: FONTS.ui, weight: 900, color: '#5ee08a' }); g.restore(); });
      common(g, t, info, { capY: 1430, vig: 0.5 }); } },

  // 0:31 · 02:00 bajo la manta, 19 % de batería
  cama: { draw(g, t, info) { const gt = info.globalT, tb = wi('dos', '19'); g.fillStyle = '#0a1030'; g.fillRect(0, 0, W, H);
      g.save(); zoom(g, 1.05 + t * 0.02, CX, 1100); rr(g, 120, 980, 840, 420, 40, '#1a2550'); rr(g, 140, 900, 260, 160, 40, '#2a3a70');
      const gl = g.createRadialGradient(560, 960, 20, 560, 960, 420); gl.addColorStop(0, 'rgba(190,215,255,.55)'); gl.addColorStop(1, 'rgba(190,215,255,0)'); g.fillStyle = gl; g.fillRect(100, 500, 900, 900);
      person(g, 430, 1100, 1.4, { col: P.hood, arm: false }); g.fillStyle = '#26356e'; g.beginPath(); g.moveTo(120, 1060); g.quadraticCurveTo(420, 860, 760, 980); g.quadraticCurveTo(900, 1020, 960, 1100); g.lineTo(960, 1400); g.lineTo(120, 1400); g.fill();
      phone(g, 600, 1000, 0.36, (c) => { c.fillStyle = '#cfe0ff'; c.fillRect(-140, -290, 280, 580); }, { rot: -0.4 }); g.restore();
      clock(g, '02:00', gt); if (gt > tb - 0.1) { const k = pop(gt - tb + 0.1); g.save(); g.translate(CX, 860); g.scale(k, k); rr(g, -150, -60, 300, 120, 22, 'rgba(5,8,26,.9)'); g.strokeStyle = P.red; g.lineWidth = 6; g.strokeRect(-110, -26, 120, 52); rr(g, -104, -20, 24, 40, 4, P.red); rr(g, 12, -12, 10, 24, 2, P.red);
        text(g, '19%', 70, 2, { size: 56, font: FONTS.ui, weight: 900, color: P.red }); g.restore(); }
      common(g, t, info, { capY: 1300 }); } },

  // 0:35 · una pantalla negra también es un espejo
  pantalla: { draw(g, t, info) { const gt = info.globalT, tn = wi('negra', 'negra'), te = wi('negra', 'espejo'); g.fillStyle = '#070b22'; g.fillRect(0, 0, W, H);
      const dark = gt > tn; phone(g, CX, 1000, 1.7, (c) => { if (!dark) { c.fillStyle = '#cfe0ff'; c.fillRect(-140, -290, 280, 580); text(c, '19%', 0, -200, { size: 40, font: FONTS.ui, weight: 900, color: '#22305c' }); return; }
        c.fillStyle = '#04060c'; c.fillRect(-140, -290, 280, 580); c.fillStyle = 'rgba(160,180,230,.08)'; c.beginPath(); c.moveTo(-140, -290); c.lineTo(-20, -290); c.lineTo(-140, 0); c.fill();
        const a = clamp((gt - te + 0.3) / 0.5); c.save(); c.globalAlpha = 0.45 + 0.55 * a; c.fillStyle = 'rgba(70,95,170,.35)'; c.fillRect(-140, -290, 280, 580); person(c, -30, 170, 0.95, { col: '#2a3666', skin: '#46507a', hairCol: '#0a0d1c', eyes: 'open' }); if (gt > te - 0.2) { const pk = ease.out(clamp((gt - te + 0.2) / 0.5)); wrong(c, 150 - pk * 70, -40, 0.85, { t: gt, body: false, open: gt > te + 0.35 ? 0.7 : 0.15, tilt: 0.55, seed: 4 }); } c.restore(); });
      if (gt > te - 0.2 && gt < te + 0.05) { rgbSplit(g, 8); slices(g, 50, Math.floor(gt * 30)); }
      if (dark && gt < te + 0.2) { g.fillStyle = 'rgba(0,0,0,.25)'; g.fillRect(0, 0, W, H); }
      common(g, t, info, { capY: 470 }); } },

  // 0:38 · 02:10 — tocan la puerta; «Ábreme… soy yo»
  puerta: { draw(g, t, info) { const gt = info.globalT, tk = wi('toc', 'tocan'), ta = K_('abreme').t; apartment(g);
      const shake = gt > tk && gt < tk + 1.2 ? Math.sin(gt * 60) * 6 * (Math.floor((gt - tk) * 3.3) % 1 === 0 ? 1 : 0) * Math.exp(-((gt - tk) % 0.3) * 12) : 0;
      g.save(); zoom(g, 1 + t * 0.03, CX, 1000); g.translate(shake, 0); door(g, 330, 560, 420, 820, { light: 0.6 }); g.restore();
      if (gt > tk) ['TOC', 'TOC', 'TOC'].forEach((s, i) => { const tt = gt - tk - i * 0.3; if (tt > 0 && tt < 1.4) text(g, s, CX + (i - 1) * 230, 470 + i * 20, { size: 84, font: FONTS.ui, weight: 900, color: '#fff', alpha: clamp(1 - tt / 1.4), spacing: 3 }); });
      if (gt > ta) { const k = pop(gt - ta); g.save(); g.translate(CX, 1500 - 200); g.scale(k, k); rr(g, -260, -40, 520, 80, 20, 'rgba(5,8,26,.85)'); for (let i = 0; i < 22; i++) { const hh = 8 + Math.abs(Math.sin(gt * 12 + i * 0.8) * Math.sin(gt * 4 + i)) * 50 * (gt < ta + K_('abreme').d ? 1 : 0.1); rr(g, -220 + i * 20, -hh / 2, 12, hh, 4, '#cfe0ff'); } g.restore(); }
      clock(g, '02:10', gt); common(g, t, info, { capY: 1430 - 0 }); } },

  // 0:43 · es mi voz — pero yo estoy aquí adentro
  adentro: { draw(g, t, info) { const gt = info.globalT, ta = wi('mivoz', 'adentro'); apartment(g); door(g, 640, 560, 340, 820, { light: 0.6 });
      g.save(); zoom(g, 1 + t * 0.03, 380, 1100); person(g, 330, 1080, 1.7, { col: P.hood, side: true, eyes: 'open' }); g.restore();
      const wv = (y, lab, col) => { rr(g, 180, y - 70, 720, 140, 20, 'rgba(5,8,26,.85)'); text(g, lab, 210, y - 38, { size: 26, font: FONTS.ui, weight: 900, color: col, align: 'left', spacing: 2 }); for (let i = 0; i < 30; i++) { const hh = 6 + Math.abs(Math.sin(i * 1.7) * Math.cos(i * 0.6)) * 60; rr(g, 210 + i * 22, y + 12 - hh / 2, 12, hh, 4, col); } };
      if (t > 0.2) wv(520, 'VOZ DE AFUERA', '#cfe0ff'); if (t > 0.6) wv(680, 'MI VOZ', '#ffffff'); if (t > 1.0) label(g, '100% IGUAL', 840, t - 1.0, P.red, { size: 46, x: 170 });
      if (gt > ta) { g.fillStyle = `rgba(255,30,40,${0.18 * Math.exp(-(gt - ta) * 3)})`; g.fillRect(0, 0, W, H); }
      common(g, t, info, { capY: 1300 }); } },

  // 0:46 · REGLA 2 — no abras
  regla2: { draw(g, t, info) { const gt = info.globalT, tt = wi('regla2', 'aunque'); g.fillStyle = P.bg; g.fillRect(0, 0, W, H);
      label(g, 'REGLA 2', 560, t - 0.05, '#ffffff', { ink: P.bg, size: 54 }); if (t > 0.5) text(g, 'NO ABRAS', CX, 690, { size: 84, font: FONTS.ui, weight: 900, color: '#fff', alpha: clamp((t - 0.5) / 0.3) });
      g.save(); g.translate(0, 120); door(g, 380, 700, 320, 600, {}); g.strokeStyle = '#c7b98a'; g.lineWidth = 8; g.beginPath(); for (let i = 0; i < 6; i++) { g.moveTo(690, 980 + i * 0); } g.moveTo(560, 980); g.quadraticCurveTo(640, 1030, 700, 980); g.stroke(); g.restore();
      if (gt > tt) label(g, 'AUNQUE LA VOZ SEA LA TUYA', 1340, gt - tt, P.red, { size: 40 });
      common(g, t, info, { capY: 1420, vig: 0.5 }); } },

  // 0:49 · 40 minutos: la sombra de sus pies bajo la puerta… luego nada
  sombra: { draw(g, t, info) { const gt = info.globalT, tn = wi('cuarenta', 'nada'), t0 = K_('cuarenta').t; g.fillStyle = '#121b46'; g.fillRect(0, 0, W, H);
      g.fillStyle = '#2f4280'; g.fillRect(0, 0, W, 1050); g.fillStyle = '#0a0f2a'; g.fillRect(0, 1050, W, 870);
      const gl = g.createLinearGradient(0, 1050, 0, 1500); gl.addColorStop(0, 'rgba(255,205,140,.55)'); gl.addColorStop(1, 'rgba(255,205,140,0)'); g.fillStyle = gl; g.fillRect(0, 1050, W, 450); g.fillStyle = '#ffd59a'; g.fillRect(0, 1040, W, 12);
      const gone = gt > tn - 0.2, br = Math.sin(t * 2.4) * 6; if (!gone) for (const x of [380, 640]) { g.fillStyle = 'rgba(0,0,10,.92)'; g.beginPath(); g.moveTo(x - 70, 1040); g.lineTo(x + 70, 1040); g.lineTo(x + 110 + br, 1500); g.lineTo(x - 110 - br, 1500); g.fill(); }
      const mins = Math.min(40, Math.floor((gt - t0) * 40 / Math.max(1, tn - t0 - 0.4))); rr(g, CX - 200, 620, 400, 150, 24, 'rgba(5,8,26,.88)'); text(g, `${String(mins).padStart(2, '0')}:00`, CX, 698, { size: 104, font: 'monospace', weight: 900, color: gone ? '#5ee08a' : '#fff' });
      text(g, 'MINUTOS', CX, 800, { size: 30, font: FONTS.ui, weight: 900, color: 'rgba(255,255,255,.7)', spacing: 6 });
      clock(g, mins < 40 ? '02:' + String(10 + Math.floor(mins * 0.98)).padStart(2, '0') : '02:50', gt, { y: 470 }); common(g, t, info, { capY: 1300 }); } },

  // 0:54 · 04:52 — por la mirilla: don Ernesto, 80 años, sin celular
  ernesto: { draw(g, t, info) { const gt = info.globalT; g.fillStyle = '#03040b'; g.fillRect(0, 0, W, H);
      g.save(); g.beginPath(); g.arc(CX, 1000, 470, 0, 7); g.clip(); g.translate(CX, 1000); g.scale(1.25, 1.25); g.translate(-CX, -1000); const hw = hallway(g, { mw: 220, mh: 340 }); g.fillStyle = 'rgba(90,120,200,.18)'; g.fillRect(0, 0, W, H);
      mirror(g, hw.vx - 110, hw.vy - 170, 220, 340, () => {}); const wx = lerp(300, 470, clamp(t / 7)); candle(g, wx + 105, 1010, 1.4, t); person(g, wx, 1150, 1.45, { col: '#5b5048', hair: 'white', hairCol: '#e8e6e0', glasses: true, side: true });
      const fish = g.createRadialGradient(CX, 1000, 320, CX, 1000, 470); fish.addColorStop(0, 'rgba(0,0,0,0)'); fish.addColorStop(1, 'rgba(0,0,0,.6)'); g.setTransform(1, 0, 0, 1, 0, 0); g.fillStyle = fish; g.fillRect(0, 0, W, H); g.restore();
      g.strokeStyle = '#1c2858'; g.lineWidth = 18; g.beginPath(); g.arc(CX, 1000, 470, 0, 7); g.stroke();
      const tags = [['DON ERNESTO', wi('ernesto', 'Ernesto'), '#ffffff', P.bg], ['80 AÑOS', wi('ochenta', 'ochenta'), P.red, '#fff'], ['SIN CELULAR', wi('ochenta', 'celular'), P.red, '#fff'], ['NO LE LLEGÓ LA ALERTA', wi('ochenta', 'alerta'), P.red, '#fff']];
      tags.forEach(([s, at, bg, ink], i) => label(g, s, 1150 + i * 88, gt - at + 0.1, bg, { size: 36, ink }));
      clock(g, '04:52', gt, { y: 470 }); common(g, t, info, { capY: 610 }); } },

  // 1:01 · camina con una vela, directo al espejo grande del pasillo
  pasillo: { draw(g, t, info) { const gt = info.globalT; g.fillStyle = '#0d1538'; g.fillRect(0, 0, W, H); g.fillStyle = '#16214c'; g.fillRect(0, 500, W, 900); g.fillStyle = '#0a1030'; g.fillRect(0, 1400, W, 520);
      for (let i = 0; i < 4; i++) { rr(g, 40 + i * 230 - t * 20, 640, 120, 640, 6, '#121c46'); }
      const mx = 760; const wx = lerp(220, 520, clamp(t / 3.6));
      mirror(g, mx, 560, 260, 840, () => { person(g, mx + 260 - (wx - 220) * 0.25 + 40, 1080, 1.0, { col: '#5b5048', hair: 'white', hairCol: '#e8e6e0', glasses: true, side: true, flip: true }); candle(g, mx + 260 - (wx - 220) * 0.25 - 30, 990, 0.9, t, 0.9);
        g.save(); g.globalAlpha = 0.25 + 0.75 * clamp(t / 3); wrong(g, mx + 175, 990, 0.72, { t: gt, tilt: 0.45, seed: 3 }); g.restore(); }, { frame: '#4a5a90' });
      g.save(); g.translate(wx, 0); candle(g, 70, 990, 1.0, t); person(g, 0, 1080, 1.05, { col: '#5b5048', hair: 'white', hairCol: '#e8e6e0', glasses: true, side: true }); g.restore();
      clock(g, '04:53', gt, { y: 470 }); common(g, t, info, { capY: 1560 - 160 }); } },

  // 1:05 · adentro del espejo, algo se acerca al vidrio — una mano se apoya desde dentro
  vidrio: { draw(g, t, info) { const gt = info.globalT, tv = wi('algo', 'vidrio', 0, true) + 0.02, ta = wi('algo', 'algo'); g.fillStyle = '#070b22'; g.fillRect(0, 0, W, H);
      const hit = gt >= tv, ht = gt - tv;
      if (!hit) { const steps = [ta - 0.1, ta + 0.45, ta + 0.85], st = steps.filter(x => gt > x).length, jerk = steps.some(x => gt > x && gt < x + 0.07);
        g.save(); zoom(g, 1 + t * 0.05, CX, 1000); mirror(g, 140, 420, 800, 1180, () => { candle(g, 360, 1180, 2.0, t, 0.9); person(g, 300, 1300, 2.0, { col: '#5b5048', hair: 'white', hairCol: '#e8e6e0', glasses: true, side: true, flip: true, eyes: 'closed' });
          const S = [[760, 1200, 0.55, true], [700, 1150, 0.85, true], [640, 900, 1.7, false], [600, 880, 2.4, false]][st]; if (S[3]) wrong(g, S[0], S[1], S[2], { t: gt, seed: 5 }); else wrong(g, S[0], S[1], S[2], { t: gt, body: false, open: 0.25 + st * 0.12, tilt: 0.4, seed: 5 }); });
        g.restore(); if (jerk) { rgbSplit(g, 10); slices(g, 70, Math.floor(gt * 30)); } }
      else { const sh = Math.exp(-ht * 7) * 38; g.save(); g.translate((Math.sin(gt * 97) * sh), Math.cos(gt * 71) * sh); g.fillStyle = '#02030a'; g.fillRect(-60, -60, W + 120, H + 120);
        g.save(); zoom(g, 1.12 - Math.min(ht, 0.5) * 0.1, CX, 980); wrong(g, CX, 930, 4.3, { t: gt, body: false, open: 1, pupil: 2.2, tilt: 0.22, seed: 5 });
        g.translate(CX + 300, 1420); g.rotate(-0.35); g.fillStyle = 'rgba(225,232,245,.92)'; rr(g, -70, -40, 140, 150, 55, 'rgba(225,232,245,.92)'); for (let i = 0; i < 4; i++) rr(g, -66 + i * 35, -200, 26, 175, 13, 'rgba(225,232,245,.92)'); rr(g, 74, -10, 30, 95, 14, 'rgba(225,232,245,.92)'); g.restore();
        cracks(g, CX + 300, 1330, 900, clamp(ht / 0.05), 9); g.restore();
        if (ht < 0.07) { g.fillStyle = '#fff'; g.fillRect(0, 0, W, H); } else { rgbSplit(g, 16 * Math.exp(-ht * 4) + 4); if (ht < 0.3) slices(g, 120, Math.floor(gt * 30)); g.fillStyle = `rgba(255,20,30,${0.22 * Math.exp(-ht * 5)})`; g.fillRect(0, 0, W, H); } }
      common(g, t, info, { capY: 470 }); } },

  // 1:08 · dilema A/B estilo videojuego
  dilema: { draw(g, t, info) { const gt = info.globalT, tb = wi('ab', 'o'); g.fillStyle = '#060a1e'; g.fillRect(0, 0, W, H); const hw = hallway(g); g.fillStyle = 'rgba(4,6,16,.72)'; g.fillRect(0, 0, W, H); candle(g, hw.vx - 40, hw.vy + 120, 0.6, t, 0.8);
      if (t < 0.4) cracks(g, CX + 300, 1330, 900, 1 - t / 0.4, 9);
      text(g, '¿QUÉ HAGO?', CX, 600, { size: 96, font: FONTS.ui, weight: 900, color: '#fff', alpha: clamp(t / 0.3), spacing: 3 });
      const btn = (y, col, L, l1, l2, at) => { const k = pop(gt - at, 0.35); if (k <= 0) return; g.save(); g.translate(CX, y); g.scale(k, k); g.shadowColor = col; g.shadowBlur = 40; rr(g, -350, -110, 700, 220, 30, col); g.shadowBlur = 0; rr(g, -350, 80, 700, 30, 0, 'rgba(0,0,0,.2)');
        rr(g, -320, -70, 120, 140, 22, 'rgba(255,255,255,.95)'); text(g, L, -260, 2, { size: 96, font: FONTS.ui, weight: 900, color: col });
        text(g, l1, 60, -30, { size: 56, font: FONTS.ui, weight: 900, color: '#fff' }); text(g, l2, 60, 34, { size: 40, font: FONTS.ui, weight: 900, color: 'rgba(255,255,255,.9)' }); g.restore(); };
      btn(860, '#e5323b', 'A', 'SALIR', 'a taparle los ojos', Math.max(K_('ab').t, info.shot.start + 0.15)); btn(1130, '#2d6cf0', 'B', 'QUEDARME', 'encerrado sin mirar', tb);
      if (t > 0.4) { const p = clamp(1 - (t - 0.4) / (K_('ab').d + 0.6)); rr(g, 190, 1300, 700, 14, 7, 'rgba(255,255,255,.15)'); rr(g, 190, 1300, 700 * p, 14, 7, p < 0.3 ? P.red : '#fff'); }
      common(g, t, info, { noCap: true, vig: 0.4 }); } },

  // 1:12 · animación final: el espejo se cubre con una sábana… y algo parpadea debajo — VOTA
  outro: { draw(g, t, info) { g.fillStyle = '#05081a'; g.fillRect(0, 0, W, H); const v = g.createRadialGradient(CX, 640, 40, CX, 640, 900); v.addColorStop(0, 'rgba(45,65,140,.6)'); v.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = v; g.fillRect(0, 0, W, H); rain(g, t, 0.5);
      const mx = CX - 170, my = 400, mw = 340, mh = 470; mirror(g, mx, my, mw, mh, () => { wrong(g, CX, my + 230, 1.55, { t, body: false, open: 0.2 + 0.5 * clamp(t / 0.6), tilt: 0.35, seed: 6 }); });
      const drop = ease.out(clamp((t - 0.15) / 0.55)); g.fillStyle = '#e4dccb'; g.beginPath(); g.moveTo(mx - 40, my - 40); g.lineTo(mx + mw + 40, my - 40); g.lineTo(mx + mw + 50, my - 40 + (mh + 110) * drop); g.quadraticCurveTo(CX, my - 10 + (mh + 60) * drop, mx - 50, my - 40 + (mh + 110) * drop); g.fill();
      if (t > 0.9) { const bl = (t % 2.2) > 2.0; for (const x of [-34, 34]) { g.save(); g.shadowColor = '#fff'; g.shadowBlur = 20; circ(g, CX + x, my + 200, bl ? 2 : 11, '#ffffff'); g.restore(); } }
      if (t > 1.2) { const k = pop(t - 1.2, 0.35); g.save(); g.translate(CX, 1040); g.scale(k, k); g.font = `900 80px "${FONTS.ui}"`; const vw = g.measureText('VOTA').width; rr(g, -vw / 2 - 22, -54, vw + 44, 104, 16, '#fff'); text(g, 'VOTA', 0, 0, { size: 80, font: FONTS.ui, weight: 900, color: '#05081a' }); text(g, 'EN LOS COMENTARIOS', 0, 98, { size: 56, font: FONTS.ui, weight: 900, color: '#fff' }); g.restore(); }
      const chip = (y, col, L1, L2, t0) => { if (t < t0) return; const k = pop(t - t0); g.save(); g.translate(CX, y); g.scale(k, k); rr(g, -330, -42, 660, 84, 20, 'rgba(14,17,34,.95)'); g.strokeStyle = col; g.lineWidth = 5; g.beginPath(); g.roundRect(-330, -42, 660, 84, 20); g.stroke();
        rr(g, -318, -32, 64, 64, 14, col); text(g, L1, -286, 2, { size: 44, font: FONTS.ui, weight: 900, color: '#fff' }); text(g, L2, 30, 2, { size: 33, font: FONTS.ui, weight: 900, color: '#fff' }); g.restore(); };
      chip(1240, '#e5323b', 'A', 'SALES A TAPARLE LOS OJOS', 1.7); chip(1336, '#2d6cf0', 'B', 'TE QUEDAS ENCERRADO', 1.95);
      if (t > 2.4) text(g, 'Sígueme para no perderte la parte 2', CX, 1440, { size: 31, font: FONTS.ui, weight: 800, color: 'rgba(255,255,255,.78)', alpha: clamp((t - 2.5) / 0.3) });
      vig(g, 0.5); filmGrain(g, t); Z.partChip(g, 1); Z.watermark(g);
      const end = info.shot.end - info.shot.start; if (t > end - 0.4) { g.fillStyle = `rgba(0,0,0,${clamp((t - end + 0.4) / 0.4)})`; g.fillRect(0, 0, W, H); } } },
};
for (const shot of E.shots) { const def = SC[shot.params?.scene]; if (def) registerShot(shot.id, { kind: '2d', ...def }); }
