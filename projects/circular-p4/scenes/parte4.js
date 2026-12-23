// parte4.js — LA CIRCULAR · Parte 4 «La cabina» (ganó la B). Voz Edoardo (4_p4_fast), tiempos en _edl.js (edl.py).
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
  L.look(g, t, { vig: o.vig ?? 0.55, grain: 0.06 }); Z.partChip(g, 4);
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
  text(g, 'LO ESCONDISTE', 0, 72, { size: 38, font: FONTS.ui, weight: 900, color: '#fff', spacing: 2 }); g.restore(); }

// ---------- galería de fotos (tú vas desapareciendo de tus propias fotos) ----------
function drawGallery(c, w, h, n, vanish, gone = 0, t = 0) { c.fillStyle = '#000'; c.fillRect(0, 0, w, h);
  c.fillStyle = '#fff'; c.font = '700 24px sans-serif'; c.textAlign = 'left'; c.fillText('01:52', 44, 52); c.textAlign = 'right'; c.fillText('8%', w - 40, 52);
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
  g.fillStyle = '#07080c'; g.beginPath(); g.arc(96, 14, 15, 0, 7); g.fill(); g.restore(); }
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
function cabinTick(S, t) { S.lever.rotation.x = Math.sin(t * 0.9) * 0.45; for (const m of S.lights) { const z = -1.6 - ((m.userData.o + t * 9) % 30); m.position.set(m.userData.o % 4.4 < 2.2 ? -0.75 : 0.75, (m.userData.o % 3 < 1.5) ? 1.75 : 1.08, z); }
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

const SC = {
  // 0:00 · escondiste tu boleto: el revisor mete la mano en el carrito, saca uno al azar… CLAC. No era el tuyo
  mano: { kind: '3d', init: (K) => { const S = baseT(K); amparoFace(S); sleep(S.amparo, false); const R = S.rev; R.visible = true; R.position.set(-0.05, 0, -5.55); R.rotation.y = -Math.PI / 2 + 0.3; R.faceLight.intensity = 1.0; return S; },
    draw(S, t, info) { const gt = info.globalT, tm = wi('metio', 'metió'), tz = wi('metio', 'azar'), tc = wi('clac', 'clac'), R = S.rev; S.cars[0].set(1, t); S.tun.update(t, 42); S.dust.update(t);
      const dig = ease.inOut(clamp((gt - tm) / 0.8)) * (1 - ease.inOut(clamp((gt - tz) / 0.6))); R.upper.rotation.x = 0.55 * dig + 0.15 * (gt > tz ? 1 : 0); R.arms[1].sh.rotation.x = -0.4 - 0.6 * dig - (gt > tz && gt < tc + 0.6 ? 0.9 : 0); R.arms[1].el.rotation.x = Math.sin(t * 9) * 0.25 * dig;
      R.neck.rotation.x = 0.5 * dig + 0.2; S.amparo.neck.rotation.y = -0.4 * ease.inOut(clamp((gt - tm) / 1));
      const k = ease.inOut(clamp(t / 7)); const c = cam(S, lerp(50, 40, k), [0.95, 1.35, lerp(-8.6, -8.1, k)], [-0.35, lerp(1.25, 1.0, k), -5.9]); L.handheld(c, t, 0.7); if (gt > tc && gt < tc + 0.25) c.position.x += Math.sin(t * 70) * 0.02; },
    overlay(g, t, info) { const gt = info.globalT, tc = wi('clac', 'clac'), tt = wi('clac', 'tuyo'); common(g, t, info, { capY: 1230 });
      flash(g, gt > tc && gt < tc + 0.08 ? 0.22 : 0); if (gt > tc && gt < tc + 0.7) big(g, 'CLAC', 1000, clamp(1 - (gt - tc) / 0.7), { size: 150, glow: 24, glowColor: '#ff2e3e' });
      if (gt > tt) label(g, 'NO ERA EL TUYO', 640, (gt - tt) / 0.3, { size: 60, bg: '#1f9d55' });
      winTag(g, gt); if (t < 0.15) black(g, 1 - t / 0.15); } },

  // 0:08 · en algún lugar del tren, una luz se apagó
  luz: { kind: '3d', init: (K) => { const S = baseT(K, { fov: 34, fog: [25, 110] }); S.cars[1].set(0); S.cars[2].set(1); S.amparo.visible = S.cart.visible = false; return S; },
    draw(S, t, info) { const gt = info.globalT, ta = wi('luz', 'apagó', 0, true) + 0.03; S.cars[0].set(1, t + 8); S.cars[2].set(gt < ta ? 1 : 0, t); S.tun.update(t + 8, 42); S.dust.update(t);
      const c = cam(S, lerp(30, 20, ease.inOut(clamp(t / 3))), [0.3, 1.5, -4], [0.05, 1.6, -45]); L.sway(c, t, 0.6); if (gt > ta) c.position.x += Math.sin(t * 60) * 0.03 * Math.exp(-(gt - ta) * 8); },
    overlay(g, t, info) { const gt = info.globalT, ta = wi('luz', 'apagó', 0, true) + 0.03; common(g, t, info, { vig: 0.7, capY: 1250 }); flash(g, gt > ta && gt < ta + 0.06 ? 0.12 : 0);
      if (gt > ta) label(g, '¿DE QUIÉN ERA?', 640, (gt - ta) / 0.3, { size: 56 }); } },

  // 0:11 · doña Amparo señala al frente: «La cabina»
  senala: { kind: '3d', init: (K) => { const S = baseT(K); amparoFace(S); sleep(S.amparo, false); return S; },
    draw(S, t, info) { const gt = info.globalT, ts = wi('senala', 'señala'), A = S.amparo; S.cars[0].set(1, t + 11); S.tun.update(t + 11, 42); S.dust.update(t);
      const up = ease.outBack(clamp((gt - ts) / 0.5)); A.arms[0].sh.rotation.x = lerp(-0.25, -1.45, up); A.arms[0].sh.rotation.z = lerp(0, 0.5, up); A.arms[0].el.rotation.x = lerp(-0.9, -0.1, up); A.neck.rotation.y = lerp(0, 0.5, up) - (gt > K_('cabina0').t ? 0.9 * ease.inOut(clamp((gt - K_('cabina0').t) / 0.5)) : 0);
      const k = ease.inOut(clamp(t / 6)); const c = cam(S, lerp(46, 36, k), [lerp(0.8, 0.5, k), 1.32, lerp(-8.2, -7.8, k)], [-0.85, 1.35, -6.4]); L.handheld(c, t, 0.5); },
    overlay(g, t, info) { const gt = info.globalT, M = K_('cabina0'); common(g, t, info, { vig: 0.8, capY: 1250 });
      if (gt > wi('senala', 'tren')) label(g, '▲ LA CABINA', 640, (gt - wi('senala', 'tren')) / 0.3, { size: 60, bg: '#ff9a1f' }); } },

  // 0:17 · 6 vagones, 5, 4… todos vacíos (caminas hacia el frente)
  vagones: { kind: '3d', init: (K) => { const S = baseT(K, { fov: 50, fog: [12, 60] }); S.amparo.visible = S.cart.visible = false; S.cars[1].set(1); S.cars[2].set(1); return S; },
    draw(S, t, info) { const gt = info.globalT; S.cars[0].set(1, t + 17); S.cars[1].set(1, t + 17); S.cars[2].set(Math.sin(t * 17) > -0.6 ? 1 : 0, t); S.tun.update(t + 17, 42); S.dust.update(t);
      const z = -12 - t * 6.5; const c = cam(S, 54, [0.05, 1.5 + Math.abs(Math.sin(t * 6)) * 0.03, z], [0.05, 1.45, z - 10]); L.handheld(c, t, 0.9); },
    overlay(g, t, info) { const gt = info.globalT, a = wi('vagones', 'seis'), b = wi('vagones', 'cinco'), c = wi('vagones', 'cuatro'); common(g, t, info, { vig: 0.75, capY: 1250 });
      const n = gt < b ? 6 : gt < c ? 5 : 4; if (gt > a - 0.1) Z.counter(g, gt - a + 0.1, 'VAGONES', n, { bumpAt: (n === 6 ? a : n === 5 ? b : c) - a + 0.1, y: 1450 });
      if (gt > wi('vagones', 'vacíos')) label(g, 'TODOS VACÍOS', 640, (gt - wi('vagones', 'vacíos')) / 0.3, { size: 56 }); } },

  // 0:20 · en cada vagón, un celular tirado en el piso… vibrando
  celus: { kind: '3d', init: (K) => { const S = baseT(K, { fov: 44 }); S.amparo.visible = S.cart.visible = false; S.cars[1].set(0); S.cars[2].set(0); S.phs = [];
      for (let i = 0; i < 3; i++) { const ph = L.iphone(); ph.rotation.x = -Math.PI / 2; ph.rotation.z = [0.4, -0.7, 1.9][i]; ph.position.set([-0.35, 0.4, -0.1][i], 0.03, -9 - i * 3.2); ph.scale.setScalar(1.9); S.train.add(ph); S.phs.push(ph); }
      return S; },
    draw(S, t, info) { const gt = info.globalT, tv = wi('celus', 'vibrando'); S.cars[0].set(Math.sin(t * 13) > -0.97 ? 1 : 0, t + 20); S.tun.update(t + 20, 42); S.dust.update(t);
      S.phs.forEach((ph, i) => { const on = gt > tv - 0.2 || i === 0; ph.position.y = 0.03 + (on && Math.sin(t * 9 + i) > 0 ? Math.sin(t * 90 + i) * 0.004 : 0); ph.paint((c, w, h) => L.drawCall(c, w, h, t, { name: ['Mamá', 'Papá', 'Yo'][i], time: '02:0' + i, batt: 4 })); });
      const k = ease.inOut(clamp(t / 4)); const c = cam(S, lerp(48, 40, k), [0.15, lerp(0.85, 0.6, k), lerp(-7.4, -7.9, k)], [-0.25, 0.02, -9.2]); L.handheld(c, t, 0.6); },
    overlay(g, t, info) { common(g, t, info, { vig: 0.75, capY: 1250 }); } },

  // 0:24 · ventana empañada: «no contestes» escrito con el dedo
  ventana: { kind: '2d',
    draw(g, t, info) { const gt = info.globalT, tw = wi('ventana', 'no') - 0.1, te = wi('ventana', 'contestes', 0, true);
      g.fillStyle = '#04060b'; g.fillRect(0, 0, W, H); for (let i = 0; i < 9; i++) { const x = ((i * 260 - t * 900) % 2600 + 2600) % 2600 - 400; g.fillStyle = 'rgba(255,205,140,.55)'; g.beginPath(); g.ellipse(x, 900 + (i % 3) * 70, 160, 14, 0, 0, 7); g.fill(); }
      g.save(); g.filter = 'blur(10px)'; g.fillStyle = 'rgba(190,205,225,.55)'; g.fillRect(-40, 300, W + 80, 1300); g.restore();
      for (let i = 0; i < 160; i++) { const r = rnd(i * 7 + 3); g.fillStyle = 'rgba(230,240,255,.18)'; g.beginPath(); g.arc(r() * W, 320 + r() * 1260, 1 + r() * 4, 0, 7); g.fill(); }
      // trazo del dedo: se escribe letra a letra con la voz
      const msg = 'no contestes', k = clamp((gt - tw) / Math.max(0.6, te - tw)), nshow = Math.floor(msg.length * k + (gt > tw ? 1 : 0));
      g.save(); g.translate(W / 2, 980); g.rotate(-0.05); g.font = `italic 700 ${150}px "Brush Script MT", "Segoe Script", cursive`; g.textAlign = 'center'; g.textBaseline = 'middle';
      const s = msg.slice(0, nshow); g.globalCompositeOperation = 'destination-out'; g.fillStyle = 'rgba(0,0,0,.9)'; g.fillText(s, 0, 0); g.globalCompositeOperation = 'source-over';
      g.fillStyle = 'rgba(14,20,32,.85)'; g.fillText(s, 0, 0); g.strokeStyle = 'rgba(220,235,255,.35)'; g.lineWidth = 2; g.strokeText(s, 0, 0);
      if (gt > te) for (let i = 0; i < 6; i++) { const dx = -380 + i * 150, len = clamp((gt - te - i * 0.1) / 1.5) * 260; g.fillStyle = 'rgba(14,20,32,.8)'; g.fillRect(dx, 50, 8, len); } g.restore();
      const z = 1 + t * 0.02; L.look(g, t, { vig: 0.7, grain: 0.08 }); Z.partChip(g, 4); Z.ruleSticker(g, gt - RULE_T, RULE);
      for (const c of clipsOf('ventana')) Z.captionClip(g, gt, c, { y: 1380 }); Z.watermark(g); } },

  // 0:29 · llegas a la cabina: puerta abierta, sin conductor, la palanca se mueve sola
  cabina: { kind: '3d', init: (K) => cabinSet(K),
    draw(S, t, info) { cabinTick(S, t + 30); const k = ease.inOut(clamp(t / 5)); const c = cam(S, lerp(56, 44, k), [lerp(0.2, 0.35, k), 1.6, lerp(2.4, 0.8, k)], [lerp(0, 0.45, ease.inOut(clamp((info.globalT - wi('cabina', 'palanca')) / 0.6))), 1.1, -1.0]); L.handheld(c, t, 0.6); },
    overlay(g, t, info, S) { const gt = info.globalT, tp = wi('cabina', 'sola'); common(g, t, info, { vig: 0.75, capY: 1300 });
      if (gt > wi('cabina', 'conductor')) label(g, 'SIN CONDUCTOR', 640, (gt - wi('cabina', 'conductor')) / 0.3, { size: 56 });
      if (gt > tp) { const [x, y] = L.toScreen(S.stage.camera, 0.55, 1.35, -0.85); L.redCircle(g, gt - tp, x, y, 110); } } },

  // 0:34 · por el altavoz… es TU voz
  altavoz: { kind: '3d', init: (K) => cabinSet(K),
    draw(S, t, info) { const gt = info.globalT, M = K_('otro'); cabinTick(S, t + 35); const talk = gt > M.t && gt < M.t + M.d;
      const k = ease.inOut(clamp(t / 3)); const c = cam(S, lerp(44, 30, k), [0.2, 1.5, 0.6], [0.6, 2.25, -0.6]); L.handheld(c, t, talk ? 0.9 : 0.4); },
    overlay(g, t, info, S) { const gt = info.globalT, M = K_('otro'), tv = wi('tuvoz', 'voz', 1, true); common(g, t, info, { vig: 0.8, capY: 1300 });
      if (gt > M.t && gt < M.t + M.d + 0.2) { g.save(); g.translate(Z.SAFE.cx, 640); g.strokeStyle = '#ff9a1f'; g.lineWidth = 6; g.shadowColor = '#ff9a1f'; g.shadowBlur = 14; g.beginPath();
        for (let x = -320; x <= 320; x += 8) { const a = Math.sin(x * 0.05 + t * 20) * Math.sin(x * 0.013 + t * 3) * 60 * (0.5 + 0.5 * Math.sin(t * 11)); x === -320 ? g.moveTo(x, a) : g.lineTo(x, a); } g.stroke(); g.restore(); L.glitch(g, t, 0.25, 3); }
      if (gt > tv) { label(g, 'ES TU VOZ', 640, (gt - tv) / 0.3, { size: 76 }); if (gt < tv + 0.3) { rgbSplit(g, 10); flash(g, gt < tv + 0.06 ? 0.35 : 0); } } } },

  // 0:44 · en el radio parpadea una luz roja: alguien espera que contestes
  radio: { kind: '3d', init: (K) => cabinSet(K),
    draw(S, t, info) { cabinTick(S, t + 45); const k = ease.inOut(clamp(t / 4)); const c = cam(S, lerp(44, 34, k), [lerp(-0.1, -0.3, k), lerp(1.6, 1.5, k), lerp(0.9, 0.45, k)], [-0.72, 1.17, -0.88]); L.handheld(c, t, 0.4); },
    overlay(g, t, info, S) { const gt = info.globalT, tr = wi('radio', 'roja'); common(g, t, info, { vig: 0.85, capY: 1300 });
      if (gt > tr) { const [x, y] = L.toScreen(S.stage.camera, -0.65, 1.2, -0.81); L.redCircle(g, gt - tr, x, y, 90); }
      if (gt > wi('radio', 'contestes')) label(g, 'ALGUIEN ESPERA', 640, (gt - wi('radio', 'contestes')) / 0.3, { size: 56 }); } },

  // 0:49 · mamá: «Ya llegó mi hijo… está aquí conmigo, cenando» + la foto
  mama: { kind: '3d', init: (K) => { const S = cabinSet(K); S.ph = povPhone(S); return S; },
    draw(S, t, info) { const gt = info.globalT, m1 = wi('mama', 'ya') - 0.1, m2 = wi('mama', 'está') - 0.1, mf = wi('foto', 'foto') - 0.1; cabinTick(S, t + 50);
      const c = cam(S, 52, [0.1, 1.55, 0.5], [0, 0.9, -1.2]); L.handheld(c, t, 0.6); S.ph.position.x = t < 0.6 ? Math.sin(t * 90) * 0.003 : 0;
      S.ph.paint((cx, w, h) => { L.drawWA(cx, w, h, gt, { name: 'Mamá', time: '02:04', batt: 2, typing: [m1 - 1.2, m1], msgs: [{ at: -1, me: true, text: 'Mamá, soy yo. Sigo en el metro', time: '01:41' }, { at: m1, text: 'Ya llegó mi hijo.', time: '02:04' }, { at: m2, text: 'Está aquí conmigo, cenando.', time: '02:04' }] });
        if (gt > mf) { const k = ease.outBack(clamp((gt - mf) / 0.3)); cx.save(); cx.translate(w - 40 - 230 * k, 560); cx.fillStyle = '#202c33'; cx.beginPath(); cx.roundRect(0, 0, 230, 250, 14); cx.fill(); dinnerPhoto(cx, 8, 8, 214, 234, gt); cx.restore(); } }); },
    overlay(g, t, info) { const gt = info.globalT, mf = wi('foto', 'foto'), tc = wi('foto', 'cámara', 0, true) + 0.03; common(g, t, info, { vig: 0.6, capY: 600 });
      if (gt > mf + 0.5) { const k = ease.outBack(clamp((gt - mf - 0.5) / 0.35)), zz = gt > tc ? 1 + 0.25 * ease.out(clamp((gt - tc) / 0.2)) : 1; g.save(); g.translate(Z.SAFE.cx, 1080); g.scale(k * zz, k * zz); g.rotate(-0.04);
        g.fillStyle = '#f1ead2'; g.shadowColor = 'rgba(0,0,0,.7)'; g.shadowBlur = 40; g.fillRect(-270, -300, 540, 620); g.shadowBlur = 0; dinnerPhoto(g, -245, -275, 490, 520, gt); text(g, 'mi hijo ❤', 0, 285, { size: 40, font: FONTS.ui, weight: 800, color: '#333' }); g.restore();
        if (gt > tc && gt < tc + 0.35) { flash(g, gt < tc + 0.06 ? 0.4 : 0); rgbSplit(g, 12 * (1 - (gt - tc) / 0.35)); } } } },

  // 0:59 · el panel: «VUELTA 13» — nadie ha pasado nunca de la 13
  panel: { kind: '3d', init: (K) => baseT(K),
    draw(S, t, info) { const gt = info.globalT, sw = wi('panel', 'vuelta') - 0.05; S.cars[0].set(gt > sw ? (Math.sin(t * 30) > -0.3 ? 1 : 0) : 1, t + 59); S.tun.update(t + 59, 42); S.dust.update(t);
      ledPanel(S, 'LINEA CIRCULAR', gt < sw ? 'VUELTA 12' : 'VUELTA 13'); const k = ease.inOut(clamp(t / 4)); const c = cam(S, lerp(36, 22, k), [0.15, 1.7, -14.6], [0, 2.02, -18]); L.sway(c, t, 0.5); },
    overlay(g, t, info) { const gt = info.globalT, sw = wi('panel', 'vuelta') - 0.05, tn = wi('nadie', 'nunca'); L.glitch(g, t, Math.abs(gt - sw) < 0.25 ? 1.2 : 0, 5); if (Math.abs(gt - sw) < 0.25) rgbSplit(g, 9); common(g, t, info, { capY: 1250 });
      if (gt > sw) { const k = ease.outBack(clamp((gt - sw) / 0.35)); g.save(); g.translate(Z.SAFE.cx, 600); g.scale(k, k); text(g, 'VUELTA 13', 0, 0, { size: 120, font: FONTS.ui, weight: 900, color: '#ff2e3e', glow: 26, glowColor: '#ff2e3e', spacing: 4 }); g.restore(); }
      if (gt > tn) label(g, 'NADIE HA PASADO DE LA 13', 1450, (gt - tn) / 0.3, { size: 46 }); } },

  // 1:03 · ¿QUÉ HACES? — tarjetas A/B sobre la cabina (luz roja del radio)
  dilema: { kind: '3d', init: (K) => cabinSet(K),
    draw(S, t) { cabinTick(S, t + 63); const c = cam(S, 40, [0.1, 1.6, 0.9], [-0.2, 1.15, -1.0]); L.sway(c, t, 0.5); },
    overlay(g, t, info) { L.look(g, t, { vig: 0.6, grain: 0.06 }); Z.partChip(g, 4); const gt = info.globalT, ta = wi('ab', 'A') - 0.2, tb = wi('ab', 'B') - 0.2;
      if (gt < ta) { const k = ease.outBack(clamp(t / 0.35)); g.save(); g.translate(W / 2, 760); g.scale(k, k); text(g, '¿QUÉ HACES?', 0, 0, { size: 104, font: FONTS.ui, weight: 900, color: '#fff', spacing: 4 }); g.restore(); }
      else Z.fit(g, 0.72, () => L.abCards(g, gt - ta, ['Contestas el radio', 'y hablas con el otro tú', iconA], ['Jalas el freno', 'de emergencia', iconB], { timer: K_('ab').d + 0.4 }));
      if (gt > ta && gt < tb) { g.save(); g.globalAlpha = 0.55; g.fillStyle = '#000'; g.fillRect(140, 1080, 800, 400); g.restore(); }
      Z.watermark(g); } },

  // 1:11 · adelanto del final: solo uno de ustedes dos se baja de este tren
  teaser: { kind: '3d', init: (K) => { const S = baseT(K, { fov: 40 }); S.amparo.visible = S.cart.visible = false; S.cars[1].set(0); S.cars[2].set(0);
      const mk = () => L.person({ top: JACKET, shirt: '#e8e4da', legs: '#2c3340', hair: 'short', hairColor: '#2b2119', skin: '#d6a688' });
      S.a = mk(); S.a.position.set(0.45, 0, -8.4); S.a.rotation.y = Math.PI; S.b = mk(); S.b.position.set(-0.3, 0, -10.6); S.train.add(S.a, S.b); return S; },
    draw(S, t, info) { const gt = info.globalT, tu = wi('teaser', 'uno'); S.cars[0].set(gt > tu ? (Math.sin(t * 24) > 0 ? 1 : 0) : 1, t + 71); S.tun.update(t + 71, 42); S.dust.update(t);
      S.b.neck.rotation.z = 0.25 + Math.sin(t * 13) * 0.04 * (gt > tu ? 1 : 0);
      const k = ease.inOut(clamp(t / 4)); const c = cam(S, lerp(46, 36, k), [0.75, 1.6, lerp(-5.9, -6.4, k)], [-0.2, 1.35, -10.6]); L.handheld(c, t, 0.5); },
    overlay(g, t, info) { const gt = info.globalT, tu = wi('teaser', 'uno'); common(g, t, info, { vig: 0.85, capY: 1250 });
      if (gt > tu) { const k = ease.outBack(clamp((gt - tu) / 0.35)); g.save(); g.translate(Z.SAFE.cx, 640); g.scale(k, k); text(g, 'SOLO UNO SE BAJA', 0, 0, { size: 84, font: FONTS.ui, weight: 900, color: '#ff2e3e', glow: 18, glowColor: '#ff2e3e', spacing: 2 }); g.restore(); } } },
  outro: { kind: '2d',
    draw(g, t, info) { const cx = Z.SAFE.cx; g.fillStyle = '#05070d'; g.fillRect(0, 0, W, H);
      const v = g.createRadialGradient(cx, 700, 40, cx, 700, 900); v.addColorStop(0, 'rgba(35,48,143,.55)'); v.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = v; g.fillRect(0, 0, W, H);
      // vagones pasando al fondo (franjas de ventanas que se apagan una por una)
      for (let r = 0; r < 2; r++) for (let i = 0; i < 9; i++) { const x = ((i * 150 - t * 260 * (r ? 0.6 : 1)) % 1350 + 1350) % 1350 - 150, y = r ? 1700 : 140;
        const off = (i + r * 3) % 4 === Math.floor(t * 1.6) % 4; g.fillStyle = off ? 'rgba(20,24,34,.9)' : 'rgba(255,214,150,.16)'; g.fillRect(x, y, 110, 60); }
      // el boleto cae girando y se queda; el CLAC le hace el agujero
      const drop = ease.outBack(clamp(t / 0.6)), rot = lerp(-0.6, -0.08, drop) + Math.sin(t * 2.2) * 0.03 * Math.exp(-t);
      g.save(); g.translate(cx, lerp(-400, 520, drop)); g.rotate(rot); g.shadowColor = 'rgba(0,0,0,.7)'; g.shadowBlur = 50;
      g.fillStyle = '#ece4c8'; g.beginPath(); g.roundRect(-300, -170, 600, 340, 18); g.fill(); g.shadowBlur = 0;
      g.fillStyle = '#23308f'; g.fillRect(-300, -170, 600, 86); g.fillStyle = '#8a9096'; g.fillRect(-300, -170, 96, 86); text(g, '6', -252, -126, { size: 70, font: FONTS.ui, weight: 900, color: '#fff' });
      text(g, 'LA CIRCULAR', 40, -126, { size: 52, font: FONTS.ui, weight: 900, color: '#fff', spacing: 3 });
      text(g, 'BOLETO · VUELTA 13', 0, -30, { size: 30, font: 'monospace', weight: 800, color: '#5d5540' });
      text(g, 'PARTE 4', -60, 60, { size: 84, font: FONTS.ui, weight: 900, color: '#16130e', spacing: 4 });
      g.strokeStyle = 'rgba(90,80,60,.5)'; g.setLineDash([10, 10]); g.lineWidth = 3; g.beginPath(); g.moveTo(170, -84); g.lineTo(170, 170); g.stroke(); g.setLineDash([]);
      text(g, 'Nº 0137', 235, 130, { size: 26, font: 'monospace', weight: 800, color: '#5d5540' });
      if (t > 0.9) { const k = ease.outBack(clamp((t - 0.9) / 0.15)); g.fillStyle = '#05070d'; g.beginPath(); g.arc(235, 20, 34 * k, 0, 7); g.fill(); }
      g.restore();
      if (t > 0.9 && t < 0.98) { g.fillStyle = 'rgba(255,255,255,.35)'; g.fillRect(0, 0, W, H); }
      if (t > 0.9 && t < 1.6) text(g, 'CLAC', cx + 230, 300, { size: 90, font: FONTS.ui, weight: 900, color: '#ff2e3e', alpha: clamp(1 - (t - 0.9) / 0.7), glow: 20, glowColor: '#ff2e3e' });
      // VOTA EN LOS COMENTARIOS
      if (t > 1.2) { const k = ease.outBack(clamp((t - 1.2) / 0.35)); g.save(); g.translate(cx, 1010); g.scale(k, k); g.font = `900 80px "${FONTS.ui}"`; const vw = g.measureText('VOTA').width;
        g.fillStyle = '#fff'; g.beginPath(); g.roundRect(-vw / 2 - 22, -54, vw + 44, 104, 16); g.fill(); text(g, 'VOTA', 0, 0, { size: 80, font: FONTS.ui, weight: 900, color: '#05070d' });
        text(g, 'EN LOS COMENTARIOS', 0, 98, { size: 56, font: FONTS.ui, weight: 900, color: '#fff' }); g.restore(); }
      const chip = (y, col, L1, L2, t0) => { if (t < t0) return; const k = ease.outBack(clamp((t - t0) / 0.3)); g.save(); g.translate(cx, y); g.scale(k, k); g.fillStyle = 'rgba(14,17,28,.94)'; g.beginPath(); g.roundRect(-330, -42, 660, 84, 20); g.fill(); g.strokeStyle = col; g.lineWidth = 5; g.stroke();
        g.fillStyle = col; g.beginPath(); g.roundRect(-318, -32, 64, 64, 14); g.fill(); text(g, L1, -286, 2, { size: 44, font: FONTS.ui, weight: 900, color: '#fff' }); text(g, L2, 30, 2, { size: 33, font: FONTS.ui, weight: 900, color: '#fff' }); g.restore(); };
      chip(1210, '#2f7bff', 'A', 'CONTESTAS EL RADIO', 1.7); chip(1306, '#ff2e3e', 'B', 'JALAS EL FRENO', 1.95);
      if (t > 2.4) { const b = Math.abs(Math.sin(t * 5)) * 14; g.save(); g.globalAlpha = clamp((t - 2.4) / 0.3); g.fillStyle = '#fff'; g.translate(cx, 1385 + b); g.beginPath(); g.moveTo(-26, -16); g.lineTo(26, -16); g.lineTo(0, 16); g.closePath(); g.fill(); g.restore();
        text(g, 'Sígueme para no perderte la parte 5 (EL FINAL)', cx, 1432, { size: 31, font: FONTS.ui, weight: 800, color: 'rgba(255,255,255,.78)', alpha: clamp((t - 2.5) / 0.3) }); }
      L.look(g, t, { vig: 0.5, grain: 0.07 }); Z.partChip(g, 4); Z.watermark(g);
      if (t < 0.22) L.glitch(g, t, 1.4, 12); g.fillStyle = 'rgba(255,255,255,.03)'; for (let y = (t * 140) % 6; y < H; y += 6) g.fillRect(0, y, W, 2);
      const end = info.shot.end - info.shot.start; if (t > end - 0.4) { g.fillStyle = `rgba(0,0,0,${clamp((t - end + 0.4) / 0.4)})`; g.fillRect(0, 0, W, H); } } },
};
function iconA(g) { g.save(); g.translate(105, -55); g.fillStyle = '#222428'; g.beginPath(); g.roundRect(-80, -50, 160, 100, 12); g.fill(); g.fillStyle = '#ff2020'; g.beginPath(); g.arc(50, -20, 12, 0, 7); g.fill();
  g.fillStyle = '#05070c'; for (let i = 0; i < 4; i++) g.fillRect(-60, -28 + i * 16, 70, 6); g.fillStyle = '#111'; g.fillRect(-100, -20, 18, 50); g.restore(); }
function iconB(g) { g.save(); g.translate(105, -45); g.fillStyle = '#ffcf3a'; g.fillRect(-80, -55, 160, 40); g.fillStyle = '#b01818'; g.beginPath(); g.roundRect(-50, -20, 100, 70, 10); g.fill();
  g.fillStyle = '#fff'; g.font = '900 22px sans-serif'; g.textAlign = 'center'; g.fillText('FRENO', 0, 22); g.fillStyle = '#111'; g.font = '900 20px sans-serif'; g.fillText('EMERGENCIA', 0, -28); g.restore(); }
for (const shot of E.shots) { const def = SC[shot.params?.scene]; if (def) registerShot(shot.id, def); }
