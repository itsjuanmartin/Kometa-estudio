// circular.js — ARCHIVO OSCURO · LA CIRCULAR · prueba de estilo (portada + 2 planos).
// Metro de noche en 3D low-poly: tres vagones seguidos, fluorescentes que se apagan por vagón, El Revisor.
import { E, registerShot, ease, clamp, lerp, prog, text, FONTS, rng } from '/engine/core.js';

const W = 1080, H = 1920;
const CAR = 18, GAP = 1, WID = 2.8, HGT = 2.3;           // metros
const carZ = (i) => -i * (CAR + GAP);                      // z del frente de cada vagón (se extiende hacia -z)

// ---------- 3D ----------
let T;
function checker(g, w, h) { const n = 8; for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { g.fillStyle = (x + y) % 2 ? '#a3262b' : '#e9dcc4'; g.fillRect(x * w / n, y * h / n, w / n, h / n); }
  g.globalAlpha = 0.35; g.fillStyle = '#2a1414'; for (let i = 0; i < n; i += 2) { g.fillRect(i * w / n + w / n * 0.4, 0, w / n * 0.2, h); g.fillRect(0, i * h / n + h / n * 0.4, w, h / n * 0.2); } g.globalAlpha = 1; }

function person(o = {}) {
  const { THREE, box, mat } = T; const g = new THREE.Group();
  const skin = mat(o.skin || '#c99a7a', { flat: true }), top = mat(o.top || '#444', { flat: true }), legs = mat(o.legs || '#2a2f3a', { flat: true });
  const seated = o.seated !== false;
  g.add(box(0.44, 0.56, 0.26, top, 0, seated ? 0.78 : 1.18, 0));                          // torso
  const head = new THREE.Group(); head.position.set(0, seated ? 1.22 : 1.62, 0); g.add(head);
  head.add(box(0.24, 0.27, 0.25, skin, 0, 0, 0));
  if (o.hair) head.add(box(0.26, 0.1, 0.27, mat(o.hair, { flat: true }), 0, 0.13, -0.01));
  if (o.bun) head.add(box(0.12, 0.12, 0.12, mat(o.hair, { flat: true }), 0, 0.12, -0.15));
  if (o.hood) { head.add(box(0.32, 0.34, 0.33, top, 0, 0.03, -0.03)); head.add(box(0.2, 0.22, 0.02, mat('#0b0d10'), 0, -0.01, 0.135)); }
  if (o.eyes !== false && !o.hood) for (const x of [-0.055, 0.055]) head.add(box(0.03, 0.03, 0.01, mat('#141414'), x, 0.02, 0.127));
  if (seated) { for (const x of [-0.11, 0.11]) { g.add(box(0.17, 0.15, 0.48, legs, x, 0.5, 0.18)); g.add(box(0.15, 0.45, 0.15, legs, x, 0.23, 0.4)); g.add(box(0.16, 0.07, 0.24, mat('#1a1a1a'), x, 0.03, 0.46)); } }
  else { for (const x of [-0.11, 0.11]) g.add(box(0.16, 0.9, 0.17, legs, x, 0.45, 0)); }
  const arms = []; for (const s of [-1, 1]) { const a = new THREE.Group(); a.position.set(s * 0.29, seated ? 1.02 : 1.42, 0); a.add(box(0.12, 0.5, 0.13, top, 0, -0.24, 0)); a.add(box(0.1, 0.1, 0.1, skin, 0, -0.52, 0)); g.add(a); arms.push(a); }
  g.head = head; g.arms = arms; return g;
}

