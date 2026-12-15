// parte3.js — LA GUARDIA DE NOCHE · Parte 3 «El almacén» (gana la B: corriste a la entrada).
// Tiempos de voz y subtítulos: _edl.js (edl.py). Todo texto dentro de la zona segura (series/safe.js).
// Ganchos: detalle escondido en el s. 4 (caja «RAMÍREZ · 1994 · DEVUELTO» junto a la puerta), cajas con nombre y fecha,
// uniforme «VENDIDO», la caja con TU nombre, la silueta de Ramírez con el cigarro, la vitrina de 13, El Encargado,
// cuenta atrás 01:20:00, WhatsApp «escribiendo…», CAM 02 con contador de metros 20 → 12 → 5, botón de la cortina,
// golpes en la cortina, tarjetas A/B y animación final «VOTA EN LOS COMENTARIOS» (Parte 4 · el final).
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
const T_RES = 0;                                // la etiqueta fija «RESERVADO 05:00» sigue desde la Parte 2
const T_CD = CL[9].t;                           // «Son las tres y cuarenta» → cuenta atrás desde 01:20:00
const cam = G.cam, at = G.at, b2 = B.at2;
const DOOR_T = wt(0, 'misma') - 0.15;           // corte del pasillo a la puerta de la bodega

function base(K, o = {}) { T = K; G.use(K); B.use(K); const S = G.world({ exposure: 1.12, ambient: 0.45, sets: o.sets ?? [], ...o }); S.ram.visible = !!o.ram;
  if (o.bodega) { S.bod = B.bodega(o); S.bod.position.set(...B.AT2.bodega); S.stage.add(S.bod); }
  if (o.dock) { S.dock = B.dock(o); S.dock.position.set(...B.AT2.dock); S.stage.add(S.dock); }
  return S; }
const ramAt = (S, set, x, y, z, ry) => { S.ram.visible = true; S.ram.position.set(...b2(set, x, y, z)); S.ram.rotation.y = ry; };

// ---------- capas fijas (zona segura) ----------
function resTag(g, gt) { const t = gt - T_RES; if (t < 0) return; const k = ease.outBack(clamp(t / 0.45));
  g.save(); g.translate(Z.SAFE.cx, 410); g.scale(k, k); g.rotate(-0.025);
  g.shadowColor = 'rgba(0,0,0,.55)'; g.shadowBlur = 18; g.fillStyle = '#f4efe2'; g.beginPath(); g.moveTo(-200, -34); g.lineTo(170, -34); g.lineTo(206, 0); g.lineTo(170, 34); g.lineTo(-200, 34); g.closePath(); g.fill(); g.shadowBlur = 0;
  g.fillStyle = '#0b0d12'; g.beginPath(); g.arc(178, 0, 8, 0, 7); g.fill(); g.strokeStyle = '#b3121f'; g.lineWidth = 3; g.beginPath(); g.moveTo(178, 0); g.bezierCurveTo(220, -20, 240, 10, 262, -6); g.stroke();
  text(g, 'RESERVADO', -78, 2, { size: 34, font: FONTS.ui, weight: 900, color: '#b3121f', spacing: 2 }); g.fillStyle = '#b3121f'; g.fillRect(30, -22, 3, 44);
  text(g, '05:00', 98, 2, { size: 36, font: 'monospace', weight: 900, color: '#0b0d12' }); g.restore();
  if (gt > T_CD) { const left = Math.max(0, 1 * 3600 + 20 * 60 - (gt - T_CD) * 7); const hh = Math.floor(left / 3600), mm = Math.floor(left / 60) % 60, ss = Math.floor(left % 60);   // cuenta atrás (acelerada en pantalla)
    const s = `${String(hh).padStart(2, '0')}:${String(mm).padStart(2, '0')}:${String(ss).padStart(2, '0')}`; const a = clamp((gt - T_CD - 2.6) / 0.4);
    if (a > 0) { g.save(); g.globalAlpha = a; text(g, s, Z.SAFE.cx, 474, { size: 30, font: 'monospace', weight: 900, color: '#ff5a4a', glow: 10, glowColor: '#ff2a2a' }); g.restore(); } } }

function common(g, t, info, o = {}) {
  L.look(g, t, { vig: o.vig ?? 0.55, grain: o.grain ?? 0.06 }); Z.partChip(g, 3); resTag(g, info.globalT);
  for (const c of clipsOf(info.shot.params.scene)) Z.captionClip(g, info.globalT, c, { y: o.capY ?? 640, box: true });
  Z.watermark(g);
}

// iPhone en primera persona con mangas del uniforme (igual que en la Parte 1)
function povPhone(S) { const { THREE } = T; const ph = L.iphone(); ph.position.set(0, -0.03, -0.27); ph.rotation.x = -0.1; S.stage.camera.add(ph);
  const skin = T.mat('#b98a6c', { flat: true }), sleeve = T.mat(G.UNIFORM, { flat: true });
  for (const s of [-1, 1]) { const hd = T.box(0.016, 0.06, 0.022, skin, s * 0.044, -0.035, -0.008); hd.rotation.z = s * 0.12; ph.add(hd); const th = T.box(0.012, 0.036, 0.012, skin, s * 0.034, -0.006, 0.007); th.rotation.z = -s * 0.5; ph.add(th);
    const sl = T.box(0.05, 0.16, 0.05, sleeve, s * 0.07, -0.15, -0.03); sl.rotation.z = s * 0.35; ph.add(sl); }
  const fill = new THREE.PointLight('#c8d6ff', 0.06, 0.5, 2); fill.position.set(0, 0.05, 0.12); ph.add(fill); return ph; }

