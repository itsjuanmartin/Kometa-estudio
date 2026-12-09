// director.js — EP04 «¿Y si toda Sudamérica fuera un solo país?». Every shot in story/shots.json is drawn here.
import { loadPhotos, photoMoment } from '/engine/photo.js';
import { E, registerShot, ease, clamp, lerp, prog, alpha, shade, rng } from '/engine/core.js';
import { POSES, posesAt } from '/engine/rig2d.js';
import { toonBigFace } from '/engine/toon2d.js';
import * as K from './lib.js';
import { SA, CMP, ll } from './geo.js';
const { W, H, GY, R, P, C, O, L, T, OL, guy } = K;

// real lip-sync (timeline/mouth.json from tools/mouth_env.py)
const MOUTH = await (await fetch('/project/timeline/mouth.json')).json().catch(() => ({ fps: 100, v: [] }));
let GT = 0;
const talkNow = () => { const i = GT * MOUTH.fps, a = Math.floor(i), k = i - a; const v0 = MOUTH.v[a] || 0, v1 = MOUTH.v[a + 1] || 0; return Math.min(0.9, (v0 + (v1 - v0) * k) * 0.95); };
const ex = (t, p, d) => K.exprAt(t, p.ex, p.expr || d);
const pop = K.pop;

// ---------- cast ----------
const PRES = { ...K.TOMI, earpiece: false, color: '#2c3550', color2: '#f2c21a', legs: '#2c3550' };
const MINISTER = { top: 'suit', color: '#5a4a3a', color2: '#2a6a4a', legs: '#4a3e30', shoes: '#2a1a14', hair: 'side', hairColor: '#b8b0a4', face: 'glasses' };
const BOLIVAR = { top: 'uniform', color: '#1f2a55', color2: '#c0392b', legs: '#e8e2d0', shoes: '#141418', hair: 'wavy', hairColor: '#1a1210', skin: '#e8c9a0', mustache: true, mustacheColor: '#1a1210' };
const KID1 = { top: 'shirt', color: '#e0302a', legs: '#2e3a5c', shoes: '#141418', hair: 'messy', hairColor: '#2a1e18' };
const KID2 = { top: 'shirt', color: '#f2c21a', legs: '#2a6a4a', shoes: '#141418', hair: 'bun', hairColor: '#4a2e1e' };
const FAN = (c) => ({ top: 'shirt', color: c, legs: '#2e3a5c', shoes: '#141418', hair: 'messy', hairColor: '#2a1e18' });

// ---------- palette / map ----------
const CC = { brasil: '#4fa063', argentina: '#7fb6dc', chile: '#e0574f', peru: '#e88a3c', colombia: '#f2c84a', venezuela: '#b77ad1', ecuador: '#e8b04a', bolivia: '#9cc35a', paraguay: '#5aa0c8', uruguay: '#a8d0ee', guyana: '#6ac0a0', surinam: '#c8a85a', guayana: '#b8b8b0' };
const NAMES = { brasil: 'BRASIL', argentina: 'ARGENTINA', chile: 'CHILE', peru: 'PERÚ', colombia: 'COLOMBIA', venezuela: 'VENEZUELA', ecuador: 'ECUADOR', bolivia: 'BOLIVIA', paraguay: 'PARAGUAY', uruguay: 'URUGUAY' };
const LBL = { brasil: [-52, -10], argentina: [-65, -36], chile: [-71, -26], peru: [-75, -10], colombia: [-73.5, 4], venezuela: [-66, 7.5], ecuador: [-78.5, -1.5], bolivia: [-64.5, -17], paraguay: [-58, -23], uruguay: [-56, -33] };
const CITY = { buenosaires: [-58.4, -34.6], saopaulo: [-46.6, -23.5], bogota: [-74.1, 4.7], lima: [-77.0, -12.0], brasilia: [-47.9, -15.8], rio: [-43.2, -22.9], iguazu: [-54.6, -25.6], recife: [-34.9, -8.0], quito: [-78.5, -0.2], caracas: [-66.9, 10.5], panama: [-79.5, 9.0], santiago: [-70.6, -33.4], cusco: [-72, -13.5], asuncion: [-57.6, -25.3] };
const flatten = (o) => Object.values(o).flat();
function shape(g, polys, fill, lw = 4, col = OL) { g.beginPath(); for (const p of polys) { p.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.closePath(); } if (fill) { g.fillStyle = fill; g.fill(); } if (lw) { g.strokeStyle = col; g.lineWidth = lw; g.lineJoin = 'round'; g.stroke(); } }
const UNION = '#3f9a6a';