function revisor() {
  const { THREE, box, cyl, mat, basic } = T; const g = new THREE.Group();
  const navy = mat('#1a2138', { flat: true }), pale = mat('#d8d4c6', { flat: true }), gold = mat('#c9a24a', { metalness: 0.6, roughness: 0.4 });
  const coat = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.27, 1.25, 6), navy); coat.position.y = 0.95; coat.castShadow = true; g.add(coat);
  g.add(box(0.36, 0.5, 0.2, navy, 0, 1.68, 0));
  for (const x of [-0.08, 0.08]) g.add(box(0.07, 0.45, 0.07, mat('#0e1220'), x, 0.22, 0));               // piernas finísimas
  for (let i = 0; i < 4; i++) g.add(box(0.025, 0.025, 0.01, gold, 0.06, 1.85 - i * 0.14, 0.105));       // botones
  const neck = new THREE.Group(); neck.position.set(0, 1.95, 0); g.add(neck);
  neck.add(box(0.06, 0.16, 0.06, pale, 0, 0.06, 0));
  const head = new THREE.Group(); head.position.set(0, 0.24, 0.02); neck.add(head);
  // CARA = un billete de cartón: rectángulo crema, dos agujeros perforados por ojos, fila de troquel
  const tc = T.canvasTex(256, 320, (c, w, h) => { c.fillStyle = '#ebe3c6'; c.fillRect(0, 0, w, h); c.fillStyle = '#c9bf9c'; c.fillRect(0, h * 0.78, w, 4); c.fillStyle = '#8a7f60'; c.font = '700 22px monospace'; c.textAlign = 'center'; c.fillText('Nº 0134', w / 2, h * 0.9);
    c.fillStyle = '#d8cfa8'; for (let i = 0; i < 9; i++) { c.beginPath(); c.arc(18 + i * 27.5, h * 0.72, 5, 0, 7); c.fill(); } });
  const face = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.31, 0.04), [pale, pale, pale, pale, new THREE.MeshStandardMaterial({ map: tc, roughness: 0.95, emissive: new THREE.Color('#ffffff'), emissiveMap: tc, emissiveIntensity: 0.45 }), pale]); head.add(face);
  for (const x of [-0.055, 0.055]) { const hole = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.05, 14), basic('#000000')); hole.rotation.x = Math.PI / 2; hole.position.set(x, 0.035, 0.005); head.add(hole); }
  // gorra de plato
  head.add(cyl(0.17, 0.15, 0.09, navy, 0, 0.2, -0.01, 8)); head.add(cyl(0.2, 0.2, 0.025, navy, 0, 0.255, 0.0, 8));
  const brim = box(0.24, 0.02, 0.12, mat('#0b0e18'), 0, 0.16, 0.12); brim.rotation.x = 0.25; head.add(brim);
  head.add(box(0.06, 0.04, 0.01, gold, 0, 0.21, 0.16));
  // brazos larguísimos hasta las rodillas
  const arms = []; for (const s of [-1, 1]) { const a = new THREE.Group(); a.position.set(s * 0.22, 1.88, 0); a.add(box(0.08, 0.95, 0.08, navy, 0, -0.47, 0)); a.add(box(0.07, 0.24, 0.05, pale, 0, -1.05, 0));
    for (let f = 0; f < 3; f++) a.add(box(0.012, 0.16, 0.012, pale, -0.02 + f * 0.02, -1.24, 0.01)); g.add(a); arms.push(a); }
  const punch = box(0.05, 0.14, 0.09, mat('#8a8f98', { metalness: 0.7, roughness: 0.3 }), 0, -1.12, 0.06); arms[1].add(punch);
  const fl = new THREE.PointLight('#bcd0ff', 2.2, 3.2, 1.5); fl.position.set(0, 2.05, 0.9); g.add(fl);
  const rim = new THREE.PointLight('#ff4a3a', 1.6, 3, 1.5); rim.position.set(0, 1.6, -0.9); g.add(rim);
  g.neck = neck; g.head = head; g.arms = arms; return g;
}

