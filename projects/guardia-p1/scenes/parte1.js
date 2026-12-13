// parte1.js — LA GUARDIA DE NOCHE · Parte 1 «Doce maniquíes» (≈ 115 s).
// Tiempos de voz y subtítulos: _edl.js (generado por edl.py con las voces alineadas palabra por palabra).
// Ganchos: detalle escondido s. 4 (maniquí con uniforme gira la cabeza), pila fija de 3 reglas, cámaras de seguridad con reloj,
// contador de maniquíes 12→13→14, iPhone con WhatsApp, foto con El Encargado, «ahora suena», tarjetas A/B, «¿LO HAS VISTO?».
import { E, registerShot, ease, clamp, lerp, text, FONTS, rng } from '/engine/core.js';
import * as L from '/series/la-circular/metro.js';
import * as G from '/series/la-guardia-de-noche/mall.js';
import { EDL } from './_edl.js';
const { W, H } = G;
let T;
const CL = EDL.clips;
const norm = (s) => s.toLowerCase().normalize('NFD').replace(/[^a-z0-9]/g, '');
// tiempo global de la n-ésima aparición de una palabra dentro de una frase (por índice de frase)
const wt = (ci, word, nth = 0, end = false) => { const ws = CL[ci].words.filter(w => norm(w.w) === norm(word)); const w = ws[Math.min(nth, ws.length - 1)]; return w ? (end ? w.e : w.s) : CL[ci].t; };
const clipsOf = (shot) => CL.map((c, i) => ({ ...c, i })).filter(c => c.shot === shot);
const RULE_T = [CL[6].t + 0.15, CL[7].t + 0.15, CL[8].t + 0.15];
const HID = [-7.9, 0, -4.8];                                    // el maniquí con uniforme en la vitrina (detalle del segundo 4)
const HID_T = 3.75;                                             // segundo global en que gira la cabeza

function base(K, o = {}) { T = K; G.use(K); const S = G.world({ exposure: 1.15, ambient: 0.5, ...o }); S.ram.visible = !!o.ram; return S; }
const cam = G.cam, at = G.at;
// overlays comunes: look suave (sin oscurecer de más), chip de parte, pila de reglas, subtítulos, marca de agua
function common(g, t, info, o = {}) {
  L.look(g, t, { vig: o.vig ?? 0.5, grain: o.grain ?? 0.06 }); L.partChip(g, 1);
  if (!o.noRules) G.rulesStack(g, info.globalT, RULE_T, { highlight: o.highlight });
  for (const c of clipsOf(info.shot.params.scene)) G.captionClip(g, info.globalT, c, { y: o.capY });
  G.watermark(g);
}
const mallShop = (S, side, k, fl = 0) => S.mall.userData.shops.find(s => s.s === side && s.k === k && s.floorN === fl);
// pone el maniquí con uniforme en la vitrina izquierda (k=1)
function hiddenMannequin(S) { const sh = mallShop(S, -1, 1, 0); const old = sh.mqs[1]; old.visible = false; const mq = G.mannequin({ uniform: true }); mq.position.copy(old.position); mq.rotation.y = Math.PI / 2; sh.g.add(mq);
  const sp = new T.THREE.PointLight('#ffe2b8', 1.6, 2.6, 1.5); sp.position.set(old.position.x + 0.6, 2.3, old.position.z); sh.g.add(sp); return mq; }
// cámara del pasillo del plano 1 (se reutiliza en el «¿lo has visto?»)
const s01cam = (S, t) => { const k = ease.inOut(clamp(t / 6.3)); const zc = lerp(4.6, -1.6, k); return cam(S, 50, [lerp(0.9, 0.3, k), lerp(1.75, 1.62, k), zc], [-7, 1.45, zc - lerp(7.5, 5.5, k)]); };
// iPhone en primera persona con mangas del uniforme
function povPhone(S) { const { THREE } = T; const ph = L.iphone(); ph.position.set(0, -0.03, -0.27); ph.rotation.x = -0.1; S.stage.camera.add(ph);
  const skin = T.mat('#b98a6c', { flat: true }), sleeve = T.mat(G.UNIFORM, { flat: true });
  for (const s of [-1, 1]) { const hd = T.box(0.016, 0.06, 0.022, skin, s * 0.044, -0.035, -0.008); hd.rotation.z = s * 0.12; ph.add(hd); const th = T.box(0.012, 0.036, 0.012, skin, s * 0.034, -0.006, 0.007); th.rotation.z = -s * 0.5; ph.add(th);
    const sl = T.box(0.05, 0.16, 0.05, sleeve, s * 0.07, -0.15, -0.03); sl.rotation.z = s * 0.35; ph.add(sl); }
  const fill = new THREE.PointLight('#c8d6ff', 0.06, 0.5, 2); fill.position.set(0, 0.05, 0.12); ph.add(fill); return ph; }
