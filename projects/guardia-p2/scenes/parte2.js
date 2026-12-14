// parte2.js — LA GUARDIA DE NOCHE · Parte 2 «Reservado» (gana la B: te quedaste quieto).
// Tiempos de voz y subtítulos: _edl.js (edl.py). Todo texto dentro de la zona segura (series/safe.js).
// Ganchos: sigue la secuencia de la Parte 1 (El Encargado detrás de ti), detalle escondido en el s. 4 (CAM 02: un auto con los faros encendidos),
// etiqueta «RESERVADO 05:00» fija, cuenta atrás, círculo de 14 maniquíes, placa «RAMÍREZ», recorte de 1994, escalera eléctrica que arranca sola,
// WhatsApp con ubicación, tarjetas A/B y animación final «VOTA EN LOS COMENTARIOS» (sin la tarjeta clara de la Parte 1).
import { E, registerShot, ease, clamp, lerp, text, FONTS, rng } from '/engine/core.js';
import * as L from '/series/la-circular/metro.js';
import * as G from '/series/la-guardia-de-noche/mall.js';
import * as Z from '/series/safe.js';
import { EDL } from './_edl.js';
const { W, H } = G;
let T;
const CL = EDL.clips;
const norm = (s) => s.toLowerCase().normalize('NFD').replace(/[^a-z0-9]/g, '');
const wt = (ci, word, nth = 0, end = false) => { const ws = CL[ci].words.filter(w => norm(w.w) === norm(word)); const w = ws[Math.min(nth, ws.length - 1)]; return w ? (end ? w.e : w.s) : CL[ci].t; };
const clipsOf = (shot) => CL.map((c, i) => ({ ...c, i })).filter(c => c.shot === shot);
const T_RES = wt(2, '5');                       // aparece la etiqueta fija «RESERVADO 05:00»
const T_CD = CL[3].t;                           // empieza la cuenta atrás
const HID = [3.0, 5.4];                         // detalle escondido: auto en la CAM 02
const cam = G.cam, at = G.at;
const CIRC = [0, 1.7];                          // centro del círculo de maniquíes (tienda de la CAM 07)

function base(K, o = {}) { T = K; G.use(K); const S = G.world({ exposure: 1.12, ambient: 0.45, ...o }); S.ram.visible = !!o.ram; return S; }

// ---------- capas fijas (zona segura) ----------
function resTag(g, gt) { const t = gt - T_RES; if (t < 0) return; const k = ease.outBack(clamp(t / 0.45));
  g.save(); g.translate(Z.SAFE.cx, 410); g.scale(k, k); g.rotate(-0.025);
  g.shadowColor = 'rgba(0,0,0,.55)'; g.shadowBlur = 18; g.fillStyle = '#f4efe2'; g.beginPath(); g.moveTo(-200, -34); g.lineTo(170, -34); g.lineTo(206, 0); g.lineTo(170, 34); g.lineTo(-200, 34); g.closePath(); g.fill(); g.shadowBlur = 0;
  g.fillStyle = '#0b0d12'; g.beginPath(); g.arc(178, 0, 8, 0, 7); g.fill(); g.strokeStyle = '#b3121f'; g.lineWidth = 3; g.beginPath(); g.moveTo(178, 0); g.bezierCurveTo(220, -20, 240, 10, 262, -6); g.stroke();
  text(g, 'RESERVADO', -78, 2, { size: 34, font: FONTS.ui, weight: 900, color: '#b3121f', spacing: 2 }); g.fillStyle = '#b3121f'; g.fillRect(30, -22, 3, 44);
  text(g, '05:00', 98, 2, { size: 36, font: 'monospace', weight: 900, color: '#0b0d12' }); g.restore();
  if (gt > T_CD) { const left = Math.max(0, 2 * 3600 + 45 * 60 - (gt - T_CD) * 7); const hh = Math.floor(left / 3600), mm = Math.floor(left / 60) % 60, ss = Math.floor(left % 60);   // cuenta atrás (acelerada en pantalla)
    const s = `${String(hh).padStart(2, '0')}:${String(mm).padStart(2, '0')}:${String(ss).padStart(2, '0')}`; const a = clamp((gt - T_CD - 3.5) / 0.5);
    if (a > 0) { g.save(); g.globalAlpha = a; text(g, s, Z.SAFE.cx, 474, { size: 30, font: 'monospace', weight: 900, color: '#ff5a4a', glow: 10, glowColor: '#ff2a2a' }); g.restore(); } } }
function common(g, t, info, o = {}) {
  L.look(g, t, { vig: o.vig ?? 0.55, grain: o.grain ?? 0.06 }); Z.partChip(g, 2); resTag(g, info.globalT);
  for (const c of clipsOf(info.shot.params.scene)) Z.captionClip(g, info.globalT, c, { y: o.capY ?? 640, box: true });
  Z.watermark(g);
}
// monitores de la sala: la CAM 02 (estacionamiento) puede mostrar el auto de tu hermana con los faros encendidos
function monitors(S, t, o = {}) { G.paintMonitors(S.room, t, o); const mo = S.room.userData.mons[1]; const c = mo.c.getContext('2d'); const w = 320, h = 180;
  c.fillStyle = '#151a1e'; c.fillRect(0, 0, w, h); c.fillStyle = 'rgba(200,210,200,.16)'; c.beginPath(); c.moveTo(0, h); c.lineTo(110, 70); c.lineTo(210, 70); c.lineTo(w, h); c.fill();
  c.strokeStyle = 'rgba(230,230,200,.35)'; c.lineWidth = 2; for (let i = 0; i < 6; i++) { c.beginPath(); c.moveTo(40 + i * 48, h); c.lineTo(120 + i * 17, 80); c.stroke(); }
  c.fillStyle = 'rgba(255,230,160,.5)'; c.beginPath(); c.arc(52, 40, 5, 0, 7); c.fill(); c.fillRect(50, 44, 4, 40);
  if (o.car) { c.fillStyle = '#2a2d33'; c.beginPath(); c.roundRect(130, 96, 70, 30, 6); c.fill(); c.beginPath(); c.roundRect(142, 84, 46, 18, 5); c.fill();
    for (const x of [138, 192]) { const gr = c.createRadialGradient(x, 116, 1, x, 116, 26); gr.addColorStop(0, 'rgba(255,250,215,1)'); gr.addColorStop(1, 'rgba(255,240,180,0)'); c.fillStyle = gr; c.beginPath(); c.arc(x, 116, 26, 0, 7); c.fill(); }
    c.fillStyle = 'rgba(255,245,200,.12)'; c.beginPath(); c.moveTo(130, 116); c.lineTo(60, h); c.lineTo(270, h); c.lineTo(200, 116); c.fill(); }
  c.fillStyle = 'rgba(255,255,255,.05)'; for (let y = 0; y < h; y += 3) c.fillRect(0, y, w, 1);
  c.fillStyle = '#fff'; c.font = '700 16px monospace'; c.fillText('CAM 02 · ESTAC.', 8, 20); c.fillStyle = '#ff3030'; c.beginPath(); c.arc(w - 18, 14, 5, 0, 7); c.fill(); c.fillStyle = '#fff'; c.fillText(o.clock || '02:15:00', w - 104, h - 10); mo.tx.needsUpdate = true; }
