// parte1.js — LA CIRCULAR · Parte 1 «Último tren, 01:34» (≈ 117 s). Voces Piper, tiempos en _edl.js (edl.py).
// Todos los textos van por /series/safe.js: nada se sale del cuadro en Reels / TikTok / Shorts.
// Ganchos: despertar en primera persona, detalle escondido (el Revisor en el cristal, s. 5), regla fija, celular bloqueado,
// contador de estaciones, efecto dominó de apagones, «clac», círculo en las 11 marcas, el doble, chat de mamá, A/B, «¿LO VISTE?».
import { E, registerShot, ease, clamp, lerp, text, FONTS } from '/engine/core.js';
import * as L from '/series/la-circular/metro.js';
import * as Z from '/series/safe.js';
import { EDL } from './_edl.js';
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
const GHOST = [-2.65, -0.5, -9.3];
const RULE_T = K_('mega').t + K_('mega').d + 0.1;                         // la regla se fija al terminar la megafonía
const RULE = 'NO BAJES EN ESTACIONES A OSCURAS';
const SH = Object.fromEntries(E.shots.map(s => [s.params?.scene, s]));
const G0 = (sc) => SH[sc]?.start ?? 0;                          // inicio global de un plano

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
function baseS(K, o = {}) { // tren detenido en la estación a oscuras, con el doble en el andén
  T = K; L.use(K); const S = L.world({ station: true, ...o });
  S.chaval.visible = false; S.chavalPhone.position.set(0.4, 0.012, -9.9); S.chavalPhone.rotation.set(-Math.PI / 2, 0, 0.6);
  S.cars[1].set(0); S.cars[2].set(0);
  const dbl = L.person({ top: JACKET, shirt: '#e8e4da', legs: '#2c3340', hair: 'short', hairColor: '#2b2119', skin: '#d6a688', stare: true });
  const rimR = new T.THREE.PointLight('#ff3a2a', 1.6, 4, 1.5); rimR.position.set(-3.6, 1.9, DOOR_Z - 0.6); S.stage.add(rimR); dbl.position.set(-2.75, 0, DOOR_Z + 0.1); dbl.rotation.y = Math.PI / 2; S.stage.add(dbl);
  const spill = new T.THREE.SpotLight('#cfdcff', 0, 9, 0.7, 0.6, 1.3); spill.position.set(-1.2, 1.2, DOOR_Z + 0.55); spill.target.position.set(-3.5, 1.5, DOOR_Z - 0.4); S.stage.add(spill, spill.target);
  S.rev.position.set(0, 0, -CAR - 2.5); S.rev.visible = false;
  return Object.assign(S, { dbl, spill });
}
const wave = (dbl, t, k = 1) => { const a = dbl.arms[1]; a.sh.rotation.z = 2.55 * k; a.sh.rotation.x = -0.2 * k; a.el.rotation.z = (0.35 + Math.sin(t * 5.5) * 0.45) * k; };
const openDoors = (S, k, beep = 0) => { S.cars[0].doors(k, -1, beep); S.spill.intensity = 2.2 * clamp(k); };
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
  L.look(g, t, { vig: o.vig ?? 0.55, grain: 0.06 }); Z.partChip(g, 1);
  if (!o.noRule && info.globalT >= RULE_T) Z.ruleSticker(g, info.globalT - RULE_T, RULE);
  if (!o.noCap) for (const c of clipsOf(info.shot.params.scene)) Z.captionClip(g, info.globalT, c, { y: o.capY });
  Z.watermark(g);
}
const flash = (g, a) => { if (a > 0) { g.fillStyle = `rgba(255,255,255,${a})`; g.fillRect(0, 0, W, H); } };
const black = (g, a = 1) => { g.fillStyle = `rgba(0,0,0,${a})`; g.fillRect(0, 0, W, H); };
const big = (g, s, y, a = 1, o = {}) => text(g, s, W / 2, y, { size: o.size ?? 120, font: FONTS.ui, weight: 900, color: o.color ?? '#fff', alpha: a, spacing: o.spacing ?? 10, glow: o.glow, glowColor: o.glowColor });

