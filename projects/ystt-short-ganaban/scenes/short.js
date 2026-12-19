// short.js — «¿Y si te tocará… si los nazis hubieran ganado?» · Short vertical de Y Si Te Tocará (estilo toon cálido, TOMI).
// Reglas aplicadas (series/APRENDIZAJE.md): cámara viva que empuja con la voz (Z.wordPush), algo nuevo cada pocos segundos,
// sellos «ESTO CASI PASA» / «ESTO PASÓ DE VERDAD» con golpe DESPUÉS de la palabra, fundidos de 0,25 s, textos en zona segura.
// Sin símbolos nazis reales: el régimen usa un emblema inventado (doble cuña negra en círculo blanco). Tono: pesadilla, nunca admiración.
import { E, registerShot, ease, clamp, lerp, text, FONTS, rng, shade } from '/engine/core.js';
import { toonBigFace } from '/engine/toon2d.js';
import * as K from '/projects/ep03-v2/scenes/lib.js';
import * as Z from '/series/safe.js';
import { EDL } from './_edl.js';
const { R, P, C, O, L, T, OL } = K;
const W = 1080, H = 1920, CX = 540;
const CL = EDL.clips;
const norm = (s) => s.toLowerCase().normalize('NFD').replace(/[^a-z0-9]/g, '');
const cid = (i) => CL[i];
// tiempo global de una palabra de la frase i (nth = enésima aparición; end = final de la palabra)
const wi = (i, word, nth = 0, end = false) => { const ws = CL[i].words.filter(w => norm(w.w) === norm(word)); const w = ws[Math.min(nth, ws.length - 1)]; return w ? (end ? w.e : w.s) : CL[i].t; };
const clipsOf = (shot) => CL.filter(c => c.shot === shot);
const pop = (t, d = 0.35) => (t <= 0 ? 0 : ease.outBack(clamp(t / d)));
const YEL = '#f2e94a', RED = '#b3202a', RED2 = '#7a1018', INK = '#2b211c';
const TOMI = K.TOMI_CASUAL;
const SOLDIER = { top: 'uniform', color: '#5a5e58', legs: '#3e423c', shoes: '#1c1a1e', hair: 'side', hairColor: '#3a2a20', hat: 'helmet', hatColor: '#4a4e48' };
const TEACHER = { top: 'uniform', color: '#6a6e68', legs: '#3e423c', shoes: '#1c1a1e', hair: 'side', hairColor: '#6a5a4a', face: 'glasses' };
const KID = (c, h) => ({ top: 'sweater', color: c, legs: '#4a4a5a', shoes: '#2a1a14', hair: 'side', hairColor: h });

// ---------- helpers ----------
const zoom = (g, s, cx = CX, cy = H / 2) => { g.translate(cx, cy); g.scale(s, s); g.translate(-cx, -cy); };
const shake = (g, t, at, d = 0.4, amp = 16) => { const k = t - at; if (k < 0 || k > d) return; const a = amp * (1 - k / d); g.translate(Math.sin(t * 71) * a, Math.cos(t * 53) * a); };
const flash = (g, a, col = '255,255,255') => { if (a > 0) { g.fillStyle = `rgba(${col},${a})`; g.fillRect(0, 0, W, H); } };
function emblem(g, x, y, r) { // emblema inventado del régimen ficticio
  C(g, x, y, r, '#f4efe4', r * 0.06); g.fillStyle = '#16141a';
  for (const dy of [-0.32, 0.18]) { g.beginPath(); g.moveTo(x - r * 0.55, y + r * (dy + 0.22)); g.lineTo(x, y + r * (dy - 0.2)); g.lineTo(x + r * 0.55, y + r * (dy + 0.22)); g.lineTo(x + r * 0.55, y + r * (dy + 0.42)); g.lineTo(x, y + r * dy); g.lineTo(x - r * 0.55, y + r * (dy + 0.42)); g.closePath(); g.fill(); }
}
function banner(g, x, y, w, h, t = 0, ph = 0) { // estandarte rojo colgando
  const sw = Math.sin(t * 1.6 + ph) * 6;
  P(g, [[x, y], [x + w, y], [x + w + sw, y + h], [x + w / 2 + sw, y + h - w * 0.25], [x + sw, y + h]], RED, 4);
  R(g, x - 8, y - 10, w + 16, 16, '#3a2a20', 3, 4); emblem(g, x + w / 2 + sw * 0.5, y + h * 0.38, w * 0.33);
}
function building(g, x, base, w, h, col, o = {}) {
  R(g, x, base - h, w, h, col, 4); const wc = o.night ? '#ffd27a' : '#6d7f8c';
  for (let yy = base - h + 40; yy < base - 70; yy += 90) for (let xx = x + 30; xx < x + w - 50; xx += 80) R(g, xx, yy, 40, 56, (Math.sin(xx * 7 + yy) > 0.3 && o.night) ? wc : shade(col, -0.35), 3, 3);
  R(g, x - 10, base - h - 18, w + 20, 22, shade(col, -0.15), 4);
}
function bigSky(g, top, bot) { const gr = g.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, top); gr.addColorStop(1, bot); g.fillStyle = gr; g.fillRect(0, 0, W, H); }
function vig(g, a = 0.55, col = '0,0,0') { const v = g.createRadialGradient(CX, H * 0.48, 380, CX, H * 0.48, 1200); v.addColorStop(0, `rgba(${col},0)`); v.addColorStop(1, `rgba(${col},${a})`); g.fillStyle = v; g.fillRect(0, 0, W, H); }
function paper(g, x, y, w, h, rot = 0) { g.save(); g.translate(x, y); g.rotate(rot); R(g, -w / 2, -h / 2, w, h, '#f6ecd2', 5, 8); g.strokeStyle = 'rgba(43,33,28,.18)'; g.lineWidth = 3; for (let yy = -h / 2 + 90; yy < h / 2 - 30; yy += 46) { g.beginPath(); g.moveTo(-w / 2 + 40, yy); g.lineTo(w / 2 - 40, yy); g.stroke(); } g.restore(); }
// sello grande centrado (vertical): kind 'real' | 'casi'
function stamp(g, t, kind, y = 470) {
  if (t < 0 || t > 2.6) return; const a = clamp(Math.min(t / 0.06, (2.6 - t) / 0.25)); const s = t < 0.16 ? 2.2 - 1.2 * (t / 0.16) : 1 + 0.03 * Math.exp(-(t - 0.16) * 9) * Math.sin((t - 0.16) * 40);
  const col = kind === 'real' ? '#c0392b' : '#e07a10', l1 = 'ESTO', l2 = kind === 'real' ? 'PASÓ DE VERDAD' : 'CASI PASA';
  g.save(); g.globalAlpha *= a; g.translate(CX, y); g.rotate(-0.07); g.scale(s, s);
  R(g, -330, -92, 660, 184, 'rgba(255,248,232,.95)', 0, 22); g.strokeStyle = col; g.lineWidth = 12; g.beginPath(); g.roundRect(-330, -92, 660, 184, 22); g.stroke();
  g.lineWidth = 4; g.beginPath(); g.roundRect(-310, -72, 620, 144, 14); g.stroke();
  T(g, l1, 0, -36, 46, col, { stroke: 0, spacing: 10 }); T(g, l2, 0, 26, kind === 'real' ? 64 : 76, col, { stroke: 0, spacing: 4 }); g.restore();
}
// tarjeta-dato (número grande + etiqueta) con rebote
function fact(g, t, big, small, y, o = {}) {
  if (t < 0) return; const k = pop(t, 0.4); g.save(); g.translate(CX + (o.x || 0), y); g.rotate(o.rot ?? -0.03); g.scale(k, k);
  g.font = `700 ${o.size || 120}px "${FONTS.title}"`; const w = Math.min(780, Math.max(g.measureText(big).width + 90, 420));
  R(g, -w / 2, -100, w, 200, o.bg || YEL, 7, 26); T(g, big, 0, -22, o.size || 120, o.ink || INK, { stroke: 0 }); T(g, small, 0, 62, 44, o.ink || INK, { stroke: 0, spacing: 2 }); g.restore();
}
function counterNum(t, from, to, d = 0.9) { return Math.round(lerp(from, to, ease.out(clamp(t / d)))); }
const fmt = (n) => n.toLocaleString('es-ES').replace(/,/g, '.');
function bigWord(g, t, str, y, o = {}) { if (t < 0) return; const k = pop(t, 0.3); g.save(); g.translate(CX, y); g.rotate(o.rot ?? 0); g.scale(k, k); T(g, str, 0, 0, o.size || 110, o.col || '#fff8e8', { stroke: o.stroke ?? 18, spacing: 2 }); g.restore(); }