function carriage(i, o = {}) {
  const { THREE, box, cyl, mat } = T; const g = new THREE.Group(); g.position.z = carZ(i);
  const z0 = -CAR / 2; const wall = mat('#9aa3ae', { flat: true }), lower = mat('#3e4c62', { flat: true }), floorM = mat('#2a2f38', { flat: true });
  g.add(box(WID, 0.1, CAR, floorM, 0, -0.05, z0));
  g.add(box(WID, 0.08, CAR, mat('#b9bec4'), 0, HGT, z0));
  for (const s of [-1, 1]) {
    g.add(box(0.08, 0.9, CAR, lower, s * WID / 2, 0.45, z0));
    g.add(box(0.08, 0.45, CAR, wall, s * WID / 2, HGT - 0.22, z0));
    for (let k = 0; k <= 9; k++) g.add(box(0.1, 1.0, 0.3, wall, s * WID / 2, 1.4, -k * 2));          // pilares entre ventanas
    const glass = new THREE.Mesh(new THREE.PlaneGeometry(CAR, 1.0), new THREE.MeshBasicMaterial({ color: '#05070c' })); glass.rotation.y = -s * Math.PI / 2; glass.position.set(s * (WID / 2 + 0.06), 1.4, z0); g.add(glass);
    for (let k = 0; k < 3; k++) { const zz = -3 - k * 6; g.add(box(0.06, 1.95, 1.3, mat('#8f99a6', { flat: true }), s * (WID / 2 - 0.03), 0.98, zz)); g.add(box(0.07, 0.06, 1.3, mat('#e0b13a'), s * (WID / 2 - 0.035), 1.95, zz)); }
    for (let k = 0; k < 3; k++) { const zz = -6 - k * 6 + 3 + 1.2; if (zz < -CAR + 1) continue; }
    for (const zz of [-1.2, -6.1, -11.9, -16.8]) { const len = zz === -1.2 || zz === -16.8 ? 1.4 : 3.2;
      g.add(box(0.46, 0.08, len, mat('#c85a26', { flat: true }), s * (WID / 2 - 0.27), 0.44, zz)); g.add(box(0.08, 0.5, len, mat('#b04c1e', { flat: true }), s * (WID / 2 - 0.08), 0.72, zz)); }
  }
  for (let k = 1; k < 9; k++) for (const x of [-0.55, 0.55]) g.add(cyl(0.022, 0.022, HGT, mat('#d9ad3a', { metalness: 0.5, roughness: 0.35 }), x, HGT / 2, -k * 2 - (x > 0 ? 1 : 0)));
  // testeros con puerta de paso
  for (const zz of [0, -CAR]) { g.add(box(0.9, HGT, 0.06, wall, -0.95, HGT / 2, zz)); g.add(box(0.9, HGT, 0.06, wall, 0.95, HGT / 2, zz)); g.add(box(0.6, 0.35, 0.06, wall, 0, HGT - 0.17, zz)); }
  // fluorescentes + luces
  const tubeM = new THREE.MeshStandardMaterial({ color: '#ffffff', emissive: new THREE.Color('#d6e4ff'), emissiveIntensity: 1.6 });
  for (let k = 0; k < 8; k++) for (const x of [-0.75, 0.75]) g.add(box(0.08, 0.04, 1.5, tubeM, x, HGT - 0.05, -1.2 - k * 2.2));
  const lights = []; for (const zz of [-3, -9, -15]) { const L = new THREE.PointLight('#cfdcff', 4, 9, 1.6); L.position.set(0, HGT - 0.3, zz); g.add(L); lights.push(L); }
  const emerg = new THREE.PointLight('#ff3a2a', 0, 9, 1.5); emerg.position.set(0, HGT - 0.2, -CAR / 2); g.add(emerg);
  const emBox = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.06, 0.1), new THREE.MeshStandardMaterial({ color: '#400', emissive: new THREE.Color('#ff2a1a'), emissiveIntensity: 0 })); emBox.position.set(0, HGT - 0.06, -CAR / 2); g.add(emBox);
  g.set = (on) => { tubeM.emissiveIntensity = 1.6 * on; lights.forEach(L => (L.intensity = 4 * on)); emerg.intensity = 2.2 * (1 - on); emBox.material.emissiveIntensity = 3 * (1 - on); };
  return g;
}

function tunnel() { // luces del túnel que pasan por las ventanillas
  const { THREE } = T; const g = new THREE.Group(); const m = new THREE.MeshBasicMaterial({ color: '#ffb35a' }); const items = [];
  for (const s of [-1, 1]) for (let k = 0; k < 14; k++) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.08, 0.9), m); b.position.set(s * 2.6, 1.55 + (s > 0 ? 0.1 : -0.1), 0); g.add(b); items.push({ b, off: k * 5 + (s > 0 ? 2.3 : 0) }); }
  const plat = new THREE.Mesh(new THREE.BoxGeometry(0.1, 1.1, 40), new THREE.MeshBasicMaterial({ color: '#f6efe0' })); plat.position.set(-3.2, 1.3, 0); g.add(plat);
  g.update = (t, speed = 38, platAt = -1) => { for (const it of items) it.b.position.z = 15 - (((t * speed + it.off) % 70) + 70) % 70;
    plat.visible = platAt >= 0 && t > platAt && t < platAt + 1.6; plat.position.z = 40 - (t - platAt) * 60; };
  return g;
}