// chat de WhatsApp con la hermana: foto enviada «desde tu celular» + su mensaje
function sisChat(c, w, h, t, o) { const WA = L.WA; L.drawWA(c, w, h, t, { name: 'Hermana', status: 'en línea', time: '01:08', batt: 41, msgs: [], avatar: '#b05a7a' });
  c.fillStyle = WA.bg; c.fillRect(0, 230, w, h - 340);
  let y = 250; if (t >= o.photoAt) { const k = ease.outBack(clamp((t - o.photoAt) / 0.3)); const bw = 250, bh = 320, x = w - 20 - bw; c.save(); c.translate(x + bw, y); c.scale(k, k); c.translate(-(x + bw), -y);
    c.fillStyle = WA.outBub; c.beginPath(); c.roundRect(x, y, bw, bh, 16); c.fill(); const gr = c.createLinearGradient(0, y, 0, y + bh); gr.addColorStop(0, '#3a4660'); gr.addColorStop(1, '#10141c'); c.fillStyle = gr; c.beginPath(); c.roundRect(x + 6, y + 6, bw - 12, bh - 40, 12); c.fill();
    for (let i = 0; i < 3; i++) { c.fillStyle = 'rgba(160,200,255,.5)'; c.fillRect(x + 30 + i * 66, y + 60, 56, 34); }
    c.fillStyle = '#0b0d12'; c.beginPath(); c.arc(x + 110, y + 170, 26, 0, 7); c.fill(); c.fillRect(x + 76, y + 196, 70, 90);
    c.fillStyle = '#dedad0'; c.beginPath(); c.ellipse(x + 190, y + 78, 15, 19, 0, 0, 7); c.fill(); c.fillStyle = '#4a4d55'; c.fillRect(x + 172, y + 100, 38, 180); c.fillStyle = '#f4efe2'; c.fillRect(x + 184, y + 86, 12, 18);
    c.fillStyle = 'rgba(233,237,239,.65)'; c.font = '500 15px sans-serif'; c.textAlign = 'right'; c.fillText('01:07', x + bw - 40, y + bh - 12); c.fillStyle = WA.tick; c.fillText('✓✓', x + bw - 12, y + bh - 12); c.restore(); y += bh + 14; }
  if (t >= o.msgAt) { const txt = ['¿Quién es el que está', 'detrás de ti en la foto', 'que me acabas de mandar?']; const k = ease.outBack(clamp((t - o.msgAt) / 0.3)); const bw = 330, bh = 22 + txt.length * 32; c.save(); c.translate(20, y); c.scale(k, k); c.translate(-20, -y);
    c.fillStyle = WA.inBub; c.beginPath(); c.roundRect(20, y, bw, bh, 16); c.fill(); c.fillStyle = WA.text; c.font = '500 25px sans-serif'; c.textAlign = 'left'; txt.forEach((l, i) => c.fillText(l, 38, y + 38 + i * 32));
    c.fillStyle = 'rgba(233,237,239,.6)'; c.font = '500 15px sans-serif'; c.textAlign = 'right'; c.fillText('01:08', 20 + bw - 14, y + bh - 10); c.restore(); }
}
// pinta monitores de la sala (y uno apagado con el reflejo de algo alto detrás)
function monitors(S, t, o = {}) { G.paintMonitors(S.room, t, o); if (o.reflect) { const mo = S.room.userData.mons[5]; const c = mo.c.getContext('2d'); c.fillStyle = '#07080a'; c.fillRect(0, 0, 320, 180); c.fillStyle = 'rgba(255,255,255,.05)'; c.fillRect(0, 0, 320, 180);
  c.fillStyle = '#777'; c.font = '700 14px monospace'; c.fillText('CAM 09 · SIN SEÑAL', 8, 20);
  c.fillStyle = `rgba(150,160,180,${o.reflect})`; c.beginPath(); c.ellipse(205, 55, 12, 16, 0, 0, 7); c.fill(); c.fillRect(190, 72, 30, 108); c.fillStyle = `rgba(240,235,220,${o.reflect * 1.6})`; c.fillRect(201, 52, 8, 12);
  c.fillStyle = `rgba(120,130,150,${o.reflect * 0.9})`; c.beginPath(); c.ellipse(110, 120, 22, 26, 0, 0, 7); c.fill(); c.fillRect(80, 145, 60, 40); mo.tx.needsUpdate = true; } }

