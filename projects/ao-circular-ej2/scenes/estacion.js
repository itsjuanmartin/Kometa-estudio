// estacion.js — LA CIRCULAR · ejemplo 2: «la estación a oscuras» (fragmento 1:05–1:48 de la Parte 1).
import { E, registerShot, ease, clamp, lerp, text, FONTS } from '/engine/core.js';
import * as L from '/series/la-circular/metro.js';
const { W, H, CAR, JACKET } = L;
let T;
const DOOR_Z = -9, SEAT = [0.95, 1.12, -10.6];               // tu asiento (lado derecho), mirando a la puerta izquierda

function base(K, o = {}) {
  T = K; L.use(K); const S = L.world({ station: true, ...o });
  S.chaval.visible = false; S.chavalPhone.position.set(0.4, 0.012, -9.9); S.chavalPhone.rotation.set(-Math.PI / 2, 0, 0.6);   // su móvil en el suelo
  S.cars[1].set(0); S.cars[2].set(0);
  // el doble: tu chaqueta mostaza, tu cara
  const dbl = L.person({ top: JACKET, shirt: '#e8e4da', legs: '#2c3340', hair: 'short', hairColor: '#2b2119', skin: '#d6a688', stare: true });
  const rimR = new T.THREE.PointLight('#ff3a2a', 1.6, 4, 1.5); rimR.position.set(-3.6, 1.9, DOOR_Z - 0.6); S.stage.add(rimR); dbl.position.set(-2.75, 0, DOOR_Z + 0.1); dbl.rotation.y = Math.PI / 2; S.stage.add(dbl);
  const spill = new T.THREE.SpotLight('#cfdcff', 0, 9, 0.7, 0.6, 1.3); spill.position.set(-1.2, 1.2, DOOR_Z + 0.55); spill.target.position.set(-3.5, 1.5, DOOR_Z - 0.4); S.stage.add(spill, spill.target);
  S.rev.position.set(0, 0, -CAR - 2.5); S.rev.visible = false;
  return Object.assign(S, { dbl, spill });
}
function wave(dbl, t, k = 1) { const a = dbl.arms[1]; a.sh.rotation.z = 2.55 * k; a.sh.rotation.x = -0.2 * k; a.el.rotation.z = (0.35 + Math.sin(t * 5.5) * 0.45) * k; }
function openDoors(S, k, beep = 0) { S.cars[0].doors(k, -1, beep); S.spill.intensity = 2.2 * clamp(k); }

