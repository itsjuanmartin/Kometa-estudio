// parte2.js — LA CIRCULAR · Parte 2 «Vuelta doce» (ganó la B). Voz Edoardo (2_p2_fast), tiempos en _edl.js (edl.py).
// Reglas de retención: «GANÓ LA B» solo en pantalla ≤1.5 s sobre la acción, algo nuevo cada pocos segundos, A/B y animación final con «Vota».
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
  L.look(g, t, { vig: o.vig ?? 0.55, grain: 0.06 }); Z.partChip(g, 2);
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
  text(g, 'LE DISTE SU BOLETO', 0, 72, { size: 38, font: FONTS.ui, weight: 900, color: '#fff', spacing: 2 }); g.restore(); }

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

const SC = {
  // 0:00 · el revisor marca el boleto de doña Amparo (CLAC) — ella ni se mueve
  boleto: { kind: '3d', init: (K) => { const S = baseT(K); const R = S.rev; R.visible = true; R.position.set(0.2, 0, -6.55); R.rotation.y = -Math.PI / 2; R.faceLight.intensity = 0.8; return S; },
    draw(S, t, info) { const gt = info.globalT, tc = wi('clac', 'clac'), R = S.rev; S.cars[0].set(1, t); S.cars[1].set(1, t); S.tun.update(t, 42); S.dust.update(t);
      const reach = ease.inOut(clamp((gt - (tc - 0.9)) / 0.7)); R.arms[1].sh.rotation.x = -1.25 * reach; R.upper.rotation.x = 0.35 * reach; R.neck.rotation.x = 0.55 * reach;
      const punch = gt > tc ? Math.exp(-(gt - tc) * 7) : 0; R.arms[1].el.rotation.x = -0.4 * punch;
      const k = ease.inOut(clamp(t / 5)); const c = cam(S, lerp(54, 44, k), [0.85, lerp(1.45, 1.35, k), lerp(-3.0, -3.6, k)], [-0.4, lerp(1.6, 1.35, k), -6.6]); L.handheld(c, t, 0.7);
      if (gt > tc && gt < tc + 0.25) c.position.x += Math.sin(t * 70) * 0.02; },
    overlay(g, t, info) { const gt = info.globalT, tc = wi('clac', 'clac'); common(g, t, info, { capY: 1180 });
      flash(g, gt > tc && gt < tc + 0.08 ? 0.22 : 0); if (gt > tc && gt < tc + 0.7) big(g, 'CLAC', 1000, clamp(1 - (gt - tc) / 0.7), { size: 150, glow: 24, glowColor: '#ff2e3e' });
      winTag(g, gt); if (t < 0.15) black(g, 1 - t / 0.15); } },

  // 0:06 · primer plano: sonríe, como si ya lo supiera
  sonrisa: { kind: '3d', init: (K) => baseT(K),
    draw(S, t) { S.cars[0].set(1, t + 8); S.tun.update(t + 8, 42); S.dust.update(t); S.amparo.neck.rotation.y = -0.35 * ease.inOut(clamp((t - 0.3) / 1)); S.amparo.neck.rotation.z = 0.08 * ease.inOut(clamp((t - 0.8) / 1));
      const k = ease.inOut(clamp(t / 3)); cam(S, lerp(44, 36, k), [lerp(0.35, 0.2, k), 1.4, -7.25], [-0.95, 1.32, -6.6]); L.handheld(S.stage.camera, t, 0.4); },
    overlay(g, t, info) { common(g, t, info, { vig: 0.85, capY: 1250 }); } },

  // 0:09 · el panel LED: «PRÓXIMA ESTACIÓN» → «VUELTA 12»
  panel: { kind: '3d', init: (K) => baseT(K),
    draw(S, t, info) { const gt = info.globalT, sw = wi('panel', 'Vuelta') - 0.05; S.cars[0].set(1, t + 12); S.tun.update(t + 12, 42); S.dust.update(t);
      const glitchy = gt > sw - 0.3 && gt < sw; ledPanel(S, 'LINEA CIRCULAR', gt < sw ? (glitchy && Math.sin(t * 60) > 0 ? '##### ####' : 'PROXIMA ESTACION') : 'VUELTA 12');
      const k = ease.inOut(clamp(t / 4)); const c = cam(S, lerp(36, 22, k), [0.15, 1.7, -14.6], [0, 2.02, -18]); L.sway(c, t, 0.5); },
    overlay(g, t, info) { const gt = info.globalT, sw = wi('panel', 'Vuelta') - 0.05; L.glitch(g, t, Math.abs(gt - sw) < 0.25 ? 1.2 : 0, 5); if (Math.abs(gt - sw) < 0.25) rgbSplit(g, 9); common(g, t, info, { capY: 1250 });
      if (gt > sw) { const k = ease.outBack(clamp((gt - sw) / 0.35)); g.save(); g.translate(Z.SAFE.cx, 600); g.scale(k, k); text(g, 'VUELTA 12', 0, 0, { size: 120, font: FONTS.ui, weight: 900, color: '#ff9a1f', glow: 22, glowColor: '#ff6a00', spacing: 4 }); g.restore(); } } },

  // 0:13 · doña Amparo cuenta con los dedos, te mira y habla
  dedos: { kind: '3d', init: (K) => baseT(K),
    draw(S, t, info) { const gt = info.globalT, ts = K_('doce').t; S.cars[0].set(1, t + 16); S.tun.update(t + 16, 42); S.dust.update(t); const A = S.amparo, arm = A.arms[1];
      const up = ease.inOut(clamp(t / 0.6)) * (1 - ease.inOut(clamp((gt - ts - 0.6) / 0.6))); arm.sh.rotation.x = lerp(-0.25, -1.15, up); arm.el.rotation.x = lerp(-0.9, -0.5, up) + Math.sin(t * 6) * 0.12 * up;
      A.neck.rotation.y = -0.6 * ease.inOut(clamp((gt - (ts - 0.9)) / 0.6)); A.neck.rotation.x = -0.05;
      const k = ease.inOut(clamp(t / 6)); cam(S, lerp(44, 32, k), [lerp(0.7, 0.45, k), 1.32, lerp(-7.9, -7.6, k)], [-0.85, lerp(1.15, 1.32, k), -6.6]); L.handheld(S.stage.camera, t, 0.5); },
    overlay(g, t, info) { const gt = info.globalT, M = K_('doce'); common(g, t, info, { vig: 0.85, capY: 1220 });
      if (gt > M.t && gt < M.t + 1.6) { const k = ease.outBack(clamp((gt - M.t) / 0.3)); g.save(); g.translate(Z.SAFE.cx, 640); g.scale(k, k); text(g, '12', 0, 0, { size: 200, font: FONTS.ui, weight: 900, color: '#ff2e3e', glow: 26, glowColor: '#ff2e3e' }); g.restore(); } } },

  // 0:21 · tu galería: 200 → 180 fotos… y en ninguna sales tú
  galeria: { kind: '3d', init: (K) => { const S = baseT(K); S.ph = povPhone(S); return S; },
    draw(S, t, info) { const gt = info.globalT, t180 = wi('fotos', '180'), tv = wi('fotos', 'ninguna'); S.cars[0].set(1, t + 20); S.tun.update(t + 20, 42); S.dust.update(t);
      const c = cam(S, 52, [SEAT[0], SEAT[1] + 0.05, SEAT[2]], [-0.6, 0.55, -9.4]); L.handheld(c, t, 0.6); S.ph.position.y = -0.035 + (1 - ease.out(clamp(t / 0.5))) * -0.08;
      const n = gt < t180 ? 200 : Math.round(lerp(200, 180, clamp((gt - t180) / 0.5))); S.ph.paint((cx, w, h) => drawGallery(cx, w, h, n, clamp((gt - tv) / 1.2), gt > t180 ? 3 : 0, t)); },
    overlay(g, t, info) { const gt = info.globalT, t180 = wi('fotos', '180'), tv = wi('fotos', 'ninguna'); common(g, t, info, { vig: 0.6, capY: 600 });
      const n = gt < t180 ? 200 : Math.round(lerp(200, 180, clamp((gt - t180) / 0.5))); Z.counter(g, t, 'FOTOS', n, { bumpAt: t180 - G0('galeria') });
      if (gt > tv + 0.3) { const k = ease.outBack(clamp((gt - tv - 0.3) / 0.3)); g.save(); g.translate(Z.SAFE.cx, 1160); g.scale(k, k); g.fillStyle = '#ff2e3e'; g.beginPath(); g.roundRect(-300, -50, 600, 100, 16); g.fill(); text(g, 'YA NO SALES TÚ', 0, 2, { size: 54, font: FONTS.ui, weight: 900, color: '#fff' }); g.restore(); } } },

  // 0:28 · mamá ya no te reconoce
  chat: { kind: '3d', init: (K) => { const S = baseT(K); S.ph = povPhone(S); return S; },
    draw(S, t, info) { const gt = info.globalT, q1 = wi('mama', 'Quién') - 0.1, q2 = wi('mama', 'Por') - 0.1; S.cars[0].set(1, t + 26); S.tun.update(t + 26, 42); S.dust.update(t);
      const c = cam(S, 52, [SEAT[0], SEAT[1] + 0.05, SEAT[2]], [-0.6, 0.55, -9.4]); L.handheld(c, t, 0.6); S.ph.position.x = t < 0.6 ? Math.sin(t * 90) * 0.003 : 0;
      S.ph.paint((cx, w, h) => L.drawWA(cx, w, h, gt, { name: 'Mamá', time: '01:53', batt: 7, typing: [q1 - 1.2, q1], msgs: [{ at: -1, me: true, text: 'Mamá, sigo en el metro. Ya voy', time: '01:40' }, { at: q1, text: '¿Quién eres?', time: '01:53' }, { at: q2, text: '¿Por qué tienes el celular de mi hijo?', time: '01:53' }] })); },
    overlay(g, t, info) { common(g, t, info, { vig: 0.6, capY: 600 }); } },

  // 0:33 · túnel: tu reflejo tarda un segundo en moverse
  reflejo: { kind: '3d', init: (K) => { const S = baseT(K); const { THREE } = T;
      const me = L.person({ seated: true, top: JACKET, shirt: '#e8e4da', legs: '#2c3340', hair: 'short', hairColor: '#2b2119', skin: '#d6a688' }); me.position.set(-1.95, 0.25, -10.6); me.rotation.y = Math.PI / 2;
      me.traverse(o => { if (o.material) { o.material = o.material.clone(); o.material.transparent = true; o.material.opacity = 0.38; if (o.material.color) o.material.color.lerp(new THREE.Color('#7f9cd8'), 0.35); o.material.depthWrite = false; } }); S.train.add(me);
      const pl = new THREE.PointLight('#9fb8ff', 1.4, 2.2, 1.6); pl.position.set(-1.5, 1.6, -10.6); S.train.add(pl); return Object.assign(S, { me }); },
    draw(S, t, info) { const gt = info.globalT, tm = wi('reflejo', 'tarda'); S.cars[0].set(1, t + 30); S.tun.update(t + 30, 46); S.dust.update(t);
      const look = ease.inOut(clamp((gt - tm) / 0.4)), lag = ease.inOut(clamp((gt - (wi('reflejo', 'moverse', 0, true) + 0.03)) / 0.4)); S.me.neck.rotation.y = -0.45 * lag; S.me.neck.rotation.x = 0.05;
      const c = cam(S, lerp(46, 38, ease.inOut(clamp(t / 5))), [0.7, 1.35, -11.7], [-1.95, lerp(1.35, 1.3, look), lerp(-10.6, -10.3, look)]); L.sway(c, t, 0.7); },
    overlay(g, t, info, S) { const gt = info.globalT, tm = wi('reflejo', 'tarda'); common(g, t, info, { vig: 0.75, capY: 1250 });
      if (gt > tm && gt < wi('reflejo', 'moverse', 0, true) + 0.03) { const s = Math.min(1, gt - tm); g.save(); g.fillStyle = 'rgba(0,0,0,.6)'; g.beginPath(); g.roundRect(Z.SAFE.cx - 150, 560, 300, 90, 18); g.fill(); text(g, `0:0${s.toFixed(1).replace('.', ',')}`, Z.SAFE.cx, 606 + 0, { size: 56, font: 'monospace', weight: 900, color: '#ff2e3e' }); g.restore(); }
      const TJ = wi('reflejo', 'moverse', 0, true) + 0.03; if (gt > TJ) { const [x, y] = L.toScreen(S.stage.camera, -1.95, 1.45, -10.6); const j = gt - TJ;
        if (j < 0.45) { g.save(); g.globalAlpha = 0.9; wrong(g, x, y + 10, 1.6 + j * 1.2, { t: gt, body: false, open: 0.9, pupil: 2.4, tilt: 0.45, seed: 8 }); g.restore(); if (j < 0.06) flash(g, 0.5); rgbSplit(g, 14 * (1 - j / 0.45) + 3); slices(g, 90 * (1 - j / 0.45), Math.floor(gt * 30)); }
        else { g.save(); g.globalAlpha = 0.28 + 0.1 * Math.sin(gt * 9); g.globalCompositeOperation = 'screen'; wrong(g, x, y + 10, 1.1, { t: gt, body: false, open: 0.4, tilt: 0.45, seed: 8 }); g.restore(); L.redCircle(g, j - 0.45, x, y, 130); } } } },

  // 0:39 · al fondo, clac: los vagones se apagan y el revisor viene de regreso
  regreso: { kind: '3d', init: (K) => { const S = baseT(K, { fov: 40, fog: [20, 90] }); S.rev.visible = true; S.cars[2].set(1); return S; },
    draw(S, t, info) { const gt = info.globalT, c1 = wi('fondo', 'clac'), c2 = wi('fondo', 'otro');
      S.cars[0].set(1, t + 34); S.cars[2].set(gt < c1 ? 1 : 0, t); S.cars[1].set(gt < c2 ? 1 : 0, t); S.tun.update(t + 34, 42); S.dust.update(t);
      const R = S.rev; const w = ease.inOut(clamp(t / 4)); R.position.set(0.15, 0, lerp(carZ(1) - 5, carZ(1) + 2.5, w)); R.rotation.y = 0; walk(R, t, w); R.neck.rotation.x = 0.3; R.faceLight.intensity = 1.4;
      const c = cam(S, lerp(30, 22, ease.inOut(clamp(t / 6))), [0.32, 1.45, -8.2], [0.05, 1.7, -30]); L.sway(c, t, 0.8);
      for (const cc of [c1, c2]) if (gt > cc) c.position.x += Math.sin(t * 70) * 0.05 * Math.exp(-(gt - cc) * 9); },
    overlay(g, t, info) { const gt = info.globalT; common(g, t, info, { vig: 0.7, capY: 1250 });
      for (const cc of [wi('fondo', 'clac'), wi('fondo', 'otro')]) { flash(g, gt > cc && gt < cc + 0.08 ? 0.16 : 0); if (gt > cc && gt < cc + 0.7) big(g, 'CLAC', 640, clamp(1 - (gt - cc) / 0.7), { size: 130, glow: 20, glowColor: '#ff2e3e' }); } } },

  // 0:45 · 150… 120 fotos
  galeria2: { kind: '3d', init: (K) => { const S = baseT(K); S.ph = povPhone(S); return S; },
    draw(S, t, info) { const gt = info.globalT, a = wi('fotos2', '150'), b = wi('fotos2', '120'); S.cars[0].set(Math.sin(t * 23) > -0.7 ? 1 : 0, t + 40); S.tun.update(t + 40, 46); S.dust.update(t);
      const c = cam(S, 50, [SEAT[0], SEAT[1] + 0.05, SEAT[2]], [-0.6, 0.55, -9.4]); L.handheld(c, t, 1.2);
      const n = gt < b ? Math.round(lerp(180, 150, clamp((gt - a + 0.4) / 0.4))) : Math.round(lerp(150, 120, clamp((gt - b) / 0.4))); S.ph.paint((cx, w, h) => drawGallery(cx, w, h, n, 1, gt < b ? 6 : 10, t)); },
    overlay(g, t, info) { const gt = info.globalT, a = wi('fotos2', '150'), b = wi('fotos2', '120'); common(g, t, info, { vig: 0.7, capY: 600 });
      const n = gt < b ? Math.round(lerp(180, 150, clamp((gt - a + 0.4) / 0.4))) : Math.round(lerp(150, 120, clamp((gt - b) / 0.4))); Z.counter(g, t, 'FOTOS', n, { bumpAt: (gt < b ? a : b) - G0('galeria2') });
      L.glitch(g, t, Math.abs(gt - b) < 0.2 ? 1 : 0, 9); } },

  // 0:48 · te escribe tu propio número
  yo: { kind: '3d', init: (K) => { const S = baseT(K); S.ph = povPhone(S); return S; },
    draw(S, t, info) { const gt = info.globalT, m1 = wi('msg2', 'No') - 0.1, m2 = wi('msg2', 'Yo') - 0.1, m3 = wi('msg2', 'contestame') - 0.1;
      S.cars[0].set(1, t + 44); S.tun.update(t + 44, 42); S.dust.update(t); const c = cam(S, 50, [SEAT[0], SEAT[1] + 0.05, SEAT[2]], [-0.6, 0.55, -9.4]); L.handheld(c, t, 0.6);
      S.ph.position.x = t < 0.6 ? Math.sin(t * 90) * 0.003 : 0;
      S.ph.paint((cx, w, h) => L.drawWA(cx, w, h, gt, { name: 'Yo (mi número)', avatar: JACKET, time: '01:55', batt: 5, status: 'en línea', typing: [m1 - 1.6, m1], msgs: [{ at: m1, text: 'No le hagas caso a la señora.', time: '01:55' }, { at: m2, text: 'Yo sé cómo salir.', time: '01:55' }, { at: m3, text: 'Contéstame.', time: '01:55' }] })); },
    overlay(g, t, info) { const gt = info.globalT, tt = wi('msg', 'tuyo'); common(g, t, info, { vig: 0.6, capY: 600 }); flash(g, gt > tt && gt < tt + 0.08 ? 0.2 : 0); if (gt > tt && gt < tt + 0.3) { rgbSplit(g, 10); slices(g, 60, Math.floor(gt * 30)); }
      if (gt > tt && gt < K_('msg2').t + 0.3) { const k = ease.outBack(clamp((gt - tt) / 0.3)); g.save(); g.translate(Z.SAFE.cx, 1160); g.scale(k, k); g.fillStyle = '#ff2e3e'; g.beginPath(); g.roundRect(-300, -50, 600, 100, 16); g.fill(); text(g, 'ES TU NÚMERO', 0, 2, { size: 56, font: FONTS.ui, weight: 900, color: '#fff' }); g.restore(); } } },

  // 0:56 · ¿QUÉ HACES? — tarjetas A/B
  dilema: { kind: '3d', init: (K) => { const S = baseT(K, { fov: 40, fog: [20, 90] }); S.rev.visible = true; return S; },
    draw(S, t) { S.cars[0].set(1, t + 50); S.cars[1].set(0); S.cars[2].set(0); S.tun.update(t + 50, 42); S.dust.update(t); const R = S.rev; const w = ease.inOut(clamp(t / 10)); R.position.set(0.15, 0, lerp(carZ(1) + 1, carZ(0) - 13, w)); R.rotation.y = 0; walk(R, t, w);
      const c = cam(S, 30, [0.32, 1.45, -8.2], [0.05, 1.7, -30]); L.sway(c, t, 0.8); },
    overlay(g, t, info) { L.look(g, t, { vig: 0.6, grain: 0.06 }); Z.partChip(g, 2); const gt = info.globalT, ta = wi('ab', 'A') - 0.2, tb = wi('ab', 'B') - 0.2;
      if (gt < ta) { const k = ease.outBack(clamp(t / 0.35)); g.save(); g.translate(W / 2, 760); g.scale(k, k); text(g, '¿QUÉ HACES?', 0, 0, { size: 104, font: FONTS.ui, weight: 900, color: '#fff', spacing: 4 }); g.restore(); }
      else Z.fit(g, 0.72, () => L.abCards(g, gt - ta, ['Llamas a tu mamá', 'antes de que te olvide', iconA], ['Le contestas', 'al otro tú', iconB], { timer: K_('ab').d + 0.4 }));
      if (gt > ta && gt < tb) { g.save(); g.globalAlpha = 0.55; g.fillStyle = '#000'; g.fillRect(140, 1080, 800, 400); g.restore(); }
      Z.watermark(g); } },

  // 1:06 · adelanto parte 3: el carrito de doña Amparo… algo se mueve dentro
  teaser: { kind: '3d', init: (K) => baseT(K),
    draw(S, t, info) { const gt = info.globalT, tc = wi('teaser', 'carrito'); S.cars[0].set(gt > tc + 0.3 ? (Math.sin(t * 40) > 0 ? 1 : 0) : 1, t + 60); S.tun.update(t + 60, 42); S.dust.update(t);
      const j = gt > tc - 0.2 ? Math.sin(t * 34) * 0.012 * (Math.sin(t * 5) > 0 ? 1 : 0) : 0; S.cart.position.x = -0.5 + j; S.cart.rotation.z = j * 2;
      const k = ease.inOut(clamp(t / 4)); cam(S, lerp(44, 26, k), [lerp(0.6, 0.35, k), lerp(1.2, 0.95, k), lerp(-7.6, -6.9, k)], [-0.5, 0.55, -6.0]); L.handheld(S.stage.camera, t, 0.5); },
    overlay(g, t, info, S) { const gt = info.globalT, tc = wi('teaser', 'carrito'); if (gt > tc + 0.3 && Math.sin(t * 40) <= 0) { const [x, y] = L.toScreen(S.stage.camera, -0.5, 0.62, -6.0); g.save(); g.shadowColor = '#fff'; g.shadowBlur = 16; g.fillStyle = '#f4f7ff'; for (const dx of [-22, 22]) { g.beginPath(); g.arc(x + dx, y, 6, 0, 7); g.fill(); } g.restore(); }
      common(g, t, info, { vig: 0.85, capY: 1180 });
      if (gt > tc) { const k = ease.outBack(clamp((gt - tc) / 0.35)); g.save(); g.translate(Z.SAFE.cx, 640); g.scale(k, k); text(g, '¿QUÉ HAY ADENTRO?', 0, 0, { size: 76, font: FONTS.ui, weight: 900, color: '#ff2e3e', glow: 18, glowColor: '#ff2e3e', spacing: 2 }); g.restore(); } } },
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
      text(g, 'BOLETO · VUELTA 12', 0, -30, { size: 30, font: 'monospace', weight: 800, color: '#5d5540' });
      text(g, 'PARTE 2', -60, 60, { size: 84, font: FONTS.ui, weight: 900, color: '#16130e', spacing: 4 });
      g.strokeStyle = 'rgba(90,80,60,.5)'; g.setLineDash([10, 10]); g.lineWidth = 3; g.beginPath(); g.moveTo(170, -84); g.lineTo(170, 170); g.stroke(); g.setLineDash([]);
      text(g, 'Nº 0135', 235, 130, { size: 26, font: 'monospace', weight: 800, color: '#5d5540' });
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
      chip(1210, '#2f7bff', 'A', 'LLAMAS A TU MAMÁ', 1.7); chip(1306, '#ff2e3e', 'B', 'LE CONTESTAS AL OTRO TÚ', 1.95);
      if (t > 2.4) { const b = Math.abs(Math.sin(t * 5)) * 14; g.save(); g.globalAlpha = clamp((t - 2.4) / 0.3); g.fillStyle = '#fff'; g.translate(cx, 1385 + b); g.beginPath(); g.moveTo(-26, -16); g.lineTo(26, -16); g.lineTo(0, 16); g.closePath(); g.fill(); g.restore();
        text(g, 'Sígueme para no perderte la parte 3', cx, 1432, { size: 31, font: FONTS.ui, weight: 800, color: 'rgba(255,255,255,.78)', alpha: clamp((t - 2.5) / 0.3) }); }
      L.look(g, t, { vig: 0.5, grain: 0.07 }); Z.partChip(g, 2); Z.watermark(g);
      if (t < 0.22) L.glitch(g, t, 1.4, 12); g.fillStyle = 'rgba(255,255,255,.03)'; for (let y = (t * 140) % 6; y < H; y += 6) g.fillRect(0, y, W, 2);
      const end = info.shot.end - info.shot.start; if (t > end - 0.4) { g.fillStyle = `rgba(0,0,0,${clamp((t - end + 0.4) / 0.4)})`; g.fillRect(0, 0, W, H); } } },
};
function iconA(g) { g.save(); g.translate(105, -55); g.fillStyle = '#05070c'; g.beginPath(); g.roundRect(-70, -110, 140, 230, 22); g.fill(); g.strokeStyle = 'rgba(47,123,255,.9)'; g.lineWidth = 5; g.stroke();
  g.fillStyle = '#00a884'; g.beginPath(); g.arc(0, 40, 36, 0, 7); g.fill(); g.fillStyle = '#fff'; g.font = '900 40px sans-serif'; g.textAlign = 'center'; g.fillText('✆', 0, 54); g.fillStyle = '#e9edef'; g.font = '800 24px sans-serif'; g.fillText('Mamá', 0, -40); g.restore(); }
function iconB(g) { g.save(); g.translate(105, -55); g.fillStyle = '#005c4b'; g.beginPath(); g.roundRect(-110, -60, 220, 100, 22); g.fill(); g.fillStyle = '#e9edef'; g.font = '700 28px sans-serif'; g.textAlign = 'center'; g.fillText('¿Cómo salgo?', 0, 0);
  g.fillStyle = JACKET; g.beginPath(); g.arc(-80, 80, 26, 0, 7); g.fill(); g.restore(); }
for (const shot of E.shots) { const def = SC[shot.params?.scene]; if (def) registerShot(shot.id, def); }