const SC = {
  // 0:00 · gancho: pasillo de noche — DETALLE ESCONDIDO: el maniquí con uniforme gira la cabeza (s. 3,75–4,6)
  pasillo: { kind: '3d', init: (K) => { const S = base(K, { sets: ['mall'] }); S.hid = hiddenMannequin(S); return S; },
    draw(S, t, info) { S.dust.update(t); const gt = info.globalT; S.hid.neck.rotation.y = -1.25 * ease.inOut(clamp((gt - HID_T) / 0.5)) * (gt < 5.2 ? 1 : 1); s01cam(S, t); L.handheld(S.stage.camera, t, 0.6); },
    overlay(g, t, info) { common(g, t, info); if (t < 0.35) { g.fillStyle = `rgba(0,0,0,${1 - t / 0.35})`; g.fillRect(0, 0, W, H); } } },

  // 0:06 · diez de la noche: bajan las cortinas metálicas en cadena
  cortinas: { kind: '3d', init: (K) => base(K, { sets: ['mall'] }),
    draw(S, t, info) { const sh = S.mall.userData.shops; sh.forEach((s, i) => { const d = s.floorN === 0 ? (s.k * 0.32 + (s.s > 0 ? 0.12 : 0)) : 0.2 + s.k * 0.32; s.g.children.find(c => c.set)?.set(ease.inOut(clamp((t - 0.9 - d) / 0.9))); });
      S.mall.userData.entShutter.set(0.55); S.dust.update(t); const k = ease.inOut(clamp(t / 4.3)); cam(S, 48, [lerp(-1.2, -0.8, k), lerp(2.2, 2.0, k), lerp(4, 1.5, k)], [3.5, 1.4, lerp(-16, -18, k)]); L.handheld(S.stage.camera, t, 0.5); },
    overlay(g, t, info) { common(g, t, info); const k = ease.outBack(clamp(t / 0.35)); g.save(); g.translate(W / 2, 1380); g.scale(k, k); g.fillStyle = 'rgba(10,12,18,.8)'; g.beginPath(); g.roundRect(-190, -80, 380, 160, 24); g.fill();
      text(g, '22:00', 0, 4, { size: 110, font: 'monospace', weight: 900, color: '#ff4a3a', glow: 18, glowColor: '#ff2a2a' }); g.restore(); } },

  // 0:10 · Ramírez: sesenta años, treinta haciendo este turno
  ramirez: { kind: '3d', init: (K) => { const S = base(K, { ram: true, sets: ['room'] }); S.ram.position.set(...at('room', 0.9, 0, -0.3)); S.ram.rotation.y = -1.9; return S; },
    draw(S, t) { monitors(S, t, { clock: '22:04:' + String(Math.floor(30 + t)).padStart(2, '0') }); const k = ease.inOut(clamp(t / 4.2)); S.ram.rotation.y = lerp(-1.9, -0.75, ease.inOut(clamp((t - 0.4) / 1.2))); S.ram.neck.rotation.y = 0.15;
      cam(S, lerp(44, 36, k), at('room', -0.55, 1.62, lerp(1.1, 0.8, k)), at('room', 0.8, 1.55, -0.35)); L.handheld(S.stage.camera, t, 0.6); },
    overlay(g, t, info) { common(g, t, info); G.nameCard(g, t - 0.9, 'RAMÍREZ', '60 años · 30 en este turno'); } },

  // 0:15 · el radio se enciende solo + «Central… tres reglas»
  radio: { kind: '3d', init: (K) => base(K, { sets: ['room'] }),
    draw(S, t, info) { const gt = info.globalT; monitors(S, t, { clock: '22:05:' + String(Math.floor(t)).padStart(2, '0') }); const on = gt > CL[4].t + 1.0 && gt < CL[5].t + CL[5].d + 0.1; S.room.userData.wk.set(on && Math.sin(gt * 40) > -0.6);
      const k = ease.inOut(clamp(t / 9.5)); cam(S, lerp(46, 30, k), at('room', lerp(1.05, 0.95, k), lerp(1.12, 1.02, k), lerp(-0.45, -0.65, k)), at('room', 0.55, 0.88, -1.25)); L.handheld(S.stage.camera, t, 0.4); },
    overlay(g, t, info) { const gt = info.globalT, on = gt > CL[4].t + 1.0 && gt < CL[5].t + CL[5].d + 0.1; common(g, t, info);
      const gl = (gt > CL[4].t + 0.9 && gt < CL[4].t + 1.4 ? 1 : 0) + (on && Math.sin(gt * 5) > 0.93 ? 0.5 : 0); L.glitch(g, gt, gl, 4); if (gt > CL[4].t + 0.9) G.radioBar(g, gt, on); } },

  // 0:24 · regla 1 — cámara 7: se cuentan los doce maniquíes uno a uno
  regla1: { kind: '3d', init: (K) => base(K, { sets: ['store'] }),
    draw(S, t) { cam(S, 76, at('store', 2.6, 2.85, 3.7), at('store', -1.9, 0.6, -0.4)); },
    overlay(g, t, info, S) { const gt = info.globalT; G.cctv(g, gt, 'CAM 07 · MODA LUNA', '22:06:' + String(Math.floor(10 + t)).padStart(2, '0')); common(g, t, info);
      const t0 = wt(6, 'cuenta'), t1 = wt(6, 'doce', 0, true); S.store.userData.mqs.forEach((mq, i) => { const ti = lerp(t0, t1, i / 11); if (gt < ti) return; const p = mq.getWorldPosition(new T.THREE.Vector3()); const [x, y] = L.toScreen(S.stage.camera, p.x, p.y + 2.05, p.z);
        const k = ease.outBack(clamp((gt - ti) / 0.25)); g.save(); g.translate(x, y); g.scale(k, k); g.fillStyle = 'rgba(255,255,255,.95)'; g.beginPath(); g.arc(0, 0, 30, 0, 7); g.fill(); text(g, String(i + 1), 0, 2, { size: 34, font: FONTS.ui, weight: 900, color: '#c8102e' }); g.restore(); }); } },

  // 0:31 · regla 2 — los altavoces del techo
  regla2: { kind: '3d', init: (K) => base(K, { sets: ['mall'] }),
    draw(S, t) { S.dust.update(t); const k = ease.inOut(clamp(t / 5.3)); cam(S, lerp(50, 34, k), [lerp(-3.6, -4.3, k), lerp(2.1, 2.6, k), lerp(2.6, 1.6, k)], [-5.8, 4.2, 0]); L.handheld(S.stage.camera, t, 0.5); },
    overlay(g, t, info) { common(g, t, info); } },

  // 0:37 · regla 3 — la entrada: cortina a medio bajar, el estacionamiento afuera
  regla3: { kind: '3d', init: (K) => base(K, { sets: ['mall'], fog: [30, 90] }),
    draw(S, t) { S.dust.update(t); const k = ease.inOut(clamp(t / 6.8)); cam(S, lerp(52, 40, k), [lerp(0.8, 0.4, k), 1.55, lerp(-3, 0.5, k)], [0, 1.6, 12]); L.handheld(S.stage.camera, t, 0.5); },
    overlay(g, t, info) { common(g, t, info); } },

  // 0:44 · Ramírez te pasa un café
  cafe: { kind: '3d', init: (K) => { const S = base(K, { ram: true, sets: ['room'] }); S.ram.position.set(...at('room', 0.75, 0, -0.35)); S.ram.rotation.y = -1.0; const c = G.cup(); c.position.set(0, -0.36, 0.04); S.ram.arms[1].el.add(c); S.cup = c; S.room.userData.cup.visible = false; return S; },
    draw(S, t) { monitors(S, t, { clock: '22:31:' + String(Math.floor(t)).padStart(2, '0') }); const r = ease.inOut(clamp(t / 1.0)); const A = S.ram.arms[1]; A.sh.rotation.x = lerp(0, -1.2, r); A.el.rotation.x = lerp(-0.1, -0.3, r); S.ram.neck.rotation.y = 0.1;
      const k = ease.inOut(clamp(t / 2.9)); cam(S, 46, at('room', lerp(-1.25, -1.1, k), 1.3, lerp(1.05, 0.9, k)), at('room', 0.45, 1.25, -0.4)); L.handheld(S.stage.camera, t, 0.7); },
    overlay(g, t, info) { common(g, t, info); } },
  cafe2: { kind: '3d', init: (K) => { const S = base(K, { ram: true, sets: ['room'] }); S.ram.position.set(...at('room', 0.75, 0, -0.35)); S.ram.rotation.y = -0.98; return S; },
    draw(S, t) { monitors(S, t, { clock: '22:31:' + String(Math.floor(3 + t)).padStart(2, '0') }); const k = ease.inOut(clamp(t / 4.7)); S.ram.neck.rotation.x = -0.05; S.ram.head.rotation.z = Math.sin(t * 1.4) * 0.03;
      cam(S, lerp(36, 28, k), at('room', -0.3, 1.72, 0.62), at('room', 0.72, 1.7, -0.32)); L.handheld(S.stage.camera, t, 0.5); },
    overlay(g, t, info) { common(g, t, info, { capY: 1520 }); } },

  // 0:51 · conteo en la cámara 7: 12 · 12 · 13 (el reloj salta)
  conteo: { kind: '3d', init: (K) => base(K, { sets: ['store'] }),
    draw(S, t, info) { S.store.userData.m13.visible = info.globalT > wt(11, '13') - 0.05; cam(S, 76, at('store', 2.6, 2.85, 3.7), at('store', -1.9, 0.6, -0.4)); },
    overlay(g, t, info) { const gt = info.globalT; const a = wt(11, '11'), b = wt(11, '12', 1), c = wt(11, 'una'), d = wt(11, '13');
      const clock = gt < b - 0.1 ? '23:00:04' : gt < c - 0.1 ? '00:30:11' : '01:00:0' + Math.min(9, Math.floor((gt - c) * 2)); G.cctv(g, gt, 'CAM 07 · MODA LUNA', clock); common(g, t, info);
      for (const x of [b, c]) if (gt > x - 0.12 && gt < x + 0.08) L.glitch(g, gt, 1, 7);
      const n = gt < d ? 12 : 13; L.counter(g, t, 'MANIQUÍES EN CAM 07', n, { bumpAt: gt < b ? a - CL[11].t + 0.1 : gt < d ? (gt < c ? b : c) - CL[11].t : d - CL[11].t, y: 1180 }); } },

  // 0:57 · el que sobra mira a la pared (zoom digital + círculo)
  sobra: { kind: '3d', init: (K) => { const S = base(K, { sets: ['store'] }); S.store.userData.m13.visible = true; return S; },
    draw(S, t) { const k = ease.inOut(clamp(t / 0.6)); cam(S, lerp(76, 26, k), at('store', 2.6, 2.85, 3.7), at('store', lerp(-1.9, -3.9, k), lerp(0.6, 1.25, k), lerp(-0.4, 0.8, k))); },
    overlay(g, t, info, S) { G.cctv(g, info.globalT, 'CAM 07 · ZOOM x4', '01:00:21'); common(g, t, info); if (t > 0.6) { const [x, y] = L.toScreen(S.stage.camera, ...at('store', -4.0, 1.35, 0.8)); L.redCircle(g, t - 0.6, x, y, 230); } } },

  // 0:59 · Ramírez agarra la linterna: «Tú no te muevas de aquí»
  linterna: { kind: '3d', init: (K) => { const S = base(K, { ram: true, sets: ['room'] }); S.ram.position.set(...at('room', 0.35, 0, 1.2)); S.ram.rotation.y = Math.PI * 0.95; const f = G.flashlight(); f.position.set(0, -0.33, 0.06); f.rotation.x = 0.4; S.ram.arms[1].el.add(f); S.fl = f; return S; },
    draw(S, t, info) { monitors(S, t, { clock: '01:00:' + String(Math.floor(30 + t)).padStart(2, '0'), count: 13 }); const gt = info.globalT; S.fl.set(gt > wt(13, 'linterna') ? 1 : 0); const A = S.ram.arms[1]; A.sh.rotation.x = -0.5; A.el.rotation.x = -0.6;
      const sp = gt > CL[14].t - 0.2; S.ram.rotation.y = lerp(Math.PI * 0.95, Math.PI * 0.78, ease.inOut(clamp((gt - CL[14].t + 0.4) / 0.5))); S.ram.neck.rotation.x = sp ? 0.05 : 0.25;
      const k = ease.inOut(clamp(t / 4.3)); cam(S, lerp(48, 40, k), at('room', -1.0, 1.4, -1.0), at('room', 0.35, lerp(1.3, 1.6, k), 1.2)); L.handheld(S.stage.camera, t, 0.7); },
    overlay(g, t, info) { common(g, t, info, { capY: info.globalT > CL[14].t - 0.1 ? 1520 : undefined }); } },

  // 1:04 · cámara 7: lo ves llegar, le toca el hombro… y la imagen se congela
  cam7: { kind: '3d', init: (K) => { const S = base(K, { ram: true, sets: ['store'] }); S.store.userData.m13.visible = true; const f = G.flashlight(); f.position.set(0, -0.33, 0.06); f.rotation.x = 0.35; S.ram.arms[1].el.add(f); f.set(1); S.ram.position.set(...at('store', 3.2, 0, 2.6)); return S; },
    draw(S, t, info) { const gt = info.globalT, fz = wt(15, 'congela'); const tt = Math.min(gt, fz) - CL[15].t; const R = S.ram;
      const w = ease.inOut(clamp(tt / 2.3)); const p = w < 0.75 ? [lerp(3.2, -3.0, w / 0.75), lerp(2.6, 2.4, w / 0.75)] : [lerp(-3.0, -3.35, (w - 0.75) / 0.25), lerp(2.4, 1.05, (w - 0.75) / 0.25)]; R.position.set(...at('store', p[0], 0, p[1]));
      R.rotation.y = w < 0.75 ? -Math.PI / 2 : lerp(-2.89, -1.94, clamp((tt - 2.3) / 0.4)); const step = w > 0 && w < 1 ? Math.sin(tt * 7) : 0; R.lgs[0].hp.rotation.x = step * 0.4; R.lgs[1].hp.rotation.x = -step * 0.4; R.position.y = Math.abs(step) * 0.02;
      const touch = ease.inOut(clamp((Math.min(gt, fz) - wt(15, 'hombro') + 0.3) / 0.5)); R.arms[0].sh.rotation.x = -1.3 * touch; R.arms[1].sh.rotation.x = -0.6;
      cam(S, 76, at('store', 2.6, 2.85, 3.7), at('store', -1.9, 0.6, -0.4)); },
    overlay(g, t, info) { const gt = info.globalT, fz = wt(15, 'congela'); const frozen = gt > fz; G.cctv(g, frozen ? fz : gt, 'CAM 07 · MODA LUNA', frozen ? '01:03:47' : '01:03:' + String(Math.floor(40 + (gt - CL[15].t) * 1.4)).padStart(2, '0')); common(g, t, info);
      if (frozen) { L.glitch(g, gt, 0.35, 9); g.fillStyle = 'rgba(0,0,0,.35)'; g.fillRect(0, 0, W, H); g.fillStyle = '#fff'; g.fillRect(W / 2 - 60, 1100, 40, 130); g.fillRect(W / 2 + 20, 1100, 40, 130); text(g, 'IMAGEN CONGELADA', W / 2, 1300, { size: 46, font: 'monospace', weight: 900, color: '#fff' }); } } },

  // 1:10 · vuelve la imagen: catorce maniquíes… y uno con uniforme de guardia
  catorce: { kind: '3d', init: (K) => { const S = base(K, { sets: ['store'] }); const u = S.store.userData; u.m13.visible = true; u.m14.visible = true; return S; },
    draw(S, t) { const k = ease.inOut(clamp((t - 3.4) / 0.8)); cam(S, lerp(76, 34, k), at('store', 2.6, 2.85, 3.7), at('store', lerp(-1.9, -3.5, k), lerp(0.6, 1.2, k), lerp(-0.4, 0.95, k))); },
    overlay(g, t, info, S) { const gt = info.globalT; G.cctv(g, gt, 'CAM 07 · MODA LUNA', '01:04:' + String(Math.floor(2 + t)).padStart(2, '0')); if (t < 0.45) L.glitch(g, gt, 1.2, 3); common(g, t, info);
      const d = wt(16, 'hay', 0) - CL[16].t; L.counter(g, t, 'MANIQUÍES EN CAM 07', t < d + 0.5 ? 13 : 14, { bumpAt: d + 0.5, y: 1180 });
      if (gt > wt(16, 'uniforme') - 0.3) { const [x, y] = L.toScreen(S.stage.camera, ...at('store', -3.35, 1.4, 1.05)); L.redCircle(g, gt - wt(16, 'uniforme') + 0.3, x, y, 170); } } },

  // 1:16 · te vibra el celular: la hermana y «la foto que me acabas de mandar»
  celular: { kind: '3d', init: (K) => { const S = base(K, { sets: ['room'] }); S.ph = povPhone(S); return S; },
    draw(S, t, info) { const gt = info.globalT; monitors(S, t, { clock: '01:08:' + String(Math.floor(t)).padStart(2, '0'), count: 14 }); cam(S, 55, at('room', 0, 1.25, -0.3), at('room', 0.1, 0.6, -1.4)); L.handheld(S.stage.camera, t, 0.6);
      const buzz = t < 0.9 ? Math.sin(t * 90) * 0.003 : 0; S.ph.position.x = buzz; S.ph.position.y = -0.03 + (1 - ease.out(clamp(t / 0.45))) * -0.08; const lockEnd = wt(17, 'hermana', 0, true);
      S.ph.paint((c, w, h) => gt < lockEnd ? L.drawLock(c, w, h, t, { time: '01:08', batt: 41, date: 'sábado, 14 de diciembre', notes: [{ at: 0.25, from: 'Hermana', text: '¿Quién es el que está detrás de ti…?' }] }) : sisChat(c, w, h, gt, { photoAt: lockEnd, msgAt: wt(17, 'quién') })); },
    overlay(g, t, info) { common(g, t, info, { capY: 1560, vig: 0.6 }); } },

  // 1:21 · la foto (visor de WhatsApp): tú de espaldas… y detrás, El Encargado con la etiqueta de precio
  foto: { kind: '3d', init: (K) => { const S = base(K, { sets: ['room'], tubeLight: 1.2, monLight: 2.2 }); const { THREE } = T;
      S.ram.visible = false; S.you.visible = true; S.you.position.set(...at('room', 0, 0, -0.62)); S.you.rotation.y = Math.PI; S.you.neck.rotation.x = 0.1;
      S.enc.visible = true; S.enc.position.set(...at('room', 0.32, 0, 0.5)); S.enc.rotation.y = Math.PI + 0.25; S.enc.neck.rotation.x = 0.35; S.enc.upper.rotation.x = 0.12; S.enc.faceLight.intensity = 0.45;
      const flash = new THREE.PointLight('#f4f6ff', 3.5, 5, 1.6); flash.position.set(...at('room', -0.1, 1.8, 1.75)); S.stage.add(flash); return S; },
    draw(S, t, info) { const gt = info.globalT; monitors(S, 0.2, { clock: '01:07:02', count: 14 }); const tr = wt(18, 'detrás'), tag = wt(18, 'precio');
      const k = ease.inOut(clamp((gt - tr + 0.2) / 1.6)), k2 = ease.inOut(clamp((gt - tag + 0.6) / 1.4)); const z0 = ease.inOut(clamp(t / 4));
      cam(S, lerp(lerp(66, 56, z0), 30, k) - 12 * k2, at('room', lerp(-0.15, 0.0, k), lerp(1.75, 1.9, k), lerp(1.95, 1.7, k)), at('room', lerp(0.05, 0.3, k), lerp(1.45, 2.05 - 0.08 * k2, k), lerp(-1.3, 0.35, k)));
      S.enc.tag.rotation.z = Math.sin(gt * 1.3) * 0.08; },
    overlay(g, t, info) { L.look(g, t, { vig: 0.45, grain: 0.07 }); const WA = L.WA; const top = 250, bot = 1690; g.fillStyle = '#000'; g.fillRect(0, 0, W, top); g.fillRect(0, bot, W, H - bot);
      g.strokeStyle = '#fff'; g.lineWidth = 6; g.beginPath(); g.moveTo(80, 150); g.lineTo(55, 175); g.lineTo(80, 200); g.stroke(); text(g, 'Tú', 120, 158, { size: 44, font: FONTS.ui, weight: 900, color: '#fff', align: 'left' }); text(g, 'hoy, 01:07', 120, 205, { size: 30, font: FONTS.ui, weight: 600, color: WA.grey, align: 'left' });
      g.fillStyle = WA.bar; g.beginPath(); g.roundRect(40, bot + 60, W - 200, 96, 48); g.fill(); text(g, 'Responder', 100, bot + 110, { size: 34, font: FONTS.ui, weight: 600, color: WA.grey, align: 'left' }); g.fillStyle = WA.green; g.beginPath(); g.arc(W - 90, bot + 108, 48, 0, 7); g.fill();
      L.partChip(g, 1); for (const c of clipsOf('foto')) G.captionClip(g, info.globalT, c, { y: 560 }); G.watermark(g);
      const gt = info.globalT; if (gt > wt(18, 'precio') - 0.1) { const pulse = 0.5 + 0.5 * Math.sin(gt * 9); g.fillStyle = `rgba(160,0,0,${0.12 * pulse})`; g.fillRect(0, top, W, bot - top); } } },

  // 1:34 · empieza a sonar la música ambiental (regla 2 parpadea)
  musica: { kind: '3d', init: (K) => base(K, { sets: ['mall'], deckLight: 2.4 }),
    draw(S, t) { S.dust.update(t); const k = ease.inOut(clamp(t / 4)); cam(S, lerp(56, 46, k), [lerp(-2.0, -2.6, k), lerp(1.7, 2.2, k), lerp(4, 2.5, k)], [-5.8, lerp(3.2, 4.0, k), -6]); L.handheld(S.stage.camera, t, 0.5);
      S.mall.userData.lamps.forEach((l, i) => { const f = Math.sin(t * 23 + i) * Math.sin(t * 7.1 + i * 2) > 0.2 ? 0.35 : 1; l.pl.intensity = 5 * f; l.b.material.emissiveIntensity = 2.5 * f; }); },
    overlay(g, t, info) { const gt = info.globalT; common(g, t, info, { highlight: gt > wt(19, 'música') - 0.2 ? 1 : undefined });
      const st = wt(19, 'música') - CL[19].t; G.nowPlaying(g, t - st, { elapsed: Math.max(0, t - st), y: 1430 });
      for (let i = 0; i < 5; i++) { const k = ((t * 0.5 + i * 0.21) % 1); if (t < st) break; const x = 200 + i * 170 + Math.sin(t * 2 + i) * 30, y = 1150 - k * 500; g.save(); g.globalAlpha = Math.sin(k * Math.PI) * 0.8; g.fillStyle = '#fff'; g.beginPath(); g.ellipse(x, y, 20, 14, -0.4, 0, 7); g.fill(); g.fillRect(x + 14, y - 70, 6, 70); g.fillRect(x + 14, y - 70, 34, 8); g.restore(); } } },

  // 1:38 · la canción dura tres minutos — mirando las cámaras, sin moverte (en el monitor apagado se refleja algo alto)
  cancion: { kind: '3d', init: (K) => base(K, { sets: ['room'] }),
    draw(S, t) { monitors(S, t, { clock: '01:08:' + String(Math.floor(40 + t)).padStart(2, '0'), count: 14, reflect: 0.16 + 0.1 * ease.inOut(clamp(t / 2)) }); const k = ease.inOut(clamp(t / 2.4)); cam(S, lerp(44, 36, k), at('room', 0, 1.27, -0.45), at('room', lerp(0.3, 1.05, k), lerp(1.6, 1.34, k), -1.9)); L.handheld(S.stage.camera, t, 0.35); },
    overlay(g, t, info) { const gt = info.globalT; common(g, t, info, { highlight: 1 }); G.nowPlaying(g, 10, { elapsed: gt - wt(19, 'música'), y: 1430 }); } },

  // 1:40 · ¿qué haces? — tarjetas A/B
  dilema: { kind: '3d', init: (K) => base(K, { sets: ['room'] }),
    draw(S, t) { monitors(S, t, { clock: '01:08:4' + Math.min(9, Math.floor(t)), count: 14, reflect: 0.25 }); cam(S, 40, at('room', 0, 1.27, -0.45), at('room', 1.0, 1.36, -1.9)); L.handheld(S.stage.camera, t, 0.3); },
    overlay(g, t, info) { L.look(g, t, { vig: 0.6, grain: 0.06 }); L.partChip(g, 1);
      const turn = (gg) => { gg.strokeStyle = '#fff'; gg.lineWidth = 16; gg.lineCap = 'round'; gg.beginPath(); gg.arc(110, 40, 80, -2.4, 1.8); gg.stroke(); gg.fillStyle = '#fff'; gg.beginPath(); gg.moveTo(52, 140); gg.lineTo(110, 160); gg.lineTo(72, 100); gg.fill(); };
      const still = (gg) => { gg.fillStyle = '#fff'; gg.beginPath(); gg.arc(110, -40, 34, 0, 7); gg.fill(); gg.beginPath(); gg.roundRect(76, 0, 68, 140, 18); gg.fill(); gg.strokeStyle = '#ff2e3e'; gg.lineWidth = 12; gg.beginPath(); gg.arc(110, 40, 110, 0, 7); gg.stroke(); };
      L.abCards(g, t, ['TE DAS LA VUELTA', 'Rompes la regla 2', turn], ['TE QUEDAS QUIETO', 'Con eso a tu espalda…', still], { timer: 5.4 });
      G.watermark(g); } },

  // 1:46 · cierre: detrás de ti, el guante blanco se acerca a tu hombro
  cierre: { kind: '3d', init: (K) => { const S = base(K, { sets: ['room'] }); S.ram.visible = false; S.you.visible = true; S.you.position.set(...at('room', 0, 0, -0.62)); S.you.rotation.y = Math.PI;
      S.enc.visible = true; S.enc.position.set(...at('room', 0.38, 0, 0.32)); S.enc.rotation.y = Math.PI + 0.3; S.enc.neck.rotation.x = 0.45; S.enc.upper.rotation.x = 0.18; S.enc.faceLight.intensity = 1.4; return S; },
    draw(S, t) { monitors(S, t, { clock: '01:08:5' + Math.min(9, Math.floor(t)), count: 14 }); const r = ease.inOut(clamp(t / 4)); S.enc.arms[1].sh.rotation.x = lerp(-0.2, -0.95, r); S.enc.arms[1].el.rotation.x = lerp(-0.1, -0.5, r); S.enc.tag.rotation.z = Math.sin(t * 1.3) * 0.1;
      const k = ease.inOut(clamp(t / 4.2)); cam(S, lerp(54, 44, k), at('room', lerp(-1.3, -1.15, k), lerp(1.05, 1.1, k), lerp(-1.0, -0.85, k)), at('room', 0.3, lerp(1.6, 2.05, k), 0.25)); L.handheld(S.stage.camera, t, 0.4); },
    overlay(g, t, info) { common(g, t, info); } },

  // 1:51 · ¿LO HAS VISTO? — repetición del segundo 4 + sígueme
  replay: { kind: '3d', init: (K) => { const S = base(K, { sets: ['mall'] }); S.hid = hiddenMannequin(S); return S; },
    draw(S, t) { S.hid.neck.rotation.y = -1.25 * ease.inOut(clamp((t - 0.6) / 0.6)); const c = s01cam(S, HID_T + 0.2); const k = ease.inOut(clamp(t / 1.1)); const p = c.position.clone(); const tgt = new T.THREE.Vector3(HID[0], 1.75, HID[2]);
      c.fov = lerp(52, 14, k); c.updateProjectionMatrix(); const z0 = c.position.z; c.lookAt(lerp(-7, tgt.x, k), lerp(1.45, tgt.y, k), lerp(z0 - 6, tgt.z, k)); c.position.copy(p); },
    overlay(g, t, info) { L.look(g, t, { vig: 0.6 }); L.partChip(g, 1); G.rulesStack(g, info.globalT, RULE_T); g.fillStyle = 'rgba(255,255,255,.04)'; for (let y = 0; y < H; y += 5) g.fillRect(0, y, W, 2);
      text(g, '¿LO HAS VISTO?', W / 2, 400, { size: 100, font: FONTS.ui, weight: 900, color: '#fff', spacing: 3, alpha: clamp(t / 0.3) });
      g.save(); g.globalAlpha = clamp(t / 0.3); g.fillStyle = '#ff2e3e'; g.beginPath(); g.roundRect(W / 2 - 150, 480, 300, 64, 14); g.fill(); text(g, '◀◀  SEGUNDO 4', W / 2, 513, { size: 34, font: FONTS.ui, weight: 900, color: '#fff' }); g.restore();
      if (t > 1.1) L.redCircle(g, t - 1.1, W / 2, 870, 250);
      if (t > 2.0) { const k = ease.outBack(clamp((t - 2.0) / 0.4)); g.save(); g.translate(W / 2, 1560); g.scale(k, k); g.fillStyle = '#fff'; g.beginPath(); g.roundRect(-380, -70, 760, 140, 70); g.fill(); text(g, 'SÍGUEME PARA LA PARTE 2', 0, 2, { size: 46, font: FONTS.ui, weight: 900, color: '#0b0d12' }); g.restore(); }
      G.watermark(g); } },
};
for (const shot of E.shots) { const def = SC[shot.params?.scene]; if (def) registerShot(shot.id, def); }