const SC = {
  // 1 · el tren entra frenando en la estación a oscuras, con chispas
  frenada: { kind: '3d', init: (K) => { const S = base(K, { shell: true, fog: [16, 80], ambient: 0.2, exposure: 1.0 }); S.dbl.visible = false;
      const sp = [-1, 1].map(s => { const p = L.sparks(140, s + 7); p.position.set(s * 1.0, -1.02, -2.5); S.train.add(p); return p; }); return Object.assign(S, { sp }); },
    draw(S, t) { const u = clamp(t / 3.5), z = -60 * (1 - u) * (1 - u); S.train.position.z = z;
      S.sp.forEach(p => p.update(t, u < 0.97 ? 1 : clamp((3.7 - t) / 0.3)));
      S.cars.forEach((c, i) => c.set(i === 0 ? 1 : 0, t)); S.sta.update(t); S.dust.update(t);
      const c = S.stage.camera; c.fov = 48; c.updateProjectionMatrix(); c.position.set(2.15, -0.55, lerp(9, 6, u)); c.lookAt(lerp(0.9, 0.2, u), lerp(-0.6, 0.2, u), -30);
      const sh = 0.02 * (1 - u); c.position.x += Math.sin(t * 60) * sh; c.position.y += Math.cos(t * 47) * sh; L.handheld(c, t); },
    overlay(g, t) { L.look(g, t); L.caption(g, t, 'El tren frena por fin.', 0.25, 1.4, { until: 1.75 }); L.caption(g, t, 'Una estación sin nombre, completamente a oscuras.', 1.8, 3.6, { until: 4.1 }); } },

  // 2 · dentro: se abren las puertas a la negrura
  puertas: { kind: '3d', init: (K) => { const S = base(K); S.dbl.visible = false; return S; },
    draw(S, t) { S.cars[0].set(1, t + 10); S.sta.update(t); S.dust.update(t); openDoors(S, clamp((t - 0.5) / 0.9));
      const c = S.stage.camera; c.fov = 55; c.updateProjectionMatrix(); const k = ease.inOut(clamp(t / 2.4));
      c.position.set(SEAT[0] - 0.05, SEAT[1], SEAT[2] + 0.4 - k * 0.3); c.lookAt(-3, 1.05, DOOR_Z); L.handheld(c, t); },
    overlay(g, t) { L.look(g, t); L.caption(g, t, 'Se abren las puertas.', 0.3, 1.6, { until: 2.4 }); } },

  // 3 · en el andén alguien te saluda
  saluda: { kind: '3d', init: (K) => base(K),
    draw(S, t) { S.cars[0].set(1, t + 13); S.sta.update(t + 3); S.dust.update(t); openDoors(S, 1);
      const appear = clamp((t - 0.2) / 1.2); S.dbl.position.x = lerp(-3.6, -2.75, ease.out(appear)); wave(S.dbl, t, ease.inOut(clamp((t - 1.3) / 0.5)));
      const c = S.stage.camera; c.fov = lerp(52, 40, ease.inOut(clamp(t / 4))); c.updateProjectionMatrix();
      c.position.set(lerp(0.85, 0.3, ease.inOut(clamp(t / 4))), 1.2, lerp(-10.2, -9.6, ease.inOut(clamp(t / 4)))); c.lookAt(-2.75, 1.25, DOOR_Z + 0.1); L.handheld(c, t); },
    overlay(g, t) { L.look(g, t); L.caption(g, t, 'Y en el andén alguien te saluda con la mano.', 0.4, 3.4, { until: 4.0 }); } },

  // 4 · primer plano del doble: tu chaqueta, tu cara
  cara: { kind: '3d', init: (K) => base(K),
    draw(S, t) { S.cars[0].set(1, t + 17); S.sta.update(t + 7); openDoors(S, 1); wave(S.dbl, t + 4, 1 - ease.inOut(clamp((t - 1.2) / 0.6)));
      S.dbl.neck.rotation.z = 0.18 * ease.inOut(clamp((t - 1.6) / 1)); S.dbl.head.rotation.y = 0.05 * Math.sin(t * 0.7);
      const c = S.stage.camera; const k = ease.inOut(clamp(t / 2.8)); c.fov = lerp(30, 22, k); c.updateProjectionMatrix();
      c.position.set(-1.05, 1.5, DOOR_Z - 0.15); c.lookAt(-2.75, lerp(1.45, 1.66, k), DOOR_Z + 0.1); L.handheld(c, t, 0.6); },
    overlay(g, t) { const sg = g.createLinearGradient(0, 0, W, 0); sg.addColorStop(0, 'rgba(0,0,0,.7)'); sg.addColorStop(0.55, 'rgba(0,0,0,0)'); g.fillStyle = sg; g.fillRect(0, 0, W, H); L.look(g, t, { vig: 0.85 }); L.caption(g, t, 'Lleva tu chaqueta.', 0.15, 1.1, { until: 1.35, y: 1500 }); L.caption(g, t, 'Tiene tu cara.', 1.4, 2.2, { until: 2.8, y: 1500 });
      if (t > 1.4 && t < 1.5) { g.fillStyle = 'rgba(255,255,255,.12)'; g.fillRect(0, 0, W, H); } } },

  // 5 · te vibra el móvil: mensaje de tu madre
  movil: { kind: '3d', init: (K) => { const S = base(K); const { THREE } = T; const cam = S.stage.camera;
      const cv = document.createElement('canvas'); cv.width = 400; cv.height = 820; const st = new THREE.CanvasTexture(cv); st.colorSpace = THREE.SRGBColorSpace;
      const ph = new THREE.Group(); ph.position.set(0.0, -0.035, -0.28); ph.rotation.x = -0.12; cam.add(ph);
      ph.add(new THREE.Mesh(new THREE.BoxGeometry(0.082, 0.168, 0.009), T.mat('#15161a', { metalness: 0.5, roughness: 0.3 })));
      const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.075, 0.156), new THREE.MeshBasicMaterial({ map: st, toneMapped: false })); scr.position.z = 0.0048; ph.add(scr);
      const skin = T.mat('#d6a688', { flat: true }), sleeve = T.mat(JACKET, { flat: true });
      for (const s of [-1, 1]) { const hd = T.box(0.016, 0.06, 0.022, skin, s * 0.047, -0.035, -0.008); hd.rotation.z = s * 0.12; ph.add(hd); const th = T.box(0.012, 0.038, 0.012, skin, s * 0.036, -0.005, 0.007); th.rotation.z = -s * 0.5; ph.add(th);
        const sl = T.box(0.05, 0.16, 0.05, sleeve, s * 0.07, -0.15, -0.03); sl.rotation.z = s * 0.35; ph.add(sl); }
      const fill = new THREE.PointLight('#c8d6ff', 0.05, 0.5, 2); fill.position.set(0, 0.05, 0.12); ph.add(fill);
      
      return Object.assign(S, { ph, cv, st }); },
    draw(S, t) { S.cars[0].set(1, t + 20); S.sta.update(t + 9); S.dust.update(t); openDoors(S, 1); wave(S.dbl, t, 0);
      const c = S.stage.camera; c.fov = 55; c.updateProjectionMatrix(); c.position.set(SEAT[0], SEAT[1] + 0.05, SEAT[2]); c.lookAt(-0.6, 0.55, DOOR_Z - 0.4); L.handheld(c, t, 0.7);
      const buzz = t < 0.9 ? Math.sin(t * 90) * 0.004 * (Math.sin(t * 9) > 0 ? 1 : 0) : 0; S.ph.position.x = buzz; S.ph.position.y = -0.035 + (1 - ease.out(clamp(t / 0.6))) * -0.08;
      drawChat(S.cv.getContext('2d'), t); S.st.needsUpdate = true; },
    overlay(g, t) { L.look(g, t, { vig: 0.6 }); L.caption(g, t, 'Te vibra el móvil. Es tu madre.', 0.1, 1.6, { until: 1.9, y: 330 }); } },

  // 6 · el revisor entra en tu vagón, agachándose; le quedan tres asientos
  revisor: { kind: '3d', init: (K) => { const S = base(K); S.rev.visible = true; return S; },
    draw(S, t) { S.cars[0].set(1, t + 25); S.sta.update(t + 12); S.dust.update(t); openDoors(S, 1, Math.sin(t * 12) > 0 && t > 1.5 ? 4 : 0);
      const R = S.rev; const w = ease.inOut(clamp(t / 2.6)); const z = lerp(-CAR - 1.6, -15.6, w); R.position.set(0, 0, z); R.rotation.y = 0;
      const duck = clamp(1 - Math.abs(z + CAR) / 1.1); R.upper.rotation.x = 0.55 * duck; R.neck.rotation.x = 0.25 + 0.3 * duck;
      const step = w > 0 && w < 1 ? Math.sin(t * 5.2) : 0; R.position.y = Math.abs(step) * 0.025; R.arms[0].sh.rotation.x = step * 0.15; R.arms[1].sh.rotation.x = -step * 0.12 - 0.15;
      R.head.rotation.z = t > 2.8 ? 0.32 * ease.inOut(clamp((t - 2.8) / 0.8)) : 0;
      const c = S.stage.camera; c.fov = lerp(46, 38, ease.inOut(clamp((t - 2) / 1.8))); c.updateProjectionMatrix(); c.position.set(SEAT[0] - 0.25, SEAT[1] + 0.12, SEAT[2]); c.lookAt(0, 1.55, -18); L.handheld(c, t); },
    overlay(g, t, info, S) { L.look(g, t); const cam = S.stage.camera;
      if (t > 2.3) [[-14.6, '3'], [-13.0, '2'], [-11.6, '1']].forEach(([z, n], i) => { const [x, y, ok] = L.toScreen(cam, 0.75, 1.0, z); if (!ok) return; const k = ease.outBack(clamp((t - 2.3 - i * 0.18) / 0.35)); if (k <= 0) return;
        g.save(); g.translate(x, y); g.scale(k, k); g.shadowColor = '#ff2e3e'; g.shadowBlur = 30; text(g, n, 0, 0, { size: i === 0 ? 150 : 110, font: FONTS.ui, weight: 900, color: i === 0 ? '#ff3b47' : 'rgba(255,255,255,.75)' }); g.restore(); });
      L.caption(g, t, 'El revisor entra en tu vagón.', 0.2, 1.7, { until: 2.0 }); L.caption(g, t, 'Le quedan tres asientos para llegar a ti.', 2.05, 3.6, { until: 4.0 }); } },

  // 7 · dilema A/B
  dilema: { kind: '3d', init: (K) => { const S = base(K); S.rev.visible = true; S.rev.position.set(0, 0, -15.6); S.rev.head.rotation.z = 0.32; return S; },
    draw(S, t) { S.cars[0].set(1, t + 29); S.sta.update(t + 15); openDoors(S, 1, Math.sin(t * 12) > 0 ? 4 : 0);
      const c = S.stage.camera; c.fov = lerp(38, 30, ease.inOut(clamp(t / 3.8))); c.updateProjectionMatrix(); c.position.set(SEAT[0] - 0.25, SEAT[1] + 0.12, SEAT[2]); c.lookAt(0, 1.6, -18); L.handheld(c, t); },
    overlay(g, t) { L.look(g, t);
      L.abCards(g, t, ['Saltas al andén', 'donde te espera el otro tú', iconA], ['Le das al revisor', 'el billete de la señora', iconB], { timer: 3.0 }); } },
};
function iconA(g) { g.fillStyle = '#05070c'; g.beginPath(); g.roundRect(-20, -160, 250, 210, 18); g.fill(); g.strokeStyle = 'rgba(47,123,255,.8)'; g.lineWidth = 5; g.stroke();
  g.fillStyle = '#2b2f3a'; g.beginPath(); g.arc(105, -90, 26, 0, 7); g.fill(); g.fillStyle = JACKET; g.beginPath(); g.roundRect(72, -62, 66, 90, 14); g.fill(); g.save(); g.translate(138, -55); g.rotate(-2.4); g.fillRect(-8, 0, 16, 60); g.restore(); }