function world(o = {}) {
  const st = T.stage({ fov: o.fov || 62, sky: '#020306', fog: [12, 46], fogColor: '#020308', ambient: 0.12, ambientSky: '#30406a', keyIntensity: 0.0, bloom: 0.55, bloomThreshold: 0.82 });
  T.getRenderer().toneMappingExposure = 0.85;
  const cars = [0, 1, 2].map(i => st.add(carriage(i)));
  const tun = st.add(tunnel());
  const amparo = person({ top: '#6b4a78', legs: '#3a3346', hair: '#b9b4ae', bun: true, skin: '#d8ad90' }); amparo.position.set(-1.0, 0, -6.6); amparo.rotation.y = Math.PI / 2; st.add(amparo);
  const cart = new T.THREE.Group(); cart.add(T.box(0.34, 0.55, 0.26, new T.THREE.MeshStandardMaterial({ map: T.canvasTex(128, 128, checker), roughness: 0.9 }), 0, 0.42, 0)); cart.add(T.cyl(0.015, 0.015, 0.5, T.mat('#777'), 0, 0.9, -0.1, 6));
  for (const x of [-0.14, 0.14]) { const w = T.cyl(0.07, 0.07, 0.04, T.mat('#111'), x, 0.07, 0, 12); w.rotation.z = Math.PI / 2; cart.add(w); }
  cart.position.set(-0.55, 0, -6.0); st.add(cart);
  const chaval = person({ top: '#2c4636', legs: '#22252c', hood: true }); chaval.position.set(1.0, 0, -9.4); chaval.rotation.y = -Math.PI / 2; chaval.head.rotation.x = 0.45; st.add(chaval);
  chaval.arms.forEach(a => (a.rotation.x = -1.1));
  const phone = new T.THREE.Mesh(new T.THREE.BoxGeometry(0.08, 0.15, 0.01), new T.THREE.MeshStandardMaterial({ color: '#000', emissive: new T.THREE.Color('#9fc8ff'), emissiveIntensity: 2.5 })); phone.position.set(0.79, 0.95, -9.4); phone.rotation.set(-0.9, -Math.PI / 2, 0); st.add(phone);
  const pl = new T.THREE.PointLight('#8fb8ff', 1.2, 1.2, 2); pl.position.set(0.72, 1.05, -9.4); st.add(pl);
  const rev = revisor(); st.add(rev);
  return { stage: st, cars, tun, amparo, chaval, rev, dispose: () => st.dispose() };
}
const sway = (c, t, a = 1) => { c.position.x += Math.sin(t * 1.7) * 0.012 * a; c.position.y += Math.sin(t * 9.3) * 0.006 * a + Math.sin(t * 2.1) * 0.01 * a; c.rotation.z += Math.sin(t * 1.3) * 0.006 * a; };

