// parte5.js — LA CIRCULAR · Parte 5 «El último boleto» FINAL (ganó la B). Voz Edoardo (5_p5_fast), tiempos en _edl.js (edl.py).
// Reglas: «GANÓ LA B» solo en pantalla ≤1.5 s, algo nuevo cada pocos segundos, sustos DESPUÉS de la palabra, A/B y animación final con «Vota».
import { E, registerShot, ease, clamp, lerp, text, FONTS } from '/engine/core.js';
import * as L from '/series/la-circular/metro.js';
import * as Z from '/series/safe.js';
import { EDL } from './_edl.js';
import { wrong, rgbSplit, slices, cracks } from '/series/creepy.js';
const { W, H, CAR, JACKET, carZ } = L;
let T;
const CL = EDL.clips;
const norm = (s) => s.toLowerCase().normalize('NFD').replace(/[^a-z0-9]/g, '');
const wt = (ci, word, nth = 0, end = false) => { const ws = CL[ci].words.filter(w => norm(w.w) === norm(word)); const w = ws[Math.min(nth, ws.length - 1)]; return w ? (end ? w.e : w.s) : CL[ci].t; };
const clipsOf = (shot) => CL.filter(c => c.shot === shot);
const C = Object.fromEntries(CL.map((c, i) => [c.id, i]));            // índice de cada frase por su id (lines.py)
const K_ = (id) => CL[C[id]];
const wi = (id, word, nth = 0, end = false) => wt(C[id], word, nth, end);
const SEAT = [0.95, 1.12, -10.6], DOOR_Z = -9;
const RULE_T = 0.4, RULE = 'NO BAJES EN ESTACIONES A OSCURAS';
const GAL = { time: '05:41', batt: '1%' };
const SH = Object.fromEntries(E.shots.map(s => [s.params?.scene, s])); const G0 = (sc) => SH[sc]?.start ?? 0;
// ---------- mundos ----------
function baseT(K, o = {}) { // tren en el túnel (marcas de tiza, altavoz, panel LED)
  T = K; L.use(K); const S = L.world(o); const { THREE } = T;
  S.cars[2].set(0); S.rev.visible = false;
  const tally = new THREE.Mesh(new THREE.PlaneGeometry(0.24, 0.16), new THREE.MeshStandardMaterial({ transparent: true, roughness: 1, map: T.canvasTex(240, 160, (c) => { c.strokeStyle = 'rgba(245,240,225,.95)'; c.lineWidth = 7; c.lineCap = 'round';
    const grp = (x0, n, y) => { for (let i = 0; i < n; i++) { c.beginPath(); c.moveTo(x0 + i * 16, y); c.lineTo(x0 + i * 16 + 3, y + 50); c.stroke(); } if (n === 4) { c.beginPath(); c.moveTo(x0 - 8, y + 40); c.lineTo(x0 + 62, y + 8); c.stroke(); } };
    grp(20, 4, 20); grp(110, 4, 20); grp(20, 3, 92); }) }));
  tally.rotation.y = Math.PI; tally.position.set(-0.5, 0.46, -6.0 - 0.137); S.train.add(tally);
  S.train.add(T.cyl(0.13, 0.13, 0.04, T.mat('#9aa0a8', { metalness: 0.4, roughness: 0.5 }), 0, 2.2, -10.2, 24));
  const grille = new THREE.Mesh(new THREE.CircleGeometry(0.11, 24), new THREE.MeshStandardMaterial({ map: T.canvasTex(128, 128, (c, w) => { c.fillStyle = '#2a2d33'; c.fillRect(0, 0, w, w); c.fillStyle = '#05060a'; for (let y = 8; y < w; y += 12) for (let x = 8; x < w; x += 12) { c.beginPath(); c.arc(x, y, 3.5, 0, 7); c.fill(); } }) }));
  grille.rotation.x = Math.PI / 2; grille.position.set(0, 2.177, -10.2); S.train.add(grille);
  const cv = document.createElement('canvas'); cv.width = 512; cv.height = 128; const lt = new THREE.CanvasTexture(cv);
  const panel = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 0.25), new THREE.MeshBasicMaterial({ map: lt, toneMapped: false })); panel.position.set(0, 2.02, -CAR + 0.05); S.train.add(panel);
  S.train.add(T.box(1.06, 0.3, 0.04, T.mat('#1a1c20'), 0, 2.02, -CAR + 0.02));
  const plaque = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.14), new THREE.MeshStandardMaterial({ roughness: 0.6, map: T.canvasTex(300, 100, (c, w, h) => { // placa de línea: guiño a la Circular 6
    c.fillStyle = '#e9e7e1'; c.fillRect(0, 0, w, h); c.fillStyle = '#8a9096'; c.fillRect(6, 6, 88, h - 12); c.fillStyle = '#fff'; c.font = '900 76px sans-serif'; c.textAlign = 'center'; c.fillText('6', 50, 80);
    c.fillStyle = '#23308f'; c.fillRect(100, 6, w - 106, h - 12); c.fillStyle = '#fff'; c.font = '800 38px sans-serif'; c.fillText('Circular', 100 + (w - 106) / 2, 64); }) }));
  plaque.position.set(0.78, 2.02, -CAR + 0.03); S.train.add(plaque);
  return Object.assign(S, { tally, ledCv: cv, ledTex: lt });
}
function ledPanel(S, top, bottom) { const c = S.ledCv.getContext('2d'); c.fillStyle = '#0b0705'; c.fillRect(0, 0, 512, 128);
  const draw = (str, y, px) => { const m = document.createElement('canvas'); m.width = 160; m.height = 12; const x = m.getContext('2d'); x.fillStyle = '#fff'; x.font = '700 11px monospace'; x.textBaseline = 'top'; x.fillText(str, 0, 0); const w = Math.min(160, Math.ceil(x.measureText(str).width)); const d = x.getImageData(0, 0, 160, 12).data; const ox = (512 - w * px) / 2;
    for (let yy = 0; yy < 12; yy++) for (let xx = 0; xx < w; xx++) { const on = d[(yy * 160 + xx) * 4] > 100; c.fillStyle = on ? '#ff9a1f' : '#2a1808'; c.beginPath(); c.arc(ox + xx * px + px / 2, y + yy * px, px * 0.36, 0, 7); c.fill(); } };
  draw(top, 10, 3.2); draw(bottom, 58, 4.4); S.ledTex.needsUpdate = true; }
function povPhone(S) { const { THREE } = T; const ph = L.iphone(); ph.position.set(0, -0.035, -0.27); ph.rotation.x = -0.12; S.stage.camera.add(ph);
  const skin = T.mat('#d6a688', { flat: true }), sleeve = T.mat(JACKET, { flat: true });
  for (const s of [-1, 1]) { const hd = T.box(0.016, 0.06, 0.022, skin, s * 0.044, -0.035, -0.008); hd.rotation.z = s * 0.12; ph.add(hd); const th = T.box(0.012, 0.036, 0.012, skin, s * 0.034, -0.006, 0.007); th.rotation.z = -s * 0.5; ph.add(th);
    const sl = T.box(0.05, 0.16, 0.05, sleeve, s * 0.07, -0.15, -0.03); sl.rotation.z = s * 0.35; ph.add(sl); }
  const fill = new THREE.PointLight('#c8d6ff', 0.05, 0.5, 2); fill.position.set(0, 0.05, 0.12); ph.add(fill); return ph; }
const cam = (S, fov, pos, look) => { const c = S.stage.camera; c.fov = fov; c.updateProjectionMatrix(); c.position.set(...pos); c.lookAt(...look); return c; };
// pose del Revisor caminando hacia ti
function walk(R, t, w) { const step = w > 0 && w < 1 ? Math.sin(t * 5.4) : 0; R.position.y = Math.abs(step) * 0.025; R.arms[0].sh.rotation.x = step * 0.15; R.arms[1].sh.rotation.x = -step * 0.12 - 0.15; }