// ---------- capa común ----------
function common(g, t, info, o = {}) {
  vig(g, o.vig ?? 0.45);
  // grano suave
  const r = rng(Math.floor(info.globalT * 24) + 3); g.save(); g.globalAlpha = 0.04; for (let i = 0; i < 220; i++) { g.fillStyle = r() > 0.5 ? '#fff' : '#000'; g.fillRect(r() * W, r() * H, 3, 3); } g.restore();
  if (!o.noCap) for (const c of clipsOf(info.shot.params.scene)) Z.captionClip(g, info.globalT, c, { y: o.capY ?? 1390, box: true, hot: YEL, size: 66 });
  // fundido de 0,25 s entre escenas
  if (info.shot.start > 0 && t < 0.25) { g.fillStyle = `rgba(0,0,0,${0.85 * (1 - t / 0.25)})`; g.fillRect(0, 0, W, H); }
}
// título del gancho (caja amarilla YSTT)
function hookTitle(g, t, gt) { const a = clamp(Math.min(gt / 0.15, (5.3 - gt) / 0.3)); if (a <= 0) return; const k = pop(gt, 0.35);
  g.save(); g.globalAlpha = a; g.translate(CX, 395); g.scale(k, k); g.rotate(-0.02);
  R(g, -390, -88, 780, 176, YEL, 7, 22); T(g, '¿Y SI LOS NAZIS', 0, -34, 62, INK, { stroke: 0 }); T(g, 'HUBIERAN GANADO?', 0, 38, 62, RED, { stroke: 0 }); g.restore(); }
function tomiFace(g, t, cx, cy, r, o = {}) { toonBigFace(g, cx, cy, r, { outfit: TOMI, expr: o.expr || 'neutral', blink: K.blinkAt(t + (o.seed || 0), 3.1), look: o.look, talk: 0, t, tilt: o.tilt || 0 }); }