// linterna pegada a la cámara (primera persona)
function povTorch(S, k = 1) { const f = G.flashlight(); f.position.set(0.12, -0.18, -0.2); f.rotation.set(0.05, -0.02, 0); S.stage.camera.add(f); f.set(k); return f; }

// reloj de pulsera dibujado (lupa) — la aguja de los segundos se mueve: sigue funcionando
function watch2d2(g, t, gt, x, y, r = 150) { const k = ease.outBack(clamp(t / 0.4)); if (k <= 0) return; g.save(); g.translate(x, y); g.scale(k, k);
  g.shadowColor = 'rgba(0,0,0,.7)'; g.shadowBlur = 30; g.fillStyle = '#2a2218'; g.beginPath(); g.arc(0, 0, r + 22, 0, 7); g.fill(); g.shadowBlur = 0; g.fillStyle = '#f2ecd8'; g.beginPath(); g.arc(0, 0, r, 0, 7); g.fill();
  g.fillStyle = '#222'; for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; g.save(); g.rotate(a); g.fillRect(-3, -r + 10, 6, i % 3 ? 14 : 26); g.restore(); }
  const hand = (a, len, wd, col) => { g.save(); g.rotate(a); g.fillStyle = col; g.fillRect(-wd / 2, -len, wd, len + 12); g.restore(); };
  const sec = Math.floor(gt) % 60; hand(3.67 / 12 * Math.PI * 2, r * 0.5, 10, '#111'); hand(40 / 60 * Math.PI * 2, r * 0.78, 7, '#111'); hand(sec / 60 * Math.PI * 2, r * 0.86, 3, '#c8102e');
  g.fillStyle = '#111'; g.beginPath(); g.arc(0, 0, 9, 0, 7); g.fill(); g.restore(); }



// humo de cigarro (2D, sube y se deshace)
function smoke(g, t, x, y, k = 1) { const r = rng(9); g.save(); for (let i = 0; i < 14; i++) { const p = ((t * 0.35 + i / 14) % 1); const sx = x + Math.sin(p * 6 + i) * 30 * p + (r() - 0.5) * 20, sy = y - p * 260;
  const gr = g.createRadialGradient(sx, sy, 2, sx, sy, 30 + p * 60); gr.addColorStop(0, `rgba(210,215,225,${0.16 * (1 - p) * k})`); gr.addColorStop(1, 'rgba(210,215,225,0)'); g.fillStyle = gr; g.beginPath(); g.arc(sx, sy, 30 + p * 60, 0, 7); g.fill(); } g.restore(); }
// imagen de la CAM 02 (estacionamiento): tinte, líneas, reloj
function cam02(g, t, clock) { G.cctv(g, t, 'CAM 02 · ESTAC.', clock, { date: false }); }
// hermana: la cabeza baja al celular / sube
function sisLook(S, look) { const s = S.dock.userData.sis; const k = clamp(look); s.neck.rotation.x = lerp(-0.05, 0.5, k); s.arms[1].sh.rotation.x = lerp(-0.2, -0.95, k); s.arms[1].el.rotation.x = lerp(-0.2, -1.2, k); s.arms[0].sh.rotation.x = -0.1;
  const hp = new T.THREE.Vector3(); s.hands[1].getWorldPosition(hp); const ph = S.dock.userData.phone; S.dock.worldToLocal(hp); ph.position.copy(hp); ph.position.y += 0.06; ph.rotation.set(-lerp(0.3, 1.0, k), s.rotation.y, 0); ph.visible = true; }
// el Encargado entre los autos: avanza solo cuando ella mira el celular (pasos discretos)
function encDist(gt) { const steps = [[CL[11].t, 20], [wt(11, 'mira') + 0.2, 17], [wt(12, '20'), 20], [wt(12, 'mira') + 0.1, 15], [wt(12, '12'), 12], [CL[14].t + 0.3, 9], [wt(14, '5'), 5], [CL[17].t + 1.5, 3.2]];
  let d = 20; for (const [tt, dd] of steps) if (gt >= tt) d = dd; return d; }
function encLast(gt) { let l = 0; for (const tt of [wt(12, '20'), wt(12, 'mira') + 0.1, wt(12, '12'), CL[14].t + 0.3, wt(14, '5'), CL[17].t + 1.5]) if (gt >= tt) l = tt; return l; }
const distCounter = (g, gt, t0, y = 1400) => Z.counter(g, gt - t0, 'DISTANCIA', encDist(gt) + ' m', { y, bumpAt: encLast(gt) - t0 });