// ---------- capa común: look, chip, regla, subtítulos reales, marca de agua ----------
function common(g, t, info, o = {}) {
  L.look(g, t, { vig: o.vig ?? 0.55, grain: 0.06 }); Z.partChip(g, 5);
  if (!o.noRule && info.globalT >= RULE_T) Z.ruleSticker(g, info.globalT - RULE_T, RULE);
  if (!o.noCap) for (const c of clipsOf(info.shot.params.scene)) Z.captionClip(g, info.globalT, c, { y: o.capY });
  Z.watermark(g);
}
const flash = (g, a) => { if (a > 0) { g.fillStyle = `rgba(255,255,255,${a})`; g.fillRect(0, 0, W, H); } };
const black = (g, a = 1) => { g.fillStyle = `rgba(0,0,0,${a})`; g.fillRect(0, 0, W, H); };
const big = (g, s, y, a = 1, o = {}) => text(g, s, W / 2, y, { size: o.size ?? 120, font: FONTS.ui, weight: 900, color: o.color ?? '#fff', alpha: a, spacing: o.spacing ?? 10, glow: o.glow, glowColor: o.glowColor });

// ---------- «GANÓ LA B» (≤1.5 s, encima de la acción, sin voz) ----------
const WIN_END = 1.45;
function winTag(g, gt) { if (gt > WIN_END) return; const k = ease.outBack(clamp(gt / 0.25)), out = clamp((gt - (WIN_END - 0.3)) / 0.3); const cx = Z.SAFE.cx;
  g.save(); g.globalAlpha = 1 - out; g.translate(cx, 640); g.rotate(-0.06); g.scale(1.8 - 0.8 * k, 1.8 - 0.8 * k);
  g.fillStyle = 'rgba(8,9,14,.82)'; g.beginPath(); g.roundRect(-300, -80, 600, 200, 18); g.fill(); g.strokeStyle = '#ff2e3e'; g.lineWidth = 9; g.stroke();
  text(g, 'GANÓ LA B', 0, -12, { size: 88, font: FONTS.ui, weight: 900, color: '#ff2e3e', spacing: 4 });
  text(g, 'JALASTE EL FRENO', 0, 72, { size: 38, font: FONTS.ui, weight: 900, color: '#fff', spacing: 2 }); g.restore(); }

// ---------- galería de fotos (tú vas desapareciendo de tus propias fotos) ----------
function drawGallery(c, w, h, n, vanish, gone = 0, t = 0) { c.fillStyle = '#000'; c.fillRect(0, 0, w, h);
  c.fillStyle = '#fff'; c.font = '700 24px sans-serif'; c.textAlign = 'left'; c.fillText(GAL.time, 44, 52); c.textAlign = 'right'; c.fillText(GAL.batt, w - 40, 52);
  c.textAlign = 'left'; c.font = '800 46px sans-serif'; c.fillText('Fotos', 26, 130); c.fillStyle = n < 190 ? '#ff453a' : '#8e8e93'; c.font = '600 24px sans-serif'; c.fillText(`${n} fotos`, 28, 166);
  const S = 140, G = 3; let r = 7;
  for (let i = 0; i < 15; i++) { const x = (i % 3) * (S + G), y = 190 + Math.floor(i / 3) * (S + G); r = (r * 1103515245 + 12345) & 0x7fffffff; const hue = r % 360;
    if (i >= 15 - gone) { c.fillStyle = '#111'; c.fillRect(x, y, S, S); continue; }
    const gr = c.createLinearGradient(0, y, 0, y + S); gr.addColorStop(0, `hsl(${hue},45%,62%)`); gr.addColorStop(1, `hsl(${(hue + 40) % 360},35%,32%)`); c.fillStyle = gr; c.fillRect(x, y, S, S);
    c.fillStyle = `hsla(${(hue + 180) % 360},30%,20%,.5)`; c.fillRect(x, y + S * 0.72, S, S * 0.28);
    const v = clamp(vanish * 1.6 - (i % 5) * 0.12); const a = 1 - v; if (a > 0) { c.save(); c.globalAlpha = a; const px = x + S * (0.35 + (r % 30) / 100), py = y + S * 0.42;
      c.fillStyle = JACKET; c.beginPath(); c.roundRect(px - 26, py + 18, 52, 60, 14); c.fill(); c.fillStyle = '#d6a688'; c.beginPath(); c.arc(px, py, 19, 0, 7); c.fill(); c.fillStyle = '#2b2119'; c.beginPath(); c.arc(px, py - 6, 19, Math.PI, 0); c.fill(); c.restore(); } }
  c.fillStyle = 'rgba(28,28,30,.95)'; c.fillRect(0, h - 90, w, 90); c.fillStyle = '#0a84ff'; c.font = '700 20px sans-serif'; c.textAlign = 'center'; c.fillText('Biblioteca', w * 0.25, h - 40); c.fillStyle = '#8e8e93'; c.fillText('Álbumes', w * 0.75, h - 40); }

// ---------- doña Amparo: párpados y sonrisa ----------
function amparoFace(S) { const A = S.amparo, sk = T.mat('#d8ad90', { flat: true });
  A.lids = [-1, 1].map(s => { const l = T.box(0.062, 0.045, 0.012, sk, s * 0.058, 0.03, 0.131); A.head.add(l); return l; });
  const dk = T.mat('#3a1414', { flat: true }); A.smile = new T.THREE.Group(); A.smile.add(T.box(0.12, 0.016, 0.012, dk, 0, -0.078, 0.129));
  for (const s of [-1, 1]) { const c = T.box(0.04, 0.014, 0.012, dk, s * 0.072, -0.068, 0.129); c.rotation.z = s * 0.55; A.smile.add(c); }
  A.smile.visible = false; A.head.add(A.smile); return A; }
const sleep = (A, k) => { A.lids.forEach(l => l.visible = k); };