// o: { x, y, s, merge (0..1), hi: [names], dim: [names], gone: {name: k}, labels: bool|at, cities: [{c, label, at, col}], icons: [...], shake }
function saMap(g, t, o = {}) {
  const x = o.x ?? W / 2, y = o.y ?? H / 2 + 10, s = o.s ?? 1; const m = clamp(o.merge ?? 0);
  g.save(); g.translate(x, y); g.scale(s, s);
  g.save(); g.translate(10, 12); shape(g, flatten(SA), 'rgba(43,33,28,.25)', 0); g.restore();   // drop shadow
  for (const [k, polys] of Object.entries(SA)) {
    let col = CC[k]; if (o.mono) col = o.mono[k] || '#d8cfb8'; col = K.OL && m > 0 ? mixC(col, UNION, m) : col;
    if (o.dim && o.dim.includes(k)) col = '#d8cfb8';
    if (o.hi && o.hi.includes(k)) col = o.hiCol || '#f2c21a';
    let dx = 0, dy = 0; const gk = o.gone?.[k] != null ? clamp((t - o.gone[k]) / 0.8) : 0;
    if (gk > 0) { const c = LBL[k] ? ll(...LBL[k]) : [0, 0]; dx = c[0] * 0.25 * ease.out(gk); dy = c[1] * 0.25 * ease.out(gk); col = mixC(col, '#d8cfb8', gk); }
    if (o.shatter != null && t > o.shatter) { const q = ease.out(clamp((t - o.shatter) / 1.2)), c = LBL[k] ? ll(...LBL[k]) : [0, 0]; dx += c[0] * 0.35 * q; dy += c[1] * 0.35 * q; }
    g.save(); g.translate(dx, dy); shape(g, polys, col, m > 0.95 ? 0 : 4 * (1 - m) + 0.01); g.restore();
  }
  if (m > 0.5) shape(g, flatten(SA), null, 6);
  if (o.labels != null && o.labels !== false && m < 0.6) for (const [k, n] of Object.entries(NAMES)) { const a = typeof o.labels === 'number' ? o.labels : 0; const [lx, ly] = ll(...LBL[k]); if (o.dim && o.dim.includes(k)) continue; K.label(g, t, n, lx, ly, a, k === 'brasil' ? 46 : 26, '#fff8e8'); }
  if (o.union != null) { const k = pop(t, o.union, 0.5); if (k > 0) { const [ux, uy] = ll(-58, -14); g.save(); g.translate(ux, uy); g.scale(k, k); unionFlag(g, 0, 0, 230, t); g.restore(); } }
  for (const c of o.cities || []) { const at = c.at ?? 0, k = pop(t, at, 0.35); if (k <= 0) continue; const [cx, cy] = ll(...CITY[c.c]); g.save(); g.translate(cx, cy); g.scale(k, k); C(g, 0, 0, 16, c.col || '#e0302a', 5); C(g, 0, 0, 5, '#fff', 0); if (c.label) T(g, c.label, c.dx ?? 0, c.dy ?? -44, c.size || 40, '#fff8e8'); if (c.angry != null && t > c.angry) angry(g, t, c.adx ?? 0, 70); g.restore(); }
  for (const ic of o.icons || []) { const k = pop(t, ic.at ?? 0, 0.4); if (k <= 0) continue; const [ix, iy] = ll(...ic.ll); g.save(); g.translate(ix, iy); g.scale(k * (ic.s || 1), k * (ic.s || 1)); ICON[ic.k](g, t); if (ic.label) T(g, ic.label, 0, 110, 38, '#fff8e8'); g.restore(); }
  if (o.lith != null) { const k = clamp((t - o.lith) / 0.8); if (k > 0) { const pts = [[-68.2, -19.5], [-65.5, -25.5], [-69.5, -25]].map(p => ll(...p)); g.save(); g.globalAlpha = 0.85 * k; P(g, pts, '#f2f2ff', 6); g.restore(); } }
  if (o.amazon != null) { const k = clamp((t - o.amazon) / 1.6); if (k > 0) { const pts = [[-75, -4.5], [-70, -3.5], [-65, -3.2], [-60, -3.1], [-55, -2.3], [-50.5, -0.5]].map(p => ll(...p)); const n = Math.max(2, Math.ceil(pts.length * k)); L(g, pts.slice(0, n), 16, OL); L(g, pts.slice(0, n), 10, '#4fb0e8'); } }
  if (o.gran != null) { const k = clamp((t - o.gran) / 0.6); if (k > 0) { g.save(); g.globalAlpha = k; for (const n of ['venezuela', 'colombia', 'ecuador']) shape(g, SA[n], '#f2c21a', 5); const [px, py] = ll(...CITY.panama); C(g, px, py, 26, '#f2c21a', 5); T(g, 'PANAMÁ', px - 20, py - 50, 32, '#fff8e8'); g.restore(); } }
  g.restore();
}
const toRGB = (c) => c[0] === '#' ? [0, 8, 16].map(sh => (parseInt(c.slice(1), 16) >> (16 - sh)) & 255) : c.match(/\d+/g).slice(0, 3).map(Number);
function mixC(a, b, k) { const A = toRGB(a), B = toRGB(b); return `rgb(${A.map((v, i) => Math.round(lerp(v, B[i], k))).join(',')})`; }
function angry(g, t, x, y) { g.save(); g.translate(x, y + Math.sin(t * 12) * 3); O(g, 0, 0, 46, 40, '#e0302a', 4); L(g, [[-18, -14], [-4, -4]], 5); L(g, [[18, -14], [4, -4]], 5); L(g, [[-14, 18], [0, 10], [14, 18]], 5); g.restore(); }
function star(g, x, y, r, col) { const pts = []; for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, rr = i % 2 ? r * 0.45 : r; pts.push([x + Math.cos(a) * rr, y + Math.sin(a) * rr]); } P(g, pts, col, 3); }
function unionFlag(g, x, y, w, t = 0) {   // fictional flag of the union: green field, golden sun, 12 stars
  const h = w * 0.64, wv = (i) => Math.sin(t * 3 + i) * w * 0.02; g.save(); g.translate(x - w / 2, y - h / 2);
  P(g, [[0, wv(0)], [w, wv(2)], [w, h + wv(2)], [0, h + wv(0)]], '#2f8a5a', 5); P(g, [[0, h * 0.72 + wv(0)], [w, h * 0.72 + wv(2)], [w, h + wv(2)], [0, h + wv(0)]], '#2f5fa8', 0);
  C(g, w / 2, h * 0.4, h * 0.17, '#f2c21a', 4); for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2 + t * 0.3; star(g, w / 2 + Math.cos(a) * h * 0.3, h * 0.4 + Math.sin(a) * h * 0.3, h * 0.045, '#fff8e8'); }
  g.restore();
}
// ---------- icons for resources ----------
const ICON = {
  oil(g) { R(g, -40, -60, 80, 110, '#2a2a30', 5, 10); L(g, [[-40, -20], [40, -20]], 4, '#f2c21a'); L(g, [[-40, 20], [40, 20]], 4, '#f2c21a'); O(g, 0, -80, 18, 24, '#2a2a30', 4); },
  lithium(g) { R(g, -30, -60, 60, 120, '#9ad86a', 5, 10); R(g, -14, -76, 28, 16, '#5a6270', 4, 4); P(g, [[6, -36], [-14, 4], [2, 4], [-6, 40], [16, -4], [0, -4]], '#fff8e8', 3); },
  copper(g) { P(g, [[-60, 30], [-20, -40], [40, -30], [60, 30]], '#c8743a', 5); P(g, [[-20, -40], [0, -10], [40, -30]], '#e8945a', 3); },
  soy(g) { O(g, -24, 0, 26, 34, '#e8d07a', 4); O(g, 24, 0, 26, 34, '#e8d07a', 4); O(g, 0, -44, 22, 28, '#d8c06a', 4); },
  coffee(g) { R(g, -40, -30, 80, 70, '#fff8e8', 5, 12); C(g, 46, 4, 18, null, 5); O(g, 0, -30, 40, 10, '#6a3e22', 3); for (let i = 0; i < 3; i++) L(g, [[-18 + i * 18, -48], [-10 + i * 18, -70], [-18 + i * 18, -92]], 4, 'rgba(255,255,255,.8)'); },
  beef(g) { O(g, 0, 0, 60, 40, '#c0392b', 5); O(g, 10, -4, 26, 16, '#f2d0c0', 3); },
  water(g) { P(g, [[0, -70], [40, 0], [30, 40], [0, 56], [-30, 40], [-40, 0]], '#4fb0e8', 5); O(g, -12, 10, 8, 14, 'rgba(255,255,255,.7)', 0); },
  soldier(g) { C(g, 0, -40, 28, '#fbf7ef', 4); O(g, 0, -58, 34, 14, '#4a5a3a', 4); R(g, -30, -12, 60, 70, '#5a6a42', 4, 10); },
};

// ---------- props ----------
function folder(g, x, y, s, t, o = {}) {
  g.save(); g.translate(x, y); g.scale(s, s); g.rotate(o.rot ?? -0.03);
  R(g, -360, -240, 720, 480, '#d9b26a', 6, 12); R(g, -360, -280, 240, 60, '#d9b26a', 6, 10); R(g, -330, -210, 660, 420, '#f6efd8', 4, 6);
  T(g, 'ESTADOS UNIDOS', 0, -120, 62, '#c0392b', { stroke: 0 }); T(g, 'DE SUDAMÉRICA', 0, -40, 62, '#c0392b', { stroke: 0 });
  if (o.secret !== false) { g.save(); g.translate(150, 120); g.rotate(-0.15); g.strokeStyle = '#c0392b'; g.lineWidth = 6; g.strokeRect(-150, -40, 300, 80); T(g, 'MANDATO 001', 0, 2, 40, '#c0392b', { stroke: 0 }); g.restore(); }
  g.restore();
}
function passport(g, x, y, s) { g.save(); g.translate(x, y); g.scale(s, s); R(g, -110, -150, 220, 300, '#2f5fa8', 5, 14); C(g, 0, -20, 50, '#f2c21a', 4); T(g, 'PASAPORTE', 0, 90, 30, '#f2c21a', { stroke: 0 }); T(g, 'SUDAMÉRICA', 0, -110, 26, '#fff8e8', { stroke: 0 }); g.restore(); }
function coin(g, x, y, r, label, col = '#f2c21a', spin = 0) { const sx = Math.max(0.08, Math.abs(Math.cos(spin))); g.save(); g.translate(x, y); g.scale(sx, 1); C(g, 0, 0, r, col, 5); C(g, 0, 0, r * 0.8, null, 3); if (sx > 0.4) T(g, label, 0, 3, r * 0.42, OL, { stroke: 0 }); g.restore(); }
function stamp(g, t, str, x, y, at, o = {}) {
  const lt = t - at; if (lt < 0) return; const col = o.col || '#c0392b', size = o.size || 64, k = lt < 0.16 ? 2 - lt / 0.16 : 1;
  g.save(); g.translate(x, y); g.rotate(o.rot ?? -0.1); g.scale(k, k); g.font = `700 ${size}px "Fredoka"`; const w = g.measureText(str).width + size * 0.9;
  g.fillStyle = o.fill || 'rgba(255,248,232,.92)'; g.fillRect(-w / 2, -size * 0.75, w, size * 1.5); g.strokeStyle = col; g.lineWidth = size * 0.1; g.strokeRect(-w / 2, -size * 0.75, w, size * 1.5);
  T(g, str, 0, 2, size, col, { stroke: 0 }); g.restore();
}
function bubble(g, t, str, x, y, at, o = {}) { const k = pop(t, at, 0.35); if (k <= 0) return; g.save(); g.translate(x, y); g.scale(k, k); g.font = `700 ${o.size || 48}px "Fredoka"`; const w = g.measureText(str).width + 80; O(g, 0, 0, w / 2 + 10, (o.size || 48) * 1.1, '#fff', 5); P(g, [[-20, (o.size || 48) * 0.9], [o.tail ?? -60, (o.size || 48) * 1.9], [20, (o.size || 48) * 0.95]], '#fff', 0); T(g, str, 0, 2, o.size || 48, o.col || OL, { stroke: 0 }); g.restore(); }
function bars(g, t, items, o = {}) {   // items: [label, value, color, at, hi]
  const x0 = o.x ?? 380, y0 = o.y ?? 300, gap = o.gap ?? 120, maxW = o.maxW ?? 1100, vmax = o.max ?? Math.max(...items.map(i => i[1]));
  items.forEach(([lb, v, col, at, hi], i) => { const k = ease.out(clamp((t - (at ?? 0)) / 0.7)); if (t < (at ?? 0)) return; const y = y0 + i * gap, w = Math.max(10, maxW * v / vmax * k);
    T(g, lb, x0 - 30, y + 4, hi ? 50 : 42, hi ? '#f2c21a' : '#fff8e8', { align: 'right' }); R(g, x0, y - 38, w, 76, col, hi ? 7 : 5, 16); if (k > 0.9) T(g, o.fmt ? o.fmt(v) : String(v), x0 + w + 24, y + 4, 44, '#fff8e8', { align: 'left' }); });
}
function paper(g) { g.fillStyle = '#efe0bf'; g.fillRect(-W, -H, W * 3, H * 3); g.strokeStyle = 'rgba(43,33,28,.06)'; g.lineWidth = 2; for (let y = -H; y < H * 2; y += 48) { g.beginPath(); g.moveTo(-W, y); g.lineTo(W * 2, y); g.stroke(); } }
function navy(g) { g.fillStyle = '#1f3048'; g.fillRect(-W, -H, W * 3, H * 3); g.strokeStyle = 'rgba(255,255,255,.05)'; g.lineWidth = 2; for (let x = -W; x < W * 2; x += 80) { g.beginPath(); g.moveTo(x, -H); g.lineTo(x, H * 2); g.stroke(); } for (let y = -H; y < H * 2; y += 80) { g.beginPath(); g.moveTo(-W, y); g.lineTo(W * 2, y); g.stroke(); } }
function sea(g, t) { g.fillStyle = '#5aa6c8'; g.fillRect(-W, -H, W * 3, H * 3); g.strokeStyle = 'rgba(255,255,255,.18)'; g.lineWidth = 4; for (let i = 0; i < 26; i++) { const yy = (i * 97) % 1200 - 60, xx = ((i * 331 + t * 14) % 2300) - 200; g.beginPath(); g.moveTo(xx, yy); g.quadraticCurveTo(xx + 30, yy - 12, xx + 60, yy); g.stroke(); } }
function presOffice(g, t) { K.room(g, 'office'); L(g, [[240, GY], [240, GY - 520]], 8, '#c9a874'); C(g, 240, GY - 526, 10, '#f2c21a', 3); unionFlag(g, 345, GY - 445, 200, t); }
function sepia(g, a = 0.35) { g.fillStyle = `rgba(150,110,60,${a})`; g.fillRect(-W, -H, W * 3, H * 3); }