// iPhone en primera persona con mangas del uniforme (igual que en la Parte 1)
function povPhone(S) { const { THREE } = T; const ph = L.iphone(); ph.position.set(0, -0.03, -0.27); ph.rotation.x = -0.1; S.stage.camera.add(ph);
  const skin = T.mat('#b98a6c', { flat: true }), sleeve = T.mat(G.UNIFORM, { flat: true });
  for (const s of [-1, 1]) { const hd = T.box(0.016, 0.06, 0.022, skin, s * 0.044, -0.035, -0.008); hd.rotation.z = s * 0.12; ph.add(hd); const th = T.box(0.012, 0.036, 0.012, skin, s * 0.034, -0.006, 0.007); th.rotation.z = -s * 0.5; ph.add(th);
    const sl = T.box(0.05, 0.16, 0.05, sleeve, s * 0.07, -0.15, -0.03); sl.rotation.z = s * 0.35; ph.add(sl); }
  const fill = new THREE.PointLight('#c8d6ff', 0.06, 0.5, 2); fill.position.set(0, 0.05, 0.12); ph.add(fill); return ph; }
// linterna pegada a la cámara (primera persona)
function povTorch(S, k = 1) { const f = G.flashlight(); f.position.set(0.12, -0.18, -0.2); f.rotation.set(0.05, -0.02, 0); S.stage.camera.add(f); f.set(k); return f; }
// etiqueta de precio 3D (para hombros)
function tagMesh(txt1, txt2, sz = 0.1) { const { THREE } = T; const tx = T.canvasTex(200, 280, (c, w, h) => { c.fillStyle = '#f4efe2'; c.beginPath(); c.moveTo(w / 2, 0); c.lineTo(w, 44); c.lineTo(w, h); c.lineTo(0, h); c.lineTo(0, 44); c.closePath(); c.fill();
    c.fillStyle = '#222'; c.beginPath(); c.arc(w / 2, 30, 9, 0, 7); c.fill(); c.fillStyle = '#b3121f'; c.font = '900 34px sans-serif'; c.textAlign = 'center'; c.fillText(txt1, w / 2, 112); c.fillStyle = '#111'; c.font = '900 52px monospace'; c.fillText(txt2, w / 2, 180);
    const r = rng(4); let x = 30; while (x < w - 30) { const ww = 2 + Math.floor(r() * 4); c.fillRect(x, 208, ww, 46); x += ww + 2 + Math.floor(r() * 3); } });
  const m = new THREE.Mesh(new THREE.PlaneGeometry(sz, sz * 1.4), new THREE.MeshStandardMaterial({ map: tx, side: THREE.DoubleSide, roughness: 0.9, emissive: new THREE.Color('#fff'), emissiveMap: tx, emissiveIntensity: 0.25 })); return m; }
// tienda de la CAM 07: los 14 maniquíes en círculo mirando hacia dentro; en el centro, el del uniforme (Ramírez)
function circleSet(S) { const { THREE } = T; const u = S.store.userData; const ring = [...u.mqs, u.m13]; const R = 1.45;
  ring.forEach((mq, i) => { const a = (i / ring.length) * Math.PI * 2; mq.visible = true; mq.position.set(CIRC[0] + Math.sin(a) * R, 0, CIRC[1] + Math.cos(a) * R); mq.rotation.set(0, a + Math.PI, 0); mq.arms.forEach(A => { A.sh.rotation.x = -0.1; A.el.rotation.x = -0.2; }); mq.neck.rotation.y = 0; });
  const r14 = u.m14; r14.visible = true; r14.position.set(CIRC[0], 0, CIRC[1]); r14.rotation.set(0, 0.35, 0);
  const plate = new THREE.Mesh(new THREE.PlaneGeometry(0.1, 0.034), new THREE.MeshStandardMaterial({ map: T.canvasTex(300, 100, (c, w, h) => { c.fillStyle = '#e8e4d8'; c.fillRect(0, 0, w, h); c.fillStyle = '#111'; c.font = '900 52px sans-serif'; c.textAlign = 'center'; c.fillText('RAMÍREZ', w / 2, 68); }), roughness: 0.5, emissive: new THREE.Color('#fff'), emissiveIntensity: 0.1 }));
  plate.position.set(-0.08, 0.56, 0.141); r14.torso.add(plate);
  const watch = new THREE.Group(); watch.position.set(0, -0.24, 0.0); r14.arms[0].el.add(watch); watch.add(T.cyl(0.04, 0.04, 0.03, T.mat('#2a2218'), 0, 0, 0, 16));
  const face = new THREE.Mesh(new THREE.CircleGeometry(0.022, 20), new THREE.MeshBasicMaterial({ color: '#f2ecd8' })); face.position.set(-0.041, 0, 0); face.rotation.y = -Math.PI / 2; watch.add(face);
  const tg = tagMesh('RESERVADO', '01:00', 0.11); tg.position.set(0.15, 0.6, 0.1); tg.rotation.set(0.1, 0.25, 0.2); r14.torso.add(tg);
  const light = new THREE.SpotLight('#ffe9c4', 9, 6, 0.55, 0.5, 1.3); light.position.set(CIRC[0] - 60, 3.0, CIRC[1] + 0.5); light.target.position.set(CIRC[0] - 60, 0, CIRC[1]); S.stage.add(light, light.target);
  return { r14, plate, watch, tg }; }
