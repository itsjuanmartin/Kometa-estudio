// parte4.js — LA GUARDIA DE NOCHE · Parte 4 · EL FINAL (gana la B: la dejaste afuera).
// Tiempos de voz y subtítulos: _edl.js (edl.py). Todo texto dentro de la zona segura (series/safe.js).
// Ganchos: apertura «GANÓ LA B»; detalle escondido en el s. 4 (el celular de tu hermana encendido en el asfalto, junto al auto);
// el círculo de 12 maniquíes con el hueco 13 ocupado por tu hermana; la etiqueta «RESERVADO 05:00» en su abrigo;
// el Encargado que avanza de maniquí en maniquí con la música; Ramírez se quita la gorra y se pega las dos etiquetas
// (la tuya se arranca de la pantalla); a las 05:00 Ramírez se convierte en maniquí; un año después; el maniquí con uniforme saluda.
import { E, registerShot, ease, clamp, lerp, text, FONTS, rng } from '/engine/core.js';
import * as L from '/series/la-circular/metro.js';
import * as G from '/series/la-guardia-de-noche/mall.js';
import * as B from '/series/la-guardia-de-noche/bodega.js';
import * as Z from '/series/safe.js';
import { EDL } from './_edl.js';
const { W, H } = G;
let T;
const CL = EDL.clips;
const norm = (s) => s.toLowerCase().normalize('NFD').replace(/[^a-z0-9]/g, '');
const wt = (ci, word, nth = 0, end = false) => { const ws = CL[ci].words.filter(w => norm(w.w) === norm(word)); const w = ws[Math.min(nth, ws.length - 1)]; return w ? (end ? w.e : w.s) : CL[ci].t; };
const clipsOf = (shot) => CL.map((c, i) => ({ ...c, i })).filter(c => c.shot === shot);
const cam = G.cam, at = G.at, b2 = B.at2;
const CIRC = [0, 1.7], R = 1.45, N = 13;                       // círculo de la tienda (CAM 07): 13 lugares, el 0 es el hueco
const slot = (i, r = R) => { const a = Math.PI + i * Math.PI * 2 / N; return [CIRC[0] + Math.sin(a) * r, CIRC[1] + Math.cos(a) * r, a + Math.PI]; };
const RIP1 = wt(12, 'arranca', 0), RIP2 = wt(12, 'arranca', 1), PEGA = wt(12, 'pega');
const T_FIVE = wt(14, 'punto'), T_FREEZE = wt(14, 'quieto') - 0.1;

function base(K, o = {}) { T = K; G.use(K); B.use(K); const S = G.world({ exposure: 1.12, ambient: 0.45, sets: o.sets ?? [], ...o }); S.ram.visible = !!o.ram;
  if (o.dock) { S.dock = B.dock(o); S.dock.position.set(...B.AT2.dock); S.stage.add(S.dock); }
  if (o.fill !== 0) { const fl = new T.THREE.PointLight('#ffd9b8', o.fill ?? 0.9, 4.5, 1.4); fl.position.set(0.3, 0.2, 0.2); S.stage.camera.add(fl); }   // luz de relleno (linterna/ambiente) para que se lean las caras
  return S; }

// ---------- reloj de la noche (bajo la etiqueta fija) ----------
function clockAt(gt) { const k = [[0, '04:2' + '9'], [CL[1].t, '04:30'], [CL[5].t, '04:50'], [CL[13].t, '04:59']]; let s = '04:29'; for (const [tt, v] of k) if (gt >= tt) s = v;
  if (gt >= CL[13].t && gt < T_FIVE) { const sec = Math.min(59, Math.floor(lerp(0, 59, clamp((gt - CL[13].t) / (T_FIVE - CL[13].t))))); s = '04:59:' + String(sec).padStart(2, '0'); }
  if (gt >= T_FIVE) s = '05:00:00'; return s; }
// etiqueta fija «RESERVADO 05:00» (desde la Parte 2). En «te arranca tu etiqueta» sale volando de la pantalla.
function resTag(g, gt) { const fly = clamp((gt - RIP1) / 0.55); if (fly >= 1 && gt > RIP1) { clockBig(g, gt); return; }
  g.save(); g.translate(Z.SAFE.cx + ease.in(fly) * 260, 410 - ease.in(fly) * 520); g.rotate(-0.025 - fly * 1.4); if (fly > 0) g.scale(1 + fly * 0.3, 1 + fly * 0.3);
  if (gt > RIP1 - 0.05 && gt < RIP1 + 0.1) g.translate(Math.sin(gt * 140) * 12, 0);
  g.shadowColor = 'rgba(0,0,0,.55)'; g.shadowBlur = 18; g.fillStyle = '#f4efe2'; g.beginPath(); g.moveTo(-200, -34); g.lineTo(170, -34); g.lineTo(206, 0); g.lineTo(170, 34); g.lineTo(-200, 34); g.closePath(); g.fill(); g.shadowBlur = 0;
  g.fillStyle = '#0b0d12'; g.beginPath(); g.arc(178, 0, 8, 0, 7); g.fill(); if (fly <= 0) { g.strokeStyle = '#b3121f'; g.lineWidth = 3; g.beginPath(); g.moveTo(178, 0); g.bezierCurveTo(220, -20, 240, 10, 262, -6); g.stroke(); }
  text(g, 'RESERVADO', -78, 2, { size: 34, font: FONTS.ui, weight: 900, color: '#b3121f', spacing: 2 }); g.fillStyle = '#b3121f'; g.fillRect(30, -22, 3, 44);
  text(g, '05:00', 98, 2, { size: 36, font: 'monospace', weight: 900, color: '#0b0d12' }); g.restore();
  if (fly <= 0) text(g, clockAt(gt), Z.SAFE.cx, 474, { size: 30, font: 'monospace', weight: 900, color: '#ff5a4a', glow: 10, glowColor: '#ff2a2a' }); }
function clockBig(g, gt) { const five = gt >= T_FIVE; const pk = five ? 1 + 0.25 * Math.exp(-(gt - T_FIVE) * 6) : 1; g.save(); g.translate(Z.SAFE.cx, 420); g.scale(pk, pk);
  text(g, clockAt(gt), 0, 0, { size: 46, font: 'monospace', weight: 900, color: five ? '#fff' : '#ff5a4a', glow: 14, glowColor: five ? '#ffffff' : '#ff2a2a' }); g.restore(); }