// ---------- scenes ----------
export const S = {
  // ===== HOOK =====
  hookMap(g, t, d, p) {
    sea(g, t); const m = p.merge != null ? ease.inOut(clamp((t - p.merge) / 1.4)) : (p.merged ? 1 : 0);
    saMap(g, t, { merge: m, labels: p.labels ?? 0.2, union: p.union, s: p.s ?? 1, x: p.mx, shatter: p.shatter });
    if (p.crisis != null) ['CRISIS', 'DIVIDIDOS', 'PEQUEÑOS'].forEach((w, i) => { const at = p.crisis + i * 0.5; if (t > at && (p.no == null || t < p.no)) stamp(g, t, w, 420 + i * 520, 180 + (i % 2) * 760, at, { size: 54, rot: -0.12 + i * 0.1 }); });
    if (p.no != null && t > p.no) stamp(g, t, 'NO', W / 2, 140, p.no, { size: 110, col: '#2a8a4a' });
    if (p.big != null) { const k = pop(t, p.big, 0.4); if (k > 0) { g.save(); g.translate(1520, 200); g.scale(k, k); R(g, -300, -70, 600, 140, '#f2e94a', 7, 70); T(g, 'EL Nº 1 DEL MUNDO', 0, 4, 54, OL, { stroke: 0 }); g.restore(); } }
  },
  sizeCompare(g, t, d, p) {
    navy(g); const sc = p.s ?? 0.62;
    const k0 = pop(t, p.a ?? 0.2, 0.5); if (k0 > 0) { g.save(); g.translate(470, 500); g.scale(sc * k0, sc * k0); saMap(g, t, { x: 0, y: 0, s: 1, merge: 1 }); g.restore(); T(g, 'SUDAMÉRICA', 470, 880, 64, '#f2c21a'); T(g, '17,8 M km²', 470, 950, 50, '#fff8e8'); }
    const cur = t >= (p.dd ?? 99) ? 'dd' : t >= (p.c ?? 99) ? 'c' : t >= (p.b ?? 99) ? 'b' : null;
    const show = (key, x, y, name, km, at) => { const k = pop(t, at, 0.45); if (k <= 0) return; g.save(); g.translate(x, y); g.scale(sc * k, sc * k); shape(g, CMP[key], '#c8c2b4', 5); g.restore(); T(g, name, x, 880, 60, '#fff8e8'); T(g, km, x, 950, 46, '#fff8e8'); };
    if (cur === 'b') show('rusia', 1360, 470, 'RUSIA', '17,1 M km²', p.b);
    if (cur === 'c') show('canada', 1360, 470, 'CANADÁ', '10 M km²', p.c);
    if (cur === 'dd') { show('china', 1090, 470, 'CHINA', '9,6 M km²', p.dd); show('eeuu', 1640, 470, 'EE. UU.', '9,8 M km²', p.dd + 0.2); }
    if (cur) T(g, 'MISMA ESCALA', 1360, 110, 40, '#c8d0e0', { stroke: 0 });
    if (p.crown != null) { const k = pop(t, p.crown, 0.4); if (k > 0) { g.save(); g.translate(470, 110); g.scale(k, k); P(g, [[-90, 40], [-90, -30], [-45, 10], [0, -50], [45, 10], [90, -30], [90, 40]], '#f2c21a', 6); g.restore(); } }
    if (p.lang != null) K.pill(g, t, 'HABLA ESPAÑOL… Y PORTUGUÉS', 1010, p.lang);
  },
  wakeUp(g, t, d, p) {
    K.room(g, 'bedroom', { night: false }); K.bed(g, 760, GY, 1.2);
    const up = p.up ?? 1.2; if (t < up) { toonBigFace(g, 600, GY - 230, 70, { outfit: K.TOMI_CASUAL, expr: 'sleepy', blink: true, t }); R(g, 640, GY - 220, 460, 70, '#6a8aa0', 4, 20); }
    else guy(g, t, K.TOMI_CASUAL, 760, GY + 20, { pose: posesAt(t - up, [[0, 'handsOnHead'], [1.2, 'stand']]), expr: ex(t, p, 'shocked'), s: 1.45 });
    if (p.phone != null) { const ring = t > p.phone ? 1 : 0; K.phone(g, 1300, GY - 160, 1.1, ring, t); }
    if (p.you != null) { const k = pop(t, p.you, 0.4); if (k > 0) { g.save(); g.translate(W / 2 + 380, 260); g.scale(k, k); R(g, -170, -90, 340, 180, '#f2e94a', 8, 40); T(g, 'TÚ', 0, 6, 110, OL, { stroke: 0 }); g.restore(); } }
  },
  desk(g, t, d, p) {
    presOffice(g, t); K.desk(g, 960, GY, 1.8);
    guy(g, t, PRES, 1480, GY + 30, { pose: p.pose || 'crossArms', expr: ex(t, p, 'neutral'), s: 1.4 });
    if (p.clock) { g.save(); g.translate(1600, 260); C(g, 0, 0, 90, '#fff8e8', 6); L(g, [[0, 0], [0, -60]], 8); L(g, [[0, 0], [0, 50]], 6, '#c0392b'); g.restore(); T(g, '6:00', 1600, 400, 50); }
    if (p.folder != null) { const k = pop(t, p.folder, 0.5); if (k > 0) folder(g, 960, 560, 0.9 * k, t); }
    const items = [['12 PAÍSES', p.i1], ['1 BANDERA', p.i2], ['1 PASAPORTE', p.i3], ['1 PRESIDENTE', p.i4]];
    items.forEach(([s, at], i) => { if (at == null) return; const k = pop(t, at, 0.35); if (k <= 0) return; g.save(); g.translate(260 + i * 470, 140); g.scale(k, k); R(g, -210, -56, 420, 112, i === 3 ? '#f2e94a' : '#fff8e8', 6, 30); T(g, s, 0, 3, 50, OL, { stroke: 0 }); g.restore(); });
    if (p.i2 != null && t > p.i2) { const k = pop(t, p.i2, 0.4); g.save(); g.translate(330, 560); g.scale(k, k); unionFlag(g, 0, 0, 260, t); g.restore(); }
    if (p.i3 != null && t > p.i3) passport(g, 1600, 600, pop(t, p.i3, 0.4) * 0.9);
  },
  agenda(g, t, d, p) {
    paper(g); T(g, 'TU AGENDA DE HOY', W / 2, 130, 74, '#c0392b', { stroke: 0 });
    const it = [['LA CAPITAL', p.a], ['EL IDIOMA', p.b], ['EL DINERO', p.c], ['LA SELECCIÓN', p.d]];
    it.forEach(([s, at], i) => { if (at == null || t < at) return; const k = pop(t, at, 0.35); g.save(); g.translate(W / 2 - 360, 290 + i * 150); g.scale(k, k); R(g, -40, -40, 80, 80, '#fff8e8', 6, 10); if (p.check != null && t > p.check + i * 0.25) L(g, [[-24, 0], [-6, 22], [28, -26]], 10, '#2a8a4a'); T(g, s, 80, 4, 64, OL, { stroke: 0, align: 'left' }); g.restore(); });
    if (p.lock != null) { const k = pop(t, p.lock, 0.4); if (k > 0) { g.save(); g.translate(1500, 820); g.scale(k, k); g.rotate(0.06); R(g, -300, -70, 600, 140, '#2a2a30', 6, 20); T(g, 'AL FINAL: BOLÍVAR', 0, 4, 50, '#f2c21a', { stroke: 0 }); g.restore(); } }
  },
  face(g, t, d, p) {
    if (p.bg === 'map') { sea(g, t); saMap(g, t, { merge: 1, s: 0.8, x: 1500 }); } else if (p.bg === 'paper') paper(g); else if (p.bg === 'sepia') { K.sky(g, 'sepia', t); } else presOffice(g, t);
    g.fillStyle = 'rgba(255,248,232,.3)'; g.fillRect(-W, -H, W * 3, H * 3);
    toonBigFace(g, W / 2 + (p.dx || 0), H * 0.52, p.r || 250, { outfit: p.who === 'bolivar' ? BOLIVAR : p.who === 'min' ? MINISTER : PRES, expr: ex(t, p, 'neutral'), blink: K.blinkAt(t, 3.4), look: p.look, talk: p.talk ? talkNow() : 0, t, tilt: p.tilt || 0 });
    if (p.lbl) K.label(g, t, p.lbl, W / 2, 120, p.lblAt ?? 0.2, 60, '#fff8e8');
  },
  // ===== POWER =====
  popBars(g, t, d, p) {
    navy(g); T(g, 'POBLACIÓN (MILLONES)', W / 2, 120, 64, '#fff8e8');
    bars(g, t, [['UNIÓN EUROPEA', 450, '#5a7ab8', p.c ?? 99], ['SUDAMÉRICA', 440, UNION, p.a ?? 0.3, true], ['EE. UU.', 340, '#8a96a8', p.b ?? 99]], { y: 330, gap: 200, max: 470, x: 560 });
  },
  gdp(g, t, d, p) {
    navy(g); T(g, 'LAS ECONOMÍAS MÁS GRANDES', W / 2, 110, 60, '#fff8e8'); T(g, '(billones de dólares al año, aprox.)', W / 2, 175, 36, '#c8d0e0', { stroke: 0 });
    bars(g, t, [['EE. UU.', 30, '#8a96a8', 0.2], ['CHINA', 19, '#8a96a8', 0.35], ['ALEMANIA', 4.7, '#8a96a8', 0.5], ['JAPÓN', 4.2, '#8a96a8', 0.6], ['INDIA', 4.1, '#8a96a8', 0.7], ['SUDAMÉRICA', 4.3, UNION, p.sa ?? 1.0, true]], { y: 280, gap: 125, max: 30, x: 520, fmt: v => (v >= 10 ? v : v.toFixed(1).replace('.', ',')) });
    if (p.rank != null) stamp(g, t, 'TOP 6', 1500, 880, p.rank, { size: 80, col: '#2a8a4a' });
  },
  perCapita(g, t, d, p) { navy(g); T(g, 'RIQUEZA POR PERSONA', W / 2, 140, 64, '#fff8e8'); bars(g, t, [['EE. UU.', 85, '#8a96a8', 0.2], ['ALEMANIA', 55, '#8a96a8', 0.4], ['SUDAMÉRICA', 10, UNION, 0.8, true]], { y: 380, gap: 200, max: 90, x: 560, fmt: v => v + ' mil $' }); if (p.far != null) stamp(g, t, 'NI DE LEJOS', 1400, 900, p.far, { size: 60 }); },
  summit(g, t, d, p) {
    K.room(g, 'embassy'); const at = p.seat ?? 1.0, k = ease.inOut(clamp((t - at) / 1.2));
    O(g, W / 2, GY - 40, 520, 90, '#f2efe6', 5); R(g, W / 2 - 500, GY - 40, 1000, 140, '#f2efe6', 0);
    const cols = ['#8a2a2a', '#2a3a6a', '#3a3a44', '#5a4a3a', '#2a5a4a'];
    for (let i = 0; i < 5; i++) guy(g, t, { top: 'suit', color: cols[i], color2: '#c0392b', legs: '#333', shoes: '#111', hair: 'side', hairColor: ['#3a2a20', '#d8d2c4', '#5a3a20', '#2a1e18', '#9a9590'][i] }, 560 + i * 200, GY - 10, { pose: 'sit', expr: 'neutral', s: 1.05, seed: i });
    guy(g, t, PRES, lerp(1750, 1560, k), lerp(GY + 120, GY - 10, k), { pose: k > 0.9 ? 'sit' : 'stand', expr: k > 0.9 ? 'smirk' : 'worried', s: 1.05 });
    if (p.lbl) K.label(g, t, p.lbl, W / 2, 150, p.lblAt ?? 0.3, 62, '#fff8e8');
  },
  resources(g, t, d, p) {
    sea(g, t); saMap(g, t, { merge: p.merge ?? 0.85, s: 0.98, x: p.mx ?? 760, icons: p.icons || [], lith: p.lith, amazon: p.amazon, hi: p.hi, hiCol: p.hiCol });
    if (p.side) { const k = pop(t, p.sideAt ?? 0.3, 0.4); if (k > 0) { g.save(); g.translate(1480, 300); g.scale(k, k); R(g, -380, -110, 760, 220, '#fff8e8', 7, 30); T(g, p.side[0], 0, -30, 60, '#c0392b', { stroke: 0 }); if (p.side[1]) T(g, p.side[1], 0, 50, 46, OL, { stroke: 0 }); g.restore(); } }
    if (p.side2) { const k = pop(t, p.side2At ?? 1.0, 0.4); if (k > 0) { g.save(); g.translate(1480, 640); g.scale(k, k); R(g, -340, -80, 680, 160, '#f2e94a', 6, 30); T(g, p.side2, 0, 3, 50, OL, { stroke: 0 }); g.restore(); } }
  },
  army(g, t, d, p) {
    K.sky(g, 'day', t); K.ground(g, '#9ab070', 760); const n = Math.floor(clamp(t / 2.5) * 60);
    for (let i = 0; i < n; i++) { const row = Math.floor(i / 12), col = i % 12; g.save(); g.translate(240 + col * 130 + (row % 2) * 60, 640 + row * 90); g.scale(0.9 + row * 0.08, 0.9 + row * 0.08); ICON.soldier(g, t); g.restore(); }
    if (p.lbl != null) { const k = pop(t, p.lbl, 0.4); if (k > 0) { g.save(); g.translate(W / 2, 220); g.scale(k, k); R(g, -520, -80, 1040, 160, '#fff8e8', 7, 40); T(g, '+1.000.000 SOLDADOS', 0, 4, 76, '#c0392b', { stroke: 0 }); g.restore(); } }
    if (p.vs != null) K.pill(g, t, 'EN LA LIGA DE EE. UU. O LA INDIA', 360, p.vs);
  },
  recap(g, t, d, p) {
    presOffice(g, t); K.desk(g, 960, GY, 1.8); guy(g, t, PRES, 1480, GY + 30, { pose: 'think', expr: 'thinking', s: 1.4 });
    const it = [['oil', 'EL MÁS GRANDE'], ['soy', 'COMIDA'], ['lithium', 'LITIO'], ['water', 'AGUA']];
    it.forEach(([ic, s], i) => { const at = (p.at ?? 0.3) + i * (p.step ?? 0.9), k = pop(t, at, 0.35); if (k <= 0) return; g.save(); g.translate(300 + i * 440, 220); g.scale(k, k); R(g, -190, -120, 380, 240, '#fff8e8', 6, 30); g.save(); g.translate(0, -30); ICON[ic](g, t); g.restore(); T(g, s, 0, 80, 40, OL, { stroke: 0 }); g.restore(); });
    if (p.ring != null) K.phone(g, 1500, GY - 360, 0.9, t > p.ring ? 1 : 0, t);
  },
  call(g, t, d, p) {
    g.fillStyle = '#efe0bf'; g.fillRect(-W, -H, W * 3, H * 3); L(g, [[W / 2, -50], [W / 2, H + 50]], 10);
    g.save(); g.beginPath(); g.rect(-W, -H, W / 2 + W, H * 3); g.clip(); presOffice(g, t); g.restore();
    toonBigFace(g, 520, 600, 200, { outfit: PRES, expr: ex(t, p, 'neutral'), blink: K.blinkAt(t, 3), t });
    g.save(); g.beginPath(); g.rect(W / 2, -H, W, H * 3); g.clip(); K.room(g, 'hall', { wall: '#d8e0c8' }); g.restore();
    toonBigFace(g, 1420, 600, 200, { outfit: MINISTER, expr: 'worried', blink: K.blinkAt(t, 2.7), talk: p.mt ? talkNow() : 0, t });
    if (p.q) bubble(g, t, p.q, 1300, 200, p.qAt ?? 0.3, { size: 50 });
  },
  // ===== CAPITAL =====
  capital(g, t, d, p) {
    sea(g, t); saMap(g, t, { merge: 0.6, s: 1, x: 760, labels: false, cities: p.cities || [] });
    if (p.q != null) { const k = pop(t, p.q, 0.4); if (k > 0) { g.save(); g.translate(1460, 230); g.scale(k, k); R(g, -380, -80, 760, 160, '#fff8e8', 7, 40); T(g, '¿DÓNDE VA LA CAPITAL?', 0, 4, 54, OL, { stroke: 0 }); g.restore(); } }
    if (p.easy != null) { stamp(g, t, 'PARECE FÁCIL', 1460, 520, p.easy, { size: 58, col: '#2a8a4a' }); if (p.notEasy != null) stamp(g, t, 'NO LO ES', 1460, 700, p.notEasy, { size: 80 }); }
  },
  brasilia(g, t, d, p) {
    K.sky(g, p.sky || 'day', t); K.ground(g, '#c8a874', 800); const k = clamp((t - (p.build ?? 0.6)) / (p.bd ?? 4));
    for (let i = 0; i < 2; i++) { const h = 520 * ease.out(clamp(k * 1.4 - i * 0.1)); R(g, 860 + i * 120, 800 - h, 70, h, '#f2efe6', 5); for (let y = 800 - h + 30; y < 790; y += 40) L(g, [[868 + i * 120, y], [922 + i * 120, y]], 3, '#9fb8cc'); }
    const kk = ease.out(clamp(k * 1.3 - 0.3)); if (kk > 0) { g.save(); g.translate(560, 800); g.scale(kk, kk); O(g, 0, -60, 180, 60, '#f2efe6', 5); g.restore(); g.save(); g.translate(1460, 800); g.scale(kk, kk); O(g, 0, -60, 160, 70, '#f2efe6', 5); g.restore(); }
    const kc = ease.out(clamp(k * 1.5 - 0.6)); if (kc > 0) { g.save(); g.translate(250, 800); g.scale(kc, kc); for (let i = 0; i < 9; i++) { const a = -Math.PI / 2 + (i - 4) * 0.16; L(g, [[Math.cos(a) * 60, 0], [Math.cos(a) * 30, -260]], 10, '#f2efe6'); } g.restore(); }
    if (p.empty) { for (let i = 0; i < 5; i++) { const x = 300 + i * 350; L(g, [[x, 800], [x - 30, 760], [x + 10, 740]], 5, '#8a7a4a'); } }
    if (p.months != null) { const k2 = pop(t, p.months, 0.4); if (k2 > 0) { g.save(); g.translate(W / 2, 180); g.scale(k2, k2); R(g, -360, -80, 720, 160, '#f2e94a', 7, 40); T(g, '≈ 41 MESES', 0, 4, 84, OL, { stroke: 0 }); g.restore(); } }
    if (p.lbl) K.label(g, t, p.lbl, W / 2, 1000, p.lblAt ?? 0.3, 56, '#fff8e8');
  },
  iguazu(g, t, d, p) {
    K.sky(g, 'day', t); g.fillStyle = '#4f8a4a'; g.fillRect(-W, 260, W * 3, 900);
    for (let i = 0; i < 9; i++) { const x = 160 + i * 200; R(g, x, 300, 150, 520, '#e8f4fa', 4, 30); g.strokeStyle = 'rgba(90,166,200,.6)'; g.lineWidth = 5; for (let y = 320 + ((t * 300) % 40); y < 800; y += 40) { g.beginPath(); g.moveTo(x + 20, y); g.lineTo(x + 130, y); g.stroke(); } }
    g.fillStyle = '#5aa6c8'; g.fillRect(-W, 800, W * 3, 400); for (let i = 0; i < 30; i++) C(g, 140 + i * 60, 810 + Math.sin(t * 6 + i) * 8, 30, 'rgba(255,255,255,.85)', 0);
    if (p.city != null) { const k = clamp((t - p.city) / 2.5); for (let i = 0; i < 9; i++) { const h = (160 + (i * 73) % 220) * ease.out(clamp(k * 1.5 - i * 0.06)); R(g, 120 + i * 200, 280 - h, 120, h, ['#f2efe6', '#e6e0d4', '#d8e0e8'][i % 3], 4); } }
    if (p.lbl) K.label(g, t, p.lbl, W / 2, 140, p.lblAt ?? 0.3, 60, '#fff8e8');
    if (p.flags != null) { const k = pop(t, p.flags, 0.4); if (k > 0) { ['ARGENTINA', 'BRASIL', 'PARAGUAY'].forEach((s, i) => { g.save(); g.translate(460 + i * 500, 960); g.scale(k, k); R(g, -200, -46, 400, 92, '#fff8e8', 5, 30); T(g, s, 0, 3, 44, OL, { stroke: 0 }); g.restore(); }); } }
  },
  sign(g, t, d, p) {
    presOffice(g, t); K.desk(g, 960, GY, 1.8); folder(g, 960, 640, 0.7, t, { secret: false });
    const k = clamp((t - (p.at ?? 0.3)) / 1.0); g.strokeStyle = '#1f2a55'; g.lineWidth = 8; g.lineCap = 'round'; g.beginPath(); for (let i = 0; i <= 40 * k; i++) { const x = 760 + i * 10, y = 780 + Math.sin(i * 0.9) * 18; i ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke();
    const px = 760 + 400 * k, py = 780; g.save(); g.translate(px, py); g.rotate(-0.7); R(g, -10, -200, 20, 200, '#2a2a30', 4, 6); P(g, [[-10, 0], [10, 0], [0, 26]], '#f2c21a', 3); g.restore();
    if (p.next != null) stamp(g, t, 'PROBLEMA Nº 2', 1500, 220, p.next, { size: 60 });
  },
  // ===== LANGUAGE =====
  langMap(g, t, d, p) {
    sea(g, t); const pt = p.pt != null ? clamp((t - p.pt) / 0.6) : 0;
    const mono = {}; for (const k of Object.keys(SA)) mono[k] = k === 'brasil' ? (pt > 0 ? mixC('#e8a63a', '#4fa063', pt) : '#e8a63a') : (k === 'guyana' || k === 'surinam' || k === 'guayana') ? '#b8b8b0' : '#e8a63a';
    saMap(g, t, { mono, s: 1, x: 760, labels: false });
    const leg = [['ESPAÑOL', '#e8a63a', p.es ?? 0.2], ['PORTUGUÉS', '#4fa063', p.pt ?? 99]]; leg.forEach(([s, c, at], i) => { const k = pop(t, at, 0.35); if (k <= 0) return; g.save(); g.translate(1450, 260 + i * 130); g.scale(k, k); R(g, -60, -40, 80, 80, c, 5, 12); T(g, s, 50, 4, 56, '#fff8e8', { align: 'left' }); g.restore(); });
    if (p.half != null) { const k = pop(t, p.half, 0.4); if (k > 0) { g.save(); g.translate(1500, 620); g.scale(k, k); R(g, -330, -90, 660, 180, '#fff8e8', 6, 30); T(g, '¡CASI LA MITAD!', 0, -20, 56, '#c0392b', { stroke: 0 }); T(g, '+200 MILLONES', 0, 48, 44, OL, { stroke: 0 }); g.restore(); } }
    const others = [['QUECHUA', [-72, -14], p.oth], ['GUARANÍ', [-57, -24.5], p.oth != null ? p.oth + 0.5 : null], ['INGLÉS', [-59, 5], p.oth != null ? p.oth + 1.0 : null], ['NEERLANDÉS', [-55, 4], p.oth != null ? p.oth + 1.5 : null]];
    for (const [s, q, at] of others) { if (at == null) continue; const [x, y] = ll(...q); bubble(g, t, s, 760 + x + (s === 'NEERLANDÉS' ? 160 : s === 'INGLÉS' ? -150 : 0), H / 2 + 10 + y - 70, at, { size: 34 }); }
  },
  dilemma(g, t, d, p) {
    navy(g); const sides = [['ESPAÑOL', '#e8a63a', p.a ?? 0.2, 'BRASIL'], ['PORTUGUÉS', '#4fa063', p.b ?? 99, 'EL RESTO']];
    sides.forEach(([s, c, at, who], i) => { const k = pop(t, at, 0.4); if (k <= 0) return; const x = 520 + i * 880; g.save(); g.translate(x, 340); g.scale(k, k); R(g, -340, -90, 680, 180, c, 7, 40); T(g, s, 0, 4, 76, '#fff', { stroke: 0 }); g.restore(); K.label(g, t, who + ' SE OFENDE', x, 600, at + 0.6, 48, '#fff8e8'); if (t > at + 0.6) { g.save(); g.translate(x, 780); g.scale(2.2, 2.2); angry(g, t, 0, 0); g.restore(); } });
    if (p.both != null) { const k = pop(t, p.both, 0.5); if (k > 0) { g.save(); g.translate(W / 2, 920); g.scale(k, k); R(g, -520, -70, 1040, 140, '#f2e94a', 7, 40); T(g, 'VARIOS IDIOMAS OFICIALES', 0, 4, 60, OL, { stroke: 0 }); g.restore(); } }
  },
  kids(g, t, d, p) {
    K.sky(g, 'day', t); K.ground(g, '#8ab060', 840); R(g, 700, 300, 520, 300, '#2f4a3a', 7, 8); T(g, 'HOLA · OLÁ', 960, 450, 70, '#fff8e8', { stroke: 0 });
    guy(g, t, KID1, 520, 1000, { pose: 'wave', expr: 'happy', s: 1.15 }); guy(g, t, KID2, 1400, 1000, { f: -1, pose: 'talk', expr: 'smile', s: 1.15 });
    K.label(g, t, 'LIMA', 520, 1050, 0.2, 40, '#fff8e8'); K.label(g, t, 'RECIFE', 1400, 1050, 0.2, 40, '#fff8e8');
    bubble(g, t, '¿Cómo estás?', 520, 560, p.b1 ?? 0.6); bubble(g, t, 'Tudo bem!', 1400, 560, p.b2 ?? 1.4);
    if (p.lbl) K.pill(g, t, p.lbl, 150, p.lblAt ?? 2.2);
  },
  vote(g, t, d, p) {
    g.fillStyle = '#efe0bf'; g.fillRect(-W, -H, W * 3, H * 3); toonBigFace(g, 420, 620, 220, { outfit: PRES, expr: ex(t, p, 'smile'), blink: K.blinkAt(t, 3), talk: talkNow(), t });
    T(g, 'ESCRIBE EN LOS COMENTARIOS', 1250, 150, 58, OL, { stroke: 0 });
    [['UNIÓN', UNION, p.a ?? 0.6], ['CADA UNO', '#c0392b', p.b ?? 1.4]].forEach(([w, c, at], i) => { const k = pop(t, at, 0.4); if (k <= 0) return; g.save(); g.translate(1250, 400 + i * 260); g.scale(k * (1 + 0.03 * Math.sin(t * 4 + i)), k); R(g, -330, -100, 660, 200, c, 7, 40); T(g, w, 0, 4, 100, '#fff'); g.restore(); });
    if (p.later != null) K.label(g, t, 'AL FINAL TE DIGO LO MÍO', 1250, 960, p.later, 50, '#c0392b');
  },
  // ===== MONEY =====
  coins(g, t, d, p) {
    navy(g); const list = [['REAL', '#4fa063'], ['PESO AR', '#7fb6dc'], ['PESO CL', '#e0574f'], ['SOL', '#e88a3c'], ['GUARANÍ', '#5aa0c8'], ['DÓLAR', '#6a9a4a']];
    list.forEach(([s, c], i) => { const at = (p.at ?? 0.3) + i * (p.step ?? 0.7); const k = pop(t, at, 0.4); if (k <= 0) return; const x = 300 + (i % 3) * 660, y = 330 + Math.floor(i / 3) * 420 + Math.sin(t * 2 + i) * 14; g.save(); g.translate(x, y); g.scale(k, k); coin(g, 0, 0, 150, s, c, t * 1.2 + i); g.restore(); });
    if (p.ecu != null) stamp(g, t, 'ECUADOR: DÓLAR DESDE 2000', W / 2, 1000, p.ecu, { size: 50 });
    if (p.title) K.label(g, t, p.title, W / 2, 110, 0.1, 70, '#f2c21a');
  },
  inflation(g, t, d, p) {
    paper(g); T(g, 'PRECIOS EN 2023', W / 2, 110, 64, OL, { stroke: 0 });
    const k = clamp((t - (p.at ?? 0.6)) / 2.2); const ox = 300, oy = 860, w = 1300, h = 600;
    L(g, [[ox, oy - h - 20], [ox, oy], [ox + w + 30, oy]], 6);
    const ar = (q) => [ox + w * q, oy - 160 - 440 * Math.pow(q, 1.3)], pe = (q) => [ox + w * q, oy - 160 - 10 * q];
    const n = Math.max(2, Math.floor(60 * k)); const pa = [], pp = []; for (let i = 0; i <= n; i++) { const q = i / 60; pa.push(ar(q)); pp.push(pe(q)); }
    L(g, pa, 12, '#7fb6dc'); L(g, pp, 12, '#e88a3c');
    if (k > 0.98) { const [ax, ay] = ar(1), [px, py] = pe(1); T(g, 'ARGENTINA', ax + 20, ay, 46, '#2a5a8a', { stroke: 0, align: 'right' }); T(g, 'PERÚ', px - 20, py - 50, 46, '#a8562a', { stroke: 0, align: 'right' }); }
    if (p.tag != null) { const kt = pop(t, p.tag, 0.4); if (kt > 0) { g.save(); g.translate(620, 330); g.scale(kt, kt); g.rotate(-0.08); R(g, -170, -70, 340, 140, '#fff8e8', 6, 14); const v = t > (p.tag2 ?? 99) ? '300' : '100'; T(g, v, 0, 6, 90, v === '300' ? '#c0392b' : OL, { stroke: 0 }); g.restore(); } }
    if (p.pct != null) stamp(g, t, '+200 %', 1500, 260, p.pct, { size: 90 });
  },
  euro(g, t, d, p) {
    navy(g); const sp = p.split != null ? ease.out(clamp((t - p.split) / 0.8)) : 0;
    g.save(); g.translate(W / 2 - sp * 120, 480); g.rotate(-sp * 0.2); g.beginPath(); g.rect(-200, -200, 200, 400); g.clip(); coin(g, 0, 0, 180, '€', '#d8c06a'); g.restore();
    g.save(); g.translate(W / 2 + sp * 120, 480); g.rotate(sp * 0.2); g.beginPath(); g.rect(0, -200, 200, 400); g.clip(); coin(g, 0, 0, 180, '€', '#d8c06a'); g.restore();
    K.label(g, t, 'GRECIA', 520, 480, 0.3, 64, '#9fd8ff'); K.label(g, t, 'ALEMANIA', 1400, 480, 0.6, 64, '#f2c21a');
    if (p.crisis != null) stamp(g, t, 'CRISIS 2010', W / 2, 160, p.crisis, { size: 70 });
    if (p.crowd != null && t > p.crowd) { K.crowd(g, t, 860, 22, { rows: 2, seed: 7 }); K.label(g, t, 'RECORTES · PARO · PROTESTAS', W / 2, 820, p.crowd + 0.3, 52, '#fff8e8'); }
  },
  surCoin(g, t, d, p) {
    navy(g); const k = pop(t, p.at ?? 0.3, 0.5); if (k > 0) { g.save(); g.translate(W / 2, 520); g.scale(k, k); coin(g, 0, 0, 230, 'SUR', '#f2c21a', Math.sin(t * 1.5) * 0.4); g.restore(); }
    K.label(g, t, 'BRASIL + ARGENTINA · 2023', W / 2, 140, 0.2, 56, '#fff8e8');
    if (p.idea != null) { const q = clamp((t - p.idea) / 1.0); if (q > 0) { g.fillStyle = `rgba(31,48,72,${q * 0.7})`; g.fillRect(-W, -H, W * 3, H * 3); stamp(g, t, 'SE QUEDÓ EN UNA IDEA', W / 2, 900, p.idea + 0.3, { size: 64 }); } }
  },
  plan(g, t, d, p) {
    paper(g); T(g, 'TU PLAN', W / 2, 120, 76, '#c0392b', { stroke: 0 });
    const it = [['1. MONEDA SOLO PARA COMERCIAR', p.a ?? 0.3], ['2. MONEDA ÚNICA… MÁS ADELANTE', p.b ?? 99]];
    it.forEach(([s, at], i) => { const k = pop(t, at, 0.4); if (k <= 0) return; g.save(); g.translate(W / 2, 360 + i * 190); g.scale(k, k); R(g, -640, -70, 1280, 140, i ? '#e6e0d4' : '#fff8e8', 6, 30); T(g, s, 0, 4, 56, OL, { stroke: 0 }); g.restore(); });
    if (p.kids != null) { guy(g, t, KID1, 1500, 1060, { pose: 'wave', expr: 'happy', s: 1.0 }); K.label(g, t, 'TUS NIETOS', 1500, 700, p.kids, 46, '#2a8a4a'); }
    if (p.old != null) guy(g, t, { ...PRES, hairColor: '#d8d2c4' }, 400, 1060, { pose: 'stand', expr: 'smile', s: 1.0 });
  },
  // ===== FOOTBALL =====
  jersey(g, t, d, p) {
    K.sky(g, 'night', t); const stadiumY = 800; g.fillStyle = '#2f7a3a'; g.fillRect(-W, stadiumY, W * 3, 400); for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? '#2f7a3a' : '#368a42'; g.fillRect(i * 260 - 100, stadiumY, 260, 400); }
    K.crowd(g, t, 640, 30, { rows: 2, seed: 4 });
    g.save(); g.translate(W / 2, 470); const k = pop(t, 0.2, 0.5); g.scale(k, k);
    P(g, [[-260, -200], [-120, -250], [120, -250], [260, -200], [330, -60], [230, -20], [210, 260], [-210, 260], [-230, -20], [-330, -60]], UNION, 7);
    T(g, '10', 0, 110, 170, '#f2c21a', { stroke: 10 });
    const n = p.stars ? Math.min(10, Math.floor(clamp((t - p.stars) / 2.5) * 10 + (t > p.stars ? 1 : 0))) : 0; for (let i = 0; i < n; i++) star(g, -180 + i * 40, -170, 22, '#f2c21a');
    g.restore();
    const c = [['BRASIL 5', p.br], ['ARGENTINA 3', p.ar], ['URUGUAY 2', p.uy]]; c.forEach(([s, at], i) => { if (at == null) return; const k2 = pop(t, at, 0.35); if (k2 <= 0) return; g.save(); g.translate(330 + i * 630, 960); g.scale(k2, k2); R(g, -230, -55, 460, 110, '#fff8e8', 6, 30); T(g, s, 0, 3, 52, OL, { stroke: 0 }); g.restore(); });
    if (p.none != null) K.pill(g, t, 'NADIE SE LE ACERCARÍA', 120, p.none);
  },
  worldCup(g, t, d, p) {
    navy(g); T(g, 'MUNDIAL', W / 2, 110, 70, '#f2c21a');
    const teams = ['ARG', 'BRA', 'URU', 'COL', 'ECU', 'PAR']; const m = p.merge != null ? ease.inOut(clamp((t - p.merge) / 1.2)) : 0;
    teams.forEach((s, i) => { const x0 = 260 + i * 280, x = lerp(x0, W / 2, m), k = pop(t, 0.2 + i * 0.15, 0.3); if (k <= 0) return; g.save(); g.translate(x, 520); g.scale(k, k); g.globalAlpha = i === 0 ? 1 : 1 - m * 0.9; R(g, -110, -110, 220, 220, ['#7fb6dc', '#4fa063', '#a8d0ee', '#f2c84a', '#e8b04a', '#5aa0c8'][i], 6, 30); T(g, i === 0 && m > 0.6 ? 'SUD' : s, 0, 6, 64, OL, { stroke: 0 }); g.restore(); });
    if (p.one != null) stamp(g, t, 'SOLO UNA', W / 2, 840, p.one, { size: 90 });
  },
  overStamps(g, t, d, p) {
    K.sky(g, 'night', t); g.fillStyle = '#2f7a3a'; g.fillRect(-W, 800, W * 3, 400); K.crowd(g, t, 640, 30, { rows: 2, seed: 9 });
    g.fillStyle = 'rgba(20,24,40,.45)'; g.fillRect(-W, -H, W * 3, H * 3);
    const it = [['SE ACABARON LOS CLÁSICOS', p.a], ['ADIÓS BRASIL vs ARGENTINA', p.b], ['ADIÓS COPA AMÉRICA', p.c]]; it.forEach(([s, at], i) => { if (at != null) stamp(g, t, s, W / 2 + (i - 1) * 60, 260 + i * 260, at, { size: 62, rot: -0.1 + i * 0.08 }); });
  },
  lineup(g, t, d, p) {
    g.fillStyle = '#2f7a3a'; g.fillRect(-W, -H, W * 3, H * 3); g.strokeStyle = 'rgba(255,255,255,.7)'; g.lineWidth = 6; g.strokeRect(160, 90, 1600, 900); g.beginPath(); g.moveTo(960, 90); g.lineTo(960, 990); g.stroke(); g.beginPath(); g.arc(960, 540, 120, 0, 7); g.stroke(); g.strokeRect(160, 330, 220, 420);
    const pl = [[260, 540, 'POR', '#f2c21a', p.gk], [520, 250, 'DEF', '#a8d0ee', p.df], [520, 430, 'DEF', '#a8d0ee', p.df], [520, 650, 'DEF', '#a8d0ee', p.df], [520, 830, 'DEF', '#a8d0ee', p.df], [880, 330, 'ECU', '#e8b04a', p.mf], [880, 540, 'URU', '#a8d0ee', p.mf], [880, 750, 'ECU', '#e8b04a', p.mf], [1300, 260, 'BRA', '#4fa063', p.fw], [1400, 540, 'ARG', '#7fb6dc', p.fw], [1300, 820, 'COL', '#f2c84a', p.fw]];
    for (const [x, y, s, c, at] of pl) { if (at == null) continue; const k = pop(t, at, 0.35); if (k <= 0) continue; g.save(); g.translate(x, y); g.scale(k, k); C(g, 0, 0, 56, c, 5); T(g, s, 0, 3, 34, OL, { stroke: 0 }); g.restore(); }
    if (p.gkq != null) { bubble(g, t, '¿BRASILEÑO o ARGENTINO?', 520, 140, p.gkq, { size: 40 }); }
    if (p.best != null) K.pill(g, t, 'EL EQUIPO MÁS FUERTE JAMÁS REUNIDO', 1030, p.best);
  },
  protest(g, t, d, p) {
    K.sky(g, 'day', t); K.city(g, t, 760); K.ground(g, '#b8b0a0', 760);
    for (let i = 0; i < 9; i++) { const x = 150 + i * 200, jump = Math.abs(Math.sin(t * 5 + i)) * 20; guy(g, t, FAN(['#f2c84a', '#7fb6dc', '#4fa063', '#e8b04a', '#a8d0ee'][i % 5]), x, 1000 - jump, { pose: 'cheer', expr: 'angry', s: 0.95, seed: i }); }
    for (let i = 0; i < 4; i++) { const x = 300 + i * 440; L(g, [[x, 820], [x, 540]], 8, '#8a6a3a'); R(g, x - 130, 440, 260, 120, '#fff8e8', 5, 8); T(g, ['¡CONVÓCALO!', '¡INJUSTICIA!', '¡FUERA!', '¡LO QUEREMOS!'][i], x, 502, 36, '#c0392b', { stroke: 0 }); }
    if (p.crisis != null) { const k = pop(t, p.crisis, 0.4); if (k > 0) { g.save(); g.translate(W / 2, 160); g.scale(k, k); R(g, -560, -80, 1120, 160, '#f2e94a', 7, 40); T(g, 'CRISIS POR UNA CONVOCATORIA', 0, 4, 60, OL, { stroke: 0 }); g.restore(); } }
  },
  // ===== HISTORY =====
  book(g, t, d, p) {
    presOffice(g, t); K.desk(g, 960, GY, 1.8); const k = ease.inOut(clamp((t - (p.open ?? 0.4)) / 1.0));
    g.save(); g.translate(960, 620); R(g, -400, -180, 800, 360, '#7a2a2a', 6, 14); g.save(); g.scale(lerp(0.05, 1, k), 1); R(g, 0, -170, 380, 340, '#f6efd8', 4, 6); g.restore(); R(g, -380, -170, 380, 340, '#f6efd8', 4, 6); if (k > 0.8) { T(g, '1819', -190, -40, 70, '#c0392b', { stroke: 0 }); T(g, 'GRAN COLOMBIA', 190, -40, 40, OL, { stroke: 0 }); } g.restore();
    if (p.tried != null) stamp(g, t, 'ESTO YA SE INTENTÓ', W / 2, 200, p.tried, { size: 70 });
  },
  granColombia(g, t, d, p) {
    K.sky(g, 'sepia', t); saMap(g, t, { s: 0.95, x: 760, labels: false, mono: Object.fromEntries(Object.keys(SA).map(k => [k, '#d8c49a'])), gran: p.gran ?? 0.8, dim: [] }); sepia(g, 0.12);
    if (p.date) { const k = pop(t, 0.2, 0.4); g.save(); g.translate(1450, 200); g.scale(k, k); R(g, -230, -70, 460, 140, '#fff8e8', 6, 20); T(g, p.date, 0, 4, 76, '#c0392b', { stroke: 0 }); g.restore(); }
    if (p.lbl) K.label(g, t, p.lbl, 1450, 380, p.lblAt ?? 1.0, 56, '#fff8e8');
    if (p.bol != null) guy(g, t, BOLIVAR, 1450, 1000, { pose: 'pointUp', expr: 'determined', s: 1.2 });
  },
  congress(g, t, d, p) {
    K.room(g, 'embassy'); sepia(g, 0.15); O(g, W / 2, GY - 40, 600, 90, '#8a5a34', 5);
    for (let i = 0; i < 8; i++) { const x = 460 + i * 145; R(g, x - 40, GY - 210, 80, 150, '#6a4a2a', 4, 8); if (i === 1 || i === 4 || i === 6) guy(g, t, { top: 'jacket', color: ['#3a4a6a', '#5a3a2a', '#2a3a2a'][i % 3], legs: '#e8e2d0', shoes: '#111', hair: 'side', hairColor: '#3a2a20' }, x, GY - 20, { pose: 'sit', expr: 'neutral', s: 0.9, seed: i }); }
    guy(g, t, BOLIVAR, 1650, GY + 40, { pose: p.sad != null && t > p.sad ? 'sad' : 'explain', expr: p.sad != null && t > p.sad ? 'sad' : 'determined', s: 1.2 });
    if (p.lbl) K.label(g, t, p.lbl, W / 2, 140, p.lblAt ?? 0.3, 60, '#fff8e8');
    if (p.empty != null) stamp(g, t, 'CASI VACÍO', 700, 330, p.empty, { size: 60 });
  },
  breakup(g, t, d, p) { K.sky(g, 'sepia', t); saMap(g, t, { s: 0.95, x: W / 2, labels: false, mono: Object.fromEntries(Object.keys(SA).map(k => [k, '#d8c49a'])), gran: 0, shatter: p.shatter ?? 1.0 }); sepia(g, 0.12); if (p.date) K.label(g, t, p.date, W / 2, 140, 0.2, 76, '#c0392b'); if (p.lbl) stamp(g, t, p.lbl, W / 2, 940, p.lblAt ?? 1.6, { size: 60 }); },
  quill(g, t, d, p) {
    K.sky(g, 'dusk', t); g.fillStyle = '#2e4a6a'; g.fillRect(-W, 640, W * 3, 600); for (let i = 0; i < 18; i++) { const x = ((i * 241 + t * 30) % 2200) - 140; L(g, [[x, 700 + (i % 5) * 70], [x + 80, 700 + (i % 5) * 70]], 4, 'rgba(255,255,255,.4)'); }
    const str = 'He arado en el mar.'; const k = clamp((t - (p.at ?? 0.5)) / 2.2); g.save(); g.translate(W / 2, 400); g.rotate(-0.02); R(g, -640, -170, 1280, 340, '#f6efd8', 6, 8);
    T(g, str.slice(0, Math.ceil(str.length * k)), -560, 10, 96, '#2a1e18', { stroke: 0, align: 'left', font: 'Playfair Display' }); T(g, '— Simón Bolívar, 1830', 560, 120, 40, '#6a4a2a', { stroke: 0, align: 'right' }); g.restore();
  },
  unasur(g, t, d, p) {
    sea(g, t); const gone = {}; if (p.leave != null) ['brasil', 'argentina', 'chile', 'colombia', 'peru', 'paraguay'].forEach((n, i) => (gone[n] = p.leave + i * 0.45));
    saMap(g, t, { s: 0.95, x: 760, merge: 0.4, gone, labels: false });
    const k = pop(t, 0.2, 0.4); g.save(); g.translate(1480, 220); g.scale(k, k); R(g, -300, -70, 600, 140, '#fff8e8', 6, 20); T(g, p.year || 'UNASUR · 2008', 0, 4, 60, '#c0392b', { stroke: 0 }); g.restore();
    if (p.half != null) stamp(g, t, 'LA MITAD SE VA', 1480, 760, p.half, { size: 64 });
  },
  mercosur(g, t, d, p) {
    navy(g); const k = pop(t, 0.3, 0.5); g.save(); g.translate(W / 2, 520); g.scale(k, k); g.rotate(-0.04); R(g, -420, -260, 840, 520, '#e6eef6', 7, 30); R(g, -420, -260, 840, 110, '#2f5fa8', 0, 30); T(g, 'DOCUMENTO DE IDENTIDAD', 0, -200, 46, '#fff', { stroke: 0 });
    C(g, -240, 40, 110, '#c8d0dc', 5); toonBigFace(g, -240, 40, 90, { outfit: PRES, expr: 'smile', blink: K.blinkAt(t, 3), t }); for (let i = 0; i < 4; i++) R(g, -60, -60 + i * 60, 400 - i * 60, 26, '#b8c4d4', 0, 10); g.restore();
    if (p.nopass != null) stamp(g, t, 'SIN PASAPORTE', 1500, 880, p.nopass, { size: 60, col: '#2a8a4a' });
    if (p.seed != null) { const q = ease.out(clamp((t - p.seed) / 1.2)); g.save(); g.translate(360, 900); C(g, 0, 0, 30, '#8a5a34', 4); L(g, [[0, -20], [0, -20 - 140 * q]], 8, '#4f8a4a'); if (q > 0.6) { O(g, -40, -20 - 140 * q, 40, 18, '#4f8a4a', 4); O(g, 40, -40 - 120 * q, 40, 18, '#4f8a4a', 4); } g.restore(); K.label(g, t, 'UNA SEMILLA', 360, 1010, p.seed + 0.4, 44, '#fff8e8'); }
  },
  closing(g, t, d, p) {
    presOffice(g, t); K.desk(g, 960, GY, 1.8); folder(g, 960, 640, 0.7, t, { secret: false }); guy(g, t, PRES, 1450, GY + 30, { pose: 'think', expr: ex(t, p, 'thinking'), s: 1.4 });
    if (p.list != null) ['TAMAÑO ✓', 'RECURSOS ✓', 'IDIOMA ✓'].forEach((s, i) => K.label(g, t, s, 360, 220 + i * 110, p.list + i * 0.4, 56, '#2a8a4a'));
    if (p.who != null) { const k = pop(t, p.who, 0.5); if (k > 0) { g.save(); g.translate(W / 2, 140); g.scale(k, k); R(g, -560, -80, 1120, 160, '#f2e94a', 7, 40); T(g, 'EL PROBLEMA: ¿QUIÉN MANDA?', 0, 4, 64, OL, { stroke: 0 }); g.restore(); } }
  },
  myChoice(g, t, d, p) {
    paper(g); toonBigFace(g, 380, 620, 200, { outfit: PRES, expr: ex(t, p, 'smile'), blink: K.blinkAt(t, 3), talk: talkNow(), t });
    const steps = [['COMERCIO', p.a], ['VIAJES', p.b], ['UNIVERSIDAD', p.c], ['¿LA SELECCIÓN? NUNCA', p.d]];
    steps.forEach(([s, at], i) => { if (at == null) return; const k = pop(t, at, 0.35); if (k <= 0) return; g.save(); g.translate(1250, 220 + i * 190); g.scale(k, k); R(g, -400, -70, 800, 140, i === 3 ? '#e0574f' : '#fff8e8', 6, 30); T(g, `${i + 1}. ${s}`, 0, 4, 54, i === 3 ? '#fff' : OL, { stroke: 0 }); g.restore(); });
    if (p.untouch != null) stamp(g, t, 'BRASIL vs ARGENTINA NO SE TOCA', W / 2 + 200, 960, p.untouch, { size: 50 });
  },
  end(g, t, d, p) {
    sea(g, t); saMap(g, t, { merge: 1, s: 0.75, x: 380, y: 560, union: 0.2 });
    if (p.q != null) { T(g, '¿QUÉ ESCRIBISTE?', 1250, 170, 62, '#fff8e8'); [['UNIÓN', UNION], ['CADA UNO', '#c0392b']].forEach(([o, c], i) => { const s = pop(t, p.q + 0.3 + i * 0.4, 0.35); if (s <= 0) return; g.save(); g.translate(1250, 340 + i * 150); g.scale(s, s); R(g, -300, -58, 600, 116, c, 6, 30); T(g, o, 0, 3, 56, '#fff', { stroke: 0 }); g.restore(); }); }
    if (p.first != null) K.label(g, t, '¿QUIÉN SE SALDRÍA PRIMERO?', 1250, 660, p.first, 48, '#f2c21a');
    if (p.sub != null) K.subscribeBtn(g, t, 1250, 820, p.sub, p.press ?? 99, 1.2);
    if (p.save != null) K.label(g, t, 'GUÁRDALO', 1250, 970, p.save, 56, '#fff8e8');
  },
};