// ---------- boletos y fotos (2D) ----------
const rnd = (s) => () => (s = (s * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff;
function photo(g, x, y, w, h, seed, o = {}) { const r = rnd(seed + 11); const hue = Math.floor(r() * 360);
  g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip();
  if (o.sleep) { // tú, dormido en este vagón (foto con flash desde el asiento de enfrente)
    g.fillStyle = '#1b2433'; g.fillRect(x, y, w, h); g.fillStyle = '#0a0e16'; g.fillRect(x + w * 0.08, y + h * 0.1, w * 0.84, h * 0.3);
    for (let i = 0; i < 3; i++) { g.fillStyle = 'rgba(255,214,150,.5)'; g.fillRect(x + w * (0.15 + i * 0.28), y + h * 0.2, w * 0.06, h * 0.03); }
    g.fillStyle = '#2b4c8f'; g.fillRect(x, y + h * 0.55, w, h * 0.2); g.fillStyle = '#20386b'; g.fillRect(x, y + h * 0.42, w, h * 0.14);
    const px = x + w * 0.5, py = y + h * 0.42; g.fillStyle = JACKET; g.beginPath(); g.roundRect(px - w * 0.14, py, w * 0.28, h * 0.3, w * 0.05); g.fill();
    g.fillStyle = '#2c3340'; g.fillRect(px - w * 0.12, py + h * 0.28, w * 0.24, h * 0.22);
    g.save(); g.translate(px + w * 0.04, py - h * 0.02); g.rotate(0.55); g.fillStyle = '#d6a688'; g.beginPath(); g.arc(0, 0, w * 0.075, 0, 7); g.fill(); g.fillStyle = '#2b2119'; g.beginPath(); g.arc(0, -w * 0.02, w * 0.077, Math.PI, 0); g.fill(); g.restore();
    const fl = g.createRadialGradient(x + w / 2, y + h / 2, 10, x + w / 2, y + h / 2, w * 0.8); fl.addColorStop(0, 'rgba(255,255,255,.22)'); fl.addColorStop(1, 'rgba(0,0,0,.45)'); g.fillStyle = fl; g.fillRect(x, y, w, h);
    g.fillStyle = '#ff9a1f'; g.font = `700 ${Math.round(w * 0.09)}px monospace`; g.textAlign = 'right'; g.textBaseline = 'alphabetic'; g.fillText('01:34', x + w - w * 0.05, y + h - h * 0.05);
  } else {
    const gr = g.createLinearGradient(0, y, 0, y + h); gr.addColorStop(0, `hsl(${hue},45%,62%)`); gr.addColorStop(1, `hsl(${(hue + 40) % 360},35%,32%)`); g.fillStyle = gr; g.fillRect(x, y, w, h);
    g.fillStyle = `hsla(${(hue + 180) % 360},30%,20%,.5)`; g.fillRect(x, y + h * 0.72, w, h * 0.28);
    const px = x + w * (0.35 + r() * 0.3), py = y + h * 0.42; g.fillStyle = JACKET; g.beginPath(); g.roundRect(px - w * 0.18, py + h * 0.13, w * 0.36, h * 0.45, w * 0.1); g.fill();
    g.fillStyle = '#d6a688'; g.beginPath(); g.arc(px, py, w * 0.13, 0, 7); g.fill(); g.fillStyle = '#2b2119'; g.beginPath(); g.arc(px, py - w * 0.04, w * 0.13, Math.PI, 0); g.fill();
    if (o.cake) { g.fillStyle = '#f4e6d0'; g.fillRect(px + w * 0.1, py + h * 0.3, w * 0.3, h * 0.14); g.fillStyle = '#ffcf3a'; g.fillRect(px + w * 0.24, py + h * 0.2, w * 0.02, h * 0.1); } }
  g.restore(); }
// un boleto de la Circular con su agujero y una foto pegada con cinta
function ticket(g, x, y, rot, s, seed, o = {}) { g.save(); g.translate(x, y); g.rotate(rot); g.scale(s, s);
  g.shadowColor = 'rgba(0,0,0,.55)'; g.shadowBlur = 18; g.fillStyle = o.paper ?? '#e6ddc2'; g.beginPath(); g.roundRect(-150, -88, 300, 176, 10); g.fill(); g.shadowBlur = 0;
  g.fillStyle = '#23308f'; g.fillRect(-150, -88, 300, 34); g.fillStyle = '#8a9096'; g.fillRect(-150, -88, 40, 34);
  text(g, '6', -130, -70, { size: 28, font: FONTS.ui, weight: 900, color: '#fff' }); text(g, 'LA CIRCULAR', 20, -70, { size: 22, font: FONTS.ui, weight: 900, color: '#fff', spacing: 2 });
  photo(g, -136, -44, 118, 120, seed, o); g.fillStyle = 'rgba(240,235,210,.55)'; g.save(); g.translate(-77, -46); g.rotate(-0.12); g.fillRect(-34, -9, 68, 18); g.restore();
  text(g, `Nº ${String(100 + (seed * 37) % 900).padStart(4, '0')}`, 58, 52, { size: 18, font: 'monospace', weight: 800, color: '#5d5540' });
  text(g, 'VUELTA ' + (1 + seed % 12), 58, -24, { size: 17, font: 'monospace', weight: 800, color: '#5d5540' });
  if (!o.noHole) { g.fillStyle = '#07080c'; g.beginPath(); g.arc(96, 14, 15, 0, 7); g.fill(); } g.restore(); }
const HOLE = (x, y, rot, s) => [x + (96 * Math.cos(rot) - 14 * Math.sin(rot)) * s, y + (96 * Math.sin(rot) + 14 * Math.cos(rot)) * s];
const PILE = (() => { const r = rnd(5), a = []; for (let i = 0; i < 64; i++) a.push({ x: 100 + r() * 880, y: 560 + r() * 1020, rot: (r() - 0.5) * 1.3, s: 0.85 + r() * 0.35, seed: i + 1 }); return a; })();
const STAR = PILE[60];   // el boleto al que se acerca la cámara
function pile(g, t, z, fx, fy, lamp = 1) { // interior del carrito visto desde arriba con la linterna del celular
  g.fillStyle = '#0c0708'; g.fillRect(0, 0, W, H);
  g.save(); g.translate(W / 2, H / 2); g.scale(z, z); g.translate(-fx + Math.sin(t * 1.3) * 4, -fy + Math.cos(t * 1.1) * 4);
  for (const p of PILE) ticket(g, p.x, p.y, p.rot, p.s, p.seed);
  const n = 8, cw = 1080 / n; for (let i = 0; i < n * 2; i++) { g.fillStyle = i % 2 ? '#a3262b' : '#e9dcc4'; g.fillRect(-60 + i * cw / 2 * 1.2, 380, cw * 0.6, 120); g.fillRect(-60 + i * cw / 2 * 1.2, 1640, cw * 0.6, 120); }
  g.restore();
  const lx = W / 2 + Math.sin(t * 0.9) * 60, ly = 1060 + Math.cos(t * 0.7) * 50; const lg = g.createRadialGradient(lx, ly, 80, lx, ly, 820 * lamp);
  lg.addColorStop(0, 'rgba(0,0,0,0)'); lg.addColorStop(0.6, 'rgba(0,0,0,.45)'); lg.addColorStop(1, 'rgba(0,0,0,.96)'); g.fillStyle = lg; g.fillRect(0, 0, W, H); }
const P2S = (x, y, z, fx, fy) => [W / 2 + (x - fx) * z, H / 2 + (y - fy) * z];
function label(g, s, y, k, o = {}) { if (k <= 0) return; g.save(); g.translate(Z.SAFE.cx, y); g.scale(ease.outBack(clamp(k)), ease.outBack(clamp(k))); g.font = `900 ${o.size ?? 54}px "${FONTS.ui}"`; const w = g.measureText(s).width;
  g.fillStyle = o.bg ?? '#ff2e3e'; g.beginPath(); g.roundRect(-w / 2 - 34, -50, w + 68, 100, 16); g.fill(); text(g, s, 0, 2, { size: o.size ?? 54, font: FONTS.ui, weight: 900, color: '#fff' }); g.restore(); }


// ---------- cabina del conductor (set propio: consola, palanca, parabrisas al túnel, altavoz, radio con luz roja) ----------
function cabinSet(K) { const S = baseT(K); const { THREE } = T; S.train.visible = false; const c = new THREE.Group(); S.stage.scene.add(c);
  const wall = T.mat('#2a2f38', { roughness: 0.9 }), dark = T.mat('#14171c'), metal = T.mat('#7d848e', { metalness: 0.6, roughness: 0.4 });
  c.add(T.box(2.6, 0.05, 2.6, T.mat('#1b1d22'), 0, 0, 0)); c.add(T.box(2.6, 0.05, 2.6, wall, 0, 2.3, 0));
  c.add(T.box(0.05, 2.3, 2.6, wall, -1.3, 1.15, 0)); c.add(T.box(0.05, 2.3, 2.6, wall, 1.3, 1.15, 0));
  c.add(T.box(2.6, 0.9, 0.05, wall, 0, 0.45, -1.3)); c.add(T.box(2.6, 0.45, 0.05, wall, 0, 2.08, -1.3)); c.add(T.box(0.25, 1.0, 0.05, wall, -1.18, 1.4, -1.3)); c.add(T.box(0.25, 1.0, 0.05, wall, 1.18, 1.4, -1.3));
  const glass = new THREE.Mesh(new THREE.PlaneGeometry(2.1, 0.95), new THREE.MeshStandardMaterial({ color: '#0a1320', transparent: true, opacity: 0.35, roughness: 0.1, metalness: 0.4 })); glass.position.set(0, 1.4, -1.28); c.add(glass);
  const desk = T.box(2.4, 0.18, 0.7, dark, 0, 0.95, -0.95); desk.rotation.x = 0.25; c.add(desk);
  for (let i = 0; i < 9; i++) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.02, 0.05), new THREE.MeshBasicMaterial({ color: ['#2aff6a', '#ffb02a', '#3a7bff'][i % 3], toneMapped: false })); b.position.set(-0.9 + i * 0.12, 1.05, -0.95); b.rotation.x = 0.25; c.add(b); }
  const lever = new THREE.Group(); lever.add(T.cyl(0.02, 0.02, 0.42, metal, 0, 0.21, 0, 8)); lever.add(T.cyl(0.05, 0.05, 0.1, T.mat('#b01818'), 0, 0.44, 0, 12)); lever.position.set(0.55, 1.03, -0.85); c.add(lever);
  const seat = T.box(0.5, 0.1, 0.45, T.mat('#2b4c8f'), -0.05, 0.5, -0.25); c.add(seat); c.add(T.box(0.5, 0.45, 0.08, T.mat('#2b4c8f'), -0.05, 0.75, -0.02));
  const radio = T.box(0.36, 0.22, 0.16, T.mat('#222428'), -0.75, 1.15, -0.9); c.add(radio); const rl = new THREE.Mesh(new THREE.SphereGeometry(0.028, 12, 8), new THREE.MeshBasicMaterial({ color: '#ff2020', toneMapped: false })); rl.position.set(-0.65, 1.2, -0.81); c.add(rl);
  const mic = T.box(0.06, 0.12, 0.04, T.mat('#111'), -0.88, 1.16, -0.8); c.add(mic);
  const red = new THREE.PointLight('#ff2020', 2, 3, 1.6); red.position.set(-0.65, 1.3, -0.6); c.add(red);
  const spk = new THREE.Mesh(new THREE.CircleGeometry(0.12, 24), new THREE.MeshStandardMaterial({ map: T.canvasTex(128, 128, (g, w) => { g.fillStyle = '#2a2d33'; g.fillRect(0, 0, w, w); g.fillStyle = '#05060a'; for (let y = 8; y < w; y += 12) for (let x = 8; x < w; x += 12) { g.beginPath(); g.arc(x, y, 3.5, 0, 7); g.fill(); } }) }));
  spk.rotation.x = Math.PI / 2; spk.position.set(0.6, 2.27, -0.6); c.add(spk);
  const lamp = new THREE.PointLight('#b8c8ff', 7, 7, 1.2); lamp.position.set(0, 2.1, 0.6); c.add(lamp); const fill = new THREE.HemisphereLight('#8fa3c8', '#1a1410', 1.1); c.add(fill); const glow = new THREE.PointLight('#5fffb0', 1.2, 2, 1.5); glow.position.set(0, 1.3, -0.7); c.add(glow);
  const lights = []; for (let i = 0; i < 14; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.06, 8, 6), new THREE.MeshBasicMaterial({ color: '#ffd59a', toneMapped: false })); m.userData.o = i * 2.2; c.add(m); lights.push(m); }
  c.position.set(0, 0, 0); return Object.assign(S, { cab: c, lever, rl, red, lights, lamp }); }
