// arranque.js — LA CIRCULAR · ejemplo 3: los primeros 34 s de la Parte 1 con el PATRÓN de retención completo.
// Ganchos: despertar en primera persona, detalle escondido (el Revisor en el cristal, s. 4), regla fija en pantalla,
// iPhone con WhatsApp, contador de estaciones, marcas en el carrito, apagón + móvil vibrando, «¿Lo has visto?».
import { E, registerShot, ease, clamp, lerp, text, FONTS, rng } from '/engine/core.js';
import * as L from '/series/la-circular/metro.js';
const { W, H, CAR, HGT, JACKET, carZ } = L;
let T;
const SEAT = [0.95, 1.12, -10.6];
const GHOST = [-2.65, -0.5, -9.3];                  // dónde aparece el Revisor «reflejado» fuera de la ventanilla
const RULE_AT = 8.0;                             // segundo global en que se fija la regla

function base(K, o = {}) {
  T = K; L.use(K); const S = L.world(o); const { THREE } = T;
  S.cars[2].set(0); S.rev.visible = false;
  // marcas de tiza en el carrito: once vueltas
  const tally = new THREE.Mesh(new THREE.PlaneGeometry(0.24, 0.16), new THREE.MeshStandardMaterial({ transparent: true, roughness: 1, map: T.canvasTex(240, 160, (c) => { c.strokeStyle = 'rgba(245,240,225,.95)'; c.lineWidth = 7; c.lineCap = 'round';
    const grp = (x0, n, y) => { for (let i = 0; i < n; i++) { c.beginPath(); c.moveTo(x0 + i * 16, y); c.lineTo(x0 + i * 16 + 3, y + 50); c.stroke(); } if (n === 4) { c.beginPath(); c.moveTo(x0 - 8, y + 40); c.lineTo(x0 + 62, y + 8); c.stroke(); } };
    grp(20, 4, 20); grp(110, 4, 20); grp(20, 3, 92); }) }));
  tally.rotation.y = Math.PI; tally.position.set(-0.5, 0.46, -6.0 - 0.137); S.train.add(tally);
  // altavoz del techo
  const spk = T.cyl(0.13, 0.13, 0.04, T.mat('#9aa0a8', { metalness: 0.4, roughness: 0.5 }), 0, 2.2, -10.2, 24); S.train.add(spk);
  const grille = new THREE.Mesh(new THREE.CircleGeometry(0.11, 24), new THREE.MeshStandardMaterial({ map: T.canvasTex(128, 128, (c, w) => { c.fillStyle = '#2a2d33'; c.fillRect(0, 0, w, w); c.fillStyle = '#05060a'; for (let y = 8; y < w; y += 12) for (let x = 8; x < w; x += 12) { c.beginPath(); c.arc(x, y, 3.5, 0, 7); c.fill(); } }) }));
  grille.rotation.x = Math.PI / 2; grille.position.set(0, 2.177, -10.2); S.train.add(grille);
  // panel LED «próxima estación» sobre la puerta de paso del fondo
  const cv = document.createElement('canvas'); cv.width = 512; cv.height = 128; const lt = new THREE.CanvasTexture(cv);
  const panel = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 0.25), new THREE.MeshBasicMaterial({ map: lt, toneMapped: false })); panel.position.set(0, 2.02, -CAR + 0.05); S.train.add(panel);
  S.train.add(T.box(1.06, 0.3, 0.04, T.mat('#1a1c20'), 0, 2.02, -CAR + 0.02));
  return Object.assign(S, { tally, grille, ledCv: cv, ledTex: lt });
}
function ledPanel(S, top, bottom) { const c = S.ledCv.getContext('2d'); c.fillStyle = '#0b0705'; c.fillRect(0, 0, 512, 128);
  const draw = (str, y, px) => { const m = document.createElement('canvas'); m.width = 160; m.height = 12; const x = m.getContext('2d'); x.fillStyle = '#fff'; x.font = '700 11px monospace'; x.textBaseline = 'top'; x.fillText(str, 0, 0); const w = Math.min(160, Math.ceil(x.measureText(str).width)); const d = x.getImageData(0, 0, 160, 12).data; const ox = (512 - w * px) / 2;
    for (let yy = 0; yy < 12; yy++) for (let xx = 0; xx < w; xx++) { const on = d[(yy * 160 + xx) * 4] > 100; c.fillStyle = on ? '#ff9a1f' : '#2a1808'; c.beginPath(); c.arc(ox + xx * px + px / 2, y + yy * px, px * 0.36, 0, 7); c.fill(); } };
  draw(top, 10, 3.2); draw(bottom, 58, 4.4); S.ledTex.needsUpdate = true; }