// apertura: resultado de la votación de la parte anterior («GANÓ LA B»), encima del primer plano
const WIN = { letter: 'B', A: 'TE VAS CON RAMÍREZ', B: 'CORRES A LA ENTRADA' }, WIN_END = 1.9;
function winnerIntro(g, t) { if (t > WIN_END) return; const out = ease.in(clamp((t - (WIN_END - 0.35)) / 0.35)); const cx = Z.SAFE.cx;
  g.save(); g.fillStyle = `rgba(4,5,9,${0.72 * (1 - out)})`; g.fillRect(0, 0, W, H); g.translate(0, -out * 900); g.globalAlpha = 1 - out * 0.6;
  text(g, 'LA VOTACIÓN', cx, 590, { size: 34, font: FONTS.ui, weight: 900, color: 'rgba(255,255,255,.7)', spacing: 8, alpha: clamp(t / 0.2) });
  const card = (y, L, txt, col, win, t0) => { const k = ease.outBack(clamp((t - t0) / 0.3)); if (k <= 0) return; const dim = win ? 0 : clamp((t - 0.55) / 0.25); const pop = win ? 1 + 0.08 * Math.exp(-Math.max(0, t - 0.6) * 7) * (t > 0.6 ? 1 : 0) : 1;
    g.save(); g.translate(cx, y); g.scale(k * pop, k * pop); g.globalAlpha *= 1 - dim * 0.65; g.fillStyle = 'rgba(14,16,24,.95)'; g.beginPath(); g.roundRect(-330, -58, 660, 116, 22); g.fill();
    g.strokeStyle = win && t > 0.6 ? col : 'rgba(255,255,255,.35)'; g.lineWidth = win && t > 0.6 ? 7 : 4; if (win && t > 0.6) { g.shadowColor = col; g.shadowBlur = 30; } g.stroke(); g.shadowBlur = 0;
    g.fillStyle = col; g.beginPath(); g.roundRect(-312, -40, 80, 80, 16); g.fill(); text(g, L, -272, 3, { size: 54, font: FONTS.ui, weight: 900, color: '#fff' });
    text(g, txt, 50, 3, { size: 36, font: FONTS.ui, weight: 900, color: '#fff' });
    if (!win && dim > 0) { g.strokeStyle = 'rgba(255,255,255,.55)'; g.lineWidth = 5; g.beginPath(); g.moveTo(-200, 0); g.lineTo(-200 + 500 * dim, 0); g.stroke(); } g.restore(); };
  card(700, 'A', WIN.A, '#2f7bff', WIN.letter === 'A', 0.05); card(840, 'B', WIN.B, '#ff2e3e', WIN.letter === 'B', 0.15);
  if (t > 0.75) { const k = ease.outBack(clamp((t - 0.75) / 0.25)); g.save(); g.translate(cx, 1040); g.rotate(-0.08); g.scale(2.2 - 1.2 * k, 2.2 - 1.2 * k); g.globalAlpha *= clamp((t - 0.75) / 0.12);
    g.strokeStyle = '#ff2e3e'; g.lineWidth = 10; g.beginPath(); g.roundRect(-250, -62, 500, 124, 14); g.stroke(); text(g, `GANÓ LA ${WIN.letter}`, 0, 4, { size: 84, font: FONTS.ui, weight: 900, color: '#ff2e3e', spacing: 4 }); g.restore(); }
  g.restore(); }