function cabinTick(S, t, lt = t) { S.lever.rotation.x = Math.sin(t * 0.9) * 0.45; for (const m of S.lights) { const z = -1.6 - ((m.userData.o + lt * 9) % 30); m.position.set(m.userData.o % 4.4 < 2.2 ? -0.75 : 0.75, (m.userData.o % 3 < 1.5) ? 1.75 : 1.08, z); }
  const on = Math.sin(t * 7) > 0; S.rl.material.color.set(on ? '#ff2020' : '#3a0808'); S.red.intensity = on ? 2.4 : 0.2; }

// ---------- la foto de mamá: el otro tú en tu lugar de la mesa ----------
function dinnerPhoto(g, x, y, w, h, t) { g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip();
  const bg = g.createLinearGradient(0, y, 0, y + h); bg.addColorStop(0, '#6e4a2c'); bg.addColorStop(1, '#2b1a10'); g.fillStyle = bg; g.fillRect(x, y, w, h);
  g.fillStyle = 'rgba(255,214,150,.35)'; g.beginPath(); g.arc(x + w * 0.5, y + h * 0.05, w * 0.35, 0, 7); g.fill();
  g.fillStyle = JACKET; g.beginPath(); g.roundRect(x + w * 0.3, y + h * 0.5, w * 0.4, h * 0.4, 30); g.fill();
  wrong(g, x + w * 0.5, y + h * 0.38, w / 420, { t, body: false, open: 0.55, pupil: 2.2, tilt: 0.2, seed: 13 });
  g.fillStyle = '#e9dcc4'; g.fillRect(x, y + h * 0.78, w, h * 0.22); g.fillStyle = '#fff'; g.beginPath(); g.ellipse(x + w * 0.5, y + h * 0.86, w * 0.18, h * 0.05, 0, 0, 7); g.fill();
  g.fillStyle = '#b5532a'; g.beginPath(); g.ellipse(x + w * 0.5, y + h * 0.855, w * 0.1, h * 0.025, 0, 0, 7); g.fill();
  const fl = g.createRadialGradient(x + w / 2, y + h / 2, 10, x + w / 2, y + h / 2, w * 0.8); fl.addColorStop(0, 'rgba(255,255,255,.12)'); fl.addColorStop(1, 'rgba(0,0,0,.5)'); g.fillStyle = fl; g.fillRect(x, y, w, h); g.restore(); }

// frenado: el tiempo del túnel se frena tras «jalaste»
const brakeT = (t, tb) => t < tb ? t : tb + (1 - Math.exp(-(t - tb) * 1.4)) / 1.4;
function standAmparo() { const A = L.person({ top: '#6b4a78', legs: '#3a3346', hair: 'bun', hairColor: '#b9b4ae', skin: '#d8ad90', glasses: true }); amparoFace({ amparo: A }); sleep(A, false); return A; }
// estación con luz (5 de la mañana): andén cálido, sin letrero, una banca y una escalera a la calle
function litStation(K) { const S = baseT(K, { station: true, fov: 50, fog: [20, 70] }); const { THREE } = T; S.amparo.visible = S.cart.visible = S.chaval.visible = S.chavalPhone.visible = false;
  S.sta.traverse(o => { if (o.geometry?.parameters?.width === 3.2 && o.geometry.type === 'PlaneGeometry') o.visible = false; }); S.sta.update = () => {};
  const st = new THREE.Group(); S.stage.scene.add(st);
  for (let k = 0; k < 9; k++) st.add(T.box(1.2, 0.18, 0.4, T.mat('#bdb6a6'), -5.4, 0.09 + k * 0.18, -12 - k * 0.4));
  st.add(T.box(0.06, 1.0, 3.8, T.mat('#c9a84a', { metalness: 0.5 }), -4.75, 1.4, -13.6));
  const day = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 1.6), new THREE.MeshBasicMaterial({ color: '#fff1d6', toneMapped: false })); day.position.set(-5.4, 2.6, -15.7); st.add(day);
  const dl = new THREE.PointLight('#ffd9a0', 14, 14, 1.3); dl.position.set(-5.2, 2.6, -14.8); st.add(dl);
  st.add(T.box(1.8, 0.08, 0.45, T.mat('#7a5a3a'), -6.0, 0.48, -6)); for (const x of [-6.8, -5.2]) st.add(T.box(0.06, 0.48, 0.4, T.mat('#333'), x, 0.24, -6));
  for (const z of [-2, -8, -14]) { const p = new THREE.PointLight('#ffe7c2', 9, 12, 1.4); p.position.set(-4, 4.0, z); st.add(p); const b = new THREE.Mesh(new THREE.BoxGeometry(1.4, 0.06, 0.2), new THREE.MeshBasicMaterial({ color: '#fff6e4', toneMapped: false })); b.position.set(-4, 4.35, z); st.add(b); }
  st.add(new THREE.HemisphereLight('#ffe2b8', '#3a3026', 0.7)); T.getRenderer().toneMappingExposure = 1.0; return Object.assign(S, { st }); }
// casa al amanecer (exterior con puerta cálida)
function houseSet(K, o = {}) { T = K; L.use(K); const S = L.world({ station: true, fov: 44, fog: [30, 90] }); const { THREE } = T; S.train.visible = false; S.sta.visible = false;
  S.stage.scene.background = new THREE.Color('#e0905a'); S.stage.scene.fog.color = new THREE.Color('#d08a5c'); T.getRenderer().toneMappingExposure = o.exp ?? 0.8;
  const h = new THREE.Group(); S.stage.scene.add(h);
  h.add(T.box(30, 0.1, 30, T.mat('#5b5048'), 0, -0.05, 0)); h.add(T.box(1.8, 0.04, 1.2, T.mat('#8a7a6a'), 0, 0.02, 0.5));
  h.add(T.box(2.6, 3.2, 0.2, T.mat('#d9c6a8'), -2.0, 1.6, -1)); h.add(T.box(2.6, 3.2, 0.2, T.mat('#d9c6a8'), 2.0, 1.6, -1)); h.add(T.box(1.4, 0.9, 0.2, T.mat('#d9c6a8'), 0, 2.75, -1));
  const inside = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 2.3), new THREE.MeshBasicMaterial({ color: '#ffcf8a', toneMapped: false })); inside.position.set(0, 1.15, -1.25); h.add(inside);
  h.add(T.box(0.1, 2.3, 0.9, T.mat('#5a3420'), 0.72, 1.15, -0.6));
  for (const x of [-2.2, 2.2]) { const w = new THREE.Mesh(new THREE.PlaneGeometry(0.8, 0.7), new THREE.MeshBasicMaterial({ color: '#ffd9a0', toneMapped: false })); w.position.set(x, 1.7, -0.89); h.add(w); }
  const il = new THREE.PointLight('#ffc070', 5, 6, 1.3); il.position.set(0, 1.6, -0.4); h.add(il);
  const sun = new THREE.DirectionalLight('#ffc79a', 1.4); sun.position.set(-4, 3, 6); h.add(sun); h.add(new THREE.HemisphereLight('#ffd0a0', '#4a3a30', 0.9));
  const sunD = new THREE.Mesh(new THREE.CircleGeometry(2.2, 32), new THREE.MeshBasicMaterial({ color: '#fff0c8', toneMapped: false })); sunD.position.set(-9, 2.0, -30); h.add(sunD);
  return Object.assign(S, { house: h }); }