function common(g, t, info, o = {}) {
  L.look(g, t, { vig: o.vig ?? 0.55, grain: o.grain ?? 0.06 }); Z.partChip(g, '4 · FINAL'); if (!o.noTag) resTag(g, info.globalT);
  for (const c of clipsOf(info.shot.params.scene)) Z.captionClip(g, info.globalT, c, { y: o.capY ?? 1250, box: true });
  Z.watermark(g);
}
function povTorch(S, k = 1) { const f = G.flashlight(); f.position.set(0.12, -0.18, -0.2); f.rotation.set(0.05, -0.02, 0); S.stage.camera.add(f); f.set(k); return f; }
// etiqueta de precio 3D (abrigo, pecho)
function tagMesh(txt1, txt2, sz = 0.1) { const { THREE } = T; const tx = T.canvasTex(200, 280, (c, w, h) => { c.fillStyle = '#f4efe2'; c.beginPath(); c.moveTo(w / 2, 0); c.lineTo(w, 44); c.lineTo(w, h); c.lineTo(0, h); c.lineTo(0, 44); c.closePath(); c.fill();
    c.fillStyle = '#222'; c.beginPath(); c.arc(w / 2, 30, 9, 0, 7); c.fill(); c.fillStyle = '#b3121f'; c.font = '900 34px sans-serif'; c.textAlign = 'center'; c.fillText(txt1, w / 2, 112); c.fillStyle = '#111'; c.font = '900 52px monospace'; c.fillText(txt2, w / 2, 180);
    const r = rng(4); let x = 30; while (x < w - 30) { const ww = 2 + Math.floor(r() * 4); c.fillRect(x, 208, ww, 46); x += ww + 2 + Math.floor(r() * 3); } });
  return new THREE.Mesh(new THREE.PlaneGeometry(sz, sz * 1.4), new THREE.MeshStandardMaterial({ map: tx, side: THREE.DoubleSide, roughness: 0.9, emissive: new THREE.Color('#fff'), emissiveMap: tx, emissiveIntensity: 0.3 })); }
const sisPerson = () => L.person({ top: '#6b2f3e', legs: '#22252e', hair: 'long', hairColor: '#2b1b14', skin: '#d6a688', shoes: '#111' });
// la tienda de la CAM 07 con el círculo: 12 maniquíes y el hueco 13 (lugar 0, de frente a la cámara)
function ring(S, o = {}) { const { THREE } = T; const u = S.store.userData; u.m13.visible = false; u.m14.visible = false;
  u.mqs.forEach((mq, i) => { const [x, z, ry] = slot(i + 1); mq.position.set(x, 0, z); mq.rotation.set(0, ry, 0); mq.arms.forEach(A => { A.sh.rotation.x = -0.1; A.el.rotation.x = -0.2; }); mq.neck.rotation.y = 0; });
  const [x0, z0, r0] = slot(0); const sis = sisPerson(); sis.position.set(...at('store', x0, 0, z0)); sis.rotation.y = r0; S.stage.add(sis);
  const stag = tagMesh('RESERVADO', '05:00', 0.12); stag.position.set(0.12, 0.42, 0.135); stag.rotation.set(0, 0, 0.18); sis.torso.add(stag);
  S.ram.visible = !!o.ram; if (o.ram) { S.ram.position.set(...at('store', 1.5, 0, 4.0)); S.ram.rotation.y = -2.6; }
  const chest = [tagMesh('RESERVADO', '05:00', 0.1), tagMesh('RESERVADO', '05:00', 0.1)]; chest.forEach((m, i) => { m.position.set(-0.09 + i * 0.17, 0.42, 0.13); m.rotation.z = (i ? -0.2 : 0.15); m.visible = false; S.ram.torso.add(m); });
  const light = new THREE.SpotLight('#ffe9c4', o.spot ?? 9, 7, 0.6, 0.5, 1.3); light.position.set(...at('store', CIRC[0], 3.0, CIRC[1] + 0.4)); light.target.position.set(...at('store', CIRC[0], 0, CIRC[1])); S.stage.add(light, light.target);
  return { sis, stag, chest, light, x0, z0, r0 }; }
const st = (x, y, z) => at('store', x, y, z);
const capOff = (p, off) => p.head.children.slice(-3).forEach(c => c.visible = !off);   // gorra, visera y placa de la gorra
const faceOf = (p) => { const v = new T.THREE.Vector3(); p.head.getWorldPosition(v); return v; };

// apertura: resultado de la votación de la parte anterior («GANÓ LA B»)
const WIN = { letter: 'B', A: 'ABRES LA CORTINA', B: 'LA DEJAS AFUERA' }, WIN_END = 1.9;
function winnerIntro(g, t) { if (t > WIN_END) return; const out = ease.in(clamp((t - (WIN_END - 0.35)) / 0.35)); const cx = Z.SAFE.cx;
  g.save(); g.fillStyle = `rgba(4,5,9,${0.72 * (1 - out)})`; g.fillRect(0, 0, W, H); g.translate(0, -out * 900); g.globalAlpha = 1 - out * 0.6;
  text(g, 'LA VOTACIÓN', cx, 590, { size: 34, font: FONTS.ui, weight: 900, color: 'rgba(255,255,255,.7)', spacing: 8, alpha: clamp(t / 0.2) });
  const card = (y, Lt, txt, col, win, t0) => { const k = ease.outBack(clamp((t - t0) / 0.3)); if (k <= 0) return; const dim = win ? 0 : clamp((t - 0.55) / 0.25); const pop = win && t > 0.6 ? 1 + 0.08 * Math.exp(-(t - 0.6) * 7) : 1;
    g.save(); g.translate(cx, y); g.scale(k * pop, k * pop); g.globalAlpha *= 1 - dim * 0.65; g.fillStyle = 'rgba(14,16,24,.95)'; g.beginPath(); g.roundRect(-330, -58, 660, 116, 22); g.fill();
    g.strokeStyle = win && t > 0.6 ? col : 'rgba(255,255,255,.35)'; g.lineWidth = win && t > 0.6 ? 7 : 4; if (win && t > 0.6) { g.shadowColor = col; g.shadowBlur = 30; } g.stroke(); g.shadowBlur = 0;
    g.fillStyle = col; g.beginPath(); g.roundRect(-312, -40, 80, 80, 16); g.fill(); text(g, Lt, -272, 3, { size: 54, font: FONTS.ui, weight: 900, color: '#fff' });
    text(g, txt, 50, 3, { size: 36, font: FONTS.ui, weight: 900, color: '#fff' });
    if (!win && dim > 0) { g.strokeStyle = 'rgba(255,255,255,.55)'; g.lineWidth = 5; g.beginPath(); g.moveTo(-200, 0); g.lineTo(-200 + 500 * dim, 0); g.stroke(); } g.restore(); };
  card(700, 'A', WIN.A, '#2f7bff', WIN.letter === 'A', 0.05); card(840, 'B', WIN.B, '#ff2e3e', WIN.letter === 'B', 0.15);
  if (t > 0.75) { const k = ease.outBack(clamp((t - 0.75) / 0.25)); g.save(); g.translate(cx, 1040); g.rotate(-0.08); g.scale(2.2 - 1.2 * k, 2.2 - 1.2 * k); g.globalAlpha *= clamp((t - 0.75) / 0.12);
    g.strokeStyle = '#ff2e3e'; g.lineWidth = 10; g.beginPath(); g.roundRect(-250, -62, 500, 124, 14); g.stroke(); text(g, `GANÓ LA ${WIN.letter}`, 0, 4, { size: 84, font: FONTS.ui, weight: 900, color: '#ff2e3e', spacing: 4 }); g.restore(); }
  g.restore(); }