// ---------- escenas ----------
const SC = {
  // 0 · «¿Y si te tocará despertar en 1962…?»  cara de TOMI despertando, ventana con estandartes rojos
  despertar: { kind: '2d', draw(g, t, info) { const gt = info.globalT;
    const z = 1.04 + 0.02 * t + (Z.wordPush(gt, [wi(0, 'despertar'), wi(0, 'nazis'), wi(0, 'guerra')], { amt: 0.05 }) - 1);
    g.save(); zoom(g, z, CX, 1050);
    bigSky(g, '#d9c7a4', '#bfa784'); for (let x = 0; x < W; x += 120) { g.fillStyle = 'rgba(90,60,40,.06)'; g.fillRect(x, 0, 60, H); }
    // ventana
    g.save(); g.beginPath(); g.roundRect(150, 430, 780, 640, 14); g.clip(); bigSky(g, '#e8b48a', '#f2d2a6');
    building(g, 120, 1100, 330, 560, '#8a8478'); building(g, 470, 1100, 260, 640, '#7a746a'); building(g, 750, 1100, 260, 520, '#8f897c');
    for (const [bx, by, bh, ph] of [[190, 600, 380, 0], [520, 520, 440, 1], [800, 640, 330, 2]]) banner(g, bx, by, 110, bh, t, ph);
    // dirigible con el emblema
    const zx = 1000 - t * 40; O(g, zx, 520, 150, 44, '#9a9a9e', 4); emblem(g, zx - 40, 520, 26); R(g, zx - 20, 560, 50, 18, '#6a6a6e', 3, 4);
    g.restore(); R(g, 150, 430, 780, 640, null, 10, 14); L(g, [[540, 430], [540, 1070]], 12, '#6a4a2a'); L(g, [[150, 750], [930, 750]], 12, '#6a4a2a');
    R(g, 120, 1060, 840, 40, '#8a5a34', 5, 6);
    // TOMI en primer plano (despierta: ojos cerrados → abiertos)
    const awake = gt > 0.9; tomiFace(g, t, CX, 1520, 300, { expr: awake ? (gt > wi(0, 'nazis') ? 'scared' : 'surprised') : 'sleepy', look: awake ? [0.3, -0.5] : [0, 0] });
    g.restore();
    // sello de fecha 1962
    const td = gt - wi(0, '1962', 0, true) - 0.05; if (td > 0) { const k = td < 0.14 ? 1.9 - 0.9 * td / 0.14 : 1; g.save(); g.translate(790, 760); g.rotate(0.12); g.scale(k, k); R(g, -150, -66, 300, 132, 'rgba(255,248,232,.95)', 0, 16); g.strokeStyle = '#c0392b'; g.lineWidth = 9; g.beginPath(); g.roundRect(-150, -66, 300, 132, 16); g.stroke(); T(g, '1962', 0, 4, 86, '#c0392b', { stroke: 0, spacing: 4 }); g.restore(); }
    hookTitle(g, t, gt);
    common(g, t, info, { capY: 1250 });
  } },

  // 1 · «Son las siete… suena un altavoz… el mismo himno»  calle con estandartes, altavoz, soldados marchando
  altavoz: { kind: '2d', draw(g, t, info) { const gt = info.globalT;
    const z = 1.0 + 0.015 * t + (Z.wordPush(gt, [wi(1, 'altavoz'), wi(1, 'himno')], { amt: 0.06 }) - 1);
    g.save(); zoom(g, z, 300, 700);
    bigSky(g, '#cfa98a', '#e9cfaa');
    building(g, -40, 1180, 360, 820, '#86807a'); building(g, 330, 1180, 300, 930, '#77716a'); building(g, 640, 1180, 480, 780, '#8f897e');
    for (const [bx, by, bh, ph] of [[90, 470, 560, 0], [420, 380, 640, 1], [760, 520, 520, 2], [960, 470, 560, 3]]) banner(g, bx, by, 130, bh, t, ph);
    g.fillStyle = '#9a8f80'; g.fillRect(0, 1180, W, H); L(g, [[0, 1180], [W, 1180]], 5);
    g.strokeStyle = 'rgba(43,33,28,.18)'; g.lineWidth = 3; for (let y = 1220; y < H; y += 50) { g.beginPath(); g.moveTo(0, y); g.lineTo(W, y); g.stroke(); }
    // soldados marchando al compás (sin insignias)
    const ms = t * 120; for (let i = 0; i < 7; i++) { const x = ((i * 230 - ms) % 1610 + 1610) % 1610 - 260; const step = Math.sin(t * 7 + i * 0) ; K.guy(g, t, SOLDIER, x, 1430 + Math.abs(step) * -6, { f: -1, pose: 'stand', expr: 'angry', s: 1.35, seed: i, still: true }); }
    // altavoz en poste (primer plano) con ondas
    L(g, [[190, 1200], [190, 520]], 22, '#3a3a40'); g.save(); g.translate(200, 520); g.rotate(-0.25);
    P(g, [[0, -30], [0, 30], [190, 90], [190, -90]], '#5a5e64', 6); R(g, -40, -36, 44, 72, '#3a3a40', 5, 8); g.restore();
    const at = wi(1, 'altavoz'); for (let k = 0; k < 4; k++) { const ph = ((gt - at) * 1.6 + k / 4) % 1; if (gt < at) break; g.strokeStyle = `rgba(255,248,232,${0.8 * (1 - ph)})`; g.lineWidth = 10; g.beginPath(); g.arc(400, 470, 60 + ph * 420, -0.9, 0.3); g.stroke(); }
    g.restore();
    // reloj 7:00 (despertador que NO suena)
    const tc = gt - wi(1, 'siete'); if (tc > 0) { const k = pop(tc); g.save(); g.translate(820, 500); g.scale(k, k); C(g, 0, 0, 110, '#fff8e8', 7); T(g, '7:00', 0, 4, 64, INK, { stroke: 0 }); const tx = gt - wi(1, 'despertador'); if (tx > 0) { g.globalAlpha = clamp(tx / 0.2); L(g, [[-120, -120], [120, 120]], 16, RED); } g.restore(); }
    common(g, t, info);
  } },

  // 2 · «En la escuela te enseñaron… y nunca te enseñaron nada más»
  escuela: { kind: '2d', draw(g, t, info) { const gt = info.globalT;
    const z = 1.0 + 0.02 * t + (Z.wordPush(gt, [wi(2, 'escuela'), wi(2, 'ellos'), wi(2, 'nada')], { amt: 0.05 }) - 1);
    g.save(); zoom(g, z, CX, 800);
    g.fillStyle = '#d8c39a'; g.fillRect(0, 0, W, H); for (let x = 0; x < W; x += 130) { g.fillStyle = 'rgba(90,60,40,.06)'; g.fillRect(x, 0, 8, 1250); }
    g.fillStyle = '#a8794c'; g.fillRect(0, 1250, W, H); L(g, [[0, 1250], [W, 1250]], 5);
    // pizarra con el mapa todo rojo
    R(g, 90, 360, 900, 560, '#7a5a34', 8, 10); R(g, 120, 390, 840, 500, '#2f4a3a', 4, 6);
    g.save(); g.translate(150, 420); g.scale(0.41, 0.41); for (const k in K.MAP) P(g, K.MAP[k], k === 'eu' || k === 'af' || k === 'as' ? '#c84a4a' : (gt > wi(2, 'ganaron') ? '#c84a4a' : '#dfe8d8'), 7); g.restore();
    T(g, '1945:', 300, 820, 54, '#f4f2ea', { stroke: 0 }); T(g, 'GANAMOS', 560, 820, 64, '#ffd84a', { stroke: 0 });
    banner(g, 20, 300, 80, 360, t, 0); banner(g, 980, 300, 80, 360, t, 2);
    // maestro y alumnos
    K.guy(g, t, TEACHER, 860, 1290, { f: -1, pose: 'point', expr: 'angry', s: 1.7 });
    for (const [x, c, h, s] of [[200, '#8a5a8a', '#6a4a2a', 3], [420, '#5a7a4a', '#3a2a20', 5]]) { K.guy(g, t, KID(c, h), x, 1560, { f: 1, pose: 'sit', expr: 'neutral', s: 1.55, seed: s }); R(g, x - 110, 1400, 220, 30, '#8e5a34', 4, 4); }
    K.guy(g, t, TOMI, 640, 1560, { f: 1, pose: 'sit', expr: gt > wi(2, 'nunca') ? 'worried' : 'neutral', s: 1.55, seed: 1 }); R(g, 530, 1400, 220, 30, '#8e5a34', 4, 4);
    g.restore();
    // libro de historia con sello PROHIBIDO
    const tb = gt - wi(2, 'nada', 0, true) - 0.03; if (tb > -0.6) { const k = pop(tb + 0.6, 0.35); g.save(); g.translate(CX, 640); g.scale(k, k); g.rotate(-0.05); R(g, -210, -150, 420, 300, '#3a5a8a', 7, 10); R(g, -180, -120, 360, 60, '#f4efe4', 4, 6); T(g, 'HISTORIA', 0, -88, 42, INK, { stroke: 0 });
      if (tb > 0) { const s = tb < 0.14 ? 2 - tb / 0.14 : 1; g.save(); g.scale(s, s); g.rotate(-0.2); g.strokeStyle = '#c0392b'; g.lineWidth = 10; g.beginPath(); g.roundRect(-230, -50, 460, 120, 14); g.stroke(); T(g, 'PROHIBIDO', 0, 12, 76, '#c0392b', { stroke: 0, spacing: 4 }); g.restore(); } g.restore(); }
    common(g, t, info);
  } },

  // 3 · «Berlín ya no se llama Berlín. Ahora es Germania… una cúpula tan grande… que por dentro lloviera»
  germania: { kind: '2d', draw(g, t, info) { const gt = info.globalT;
    const tG = wi(3, 'Germania'), tCu = wi(4, 'centro') + 0.3, tIn = wi(4, 'dentro') - 0.1;
    if (gt < tCu - 0.3) { // cartel BERLÍN → GERMANIA
      const z = 1.02 + 0.02 * t + (Z.wordPush(gt, [wi(3, 'Berlín', 1), tG], { amt: 0.06 }) - 1);
      g.save(); zoom(g, z, CX, 900); bigSky(g, '#c9a27e', '#e6caa2');
      building(g, -40, 1300, 380, 700, '#857f78'); building(g, 720, 1300, 400, 760, '#7a746c'); banner(g, 120, 700, 120, 480, t, 0); banner(g, 840, 640, 120, 520, t, 2);
      g.fillStyle = '#9a8f80'; g.fillRect(0, 1300, W, H); L(g, [[0, 1300], [W, 1300]], 5);
      L(g, [[CX - 200, 1300], [CX - 200, 900]], 16, '#4a4a50'); L(g, [[CX + 200, 1300], [CX + 200, 900]], 16, '#4a4a50');
      const fall = clamp((gt - tG + 0.15) / 0.35);
      g.save(); g.translate(CX, 800 + fall * 700); g.rotate(fall * 0.5); R(g, -300, -100, 600, 200, '#2e5a3a', 7, 14); T(g, 'BERLÍN', 0, 6, 100, '#f4f2ea', { stroke: 0, spacing: 6 }); g.restore();
      const xs = gt - wi(3, 'Berlín', 1, true); if (xs > 0 && fall < 0.05) { g.globalAlpha = clamp(xs / 0.1); L(g, [[CX - 290, 720], [CX + 290, 880]], 20, RED); L(g, [[CX + 290, 720], [CX - 290, 880]], 20, RED); g.globalAlpha = 1; }
      const gs = gt - tG; if (gs > 0) { const k = pop(gs, 0.4); g.save(); g.translate(CX, 800); g.scale(k, k); R(g, -340, -110, 680, 220, '#16141a', 7, 14); emblem(g, -250, 0, 56); T(g, 'GERMANIA', 50, 6, 96, '#f4efe4', { stroke: 0, spacing: 4 }); g.restore(); }
      g.restore();
      if (gs > 0.6) bigWord(g, gs - 0.6, 'CAPITAL DEL MUNDO', 520, { size: 64, col: YEL, stroke: 14 });
    } else if (gt < tIn) { // la cúpula se levanta y empequeñece la ciudad
      const k = ease.inOut(clamp((gt - tCu + 0.3) / 1.3)); const z = 1 + (Z.wordPush(gt, [tCu + 0.6, wi(4, 'grande')], { amt: 0.05 }) - 1);
      g.save(); zoom(g, z, CX, 1100); bigSky(g, '#b88e6e', '#e6c69c');
      const domeY = 1350 + (1 - k) * 900; // cúpula enorme
      g.save(); g.translate(CX, domeY); P(g, [[-520, 0], [520, 0], [520, -180], [-520, -180]], '#c9c0ae', 6); for (let i = -4; i <= 4; i++) R(g, i * 110 - 18, -180, 36, 180, '#d8d0be', 3);
      g.beginPath(); g.ellipse(0, -180, 470, 560, 0, Math.PI, 0); g.closePath(); g.fillStyle = '#7f9a86'; g.fill(); g.strokeStyle = OL; g.lineWidth = 7; g.stroke();
      g.strokeStyle = 'rgba(43,33,28,.35)'; g.lineWidth = 4; for (let a = -0.8; a <= 0.81; a += 0.2) { g.beginPath(); g.ellipse(0, -180, 470 * Math.abs(Math.sin(a + 1.57)) * 0.98, 560, 0, Math.PI, 0); g.stroke(); }
      R(g, -40, -800, 80, 70, '#c9c0ae', 5, 6); emblem(g, 0, -850, 44); g.restore();
      for (let i = 0; i < 9; i++) building(g, -60 + i * 135, 1420, 120, 170 + (i * 53) % 90, '#8a8478');
      g.fillStyle = '#8f8576'; g.fillRect(0, 1420, W, H); L(g, [[0, 1420], [W, 1420]], 5);
      // escala: TOMI diminuto
      K.guy(g, t, TOMI, 860, 1470, { f: -1, pose: 'handsOnHead', expr: 'shocked', s: 0.6 });
      g.restore();
    } else { // por dentro: nubes y lluvia sobre una multitud diminuta
      const lt = gt - tIn; const z = 1.0 + 0.03 * lt + (Z.wordPush(gt, [wi(4, 'lloviera')], { amt: 0.08 }) - 1);
      g.save(); zoom(g, z, CX, 700); bigSky(g, '#3e4a52', '#6e7a7e');
      g.strokeStyle = 'rgba(20,24,30,.55)'; g.lineWidth = 8; for (let a = 0.2; a < Math.PI - 0.2; a += 0.18) { g.beginPath(); g.moveTo(CX, -300); g.lineTo(CX + Math.cos(a) * 1400, -300 + Math.sin(a) * 1500); g.stroke(); }
      const cl = clamp(lt / 1.0); for (let i = 0; i < 7; i++) { const x = 80 + i * 150 + Math.sin(lt + i) * 20, y = 520 + (i % 2) * 60; for (const [ox, oy, r] of [[0, 0, 80], [70, -30, 95], [150, 0, 75]]) C(g, x + ox - 60, y + oy, r * cl, 'rgba(70,78,88,.95)', 0); }
      const rain = clamp((lt - 0.5) / 0.3); if (rain > 0) { const r = rng(9); g.strokeStyle = `rgba(200,220,240,${0.6 * rain})`; g.lineWidth = 4; for (let i = 0; i < 160; i++) { const x0 = r() * W, sp = 1300 + r() * 500, ph = r(); const y = 580 + ((lt * sp + ph * 900) % 900); g.beginPath(); g.moveTo(x0, y); g.lineTo(x0 - 10, y + 50); g.stroke(); } }
      // multitud diminuta (puntitos de cabeza)
      const r2 = rng(4); for (let i = 0; i < 520; i++) { const x = r2() * W, y = 1300 + r2() * 300; C(g, x, y, 7, ['#3a3f4a', '#6a4a32', '#5a5a62'][i % 3], 0); C(g, x, y - 12, 5, '#e8dcc8', 0); }
      g.fillStyle = '#5a564e'; g.fillRect(0, 1600, W, H); g.restore();
      if (lt > 0.5) bigWord(g, lt - 0.5, '¿LLUVIA ADENTRO?', 470, { size: 74, col: '#cfe2f2', stroke: 16 });
    }
    common(g, t, info);
  } },

  // 4 · ESTO CASI PASA · Hitler firmó la orden · lista en 1950 · casi 300 m · 180.000 personas
  casi: { kind: '2d', draw(g, t, info) { const gt = info.globalT;
    const tO = wi(6, 'orden'), t50 = wi(7, '1950'), t300 = wi(8, '300'), t180 = wi(8, '180');
    g.fillStyle = '#efe0bf'; g.fillRect(0, 0, W, H); for (let x = 0; x < W; x += 130) { g.fillStyle = 'rgba(90,60,40,.05)'; g.fillRect(x, 0, 8, H); }
    if (gt < t300 - 0.3) { // escritorio con la orden firmada
      const z = 1 + 0.02 * t + (Z.wordPush(gt, [tO, t50], { amt: 0.06 }) - 1); g.save(); zoom(g, z, CX, 950);
      g.fillStyle = '#7a4a2a'; g.fillRect(0, 1250, W, H); R(g, -20, 1230, W + 40, 40, '#8e5a34', 5);
      paper(g, CX, 1000, 640, 760, -0.03); T(g, 'ORDEN', CX, 720, 80, INK, { stroke: 0, spacing: 8 }); T(g, 'GERMANIA', CX, 800, 52, RED, { stroke: 0, spacing: 4 });
      // firma que se dibuja
      const sp = clamp((gt - wi(6, 'firmó')) / 0.6); if (sp > 0) { g.save(); g.strokeStyle = '#1a2a5a'; g.lineWidth = 7; g.lineCap = 'round'; g.beginPath(); const n = Math.floor(40 * sp); for (let i = 0; i <= n; i++) { const u = i / 40, x = CX - 200 + u * 400, y = 1180 + Math.sin(u * 22) * 26 * (1 - u * 0.5) - u * 30; i ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke(); g.restore(); }
      // pluma
      const px = CX - 200 + sp * 400; g.save(); g.translate(px + 40, 1130 - sp * 30); g.rotate(0.6); R(g, -10, -160, 20, 170, '#2a2a30', 4, 6); P(g, [[-10, 10], [10, 10], [0, 40]], '#c9a874', 3); g.restore();
      const ts = gt - t50 - 0.05; if (ts > 0) { const s = ts < 0.14 ? 2 - ts / 0.14 : 1; g.save(); g.translate(CX + 120, 900); g.rotate(-0.15); g.scale(s, s); g.strokeStyle = '#c0392b'; g.lineWidth = 9; g.beginPath(); g.roundRect(-210, -70, 420, 140, 16); g.stroke(); T(g, 'LISTA EN', 0, -26, 40, '#c0392b', { stroke: 0, spacing: 4 }); T(g, '1950', 0, 28, 76, '#c0392b', { stroke: 0, spacing: 6 }); g.restore(); }
      g.restore();
    } else { // comparación de tamaño + 180.000 personas
      const lt = gt - t300 + 0.3; const z = 1 + (Z.wordPush(gt, [t300, t180], { amt: 0.05 }) - 1); g.save(); zoom(g, z, CX, 1200);
      bigSky(g, '#d9b48c', '#f0d8b0'); g.fillStyle = '#8f8576'; g.fillRect(0, 1450, W, H); L(g, [[0, 1450], [W, 1450]], 5);
      const k = ease.out(clamp(lt / 1.0)), hD = 1080 * k; // cúpula ~290 m
      g.save(); g.translate(400, 1450); g.beginPath(); g.ellipse(0, 0, 360, hD, 0, Math.PI, 0); g.closePath(); g.fillStyle = '#7f9a86'; g.fill(); g.strokeStyle = OL; g.lineWidth = 7; g.stroke(); g.restore();
      // regla de altura
      L(g, [[820, 1450], [820, 1450 - hD]], 8, INK); for (let i = 0; i <= 6; i++) L(g, [[800, 1450 - hD * i / 6], [840, 1450 - hD * i / 6]], 6, INK);
      // Estatua de la Libertad (~93 m) como referencia, silueta simple
      const hS = 346 * k; g.save(); g.translate(950, 1450); R(g, -40, -hS * 0.35, 80, hS * 0.35, '#8aa89a', 4); P(g, [[-26, -hS * 0.35], [26, -hS * 0.35], [16, -hS * 0.9], [-16, -hS * 0.9]], '#8aa89a', 4); C(g, 0, -hS * 0.93, 18 * k, '#8aa89a', 4); L(g, [[14, -hS * 0.8], [30, -hS]], 8, '#8aa89a'); g.restore();
      if (lt > 0.4) { T(g, '≈ 290 m', 400, 1450 - hD - 60, 70, INK, { stroke: 0 }); T(g, '93 m', 950, 1450 - hS - 70, 40, INK, { stroke: 0 }); }
      g.restore();
      const tc = gt - t180; if (tc > 0) fact(g, tc, fmt(counterNum(tc, 0, 180000)), 'PERSONAS ADENTRO', 520);
    }
    stamp(g, gt - wi(5, 'pasa', 0, true) - 0.02, 'casi', 430);
    common(g, t, info);
  } },

  // 5 · «Al otro lado del mar, Inglaterra cayó. El día de la invasión, los soldados llegaron con una lista.»
  invasion: { kind: '2d', draw(g, t, info) { const gt = info.globalT; const tL = wi(10, 'lista');
    if (gt < wi(10, 'soldados') - 0.2) { // mapa: Inglaterra se tiñe de rojo
      const z = 1.0 + 0.04 * t + (Z.wordPush(gt, [wi(9, 'Inglaterra')], { amt: 0.12 }) - 1);
      g.save(); zoom(g, z, CX, 900); g.fillStyle = '#8ec3d8'; g.fillRect(0, 0, W, H);
      g.save(); g.translate(-700, 500); g.scale(1.6, 1.6); P(g, K.MAP.eu, '#c84a4a', 4); P(g, K.MAP.af, '#e9d9a8', 4); g.restore();
      const red = clamp((gt - wi(9, 'cayó')) / 0.4); const uk = [[500, 540], [560, 470], [610, 520], [600, 640], [640, 720], [560, 760], [520, 690]];
      P(g, uk, red > 0 ? `rgb(${Math.round(lerp(233, 200, red))},${Math.round(lerp(217, 74, red))},${Math.round(lerp(168, 74, red))})` : '#e9d9a8', 5);
      T(g, 'INGLATERRA', 560, 420, 50, '#fff8e8', { stroke: 10 });
      if (red > 0) { for (let i = 0; i < 5; i++) { const p = clamp((gt - wi(9, 'cayó') + 0.4 - i * 0.08) / 0.6); K.arrow(g, 800, 900 + i * 40, lerp(800, 620, p), lerp(900 + i * 40, 700 + i * 10, p), 1, '#16141a', 10); } }
      g.restore();
    } else { // fila de soldados; el oficial lleva la libreta negra
      const z = 1.0 + 0.02 * t + (Z.wordPush(gt, [tL], { amt: 0.1 }) - 1); g.save(); zoom(g, z, 760, 1000);
      bigSky(g, '#8a8f96', '#c4c2bc'); building(g, -40, 1280, 360, 600, '#7a7672'); building(g, 700, 1280, 420, 560, '#86827c');
      g.fillStyle = '#8f8576'; g.fillRect(0, 1280, W, H); L(g, [[0, 1280], [W, 1280]], 5);
      for (let i = 0; i < 4; i++) K.guy(g, t, SOLDIER, 120 + i * 170, 1500, { f: 1, pose: 'stand', expr: 'angry', s: 1.5, seed: i });
      K.guy(g, t, { ...SOLDIER, hat: 'cap', color: '#4a4e48' }, 800, 1520, { f: -1, pose: 'holdFront', expr: 'angry', s: 1.8 });
      const lk = pop(gt - tL, 0.3); if (lk > 0) { g.save(); g.translate(760, 1150); g.scale(lk * 1.4, lk * 1.4); R(g, -60, -80, 120, 160, '#141216', 5, 8); T(g, 'LISTA', 0, 0, 30, '#e8e0cc', { stroke: 0 }); g.restore(); }
      g.restore();
    }
    common(g, t, info);
  } },

  // 6 · ESTO PASÓ DE VERDAD · la lista existe · +2.800 nombres · Churchill · el escritor de «La guerra de los mundos»
  lista: { kind: '2d', draw(g, t, info) { const gt = info.globalT;
    const tN = wi(13, 'nombres'), tCh = wi(14, 'Churchill'), tWe = wi(15, 'escritor');
    g.fillStyle = '#2a2026'; g.fillRect(0, 0, W, H); vig(g, 0.5);
    const z = 1.0 + 0.015 * t + (Z.wordPush(gt, [wi(12, 'existe'), tN, tCh, tWe], { amt: 0.05 }) - 1);
    g.save(); zoom(g, z, CX, 1000);
    // libro negro abierto con nombres que corren
    const open = ease.out(clamp((gt - wi(12, 'lista') + 0.1) / 0.5));
    g.save(); g.translate(CX, 1000);
    R(g, -460, -420, 920, 840, '#16141a', 7, 14);
    g.save(); g.scale(Math.max(0.02, open), 1); R(g, -440, -400, 440, 800, '#efe4c8', 5, 6); g.restore(); R(g, 0, -400, 440, 800, '#efe4c8', 5, 6);
    g.save(); g.beginPath(); g.rect(-430, -390, 860, 780); g.clip();
    const NAMES = ['ABRAHAMS, H.', 'ADAMS, W.', 'ANGELL, N.', 'ATTLEE, C.', 'BAKER, P.', 'BARTLETT, V.', 'BENES, E.', 'BEVIN, E.', 'BRITTAIN, V.', 'CHURCHILL, W.', 'COWARD, N.', 'CROSSMAN, R.', 'DALTON, H.', 'DE GAULLE, C.', 'EDEN, A.', 'FORSTER, E. M.', 'FREUD, S.', 'GOLLANCZ, V.', 'HUXLEY, A.', 'LASKI, H.', 'LAYTON, W.', 'MASARYK, J.', 'NICOLSON, H.', 'PRIESTLEY, J. B.', 'ROBESON, P.', 'RUSSELL, B.', 'SIKORSKI, W.', 'STRACHEY, J.', 'THOMPSON, D.', 'WEST, R.', 'WELLS, H. G.', 'WOOLF, V.'];
    const scroll = gt < tCh - 0.2 ? (gt - wi(12, 'lista')) * 260 : (tCh - 0.2 - wi(12, 'lista')) * 260;
    if (open > 0.5) for (let i = 0; i < 64; i++) { const y = -360 + i * 54 - (scroll % (54 * 32)); if (y < -400 || y > 400) continue; const nm = NAMES[i % 32]; const hot = (gt > tCh - 0.2 && nm.startsWith('CHURCHILL')) || (gt > tWe - 0.2 && nm.startsWith('WELLS'));
      g.font = `700 30px "${FONTS.ui}"`; T(g, nm, i % 2 ? 220 : -220, y, 30, hot ? '#c0392b' : '#3a2a20', { stroke: 0 }); if (hot) { g.strokeStyle = '#c0392b'; g.lineWidth = 6; g.beginPath(); g.ellipse(i % 2 ? 220 : -220, y, 190, 34, 0, 0, 7); g.stroke(); } }
    g.restore(); L(g, [[0, -410], [0, 410]], 6); g.restore();
    T(g, 'SONDERFAHNDUNGSLISTE G.B.', CX, 520, 40, '#e8e0cc', { stroke: 10 });
    g.restore();
    const tc = gt - tN + 0.4; if (tc > 0 && gt < tCh - 0.1) fact(g, tc, '+' + fmt(counterNum(tc, 0, 2800, 0.8)), 'NOMBRES PARA ARRESTAR', 1120, { bg: '#f4efe4', ink: '#c0392b' });
    // Churchill (retrato toon) · H. G. Wells (libro con trípode)
    const tch = gt - tCh + 0.15; if (tch > 0 && gt < tWe - 0.1) { const k = pop(tch, 0.4); g.save(); g.translate(CX, 980); g.scale(k, k); C(g, 0, 0, 300, '#f2e94a', 8); g.save(); g.beginPath(); g.arc(0, 0, 292, 0, 7); g.clip(); toonBigFace(g, 0, 110, 230, { outfit: K.CHURCHILL_BARE, expr: 'angry', blink: K.blinkAt(gt, 3), t: gt }); g.restore(); g.restore(); bigWord(g, tch, 'WINSTON CHURCHILL', 560, { size: 66, col: '#fff8e8' }); }
    const twe = gt - tWe + 0.15; if (twe > 0) { const k = pop(twe, 0.4); g.save(); g.translate(CX, 980); g.rotate(-0.04); g.scale(k, k); R(g, -250, -330, 500, 660, '#3a2a4a', 8, 12); R(g, -220, -300, 440, 140, '#e8dcc0', 4, 6); T(g, 'LA GUERRA', 0, -260, 54, INK, { stroke: 0 }); T(g, 'DE LOS MUNDOS', 0, -200, 46, INK, { stroke: 0 });
      // trípode marciano
      g.save(); g.translate(0, 80); O(g, 0, 0, 120, 60, '#8a9aa8', 6); C(g, 40, -10, 18, '#ff5a4a', 4); for (const [a, b] of [[-60, -170], [0, 0], [60, 170]]) L(g, [[a, 40], [b, 230]], 12, '#8a9aa8'); g.restore(); T(g, 'H. G. WELLS', 0, 290, 50, '#f2e94a', { stroke: 0 }); g.restore(); }
    stamp(g, gt - wi(11, 'verdad', 0, true) - 0.02, 'real', 520);
    common(g, t, info);
  } },

  // 7 · «¿Y por qué tu mundo no es así? Por un error.»  vuelve el color normal: TOMI a cámara
  porque: { kind: '2d', draw(g, t, info) { const gt = info.globalT; const tE = wi(17, 'error');
    const z = 1.02 + 0.03 * t + (Z.wordPush(gt, [wi(16, 'mundo'), tE], { amt: 0.07 }) - 1);
    g.save(); zoom(g, z, CX, 1100); bigSky(g, '#bfe0f2', '#e6f2f8');
    for (const [cx, cy, k] of [[200, 520, 1], [800, 420, 0.8]]) for (const [ox, oy, r] of [[0, 0, 50], [50, -20, 60], [110, 0, 48]]) C(g, cx + ox + t * 10, cy + oy, r * k * 1.4, 'rgba(255,255,255,.9)', 0);
    g.fillStyle = '#8ab060'; g.fillRect(0, 1400, W, H); L(g, [[0, 1400], [W, 1400]], 5);
    tomiFace(g, t, CX, 1350, 330, { expr: gt > tE ? 'surprised' : 'thinking', look: gt > tE ? [0, 0] : [0.5, -0.5] });
    g.restore();
    const te = gt - tE - 0.05; if (te > 0) { shake(g, gt, tE + 0.05, 0.3, 10); bigWord(g, te, 'POR UN ERROR', 560, { size: 110, col: '#ff4a3a', stroke: 20, rot: -0.04 }); }
    common(g, t, info);
  } },

  // 8 · Mayo 1940: +300.000 soldados atrapados en una playa de Francia… y Hitler ordenó detenerse (ALTO)
  dunkerque: { kind: '2d', draw(g, t, info) { const gt = info.globalT;
    const tP = wi(18, 'playa'), t3 = wi(18, '300'), tD = wi(18, 'detenerse');
    const z = 1.0 + 0.012 * t + (Z.wordPush(gt, [wi(18, 'mayo'), t3, tP, tD], { amt: 0.04 }) - 1);
    g.save(); zoom(g, z, CX, 1100);
    bigSky(g, '#9aa8b4', '#d8d0c0'); K.ocean(g, gt, 760); // mar arriba
    g.fillStyle = '#e2cc98'; g.beginPath(); g.moveTo(0, 980); for (let x = 0; x <= W; x += 60) g.lineTo(x, 980 + Math.sin(x * 0.01 + gt) * 12); g.lineTo(W, H); g.lineTo(0, H); g.closePath(); g.fill(); L(g, [[0, 980], [W, 980]], 4);
    // humo en el horizonte
    for (let i = 0; i < 5; i++) { const x = 120 + i * 220, a = 0.5; for (let k = 0; k < 5; k++) C(g, x + Math.sin(gt + k) * 20 + k * 30, 740 - k * 70 - (gt * 20 % 70), 40 + k * 16, `rgba(60,60,66,${a - k * 0.08})`, 0); }
    // multitud de soldados en la playa (cascos)
    const r = rng(5); const n = Math.floor(clamp((gt - t3 + 0.8) / 1.2) * 420) + 60;
    for (let i = 0; i < n; i++) { const x = r() * W, y = 1000 + r() * 460; C(g, x, y, 15, '#6a6a52', 3); O(g, x, y - 10, 19, 9, '#4e5a3e', 3); }
    // colina con tanques detenidos
    g.fillStyle = '#7a8a5a'; g.beginPath(); g.moveTo(0, 1560); g.quadraticCurveTo(540, 1380, W, 1560); g.lineTo(W, H); g.lineTo(0, H); g.closePath(); g.fill(); g.stroke();
    const stop = gt > tD; for (let i = 0; i < 4; i++) { const x = 160 + i * 250 - (stop ? 0 : Math.max(0, tD - gt) * 30), y = 1560 - Math.sin(Math.PI * (160 + i * 250) / W) * 160 + 40; g.save(); g.translate(x, y); R(g, -90, -40, 180, 50, '#5a5e58', 4, 8); R(g, -50, -80, 100, 44, '#5a5e58', 4, 8); L(g, [[40, -60], [150, -66]], 12, OL); for (let w = -70; w <= 70; w += 35) C(g, w, 14, 16, '#3a3a40', 3); g.restore(); }
    g.restore();
    const tm = gt - wi(18, 'mayo'); if (tm > 0) { const k = pop(tm); g.save(); g.translate(CX, 520); g.scale(k, k); g.rotate(-0.03); R(g, -230, -60, 460, 120, '#fff8e8', 6, 14); T(g, 'MAYO 1940', 0, 4, 66, '#c0392b', { stroke: 0, spacing: 3 }); g.restore(); }
    const tc = gt - t3; if (tc > 0 && gt < tD) fact(g, tc, '+' + fmt(counterNum(tc, 0, 300000)), 'SOLDADOS ATRAPADOS', 760, { size: 100, d: 1 });
    // ALTO (después de la palabra)
    const ta = gt - wi(18, 'detenerse', 0, true) - 0.02; if (ta > 0) { const s = ta < 0.14 ? 2.2 - 1.2 * ta / 0.14 : 1; g.save(); g.translate(CX, 800); g.scale(s, s); g.rotate(-0.06); g.beginPath(); for (let i = 0; i < 8; i++) { const a = Math.PI / 8 + i * Math.PI / 4; g.lineTo(Math.cos(a) * 230, Math.sin(a) * 230); } g.closePath(); g.fillStyle = '#c0392b'; g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 14; g.stroke(); T(g, 'ALTO', 0, 8, 120, '#fff', { stroke: 0, spacing: 4 }); g.restore(); }
    common(g, t, info);
  } },

  // 9 · «Tres días.» ESTO PASÓ DE VERDAD · +900 barcos, botes de pesca y yates de vecinos · Dunkerque
  barcos: { kind: '2d', draw(g, t, info) { const gt = info.globalT;
    const t9 = wi(21, '900'), tB = wi(21, 'botes'), tY = wi(21, 'yates'), tDk = wi(21, 'Dunkerque');
    const z = 1.0 + 0.01 * t + (Z.wordPush(gt, [wi(19, 'días'), t9, tB, tY, tDk], { amt: 0.035 }) - 1);
    g.save(); zoom(g, z, CX, 1000);
    bigSky(g, '#b8c8d4', '#f0e2c4'); K.ocean(g, gt, 620);
    g.fillStyle = '#e2cc98'; g.fillRect(0, 1500, W, H); L(g, [[0, 1500], [W, 1500]], 4);
    const r = rng(11); const n = Math.floor(clamp((gt - t9 + 0.5) / 4.5) * 46) + 6;
    for (let i = 0; i < n; i++) { const y = 700 + r() * 760, s = 0.25 + (y - 700) / 760 * 0.55, sp = 40 + r() * 40, x0 = r() * 1600; const x = W + 200 - ((x0 + (gt - 62) * sp) % 1700);
      const kind = i % 4; g.save(); g.translate(x, y); g.scale(s, s);
      if (kind === 0) { P(g, [[-160, 0], [160, 0], [120, 50], [-130, 50]], '#8a5a34', 5); R(g, -40, -70, 90, 70, '#e8e0cc', 4, 4); L(g, [[0, -70], [0, -200]], 6); P(g, [[4, -200], [90, -120], [4, -110]], '#f4efe4', 4); }
      else if (kind === 1) { P(g, [[-180, 0], [190, 0], [140, 46], [-150, 46]], '#f4f2ea', 5); R(g, -60, -50, 140, 50, '#3a6a9a', 4, 10); }
      else if (kind === 2) { P(g, [[-120, 0], [120, 0], [90, 40], [-100, 40]], '#3a6a4a', 5); L(g, [[-60, 0], [-60, -150]], 6); P(g, [[-56, -150], [40, -40], [-56, -30]], '#c9a874', 4); }
      else { K.destroyer(g, 0, 40, 0.5, -1); }
      g.restore(); }
    g.restore();
    // contador de días
    const td = gt - wi(19, 'días'); if (td > -0.5 && gt < t9 - 0.3) { const d = Math.min(3, 1 + Math.floor(Math.max(0, gt - wi(19, 'Tres')) / 0.35)); const k = pop(td + 0.5, 0.35); g.save(); g.translate(CX, 880); g.scale(k, k); R(g, -230, -170, 460, 340, '#fff8e8', 7, 26); R(g, -230, -170, 460, 90, '#c0392b', 7, 26); T(g, 'DÍA', 0, -126, 48, '#fff', { stroke: 0, spacing: 6 }); T(g, String(d) + ' / 3', 0, 50, 140, INK, { stroke: 0 }); g.restore(); }
    const tc = gt - t9; if (tc > 0 && gt < tDk) fact(g, tc, '+' + counterNum(tc, 0, 900, 1.2), 'BARCOS', 1140, { size: 120 });
    if (gt > tB - 0.1 && gt < tDk) K.label(g, gt, 'BOTES DE PESCA', 310, 760, tB - 0.1, 44, '#fff8e8');
    if (gt > tY - 0.1 && gt < tDk) K.label(g, gt, 'YATES DE VECINOS', 760, 900, tY - 0.1, 44, '#fff8e8');
    const tk = gt - tDk; if (tk > 0) bigWord(g, tk, 'DUNKERQUE', 1180, { size: 110, col: YEL, stroke: 20 });
    stamp(g, gt - wi(20, 'verdad', 0, true) - 0.02, 'real', 520);
    common(g, t, info);
  } },

  // 10 · «Si esos barcos no llegan… hoy vivirías aquí.»  regreso al 1962 rojo, cara de TOMI, golpe tras «aquí»
  aqui: { kind: '2d', draw(g, t, info) { const gt = info.globalT; const tA = wi(22, 'aquí', 0, true);
    const z = 1.0 + 0.06 * t + (gt > tA ? 0.12 * ease.out(clamp((gt - tA) / 0.4)) : 0);
    g.save(); shake(g, gt, tA + 0.02, 0.5, 18); zoom(g, z, CX, 1100);
    bigSky(g, '#5a1a1e', '#2a0c10');
    building(g, -40, 1500, 360, 1100, '#3a2a2c', { night: true }); building(g, 330, 1500, 320, 1250, '#2e2224', { night: true }); building(g, 660, 1500, 460, 1000, '#3a2a2c', { night: true });
    for (const [bx, by, bh, ph] of [[80, 480, 700, 0], [420, 330, 800, 1], [760, 560, 640, 2]]) banner(g, bx, by, 140, bh, gt, ph);
    // reflectores
    for (const [x, a0] of [[120, 0.4], [960, -0.4]]) { const a = a0 + Math.sin(gt * 0.8 + x) * 0.2; g.save(); g.translate(x, 1500); g.rotate(a); const gr = g.createLinearGradient(0, 0, 0, -1500); gr.addColorStop(0, 'rgba(255,240,200,.35)'); gr.addColorStop(1, 'rgba(255,240,200,0)'); g.fillStyle = gr; g.beginPath(); g.moveTo(-30, 0); g.lineTo(30, 0); g.lineTo(160, -1500); g.lineTo(-160, -1500); g.closePath(); g.fill(); g.restore(); }
    tomiFace(g, t, CX, 1560, 320, { expr: gt > tA ? 'scared' : 'worried', look: [0, 0] });
    g.restore();
    flash(g, gt > tA ? 0.5 * Math.exp(-(gt - tA - 0.02) * 9) : 0, '255,60,60');
    if (gt > tA) bigWord(g, gt - tA, 'HOY VIVIRÍAS AQUÍ', 560, { size: 92, col: '#fff8e8', stroke: 20 });
    common(g, t, info, { vig: 0.7 });
  } },

  // 11 · «¿Tú qué harías?» A obedecer para sobrevivir · B unirte a la resistencia · Te leo en los comentarios
  dilema: { kind: '2d', draw(g, t, info) { const gt = info.globalT; const tA = wi(24, 'Opción'), tB = wi(25, 'Opción'), tC = wi(26, 'comentarios');
    bigSky(g, '#2a1416', '#140a0c'); vig(g, 0.5);
    const z = 1 + (Z.wordPush(gt, [tA, tB], { amt: 0.03 }) - 1); g.save(); zoom(g, z, CX, 1000);
    bigWord(g, gt - wi(23, 'harías') + 0.3, '¿TÚ QUÉ HARÍAS?', 470, { size: 92, col: YEL, stroke: 18 });
    const card = (lt, y, letter, l1, l2, col, icon, hi) => { if (lt < 0) return; const k = pop(lt, 0.4); g.save(); g.translate(CX, y); g.scale(k * (hi ? 1.04 : 1), k * (hi ? 1.04 : 1));
      R(g, -380, -150, 760, 300, col, 8, 30); C(g, -270, 0, 100, '#fff8e8', 6); T(g, letter, -270, 6, 120, col, { stroke: 0 }); T(g, l1, 90, -42, 58, '#fff8e8', { stroke: 0 }); T(g, l2, 90, 36, 58, '#fff8e8', { stroke: 0 }); icon(); g.restore(); };
    card(gt - tA, 760, 'A', 'OBEDECER PARA', 'SOBREVIVIR', '#5a5e64', () => {}, gt > tA && gt < tB);
    card(gt - tB, 1100, 'B', 'UNIRTE A LA', 'RESISTENCIA', '#b3202a', () => {}, gt > tB && gt < tC);
    g.restore();
    const tc = gt - tC + 0.4; if (tc > 0) { const k = pop(tc); g.save(); g.translate(CX, 1310); g.scale(k, k); R(g, -330, -56, 660, 112, '#fff8e8', 6, 56); P(g, [[-260, 50], [-300, 100], [-210, 52]], '#fff8e8', 0); T(g, '💬 TE LEO EN LOS COMENTARIOS', 0, 4, 40, INK, { stroke: 0 }); g.restore(); }
    common(g, t, info, { noCap: true });
  } },

  // 12 · «Síguenos y guarda este video…»  pedido final
  pedido: { kind: '2d', draw(g, t, info) { const gt = info.globalT; const tS = wi(27, 'Síguenos'), tG = wi(27, 'guarda');
    bigSky(g, '#f2d9a0', '#e8b878'); const r = rng(3); for (let i = 0; i < 40; i++) { const x = r() * W, y = (r() * H + gt * 60 * (0.5 + r())) % H; C(g, x, y, 6 + r() * 8, 'rgba(255,255,255,.5)', 0); }
    tomiFace(g, t, CX, 1640, 300, { expr: 'happy', look: [0, 0] });
    T(g, 'Y SI TE TOCARÁ', CX, 470, 84, INK, { stroke: 0, spacing: 3 });
    const s1 = gt - tS; if (s1 > -0.2) { const k = pop(s1 + 0.2); const pr = gt > tS + 0.9; g.save(); g.translate(CX, 720); g.scale(k * (pr && gt < tS + 1.05 ? 0.92 : 1), k * (pr && gt < tS + 1.05 ? 0.92 : 1)); R(g, -300, -70, 600, 140, pr ? '#7a7a7a' : '#e0302a', 7, 30); T(g, pr ? 'SIGUIENDO ✓' : 'SÍGUENOS', 0, 4, 64, '#fff', { stroke: 0 }); g.restore(); }
    const s2 = gt - tG; if (s2 > -0.2) { const k = pop(s2 + 0.2); const on = gt > tG + 0.6; g.save(); g.translate(CX, 920); g.scale(k, k); R(g, -300, -70, 600, 140, on ? YEL : '#fff8e8', 7, 30); g.save(); g.translate(-200, 0); P(g, [[-30, -45], [30, -45], [30, 45], [0, 20], [-30, 45]], on ? INK : '#fff8e8', 6); g.restore(); T(g, on ? 'GUARDADO' : 'GUÁRDALO', 50, 4, 60, INK, { stroke: 0 }); g.restore(); }
    common(g, t, info, { capY: 1180, vig: 0.3 });
  } },
};
for (const shot of E.shots) { const def = SC[shot.params?.scene]; if (def) registerShot(shot.id, def); }