const SC = {
  // 0:00 · corres por el pasillo… y todos terminan en la misma puerta. s. 4: la caja «RAMÍREZ · 1994 · DEVUELTO» junto a la puerta.
  corres: { kind: '3d', init: (K) => { const S = base(K, { sets: ['mall'], bodega: true, back: 3 }); S.torch = povTorch(S, 1); return S; },
    draw(S, t, info) { const gt = info.globalT; S.dust.update(t);
      if (gt < DOOR_T) { const z = -50 + t * 6.5; cam(S, 62, [0.4 + Math.sin(t * 9) * 0.05, 1.6 + Math.abs(Math.sin(t * 9)) * 0.06, z], [Math.sin(t * 1.3) * 0.8, 1.4, z - 6]); }
      else { const k = ease.inOut(clamp((gt - DOOR_T) / 1.6)); S.bod.userData.doorPivot.rotation.y = lerp(0, 1.65, ease.out(clamp((gt - DOOR_T - 0.25) / 0.9)));
        const z = lerp(10.2, 6.2, k); const pk = Math.sin(Math.PI * clamp((gt - DOOR_T - 0.6) / 2.0)) ** 1.5; const c0 = b2('bodega', 0, 1.4, z - 6), c1 = b2('bodega', 1.9, 1.42, 4.2); cam(S, 58, b2('bodega', 0.15, 1.62, z), c0.map((v, i) => lerp(v, c1[i], pk * 0.85))); L.handheld(S.stage.camera, t, 0.8); } },
    overlay(g, t, info) { const gt = info.globalT; winnerIntro(g, gt); common(g, t, info, { capY: 1250 }); if (gt > DOOR_T - 0.08 && gt < DOOR_T + 0.12) L.glitch(g, gt, 1.0, 3); if (t < 0.3) { g.fillStyle = `rgba(0,0,0,${1 - t / 0.3})`; g.fillRect(0, 0, W, H); } } },

  // 0:06 · cajas hasta el techo: Julián 97 · Sonia 2008 · Andrés 2019 (cada etiqueta marcada al decirla)
  cajas: { kind: '3d', init: (K) => { const S = base(K, { bodega: true }); S.torch = povTorch(S, 1); return S; },
    draw(S, t, info) { const gt = info.globalT; const tu = ease.inOut(clamp((t - 0.2) / 2.4)); const tz = [[wt(1, 'Julián') - 0.6, 2.6], [wt(1, 'Sonia') - 0.4, 1.82], [wt(1, 'Andrés') - 0.4, 1.04]]; let z = 3.6;
      for (let i = 0; i < tz.length; i++) { const k = ease.inOut(clamp((gt - tz[i][0]) / 0.6)); z = lerp(z, tz[i][1], k); }
      cam(S, lerp(58, 40, tu), b2('bodega', 0.55, lerp(2.6, 1.5, tu), z + lerp(1.4, 0.15, tu)), b2('bodega', -1.9, lerp(3.8, 1.42, tu), z)); L.handheld(S.stage.camera, t, 0.5); },
    overlay(g, t, info, S) { const gt = info.globalT; common(g, t, info, { capY: 1250 }); const nm = S.bod.userData.named; const p = new T.THREE.Vector3();
      for (const [key, w] of [['julian', '97'], ['sonia', '2008'], ['andres', '2019']]) { const tw = wt(1, w); if (gt < tw - 0.5) continue; nm[key].userData.label.getWorldPosition(p); const [x, y] = L.toScreen(S.stage.camera, p.x, p.y, p.z); L.redCircle(g, gt - tw + 0.5, x, y, 95); } } },

  // 0:14 · abres una: uniforme doblado + etiqueta «VENDIDO» (plano cenital dibujado)
  abres: { kind: '2d',
    draw(g, t, info) { const gt = info.globalT; g.fillStyle = '#121214'; g.fillRect(0, 0, W, H); const cx = W / 2, cy = 930; const zoom = 1 + 0.06 * t / 6; g.save(); g.translate(cx, cy); g.scale(zoom, zoom);
      const lg = g.createRadialGradient(0, -60, 40, 0, 0, 720); lg.addColorStop(0, 'rgba(255,225,170,.28)'); lg.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = lg; g.fillRect(-W, -H, W * 2, H * 2);
      const bw = 620, bh = 480; g.shadowColor = 'rgba(0,0,0,.7)'; g.shadowBlur = 40; g.fillStyle = '#5e4628'; g.fillRect(-bw / 2, -bh / 2, bw, bh); g.shadowBlur = 0; g.fillStyle = '#3b2b18'; g.fillRect(-bw / 2 + 22, -bh / 2 + 22, bw - 44, bh - 44);
      // uniforme doblado
      g.fillStyle = '#1d2740'; g.beginPath(); g.roundRect(-240, -170, 480, 340, 18); g.fill(); g.fillStyle = '#141b2e'; g.fillRect(-240, -40, 480, 10); g.fillRect(-10, -170, 20, 140);
      g.fillStyle = '#c9a24a'; g.fillRect(70, -130, 90, 60); g.fillStyle = '#e8e6df'; g.fillRect(-170, -120, 110, 30); for (const y of [20, 80, 140]) { g.fillStyle = '#c9a24a'; g.beginPath(); g.arc(0, y - 20, 9, 0, 7); g.fill(); }
      // solapas que se abren
      const o = ease.out(clamp((gt - wt(2, 'Abres')) / 0.7)); g.fillStyle = '#9b7a52';
      for (const [s, ax] of [[-1, 'x'], [1, 'x'], [-1, 'y'], [1, 'y']]) { g.save(); if (ax === 'x') { g.translate(s * bw / 2, 0); g.scale(1 - o * 1.9, 1); g.fillRect(s > 0 ? -bw / 2 : 0, -bh / 2, bw / 2, bh); } else { g.translate(0, s * bh / 2); g.scale(1, 1 - o * 1.9); g.fillRect(-bw / 2, s > 0 ? -bh / 2 : 0, bw, bh / 2); } g.restore(); }
      // etiqueta VENDIDO (sobre el uniforme)
      const tv = wt(2, 'bendido') - 0.35; if (gt > tv) { const k = ease.outBack(clamp((gt - tv) / 0.35)); g.save(); g.translate(-60, 60); g.rotate(-0.2); g.scale(k, k);
        g.shadowColor = 'rgba(0,0,0,.6)'; g.shadowBlur = 20; g.fillStyle = '#f4efe2'; g.beginPath(); g.moveTo(-170, -60); g.lineTo(130, -60); g.lineTo(180, 0); g.lineTo(130, 60); g.lineTo(-170, 60); g.closePath(); g.fill(); g.shadowBlur = 0;
        g.fillStyle = '#1b1814'; g.beginPath(); g.arc(140, 0, 10, 0, 7); g.fill(); text(g, 'VENDIDO', -20, 4, { size: 70, font: FONTS.ui, weight: 900, color: '#c3121f', spacing: 3 }); g.restore(); }
      g.restore(); },
    overlay(g, t, info) { common(g, t, info, { capY: 1380, vig: 0.7 }); } },

  // 0:20 · al fondo, una caja nueva, abierta, con TU nombre y la fecha de hoy
  tucaja: { kind: '3d', init: (K) => { const S = base(K, { bodega: true, yourLight: 14 }); S.torch = povTorch(S, 1); return S; },
    draw(S, t) { const k = ease.inOut(clamp(t / 5)); const z = lerp(-4.5, -8.6, k); cam(S, lerp(50, 34, k), b2('bodega', 0.1, lerp(1.6, 1.4, k), z), b2('bodega', 0.15, 0.3, -10.2)); L.handheld(S.stage.camera, t, 0.7); },
    overlay(g, t, info, S) { const gt = info.globalT; common(g, t, info, { capY: 1250 }); const tn = wt(3, 'nombre') - 0.3; if (gt > tn) { const p = new T.THREE.Vector3(); S.bod.userData.yours.userData.label.getWorldPosition(p); const [x, y] = L.toScreen(S.stage.camera, p.x, p.y, p.z); L.redCircle(g, gt - tn, x, y, 150); }
      const th = wt(3, 'hoy') - 0.2; if (gt > th) { const k = ease.outBack(clamp((gt - th) / 0.3)); g.save(); g.translate(Z.SAFE.cx, 640); g.scale(k, k); g.fillStyle = '#c3121f'; g.beginPath(); g.roundRect(-180, -44, 360, 88, 14); g.fill(); text(g, 'HOY · 15/12', 0, 3, { size: 54, font: 'monospace', weight: 900, color: '#fff' }); g.restore(); } } },

  // 0:26 · todos hicieron su primera noche con Ramírez — su silueta en la puerta, a contraluz; enciende un cigarro
  silueta: { kind: '3d', init: (K) => { const S = base(K, { bodega: true, back: 9, backPanel: 1.3, lamp: 1.2 }); ramAt(S, 'bodega', 0, 0, 7.4, Math.PI); S.ram.arms[1].sh.rotation.x = -0.2;
      const { THREE } = T; S.flame = new THREE.PointLight('#ff9a3a', 0, 2.5, 1.6); S.flame.position.set(...b2('bodega', 0.05, 1.62, 7.05)); S.stage.add(S.flame); return S; },
    draw(S, t, info) { const gt = info.globalT; const k = ease.inOut(clamp(t / 7)); const tl = wt(5, 'enciende'); const lit = gt > tl;
      S.ram.arms[1].sh.rotation.x = lit ? lerp(-0.2, -1.9, ease.out(clamp((gt - tl + 0.4) / 0.5))) : -0.2; S.ram.arms[1].el.rotation.x = lit ? -1.3 : -0.1;
      S.flame.intensity = lit ? (gt - tl < 0.9 ? 3.2 : 0.9 + 0.5 * Math.sin(gt * 3) ** 2) : 0; cam(S, lerp(46, 30, k), b2('bodega', -0.3, 1.5, lerp(-0.5, 2.6, k)), b2('bodega', 0, 1.45, 7.3)); L.handheld(S.stage.camera, t, 0.4); },
    overlay(g, t, info, S) { const gt = info.globalT; common(g, t, info, { capY: 1250 }); const tl = wt(5, 'enciende'); if (gt > tl) { const [x, y] = L.toScreen(S.stage.camera, ...b2('bodega', 0.05, 1.62, 7.05)); smoke(g, gt - tl, x, y, 1);
        const f = gt - tl < 0.9; const gr = g.createRadialGradient(x, y, 1, x, y, f ? 60 : 22); gr.addColorStop(0, f ? 'rgba(255,200,120,.95)' : 'rgba(255,90,40,.9)'); gr.addColorStop(1, 'rgba(255,90,40,0)'); g.fillStyle = gr; g.beginPath(); g.arc(x, y, f ? 60 : 22, 0, 7); g.fill(); } } },

  // 0:34 · «Cada noche alguien arma la vitrina. Necesita trece maniquíes…» — la vitrina (CAM 07) con el hueco 13 iluminado
  vitrina: { kind: '3d', init: (K) => { const S = base(K, { sets: ['store'], light: 2.4 }); const u = S.store.userData; u.m13.visible = false; const { THREE } = T;
      S.spot = new THREE.SpotLight('#fff0d0', 0, 5, 0.32, 0.4, 1.3); S.spot.position.set(...at('store', 3.3, 3.0, -0.3)); S.spot.target.position.set(...at('store', 3.3, 0, -0.3)); S.stage.add(S.spot, S.spot.target); return S; },
    draw(S, t, info) { const gt = info.globalT; const u = S.store.userData; const k = ease.inOut(clamp(t / 6.8)); S.spot.intensity = gt > wt(6, 'trece') - 0.1 ? 14 : 0;
      const ns = gt > wt(6, 'nosotros') - 0.1; u.m14.visible = ns; if (ns) { u.m14.position.set(3.3, 0.12, -0.3); u.m14.rotation.y = -0.3; }
      cam(S, lerp(52, 44, k), at('store', lerp(-1.2, 0.2, k), 1.7, 4.2), at('store', lerp(0.6, 1.6, k), 1.1, -1.0)); L.handheld(S.stage.camera, t, 0.3); },
    overlay(g, t, info, S) { const gt = info.globalT; common(g, t, info, { capY: 1300 }); const tt = wt(6, 'trece') - 0.1; if (gt > tt) { const [x, y] = L.toScreen(S.stage.camera, ...at('store', 3.3, 1.0, -0.3)); L.redCircle(g, gt - tt, x, y, 140);
        if (gt < wt(6, 'nosotros') - 0.1) text(g, '13', x, y - 190, { size: 90, font: FONTS.ui, weight: 900, color: '#ff3b47', stroke: 10, strokeColor: 'rgba(0,0,0,.6)' }); }
      const tn = wt(6, 'nosotros') - 0.1; if (gt > tn && gt < tn + 0.25) L.glitch(g, gt, 1.1, 5); } },

  // 0:41 · El Encargado: la etiqueta de precio en lugar de cara
  encargado: { kind: '3d', init: (K) => { const S = base(K, { sets: ['mall'], tagText: 'RESERVADO' }); S.enc.visible = true; S.enc.position.set(0, 0, -12); S.enc.rotation.y = 0; S.enc.faceLight.intensity = 0.9; return S; },
    draw(S, t, info) { const gt = info.globalT; S.dust.update(t); const k = ease.inOut(clamp(t / 5.2)); S.enc.tag.rotation.z = Math.sin(t * 1.6) * 0.12; S.enc.neck.rotation.x = 0.15;
      cam(S, lerp(30, 14, k), [0.15, 2.3, -12 + lerp(3.4, 1.6, k)], [0, lerp(2.15, 2.28, k), -12]); L.handheld(S.stage.camera, t, 0.35); },
    overlay(g, t, info) { const gt = info.globalT; common(g, t, info, { capY: 1300 }); const tq = wt(7, 'quieto') - 0.05; if (gt > tq && gt < tq + 0.2) L.glitch(g, gt, 1.0, 7); } },

  // 0:47 · «Yo llevo treinta años esquivando la mía» — Ramírez de cerca, el cigarro encendido
  cigarro: { kind: '3d', init: (K) => { const S = base(K, { bodega: true, back: 7, lamp: 1.4 }); ramAt(S, 'bodega', 0, 0, 6.6, Math.PI); S.ram.arms[1].sh.rotation.x = -1.9; S.ram.arms[1].el.rotation.x = -1.3;
      const { THREE } = T; const f = new THREE.PointLight('#ff7a2a', 1.4, 1.8, 1.6); f.position.set(...b2('bodega', 0.08, 1.65, 6.2)); S.stage.add(f); S.flame = f; return S; },
    draw(S, t) { S.flame.intensity = 1.1 + 0.6 * Math.sin(t * 2.6) ** 2; S.ram.neck.rotation.x = 0.1; cam(S, lerp(26, 20, t / 2.5), b2('bodega', -0.35, 1.68, 4.9), b2('bodega', 0, 1.66, 6.6)); L.handheld(S.stage.camera, t, 0.35); },
    overlay(g, t, info, S) { common(g, t, info, { capY: 1300 }); const [x, y] = L.toScreen(S.stage.camera, ...b2('bodega', 0.08, 1.6, 6.25)); smoke(g, t + 3, x, y, 0.8); } },

  // 0:49 · son las 3:40 — te queda una hora con veinte
  hora: { kind: '2d',
    draw(g, t, info) { const gt = info.globalT; g.fillStyle = '#0a0b0f'; g.fillRect(0, 0, W, H); const v = g.createRadialGradient(W / 2, 960, 50, W / 2, 960, 800); v.addColorStop(0, 'rgba(90,16,24,.45)'); v.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = v; g.fillRect(0, 0, W, H);
      watch2d2(g, t, gt, Z.SAFE.cx, 860, 210);
      const tq = wt(9, 'queda') - 0.1; if (gt > tq) { const k = ease.outBack(clamp((gt - tq) / 0.35)); g.save(); g.translate(Z.SAFE.cx, 1200); g.scale(k, k); text(g, 'TE QUEDA', 0, -70, { size: 40, font: FONTS.ui, weight: 900, color: '#ffb0a8', spacing: 6 });
        text(g, '01:20:00', 0, 20, { size: 120, font: 'monospace', weight: 900, color: '#ff3b2f', glow: 26, glowColor: '#ff2020' }); g.restore(); } },
    overlay(g, t, info) { common(g, t, info, { capY: 1430, vig: 0.6 }); } },

  // 0:52 · WhatsApp de tu hermana (con «escribiendo…»)
  celular: { kind: '3d', init: (K) => { const S = base(K, { bodega: true, lamp: 1.6 }); S.ph = povPhone(S); return S; },
    draw(S, t, info) { const gt = info.globalT; cam(S, 55, b2('bodega', 0.1, 1.55, 0.5), b2('bodega', 0.1, 0.9, -0.6)); L.handheld(S.stage.camera, t, 0.6);
      const buzz = t < 0.9 ? Math.sin(t * 90) * 0.003 : 0; S.ph.position.x = buzz; S.ph.position.y = -0.03 + (1 - ease.out(clamp(t / 0.45))) * -0.08;
      const m1 = wt(10, 'Estoy'), m2 = wt(10, 'Hay'), m3 = wt(10, 'Me'), m4 = wt(10, 'es', 0);
      S.ph.paint((c, w, h) => L.drawWA(c, w, h, gt, { name: 'Hermana', status: 'en línea', time: '03:41', batt: 31, avatar: '#b05a7a', typing: [CL[10].t + 0.2, m1 - 0.1], msgs: [
        { at: m1 - 0.1, text: 'Estoy en la puerta de la zona de carga.', time: '03:41' }, { at: m2 - 0.1, text: 'Hay un señor muy alto en el estacionamiento.', time: '03:41' }, { at: m3 - 0.1, text: 'Me está mirando.', time: '03:41' }, { at: m4 - 0.1, text: '¿Es tu compañero?', time: '03:41' }] })); },
    overlay(g, t, info) { common(g, t, info, { capY: 1250, vig: 0.6 }); } },

  // 1:01 · CAM 02: tu hermana sola junto a la cortina; algo alto avanza entre los autos cada vez que mira el celular
  cam02: { kind: '3d', init: (K) => { const S = base(K, { dock: true, exposure: 1.5, ambient: 0.8, sodium: 140, moon: 5 }); S.enc.visible = true; S.enc.faceLight.intensity = 0.6; return S; },
    draw(S, t, info) { const gt = info.globalT; const look = (gt > wt(11, 'mira') - 0.2 && gt < wt(11, 'mira') + 1.6) || (gt > wt(12, 'mira') - 0.2 && gt < wt(12, '12'));
      sisLook(S, look ? 1 : 0); const d = encDist(gt); const s = S.dock.userData.sis.position; S.enc.position.set(...b2('dock', s.x + 0.8 + d * 0.12, 0, s.z + d)); S.enc.rotation.y = Math.PI; S.enc.tag.rotation.z = Math.sin(t * 1.4) * 0.1;
      const k = ease.inOut(clamp(t / 10)); const pa = ease.inOut(clamp((gt - wt(11, 'algo') + 0.6) / 1.4)), pb = ease.inOut(clamp((gt - CL[12].t + 0.2) / 0.8));
      const tgt = [lerp(lerp(0.9, 1.6, pa), 1.2, pb), lerp(lerp(0.6, 1.3, pa), 0.9, pb), lerp(lerp(5.2, 16, pa), 9.5, pb)]; cam(S, lerp(lerp(52, 40, pa), 62, pb), b2('dock', 0.9, 4.6, 0.45), b2('dock', ...tgt)); },
    overlay(g, t, info) { const gt = info.globalT; cam02(g, t, '03:4' + Math.min(9, 2 + Math.floor(t / 3)) + ':' + String(Math.floor(t * 3) % 60).padStart(2, '0')); L.look(g, t, { vig: 0.5, grain: 0.09 }); Z.partChip(g, 3); resTag(g, gt);
      for (const c of clipsOf('cam02')) Z.captionClip(g, gt, c, { y: 1240, box: true });
      if (gt > wt(12, '20') - 0.15) distCounter(g, gt, wt(12, '20') - 0.15);
      const jumps = [wt(11, 'mira') + 0.2, wt(12, 'mira') + 0.1, wt(12, '12')]; for (const j of jumps) if (gt > j - 0.05 && gt < j + 0.12) L.glitch(g, gt, 0.9, 11); Z.watermark(g); } },

  // 1:12 · «Regla tres. Si abres, entra ella… y entra lo que la sigue» — la mano de Ramírez sobre el botón
  boton: { kind: '3d', init: (K) => { const S = base(K, { dock: true, carLights: true }); ramAt(S, 'dock', 1.85, 0, -0.75, Math.PI * 0.5); S.ram.arms[0].sh.rotation.x = -1.25; S.ram.arms[0].el.rotation.x = -0.35; return S; },
    draw(S, t, info) { const k = ease.inOut(clamp(t / 4)); const bl = 0.8 + 0.6 * (Math.sin(t * 6) > 0); S.dock.userData.bUp.material.emissiveIntensity = bl;
      cam(S, lerp(50, 32, k), b2('dock', lerp(1.2, 1.9, k), 1.6, lerp(-3.8, -2.3, k)), b2('dock', lerp(2.2, 2.5, k), 1.32, -0.2)); L.handheld(S.stage.camera, t, 0.4); },
    overlay(g, t, info, S) { const gt = info.globalT; common(g, t, info, { capY: 1300 }); const tr = wt(13, 'abres') - 0.2; if (gt > tr) { const [x, y] = L.toScreen(S.stage.camera, ...b2('dock', 2.55, 1.37, -0.22)); L.redCircle(g, gt - tr, x, y, 90); } } },

  // 1:17 · tu hermana golpea la cortina con la palma — cinco metros
  golpe: { kind: '3d', init: (K) => { const S = base(K, { dock: true }); ramAt(S, 'dock', 2.1, 0, -1.2, Math.PI * 0.85); return S; },
    draw(S, t, info) { const gt = info.globalT; const hits = [wt(14, 'golpea'), wt(14, 'cortina'), wt(14, 'palma'), wt(14, '5') + 0.3]; let sh = 0; for (const h of hits) if (gt > h) sh += Math.exp(-(gt - h) * 14) * Math.sin((gt - h) * 70);
      S.dock.userData.sh.position.z = sh * 0.04; S.dock.userData.tl.intensity = 3.0 * (1 - Math.min(0.7, Math.abs(sh))); cam(S, lerp(50, 42, t / 3.2), b2('dock', -0.8, 1.6, -5.2), b2('dock', 0.2, 1.6, 0)); L.handheld(S.stage.camera, t, 0.5 + Math.abs(sh) * 4); },
    overlay(g, t, info) { const gt = info.globalT; common(g, t, info, { capY: 1250 }); const t5 = wt(14, '5') - 0.1; if (gt > t5) Z.counter(g, gt - t5, 'DISTANCIA', '5 m', { y: 1400 }); } },

  // 1:21 · ¿qué haces? — tarjetas A/B
  dilema: { kind: '3d', init: (K) => { const S = base(K, { dock: true }); ramAt(S, 'dock', 2.1, 0, -1.2, Math.PI * 0.85); return S; },
    draw(S, t) { cam(S, 44, b2('dock', -0.8, 1.6, -5.2), b2('dock', 0.2, 1.6, 0)); L.handheld(S.stage.camera, t, 0.4); },
    overlay(g, t, info) { const gt = info.globalT; L.look(g, t, { vig: 0.6, grain: 0.06 }); Z.partChip(g, 3); resTag(g, gt); const tb = CL[15].t - 0.1;
      const open = (gg) => { gg.strokeStyle = '#fff'; gg.lineWidth = 16; gg.lineCap = 'round'; gg.strokeRect(30, -30, 160, 140); gg.beginPath(); gg.moveTo(110, 90); gg.lineTo(110, 0); gg.moveTo(70, 40); gg.lineTo(110, 0); gg.lineTo(150, 40); gg.stroke(); };
      const run = (gg) => { gg.strokeStyle = '#fff'; gg.lineWidth = 18; gg.lineCap = 'round'; gg.beginPath(); gg.moveTo(20, 40); gg.lineTo(190, 40); gg.moveTo(130, -20); gg.lineTo(190, 40); gg.lineTo(130, 100); gg.stroke(); };
      if (gt > tb) Z.fit(g, 0.72, () => L.abCards(g, gt - tb, ['ABRES LA CORTINA', 'Rompes la regla 3', open], ['LA DEJAS AFUERA', 'Que corra al auto', run], { timer: CL[16].d + 0.6 }));
      if (gt > wt(16, '5') - 0.1) Z.counter(g, gt - wt(16, '5') + 0.1, 'DISTANCIA', '5 m', { y: 1440 }); Z.watermark(g); } },

  // 1:29 · cierre: CAM 02 — eso ya está detrás de ella
  cierre: { kind: '3d', init: (K) => { const S = base(K, { dock: true, exposure: 1.5, ambient: 0.8, sodium: 140, moon: 5 }); S.enc.visible = true; S.enc.faceLight.intensity = 0.8; return S; },
    draw(S, t, info) { const gt = info.globalT; sisLook(S, 0); const s = S.dock.userData.sis; s.arms[0].sh.rotation.x = -1.6 - 0.3 * Math.max(0, Math.sin(t * 7)); s.rotation.y = 0.05; s.neck.rotation.x = -0.1;
      const d = encDist(gt); S.enc.position.set(...b2('dock', s.position.x + 0.5, 0, s.position.z + d)); S.enc.rotation.y = Math.PI; S.enc.neck.rotation.x = lerp(0.1, 0.5, ease.inOut(clamp((t - 2) / 2)));
      const k = ease.inOut(clamp(t / 5.5)); cam(S, lerp(56, 40, k), b2('dock', 0.9, 4.6, 0.45), b2('dock', 1.1, 1.0, 5.6)); },
    overlay(g, t, info) { const gt = info.globalT; cam02(g, t, '03:5' + Math.floor(t / 2) + ':' + String(Math.floor(t * 3) % 60).padStart(2, '0')); L.look(g, t, { vig: 0.5, grain: 0.09 }); Z.partChip(g, 3); resTag(g, gt);
      for (const c of clipsOf('cierre')) Z.captionClip(g, gt, c, { y: 1240, box: true }); distCounter(g, gt, info.shot.start - 1); Z.watermark(g); } },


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
      text(g, 'PARTE', 0, 284, { size: 46, font: FONTS.ui, weight: 900, color: '#16130e', spacing: 8 }); const pk = 1 + 0.12 * Math.exp(-Math.max(0, t - 0.75) * 6) * (t > 0.75 ? 1 : 0); g.save(); g.translate(0, 390); g.scale(pk, pk); text(g, '4', 0, 0, { size: 170, font: FONTS.ui, weight: 900, color: '#16130e' }); g.restore();
      const rr = rng(21); let x = -120; while (x < 120) { const ww = 3 + Math.floor(rr() * 6); g.fillStyle = '#16130e'; g.fillRect(x, 470, ww, 56); x += ww + 3 + Math.floor(rr() * 4); }
      if (t > 1.25) { const k = ease.outBack(clamp((t - 1.25) / 0.3)); g.save(); g.translate(0, 455); g.rotate(-0.12); g.scale(2.2 - 1.2 * k, 2.2 - 1.2 * k); g.globalAlpha = clamp((t - 1.25) / 0.15) * 0.9; g.strokeStyle = '#c3121f'; g.lineWidth = 8; g.beginPath(); g.roundRect(-150, -42, 300, 84, 10); g.stroke();
        text(g, 'EL FINAL', 0, 3, { size: 44, font: FONTS.ui, weight: 900, color: '#c3121f', spacing: 3 }); g.restore(); }
      g.restore();
      // VOTA EN LOS COMENTARIOS (palabra clave en caja blanca)
      if (t > 1.6) { const k = ease.outBack(clamp((t - 1.6) / 0.35)); g.save(); g.translate(cx, 1100); g.scale(k, k); g.font = `900 78px "${FONTS.ui}"`; const vw = g.measureText('VOTA').width;
        g.fillStyle = '#fff'; g.beginPath(); g.roundRect(-vw / 2 - 22, -52, vw + 44, 100, 16); g.fill(); text(g, 'VOTA', 0, 0, { size: 78, font: FONTS.ui, weight: 900, color: '#07080c' });
        text(g, 'EN LOS COMENTARIOS', 0, 96, { size: 56, font: FONTS.ui, weight: 900, color: '#fff' }); g.restore(); }
      const chip = (y, col, L1, L2, t0) => { if (t < t0) return; const k = ease.outBack(clamp((t - t0) / 0.3)); g.save(); g.translate(cx, y); g.scale(k, k); g.fillStyle = 'rgba(16,18,26,.92)'; g.beginPath(); g.roundRect(-330, -42, 660, 84, 20); g.fill(); g.strokeStyle = col; g.lineWidth = 5; g.stroke();
        g.fillStyle = col; g.beginPath(); g.roundRect(-318, -32, 64, 64, 14); g.fill(); text(g, L1, -286, 2, { size: 44, font: FONTS.ui, weight: 900, color: '#fff' }); text(g, L2, 30, 2, { size: 34, font: FONTS.ui, weight: 900, color: '#fff' }); g.restore(); };
      chip(1300, '#2f7bff', 'A', 'ABRES LA CORTINA', 2.1); chip(1396, '#ff2e3e', 'B', 'LA DEJAS AFUERA', 2.35);
      if (t > 2.8) { const b = Math.abs(Math.sin(t * 5)) * 14; g.save(); g.globalAlpha = clamp((t - 2.8) / 0.3); g.fillStyle = '#fff'; g.translate(cx, 1470 + b); g.beginPath(); g.moveTo(-26, -16); g.lineTo(26, -16); g.lineTo(0, 16); g.closePath(); g.fill(); g.restore();
        text(g, 'Sígueme para no perderte el final', cx, 1516, { size: 30, font: FONTS.ui, weight: 800, color: 'rgba(255,255,255,.75)', alpha: clamp((t - 2.9) / 0.3) }); }
      // glitch de entrada y fundido final
      if (t < 0.25) L.glitch(g, t, 1.4, 12); g.fillStyle = 'rgba(255,255,255,.03)'; for (let y = (t * 140) % 6; y < H; y += 6) g.fillRect(0, y, W, 2);
      const end = info.shot.end - info.shot.start; if (t > end - 0.45) { g.fillStyle = `rgba(0,0,0,${clamp((t - end + 0.45) / 0.45)})`; g.fillRect(0, 0, W, H); } },
    overlay(g, t, info) { L.look(g, t, { vig: 0.5, grain: 0.07 }); } },
};
// el motor sólo llama a overlay() en planos 3D: en los 2D lo encadenamos tras draw()
for (const d of Object.values(SC)) if (d.kind === '2d' && d.overlay) { const dr = d.draw, ov = d.overlay; d.draw = (g, t, info) => { dr(g, t, info); g.save(); ov(g, t, info); g.restore(); }; delete d.overlay; }
for (const shot of E.shots) { const def = SC[shot.params?.scene]; if (def) registerShot(shot.id, def); }
