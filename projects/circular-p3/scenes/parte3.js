// parte3.js — LA CIRCULAR · Parte 3 «El carrito» (ganó la B). Voz Edoardo (3_p3_fast), tiempos en _edl.js (edl.py).
// Reglas de retención: «GANÓ LA B» solo en pantalla ≤1.5 s, algo nuevo cada pocos segundos, susto DESPUÉS de la palabra, A/B y animación final con «Vota».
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
  L.look(g, t, { vig: o.vig ?? 0.55, grain: 0.06 }); Z.partChip(g, 3);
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
  text(g, 'LE CONTESTASTE', 0, 72, { size: 38, font: FONTS.ui, weight: 900, color: '#fff', spacing: 2 }); g.restore(); }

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

const SC = {
  // 0:00 · le contestaste al otro tú: escribe rápido, igualito que tú
  chat: { kind: '3d', init: (K) => { const S = baseT(K); S.ph = povPhone(S); return S; },
    draw(S, t, info) { const gt = info.globalT, m1 = wi('rapido', 'mira') - 0.15; S.cars[0].set(1, t); S.tun.update(t, 42); S.dust.update(t);
      const c = cam(S, 52, [SEAT[0], SEAT[1] + 0.05, SEAT[2]], [-0.6, 0.55, -9.4]); L.handheld(c, t, 0.6); S.ph.position.y = -0.035 + (1 - ease.out(clamp(t / 0.4))) * -0.08;
      S.ph.paint((cx, w, h) => L.drawWA(cx, w, h, gt, { name: 'Yo (mi número)', avatar: JACKET, time: '01:56', batt: 5, status: gt < m1 ? 'escribiendo…' : 'en línea', typing: [wi('rapido', 'escribía') - 0.2, m1],
        msgs: [{ at: -1, text: 'Contéstame.', time: '01:55' }, { at: 0.35, me: true, text: '¿Cómo salgo?', time: '01:56' }, { at: m1, text: 'Mira lo que hay en el carrito de la señora.', time: '01:56' }] })); },
    overlay(g, t, info) { const gt = info.globalT; common(g, t, info, { vig: 0.6, capY: 600 }); winTag(g, gt); if (t < 0.15) black(g, 1 - t / 0.15); } },

  // 0:06 · doña Amparo se queda dormida y suelta el carrito
  dormida: { kind: '3d', init: (K) => { const S = baseT(K); amparoFace(S); return S; },
    draw(S, t, info) { const gt = info.globalT, ts = wi('suelta', 'suelta'), A = S.amparo; S.cars[0].set(1, t + 6); S.tun.update(t + 6, 42); S.dust.update(t);
      const nod = ease.inOut(clamp((gt - wi('dormida', 'dormida')) / 0.8)); sleep(A, gt > wi('dormida', 'queda')); A.neck.rotation.x = 0.38 * nod + Math.sin(t * 1.4) * 0.02 * nod; A.neck.rotation.z = 0.12 * nod;
      const rel = ease.inOut(clamp((gt - ts) / 0.5)); A.arms[1].sh.rotation.x = lerp(-0.85, -0.2, rel); A.arms[1].el.rotation.x = lerp(-0.7, -0.95, rel); S.cart.position.z = -6.0 + rel * 0.08 + Math.sin(t * 3) * 0.004 * rel;
      const k = ease.inOut(clamp(t / 4.5)); const c = cam(S, lerp(48, 42, k), [lerp(0.8, 0.55, k), 1.35, lerp(-7.9, -7.6, k)], [-0.75, lerp(1.25, 1.05, ease.inOut(clamp((gt - ts) / 0.8))), -6.4]); L.handheld(c, t, 0.4); },
    overlay(g, t, info, S) { const gt = info.globalT, ts = wi('suelta', 'suelta', 0, true); common(g, t, info, { vig: 0.8, capY: 1250 });
      if (gt > ts) { const [x, y] = L.toScreen(S.stage.camera, -0.5, 1.0, -5.95); L.redCircle(g, gt - ts, x, y, 120); } } },

  // 0:10 · lo abres despacio (cremallera, linterna del celular)
  abrir: { kind: '3d', init: (K) => { const S = baseT(K); amparoFace(S); sleep(S.amparo, true); S.amparo.neck.rotation.x = 0.38; const { THREE } = T;
      S.hole = new THREE.Mesh(new THREE.PlaneGeometry(0.3, 0.22), new THREE.MeshBasicMaterial({ color: '#050304' })); S.hole.rotation.x = -Math.PI / 2; S.hole.position.set(-0.5, 0.698, -6.0); S.hole.scale.x = 0.01; S.train.add(S.hole);
      const lamp = new THREE.SpotLight('#f2f5ff', 3, 2.5, 0.5, 0.5, 1.5); lamp.position.set(-0.3, 1.4, -6.0); lamp.target.position.set(-0.5, 0.7, -6.0); S.train.add(lamp, lamp.target); return S; },
    draw(S, t) { S.cars[0].set(1, t + 10); S.tun.update(t + 10, 42); S.dust.update(t); S.hole.scale.x = Math.max(0.01, ease.inOut(clamp(t / 1.1)));
      const c = cam(S, lerp(48, 40, t / 1.3), [-0.2, 1.35, -5.75], [-0.5, 0.7, -6.0]); L.handheld(c, t, 0.5); },
    overlay(g, t, info) { common(g, t, info, { vig: 0.9, capY: 1250 }); } },

  // 0:12 · está lleno de boletos, cientos, todos con el mismo agujero… y una foto tuya en cada uno
  boletos: { kind: '2d',
    draw(g, t, info) { const gt = info.globalT, tc = wi('lleno', 'cientos'), ta = wi('lleno', 'agujero'), tf = wi('fotos', 'foto'), tt = wi('fotos', 'tus');
      const zin = ease.inOut(clamp((gt - tf) / 1.6)); const z = lerp(lerp(0.9, 1.05, clamp(t / 4)), 2.7, zin), fx = lerp(540, STAR.x, zin), fy = lerp(1070, STAR.y, zin);
      pile(g, t, z, fx, fy, lerp(1, 0.75, zin));
      if (gt > ta && gt < tf + 0.3) PILE.slice(40, 46).forEach((p, i) => { const [hx, hy] = HOLE(p.x, p.y, p.rot, p.s); const [x, y] = P2S(hx, hy, z, fx, fy); L.redCircle(g, gt - ta - i * 0.08, x, y, 40); });
      L.look(g, t, { vig: 0.5, grain: 0.07 }); Z.partChip(g, 3); Z.ruleSticker(g, gt - RULE_T, RULE);
      if (gt > tc && gt < ta) label(g, 'CIENTOS', 620, (gt - tc) / 0.3, { size: 70 });
      if (gt > ta && gt < tf) label(g, 'MISMO AGUJERO', 620, (gt - ta) / 0.3);
      if (gt > tt) { const [x, y] = P2S(STAR.x - 77 * STAR.s, STAR.y + 16 * STAR.s, z, fx, fy); L.redCircle(g, gt - tt, x, y, 175); label(g, 'TUS FOTOS', 620, (gt - tt) / 0.3, { size: 64 }); }
      for (const c of clipsOf('boletos')) Z.captionClip(g, gt, c, { y: 1250 }); Z.watermark(g); } },

  // 0:21 · hasta abajo hay una nueva: tú, dormido en este vagón, tomada desde el asiento de enfrente
  nueva: { kind: '2d',
    draw(g, t, info) { const gt = info.globalT, tu = wi('dormido', 'tú'), te = wi('dormido', 'enfrente', 0, true);
      pile(g, t + 9, 1.35, 540, 1100, 0.8); g.fillStyle = 'rgba(0,0,0,.45)'; g.fillRect(0, 0, W, H);
      const up = ease.out(clamp(t / 1.1)), s = lerp(1.6, 2.9, ease.inOut(clamp((gt - tu) / 1.2)));
      ticket(g, 540 + lerp(-60, 170 * (s / 2.9), ease.inOut(clamp((gt - tu) / 1.2))), lerp(1900, 1000, up), lerp(0.4, -0.04, up), s, 777, { sleep: true, paper: '#f1ead2' });
      if (t < 0.25) { g.fillStyle = `rgba(255,255,255,${0.5 * (1 - t / 0.25)})`; g.fillRect(0, 0, W, H); }
      L.look(g, t, { vig: 0.55, grain: 0.07 }); Z.partChip(g, 3); Z.ruleSticker(g, gt - RULE_T, RULE);
      if (gt > tu) label(g, 'ES DE ESTA NOCHE · 01:34', 620, (gt - tu) / 0.3, { size: 46, bg: '#ff9a1f' });
      if (gt > te) { label(g, 'TOMADA DESDE ENFRENTE', 1440, (gt - te) / 0.3, { size: 50 }); }
      for (const c of clipsOf('nueva')) Z.captionClip(g, gt, c, { y: 1320 }); Z.watermark(g); } },

  // 0:28 · el asiento de doña Amparo (la cámara se va hacia ella, dormida)
  frente: { kind: '3d', init: (K) => { const S = baseT(K); amparoFace(S); sleep(S.amparo, true); S.amparo.neck.rotation.x = 0.38; S.amparo.neck.rotation.z = 0.12; S.amparo.arms[1].sh.rotation.x = -0.2; return S; },
    draw(S, t) { S.cars[0].set(1, t + 28); S.tun.update(t + 28, 42); S.dust.update(t); const k = ease.in(clamp(t / 1.7));
      const c = cam(S, lerp(50, 30, k), [lerp(1.0, 0.1, k), lerp(1.25, 1.35, k), lerp(-9.8, -7.2, k)], [-0.95, 1.2, -6.6]); L.handheld(c, t, 0.9); },
    overlay(g, t, info, S) { const gt = info.globalT; common(g, t, info, { vig: 0.85, capY: 1250 }); const ta = wi('asiento', 'Amparo');
      if (gt > ta) { const [x, y] = L.toScreen(S.stage.camera, -0.95, 1.3, -6.6); L.redCircle(g, gt - ta, x, y, 170); } } },

  // 0:30 · ya tiene los ojos abiertos (SUSTO después de «abiertos») · sonríe y cierra el carrito
  ojos: { kind: '3d', init: (K) => { const S = baseT(K); amparoFace(S); S.amparo.arms[1].sh.rotation.x = -0.2; return S; },
    draw(S, t, info) { const gt = info.globalT, to = wi('ojos', 'abiertos', 0, true) + 0.03, tsm = wi('sonrie', 'sonríe'), A = S.amparo; S.cars[0].set(1, t + 30); S.tun.update(t + 30, 42); S.dust.update(t);
      const op = gt > to; sleep(A, !op); A.smile.visible = gt > tsm; const lift = ease.out(clamp((gt - to) / 0.25)); A.neck.rotation.x = lerp(0.38, -0.04, lift); A.neck.rotation.z = lerp(0.12, 0, lift); A.neck.rotation.y = -0.45 * lift;
      const hit = gt > to ? Math.exp(-(gt - to) * 5) : 0; const k = ease.inOut(clamp(t / 3));
      const c = cam(S, lerp(38, 33, k) - 9 * hit, [0.2, 1.4, -7.25], [-0.95, 1.33, -6.6]); L.handheld(c, t, op ? 0.3 : 0.6); if (hit > 0.3) c.position.x += Math.sin(t * 80) * 0.01 * hit; },
    overlay(g, t, info) { const gt = info.globalT, to = wi('ojos', 'abiertos', 0, true) + 0.03; common(g, t, info, { vig: 0.9, capY: 1300 });
      if (gt > to && gt < to + 0.07) flash(g, 0.5); if (gt > to && gt < to + 0.35) { rgbSplit(g, 12 * (1 - (gt - to) / 0.35)); slices(g, 50 * (1 - (gt - to) / 0.35), Math.floor(gt * 30)); } } },

  // 0:36 · 90 fotos, 60… ya no queda ninguna de tu cumpleaños
  galeria: { kind: '3d', init: (K) => { const S = baseT(K); S.ph = povPhone(S); return S; },
    draw(S, t, info) { const gt = info.globalT, a = wi('f90', '90'), b = wi('f90', '60'); S.cars[0].set(Math.sin(t * 23) > -0.8 ? 1 : 0, t + 36); S.tun.update(t + 36, 46); S.dust.update(t);
      const c = cam(S, 50, [SEAT[0], SEAT[1] + 0.05, SEAT[2]], [-0.6, 0.55, -9.4]); L.handheld(c, t, 1.0);
      const n = gt < b ? Math.round(lerp(120, 90, clamp((gt - a + 0.3) / 0.4))) : Math.round(lerp(90, 60, clamp((gt - b) / 0.4))); S.ph.paint((cx, w, h) => drawGallery(cx, w, h, n, 1, gt < b ? 9 : 12, t)); },
    overlay(g, t, info) { const gt = info.globalT, a = wi('f90', '90'), b = wi('f90', '60'), tb = wi('f90', 'cumpleaños'); common(g, t, info, { vig: 0.7, capY: 600 });
      const n = gt < b ? Math.round(lerp(120, 90, clamp((gt - a + 0.3) / 0.4))) : Math.round(lerp(90, 60, clamp((gt - b) / 0.4))); Z.counter(g, t, 'FOTOS', n, { bumpAt: (gt < b ? a : b) - G0('galeria') });
      if (gt > tb) label(g, 'CUMPLEAÑOS: 0 FOTOS', 1160, (gt - tb) / 0.3, { size: 50 }); L.glitch(g, t, Math.abs(gt - b) < 0.2 ? 1 : 0, 9); } },

  // 0:40 · clac: se apaga el vagón de al lado
  apagon: { kind: '3d', init: (K) => { const S = baseT(K, { fov: 40, fog: [20, 90] }); S.rev.visible = true; S.cars[1].set(1); return S; },
    draw(S, t, info) { const gt = info.globalT, c1 = wi('clac', 'clac'); S.cars[0].set(1, t + 40); S.cars[1].set(gt < c1 ? 1 : 0, t); S.cars[2].set(0); S.tun.update(t + 40, 42); S.dust.update(t);
      const R = S.rev; R.position.set(0.15, 0, carZ(1) + 4); R.rotation.y = 0; R.neck.rotation.x = 0.3; R.faceLight.intensity = 1.6; R.arms[1].sh.rotation.x = gt > c1 - 0.6 && gt < c1 + 0.3 ? -1.1 : -0.15;
      const c = cam(S, lerp(32, 26, ease.inOut(clamp(t / 3))), [0.32, 1.45, -8.2], [0.05, 1.7, -30]); L.sway(c, t, 0.8); if (gt > c1) c.position.x += Math.sin(t * 70) * 0.05 * Math.exp(-(gt - c1) * 9); },
    overlay(g, t, info) { const gt = info.globalT, c1 = wi('clac', 'clac'); common(g, t, info, { vig: 0.7, capY: 1250 });
      flash(g, gt > c1 && gt < c1 + 0.08 ? 0.16 : 0); if (gt > c1 && gt < c1 + 0.7) big(g, 'CLAC', 640, clamp(1 - (gt - c1) / 0.7), { size: 130, glow: 20, glowColor: '#ff2e3e' }); } },

  // 0:42 · al revisor le quedan tres asientos… dos
  revisor: { kind: '3d', init: (K) => { const S = baseT(K, { fov: 40, fog: [20, 90] }); S.rev.visible = true; S.cars[1].set(0); S.cars[2].set(0); return S; },
    draw(S, t, info) { const gt = info.globalT, d2 = wi('quedan', 'dos'); S.cars[0].set(1, t + 42); S.tun.update(t + 42, 42); S.dust.update(t);
      const R = S.rev; const w = ease.inOut(clamp(t / 2.4)); R.position.set(0.15, 0, lerp(-17.2, -14.4, w)); R.rotation.y = 0; walk(R, t, w); R.neck.rotation.x = 0.35; R.faceLight.intensity = 1.6;
      const c = cam(S, lerp(34, 28, w), [0.55, 1.3, -10.0], [0.1, 1.75, -17]); L.handheld(c, t, 0.7); if (gt > d2) c.position.x += Math.sin(t * 60) * 0.02 * Math.exp(-(gt - d2) * 7); },
    overlay(g, t, info) { const gt = info.globalT, d3 = wi('quedan', 'tres'), d2 = wi('quedan', 'dos'); common(g, t, info, { vig: 0.75, capY: 1250 });
      if (gt > d3 - 0.1) Z.counter(g, gt - d3 + 0.1, 'ASIENTOS', gt < d2 ? 3 : 2, { bumpAt: gt < d2 ? 0.1 : d2 - d3 + 0.1, y: 1450 }); } },

  // 0:45 · tu propio número otra vez: «Ya viene. Rompe tu boleto.»
  yo: { kind: '3d', init: (K) => { const S = baseT(K); S.ph = povPhone(S); return S; },
    draw(S, t, info) { const gt = info.globalT, m1 = wi('rompe', 'ya') - 0.1, m2 = wi('rompe', 'rompe') - 0.1;
      S.cars[0].set(1, t + 45); S.tun.update(t + 45, 42); S.dust.update(t); const c = cam(S, 50, [SEAT[0], SEAT[1] + 0.05, SEAT[2]], [-0.6, 0.55, -9.4]); L.handheld(c, t, 0.7);
      S.ph.position.x = t < 0.7 ? Math.sin(t * 90) * 0.003 : 0;
      S.ph.paint((cx, w, h) => L.drawWA(cx, w, h, gt, { name: 'Yo (mi número)', avatar: JACKET, time: '01:58', batt: 3, status: 'en línea', typing: [m1 - 1.4, m1],
        msgs: [{ at: -1, text: 'Mira lo que hay en el carrito de la señora.', time: '01:56' }, { at: m1, text: 'Ya viene.', time: '01:58' }, { at: m2, text: 'Rompe tu boleto.', time: '01:58' }] })); },
    overlay(g, t, info) { const gt = info.globalT, m2 = wi('rompe', 'rompe'); common(g, t, info, { vig: 0.6, capY: 600 });
      if (gt > m2) label(g, 'ROMPE TU BOLETO', 1160, (gt - m2) / 0.3, { size: 54 }); } },

  // 0:49 · doña Amparo te agarra la muñeca · «Escóndelo aquí»
  muneca: { kind: '3d', init: (K) => { const S = baseT(K); amparoFace(S); S.ph = povPhone(S);
      const arm = new T.THREE.Group(); arm.add(T.box(0.34, 0.07, 0.07, T.mat('#6b4a78', { flat: true }), -0.2, 0, 0)); arm.add(T.box(0.07, 0.045, 0.06, T.mat('#cfa088', { flat: true }), 0, 0, 0));
      for (let i = 0; i < 4; i++) arm.add(T.box(0.012, 0.05, 0.012, T.mat('#c79a82', { flat: true }), 0.012 + i * 0.016, -0.03, 0.03)); arm.scale.setScalar(0.6); arm.rotation.z = 0.35; S.stage.camera.add(arm); S.arm = arm; return S; },
    draw(S, t, info) { const gt = info.globalT, tg = wi('muneca', 'agarra') - 0.1, te = K_('esconde').t + 1.2, A = S.amparo; S.cars[0].set(1, t + 49); S.tun.update(t + 49, 42); S.dust.update(t);
      const close = gt > te; S.ph.visible = S.arm.visible = !close; sleep(A, false); A.smile.visible = false;
      if (!close) { const g2 = ease.outBack(clamp((gt - tg) / 0.25)); S.arm.position.set(lerp(-0.3, -0.05, g2), lerp(-0.14, -0.085, g2), -0.24); S.ph.paint((cx, w, h) => L.drawWA(cx, w, h, gt, { name: 'Yo (mi número)', avatar: JACKET, time: '01:58', batt: 3, status: 'en línea', msgs: [{ at: -1, text: 'Ya viene.', time: '01:58' }, { at: -1, text: 'Rompe tu boleto.', time: '01:58' }] }));
        const c = cam(S, 52, [SEAT[0], SEAT[1] + 0.05, SEAT[2]], [-0.6, 0.55, -9.4]); L.handheld(c, t, 0.6); if (gt > tg + 0.2) S.ph.position.x = Math.sin(t * 40) * 0.002; }
      else { A.neck.rotation.y = -0.5; A.neck.rotation.x = 0.02; A.upper && (A.upper.rotation.x = 0); A.torso.rotation.y = -0.15; const k = ease.inOut(clamp((gt - te) / 4));
        const c = cam(S, lerp(40, 34, k), [0.25, 1.4, -7.3], [-0.95, 1.3, -6.6]); L.handheld(c, t, 0.3); } },
    overlay(g, t, info) { const gt = info.globalT, tg = wi('muneca', 'muñeca', 0, true); common(g, t, info, { vig: 0.85, capY: 1300 }); if (gt > tg - 0.1 && gt < tg) flash(g, 0.12); } },

  // 0:57 · ¿QUÉ HACES? — tarjetas A/B
  dilema: { kind: '3d', init: (K) => { const S = baseT(K, { fov: 40, fog: [20, 90] }); S.rev.visible = true; S.cars[1].set(0); S.cars[2].set(0); return S; },
    draw(S, t) { S.cars[0].set(1, t + 57); S.tun.update(t + 57, 42); S.dust.update(t); const R = S.rev; const w = ease.inOut(clamp(t / 10)); R.position.set(0.15, 0, lerp(-14.4, -12.2, w)); R.rotation.y = 0; walk(R, t, w); R.neck.rotation.x = 0.35; R.faceLight.intensity = 1.6;
      const c = cam(S, 30, [0.55, 1.3, -10.0], [0.1, 1.75, -17]); L.sway(c, t, 0.6); },
    overlay(g, t, info) { L.look(g, t, { vig: 0.6, grain: 0.06 }); Z.partChip(g, 3); const gt = info.globalT, ta = wi('ab', 'A') - 0.2, tb = wi('ab', 'B') - 0.2;
      if (gt < ta) { const k = ease.outBack(clamp(t / 0.35)); g.save(); g.translate(W / 2, 760); g.scale(k, k); text(g, '¿QUÉ HACES?', 0, 0, { size: 104, font: FONTS.ui, weight: 900, color: '#fff', spacing: 4 }); g.restore(); }
      else Z.fit(g, 0.72, () => L.abCards(g, gt - ta, ['Rompes tu boleto', 'como dice el otro tú', iconA], ['Lo escondes', 'en el carrito', iconB], { timer: K_('ab').d + 0.4 }));
      if (gt > ta && gt < tb) { g.save(); g.globalAlpha = 0.55; g.fillStyle = '#000'; g.fillRect(140, 1080, 800, 400); g.restore(); }
      Z.watermark(g); } },

  // 1:06 · adelanto parte 4: la cabina del conductor (luz roja, la voz que conoces)
  teaser: { kind: '3d', init: (K) => { const S = baseT(K, { fov: 40 }); const { THREE } = T; S.cars[1].set(0); S.cars[2].set(0);
      const red = new THREE.PointLight('#ff2020', 0, 6, 1.5); red.position.set(0, 1.6, -CAR + 0.6); S.train.add(red); S.red = red;
      const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.05, 12, 8), new THREE.MeshBasicMaterial({ color: '#ff2020', toneMapped: false })); bulb.position.set(0.55, 1.95, -CAR + 0.08); S.train.add(bulb); S.bulb = bulb;
      const sign = new THREE.Mesh(new THREE.PlaneGeometry(0.7, 0.16), new THREE.MeshBasicMaterial({ toneMapped: false, map: T.canvasTex(420, 96, (c, w, h) => { c.fillStyle = '#1a0606'; c.fillRect(0, 0, w, h); c.fillStyle = '#ff3a2a'; c.font = '900 52px sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('CABINA', w / 2, h / 2 + 2); }) }));
      sign.position.set(0, 1.62, -CAR + 0.06); S.train.add(sign); return S; },
    draw(S, t, info) { const gt = info.globalT, tv = wi('teaser', 'voz'); S.cars[0].set(gt > tv ? (Math.sin(t * 31) > 0.2 ? 1 : 0) : 1, t + 66); S.tun.update(t + 66, 42); S.dust.update(t);
      const p = 0.5 + 0.5 * Math.sin(t * 6); S.red.intensity = 1.5 + 2.5 * p; S.bulb.material.color.setRGB(0.4 + 0.6 * p, 0.05, 0.05);
      const k = ease.inOut(clamp(t / 5)); const c = cam(S, lerp(46, 30, k), [0.25, 1.4, lerp(-10.5, -14.8, k)], [0, 1.6, -CAR]); L.handheld(c, t, 0.5); },
    overlay(g, t, info) { const gt = info.globalT, tv = wi('teaser', 'voz'); common(g, t, info, { vig: 0.85, capY: 1180 });
      if (gt > tv) { const k = ease.outBack(clamp((gt - tv) / 0.35)); g.save(); g.translate(Z.SAFE.cx, 640); g.scale(k, k); text(g, '¿DE QUIÉN ES ESA VOZ?', 0, 0, { size: 70, font: FONTS.ui, weight: 900, color: '#ff2e3e', glow: 18, glowColor: '#ff2e3e', spacing: 2 }); g.restore(); } } },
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
      text(g, 'BOLETO · MARCADO', 0, -30, { size: 30, font: 'monospace', weight: 800, color: '#5d5540' });
      text(g, 'PARTE 3', -60, 60, { size: 84, font: FONTS.ui, weight: 900, color: '#16130e', spacing: 4 });
      g.strokeStyle = 'rgba(90,80,60,.5)'; g.setLineDash([10, 10]); g.lineWidth = 3; g.beginPath(); g.moveTo(170, -84); g.lineTo(170, 170); g.stroke(); g.setLineDash([]);
      text(g, 'Nº 0136', 235, 130, { size: 26, font: 'monospace', weight: 800, color: '#5d5540' });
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
      chip(1210, '#2f7bff', 'A', 'ROMPES TU BOLETO', 1.7); chip(1306, '#ff2e3e', 'B', 'LO ESCONDES EN EL CARRITO', 1.95);
      if (t > 2.4) { const b = Math.abs(Math.sin(t * 5)) * 14; g.save(); g.globalAlpha = clamp((t - 2.4) / 0.3); g.fillStyle = '#fff'; g.translate(cx, 1385 + b); g.beginPath(); g.moveTo(-26, -16); g.lineTo(26, -16); g.lineTo(0, 16); g.closePath(); g.fill(); g.restore();
        text(g, 'Sígueme para no perderte la parte 4', cx, 1432, { size: 31, font: FONTS.ui, weight: 800, color: 'rgba(255,255,255,.78)', alpha: clamp((t - 2.5) / 0.3) }); }
      L.look(g, t, { vig: 0.5, grain: 0.07 }); Z.partChip(g, 3); Z.watermark(g);
      if (t < 0.22) L.glitch(g, t, 1.4, 12); g.fillStyle = 'rgba(255,255,255,.03)'; for (let y = (t * 140) % 6; y < H; y += 6) g.fillRect(0, y, W, 2);
      const end = info.shot.end - info.shot.start; if (t > end - 0.4) { g.fillStyle = `rgba(0,0,0,${clamp((t - end + 0.4) / 0.4)})`; g.fillRect(0, 0, W, H); } } },
};
function iconA(g) { g.save(); g.translate(105, -55); g.rotate(-0.15); g.fillStyle = '#e6ddc2'; g.beginPath(); g.moveTo(-90, -45); g.lineTo(-4, -45); g.lineTo(6, -20); g.lineTo(-6, 5); g.lineTo(4, 45); g.lineTo(-90, 45); g.closePath(); g.fill();
  g.translate(18, 8); g.rotate(0.3); g.beginPath(); g.moveTo(0, -45); g.lineTo(80, -45); g.lineTo(80, 45); g.lineTo(-2, 45); g.lineTo(-12, 5); g.lineTo(0, -20); g.closePath(); g.fill(); g.fillStyle = '#05070c'; g.beginPath(); g.arc(50, 0, 12, 0, 7); g.fill(); g.restore(); }
function iconB(g) { g.save(); g.translate(105, -40); const n = 6, s = 26; for (let y = 0; y < 4; y++) for (let x = 0; x < n; x++) { g.fillStyle = (x + y) % 2 ? '#a3262b' : '#e9dcc4'; g.fillRect(-78 + x * s, -40 + y * s, s, s); }
  g.fillStyle = '#e6ddc2'; g.save(); g.translate(0, -58); g.rotate(-0.2); g.fillRect(-50, -22, 100, 44); g.fillStyle = '#05070c'; g.beginPath(); g.arc(30, 0, 8, 0, 7); g.fill(); g.restore(); g.restore(); }
for (const shot of E.shots) { const def = SC[shot.params?.scene]; if (def) registerShot(shot.id, def); }