const SC = {
  // 0:00 · te despiertas (párpados) — gancho
  despierta: { kind: '3d', init: (K) => baseT(K),
    draw(S, t) { S.cars[0].set(1, t); S.cars[1].set(1, t); S.tun.update(t, 42); S.dust.update(t); const k = ease.inOut(clamp(t / 1.1));
      const c = cam(S, 60, SEAT, [lerp(0.3, -1.5, k), lerp(0.2, 1.15, k), lerp(-10.0, -8.5, k)]); c.rotation.z += lerp(0.25, 0, k); L.sway(c, t); },
    overlay(g, t, info) { L.eyelids(g, t, 0.45); common(g, t, info); } },

  // 0:04 · el tren no para — DETALLE ESCONDIDO: el Revisor en el cristal
  ventana: { kind: '3d', init: (K) => { const S = baseT(K); S.rev.visible = true; S.rev.position.set(...GHOST); S.rev.rotation.y = Math.PI / 2; S.rev.faceLight.intensity = 0.5; return S; },
    draw(S, t) { S.cars[0].set(1, t + 3); S.cars[1].set(1, t + 3); S.tun.update(t + 3, 42, [0.1, 1.15, 2.6]); S.dust.update(t); S.rev.visible = t > 1.55 && t < 2.05;
      const c = cam(S, 52, [-0.55, 1.38, -7.2], [-3, 1.3, -8.6]); L.sway(c, t); },
    overlay(g, t, info) { common(g, t, info); } },

  // 0:07 · megafonía (interferencia) → la regla se fija arriba
  megafonia: { kind: '3d', init: (K) => baseT(K),
    draw(S, t) { S.cars[0].set(1, t + 6); S.tun.update(t + 6, 42); S.dust.update(t); const k = ease.inOut(clamp(t / 8));
      const c = cam(S, lerp(50, 26, k), [0.25, 1.5, -9.4], [0, 2.18, -10.2]); L.sway(c, t, 0.6); },
    overlay(g, t, info) { const M = K_('mega'), gt = info.globalT, on = gt > M.t && gt < M.t + M.d;
      const gl = (Math.abs(gt - M.t) < 0.35 ? 1 : 0) + (on && Math.sin(t * 7) > 0.88 ? 0.6 : 0); L.glitch(g, t, gl, 3);
      common(g, t, info, { capY: 700 });
      if (on) { g.save(); g.fillStyle = 'rgba(10,12,18,.78)'; g.beginPath(); g.roundRect(W / 2 - 300, 1250, 600, 120, 24); g.fill(); g.strokeStyle = '#ffb23a'; g.lineWidth = 3; g.stroke();
        text(g, 'MEGAFONÍA', W / 2 - 250, 1290, { size: 30, font: 'monospace', weight: 900, color: '#ffb23a', align: 'left' });
        for (let i = 0; i < 26; i++) { const hh = 6 + Math.abs(Math.sin(t * 13 + i * 0.7) * Math.sin(t * 5.3 + i * 0.3)) * 40; g.fillStyle = '#ffb23a'; g.fillRect(W / 2 - 250 + i * 19.5, 1338 - hh / 2, 11, hh); } g.restore(); } } },

  // 0:16 · celular bloqueado: 01:34, mensajes de mamá, 12 %
  movil: { kind: '3d', init: (K) => { const S = baseT(K); S.ph = povPhone(S); return S; },
    draw(S, t) { S.cars[0].set(1, t + 9); S.tun.update(t + 9, 42); S.dust.update(t);
      const c = cam(S, 55, [SEAT[0], SEAT[1] + 0.05, SEAT[2]], [-0.6, 0.55, -9.4]); L.handheld(c, t, 0.7);
      const buzz = (t > 0.6 && t < 1.1) || (t > 1.9 && t < 2.4) ? Math.sin(t * 90) * 0.003 : 0; S.ph.position.x = buzz; S.ph.position.y = -0.035 + (1 - ease.out(clamp(t / 0.5))) * -0.08;
      S.ph.paint((cx, w, h) => L.drawLock(cx, w, h, t, { time: '01:34', batt: 12, notes: [{ at: 0.6, from: 'Mamá', text: '¿Dónde estás? Ya es muy tarde' }, { at: 1.9, from: 'Mamá', text: 'Contesta, por favor' }] })); },
    overlay(g, t, info) { common(g, t, info, { vig: 0.6, capY: 560 }); } },

  // 0:19 · la señora del carrito
  pasajeros: { kind: '3d', init: (K) => baseT(K),
    draw(S, t) { S.cars[0].set(1, t + 12); S.tun.update(t + 12, 42); S.dust.update(t); const k = ease.inOut(clamp(t / 4.4));
      const c = cam(S, lerp(50, 42, k), [lerp(0.6, 0.4, k), 1.25, lerp(-8.4, -8.0, k)], [-0.8, 0.95, -6.3]); L.handheld(c, t); },
    overlay(g, t, info) { common(g, t, info); } },

  // 0:24 · el muchacho de la capucha, iluminado por el celular
  chaval: { kind: '3d', init: (K) => { const S = baseT(K); S.chaval.visible = true; return S; },
    draw(S, t) { S.cars[0].set(1, t + 15); S.tun.update(t + 15, 42); S.dust.update(t); const k = ease.inOut(clamp(t / 5));
      const c = cam(S, lerp(42, 30, k), [-0.65, 1.2, lerp(-11.6, -11.0, k)], [0.9, 1.0, -9.6]); L.handheld(c, t); },
    overlay(g, t, info) { common(g, t, info); } },

  // 0:29 · próxima estación… y no para. Contador 1-2-3
  estaciones: { kind: '3d', init: (K) => baseT(K),
    draw(S, t) { S.cars[0].set(1, t + 16); S.tun.update(t + 16, 46); S.dust.update(t);
      ledPanel(S, 'LINEA CIRCULAR', Math.floor(t * 2) % 2 ? 'ULTIMO TREN' : '01:34');
      const c = cam(S, lerp(30, 46, ease.inOut(clamp(t / 3.2))), [0.35, 1.4, -11.2], [0.1, 1.9, -18]); L.sway(c, t); },
    overlay(g, t, info) { common(g, t, info); } },

  // 0:36 · por la ventanilla: andenes iluminados y vacíos (cortes rápidos)
  andenes: { kind: '3d', init: (K) => baseT(K),
    draw(S, t) { S.cars[0].set(1, t + 20); S.tun.update(t + 20, 40, [0.1, 0.85, 1.6]); S.dust.update(t); const cut = Math.floor(t / 0.75) % 3;
      const P = [[[-0.6, 1.4, -7.0], [-3, 1.25, -8.2]], [[-0.4, 1.2, -12.0], [-3, 1.1, -10.0]], [[-0.7, 1.5, -4.0], [-3, 1.3, -5.6]]][cut];
      const c = cam(S, 50, ...P); L.sway(c, t); },
    overlay(g, t, info) { common(g, t, info); Z.counter(g, t, 'ESTACIONES SIN PARAR', 1 + Math.floor(t / 0.75), { bumpAt: Math.floor(t / 0.75) * 0.75 }); } },

  // 0:39 · «Entonces lo ves»: silueta al fondo, dos vagones atrás
  silueta: { kind: '3d', init: (K) => { const S = baseT(K, { fog: [24, 95] }); S.cars[2].set(1); S.rev.visible = true; S.rev.position.set(0.2, 0, carZ(2) - 5); S.rev.rotation.y = 0; return S; },
    draw(S, t) { S.cars[0].set(1, t + 23); S.cars[1].set(1, t + 23); S.cars[2].set(1, t + 23); S.tun.update(t + 23, 42); S.dust.update(t); S.rev.neck.rotation.x = 0.3;
      const k = ease.inOut(clamp(t / 1.7)); const c = cam(S, lerp(30, 10, k), [0.3, 1.5, -6], [0.2, 1.6, carZ(2) - 5]); L.sway(c, t, 0.5); },
    overlay(g, t, info) { common(g, t, info, { vig: 0.75 }); } },

  // 0:41 · avanza puerta por puerta; «muy alto» (contrapicado); «gorra de revisor» (detalle)
  revisor: { kind: '3d', init: (K) => { const S = baseT(K, { fov: 40, fog: [18, 80] }); S.rev.visible = true; S.cars[2].set(1); return S; },
    draw(S, t, info) { const gt = info.globalT, t1 = wi('entra', 'entra') - 0.1, t2 = wi('alto', 'demasiado', 1) - 0.1;
      S.cars[0].set(1, t + 25); S.cars[1].set(1, t + 25); S.cars[2].set(1, t + 25); S.tun.update(t + 25, 42); S.dust.update(t); const R = S.rev;
      if (gt < t1) { const w = ease.inOut(clamp(t / 4)); R.position.set(0.1, 0, lerp(carZ(1) - 10, carZ(1) - 3, w)); R.rotation.y = 0; walk(R, t, w); R.neck.rotation.x = 0.28; R.upper.rotation.x = 0;
        const c = cam(S, 30, [0.32, 1.45, -8.2], [0.05, 1.6, -30]); L.sway(c, t, 0.8); }
      else if (gt < t2) { const lt = gt - t1; R.position.set(0, 0, carZ(1) + 0.4 - lt * 0.15); walk(R, lt, 0.5); R.upper.rotation.x = 0.5; R.neck.rotation.x = 0.4;    // se agacha para pasar la puerta
        const c = cam(S, 52, [0.55, 0.55, carZ(1) + 3.2], [0, 2.0, carZ(1) + 0.2]); L.handheld(c, lt, 0.6); }
      else { const lt = gt - t2; R.faceLight.intensity = 0; R.position.set(0, 0, carZ(0) - 15.5); R.upper.rotation.x = 0; R.neck.rotation.x = 0.25; R.head.rotation.z = 0.12 * Math.sin(lt * 0.8);
        const k = ease.inOut(clamp(lt / 1.8)); const c = cam(S, lerp(44, 36, k), [0.6, 1.15, -12.6], [0, lerp(1.6, 1.85, k), -15.5]); L.handheld(c, lt, 0.5); } },
    overlay(g, t, info) { common(g, t, info, { vig: 0.7, capY: 1180 }); } },

  // 0:50 · efecto dominó: cada «clac» apaga un vagón
  domino: { kind: '3d', init: (K) => { const S = baseT(K, { fov: 40, fog: [20, 90] }); S.rev.visible = true; return S; },
    draw(S, t, info) { const gt = info.globalT, c1 = wi('hombre', 'marcando'), c2 = wi('oscuras', 'oscuras');
      S.cars[0].set(1, t + 34); S.cars[2].set(gt < c1 ? 1 : 0, t); S.cars[1].set(gt < c2 ? 1 : 0, t); S.tun.update(t + 34, 42); S.dust.update(t);
      const R = S.rev; const w = ease.inOut(clamp(gt / (c2 + 1.6))); R.position.set(0.15, 0, lerp(carZ(1) - 9, carZ(1) + 1.5, w)); R.rotation.y = 0; walk(R, t, w);
      const punch = Math.max(Math.exp(-Math.max(0, gt - c1) * 5) * (gt > c1 - 0.3 ? 1 : 0), Math.exp(-Math.max(0, gt - c2) * 5) * (gt > c2 - 0.3 ? 1 : 0)); R.arms[1].sh.rotation.x = -1.0 * punch;
      const kz = ease.inOut(clamp((t - 0.4) / 6.5)); const c = cam(S, lerp(13, 34, kz), [0.32, 1.45, -8.2], [lerp(R.position.x, 0.05, kz), lerp(1.95, 1.62, kz), lerp(R.position.z, -30, kz)]); L.sway(c, t, 0.8);
      for (const cc of [c1, c2]) if (gt > cc) c.position.x += Math.sin(t * 70) * 0.05 * Math.exp(-(gt - cc) * 9); },
    overlay(g, t, info) { const gt = info.globalT; common(g, t, info, { vig: 0.7 });
      for (const cc of [wi('hombre', 'marcando'), wi('oscuras', 'oscuras')]) { flash(g, gt > cc && gt < cc + 0.08 ? 0.18 : 0); if (gt > cc && gt < cc + 0.7) big(g, 'CLAC', 1240, clamp(1 - (gt - cc) / 0.7)); } } },

  // 0:56 · llega al muchacho. Clac. Apagón. Solo queda su celular vibrando
  clac: { kind: '3d', init: (K) => { const S = baseT(K); S.rev.visible = true; S.chaval.visible = true; S.rev.position.set(0.15, 0, -9.35); S.rev.rotation.y = Math.PI / 2;
      const fp = L.iphone({ color: '#2a2a2e' }); fp.rotation.set(-Math.PI / 2, 0, 0.5 + Math.PI); fp.position.set(0.45, 0.006, -9.9); S.train.add(fp); fp.visible = false; return Object.assign(S, { fp }); },
    draw(S, t, info) { const gt = info.globalT, cl = wi('clac', 'luz'), back = K_('vuelve').t - 0.1, after = gt > back;
      S.cars[0].set(gt > cl && gt < back ? 0 : 1, t + 40); S.tun.update(t + 40, 42); S.dust.update(t);
      S.chaval.visible = !after; S.chavalPhone.visible = !after; S.rev.visible = !after; S.fp.visible = after;
      const R = S.rev; const reach = ease.inOut(clamp((gt - K_('clac').t) / 0.9)); R.arms[1].sh.rotation.x = -1.2 * reach; R.upper.rotation.x = 0.3 * reach; R.neck.rotation.x = 0.5;
      if (after) { S.fp.position.x = 0.45 + Math.sin(t * 80) * 0.002 * (Math.sin(t * 6) > 0 ? 1 : 0); S.fp.paint((c, w, h) => L.drawCall(c, w, h, gt - back, { name: 'Mamá', time: '01:36', batt: 9 })); }
      if (!after) cam(S, 42, [-0.75, 1.3, -11.4], [0.6, 1.25, -9.4]);
      else { const k = ease.inOut(clamp((gt - back) / 1.2)); cam(S, lerp(42, 28, k), [lerp(-0.6, 0.3, k), lerp(1.2, 0.42, k), lerp(-11.2, -10.3, k)], [0.45, 0.0, -9.9]); }
      L.handheld(S.stage.camera, t); },
    overlay(g, t, info) { const gt = info.globalT, cl = wi('clac', 'luz'), back = K_('vuelve').t - 0.1, c0 = wi('clac', 'clac');
      if (gt > cl && gt < back) { black(g); Z.watermark(g); return; }
      common(g, t, info); flash(g, gt > c0 && gt < c0 + 0.08 ? 0.2 : 0); if (gt > c0 && gt < c0 + 0.7) big(g, 'CLAC', 1150, clamp(1 - (gt - c0) / 0.7), { size: 150, glow: 24, glowColor: '#ff2e3e' }); } },

  // 1:03 · Doña Amparo susurra — círculo rojo en las 11 marcas del carrito
  amparo: { kind: '3d', init: (K) => baseT(K),
    draw(S, t) { S.cars[0].set(1, t + 48); S.tun.update(t + 48, 42); S.dust.update(t); S.amparo.neck.rotation.y = -0.55 * ease.inOut(clamp((t - 1) / 0.7));
      const k = ease.inOut(clamp(t / 7)); cam(S, lerp(46, 54, k), [lerp(0.8, 0.95, k), 1.3, lerp(-7.8, -8.0, k)], [-0.65, lerp(1.0, 0.85, k), -6.2]); L.handheld(S.stage.camera, t, 0.7); },
    overlay(g, t, info, S) { const gt = info.globalT, tc = wi('once', 'once'); common(g, t, info, { vig: 0.8, capY: 1180 });
      if (gt > tc) { const [x, y] = L.toScreen(S.stage.camera, -0.5, 0.46, -6.14); L.redCircle(g, gt - tc, x, y, 95); if (gt > tc + 0.4) text(g, '11', Math.min(x + 120, 840), y - 90, { size: 70, font: FONTS.ui, weight: 900, color: '#ff2e3e', glow: 14, glowColor: '#ff2e3e' }); } } },

  // 1:10 · frena por fin, con chispas, en la estación a oscuras
  frenada: { kind: '3d', init: (K) => { const S = baseS(K, { shell: true, fog: [16, 80], ambient: 0.2, exposure: 1.0 }); S.dbl.visible = false;
      const sp = [-1, 1].map(s => { const p = L.sparks(140, s + 7); p.position.set(s * 1.0, -1.02, -2.5); S.train.add(p); return p; }); return Object.assign(S, { sp }); },
    draw(S, t) { const u = clamp(t / 3.3), z = -60 * (1 - u) * (1 - u); S.train.position.z = z;
      S.sp.forEach(p => p.update(t, u < 0.97 ? 1 : clamp((3.5 - t) / 0.3))); S.cars.forEach((c, i) => c.set(i === 0 ? 1 : 0, t)); S.sta.update(t); S.dust.update(t);
      const c = cam(S, 48, [2.15, -0.55, lerp(9, 6, u)], [lerp(0.9, 0.2, u), lerp(-0.6, 0.2, u), -30]); const sh = 0.02 * (1 - u); c.position.x += Math.sin(t * 60) * sh; c.position.y += Math.cos(t * 47) * sh; L.handheld(c, t); },
    overlay(g, t, info) { common(g, t, info); } },

  puertas: { kind: '3d', init: (K) => { const S = baseS(K); S.dbl.visible = false; return S; },
    draw(S, t) { S.cars[0].set(1, t + 10); S.sta.update(t); S.dust.update(t); openDoors(S, clamp((t - 0.2) / 0.9));
      const k = ease.inOut(clamp(t / 1.6)); cam(S, 55, [SEAT[0] - 0.05, SEAT[1], SEAT[2] + 0.4 - k * 0.3], [-3, 1.05, DOOR_Z]); L.handheld(S.stage.camera, t); },
    overlay(g, t, info) { common(g, t, info); } },

  saluda: { kind: '3d', init: (K) => baseS(K),
    draw(S, t) { S.cars[0].set(1, t + 13); S.sta.update(t + 3); S.dust.update(t); openDoors(S, clamp(t / 0.5));
      const appear = clamp((t - 0.25) / 0.6); S.dbl.position.x = lerp(-3.6, -2.75, ease.out(appear)); wave(S.dbl, t, ease.inOut(clamp((t - 0.8) / 0.4)));
      const k = ease.inOut(clamp(t / 3.2)); cam(S, lerp(52, 40, k), [lerp(0.85, 0.3, k), 1.2, lerp(-10.2, -9.6, k)], [-2.75, 1.25, DOOR_Z + 0.1]); L.handheld(S.stage.camera, t); },
    overlay(g, t, info) { common(g, t, info); } },

  cara: { kind: '3d', init: (K) => baseS(K),
    draw(S, t) { S.cars[0].set(1, t + 17); S.sta.update(t + 7); openDoors(S, 1); wave(S.dbl, t + 4, 1 - ease.inOut(clamp((t - 0.8) / 0.6)));
      S.dbl.neck.rotation.z = 0.18 * ease.inOut(clamp((t - 1.4) / 1)); S.dbl.head.rotation.y = 0.05 * Math.sin(t * 0.7);
      const k = ease.inOut(clamp(t / 3)); cam(S, lerp(30, 22, k), [-1.05, 1.5, DOOR_Z - 0.15], [-2.75, lerp(1.45, 1.66, k), DOOR_Z + 0.1]); L.handheld(S.stage.camera, t, 0.6); },
    overlay(g, t, info) { const sg = g.createLinearGradient(0, 0, W, 0); sg.addColorStop(0, 'rgba(0,0,0,.6)'); sg.addColorStop(0.55, 'rgba(0,0,0,0)'); g.fillStyle = sg; g.fillRect(0, 0, W, H);
      common(g, t, info, { vig: 0.85, capY: 1250 }); const tc = wi('cara', 'tiene'); flash(g, info.globalT > tc && info.globalT < tc + 0.1 ? 0.12 : 0); } },

  // 1:24 · te vibra el celular: chat con mamá
  chat: { kind: '3d', init: (K) => { const S = baseS(K); const { THREE } = T;
      const cv = document.createElement('canvas'); cv.width = 400; cv.height = 820; const st = new THREE.CanvasTexture(cv); st.colorSpace = THREE.SRGBColorSpace;
      const ph = new THREE.Group(); ph.position.set(0.0, -0.035, -0.28); ph.rotation.x = -0.12; S.stage.camera.add(ph);
      ph.add(new THREE.Mesh(new THREE.BoxGeometry(0.082, 0.168, 0.009), T.mat('#15161a', { metalness: 0.5, roughness: 0.3 })));
      const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.075, 0.156), new THREE.MeshBasicMaterial({ map: st, toneMapped: false })); scr.position.z = 0.0048; ph.add(scr);
      const skin = T.mat('#d6a688', { flat: true }), sleeve = T.mat(JACKET, { flat: true });
      for (const s of [-1, 1]) { const hd = T.box(0.016, 0.06, 0.022, skin, s * 0.047, -0.035, -0.008); hd.rotation.z = s * 0.12; ph.add(hd); const th = T.box(0.012, 0.038, 0.012, skin, s * 0.036, -0.005, 0.007); th.rotation.z = -s * 0.5; ph.add(th);
        const sl = T.box(0.05, 0.16, 0.05, sleeve, s * 0.07, -0.15, -0.03); sl.rotation.z = s * 0.35; ph.add(sl); }
      const fill = new THREE.PointLight('#c8d6ff', 0.05, 0.5, 2); fill.position.set(0, 0.05, 0.12); ph.add(fill); return Object.assign(S, { ph, cv, st }); },
    draw(S, t, info) { S.cars[0].set(1, t + 20); S.sta.update(t + 9); S.dust.update(t); openDoors(S, 1); wave(S.dbl, t, 0);
      const k = ease.inOut(clamp((t - 1.2) / 3)); const c = cam(S, lerp(55, 44, k), [SEAT[0], SEAT[1] + 0.05, SEAT[2]], [-0.6, 0.55, DOOR_Z - 0.4]); L.handheld(c, t, 0.7);
      const buzz = t < 0.9 ? Math.sin(t * 90) * 0.004 * (Math.sin(t * 9) > 0 ? 1 : 0) : 0; S.ph.position.x = buzz; S.ph.position.y = -0.035 + (1 - ease.out(clamp(t / 0.6))) * -0.08;
      drawChat(S.cv.getContext('2d'), info.globalT); S.st.needsUpdate = true; },
    overlay(g, t, info) { common(g, t, info, { vig: 0.6, capY: 1200 }); } },

  // 1:31 · el Revisor entra en tu vagón agachándose: 3 · 2 · 1 asientos
  revisor2: { kind: '3d', init: (K) => { const S = baseS(K); S.rev.visible = true; return S; },
    draw(S, t) { S.cars[0].set(1, t + 25); S.sta.update(t + 12); S.dust.update(t); openDoors(S, 1, Math.sin(t * 12) > 0 && t > 2.5 ? 4 : 0);
      const R = S.rev; const w = ease.inOut(clamp(t / 2.6)); const z = lerp(-CAR - 1.6, -15.6, w); R.position.set(0, 0, z); R.rotation.y = 0;
      const duck = clamp(1 - Math.abs(z + CAR) / 1.1); R.upper.rotation.x = 0.55 * duck; R.neck.rotation.x = 0.25 + 0.3 * duck; walk(R, t, w);
      R.head.rotation.z = t > 3.2 ? 0.32 * ease.inOut(clamp((t - 3.2) / 0.8)) : 0;
      const c = cam(S, lerp(46, 38, ease.inOut(clamp((t - 2) / 2))), [SEAT[0] - 0.25, SEAT[1] + 0.12, SEAT[2]], [0, 1.55, -18]); L.handheld(c, t); },
    overlay(g, t, info, S) { common(g, t, info); const tt = info.globalT - wi('tres', 'tres'), cm = S.stage.camera;
      if (tt > 0) [[-14.6, '3'], [-13.0, '2'], [-11.6, '1']].forEach(([z, n], i) => { const [x, y, ok] = L.toScreen(cm, 0.75, 1.0, z); if (!ok) return; const k = ease.outBack(clamp((tt - i * 0.25) / 0.35)); if (k <= 0) return;
        g.save(); g.translate(Math.min(Math.max(x, 200), 860), Math.min(y, 1400)); g.scale(k, k); g.shadowColor = '#ff2e3e'; g.shadowBlur = 30; text(g, n, 0, 0, { size: i === 0 ? 150 : 110, font: FONTS.ui, weight: 900, color: i === 0 ? '#ff3b47' : 'rgba(255,255,255,.75)' }); g.restore(); }); } },

  // 1:36 · pitan las puertas. ¿Qué haces?
  pitan: { kind: '3d', init: (K) => { const S = baseS(K); S.rev.visible = true; S.rev.position.set(0, 0, -15.6); S.rev.head.rotation.z = 0.32; return S; },
    draw(S, t) { S.cars[0].set(1, t + 29); S.sta.update(t + 15); openDoors(S, 1, Math.sin(t * 12) > 0 ? 4 : 0);
      const cut = t > 1.4; if (!cut) cam(S, 46, [SEAT[0] - 0.2, 1.15, SEAT[2] + 0.3], [-3, 1.2, DOOR_Z]); else cam(S, lerp(38, 28, ease.inOut(clamp((t - 1.4) / 2))), [SEAT[0] - 0.25, SEAT[1] + 0.12, SEAT[2]], [0, 1.6, -18]);
      L.handheld(S.stage.camera, t); },
    overlay(g, t, info) { common(g, t, info, { noCap: info.globalT > wi('pitan', 'qué') - 0.05 }); const q = info.globalT - wi('pitan', 'qué');
      if (Math.sin(t * 12) > 0) { g.fillStyle = 'rgba(255,40,40,.08)'; g.fillRect(0, 0, W, H); }
      if (q > 0) { const k = ease.outBack(clamp(q / 0.35)); g.save(); g.translate(W / 2, 700); g.scale(k, k); big(g, '¿QUÉ HACES?', 0, 1, { size: 104, spacing: 4 }); g.restore(); } } },

  // 1:39 · tarjetas A/B (encogidas al área segura)
  dilema: { kind: '3d', init: (K) => { const S = baseS(K); S.rev.visible = true; S.rev.position.set(0, 0, -14.2); S.rev.head.rotation.z = 0.32; return S; },
    draw(S, t) { S.cars[0].set(1, t + 33); S.sta.update(t + 18); openDoors(S, 1, Math.sin(t * 12) > 0 ? 4 : 0);
      const c = cam(S, lerp(34, 26, ease.inOut(clamp(t / 9))), [SEAT[0] - 0.25, SEAT[1] + 0.12, SEAT[2]], [0, 1.6, -18]); L.handheld(c, t); },
    overlay(g, t, info) { L.look(g, t, { vig: 0.6, grain: 0.06 }); Z.partChip(g, 1); const gt = info.globalT, ta = wi('ab', 'A') - 0.2, tb = wi('ab', 'B') - 0.2;
      Z.fit(g, 0.72, () => L.abCards(g, gt - ta, ['Saltas al andén', 'donde te espera el otro tú', iconA], ['Le das al revisor', 'el boleto de la señora', iconB], { timer: K_('ab').d + 0.4 }));
      if (gt < tb) { g.save(); g.globalAlpha = 0.55; g.fillStyle = '#000'; g.fillRect(140, 1080, 800, 400); g.restore(); }      // la B aparece cuando la nombra
      Z.watermark(g); } },

  // 1:49 · el Revisor gira la cabeza hacia ti → negro
  cierre: { kind: '3d', init: (K) => { const S = baseS(K); S.rev.visible = true; S.rev.position.set(0.05, 0, -12.6); return S; },
    draw(S, t) { S.cars[0].set(t > 3.6 ? 0 : 1, t + 40); S.sta.update(t + 20); openDoors(S, 1);
      const R = S.rev; R.head.rotation.y = lerp(1.2, 0, ease.inOut(clamp((t - 0.6) / 1.2))); R.neck.rotation.x = 0.35; R.upper.rotation.x = 0.15; R.faceLight.intensity = 0.9;
      const k = ease.inOut(clamp(t / 3.6)); cam(S, lerp(40, 24, k), [SEAT[0] - 0.4, SEAT[1] + 0.05, SEAT[2] + 0.2], [0.05, 2.05, -12.6]); L.handheld(S.stage.camera, t, 0.5); },
    overlay(g, t, info) { common(g, t, info, { capY: 1250 }); if (t > 3.6) black(g); } },

  // 1:53 · ¿LO VISTE? — repetición del detalle escondido + sígueme
  replay: { kind: '3d', init: (K) => { const S = baseT(K); S.rev.visible = true; S.rev.position.set(...GHOST); S.rev.rotation.y = Math.PI / 2; S.rev.faceLight.intensity = 0.8; return S; },
    draw(S, t) { S.cars[0].set(1, 4.6); S.cars[1].set(1, 4.6); S.tun.update(4.6, 42, [0.1, 1.15]); const k = ease.inOut(clamp(t / 1.2));
      cam(S, lerp(52, 22, k), [-0.55, 1.38, -7.2], [lerp(-3, GHOST[0], k), lerp(1.3, GHOST[1] + 2.2, k), lerp(-8.6, GHOST[2], k)]); },
    overlay(g, t, info, S) { L.look(g, t, { vig: 0.8 }); Z.partChip(g, 1); g.fillStyle = 'rgba(255,255,255,.04)'; for (let y = 0; y < H; y += 5) g.fillRect(0, y, W, 2);
      text(g, '¿LO VISTE?', W / 2, 450, { size: 104, font: FONTS.ui, weight: 900, color: '#fff', spacing: 3, alpha: clamp(t / 0.3) });
      const sec = Math.round(G0('ventana') + 1.8);
      g.save(); g.globalAlpha = clamp(t / 0.3); g.fillStyle = '#ff2e3e'; g.beginPath(); g.roundRect(W / 2 - 160, 530, 320, 64, 14); g.fill(); text(g, `◀◀  SEGUNDO ${sec}`, W / 2, 563, { size: 34, font: FONTS.ui, weight: 900, color: '#fff' }); g.restore();
      if (t > 1.1) { const [x, y] = L.toScreen(S.stage.camera, GHOST[0], GHOST[1] + 2.2, GHOST[2] + 0.02); L.redCircle(g, t - 1.1, x, y, 150); }
      if (t > 2.0) { const k = ease.outBack(clamp((t - 2.0) / 0.4)); g.save(); g.translate(W / 2, 1400); g.scale(k, k); g.fillStyle = '#fff'; g.beginPath(); g.roundRect(-340, -64, 680, 128, 64); g.fill();
        text(g, 'SÍGUEME · PARTE 2', 0, 2, { size: 46, font: FONTS.ui, weight: 900, color: '#0b0d12' }); g.restore(); }
      Z.watermark(g); } },
  // 1:16 · adelanto de la parte 2: Doña Amparo gira hacia ti; círculo en las 11 marcas
  teaser: { kind: '3d', init: (K) => baseT(K),
    draw(S, t) { S.cars[0].set(t > 3.6 ? (Math.sin(t * 40) > 0 ? 1 : 0) : 1, t + 60); S.tun.update(t + 60, 42); S.dust.update(t);
      S.amparo.neck.rotation.y = 0.6 * (1 - ease.inOut(clamp((t - 0.4) / 0.9))); S.amparo.neck.rotation.x = 0.25 * (1 - ease.inOut(clamp((t - 0.4) / 0.9)));
      const k = ease.inOut(clamp(t / 4)); cam(S, lerp(40, 30, k), [lerp(1.0, 0.8, k), 1.35, lerp(-7.9, -7.6, k)], [-0.95, lerp(1.2, 1.32, k), -6.6]); L.handheld(S.stage.camera, t, 0.5); },
    overlay(g, t, info, S) { const gt = info.globalT, tc = wi('teaser', 'once'); common(g, t, info, { vig: 0.8, capY: 1180 });
      if (gt > tc) { const k = ease.outBack(clamp((gt - tc) / 0.35)); g.save(); g.translate(Z.SAFE.cx, 1290); g.scale(k, k); text(g, '11 VUELTAS', 0, 0, { size: 96, font: FONTS.ui, weight: 900, color: '#ff2e3e', glow: 18, glowColor: '#ff2e3e', spacing: 4 }); g.restore(); } } },

  // 1:20 · animación final: un boleto cae, el revisor lo marca (CLAC) — «VOTA EN LOS COMENTARIOS» — A / B — sígueme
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
      text(g, 'BOLETO SENCILLO · 01:34', 0, -30, { size: 30, font: 'monospace', weight: 800, color: '#5d5540' });
      text(g, 'PARTE 1', -60, 60, { size: 84, font: FONTS.ui, weight: 900, color: '#16130e', spacing: 4 });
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
      chip(1210, '#2f7bff', 'A', 'SALTAS AL ANDÉN', 1.7); chip(1306, '#ff2e3e', 'B', 'LE DAS SU BOLETO', 1.95);
      if (t > 2.4) { const b = Math.abs(Math.sin(t * 5)) * 14; g.save(); g.globalAlpha = clamp((t - 2.4) / 0.3); g.fillStyle = '#fff'; g.translate(cx, 1385 + b); g.beginPath(); g.moveTo(-26, -16); g.lineTo(26, -16); g.lineTo(0, 16); g.closePath(); g.fill(); g.restore();
        text(g, 'Sígueme para no perderte la parte 2', cx, 1432, { size: 31, font: FONTS.ui, weight: 800, color: 'rgba(255,255,255,.78)', alpha: clamp((t - 2.5) / 0.3) }); }
      L.look(g, t, { vig: 0.5, grain: 0.07 }); Z.partChip(g, 1); Z.watermark(g);
      if (t < 0.22) L.glitch(g, t, 1.4, 12); g.fillStyle = 'rgba(255,255,255,.03)'; for (let y = (t * 140) % 6; y < H; y += 6) g.fillRect(0, y, W, 2);
      const end = info.shot.end - info.shot.start; if (t > end - 0.4) { g.fillStyle = `rgba(0,0,0,${clamp((t - end + 0.4) / 0.4)})`; g.fillRect(0, 0, W, H); } } },
};
function iconA(g) { g.fillStyle = '#05070c'; g.beginPath(); g.roundRect(-20, -160, 250, 210, 18); g.fill(); g.strokeStyle = 'rgba(47,123,255,.8)'; g.lineWidth = 5; g.stroke();
  g.fillStyle = '#2b2f3a'; g.beginPath(); g.arc(105, -90, 26, 0, 7); g.fill(); g.fillStyle = JACKET; g.beginPath(); g.roundRect(72, -62, 66, 90, 14); g.fill(); g.save(); g.translate(138, -55); g.rotate(-2.4); g.fillRect(-8, 0, 16, 60); g.restore(); }