// ---------- 2D: subtítulos, LED, rótulos ----------
function caption(g, t, words, t0, t1, until = 1e9, y = 560) {  // palabra a palabra, blanco, palabra activa resaltada
  if (t < t0 - 0.05 || t >= until) return; const n = words.length, k = clamp((t - t0) / (t1 - t0)), cur = Math.min(n - 1, Math.floor(k * n));
  const lines = [[]]; g.save(); g.font = `900 74px "${FONTS.ui}"`; let lw = 0;
  words.forEach((w, i) => { const ww = g.measureText(w + ' ').width; if (lw + ww > 900 && lines[lines.length - 1].length) { lines.push([]); lw = 0; } lines[lines.length - 1].push([w, i, ww]); lw += ww; }); g.restore();
  lines.forEach((ln, li) => { const tot = ln.reduce((s, x) => s + x[2], 0); let x = W / 2 - tot / 2;
    for (const [w, i, ww] of ln) { const active = i === cur, past = i < cur; text(g, w, x, y + li * 92, { size: 74, font: FONTS.ui, weight: 900, align: 'left', color: active ? '#ffd27a' : past ? '#ffffff' : 'rgba(255,255,255,0)', stroke: active || past ? 7 : 0, strokeColor: 'rgba(0,0,0,.7)' }); x += ww; } });
}
const _led = {};
function led(g, str, cx, cy, o = {}) {                   // panel de puntos LED naranjas
  const px = o.px || 16, col = o.color || '#ff9a1f', key = str + px;
  if (!_led[key]) { const c = document.createElement('canvas'); c.width = 200; c.height = 16; const x = c.getContext('2d'); x.fillStyle = '#fff'; x.font = '900 14px monospace'; x.textBaseline = 'top'; x.fillText(str, 0, 1);
    const w = Math.ceil(x.measureText(str).width), d = x.getImageData(0, 0, 200, 16).data, pts = []; for (let yy = 0; yy < 16; yy++) for (let xx = 0; xx < w; xx++) pts.push([xx, yy, d[(yy * 200 + xx) * 4] > 110]); _led[key] = { w, pts }; }
  const { w, pts } = _led[key], ox = cx - (w * px) / 2, oy = cy - 8 * px;
  g.save(); g.fillStyle = '#0b0705'; g.strokeStyle = '#3a3a3a'; g.lineWidth = 8; g.beginPath(); g.roundRect(ox - px * 1.6, oy - px * 1.0, w * px + px * 3.2, 16 * px + px * 1.6, 18); g.fill(); g.stroke();
  for (const [x, y, on] of pts) { g.beginPath(); g.arc(ox + x * px + px / 2, oy + y * px + px / 2, px * 0.38, 0, 7); if (on) { g.shadowColor = col; g.shadowBlur = px * 1.4; g.fillStyle = col; } else { g.shadowBlur = 0; g.fillStyle = '#24160b'; } g.fill(); }
  g.restore();
}
function sign(g, cx, cy, a = 1) {                         // cartel rojo y blanco «LA CIRCULAR»
  g.save(); g.globalAlpha = a; const w = 900, h = 190;
  g.fillStyle = '#ffffff'; g.beginPath(); g.roundRect(cx - w / 2 - 10, cy - h / 2 - 10, w + 20, h + 20, 22); g.fill();
  g.fillStyle = '#c8102e'; g.beginPath(); g.roundRect(cx - w / 2, cy - h / 2, w, h, 16); g.fill();
  g.strokeStyle = '#fff'; g.lineWidth = 12; g.beginPath(); g.arc(cx - w / 2 + 100, cy, 52, 0, 7); g.stroke(); g.fillStyle = '#fff'; g.fillRect(cx - w / 2 + 34, cy - 7, 132, 14);
  text(g, 'LA CIRCULAR', cx + 75, cy + 6, { size: 96, font: FONTS.ui, weight: 900, color: '#fff', spacing: 2 });
  g.restore();
}
const vignette = (g, a = 0.7) => { const v = g.createRadialGradient(W / 2, H / 2, 300, W / 2, H / 2, 1150); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, `rgba(0,0,0,${a})`); g.fillStyle = v; g.fillRect(0, 0, W, H); };