const SC = {
  // 0:00 · jalaste el freno: chispas, el túnel se frena… y por el radio, tu voz grita que no
  freno: { kind: '3d', init: (K) => { const S = cabinSet(K); const sp = L.sparks(220, 7); sp.position.set(0.9, 0.3, -2.2); S.cab.add(sp); const sp2 = L.sparks(220, 9); sp2.position.set(-0.9, 0.3, -2.2); S.cab.add(sp2); S.sp = [sp, sp2]; return S; },
    draw(S, t, info) { const gt = info.globalT, tb = wi('freno', 'emergencia', 0, true) + 0.03, tn = wi('grito', 'no', 0, true); cabinTick(S, t, brakeT(t, tb) + 30);
      const pull = ease.outBack(clamp((gt - tb) / 0.35)); S.lever.rotation.x = lerp(Math.sin(t * 0.9) * 0.45, 1.1, pull);
      const amt = gt > tb ? Math.exp(-(gt - tb) * 0.35) : 0; S.sp.forEach(p => p.update(t, amt)); S.lamp.intensity = 7 * (gt > tb ? (Math.sin(t * 31) > -0.2 ? 1 : 0.4) : 1);
      const k = ease.inOut(clamp(t / 5)); const c = cam(S, lerp(54, 46, k), [0.25, 1.55, lerp(1.3, 0.7, k)], [lerp(0.4, 0, ease.inOut(clamp((gt - wi('grito', 'radio')) / 0.7))), 1.15, -1.0]); L.handheld(c, t, 0.6);
      if (gt > tb && gt < tb + 1.8) { c.position.x += Math.sin(t * 61) * 0.02 * amt; c.position.y += Math.sin(t * 47) * 0.015 * amt; } if (gt > tn && gt < tn + 0.3) c.position.x += Math.sin(t * 80) * 0.03; },
    overlay(g, t, info) { const gt = info.globalT, tb = wi('freno', 'emergencia', 0, true) + 0.03, tr = K_('grito').t, tn = wi('grito', 'no', 0, true) + 0.03; common(g, t, info, { capY: 1250 });
      if (gt > tb && gt < tb + 2.5) { const a = Math.exp(-(gt - tb) * 1.2); g.fillStyle = `rgba(255,140,40,${0.18 * a * (0.6 + 0.4 * Math.sin(t * 40))})`; g.fillRect(0, 0, W, H); }
      if (gt > tb) label(g, 'FRENO DE EMERGENCIA', 640, (gt - tb) / 0.3, { size: 52, bg: '#b01818' });
      if (gt > tr + 0.6 && gt < tn + 0.6) { g.save(); g.translate(Z.SAFE.cx, 820); g.strokeStyle = '#ff2e3e'; g.lineWidth = 6; g.shadowColor = '#ff2e3e'; g.shadowBlur = 14; g.beginPath();
        for (let x = -320; x <= 320; x += 8) { const a = Math.sin(x * 0.06 + t * 24) * Math.sin(x * 0.011 + t * 4) * 70 * (0.5 + 0.5 * Math.sin(t * 13)); x === -320 ? g.moveTo(x, a) : g.lineTo(x, a); } g.stroke(); g.restore(); L.glitch(g, t, 0.3, 3); }
      if (gt > tn && gt < tn + 1.3) { big(g, '¡NO!', 980, clamp(1 - (gt - tn - 0.6) / 0.7), { size: 190, color: '#ff2e3e', glow: 30, glowColor: '#ff2e3e' }); if (gt < tn + 0.3) { rgbSplit(g, 12); flash(g, gt < tn + 0.06 ? 0.35 : 0); } }
      winTag(g, gt); if (t < 0.15) black(g, 1 - t / 0.15); } },

  // 0:07 · doña Amparo aparece detrás de ti con su carrito (la cámara voltea)
  amparo: { kind: '3d', init: (K) => { const S = cabinSet(K); const A = standAmparo(); A.position.set(-0.2, 0, 1.9); A.rotation.y = Math.PI; S.cab.add(A); const cart = S.cart.clone(); cart.position.set(0.3, 0, 1.55); cart.rotation.y = Math.PI; S.cab.add(cart); S.A = A;
      const l = new T.THREE.PointLight('#ffd8b0', 1.2, 4, 1.5); l.position.set(0.3, 2.1, 0.9); S.lamp.intensity = 3; S.cab.add(l); return S; },
    draw(S, t, info) { cabinTick(S, t, 40); S.A.neck.rotation.x = 0.12; S.A.arms[0].sh.rotation.x = -0.5; S.A.arms[0].el.rotation.x = -0.6;
      const k = ease.inOut(clamp(t / 1.0)); const c = cam(S, 46, [0.2, 1.45, lerp(-0.4, -0.8, k)], [lerp(0.2, 0, k), lerp(1.2, 1.3, k), lerp(-2, 1.9, k)]); L.handheld(c, t, 0.7); },
    overlay(g, t, info) { common(g, t, info, { vig: 0.7, capY: 1300 }); if (t < 0.4) L.glitch(g, t, 0.6, 4); } },

  // 0:10 · las 5 de la mañana: por fin una estación con luz (banca y escalera a la calle)
  estacion: { kind: '3d', init: (K) => litStation(K),
    draw(S, t, info) { S.cars[0].set(1, t); S.cars[1].set(1, t); S.dust.update(t); S.cars[0].doors(0);
      const k = ease.inOut(clamp(t / 8)); const c = cam(S, lerp(52, 44, k), [lerp(-2.0, -2.4, k), 1.6, lerp(0.5, -1.5, k)], [lerp(-4.0, -5.0, k), lerp(1.2, 1.7, k), -12]); L.handheld(c, t, 0.4); },
    overlay(g, t, info, S) { const gt = info.globalT; common(g, t, info, { vig: 0.45, capY: 1300 });
      if (gt > wi('cinco', 'mañana')) label(g, '05:00 · ESTACIÓN CON LUZ', 640, (gt - wi('cinco', 'mañana')) / 0.3, { size: 50, bg: '#1f9d55' });
      if (gt > wi('cinco', 'letrero')) { const [x, y] = L.toScreen(S.stage.camera, -6.68, 2.6, -5); g.save(); g.globalAlpha = clamp((gt - wi('cinco', 'letrero')) / 0.3) * 0.9; g.font = `900 40px "${FONTS.ui}"`; text(g, 'SIN LETRERO', Math.min(860, Math.max(220, x)), Math.max(760, y), { size: 40, font: FONTS.ui, weight: 900, color: '#ffcf3a' }); g.restore(); }
      if (gt > wi('cinco', 'escalera')) { const [x, y] = L.toScreen(S.stage.camera, -5.4, 1.2, -13.5); L.redCircle(g, gt - wi('cinco', 'escalera'), x, y, 120); } } },

  // 0:19 · el revisor ya está en tu vagón — clac, clac — las luces se apagan una por una
  revisor: { kind: '3d', init: (K) => { const S = baseT(K, { station: true, fov: 46, fog: [14, 60] }); S.amparo.visible = S.cart.visible = S.chaval.visible = S.chavalPhone.visible = false; const R = S.rev; R.visible = true; R.position.set(0, 0, -13); R.rotation.y = 0; R.faceLight.intensity = 2.0; return S; },
    draw(S, t, info) { const gt = info.globalT, R = S.rev, c1 = wi('clac', 'clac'), c2 = wi('clac', 'clac', 1), l1 = wi('luces', 'una'), l2 = wi('luces', 'una', 1, true);
      S.cars[2].set(gt < l1 ? 1 : 0, t); S.cars[1].set(gt < l1 + 0.5 ? 1 : 0, t); S.cars[0].set(gt < l2 + 0.1 ? 1 : (Math.sin(t * 29) > 0.6 ? 0.5 : 0.08), t); S.dust.update(t);
      const w = clamp(t / 5.5); R.position.z = lerp(-13, -6.5, ease.inOut(w)); walk(R, t, w); const pk = (gt > c1 && gt < c1 + 0.2) || (gt > c2 && gt < c2 + 0.2); R.arms[1].sh.rotation.x = pk ? -1.3 : R.arms[1].sh.rotation.x;
      const c = cam(S, lerp(44, 34, ease.inOut(clamp(t / 6))), [0.35, 1.5, -2.6], [0, 1.5, R.position.z]); L.handheld(c, t, 0.6); },
    overlay(g, t, info) { const gt = info.globalT, c1 = wi('clac', 'clac'), c2 = wi('clac', 'clac', 1); common(g, t, info, { vig: 0.75, capY: 1300 });
      for (const [tc, y] of [[c1, 640], [c2, 780]]) if (gt > tc && gt < tc + 0.7) { flash(g, gt < tc + 0.06 ? 0.2 : 0); big(g, 'CLAC', y, clamp(1 - (gt - tc) / 0.7), { size: 140, glow: 24, glowColor: '#ff2e3e' }); } } },

  // 0:25 · el último boleto: sin marcar, te lo pone en la mano
  boleto: { kind: '2d',
    draw(g, t, info) { const gt = info.globalT, tb = wi('boleto', 'boleto'), tm = wi('boleto', 'marcar'), tu = wi('boleto', 'último'), th = wi('boleto', 'mano');
      const bg = g.createLinearGradient(0, 0, 0, H); bg.addColorStop(0, '#0d1018'); bg.addColorStop(1, '#05060a'); g.fillStyle = bg; g.fillRect(0, 0, W, H);
      g.fillStyle = 'rgba(255,58,42,.08)'; g.fillRect(0, 0, W, H);
      // tu mano abierta (abajo)
      const hy = 1500; g.fillStyle = JACKET; g.beginPath(); g.roundRect(330, hy + 120, 420, 400, 60); g.fill(); g.fillStyle = '#d6a688'; g.beginPath(); g.ellipse(540, hy + 40, 230, 160, 0, 0, 7); g.fill();
      for (let i = 0; i < 4; i++) { g.beginPath(); g.roundRect(345 + i * 100, hy - 230, 82, 240, 40); g.fill(); } g.beginPath(); g.save(); g.translate(300, hy + 20); g.rotate(-0.9); g.roundRect(-40, -170, 80, 200, 40); g.fill(); g.restore();
      // la mano de doña Amparo baja con el boleto
      const k = ease.inOut(clamp((gt - tb) / 1.2)), drop = ease.outBack(clamp((gt - th + 0.2) / 0.5)), y = lerp(-300, 760, k) + drop * 520, rot = lerp(-0.5, -0.12, k) + drop * 0.1;
      ticket(g, 540, y, rot, 2.1, 77, { noHole: true, paper: '#efe6c8' });
      if (drop < 0.9) { g.fillStyle = '#6b4a78'; g.beginPath(); g.roundRect(900, y - 520, 200, 470, 60); g.fill(); g.fillStyle = '#d8ad90'; g.beginPath(); g.ellipse(890, y - 40, 95, 120, 0.3, 0, 7); g.fill(); }
      L.look(g, t, { vig: 0.7, grain: 0.08 }); Z.partChip(g, 5); Z.ruleSticker(g, gt - RULE_T, RULE);
      if (gt > tm) label(g, 'SIN MARCAR', 560, (gt - tm) / 0.3, { size: 56, bg: '#1f9d55' });
      if (gt > tu) label(g, 'EL ÚLTIMO', 680, (gt - tu) / 0.3, { size: 50, bg: '#ff9a1f' });
      for (const c of clipsOf('boleto')) Z.captionClip(g, gt, c, { y: 1250 }); Z.watermark(g); if (t < 0.2) L.glitch(g, t, 0.8, 5); } },

  // 0:31 · las puertas se abren, bajas… el último clac. Volteas: el vagón a oscuras y el carrito vacío
  bajas: { kind: '3d', init: (K) => { const S = litStation(K); const cart = S.cart; cart.visible = true; cart.position.set(-0.6, 0, -9.2); S.rev.visible = false; return S; },
    draw(S, t, info) { const gt = info.globalT, tc = wi('bajas', 'clac', 0, true), tv = wi('volteas', 'volteas'); S.dust.update(t);
      S.cars[0].doors(clamp(t / 0.9)); const dark = gt > tc + 0.05; S.cars[0].set(dark ? 0.02 : 1, t); S.cars[1].set(dark ? 0 : 1, t); S.cars[2].set(0, t);
      const turn = ease.inOut(clamp((gt - tv) / 0.9)), out = ease.inOut(clamp((t - 0.6) / 2.2));
      const px = lerp(-0.6, -3.2, out), look0 = [-4.6, 1.4, -15], look1 = [-0.8, 1.0, -9.2];
      const c = cam(S, lerp(52, 40, turn), [px, 1.6 + Math.abs(Math.sin(t * 6)) * 0.02 * (out < 1 ? 1 : 0), -9.0 + turn * 0.3], [lerp(look0[0], look1[0], turn), lerp(look0[1], look1[1], turn), lerp(look0[2], look1[2], turn)]); L.handheld(c, t, 0.5); },
    overlay(g, t, info, S) { const gt = info.globalT, tc = wi('bajas', 'clac', 0, true) + 0.03, tvac = wi('volteas', 'vacío', 0, true); common(g, t, info, { vig: 0.6, capY: 1300 });
      if (gt > tc && gt < tc + 0.8) { flash(g, gt < tc + 0.07 ? 0.3 : 0); big(g, 'CLAC', 900, clamp(1 - (gt - tc) / 0.8), { size: 150, glow: 26, glowColor: '#ff2e3e' }); }
      if (gt > tvac) { const [x, y] = L.toScreen(S.stage.camera, -0.6, 0.6, -9.2); L.redCircle(g, gt - tvac, x, y, 110); label(g, 'VACÍO', 640, (gt - tvac) / 0.3, { size: 60 }); } } },

  // 0:40 · llegas a casa amaneciendo: tu mamá te abraza… te reconoce
  casa: { kind: '3d', init: (K) => { const S = houseSet(K); const mom = L.person({ top: '#8a4a5a', legs: '#3a3346', hair: 'bun', hairColor: '#3a2a20', skin: '#d6a688' }); mom.position.set(0, 0, -0.55); S.house.add(mom);
      const me = L.person({ top: JACKET, shirt: '#e8e4da', legs: '#2c3340', hair: 'short', hairColor: '#2b2119', skin: '#d6a688' }); me.position.set(0.02, 0, -0.05); me.rotation.y = Math.PI; S.house.add(me); S.mom = mom; S.me = me; return S; },
    draw(S, t, info) { const gt = info.globalT, th = wi('casa', 'abraza'); const hug = ease.inOut(clamp((gt - th + 0.3) / 0.6));
      for (const P of [S.mom, S.me]) P.arms.forEach((a, i) => { a.sh.rotation.x = -1.2 * hug; a.sh.rotation.z = (i ? -1 : 1) * 0.5 * hug; a.el.rotation.x = -0.6 * hug; });
      S.mom.position.z = lerp(-1.0, -0.42, ease.inOut(clamp((gt - wi('casa', 'abre')) / 0.8))); S.mom.neck.rotation.z = 0.2 * hug;
      const k = ease.inOut(clamp(t / 9)); const c = cam(S, lerp(34, 28, k), [lerp(3.6, 3.1, k), 1.55, lerp(4.4, 3.8, k)], [0, 1.25, -0.3]); L.handheld(c, t, 0.4); },
    overlay(g, t, info) { const gt = info.globalT; L.look(g, t, { vig: 0.4, grain: 0.05 }); Z.partChip(g, 5);
      if (gt > wi('casa', 'reconoce', 0, true)) label(g, 'TE RECONOCE', 640, (gt - wi('casa', 'reconoce', 0, true)) / 0.3, { size: 56, bg: '#1f9d55' });
      if (gt > wi('cena', 'cenar')) label(g, '¿NUNCA LLEGASTE?', 760, (gt - wi('cena', 'cenar')) / 0.3, { size: 50 });
      for (const c of clipsOf('casa')) Z.captionClip(g, gt, c, { y: 1300 }); Z.watermark(g); if (t < 0.3) black(g, 1 - t / 0.3); } },

  // 0:49 · regresan las fotos: 200… 201. La última es de hace un minuto
  fotos: { kind: '3d', init: (K) => { const S = houseSet(K); S.ph = povPhone(S); return S; },
    draw(S, t, info) { const gt = info.globalT, t200 = wi('fotos', 'doscientas'), t201 = wi('fotos', 'doscientas', 1), tu = wi('ultima', 'última');
      const c = cam(S, 52, [0.8, 1.5, 2.6], [0.5, 1.0, 0]); L.handheld(c, t, 0.5);
      const n = gt < wi('fotos', 'todas') ? 0 : gt < t200 ? 150 + Math.floor(clamp((gt - wi('fotos', 'todas')) / (t200 - wi('fotos', 'todas'))) * 49) : gt < t201 ? 200 : 201;
      S.ph.paint((cx, w, h) => { drawGallery(cx, w, h, n, 0, n === 0 ? 15 : 0, gt); if (gt > tu) { const a = 0.5 + 0.5 * Math.sin(t * 10); cx.strokeStyle = `rgba(255,46,62,${a})`; cx.lineWidth = 8; cx.strokeRect(2 * 143 + 2, 190 + 4 * 143 + 2, 136, 136); } }); },
    overlay(g, t, info) { const gt = info.globalT, t201 = wi('fotos', 'doscientas', 1); common(g, t, info, { vig: 0.5, capY: 560, noRule: true });
      if (gt > wi('fotos', 'doscientas')) Z.counter(g, gt - wi('fotos', 'doscientas'), 'FOTOS', gt < t201 ? 200 : 201, { bumpAt: t201 - wi('fotos', 'doscientas'), y: 1450 });
      if (gt > wi('ultima', 'minuto')) label(g, 'HACE 1 MINUTO', 760, (gt - wi('ultima', 'minuto')) / 0.3, { size: 54 }); } },

  // 0:56 · la última foto: tu puerta, tomada desde un andén a oscuras… alguien saluda (SUSTO después de «mano»)
  ultima: { kind: '2d',
    draw(g, t, info) { const gt = info.globalT, ta = wi('foto', 'andén'), ts = wi('foto', 'saluda'), tm = wi('foto', 'mano', 0, true) + 0.03, cx = Z.SAFE.cx;
      g.fillStyle = '#05060a'; g.fillRect(0, 0, W, H); const zoom = 1 + 0.06 * t + (gt > tm ? 0.35 * ease.out(clamp((gt - tm) / 0.25)) : 0);
      const fx = gt > tm ? lerp(0, 110, ease.out(clamp((gt - tm) / 0.25))) : 0, fy = gt > tm ? lerp(0, -40, ease.out(clamp((gt - tm) / 0.25))) : 0;
      g.save(); g.translate(cx - fx * zoom, 960 - fy * zoom); g.scale(zoom, zoom); g.rotate(-0.03);
      g.fillStyle = '#f1ead2'; g.shadowColor = 'rgba(0,0,0,.8)'; g.shadowBlur = 40; g.fillRect(-330, -440, 660, 860); g.shadowBlur = 0;
      g.save(); g.beginPath(); g.rect(-300, -410, 600, 700); g.clip();
      g.fillStyle = '#020306'; g.fillRect(-300, -410, 600, 700);
      // al fondo, tu casa amaneciendo (vista lejos, por la boca del andén)
      const sky = g.createLinearGradient(0, -260, 0, 0); sky.addColorStop(0, '#f0a46a'); sky.addColorStop(1, '#ffcf8a'); g.fillStyle = sky; g.fillRect(-150, -260, 300, 260);
      g.fillStyle = '#d9c6a8'; g.fillRect(-110, -170, 220, 170); g.fillStyle = '#ffcf8a'; g.fillRect(-28, -110, 56, 110);
      g.fillStyle = '#c08a2a'; g.fillRect(-12, -70, 24, 44); g.fillStyle = '#d6a688'; g.beginPath(); g.arc(0, -80, 11, 0, 7); g.fill();
      // marco del túnel/andén (oscuro, con columnas)
      g.fillStyle = '#0a0b0e'; g.fillRect(-300, -410, 150, 700); g.fillRect(150, -410, 150, 700); g.fillRect(-300, -410, 600, 150); g.fillStyle = '#16171b'; g.fillRect(-300, 0, 600, 290);
      g.fillStyle = '#b8902a'; g.fillRect(-300, 40, 600, 10);
      // alguien en el andén, saludando
      const wv = gt > ts ? Math.sin(t * 9) * 0.5 : 0, px = 160, py = 120; g.fillStyle = '#0e0f12'; g.beginPath(); g.roundRect(px - 40, py - 40, 80, 170, 20); g.fill();
      g.save(); g.translate(px + 30, py - 20); g.rotate(-2.4 + wv); g.fillRect(-10, 0, 20, 90); g.restore();
      if (gt < tm) { g.fillStyle = '#121317'; g.beginPath(); g.arc(px, py - 70, 32, 0, 7); g.fill(); g.fillStyle = 'rgba(255,255,255,.75)'; g.beginPath(); g.arc(px - 11, py - 74, 3.5, 0, 7); g.arc(px + 11, py - 74, 3.5, 0, 7); g.fill(); }
      else wrong(g, px, py - 70, 0.32, { t, body: false, open: 0.7, pupil: 2.4, tilt: -0.2, seed: 21 });
      const fl = g.createRadialGradient(0, -100, 40, 0, -100, 560); fl.addColorStop(0, 'rgba(255,255,255,.06)'); fl.addColorStop(1, 'rgba(0,0,0,.55)'); g.fillStyle = fl; g.fillRect(-300, -410, 600, 700);
      g.fillStyle = '#ff9a1f'; g.font = '700 30px monospace'; g.textAlign = 'right'; g.fillText('05:40', 285, 275); g.restore();
      text(g, 'hace 1 minuto', 0, 360, { size: 40, font: FONTS.ui, weight: 800, color: '#333' }); g.restore();
      L.look(g, t, { vig: 0.6, grain: 0.08 }); Z.partChip(g, 5);
      if (gt > ta && gt < tm) label(g, 'DESDE UN ANDÉN A OSCURAS', 400, (gt - ta) / 0.3, { size: 44 });
      if (gt > tm && gt < tm + 0.4) { flash(g, gt < tm + 0.07 ? 0.45 : 0); rgbSplit(g, 14 * (1 - (gt - tm) / 0.4)); slices(g, t, 6); }
      for (const c of clipsOf('ultima')) Z.captionClip(g, gt, c, { y: 1420 }); Z.watermark(g); } },

  // 1:02 · un mensaje de tu propio número: «Nos vemos en la vuelta 13»
  mensaje: { kind: '3d', init: (K) => { const S = houseSet(K); S.ph = povPhone(S); return S; },
    draw(S, t, info) { const gt = info.globalT, tv = K_('v13').t - 0.1; const c = cam(S, 52, [0.8, 1.5, 2.6], [0.5, 1.0, 0]); L.handheld(c, t, 0.5); S.ph.position.x = Math.abs(gt - tv) < 0.4 ? Math.sin(t * 90) * 0.003 : 0;
      S.ph.paint((cx, w, h) => L.drawWA(cx, w, h, gt, { name: 'Yo (mi número)', time: '05:42', batt: 1, typing: [tv - 1.4, tv], msgs: [{ at: tv, text: 'Nos vemos en la vuelta 13.', time: '05:42' }] })); },
    overlay(g, t, info) { const gt = info.globalT, te = wi('v13', '13', 0, true) + 0.03; common(g, t, info, { vig: 0.55, capY: 560, noRule: true });
      if (gt > wi('msj', 'número')) label(g, 'DE TU PROPIO NÚMERO', 1450, (gt - wi('msj', 'número')) / 0.3, { size: 46 });
      if (gt > te) { L.glitch(g, t, gt < te + 0.3 ? 1.3 : 0.2, 5); if (gt < te + 0.3) rgbSplit(g, 10); black(g, 0.55 * clamp((gt - te) / 0.3)); const k = ease.outBack(clamp((gt - te) / 0.35)); g.save(); g.translate(Z.SAFE.cx, 900); g.scale(k, k); text(g, 'VUELTA 13', 0, 0, { size: 130, font: FONTS.ui, weight: 900, color: '#ff2e3e', glow: 30, glowColor: '#ff2e3e', spacing: 4 }); g.restore(); } } },

  // 1:07 · FIN + «suscríbete y activa la campanita»
  outro: { kind: '2d',
    draw(g, t, info) { const cx = Z.SAFE.cx, gt = info.globalT, ts = K_('subs').t, tsus = wi('subs', 'suscríbete'), tcam = wi('subs', 'campanita'), tse = wi('subs', 'semana'); g.fillStyle = '#05070d'; g.fillRect(0, 0, W, H);
      const v = g.createRadialGradient(cx, 700, 40, cx, 700, 900); v.addColorStop(0, 'rgba(35,48,143,.5)'); v.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = v; g.fillRect(0, 0, W, H);
      for (let r = 0; r < 2; r++) for (let i = 0; i < 9; i++) { const x = ((i * 150 - t * 260 * (r ? 0.6 : 1)) % 1350 + 1350) % 1350 - 150, y = r ? 1700 : 140; const off = (i + r * 3) % 4 === Math.floor(t * 1.6) % 4; g.fillStyle = off ? 'rgba(20,24,34,.9)' : 'rgba(255,214,150,.16)'; g.fillRect(x, y, 110, 60); }
      // boleto FIN (sube cuando llega «suscríbete»)
      const drop = ease.outBack(clamp(t / 0.6)), up = ease.inOut(clamp((gt - ts + 0.2) / 0.6)), by = lerp(-400, 560, drop) - up * 20, bs = 1 - up * 0.25;
      g.save(); g.translate(cx, by); g.scale(bs, bs); g.rotate(lerp(-0.6, -0.08, drop)); g.shadowColor = 'rgba(0,0,0,.7)'; g.shadowBlur = 50; g.fillStyle = '#ece4c8'; g.beginPath(); g.roundRect(-300, -170, 600, 340, 18); g.fill(); g.shadowBlur = 0;
      g.fillStyle = '#23308f'; g.fillRect(-300, -170, 600, 86); g.fillStyle = '#8a9096'; g.fillRect(-300, -170, 96, 86); text(g, '6', -252, -126, { size: 70, font: FONTS.ui, weight: 900, color: '#fff' });
      text(g, 'LA CIRCULAR', 40, -126, { size: 52, font: FONTS.ui, weight: 900, color: '#fff', spacing: 3 }); text(g, 'ÚLTIMO BOLETO · SIN MARCAR', 0, -30, { size: 28, font: 'monospace', weight: 800, color: '#5d5540' });
      text(g, 'FIN', -60, 62, { size: 110, font: FONTS.ui, weight: 900, color: '#16130e', spacing: 10 });
      g.strokeStyle = 'rgba(90,80,60,.5)'; g.setLineDash([10, 10]); g.lineWidth = 3; g.beginPath(); g.moveTo(170, -84); g.lineTo(170, 170); g.stroke(); g.setLineDash([]); text(g, 'Nº 0001', 235, 130, { size: 26, font: 'monospace', weight: 800, color: '#5d5540' }); g.restore();
      // ¿te lo esperabas? (antes de «suscríbete»)
      if (gt > wi('fin', 'esperabas') && gt < ts) { const k = ease.outBack(clamp((gt - wi('fin', 'esperabas')) / 0.35)); g.save(); g.translate(cx, 1000); g.scale(k, k); text(g, '¿TE LO ESPERABAS?', 0, 0, { size: 76, font: FONTS.ui, weight: 900, color: '#fff' }); g.restore();
        if (gt > wi('fin', 'cuéntame')) text(g, '💬 COMENTA QUÉ HABRÍAS HECHO', cx, 1110, { size: 42, font: FONTS.ui, weight: 900, color: '#ffcf3a', alpha: clamp((gt - wi('fin', 'cuéntame')) / 0.3) }); }
      // botón SUSCRÍBETE + campanita (toque del dedo)
      if (gt > ts - 0.1) { const k = ease.outBack(clamp((gt - ts + 0.1) / 0.35)), pressed = gt > tsus + 0.5, bell = gt > tcam;
        g.save(); g.translate(cx, 880); g.scale(k * (pressed && gt < tsus + 0.65 ? 0.93 : 1), k * (pressed && gt < tsus + 0.65 ? 0.93 : 1)); const lab = pressed ? 'SUSCRITO' : 'SUSCRÍBETE'; g.font = `900 64px "${FONTS.ui}"`; const bw = g.measureText(lab).width + 120;
        g.fillStyle = pressed ? '#3a3d45' : '#ff0033'; g.shadowColor = pressed ? 'transparent' : 'rgba(255,0,51,.6)'; g.shadowBlur = 30; g.beginPath(); g.roundRect(-bw / 2 - 60, -62, bw, 124, 62); g.fill(); g.shadowBlur = 0;
        text(g, lab, -60, 2, { size: 64, font: FONTS.ui, weight: 900, color: '#fff' });
        g.save(); g.translate(bw / 2 + 10, 0); g.rotate(bell ? Math.sin(t * 22) * 0.35 * Math.exp(-(gt - tcam) * 1.5) : 0); g.fillStyle = bell ? '#ffcf3a' : '#fff'; g.beginPath(); g.arc(0, 0, 58, 0, 7); g.fill();
        g.fillStyle = '#05070d'; g.beginPath(); g.moveTo(-24, 16); g.quadraticCurveTo(-24, -30, 0, -30); g.quadraticCurveTo(24, -30, 24, 16); g.lineTo(30, 22); g.lineTo(-30, 22); g.closePath(); g.fill(); g.beginPath(); g.arc(0, 28, 7, 0, 7); g.fill(); g.restore(); g.restore();
        // dedo que toca
        const fk = clamp((gt - tsus) / 0.5), tap = gt > tcam - 0.4 && gt < tcam ? clamp((gt - tcam + 0.4) / 0.4) : 0, fxp = lerp(820, cx - 40, ease.inOut(fk)) + tap * (bw / 2 + 50 - (cx - 40 - cx) - 0) * 0 + (gt > tcam - 0.4 ? lerp(0, bw / 2 + 50, ease.inOut(clamp((gt - tcam + 0.6) / 0.4))) : 0), fyp = lerp(1300, 930, ease.inOut(fk));
        if (gt > tsus - 0.1 && gt < tcam + 1.2) { g.save(); g.globalAlpha = clamp((tcam + 1.2 - gt) / 0.3); g.translate(fxp, fyp); g.rotate(-0.35); g.fillStyle = '#f0c9a8'; g.strokeStyle = '#05070d'; g.lineWidth = 6; g.beginPath(); g.roundRect(-26, -10, 52, 150, 26); g.fill(); g.stroke(); g.beginPath(); g.roundRect(-60, 90, 120, 150, 40); g.fill(); g.stroke(); g.restore(); }
        text(g, 'PARA MÁS HISTORIAS DE TERROR', cx, 1060, { size: 44, font: FONTS.ui, weight: 900, color: '#fff', alpha: clamp((gt - tsus - 0.3) / 0.3) });
        if (gt > tse) text(g, 'Cada semana, un archivo nuevo', cx, 1140, { size: 38, font: FONTS.ui, weight: 800, color: 'rgba(255,255,255,.78)', alpha: clamp((gt - tse) / 0.3) }); }
      L.look(g, t, { vig: 0.5, grain: 0.07 }); Z.partChip(g, 5);
      for (const c of clipsOf('outro')) Z.captionClip(g, gt, c, { y: 1300 }); Z.watermark(g);
      if (t < 0.22) L.glitch(g, t, 1.4, 12); g.fillStyle = 'rgba(255,255,255,.03)'; for (let y = (t * 140) % 6; y < H; y += 6) g.fillRect(0, y, W, 2);
      const end = info.shot.end - info.shot.start; if (t > end - 0.4) { g.fillStyle = `rgba(0,0,0,${clamp((t - end + 0.4) / 0.4)})`; g.fillRect(0, 0, W, H); } } },
};
for (const shot of E.shots) { const def = SC[shot.params?.scene]; if (def) registerShot(shot.id, def); }