const sh = (S, x, y, z) => at('store', x, y, z);
// reloj de pulsera dibujado (lupa) — la aguja de los segundos se mueve: sigue funcionando
function watch2d(g, t, gt, x, y, r = 150) { const k = ease.outBack(clamp(t / 0.4)); if (k <= 0) return; g.save(); g.translate(x, y); g.scale(k, k);
  g.shadowColor = 'rgba(0,0,0,.7)'; g.shadowBlur = 30; g.fillStyle = '#2a2218'; g.beginPath(); g.arc(0, 0, r + 22, 0, 7); g.fill(); g.shadowBlur = 0; g.fillStyle = '#f2ecd8'; g.beginPath(); g.arc(0, 0, r, 0, 7); g.fill();
  g.fillStyle = '#222'; for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; g.save(); g.rotate(a); g.fillRect(-3, -r + 10, 6, i % 3 ? 14 : 26); g.restore(); }
  const hand = (a, len, wd, col) => { g.save(); g.rotate(a); g.fillStyle = col; g.fillRect(-wd / 2, -len, wd, len + 12); g.restore(); };
  const sec = Math.floor(gt) % 60; hand(2.15 / 12 * Math.PI * 2, r * 0.5, 10, '#111'); hand(16 / 60 * Math.PI * 2, r * 0.78, 7, '#111'); hand(sec / 60 * Math.PI * 2, r * 0.86, 3, '#c8102e');
  g.fillStyle = '#111'; g.beginPath(); g.arc(0, 0, 9, 0, 7); g.fill(); text(g, '1994', 0, r * 0.42, { size: 26, font: 'monospace', weight: 900, color: '#8a7a5a' }); g.restore(); }