// ---------- planos ----------
const SC = {
  cover: { kind: '3d', init: (K) => { T = K; const S = world({ fov: 58 }); S.cars[2].set(0); S.cars[1].set(0); S.rev.position.set(0, 0, -17.0); S.rev.neck.rotation.x = 0.4; S.rev.head.rotation.z = 0.28; return S; },
    draw(S, t) { const c = S.stage.camera; c.position.set(0.1, 1.25, -11.2); c.fov = 52; c.updateProjectionMatrix(); c.lookAt(0, 2.75, -30); S.tun.update(2.0, 0); S.rev.arms[1].rotation.x = -0.15; },
    overlay(g, t) { vignette(g, 0.75); const gd = g.createLinearGradient(0, 0, 0, 900); gd.addColorStop(0, 'rgba(0,0,0,.75)'); gd.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gd; g.fillRect(0, 0, W, 900);
      led(g, 'PARTE 1', W / 2, 330, { px: 17 }); sign(g, W / 2, 610);
      text(g, 'ÚLTIMO TREN · 01:34', W / 2, 770, { size: 44, font: FONTS.ui, weight: 900, color: '#f2efe6', spacing: 6 });
      text(g, 'ARCHIVO OSCURO', W / 2, H - 150, { size: 34, font: FONTS.ui, weight: 900, color: 'rgba(255,255,255,.55)', spacing: 10 }); } },

  vagon: { kind: '3d', init: (K) => { T = K; const S = world({ fov: 64 }); S.rev.visible = false; return S; },
    draw(S, t) { const c = S.stage.camera; const k = ease.inOut(clamp(t / 4));
      c.position.set(lerp(0.6, 0.15, k), lerp(1.15, 1.35, k), lerp(-2.0, -3.6, k)); c.lookAt(lerp(-0.4, 0, k), 1.1, -14); sway(c, t);
      S.tun.update(t, 42, 0.9); S.amparo.head.rotation.y = t > 2.6 ? -0.6 * ease.out(clamp((t - 2.6) / 0.6)) : 0; },
    overlay(g, t) { vignette(g, 0.6); caption(g, t, 'Te quedas dormido en el último metro de la circular…'.split(' '), 0.15, 2.6, 2.8);
      if (t > 2.8) caption(g, t, '…y el tren ya no para.'.split(' '), 2.8, 3.8);
      g.save(); g.globalAlpha = clamp((t - 0.3) / 0.4); led(g, '01:34', W / 2, 1650, { px: 9 }); g.restore(); } },

  revisor: { kind: '3d', init: (K) => { T = K; const S = world({ fov: 46 }); S.chaval.visible = false; S.cars[2].set(0); return S; },
    draw(S, t) { const c = S.stage.camera; const R = S.rev; const c1 = 1.25, fl = 4.55;
      S.cars[1].set(t < c1 ? 1 : 0); S.cars[0].set(t > fl && t < fl + 0.08 ? 0.15 : t > fl + 0.16 && t < fl + 0.22 ? 0.2 : 1);
      const walk = ease.inOut(clamp((t - (c1 + 0.5)) / 2.4));
      R.position.set(lerp(0.3, 0, walk), 0, lerp(carZ(1) - 4, -16.8, walk)); const zz = R.position.z; R.rotation.x = 0.42 * clamp(1 - Math.abs(zz + 18.5) / 1.3); R.rotation.y = lerp(0.7, 0, ease.inOut(clamp((t - c1 - 0.2) / 0.6)));
      const stepPh = walk > 0 && walk < 1 ? Math.sin(t * 5.5) : 0; R.position.y = Math.abs(stepPh) * 0.03; R.arms[0].rotation.x = stepPh * 0.15; R.arms[1].rotation.x = -stepPh * 0.1;
      const punch = Math.exp(-Math.max(0, t - c1) * 5) * (t > c1 - 0.3 ? 1 : 0); R.arms[1].rotation.x += -1.0 * punch; R.neck.rotation.x = t < c1 + 0.3 ? 0.6 : 0.3;
      R.head.rotation.z = t > 3.9 ? 0.4 * ease.inOut(clamp((t - 3.9) / 0.7)) : 0;
      const push = ease.inOut(clamp((t - 3.2) / 2.2));
      c.position.set(0.05, 1.38, lerp(-4, -10.6, push)); c.lookAt(0, lerp(1.6, 1.95, push), -30); sway(c, t, 0.8);
      if (t > c1) { const sh = 0.07 * Math.exp(-(t - c1) * 9); c.position.x += Math.sin(t * 70) * sh; c.position.y += Math.cos(t * 55) * sh; }
      S.tun.update(t + 5, 42); },
    overlay(g, t) { vignette(g, 0.7); const c1 = 1.25;
      if (t > c1 && t < c1 + 0.1) { g.fillStyle = 'rgba(255,255,255,.2)'; g.fillRect(0, 0, W, H); }
      if (t > c1 && t < c1 + 0.8) text(g, 'CLAC', W / 2, 1330, { size: 120, font: FONTS.ui, weight: 900, color: '#fff', alpha: clamp(1 - (t - c1) / 0.8), stroke: 12, strokeColor: 'rgba(0,0,0,.6)', spacing: 14 });
      caption(g, t, 'Va pidiendo los billetes…'.split(' '), 0.1, 1.0, 1.3);
      caption(g, t, 'y cada vez que pica uno, la luz de ese vagón se apaga.'.split(' '), 1.4, 3.8, 4.6);
      if (t > 4.9) { g.fillStyle = `rgba(0,0,0,${clamp((t - 4.9) / 0.35)})`; g.fillRect(0, 0, W, H); } } },
};
for (const shot of E.shots) { const def = SC[shot.params?.scene]; if (def) registerShot(shot.id, def); }