function iconB(g) { g.save(); g.translate(105, -55); g.rotate(-0.12); g.fillStyle = '#ebe3c6'; g.beginPath(); g.roundRect(-115, -70, 230, 140, 10); g.fill(); g.fillStyle = '#0d0f16'; for (const x of [-40, 40]) { g.beginPath(); g.arc(x, -10, 16, 0, 7); g.fill(); }
  g.fillStyle = '#7a6f50'; g.font = '700 22px monospace'; g.textAlign = 'center'; g.fillText('Nº 0135', 0, 50); g.restore(); }
function drawChat(g, t) { const w = 400, h = 820; g.fillStyle = '#0e1116'; g.fillRect(0, 0, w, h);
  g.fillStyle = '#e8eaee'; g.font = '700 22px sans-serif'; g.textAlign = 'left'; g.fillText('01:41', 28, 42); g.textAlign = 'right'; g.fillText('▮▮▮  12%', w - 24, 42);
  g.fillStyle = '#181c24'; g.fillRect(0, 62, w, 92); g.fillStyle = '#5a6a8a'; g.beginPath(); g.arc(64, 108, 28, 0, 7); g.fill(); g.fillStyle = '#fff'; g.font = '900 26px sans-serif'; g.textAlign = 'center'; g.fillText('M', 64, 118);
  g.textAlign = 'left'; g.font = '800 30px sans-serif'; g.fillText('Mamá', 108, 104); g.fillStyle = '#7fd18b'; g.font = '600 20px sans-serif'; g.fillText(t < 1.6 || (t > 1.9 && t < 2.6) ? 'escribiendo…' : 'en línea', 108, 132);
  const bub = (y, str, at) => { if (t < at) return; const k = ease.outBack(clamp((t - at) / 0.3)); g.save(); g.translate(28, y); g.scale(k, k); g.font = '600 27px sans-serif'; const lines = wrap(g, str, 290); const bh = 30 + lines.length * 36;
    g.fillStyle = '#262c38'; g.beginPath(); g.roundRect(0, 0, 330, bh, 22); g.fill(); g.fillStyle = '#f2f3f5'; lines.forEach((l, i) => g.fillText(l, 22, 44 + i * 36)); g.fillStyle = '#8a93a6'; g.font = '500 17px sans-serif'; g.fillText('01:41', 270, bh - 10); g.restore(); };
  bub(200, '¿Ya has llegado?', 0.9); bub(300, 'Te acabo de ver entrar por el portal', 2.6);
  if (t > 1.9 && t < 2.6) { g.fillStyle = '#262c38'; g.beginPath(); g.roundRect(28, 300, 110, 56, 22); g.fill(); for (let i = 0; i < 3; i++) { g.fillStyle = `rgba(240,240,240,${0.4 + 0.6 * (Math.sin(t * 9 - i) > 0)})`; g.beginPath(); g.arc(60 + i * 24, 328, 7, 0, 7); g.fill(); } }
  if (t < 0.9) { g.fillStyle = 'rgba(40,46,58,.95)'; g.beginPath(); g.roundRect(16, 70, w - 32, 86, 20); g.fill(); g.fillStyle = '#fff'; g.font = '800 24px sans-serif'; g.textAlign = 'left'; g.fillText('Mamá', 40, 106); g.font = '500 22px sans-serif'; g.fillText('Nuevo mensaje', 40, 138); } }
function wrap(g, s, maxW) { const out = []; let cur = ''; for (const w of s.split(' ')) { const tr = cur ? cur + ' ' + w : w; if (g.measureText(tr).width > maxW && cur) { out.push(cur); cur = w; } else cur = tr; } if (cur) out.push(cur); return out; }

for (const shot of E.shots) { const def = SC[shot.params?.scene]; if (def) registerShot(shot.id, def); }