const PHOTO_KEYS = [...new Set(E.shots.map(s => s.params?.rphoto?.key).filter(Boolean))];
const PH = await loadPhotos(Object.fromEntries(PHOTO_KEYS.map(k => [k, `/project/assets/photos/${k}.jpg`])));

for (const shot of E.shots) {
  const p0 = shot.params || {}; if (!p0.scene) continue;
  registerShot(shot.id, { draw(g, t, info) {
    GT = shot.start + t;
    const p = info, d = info.dur, fn = S[p.scene];
    K.withCam(g, t, d, p.cam || {}, (g) => fn ? fn(g, t, d, p) : K.T(g, 'missing scene ' + p.scene, W / 2, H / 2, 60));
    if (p.date) K.dateStamp(g, t, p.date, p.dateDur || 3.4);
    if (p.real != null) K.realStamp(g, t, p.real);
    if (p.pill) K.pill(g, t, p.pill, 92, p.pillAt || 0);
    if (p.card) K.infoCard(g, t, p.card, p.cardAt || 0.3, p.cardY || H / 2);
    if (p.rphoto && PH[p.rphoto.key]) photoMoment(g, t, PH[p.rphoto.key], { at: p.rphoto.at, dur: p.rphoto.dur, caption: p.rphoto.cap, credit: p.rphoto.credit, theme: 'warm' });
  } });
}