const SC = {
  // 0:00 · sigue la secuencia: la canción, tú quieto, El Encargado respirándote en la nuca. Detalle escondido (CAM 02: faros encendidos).
  quieto: { kind: '3d', init: (K) => { const S = base(K, { sets: ['room'] }); S.ram.visible = false; S.you.visible = true; S.you.position.set(...at('room', 0, 0, -0.62)); S.you.rotation.y = Math.PI;
      S.enc.visible = true; S.enc.position.set(...at('room', 0.42, 0, 0.12)); S.enc.rotation.y = Math.PI + 0.35; S.enc.neck.rotation.x = 0.55; S.enc.upper.rotation.x = 0.2; S.enc.faceLight.intensity = 1.2; return S; },
    draw(S, t, info) { const gt = info.globalT; monitors(S, t, { clock: '02:14:5' + Math.min(9, Math.floor(4 + t)), count: 14, car: gt > HID[0] && gt < HID[1] });
      const br = Math.sin(t * 2.2); S.enc.upper.rotation.x = 0.2 + br * 0.02; S.enc.neck.rotation.x = 0.55 + br * 0.03; S.enc.tag.rotation.z = Math.sin(t * 1.3) * 0.1;
      const k = ease.inOut(clamp(t / 5.5)); cam(S, lerp(50, 38, k), at('room', lerp(-1.75, -1.45, k), lerp(1.45, 1.5, k), lerp(1.55, 1.2, k)), at('room', lerp(0.05, 0.25, k), lerp(1.3, 1.55, k), lerp(-1.2, -0.4, k))); L.handheld(S.stage.camera, t, 0.35); },
    overlay(g, t, info) { const gt = info.globalT; common(g, t, info); G.nowPlaying(g, 10, { elapsed: 176.5 + gt, y: 1330 }); if (t < 0.4) { g.fillStyle = `rgba(0,0,0,${1 - t / 0.4})`; g.fillRect(0, 0, W, H); } } },

  // 0:06 · la etiqueta cosida al hombro (primerísimo plano dibujado): «RESERVADO» · 05:00
  hombro: { kind: '2d',
    draw(g, t, info) { const gt = info.globalT; const zoom = 1 + 0.06 * ease.inOut(clamp(t / 8)); g.save(); g.translate(W / 2, H / 2); g.scale(zoom, zoom); g.rotate(-0.04); g.translate(-W / 2, -H / 2);
      g.fillStyle = '#1b2440'; g.fillRect(-100, -100, W + 200, H + 200); const r = rng(5);
      g.globalAlpha = 0.18; for (let y = -100; y < H + 100; y += 6) { g.fillStyle = y % 12 ? '#0d1328' : '#2a3558'; g.fillRect(-100, y, W + 200, 3); } g.globalAlpha = 1;
      for (let i = 0; i < 400; i++) { g.fillStyle = `rgba(255,255,255,${r() * 0.04})`; g.fillRect(r() * W, r() * H, 2 + r() * 6, 1); }
      g.strokeStyle = '#0c1226'; g.lineWidth = 14; g.beginPath(); g.moveTo(-50, 520); g.bezierCurveTo(400, 430, 700, 470, W + 60, 380); g.stroke();                       // costura del hombro
      g.strokeStyle = 'rgba(255,255,255,.08)'; g.lineWidth = 2; g.setLineDash([14, 10]); g.beginPath(); g.moveTo(-50, 545); g.bezierCurveTo(400, 455, 700, 495, W + 60, 405); g.stroke(); g.setLineDash([]);
      g.fillStyle = '#141b33'; g.beginPath(); g.roundRect(600, 300, 420, 120, 20); g.fill(); g.fillStyle = '#c9a24a'; g.beginPath(); g.arc(950, 360, 22, 0, 7); g.fill();                   // charretera + botón
      // la etiqueta
      const sway = Math.sin(t * 1.6) * 0.03; g.save(); g.translate(500, 700); g.rotate(-0.16 + sway);
      g.shadowColor = 'rgba(0,0,0,.6)'; g.shadowBlur = 40; g.fillStyle = '#f4efe2'; g.beginPath(); g.moveTo(0, -260); g.lineTo(220, -140); g.lineTo(220, 520); g.lineTo(-220, 520); g.lineTo(-220, -140); g.closePath(); g.fill(); g.shadowBlur = 0;
      g.fillStyle = '#1b2440'; g.beginPath(); g.arc(0, -150, 26, 0, 7); g.fill();
      const tS = CL[1].t + 0.4, tE = wt(1, 'cosida', 0, true); const ns = 9, done = Math.floor(ns * clamp((gt - tS) / Math.max(0.5, tE - tS)));      // puntadas rojas que aparecen
      g.strokeStyle = '#b3121f'; g.lineWidth = 7; g.lineCap = 'round'; for (let i = 0; i < done; i++) { const x = -190 + i * 47; g.beginPath(); g.moveTo(x, -110); g.lineTo(x + 26, -84); g.moveTo(x + 26, -110); g.lineTo(x, -84); g.stroke(); }
      if (done > 0) { g.beginPath(); g.moveTo(-190 + (done - 1) * 47 + 26, -84); g.bezierCurveTo(-120, -20, 260, -60, 320, -240); g.stroke(); }
      if (gt > wt(2, 'Reservado') - 0.05) { const k = ease.outBack(clamp((gt - wt(2, 'Reservado') + 0.05) / 0.3)); g.save(); g.scale(k, k); text(g, 'RESERVADO', 0, 90, { size: 76, font: FONTS.ui, weight: 900, color: '#b3121f', spacing: 2 }); g.restore(); }
      if (gt > T_RES - 0.05) { const k = ease.outBack(clamp((gt - T_RES + 0.05) / 0.3)); g.save(); g.translate(0, 250); g.scale(k, k); text(g, '05:00', 0, 0, { size: 130, font: 'monospace', weight: 900, color: '#111' }); g.restore(); }
      g.fillStyle = '#111'; const rr = rng(13); let x = -160; while (x < 160) { const ww = 3 + Math.floor(rr() * 7); g.fillRect(x, 380, ww, 90); x += ww + 3 + Math.floor(rr() * 5); }
      g.restore(); g.restore(); },
    overlay(g, t, info) { common(g, t, info, { capY: 1430, vig: 0.7 }); } },

  // 0:16 · son las dos y cuarto: te quedan 2:45 (cuenta atrás grande que luego sube a la etiqueta)
  reloj: { kind: '3d', init: (K) => base(K, { sets: ['room'] }),
    draw(S, t) { monitors(S, t, { clock: '02:15:' + String(Math.floor(t)).padStart(2, '0'), count: 14 }); const k = ease.inOut(clamp(t / 4.5)); cam(S, lerp(52, 40, k), at('room', -0.4, 1.4, 1.1), at('room', 0.2, 1.55, -1.9)); L.handheld(S.stage.camera, t, 0.4); },
    overlay(g, t, info) { common(g, t, info, { capY: 1250 }); const k = ease.outBack(clamp(t / 0.35)); const left = Math.max(0, 2 * 3600 + 45 * 60 - t * 7); const s = `${String(Math.floor(left / 3600)).padStart(2, '0')}:${String(Math.floor(left / 60) % 60).padStart(2, '0')}:${String(Math.floor(left % 60)).padStart(2, '0')}`;
      g.save(); g.translate(W / 2, 900); g.scale(k, k); g.fillStyle = 'rgba(8,8,12,.85)'; g.beginPath(); g.roundRect(-330, -120, 660, 240, 28); g.fill(); g.strokeStyle = '#3a1010'; g.lineWidth = 4; g.stroke();
      text(g, 'TE QUEDAN', 0, -66, { size: 34, font: FONTS.ui, weight: 900, color: '#ff8a7a', spacing: 6 }); text(g, s, 0, 30, { size: 120, font: 'monospace', weight: 900, color: '#ff4a3a', glow: 22, glowColor: '#ff2a2a' }); g.restore(); } },

  // 0:21 · tomas la linterna y subes por la escalera eléctrica (parada) al segundo piso
  escalera: { kind: '3d', init: (K) => { const S = base(K, { sets: ['mall'], deckLight: 1.0, exposure: 1.0 }); S.mall.userData.lamps.forEach(l => { l.pl.intensity = 1.2; l.b.material.emissiveIntensity = 0.6; }); S.torch = povTorch(S); return S; },
    draw(S, t) { S.dust.update(t); const k = ease.inOut(clamp(t / 4.4)); const z = lerp(-19.5, -26.5, k), y = 1.6 + Math.max(0, (-24 - z)) * (4.6 / 8); const bob = Math.sin(t * 7) * 0.025;
      cam(S, 58, [0, y + bob, z], [0, y + 0.9 - 0.3 * k, z - 6]); L.handheld(S.stage.camera, t, 0.6); S.torch.set(t < 0.25 ? 0 : 1); },
    overlay(g, t, info) { common(g, t, info, { vig: 0.75 }); } },

  // 0:26 · los catorce maniquíes en círculo, mirando hacia dentro; en el centro, el del uniforme
  circulo: { kind: '3d', init: (K) => { const S = base(K, { sets: ['store'], light: 1.1 }); S.c = circleSet(S); S.torch = povTorch(S, 0.6); return S; },
    draw(S, t) { const k = ease.inOut(clamp(t / 6)); const a = lerp(0.2, 0.9, k); const c = at('store', CIRC[0], 0, CIRC[1]);
      cam(S, lerp(72, 60, k), [c[0] + Math.sin(a) * lerp(2.6, 2.2, k), lerp(2.95, 2.75, k), c[2] + Math.cos(a) * lerp(2.6, 2.2, k)], [c[0], 0.9, c[2]]); L.handheld(S.stage.camera, t, 0.4); },
    overlay(g, t, info, S) { common(g, t, info, { capY: 640 }); const gt = info.globalT; if (gt > wt(5, 'centro') - 0.1) { const [x, y] = L.toScreen(S.stage.camera, ...at('store', CIRC[0], 1.55, CIRC[1])); L.redCircle(g, gt - wt(5, 'centro') + 0.1, x, y, 160); } } },

  // 0:33 · la placa «RAMÍREZ» y su reloj… todavía funcionando
  placa: { kind: '3d', init: (K) => { const S = base(K, { sets: ['store'], light: 1.1 }); S.c = circleSet(S); S.torch = povTorch(S, 0.7); return S; },
    draw(S, t, info) { const gt = info.globalT; const r = S.c.r14; const toWatch = ease.inOut(clamp((gt - wt(6, 'muñeca') + 0.2) / 0.8));
      const p = r.localToWorld(new T.THREE.Vector3(-0.08, 0.95 + 0.56, 0.14)); const w = new T.THREE.Vector3(); S.c.watch.getWorldPosition(w);
      const tg = p.clone().lerp(w, toWatch); const dir = new T.THREE.Vector3(Math.sin(0.35) * 0.55, 0.05, Math.cos(0.35) * 0.55);
      cam(S, lerp(20, 16, toWatch), [tg.x + dir.x - 0.12 * toWatch, tg.y + 0.08, tg.z + dir.z], [tg.x, tg.y, tg.z]); L.handheld(S.stage.camera, t, 0.25); },
    overlay(g, t, info) { const gt = info.globalT; common(g, t, info, { capY: 640 }); if (gt > wt(6, 'reloj') - 0.1) watch2d(g, gt - wt(6, 'reloj') + 0.1, gt, Z.SAFE.cx, 1170, 150); } },

  // 0:39 · tiene una etiqueta como la tuya: «Reservado. Una en punto.»
  etiqueta: { kind: '3d', init: (K) => { const S = base(K, { sets: ['store'], light: 1.1 }); S.c = circleSet(S); S.torch = povTorch(S, 0.7); return S; },
    draw(S, t) { const p = new T.THREE.Vector3(); S.c.tg.getWorldPosition(p); const k = ease.inOut(clamp(t / 3)); cam(S, lerp(30, 18, k), [p.x + 0.35, p.y + 0.12, p.z + 0.5], [p.x, p.y, p.z]); S.c.tg.rotation.z = 0.2 + Math.sin(t * 1.5) * 0.06; L.handheld(S.stage.camera, t, 0.3); },
    overlay(g, t, info, S) { common(g, t, info, { capY: 640 }); const gt = info.globalT; if (gt > wt(7, 'una') - 0.1) { const p = new T.THREE.Vector3(); S.c.tg.getWorldPosition(p); const [x, y] = L.toScreen(S.stage.camera, p.x, p.y, p.z); L.redCircle(g, gt - wt(7, 'una') + 0.1, x, y, 230); } } },

  // 0:44 · el radio: «¿Cuántos guardias tienen esta noche?» — «Dos. Ramírez y yo.» (silencio)
  radio: { kind: '3d', init: (K) => base(K, { sets: ['room'] }),
    draw(S, t, info) { const gt = info.globalT; monitors(S, t, { clock: '02:21:' + String(Math.floor(t)).padStart(2, '0'), count: 14 }); const on = gt > CL[9].t - 0.2 && gt < CL[9].t + CL[9].d + 0.1; S.room.userData.wk.set(on && Math.sin(gt * 40) > -0.6);
      const k = ease.inOut(clamp(t / 9)); cam(S, lerp(44, 28, k), at('room', lerp(1.05, 0.95, k), lerp(1.12, 1.02, k), lerp(-0.45, -0.65, k)), at('room', 0.55, 0.88, -1.25)); L.handheld(S.stage.camera, t, 0.4); },
    overlay(g, t, info) { const gt = info.globalT; const on = gt > CL[9].t - 0.2 && gt < CL[9].t + CL[9].d + 0.1; const me = gt > CL[10].t - 0.1 && gt < CL[10].t + CL[10].d;
      common(g, t, info); if (gt > CL[9].t - 0.5) G.radioBar(g, gt, on || me, { y: 1340 }); if (me) text(g, 'TÚ → CENTRAL', Z.SAFE.cx, 1236, { size: 30, font: 'monospace', weight: 900, color: '#7dff9a' });
      L.glitch(g, gt, gt > CL[9].t - 0.35 && gt < CL[9].t ? 1 : 0, 4); } },

  // 0:55 · «Ramírez desapareció en este edificio en 1994» — recorte de periódico
  periodico: { kind: '2d',
    draw(g, t, info) { const gt = info.globalT; g.fillStyle = '#0b0c10'; g.fillRect(0, 0, W, H); const k = ease.out(clamp(t / 0.6)); const zoom = 1 + 0.05 * t / 6;
      g.save(); g.translate(W / 2, lerp(1250, 880, k)); g.rotate(lerp(0.2, -0.04, k)); g.scale(zoom * 0.78, zoom * 0.78);
      g.shadowColor = 'rgba(0,0,0,.8)'; g.shadowBlur = 50; g.fillStyle = '#e6dcc3'; g.beginPath(); g.moveTo(-380, -480); for (let x = -380; x <= 380; x += 38) g.lineTo(x, -480 + (x / 38 % 2 ? 8 : -6)); g.lineTo(380, 470); for (let x = 380; x >= -380; x -= 38) g.lineTo(x, 470 + (x / 38 % 2 ? -8 : 6)); g.closePath(); g.fill(); g.shadowBlur = 0;
      g.fillStyle = 'rgba(120,90,40,.12)'; const r = rng(3); for (let i = 0; i < 40; i++) { g.beginPath(); g.arc(-380 + r() * 760, -480 + r() * 950, 10 + r() * 60, 0, 7); g.fill(); }
      text(g, 'EL DIARIO DE LA NOCHE', 0, -420, { size: 30, font: FONTS.ui, weight: 900, color: '#3a3226', spacing: 6 }); g.fillStyle = '#3a3226'; g.fillRect(-340, -395, 680, 3);
      text(g, 'DESAPARECE GUARDIA', 0, -330, { size: 62, font: FONTS.ui, weight: 900, color: '#16130e' }); text(g, 'EN GALERÍAS AURORA', 0, -262, { size: 62, font: FONTS.ui, weight: 900, color: '#16130e' });
      // foto de Ramírez (más joven)
      g.fillStyle = '#4a463e'; g.fillRect(-300, -200, 300, 360); g.fillStyle = '#6a655a'; g.fillRect(-290, -190, 280, 340); g.fillStyle = '#a89a86'; g.beginPath(); g.ellipse(-150, -40, 62, 78, 0, 0, 7); g.fill();
      g.fillStyle = '#1d2740'; g.fillRect(-235, -150, 170, 46); g.fillRect(-250, -108, 200, 14); g.fillStyle = '#3a3329'; g.fillRect(-185, 0, 70, 14); g.fillStyle = '#1d2740'; g.beginPath(); g.moveTo(-290, 150); g.lineTo(-250, 50); g.lineTo(-50, 50); g.lineTo(-10, 150); g.fill();
      g.fillStyle = 'rgba(0,0,0,.18)'; for (let y = -190; y < 150; y += 4) g.fillRect(-290, y, 280, 1);
      text(g, 'Ernesto Ramírez, 30 años', -150, 195, { size: 22, font: 'monospace', weight: 700, color: '#3a3226' });
      g.fillStyle = 'rgba(40,34,26,.55)'; for (let i = 0; i < 11; i++) g.fillRect(30, -180 + i * 32, 300 - (i % 3) * 30, 12);
      for (let i = 0; i < 4; i++) g.fillRect(-330, 260 + i * 32, 660 - (i % 2) * 90, 12);
      text(g, '15 DE DICIEMBRE DE 1994', 0, 410, { size: 34, font: 'monospace', weight: 900, color: '#16130e' });
      if (gt > wt(11, '1994') - 0.15 || gt > CL[11].t + CL[11].d - 1.2) { const kk = clamp((gt - Math.min(wt(11, '1994'), CL[11].t + CL[11].d - 1.2) + 0.15) / 0.45); g.strokeStyle = '#d0101f'; g.lineWidth = 9; g.lineCap = 'round'; g.beginPath(); g.ellipse(0, 405, 290, 52, -0.03, -0.5, -0.5 + kk * Math.PI * 2.05); g.stroke(); }
      g.restore(); },
    overlay(g, t, info) { common(g, t, info, { capY: 1440, vig: 0.6 }); G.radioBar(g, info.globalT, true, { y: 1320 }); } },

  // 1:01 · desde la escalera alguien te llama: es Ramírez, con su café y sin etiqueta (lo ves desde el segundo piso)
  llama: { kind: '3d', init: (K) => { const S = base(K, { sets: ['mall'], ram: true, deckLight: 1.4 }); S.mall.userData.lamps.forEach(l => { l.pl.intensity = 1.6; l.b.material.emissiveIntensity = 0.8; });
      S.ram.position.set(0, 0, -21.6); S.ram.rotation.y = Math.PI + 0.55; const c = G.cup(); c.position.set(0, -0.36, 0.04); S.ram.arms[1].el.add(c); S.ram.arms[1].sh.rotation.x = -0.7; S.ram.arms[1].el.rotation.x = -0.9;
      const { THREE } = T; const sp = new THREE.SpotLight('#fff1cf', 22, 16, 0.18, 0.5, 1.2); sp.position.set(-4.9, 6.0, -27.5); sp.target.position.set(0, 1.4, -21.6); S.stage.add(sp, sp.target); S.spot = sp; return S; },
    draw(S, t, info) { const gt = info.globalT; S.dust.update(t); const z = ease.inOut(clamp((gt - CL[14].t + 0.2) / 1.2)); S.ram.neck.rotation.x = -0.35; S.ram.head.rotation.z = Math.sin(t * 1.3) * 0.03;
      const k = ease.inOut(clamp(t / 6)); cam(S, lerp(lerp(46, 38, k), 16, z), [-4.95, 6.15, -27.8], [lerp(-0.6, 0, z), lerp(1.2, 1.7, z), lerp(-21.2, -21.6, z)]); L.handheld(S.stage.camera, t, 0.5); },
    overlay(g, t, info, S) { const gt = info.globalT; common(g, t, info, { capY: 640 }); if (gt > CL[13].t - 0.2 && gt < CL[13].t + 1.4) G.nameCard(g, gt - CL[13].t + 0.2, 'RAMÍREZ', '¿Vivo?', { y: 1230 });
      if (gt > wt(14, 'etiqueta') - 0.15) { const [x, y] = L.toScreen(S.stage.camera, 0.15, 1.45, -21.5); L.redCircle(g, gt - wt(14, 'etiqueta') + 0.15, x, y, 150); } } },

  // 1:10 · detrás de él, la escalera eléctrica se enciende sola… y algo muy alto empieza a bajar
  baja: { kind: '3d', init: (K) => { const S = base(K, { sets: ['mall'], ram: true, deckLight: 1.2 }); S.mall.userData.lamps.forEach(l => { l.pl.intensity = 1.4; l.b.material.emissiveIntensity = 0.7; });
      S.ram.position.set(0, 0, -21.6); S.ram.rotation.y = Math.PI + 0.55; S.ram.neck.rotation.x = -0.35; S.enc.visible = true; S.enc.rotation.y = 0; S.enc.faceLight.intensity = 1.6;
      const { THREE } = T; const pl = new THREE.PointLight('#ff3a2a', 0, 6, 1.5); pl.position.set(0, 1.2, -24); S.stage.add(pl); S.redl = pl; return S; },
    draw(S, t, info) { const gt = info.globalT; S.dust.update(t); const on = gt > wt(15, 'enciende') - 0.1; const st = S.mall.userData.stepsTex; if (on) st.offset.y = -(gt - wt(15, 'enciende')) * 0.35;
      S.redl.intensity = on ? 1.5 + Math.sin(gt * 9) * 0.5 : 0; const d = ease.inOut(clamp((gt - wt(15, 'alto') + 0.4) / 3.2)) * 0.45; S.enc.position.set(0, 4.6 * (1 - d) + 0.05, -32 + 8 * d); S.enc.tag.rotation.z = Math.sin(gt * 2.1) * 0.15;
      S.enc.lgs; const k = ease.inOut(clamp(t / 6)); cam(S, lerp(50, 40, k), [-4.9, 6.2, -17.8], [0, lerp(2.0, 3.4, k), lerp(-25, -28.5, k)]); L.handheld(S.stage.camera, t, 0.5); },
    overlay(g, t, info) { const gt = info.globalT; common(g, t, info, { capY: 640 }); if (gt > wt(15, 'enciende') - 0.1 && gt < wt(15, 'enciende') + 0.25) L.glitch(g, gt, 0.8, 6); } },

  // 1:17 · Ramírez: «Sé cómo salir antes de las cinco. Pero tienes que venir conmigo. Ya.» (te tiende la mano)
  brazo: { kind: '3d', init: (K) => { const S = base(K, { sets: ['mall'], ram: true, deckLight: 1.2 }); S.mall.userData.lamps.forEach(l => { l.pl.intensity = 1.4; l.b.material.emissiveIntensity = 0.7; });
      S.ram.position.set(-5.4, 4.6, -23.0); S.ram.rotation.y = 0.05; S.torch = povTorch(S, 0.8); return S; },
    draw(S, t, info) { const gt = info.globalT; S.dust.update(t); const r = ease.inOut(clamp((gt - wt(16, 'venir') + 0.3) / 0.6)); S.ram.arms[1].sh.rotation.x = lerp(-0.1, -1.35, r); S.ram.arms[1].el.rotation.x = lerp(-0.2, -0.15, r); S.ram.neck.rotation.x = 0.05; S.ram.head.rotation.z = Math.sin(t * 1.1) * 0.03;
      const k = ease.inOut(clamp(t / 4.5)); cam(S, lerp(48, 38, k), [-5.3, 4.6 + 1.55, -20.9], [-5.4, 4.6 + lerp(1.55, 1.5, k), -23]); L.handheld(S.stage.camera, t, 0.6); },
    overlay(g, t, info) { common(g, t, info, { capY: 1250 }); } },

  // 1:22 · te vibra el celular: tu hermana ya está en el estacionamiento (y comparte su ubicación)
  celular: { kind: '3d', init: (K) => { const S = base(K, { sets: ['mall'], deckLight: 1.0 }); S.ph = povPhone(S); return S; },
    draw(S, t, info) { const gt = info.globalT; S.dust.update(t); cam(S, 55, [-5.3, 4.6 + 1.55, -21.5], [-5.3, 4.6 + 0.9, -22.6]); L.handheld(S.stage.camera, t, 0.6);
      const buzz = t < 0.9 ? Math.sin(t * 90) * 0.003 : 0; S.ph.position.x = buzz; S.ph.position.y = -0.03 + (1 - ease.out(clamp(t / 0.45))) * -0.08;
      const m1 = wt(17, 'Estoy'), m2 = wt(17, 'No'), m3 = wt(17, 'Voy');
      S.ph.paint((c, w, h) => { L.drawWA(c, w, h, gt, { name: 'Hermana', status: 'en línea', time: '02:23', batt: 38, avatar: '#b05a7a', msgs: [{ at: m1 - 0.1, text: 'Estoy en el estacionamiento.', time: '02:23' }, { at: m2 - 0.1, text: 'No contestabas.', time: '02:23' }, { at: m3 - 0.1, text: 'Voy por ti.', time: '02:23' }] });
        const la = m3 + 0.5; if (gt > la) { const k = ease.outBack(clamp((gt - la) / 0.3)); const x = 20, y = 432, bw = 300, bh = 230; c.save(); c.translate(x, y); c.scale(k, k);
          c.fillStyle = L.WA.inBub; c.beginPath(); c.roundRect(0, 0, bw, bh, 16); c.fill(); c.save(); c.beginPath(); c.roundRect(6, 6, bw - 12, 150, 12); c.clip(); c.fillStyle = '#26323a'; c.fillRect(6, 6, bw - 12, 150);
          c.strokeStyle = '#3d4d57'; c.lineWidth = 10; for (const [a, b, cc, d] of [[0, 60, 300, 40], [80, 0, 120, 160], [0, 130, 300, 110], [200, 0, 230, 160]]) { c.beginPath(); c.moveTo(a, b); c.lineTo(cc, d); c.stroke(); }
          c.fillStyle = '#3a4a3a'; c.fillRect(150, 70, 60, 40); const p = 0.5 + 0.5 * Math.sin(gt * 6); c.fillStyle = `rgba(37,211,102,${0.3 * p})`; c.beginPath(); c.arc(140, 80, 26 + p * 8, 0, 7); c.fill(); c.fillStyle = '#25d366'; c.beginPath(); c.arc(140, 80, 12, 0, 7); c.fill(); c.restore();
          c.fillStyle = L.WA.text; c.font = '700 21px sans-serif'; c.textAlign = 'left'; c.fillText('Ubicación en tiempo real', 18, 186); c.fillStyle = L.WA.grey; c.font = '500 17px sans-serif'; c.fillText('Estacionamiento · Galerías Aurora', 18, 212); c.restore(); } }); },
    overlay(g, t, info) { common(g, t, info, { capY: 1250, vig: 0.6 }); } },

  // 1:30 · ¿qué haces? — tarjetas A/B (ajustadas a la zona segura)
  dilema: { kind: '3d', init: (K) => { const S = base(K, { sets: ['mall'], ram: true, deckLight: 1.0 }); S.ram.position.set(-5.4, 4.6, -23.0); S.ram.rotation.y = 0.05; S.ram.arms[1].sh.rotation.x = -1.35; S.enc.visible = true; S.enc.position.set(0, 4.6 * 0.5, -28); S.enc.rotation.y = 0; return S; },
    draw(S, t) { S.dust.update(t); cam(S, 42, [-5.35, 4.6 + 1.62, -21.55], [-5.0, 4.6 + 1.3, -23]); L.handheld(S.stage.camera, t, 0.4); },
    overlay(g, t, info) { const gt = info.globalT; L.look(g, t, { vig: 0.6, grain: 0.06 }); Z.partChip(g, 2); resTag(g, gt); const ta = wt(19, 'Ah') - 0.25, tb = wt(19, 'B') - 0.25;
      const go = (gg) => { gg.fillStyle = '#fff'; gg.beginPath(); gg.arc(60, -40, 30, 0, 7); gg.fill(); gg.beginPath(); gg.roundRect(30, -6, 60, 120, 16); gg.fill(); gg.beginPath(); gg.arc(160, -40, 30, 0, 7); gg.fill(); gg.beginPath(); gg.roundRect(130, -6, 60, 120, 16); gg.fill(); };
      const run = (gg) => { gg.strokeStyle = '#fff'; gg.lineWidth = 18; gg.lineCap = 'round'; gg.beginPath(); gg.moveTo(20, 40); gg.lineTo(190, 40); gg.moveTo(130, -20); gg.lineTo(190, 40); gg.lineTo(130, 100); gg.stroke(); };
      if (gt > CL[18].t - 0.1) Z.fit(g, 0.72, () => L.abCards(g, gt - CL[18].t + 0.1, ['TE VAS CON RAMÍREZ', 'Desapareció en 1994…', go], ['CORRES A LA ENTRADA', 'A avisarle a tu hermana', run], { timer: CL[19].d + 0.6 }));
      Z.watermark(g); } },

  // 1:42 · cierre: El Encargado llega abajo y levanta la cabeza hacia ti
  cierre: { kind: '3d', init: (K) => { const S = base(K, { sets: ['mall'], deckLight: 1.0 }); S.enc.visible = true; S.enc.rotation.y = 0; S.enc.faceLight.intensity = 2.0; return S; },
    draw(S, t) { S.dust.update(t); const d = 0.55 + 0.3 * ease.inOut(clamp(t / 5)); S.enc.position.set(0, 4.6 * (1 - d) + 0.05, -32 + 8 * d); S.enc.neck.rotation.x = lerp(0.1, -0.55, ease.inOut(clamp((t - 2) / 1.5))); S.enc.tag.rotation.z = Math.sin(t * 2.1) * 0.15;
      S.mall.userData.stepsTex.offset.y = -t * 0.35; const k = ease.inOut(clamp(t / 6)); cam(S, lerp(34, 22, k), [-4.9, 6.2, -19.5], [0, 4.6 * (1 - d) + 2.0, -32 + 8 * d]); L.handheld(S.stage.camera, t, 0.4); },
    overlay(g, t, info) { common(g, t, info, { capY: 1250 }); } },

  // 1:48 · animación final: la etiqueta de precio cae y se balancea — «VOTA EN LOS COMENTARIOS» — A / B — sígueme
  outro: { kind: '2d',
    draw(g, t, info) { g.fillStyle = '#07080c'; g.fillRect(0, 0, W, H); const r = rng(Math.floor(t * 24)); const cx = Z.SAFE.cx;
      const v = g.createRadialGradient(cx, 760, 50, cx, 760, 900); v.addColorStop(0, 'rgba(90,16,24,.55)'); v.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = v; g.fillRect(0, 0, W, H);
      for (let i = 0; i < 60; i++) { const x = (i * 97.3 + t * 18 * (1 + i % 3)) % W, y = (i * 211.7 - t * 30 * (1 + i % 2)) % H; g.fillStyle = `rgba(255,230,200,${0.05 + (i % 5) * 0.02})`; g.fillRect(x, (y + H) % H, 3, 3); }
      // la etiqueta: cae desde arriba en un hilo rojo y se balancea (péndulo amortiguado)
      const drop = ease.outBack(clamp(t / 0.7)); const sw = Math.sin(t * 3.1) * 0.32 * Math.exp(-t * 0.55); const py = 300;
      g.save(); g.translate(cx, py); g.rotate(sw); g.strokeStyle = '#c3121f'; g.lineWidth = 4; g.beginPath(); g.moveTo(0, -40); g.lineTo(0, 60 * drop); g.stroke(); g.translate(0, lerp(-700, 60, drop)); g.scale(1.1, 1.1);
      g.shadowColor = 'rgba(0,0,0,.7)'; g.shadowBlur = 40; g.fillStyle = '#f4efe2'; g.beginPath(); g.moveTo(0, 0); g.lineTo(170, 90); g.lineTo(170, 560); g.lineTo(-170, 560); g.lineTo(-170, 90); g.closePath(); g.fill(); g.shadowBlur = 0;
      g.fillStyle = '#07080c'; g.beginPath(); g.arc(0, 62, 18, 0, 7); g.fill();
      text(g, 'LA GUARDIA', 0, 150, { size: 40, font: FONTS.ui, weight: 900, color: '#16130e', spacing: 2 }); text(g, 'DE NOCHE', 0, 196, { size: 40, font: FONTS.ui, weight: 900, color: '#c3121f', spacing: 2 });
      g.fillStyle = '#16130e'; g.fillRect(-130, 226, 260, 3);
      text(g, 'PARTE', 0, 284, { size: 46, font: FONTS.ui, weight: 900, color: '#16130e', spacing: 8 }); const pk = 1 + 0.12 * Math.exp(-Math.max(0, t - 0.75) * 6) * (t > 0.75 ? 1 : 0); g.save(); g.translate(0, 390); g.scale(pk, pk); text(g, '3', 0, 0, { size: 170, font: FONTS.ui, weight: 900, color: '#16130e' }); g.restore();
      const rr = rng(21); let x = -120; while (x < 120) { const ww = 3 + Math.floor(rr() * 6); g.fillStyle = '#16130e'; g.fillRect(x, 470, ww, 56); x += ww + 3 + Math.floor(rr() * 4); }
      if (t > 1.25) { const k = ease.outBack(clamp((t - 1.25) / 0.3)); g.save(); g.translate(0, 455); g.rotate(-0.12); g.scale(2.2 - 1.2 * k, 2.2 - 1.2 * k); g.globalAlpha = clamp((t - 1.25) / 0.15) * 0.9; g.strokeStyle = '#c3121f'; g.lineWidth = 8; g.beginPath(); g.roundRect(-150, -42, 300, 84, 10); g.stroke();
        text(g, 'EN VOTACIÓN', 0, 3, { size: 44, font: FONTS.ui, weight: 900, color: '#c3121f', spacing: 3 }); g.restore(); }
      g.restore();
      // VOTA EN LOS COMENTARIOS (palabra clave en caja blanca)
      if (t > 1.6) { const k = ease.outBack(clamp((t - 1.6) / 0.35)); g.save(); g.translate(cx, 1100); g.scale(k, k); g.font = `900 78px "${FONTS.ui}"`; const vw = g.measureText('VOTA').width;
        g.fillStyle = '#fff'; g.beginPath(); g.roundRect(-vw / 2 - 22, -52, vw + 44, 100, 16); g.fill(); text(g, 'VOTA', 0, 0, { size: 78, font: FONTS.ui, weight: 900, color: '#07080c' });
        text(g, 'EN LOS COMENTARIOS', 0, 96, { size: 56, font: FONTS.ui, weight: 900, color: '#fff' }); g.restore(); }
      const chip = (y, col, L1, L2, t0) => { if (t < t0) return; const k = ease.outBack(clamp((t - t0) / 0.3)); g.save(); g.translate(cx, y); g.scale(k, k); g.fillStyle = 'rgba(16,18,26,.92)'; g.beginPath(); g.roundRect(-330, -42, 660, 84, 20); g.fill(); g.strokeStyle = col; g.lineWidth = 5; g.stroke();
        g.fillStyle = col; g.beginPath(); g.roundRect(-318, -32, 64, 64, 14); g.fill(); text(g, L1, -286, 2, { size: 44, font: FONTS.ui, weight: 900, color: '#fff' }); text(g, L2, 30, 2, { size: 34, font: FONTS.ui, weight: 900, color: '#fff' }); g.restore(); };
      chip(1300, '#2f7bff', 'A', 'TE VAS CON RAMÍREZ', 2.1); chip(1396, '#ff2e3e', 'B', 'CORRES A LA ENTRADA', 2.35);
      if (t > 2.8) { const b = Math.abs(Math.sin(t * 5)) * 14; g.save(); g.globalAlpha = clamp((t - 2.8) / 0.3); g.fillStyle = '#fff'; g.translate(cx, 1470 + b); g.beginPath(); g.moveTo(-26, -16); g.lineTo(26, -16); g.lineTo(0, 16); g.closePath(); g.fill(); g.restore();
        text(g, 'Sígueme para no perderte la Parte 3', cx, 1516, { size: 30, font: FONTS.ui, weight: 800, color: 'rgba(255,255,255,.75)', alpha: clamp((t - 2.9) / 0.3) }); }
      // glitch de entrada y fundido final
      if (t < 0.25) L.glitch(g, t, 1.4, 12); g.fillStyle = 'rgba(255,255,255,.03)'; for (let y = (t * 140) % 6; y < H; y += 6) g.fillRect(0, y, W, 2);
      const end = info.shot.end - info.shot.start; if (t > end - 0.45) { g.fillStyle = `rgba(0,0,0,${clamp((t - end + 0.45) / 0.45)})`; g.fillRect(0, 0, W, H); } },
    overlay(g, t, info) { L.look(g, t, { vig: 0.5, grain: 0.07 }); } },
};
// el motor sólo llama a overlay() en planos 3D: en los 2D lo encadenamos tras draw()
for (const d of Object.values(SC)) if (d.kind === '2d' && d.overlay) { const dr = d.draw, ov = d.overlay; d.draw = (g, t, info) => { dr(g, t, info); g.save(); ov(g, t, info); g.restore(); }; delete d.overlay; }
for (const shot of E.shots) { const def = SC[shot.params?.scene]; if (def) registerShot(shot.id, def); }