function povPhone(S, painter) { const { THREE } = T; const ph = L.iphone(); ph.position.set(0, -0.035, -0.27); ph.rotation.x = -0.12; S.stage.camera.add(ph);
  const skin = T.mat('#d6a688', { flat: true }), sleeve = T.mat(JACKET, { flat: true });
  for (const s of [-1, 1]) { const hd = T.box(0.016, 0.06, 0.022, skin, s * 0.044, -0.035, -0.008); hd.rotation.z = s * 0.12; ph.add(hd); const th = T.box(0.012, 0.036, 0.012, skin, s * 0.034, -0.006, 0.007); th.rotation.z = -s * 0.5; ph.add(th);
    const sl = T.box(0.05, 0.16, 0.05, sleeve, s * 0.07, -0.15, -0.03); sl.rotation.z = s * 0.35; ph.add(sl); }
  const fill = new THREE.PointLight('#c8d6ff', 0.05, 0.5, 2); fill.position.set(0, 0.05, 0.12); ph.add(fill); return ph; }
const cam = (S, fov, pos, look) => { const c = S.stage.camera; c.fov = fov; c.updateProjectionMatrix(); c.position.set(...pos); c.lookAt(...look); return c; };
// overlays comunes: chip de parte + regla fija
function common(g, t, info, o = {}) { L.look(g, t, o); L.partChip(g, 1); if (info.globalT >= RULE_AT && !o.noRule) L.ruleSticker(g, info.globalT - RULE_AT); }