const SC = {
  // 0:00 · CAM 02: el auto de tu hermana con las luces encendidas… y vacío. s. 4: su celular encendido en el asfalto.
  vacio: { kind: '3d', init: (K) => { const S = base(K, { dock: true, fill: 0, exposure: 2.1, ambient: 0.8, sodium: 140, moon: 5, carLights: true }); const { THREE } = T; const d = S.dock.userData; d.sis.visible = false;
      const ph = new THREE.Mesh(new THREE.PlaneGeometry(0.09, 0.17), new THREE.MeshBasicMaterial({ color: '#cfe0ff', toneMapped: false })); ph.rotation.x = -Math.PI / 2; ph.rotation.z = 0.7; ph.position.set(...b2('dock', 2.9, 0.02, 6.2)); S.stage.add(ph);
      const pl = new THREE.PointLight('#bcd2ff', 1.2, 1.6, 1.6); pl.position.set(...b2('dock', 2.9, 0.15, 6.2)); S.stage.add(pl); S.ph = ph; S.phl = pl; return S; },
    draw(S, t, info) { const gt = info.globalT; const on = Math.sin(gt * 2.2) > -0.3; S.ph.material.color.set(on ? '#cfe0ff' : '#1a1e26'); S.phl.intensity = on ? 1.2 : 0;
      const k = ease.inOut(clamp(t / 7)); cam(S, lerp(58, 40, k), b2('dock', 0.9, 4.6, 0.45), b2('dock', lerp(2.2, 3.4, k), 0.7, lerp(5.6, 7.0, k))); },
    overlay(g, t, info, S) { const gt = info.globalT; G.cctv(g, t, 'CAM 02 · ESTAC.', '04:1' + Math.min(9, Math.floor(t)) + ':' + String(Math.floor(t * 3) % 60).padStart(2, '0'), { date: false }); L.look(g, t, { vig: 0.5, grain: 0.09 }); Z.partChip(g, '4 · FINAL'); resTag(g, gt);
      for (const c of clipsOf('vacio')) Z.captionClip(g, gt, c, { y: 1240, box: true });
      const tv = wt(0, 'vacío') - 0.1; if (gt > tv) { const [x, y] = L.toScreen(S.stage.camera, ...b2('dock', 4.6, 0.8, 7.5)); L.redCircle(g, gt - tv, x, y, 170); }
      Z.watermark(g); winnerIntro(g, gt); if (t < 0.3) { g.fillStyle = `rgba(0,0,0,${1 - t / 0.3})`; g.fillRect(0, 0, W, H); } } },

  // 0:07 · 4:30 — la encuentras en el segundo piso, dentro del círculo de maniquíes (en el hueco 13)
  circulo: { kind: '3d', init: (K) => { const S = base(K, { sets: ['store'], light: 0.9 }); S.c = ring(S); S.torch = povTorch(S, 0.7); return S; },
    draw(S, t) { const k = ease.inOut(clamp(t / 6)); cam(S, lerp(64, 40, k), st(lerp(-1.6, 0.15, k), lerp(3.0, 2.55, k), lerp(5.6, 3.9, k)), st(0, lerp(0.9, 1.3, k), CIRC[1] - 1.3)); L.handheld(S.stage.camera, t, 0.5); },
    overlay(g, t, info, S) { const gt = info.globalT; common(g, t, info); const tc = wt(1, 'círculo') - 0.1; if (gt > tc) { const p = faceOf(S.c.sis); const [x, y] = L.toScreen(S.stage.camera, p.x, p.y - 0.25, p.z); L.redCircle(g, gt - tc, x, y, 170); } } },

  // 0:13 · en el abrigo, una etiqueta como la tuya: «RESERVADO · LAS CINCO»
  etiqueta: { kind: '3d', init: (K) => { const S = base(K, { sets: ['store'], light: 0.9 }); S.c = ring(S); S.torch = povTorch(S, 0.8); return S; },
    draw(S, t) { const p = new T.THREE.Vector3(); S.c.stag.getWorldPosition(p); const k = ease.inOut(clamp(t / 3.5)); S.c.stag.rotation.z = 0.18 + Math.sin(t * 1.5) * 0.05; cam(S, lerp(34, 20, k), [p.x - 0.1, p.y + 0.05, p.z + lerp(0.9, 0.45, k)], [p.x, p.y, p.z]); L.handheld(S.stage.camera, t, 0.3); },
    overlay(g, t, info, S) { const gt = info.globalT; common(g, t, info); const tr = wt(2, 'Reservado') - 0.1; if (gt > tr) { const p = new T.THREE.Vector3(); S.c.stag.getWorldPosition(p); const [x, y] = L.toScreen(S.stage.camera, p.x, p.y, p.z); L.redCircle(g, gt - tr, x, y, 230); } } },

  // 0:19 · Ramírez se acerca y te dice en voz baja: «Las etiquetas se pueden cambiar de lugar…»
  acerca: { kind: '3d', init: (K) => { const S = base(K, { sets: ['store'], light: 0.9 }); S.c = ring(S, { ram: true }); S.torch = povTorch(S, 0.5); return S; },
    draw(S, t, info) { const gt = info.globalT; const k = ease.inOut(clamp(t / 2.2)); S.ram.position.set(...st(lerp(1.9, 0.6, k), 0, lerp(3.6, 4.2, k))); S.ram.rotation.y = lerp(-1.6, -0.6, k); S.ram.position.y = Math.abs(Math.sin(t * 7)) * 0.03 * (1 - k);
      const talk = gt > CL[4].t; S.ram.neck.rotation.y = talk ? -0.15 : 0; const f = faceOf(S.ram); const z = ease.inOut(clamp((gt - CL[4].t + 0.3) / 1.2));
      cam(S, lerp(52, 42, z), st(lerp(-0.2, -0.1, z), 1.62, lerp(5.6, 5.6, z)), [lerp(st(0, 0, 0)[0] + 0.3, f.x, 0.4 + 0.6 * z), lerp(1.4, f.y - 0.05, z), lerp(CIRC[1] + 1.2, f.z, 0.3 + 0.7 * z)]); L.handheld(S.stage.camera, t, 0.35); },
    overlay(g, t, info) { const gt = info.globalT; common(g, t, info); const ts = wt(4, 'cambiar') - 0.1; if (gt > ts) Z.counter(g, gt - ts, 'ETIQUETAS', '⇄', { y: 1440 }); } },

  // 0:28 · 4:50 — vuelve a sonar la música ambiental. Regla dos: no te muevas.
  musica: { kind: '3d', init: (K) => { const S = base(K, { sets: ['store'], light: 0.8 }); S.c = ring(S, { ram: true }); S.ram.position.set(...st(0.75, 0, 4.7)); S.ram.rotation.y = -1.7; S.torch = povTorch(S, 0.5); return S; },
    draw(S, t, info) { const gt = info.globalT; const beat = Math.max(0, Math.sin(gt * Math.PI * 2 * 1.1)) ** 6; S.c.light.intensity = 7 + beat * 5; const k = ease.inOut(clamp(t / 6));
      cam(S, lerp(60, 52, k), st(-0.2, 1.62, 5.6), st(0, 1.1, CIRC[1] - 0.2)); L.handheld(S.stage.camera, t, 0.15); },
    overlay(g, t, info) { const gt = info.globalT; common(g, t, info, { capY: 1000 }); const tm = wt(5, 'música') - 0.2; if (gt > tm) { g.save(); g.translate(Z.SAFE.cx, 1330); g.scale(0.84, 0.84); g.translate(-Z.SAFE.cx, -1330); G.nowPlaying(g, gt - tm, { y: 1330, elapsed: gt - tm + 30 }); g.restore(); }
      const tr = wt(6, 'Regla') - 0.1; if (gt > tr) Z.ruleSticker(g, gt - tr, 'REGLA 2 · NO TE MUEVAS', { y: 560 }); } },

  // 0:36 · él no se queda quieto: va de maniquí en maniquí, acercándose (salta de lugar con cada golpe)
  avanza: { kind: '3d', init: (K) => { const S = base(K, { sets: ['store'], light: 0.8 }); S.c = ring(S, { ram: true }); S.ram.position.set(...st(0.75, 0, 4.7)); S.ram.rotation.y = -1.7; S.enc.visible = true; S.enc.faceLight.intensity = 2.2; S.torch = povTorch(S, 0.5); return S; },
    draw(S, t, info) { const gt = info.globalT; const c = CL[7]; const hops = [c.t + 0.1, wt(7, 'maniquí', 0), wt(7, 'maniquí', 1), wt(7, 'acercándose'), c.t + c.d + 0.2]; let n = 0; for (const h of hops) if (gt >= h) n++;
      const sl = [2, 2, 1, 1, 0, 0][Math.min(n, 5)]; const [x, z] = slot(sl, R + 0.6); S.enc.position.set(...st(x, 0, z)); S.enc.rotation.y = Math.atan2(CIRC[0] - x, CIRC[1] - z); S.enc.tag.rotation.z = Math.sin(t * 2) * 0.12;
      const k = ease.inOut(clamp(t / 6)); cam(S, 64, st(-0.3, 2.9, 5.4), st(0.2, 1.2, CIRC[1] - 1.0)); L.handheld(S.stage.camera, t, 0.2); S.hop = hops.filter(h => gt >= h).pop() ?? -9; },
    overlay(g, t, info, S) { const gt = info.globalT; common(g, t, info, { capY: 1000 }); if (gt - S.hop < 0.12) L.glitch(g, gt, 0.9, 7); Z.ruleSticker(g, 2, 'REGLA 2 · NO TE MUEVAS', { y: 560 }); } },

  // 0:42 · miras a tu hermana / su etiqueta / a Ramírez (tres cortes secos)
  miras: { kind: '3d', init: (K) => { const S = base(K, { sets: ['store'], light: 0.9 }); S.c = ring(S, { ram: true }); S.ram.position.set(...st(0.75, 0, 4.7)); S.ram.rotation.y = -1.7; S.enc.visible = true; const [x, z] = slot(12, R + 0.75); S.enc.position.set(...st(x, 0, z)); S.enc.rotation.y = Math.atan2(-x, CIRC[1] - z); return S; },
    draw(S, t, info) { const gt = info.globalT; const a = wt(8, 'Miras', 1), b = wt(8, 'Miras', 2); const p = new T.THREE.Vector3();
      if (gt < a) { const f = faceOf(S.c.sis); cam(S, 36, [f.x + 0.05, f.y + 0.02, f.z + 1.3 - t * 0.05], [f.x, f.y - 0.12, f.z]); }
      else if (gt < b) { S.c.stag.getWorldPosition(p); cam(S, 18, [p.x - 0.05, p.y + 0.03, p.z + 0.5], [p.x, p.y, p.z]); }
      else { const f = faceOf(S.ram); S.ram.neck.rotation.y = -0.4; cam(S, 36, [f.x - 0.7, f.y + 0.02, f.z + 1.0], [f.x, f.y - 0.12, f.z]); } L.handheld(S.stage.camera, t, 0.3); },
    overlay(g, t, info) { const gt = info.globalT; common(g, t, info); for (const w of [wt(8, 'Miras', 1), wt(8, 'Miras', 2)]) if (gt > w - 0.04 && gt < w + 0.08) L.glitch(g, gt, 0.8, 3); } },

  // 0:47 · Ramírez se quita la gorra: «Denme las suyas. Llevo treinta años esquivando la mía… y ya me cansé.»
  gorra: { kind: '3d', init: (K) => { const S = base(K, { sets: ['store'], light: 0.9 }); S.c = ring(S, { ram: true }); S.ram.position.set(...st(0.6, 0, 4.85)); S.ram.rotation.y = -0.5; S.enc.visible = true; const [x, z] = slot(12, R + 0.75); S.enc.position.set(...st(x, 0, z)); S.enc.rotation.y = Math.atan2(-x, CIRC[1] - z); return S; },
    draw(S, t, info) { const gt = info.globalT; const tg = wt(9, 'quita'); const up = ease.inOut(clamp((gt - tg + 0.2) / 0.5)), down = ease.inOut(clamp((gt - tg - 0.5) / 0.5)); const off = gt > tg + 0.35;
      capOff(S.ram, off); const A = S.ram.arms[0]; A.sh.rotation.x = -2.6 * up * (1 - down * 0.65); A.el.rotation.x = -1.2 * up;
      const tend = gt > CL[10].t; const B2 = S.ram.arms[1]; B2.sh.rotation.x = tend ? -1.3 : 0; B2.el.rotation.x = tend ? -0.2 : -0.1; S.ram.neck.rotation.x = gt > CL[11].t ? 0.18 : 0;
      const f = faceOf(S.ram); const k = ease.inOut(clamp(t / 7)); cam(S, lerp(44, 34, k), [f.x + lerp(0.2, 0.1, k), f.y - 0.02, f.z + lerp(1.6, 1.15, k)], [f.x, f.y - lerp(0.3, 0.12, k), f.z]); L.handheld(S.stage.camera, t, 0.3); },
    overlay(g, t, info) { const gt = info.globalT; common(g, t, info, { capY: 1300 }); const tl = wt(11, '30') - 0.1; if (gt > tl) Z.counter(g, gt - tl, 'ESQUIVÁNDOLA', '30 AÑOS', { y: 1460 }); } },

  // 0:56 · te arranca tu etiqueta (sale volando de la pantalla), le arranca la suya a tu hermana y se las pega en el pecho
  pecho: { kind: '3d', init: (K) => { const S = base(K, { sets: ['store'], light: 1.0 }); S.c = ring(S, { ram: true }); S.ram.position.set(...st(0.6, 0, 4.85)); S.ram.rotation.y = -0.5; capOff(S.ram, true); return S; },
    draw(S, t, info) { const gt = info.globalT; S.c.stag.visible = gt < RIP2 + 0.1; S.c.chest[0].visible = gt > PEGA; S.c.chest[1].visible = gt > PEGA + 0.25;
      const A = S.ram.arms[1]; const r = Math.max(Math.exp(-Math.max(0, gt - RIP1) * 5) * (gt > RIP1 ? 1 : 0), Math.exp(-Math.max(0, gt - RIP2) * 5) * (gt > RIP2 ? 1 : 0)); A.sh.rotation.x = -1.3 * r - (gt > PEGA ? 1.0 * Math.exp(-(gt - PEGA) * 3) : 0); A.el.rotation.x = -0.4 * r;
      const p = new T.THREE.Vector3(); S.ram.torso.getWorldPosition(p); p.y += 0.42; const f = faceOf(S.ram); const toChest = ease.inOut(clamp((gt - PEGA + 0.5) / 0.6));
      const ls = gt < RIP2 ? f : (() => { const s = faceOf(S.c.sis); return s; })(); const look = gt < PEGA - 0.5 ? ls : p;
      cam(S, lerp(40, 22, toChest), [lerp(look.x + 0.3, p.x + 0.15, toChest), lerp(look.y, p.y + 0.05, toChest), lerp(look.z + 1.6, p.z + 0.6, toChest)], [look.x, look.y - 0.1 * (1 - toChest), look.z]); L.handheld(S.stage.camera, t, 0.4 + (gt - RIP1 < 0.3 && gt > RIP1 ? 2 : 0)); },
    overlay(g, t, info, S) { const gt = info.globalT; common(g, t, info, { capY: 1300 }); for (const w of [RIP1, RIP2]) if (gt > w - 0.03 && gt < w + 0.12) L.glitch(g, gt, 1.0, 5);
      if (gt > PEGA + 0.3) { const p = new T.THREE.Vector3(); S.ram.torso.getWorldPosition(p); const [x, y] = L.toScreen(S.stage.camera, p.x + 0.04, p.y + 0.42, p.z + 0.13); L.redCircle(g, gt - PEGA - 0.3, x, y, 220); } } },

  // 1:02 · un minuto para las cinco: el Encargado le acomoda los brazos y le gira la cabeza hacia la vitrina
  acomoda: { kind: '3d', init: (K) => { const S = base(K, { sets: ['store'], light: 0.9 }); S.c = ring(S, { ram: true }); S.c.sis.visible = false; const { x0, z0, r0 } = S.c; S.ram.position.set(...st(x0, 0, z0)); S.ram.rotation.y = r0; capOff(S.ram, true);
      S.c.chest.forEach(m => m.visible = true); S.enc.visible = true; S.enc.position.set(...st(x0, 0, z0 + 0.75)); S.enc.rotation.y = Math.PI; S.enc.faceLight.intensity = 1.2;
      const sis = sisPerson(); sis.position.set(...st(-1.1, 0, 4.6)); sis.rotation.y = 2.6; S.stage.add(sis); return S; },
    draw(S, t, info) { const gt = info.globalT; const ta = wt(13, 'brazos'), th = wt(13, 'cabeza'); const ka = ease.inOut(clamp((gt - ta + 0.4) / 0.7)), kh = ease.inOut(clamp((gt - th + 0.2) / 1.2));
      S.ram.arms[0].sh.rotation.x = lerp(0, -0.5, ka); S.ram.arms[0].el.rotation.x = lerp(-0.1, -1.3, ka); S.ram.arms[1].sh.rotation.x = lerp(0, 0.25, ka); S.ram.arms[1].el.rotation.x = lerp(-0.1, -0.3, ka); S.ram.neck.rotation.y = lerp(0, 1.0, kh);
      S.enc.arms.forEach(A => { A.sh.rotation.x = -1.1 + Math.sin(t * 3) * 0.08 * (1 - kh); A.el.rotation.x = -0.5; }); S.enc.tag.rotation.z = Math.sin(t * 1.4) * 0.1;
      const k = ease.inOut(clamp(t / 8)); const f = faceOf(S.ram); cam(S, lerp(46, 32, k), [f.x + lerp(2.4, 1.7, k), lerp(2.7, 2.35, k), f.z + lerp(2.6, 1.9, k)], [f.x, lerp(1.3, f.y - 0.15, k), f.z + 0.35]); L.handheld(S.stage.camera, t, 0.25); },
    overlay(g, t, info) { common(g, t, info, { capY: 1300 }); } },

  // 1:10 · a las cinco en punto, Ramírez se queda quieto: se vuelve el maniquí con uniforme
  cinco: { kind: '3d', init: (K) => { const S = base(K, { sets: ['store'], light: 0.9 }); S.c = ring(S, { ram: true }); S.c.sis.visible = false; const { x0, z0, r0 } = S.c; S.ram.position.set(...st(x0, 0, z0)); S.ram.rotation.y = r0; capOff(S.ram, true);
      S.ram.arms[0].sh.rotation.x = -0.5; S.ram.arms[0].el.rotation.x = -1.3; S.ram.arms[1].sh.rotation.x = 0.25; S.ram.neck.rotation.y = 1.0; S.c.chest.forEach(m => m.visible = true);
      const u = S.store.userData; const m = u.m14; m.position.set(x0, 0, z0); m.rotation.y = r0; m.arms[0].sh.rotation.x = -0.5; m.arms[0].el.rotation.x = -1.3; m.neck.rotation.y = 1.0; m.head.children.slice(-3).forEach(c => c.visible = false);
      [tagMesh('RESERVADO', '05:00', 0.1), tagMesh('RESERVADO', '05:00', 0.1)].forEach((tg, i) => { tg.position.set(-0.07 + i * 0.14, 0.5, 0.135); tg.rotation.z = i ? -0.2 : 0.15; m.torso.add(tg); });
      S.enc.visible = true; S.enc.position.set(...st(x0 + 1.2, 0, z0 + 1.2)); S.enc.rotation.y = -2.4; return S; },
    draw(S, t, info) { const gt = info.globalT; const fz = gt > T_FREEZE; S.ram.visible = !fz; S.store.userData.m14.visible = fz; S.c.light.intensity = fz ? 12 : 8 + Math.sin(gt * 30) * (gt > T_FIVE - 0.5 ? 4 : 0);
      S.enc.position.x = st(S.c.x0 + lerp(1.2, 2.6, ease.inOut(clamp((gt - T_FREEZE) / 2))), 0, 0)[0];
      const k = ease.inOut(clamp(t / 6)); cam(S, lerp(46, 30, k), st(S.c.x0 + 0.3, lerp(2.3, 1.85, k), S.c.z0 + lerp(2.4, 1.4, k)), st(S.c.x0, lerp(1.2, 1.5, k), S.c.z0)); L.handheld(S.stage.camera, t, fz ? 0.05 : 0.3); },
    overlay(g, t, info) { const gt = info.globalT; common(g, t, info, { capY: 1300 }); if (gt > T_FREEZE - 0.03 && gt < T_FREEZE + 0.25) { L.glitch(g, gt, 1.3, 9); g.fillStyle = `rgba(255,255,255,${0.7 * (1 - (gt - T_FREEZE) / 0.25)})`; g.fillRect(0, 0, W, H); }
      if (gt > T_FREEZE + 0.6) { const k = ease.outBack(clamp((gt - T_FREEZE - 0.6) / 0.35)); g.save(); g.translate(Z.SAFE.cx, 1450); g.rotate(-0.06); g.scale(k, k); g.strokeStyle = '#ff2e3e'; g.lineWidth = 8; g.beginPath(); g.roundRect(-230, -50, 460, 100, 12); g.stroke();
        text(g, 'MANIQUÍ Nº 13', 0, 3, { size: 52, font: FONTS.ui, weight: 900, color: '#ff2e3e', spacing: 3 }); g.restore(); } } },

  // 1:15 · suben las cortinas, entra el personal de limpieza, salen sin mirar atrás (amanece)
  amanece: { kind: '3d', init: (K) => { const S = base(K, { sets: ['mall'], exposure: 1.35, ambient: 0.9, shut: 0, deckLight: 3.4, entShut: 0 }); S.mall.userData.lamps.forEach(l => { l.pl.intensity = 6; l.b.material.emissiveIntensity = 1.4; });
      const me = G.ramirez({ hairColor: '#2a201a' }); me.head.children.slice(-4)[0].visible = false; const sis = sisPerson(); S.stage.add(me, sis); S.me = me; S.sis = sis;
      const mop = L.person({ top: '#2f6f6a', legs: '#2a2f38', hair: 'short', hairColor: '#111' }); mop.position.set(-2.6, 0, -16); mop.rotation.y = 0.6; S.stage.add(mop); return S; },
    draw(S, t, info) { S.dust.update(t); const z = -2 - t * 1.25; for (const [p, x, ph] of [[S.me, 0.35, 0], [S.sis, -0.35, 1.3]]) { p.position.set(x, Math.abs(Math.sin(t * 6 + ph)) * 0.035, z); p.rotation.y = Math.PI; p.arms.forEach((A, i) => A.sh.rotation.x = Math.sin(t * 6 + ph + i * Math.PI) * 0.35); }
      cam(S, 50, [0.15, 1.75, z + 3.6], [0, 1.4, z - 6]); L.handheld(S.stage.camera, t, 0.3); },
    overlay(g, t, info) { const gt = info.globalT; const lg = g.createLinearGradient(0, 0, 0, H); lg.addColorStop(0, 'rgba(255,190,120,.22)'); lg.addColorStop(0.5, 'rgba(255,220,170,.08)'); lg.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = lg; g.fillRect(0, 0, W, H);
      common(g, t, info, { capY: 1300, vig: 0.4 }); } },

  // 1:22 · UN AÑO DESPUÉS: el guardia veterano eres tú; esta noche empieza un muchacho nuevo
  anio: { kind: '3d', init: (K) => { const S = base(K, { sets: ['room'], exposure: 1.45, fill: 1.4 }); S.ram.visible = false; S.you.visible = true; S.you.position.set(...at('room', 0, 0, -0.62)); S.you.rotation.y = Math.PI;
      const me = G.ramirez({ hairColor: '#4a3c32' }); me.head.children.slice(-4)[0].visible = false; me.position.set(...at('room', 0.55, 0, 0.05)); me.rotation.y = -2.4; S.stage.add(me); S.me = me; return S; },
    draw(S, t) { const k = ease.inOut(clamp(t / 6)); cam(S, lerp(54, 46, k), at('room', lerp(-1.3, -1.0, k), 1.7, lerp(1.7, 1.3, k)), at('room', 0.3, 1.2, -0.25)); L.handheld(S.stage.camera, t, 0.3); },
    overlay(g, t, info) { const gt = info.globalT; common(g, t, info, { capY: 1300, noTag: true }); const k = clamp(t / 0.3) * (1 - clamp((t - 2.0) / 0.4));
      if (k > 0) { g.save(); g.fillStyle = `rgba(0,0,0,${0.8 * k})`; g.fillRect(0, 0, W, H); g.globalAlpha = k; text(g, 'UN AÑO', Z.SAFE.cx, 880, { size: 120, font: FONTS.ui, weight: 900, color: '#fff', spacing: 6 }); text(g, 'DESPUÉS', Z.SAFE.cx, 1010, { size: 120, font: FONTS.ui, weight: 900, color: '#ff3b47', spacing: 6 }); g.restore(); }
      const tn = wt(16, 'muchacho') - 0.1; if (gt > tn) G.nameCard(g, gt - tn, 'MUCHACHO NUEVO', 'Primera noche · 15/12', { y: 1390 }); } },

  // 1:28 · le pasas un café y sonríes: «Tú cumple las reglas… como yo.»
  cafe: { kind: '3d', init: (K) => { const S = base(K, { sets: ['room'], exposure: 1.45, fill: 1.4 }); S.ram.visible = false; S.you.visible = true; S.you.position.set(...at('room', 0, 0, -0.62)); S.you.rotation.y = Math.PI;
      const me = G.ramirez({ hairColor: '#4a3c32' }); me.head.children.slice(-4)[0].visible = false; me.position.set(...at('room', 0.62, 0, -0.2)); me.rotation.y = -2.2; S.stage.add(me); S.me = me;
      const c = G.cup(); c.position.set(0, -0.36, 0.04); me.arms[1].el.add(c); S.room.userData.cup && (S.room.userData.cup.visible = false); return S; },
    draw(S, t) { const k = ease.inOut(clamp(t / 1.2)); S.me.arms[1].sh.rotation.x = -1.2 * k; S.me.arms[1].el.rotation.x = -0.4 * k; const f = faceOf(S.me); const z = ease.inOut(clamp((t - 2) / 3));
      cam(S, lerp(44, 26, z), [lerp(at('room', -0.6, 0, 0)[0], f.x - 0.5, z), lerp(1.5, f.y, z), lerp(0.9, f.z + 0.75, z)], [lerp(at('room', 0.3, 0, 0)[0], f.x, z), lerp(1.1, f.y - 0.05, z), lerp(-0.45, f.z, z)]); L.handheld(S.stage.camera, t, 0.3); },
    overlay(g, t, info) { const gt = info.globalT; common(g, t, info, { capY: 1300, noTag: true }); const ty = wt(17, 'yo') - 0.05; if (gt > ty && gt < ty + 0.2) L.glitch(g, gt, 1.0, 13); } },

  // 1:35 · en la vitrina de la entrada, un maniquí con uniforme de guardia (placa RAMÍREZ)… te saluda
  saluda: { kind: '3d', init: (K) => { const S = base(K, { sets: ['store'], light: 1.6 }); const u = S.store.userData; const m = u.m14; m.visible = true; m.position.set(0, 0.12, 0.9); m.rotation.y = 0; m.head.children.slice(-3).forEach(c => c.visible = false);
      const { THREE } = T; const plate = new THREE.Mesh(new THREE.PlaneGeometry(0.1, 0.034), new THREE.MeshStandardMaterial({ map: T.canvasTex(300, 100, (c, w, h) => { c.fillStyle = '#e8e4d8'; c.fillRect(0, 0, w, h); c.fillStyle = '#111'; c.font = '900 52px sans-serif'; c.textAlign = 'center'; c.fillText('RAMÍREZ', w / 2, 68); }), roughness: 0.5, emissive: new THREE.Color('#fff'), emissiveIntensity: 0.15 }));
      plate.position.set(-0.08, 0.56, 0.141); m.torso.add(plate); [tagMesh('RESERVADO', '05:00', 0.09), tagMesh('RESERVADO', '05:00', 0.09)].forEach((tg, i) => { tg.position.set(0.04 + i * 0.1, 0.46, 0.14); tg.rotation.z = i ? -0.2 : 0.15; m.torso.add(tg); });
      const sp = new THREE.SpotLight('#fff0d0', 16, 5, 0.35, 0.4, 1.3); sp.position.set(...at('store', 0, 3.0, 1.4)); sp.target.position.set(...at('store', 0, 0, 0.9)); S.stage.add(sp, sp.target); S.m = m; S.plate = plate; return S; },
    draw(S, t, info) { const gt = info.globalT; const ts = wt(18, 'saluda') - 0.35; const w = ease.out(clamp((gt - ts) / 0.4)); const A = S.m.arms[1]; A.sh.rotation.x = -2.7 * w; A.sh.rotation.z = 0.12 + (w > 0.9 ? Math.sin((gt - ts) * 9) * 0.35 : 0); A.el.rotation.x = -0.2 * w;
      const k = ease.inOut(clamp(t / 6)); cam(S, lerp(48, 24, k), st(lerp(-0.6, -0.15, k), lerp(1.5, 1.55, k), lerp(5.5, 3.0, k)), st(0, lerp(1.2, 1.5, k), 0.9)); L.handheld(S.stage.camera, t, 0.25); },
    overlay(g, t, info, S) { const gt = info.globalT; common(g, t, info, { capY: 1300, noTag: true }); const tp = wt(18, 'guardia') - 0.1; if (gt > tp) { const p = new T.THREE.Vector3(); S.plate.getWorldPosition(p); const [x, y] = L.toScreen(S.stage.camera, p.x, p.y, p.z); L.redCircle(g, gt - tp, x, y, 120); } } },

  // 1:41 · animación final: la etiqueta cae con «FIN», «¿QUÉ HABRÍAS HECHO TÚ?» y la próxima historia (LA CIRCULAR)
  fin: { kind: '2d',
    draw(g, t, info) { g.fillStyle = '#07080c'; g.fillRect(0, 0, W, H); const cx = Z.SAFE.cx;
      const v = g.createRadialGradient(cx, 760, 50, cx, 760, 900); v.addColorStop(0, 'rgba(90,16,24,.55)'); v.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = v; g.fillRect(0, 0, W, H);
      for (let i = 0; i < 60; i++) { const x = (i * 97.3 + t * 18 * (1 + i % 3)) % W, y = (i * 211.7 - t * 30 * (1 + i % 2)) % H; g.fillStyle = `rgba(255,230,200,${0.05 + (i % 5) * 0.02})`; g.fillRect(x, (y + H) % H, 3, 3); }
      // la etiqueta cae y se balancea: «LA GUARDIA DE NOCHE · FIN»
      const drop = ease.outBack(clamp(t / 0.7)); const sw = Math.sin(t * 3.1) * 0.3 * Math.exp(-t * 0.55);
      g.save(); g.translate(cx, 330); g.rotate(sw); g.strokeStyle = '#c3121f'; g.lineWidth = 4; g.beginPath(); g.moveTo(0, -40); g.lineTo(0, 60 * drop); g.stroke(); g.translate(0, lerp(-700, 60, drop));
      g.shadowColor = 'rgba(0,0,0,.7)'; g.shadowBlur = 40; g.fillStyle = '#f4efe2'; g.beginPath(); g.moveTo(0, 0); g.lineTo(170, 90); g.lineTo(170, 470); g.lineTo(-170, 470); g.lineTo(-170, 90); g.closePath(); g.fill(); g.shadowBlur = 0;
      g.fillStyle = '#07080c'; g.beginPath(); g.arc(0, 62, 18, 0, 7); g.fill();
      text(g, 'LA GUARDIA', 0, 150, { size: 40, font: FONTS.ui, weight: 900, color: '#16130e', spacing: 2 }); text(g, 'DE NOCHE', 0, 196, { size: 40, font: FONTS.ui, weight: 900, color: '#c3121f', spacing: 2 }); g.fillStyle = '#16130e'; g.fillRect(-130, 226, 260, 3);
      const pk = t > 0.75 ? 1 + 0.12 * Math.exp(-(t - 0.75) * 6) : 1; g.save(); g.translate(0, 320); g.scale(pk, pk); text(g, 'FIN', 0, 0, { size: 140, font: FONTS.ui, weight: 900, color: '#16130e', spacing: 6 }); g.restore();
      const rr = rng(21); let x = -120; while (x < 120) { const ww = 3 + Math.floor(rr() * 6); g.fillStyle = '#16130e'; g.fillRect(x, 400, ww, 46); x += ww + 3 + Math.floor(rr() * 4); }
      g.restore();
      // ¿QUÉ HABRÍAS HECHO TÚ? (palabra clave en caja blanca)
      if (t > 1.3) { const k = ease.outBack(clamp((t - 1.3) / 0.35)); g.save(); g.translate(cx, 1000); g.scale(k, k); text(g, '¿QUÉ HABRÍAS', 0, -50, { size: 62, font: FONTS.ui, weight: 900, color: '#fff' }); g.font = `900 70px "${FONTS.ui}"`; const vw = g.measureText('HECHO TÚ?').width;
        g.fillStyle = '#fff'; g.beginPath(); g.roundRect(-vw / 2 - 22, -6, vw + 44, 96, 16); g.fill(); text(g, 'HECHO TÚ?', 0, 42, { size: 70, font: FONTS.ui, weight: 900, color: '#07080c' }); g.restore(); }
      if (t > 1.9) text(g, 'Cuéntamelo en los comentarios 👇', cx, 1150, { size: 34, font: FONTS.ui, weight: 800, color: 'rgba(255,255,255,.8)', alpha: clamp((t - 1.9) / 0.3) });
      // próxima historia: LA CIRCULAR (línea circular con un tren que no para)
      if (t > 2.6) { const k = ease.outBack(clamp((t - 2.6) / 0.35)); g.save(); g.translate(cx, 1330); g.scale(k, k); g.fillStyle = 'rgba(16,18,26,.94)'; g.beginPath(); g.roundRect(-330, -90, 660, 180, 24); g.fill(); g.strokeStyle = '#e8c23a'; g.lineWidth = 4; g.stroke();
        g.strokeStyle = '#e8c23a'; g.lineWidth = 10; g.beginPath(); g.arc(-230, 0, 52, 0, 7); g.stroke(); const a = t * 2.6; g.fillStyle = '#fff'; g.beginPath(); g.arc(-230 + Math.cos(a) * 52, Math.sin(a) * 52, 12, 0, 7); g.fill();
        for (let i = 0; i < 6; i++) { const b = i / 6 * Math.PI * 2; g.fillStyle = i === 3 ? '#07080c' : '#e8c23a'; g.beginPath(); g.arc(-230 + Math.cos(b) * 52, Math.sin(b) * 52, 7, 0, 7); g.fill(); }
        text(g, 'MAÑANA · NUEVA HISTORIA', 60, -34, { size: 28, font: FONTS.ui, weight: 900, color: '#e8c23a', spacing: 2 }); text(g, 'LA CIRCULAR', 60, 22, { size: 60, font: FONTS.ui, weight: 900, color: '#fff', spacing: 2 }); g.restore(); }
      if (t > 3.2) { const b = Math.abs(Math.sin(t * 5)) * 12; g.save(); g.globalAlpha = clamp((t - 3.2) / 0.3); g.fillStyle = '#fff'; g.translate(cx, 1470 + b); g.beginPath(); g.moveTo(-24, -14); g.lineTo(24, -14); g.lineTo(0, 14); g.closePath(); g.fill(); g.restore(); }
      if (t < 0.25) L.glitch(g, t, 1.4, 12); g.fillStyle = 'rgba(255,255,255,.03)'; for (let y = (t * 140) % 6; y < H; y += 6) g.fillRect(0, y, W, 2);
      const end = info.shot.end - info.shot.start; if (t > end - 0.45) { g.fillStyle = `rgba(0,0,0,${clamp((t - end + 0.45) / 0.45)})`; g.fillRect(0, 0, W, H); } },
    overlay(g, t, info) { L.look(g, t, { vig: 0.5, grain: 0.07 }); Z.partChip(g, '4 · FINAL'); } },
};
// el motor sólo llama a overlay() en planos 3D: en los 2D lo encadenamos tras draw()
for (const d of Object.values(SC)) if (d.kind === '2d' && d.overlay) { const dr = d.draw, ov = d.overlay; d.draw = (g, t, info) => { dr(g, t, info); g.save(); ov(g, t, info); g.restore(); }; delete d.overlay; }
for (const shot of E.shots) { const def = SC[shot.params?.scene]; if (def) registerShot(shot.id, def); }