function iconB(g) { g.save(); g.translate(105, -55); g.rotate(-0.12); g.fillStyle = '#ebe3c6'; g.beginPath(); g.roundRect(-115, -70, 230, 140, 10); g.fill(); g.fillStyle = '#0d0f16'; for (const x of [-40, 40]) { g.beginPath(); g.arc(x, -10, 16, 0, 7); g.fill(); }
  g.fillStyle = '#7a6f50'; g.font = '700 22px monospace'; g.textAlign = 'center'; g.fillText('Nº 0135', 0, 50); g.restore(); }
function drawChat(g, gt) { const w = 400, h = 820, b1 = wi('mama', 'Ya') - 0.15, b2 = wi('mama', 'Te', 1) - 0.15; g.fillStyle = '#0e1116'; g.fillRect(0, 0, w, h);
  g.fillStyle = '#e8eaee'; g.font = '700 22px sans-serif'; g.textAlign = 'left'; g.fillText('01:41', 28, 42); g.textAlign = 'right'; g.fillText('▮▮▮  11%', w - 24, 42);
  g.fillStyle = '#181c24'; g.fillRect(0, 62, w, 92); g.fillStyle = '#5a6a8a'; g.beginPath(); g.arc(64, 108, 28, 0, 7); g.fill(); g.fillStyle = '#fff'; g.font = '900 26px sans-serif'; g.textAlign = 'center'; g.fillText('M', 64, 118);
  g.textAlign = 'left'; g.font = '800 30px sans-serif'; g.fillText('Mamá', 108, 104); const typing = (gt > b1 - 1.2 && gt < b1) || (gt > b1 + 0.6 && gt < b2); g.fillStyle = '#7fd18b'; g.font = '600 20px sans-serif'; g.fillText(typing ? 'escribiendo…' : 'en línea', 108, 132);
  const bub = (y, str, at) => { if (gt < at) return; const k = ease.outBack(clamp((gt - at) / 0.3)); g.save(); g.translate(28, y); g.scale(k, k); g.font = '600 27px sans-serif'; const lines = wrap(g, str, 290); const bh = 30 + lines.length * 36;
    g.fillStyle = '#262c38'; g.beginPath(); g.roundRect(0, 0, 330, bh, 22); g.fill(); g.fillStyle = '#f2f3f5'; lines.forEach((l, i) => g.fillText(l, 22, 44 + i * 36)); g.fillStyle = '#8a93a6'; g.font = '500 17px sans-serif'; g.fillText('01:41', 270, bh - 10); g.restore(); };
  bub(200, '¿Ya llegaste?', b1); bub(300, 'Te acabo de ver entrar a la casa', b2);
  if (gt > b1 + 0.6 && gt < b2) { g.fillStyle = '#262c38'; g.beginPath(); g.roundRect(28, 300, 110, 56, 22); g.fill(); for (let i = 0; i < 3; i++) { g.fillStyle = `rgba(240,240,240,${0.4 + 0.6 * (Math.sin(gt * 9 - i) > 0)})`; g.beginPath(); g.arc(60 + i * 24, 328, 7, 0, 7); g.fill(); } }
  if (gt < b1 - 0.3) { g.fillStyle = 'rgba(40,46,58,.95)'; g.beginPath(); g.roundRect(16, 70, w - 32, 86, 20); g.fill(); g.fillStyle = '#fff'; g.font = '800 24px sans-serif'; g.textAlign = 'left'; g.fillText('Mamá', 40, 106); g.font = '500 22px sans-serif'; g.fillText('Nuevo mensaje', 40, 138); } }
function wrap(g, s, maxW) { const out = []; let cur = ''; for (const w of s.split(' ')) { const tr = cur ? cur + ' ' + w : w; if (g.measureText(tr).width > maxW && cur) { out.push(cur); cur = w; } else cur = tr; } if (cur) out.push(cur); return out; }

for (const shot of E.shots) { const def = SC[shot.params?.scene]; if (def) registerShot(shot.id, def); }