const SC = {
  // 0:00 · te despiertas (párpados) — gancho
  despierta: { kind: '3d', init: (K) => base(K),
    draw(S, t) { S.cars[0].set(1, t); S.cars[1].set(1, t); S.tun.update(t, 42); S.dust.update(t); const k = ease.inOut(clamp(t / 2.4));
      const c = cam(S, 60, [SEAT[0], SEAT[1], SEAT[2]], [lerp(0.3, -1.5, k), lerp(0.2, 1.15, k), lerp(-10.0, -8.5, k)]); c.rotation.z += lerp(0.25, 0, k); L.sway(c, t); },
    overlay(g, t, info) { L.look(g, t); L.eyelids(g, t, 1.5); if (t > 1.2) L.partChip(g, 1); L.caption(g, t, 'Te quedas dormido en el último metro de la circular…', 0.35, 2.6, { until: 2.85 }); } },

  // 0:03 · el tren no para — DETALLE ESCONDIDO: el Revisor en el cristal (lt 1.55–2.05 → s. 4,4)
  ventana: { kind: '3d', init: (K) => { const S = base(K); S.rev.visible = true; S.rev.position.set(...GHOST); S.rev.rotation.y = Math.PI / 2; S.rev.faceLight.intensity = 0.5; return S; },
    draw(S, t) { S.cars[0].set(1, t + 3); S.cars[1].set(1, t + 3); S.tun.update(t + 3, 42, [0.1, 1.15]); S.dust.update(t); S.rev.visible = t > 1.55 && t < 2.05;
      const c = cam(S, 52, [-0.55, 1.38, -7.2], [-3, 1.3, -8.6]); L.sway(c, t); },
    overlay(g, t, info) { common(g, t, info); L.caption(g, t, '…y al despertar, el tren no para en ninguna estación.', 0.1, 2.7, { until: 3.0 }); } },

  // 0:06 · la regla por megafonía (interferencia) → se fija arriba
  megafonia: { kind: '3d', init: (K) => base(K),
    draw(S, t) { S.cars[0].set(1, t + 6); S.tun.update(t + 6, 42); S.dust.update(t); const k = ease.inOut(clamp(t / 3.4));
      const c = cam(S, lerp(48, 30, k), [0.25, 1.5, -9.4], [0, 2.18, -10.2]); L.sway(c, t, 0.6); },
    overlay(g, t, info) { common(g, t, info); const gl = (t < 0.6 ? 1 : 0) + (Math.sin(t * 7) > 0.85 ? 0.7 : 0); L.glitch(g, t, gl, 3);
      if (t < 2.2) { text(g, 'MEGAFONÍA', W / 2, 1500, { size: 40, font: FONTS.ui, weight: 900, color: 'rgba(255,255,255,.75)', spacing: 6 }); }
      L.caption(g, t, '«No bajen en ninguna estación que esté a oscuras»', 0.25, 2.6, { until: 2.75 }); } },

  // 0:09 · iPhone bloqueado: 01:34, WhatsApp de mamá, 12 % de batería
  movil: { kind: '3d', init: (K) => { const S = base(K); S.ph = povPhone(S); return S; },
    draw(S, t) { S.cars[0].set(1, t + 9); S.tun.update(t + 9, 42); S.dust.update(t);
      const c = cam(S, 55, [SEAT[0], SEAT[1] + 0.05, SEAT[2]], [-0.6, 0.55, -9.4]); L.handheld(c, t, 0.7);
      const buzz = (t > 0.6 && t < 1.1) || (t > 1.9 && t < 2.4) ? Math.sin(t * 90) * 0.003 : 0; S.ph.position.x = buzz; S.ph.position.y = -0.035 + (1 - ease.out(clamp(t / 0.5))) * -0.08;
      S.ph.paint((cx, w, h) => L.drawLock(cx, w, h, t, { time: '01:34', batt: 12, notes: [{ at: 0.6, from: 'Mamá', text: '¿Dónde estás? Ya es muy tarde' }, { at: 1.9, from: 'Mamá', text: 'Contesta, por favor' }] })); },
    overlay(g, t, info) { common(g, t, info, { vig: 0.6 }); L.caption(g, t, 'Es la una y treinta y cuatro.', 0.1, 1.5, { until: 1.9, y: 330 }); L.caption(g, t, 'Y te queda un 12 % de batería.', 1.9, 3.1, { until: 3.4, y: 330 }); } },

  // 0:12 · quiénes quedan: la señora (marcas en el carrito) y el chaval del móvil
  pasajeros: { kind: '3d', init: (K) => base(K),
    draw(S, t) { S.cars[0].set(1, t + 12); S.tun.update(t + 12, 42); S.dust.update(t);
      if (t < 1.8) { const k = ease.inOut(clamp(t / 1.8)); const c = cam(S, 48, [lerp(0.6, 0.45, k), 1.25, lerp(-8.4, -8.1, k)], [-0.8, 0.95, -6.3]); L.handheld(c, t); S.amparo.neck.rotation.y = 0; }
      else { const k = ease.inOut(clamp((t - 1.8) / 1.7)); const c = cam(S, 40, [-0.65, 1.2, lerp(-11.6, -11.2, k)], [0.9, 1.0, -9.6]); L.handheld(c, t); } },
    overlay(g, t, info) { common(g, t, info); L.caption(g, t, 'Solo quedáis tú, una señora con un carrito…', 0.1, 1.75, { until: 1.85 }); L.caption(g, t, '…y un chaval que no levanta la vista del móvil.', 1.9, 3.5, { until: 3.7 }); } },

  // 0:16 · próxima estación… y no para. Contador.
  estaciones: { kind: '3d', init: (K) => base(K),
    draw(S, t) { S.cars[0].set(1, t + 16); S.tun.update(t + 16, 46, [0.15, 1.25, 2.35]); S.dust.update(t);
      const names = ['SAN LAZARO', 'CUATRO VIENTOS', 'EL PINAR']; const i = Math.min(2, Math.floor(t / 1.1)); ledPanel(S, 'PROXIMA ESTACION', names[i]);
      const c = cam(S, lerp(56, 46, ease.inOut(clamp(t / 3.4))), [0.35, 1.4, -11.2], [-0.25, 1.75, -18]); L.sway(c, t); },
    overlay(g, t, info) { common(g, t, info); const i = Math.min(2, Math.floor(t / 1.1)); L.counter(g, t - 0.1, 'ESTACIONES SIN PARAR', i + 1, { bumpAt: i * 1.1 + 0.15 });
      L.caption(g, t, 'Pasáis sin frenar. Y la siguiente. Y la siguiente.', 0.1, 3.0, { until: 3.4 }); } },

  // 0:19 · el Revisor avanza; clac → se apaga el vagón
  revisor: { kind: '3d', init: (K) => { const S = base(K, { fov: 40 }); S.rev.visible = true; S.chaval.visible = true; return S; },
    draw(S, t) { const c1 = 1.25; S.cars[0].set(1, t + 19); S.cars[1].set(t < c1 ? 1 : 0, t); S.tun.update(t + 19, 42); S.dust.update(t);
      const R = S.rev; const w = ease.inOut(clamp((t - c1 - 0.3) / 2.3)); R.position.set(lerp(0.35, 0, w), 0, lerp(carZ(1) - 4.5, -16.9, w)); R.upper.rotation.x = 0.55 * clamp(1 - Math.abs(R.position.z + 18.5) / 1.1); R.rotation.y = lerp(0.9, 0, ease.inOut(clamp((t - c1) / 0.5)));
      const step = w > 0 && w < 1 ? Math.sin(t * 5.4) : 0; R.position.y = Math.abs(step) * 0.025; R.arms[0].sh.rotation.x = step * 0.15;
      const punch = Math.exp(-Math.max(0, t - c1) * 5) * (t > c1 - 0.3 ? 1 : 0); R.arms[1].sh.rotation.x = -1.0 * punch - step * 0.1; R.neck.rotation.x = t < c1 + 0.3 ? 0.55 : 0.28;
      const c = cam(S, lerp(40, 30, ease.inOut(clamp((t - 2) / 2))), [0.32, 1.45, -8.2], [0.05, 1.62, -30]); L.sway(c, t, 0.8);
      if (t > c1) { const sh = 0.06 * Math.exp(-(t - c1) * 9); c.position.x += Math.sin(t * 70) * sh; } },
    overlay(g, t, info) { common(g, t, info); if (t > 1.25 && t < 1.33) { g.fillStyle = 'rgba(255,255,255,.2)'; g.fillRect(0, 0, W, H); }
      if (t > 1.25 && t < 2.0) text(g, 'CLAC', W / 2, 1330, { size: 130, font: FONTS.ui, weight: 900, color: '#fff', alpha: clamp(1 - (t - 1.25) / 0.75), spacing: 14 });
      L.caption(g, t, 'Alguien avanza puerta a puerta…', 0.1, 1.1, { until: 1.2 }); L.caption(g, t, '…y cada vez que pica un billete, la luz se apaga.', 1.35, 3.7, { until: 4.0 }); } },

  // 0:23 · llega al chaval. Clac. Apagón. Solo queda su móvil (llamada de WhatsApp)
  clac: { kind: '3d', init: (K) => { const S = base(K); S.rev.visible = true; S.chaval.visible = true; S.rev.position.set(0.15, 0, -9.35); S.rev.rotation.y = Math.PI / 2;
      const fp = L.iphone({ color: '#2a2a2e' }); fp.rotation.set(-Math.PI / 2, 0, 0.5 + Math.PI); fp.position.set(0.45, 0.006, -9.9); S.train.add(fp); fp.visible = false; return Object.assign(S, { fp }); },
    draw(S, t) { const cl = 1.0, back = 1.6; const after = t > back;
      S.cars[0].set(t > cl && t < back ? 0 : 1, t + 23); S.tun.update(t + 23, 42); S.dust.update(t);
      S.chaval.visible = !after; S.chavalPhone.visible = !after; S.rev.visible = !after; S.fp.visible = after;
      const R = S.rev; const reach = ease.inOut(clamp((t - 0.2) / 0.7)); R.arms[1].sh.rotation.x = -1.2 * reach; R.upper.rotation.x = 0.3 * reach; R.neck.rotation.x = 0.5;
      if (after) { S.fp.position.x = 0.45 + (Math.sin(t * 80) * 0.002) * (Math.sin(t * 6) > 0 ? 1 : 0); S.fp.paint((c, w, h) => L.drawCall(c, w, h, t, { name: 'Mamá', time: '01:36', batt: 9 })); }
      if (!after) cam(S, 42, [-0.75, 1.3, -11.4], [0.6, 1.25, -9.4]);
      else { const k = ease.inOut(clamp((t - back) / 0.8)); cam(S, lerp(42, 30, k), [lerp(-0.6, 0.3, k), lerp(1.2, 0.42, k), lerp(-11.2, -10.3, k)], [0.45, 0.0, -9.9]); }
      L.handheld(S.stage.camera, t); },
    overlay(g, t, info) { common(g, t, info); if (t > 1.0 && t < 1.6) { g.fillStyle = '#000'; g.fillRect(0, 0, W, H); }
      L.caption(g, t, 'Llega al chaval. Clac.', 0.05, 0.95, { until: 1.0 }); L.caption(g, t, 'Solo queda su móvil… todavía vibrando.', 1.75, 3.5, { until: 3.8 }); } },

  // 0:27 · Doña Amparo susurra — círculo en las 11 marcas del carrito
  amparo: { kind: '3d', init: (K) => base(K),
    draw(S, t) { S.cars[0].set(1, t + 27); S.tun.update(t + 27, 42); S.dust.update(t); S.amparo.neck.rotation.y = -0.55 * ease.inOut(clamp(t / 0.7));
      const k = ease.inOut(clamp(t / 3.2)); cam(S, lerp(46, 52, k), [lerp(0.8, 0.95, k), 1.3, lerp(-7.8, -8.0, k)], [-0.65, lerp(1.0, 0.85, k), -6.2]); L.handheld(S.stage.camera, t, 0.7); },
    overlay(g, t, info, S) { common(g, t, info, { vig: 0.8 }); if (t > 1.9) { const [x, y] = L.toScreen(S.stage.camera, -0.5, 0.46, -6.14); L.redCircle(g, t - 1.9, x, y, 95); if (t > 2.3) text(g, '11', x + 120, y - 90, { size: 70, font: FONTS.ui, weight: 900, color: '#ff2e3e', glow: 14, glowColor: '#ff2e3e' }); }
      L.caption(g, t, '«Si te pica, te quedas.»', 0.2, 1.3, { until: 1.55, y: 1560 }); L.caption(g, t, '«Yo ya llevo once vueltas.»', 1.6, 2.8, { until: 3.2, y: 1560 }); } },

  // 0:30 · ¿LO HAS VISTO? — repetición del detalle escondido + sígueme
  replay: { kind: '3d', init: (K) => { const S = base(K); S.rev.visible = true; S.rev.position.set(...GHOST); S.rev.rotation.y = Math.PI / 2; S.rev.faceLight.intensity = 0.8; return S; },
    draw(S, t) { S.cars[0].set(1, 4.6); S.cars[1].set(1, 4.6); S.tun.update(4.6, 42, [0.1, 1.15]); const k = ease.inOut(clamp(t / 1.2));
      cam(S, lerp(52, 22, k), [-0.55, 1.38, -7.2], [lerp(-3, GHOST[0], k), lerp(1.3, GHOST[1] + 2.2, k), lerp(-8.6, GHOST[2], k)]); },
    overlay(g, t, info, S) { L.look(g, t, { vig: 0.8 }); L.partChip(g, 1); g.fillStyle = 'rgba(255,255,255,.04)'; for (let y = 0; y < H; y += 5) g.fillRect(0, y, W, 2);
      text(g, '¿LO HAS VISTO?', W / 2, 330, { size: 100, font: FONTS.ui, weight: 900, color: '#fff', spacing: 3, alpha: clamp(t / 0.3) });
      g.save(); g.globalAlpha = clamp(t / 0.3); g.fillStyle = '#ff2e3e'; g.beginPath(); g.roundRect(W / 2 - 150, 410, 300, 64, 14); g.fill(); text(g, '◀◀  SEGUNDO 4', W / 2, 443, { size: 34, font: FONTS.ui, weight: 900, color: '#fff' }); g.restore();
      if (t > 1.1) { const [x, y] = L.toScreen(S.stage.camera, GHOST[0], GHOST[1] + 2.2, GHOST[2] + 0.02); L.redCircle(g, t - 1.1, x, y, 150); }
      if (t > 2.2) { const k = ease.outBack(clamp((t - 2.2) / 0.4)); g.save(); g.translate(W / 2, 1600); g.scale(k, k); g.fillStyle = '#fff'; g.beginPath(); g.roundRect(-380, -70, 760, 140, 70); g.fill();
        text(g, 'SÍGUEME PARA LA PARTE 2', 0, 2, { size: 46, font: FONTS.ui, weight: 900, color: '#0b0d12' }); g.restore(); }
      L.caption(g, t, 'Sígueme para ver cómo sigue.', 2.2, 3.4, { until: 4, y: 1420 }); } },
};
for (const shot of E.shots) { const def = SC[shot.params?.scene]; if (def) registerShot(shot.id, def); }
