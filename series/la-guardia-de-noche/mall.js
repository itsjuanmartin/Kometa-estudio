// series/la-guardia-de-noche/mall.js — escenario compartido de LA GUARDIA DE NOCHE (todas las partes).
// Centro comercial «Galerías Aurora» de noche (pasillo de dos pisos, tiendas con cortinas metálicas, escalera eléctrica),
// sala de cámaras, tienda de la CAM 07 con sus maniquíes, Ramírez, El Encargado y utilidades 2D propias
// (cámara de seguridad, pila de reglas, radio, marca de agua). Reutiliza personajes, iPhone y ganchos de la-circular/metro.js.
import { ease, clamp, lerp, text, FONTS, rng } from '/engine/core.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import * as L from '/series/la-circular/metro.js';
export const { W, H } = L;
let T, THREE;
export function use(K) { T = K; THREE = K.THREE; L.use(K); }

const M = {}; const m = (c, o = {}) => (M[c + JSON.stringify(o)] ||= T.mat(c, o));
const rb = (w, h, d, mat, x = 0, y = 0, z = 0, r = 0.03) => { const me = new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 2, Math.min(r, w / 2.2, h / 2.2, d / 2.2)), typeof mat === 'string' ? m(mat) : mat); me.position.set(x, y, z); me.castShadow = true; me.receiveShadow = true; return me; };
const bx = (w, h, d, mat, x = 0, y = 0, z = 0) => T.box(w, h, d, typeof mat === 'string' ? m(mat) : mat, x, y, z);
const tex = (w, h, f, rep) => T.canvasTex(w, h, f, rep);
const glow = (c, k = 1) => new THREE.MeshStandardMaterial({ color: '#000', emissive: new THREE.Color(c), emissiveIntensity: k, roughness: 1 });
const TX = {};
export const UNIFORM = '#1d2740', UNIFORM2 = '#141b2e', SKIN = '#d2a184';

// ---------- texturas ----------
const floorTex = () => TX.floor ||= tex(512, 512, (g, w, h) => { g.fillStyle = '#c9c3b8'; g.fillRect(0, 0, w, h); const r = rng(7); const s = 128;
  for (let y = 0; y < h; y += s) for (let x = 0; x < w; x += s) { const v = 196 + r() * 18; g.fillStyle = `rgb(${v},${v - 5},${v - 13})`; g.fillRect(x + 2, y + 2, s - 4, s - 4); for (let i = 0; i < 30; i++) { g.fillStyle = `rgba(120,110,95,${r() * 0.12})`; g.fillRect(x + r() * s, y + r() * s, 2 + r() * 14, 1 + r() * 3); } }
  g.fillStyle = 'rgba(80,72,60,.5)'; for (let i = 0; i <= w; i += s) { g.fillRect(i - 2, 0, 4, h); g.fillRect(0, i - 2, w, 4); } }, [8, 40]);
const shutterTex = () => TX.shut ||= tex(256, 256, (g, w, h) => { g.fillStyle = '#8d939b'; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 16) { const gr = g.createLinearGradient(0, y, 0, y + 16); gr.addColorStop(0, '#b3b9c1'); gr.addColorStop(0.5, '#7d838b'); gr.addColorStop(1, '#5b6068'); g.fillStyle = gr; g.fillRect(0, y, w, 16); }
  const r = rng(2); for (let i = 0; i < 40; i++) { g.fillStyle = `rgba(40,30,20,${r() * 0.12})`; g.fillRect(r() * w, r() * h, 2 + r() * 30, 2 + r() * 8); } }, [2, 3]);
const wallTex = (base) => TX['w' + base] ||= tex(256, 256, (g, w, h) => { g.fillStyle = base; g.fillRect(0, 0, w, h); const r = rng(3); for (let i = 0; i < 160; i++) { g.fillStyle = `rgba(0,0,0,${r() * 0.04})`; g.fillRect(r() * w, r() * h, 4 + r() * 30, 2 + r() * 10); } }, [4, 2]);
function signTex(name, bg, fg) { return TX['s' + name] ||= tex(512, 128, (g, w, h) => { g.fillStyle = bg; g.fillRect(0, 0, w, h); g.fillStyle = fg; g.font = '900 62px sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(name, w / 2, h / 2 + 3); }); }
export const SHOPS = [['MODA LUNA', '#141414', '#f3e6c8'], ['ZAPATERÍA PASO', '#2b1a12', '#ffcf8a'], ['ÓPTICA VISTA', '#0e2338', '#9fd4ff'], ['JUGUETES TITO', '#5a1620', '#ffe08a'], ['PERFUMES AURA', '#1c1430', '#f0c8ff'], ['DEPORTES META', '#0f2a1c', '#b8ffcf'], ['LIBRERÍA PAPEL', '#2a2418', '#f6efe1'], ['ELECTRO NOVA', '#101820', '#7fe7ff']];

// ---------- maniquí ----------
// maniquí({ top, legs, uniform, base:true }) — sin cara, brillante; .head/.neck/.arms[{sh,el}] para posarlo
export function mannequin(o = {}) {
  const g = new THREE.Group(); const sk = T.mat(o.skin || '#e9e3d8', { roughness: 0.32, metalness: 0.05 });
  const top = o.uniform ? m(UNIFORM) : o.top ? m(o.top) : sk, legs = o.uniform ? m(UNIFORM2) : o.legs ? m(o.legs) : sk;
  if (o.base !== false) { g.add(T.cyl(0.22, 0.24, 0.03, m('#2a2c30', { metalness: 0.6, roughness: 0.3 }), 0, 0.015, 0, 20)); g.add(T.cyl(0.015, 0.015, 0.9, m('#9a9ea6', { metalness: 0.8, roughness: 0.25 }), 0, 0.45, -0.06, 8)); }
  const body = new THREE.Group(); body.position.y = 0.95; g.add(body);
  for (const s of [-1, 1]) { const hp = new THREE.Group(); hp.position.set(s * 0.09, 0, 0); body.add(hp); const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.065, 0.045, 0.92, 10), legs); leg.position.y = -0.46; leg.castShadow = true; hp.add(leg); hp.add(rb(0.09, 0.05, 0.2, o.uniform ? '#0b0c0f' : sk, 0, -0.93, 0.04, 0.02)); hp.rotation.z = s * 0.03; }
  const hips = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.13, 0.18, 12), legs); hips.position.y = 0.04; body.add(hips);
  const torso = new THREE.Group(); body.add(torso);
  const ch = new THREE.Mesh(new THREE.CylinderGeometry(0.19, 0.13, 0.55, 12), top); ch.position.y = 0.4; ch.scale.z = 0.72; ch.castShadow = true; torso.add(ch);
  const sh = new THREE.Mesh(new THREE.SphereGeometry(0.2, 14, 10), top); sh.scale.set(1.08, 0.42, 0.7); sh.position.y = 0.66; torso.add(sh);
  if (o.uniform) { torso.add(bx(0.06, 0.04, 0.01, T.mat('#c9a24a', { metalness: 0.7, roughness: 0.35 }), 0.08, 0.55, 0.14)); torso.add(bx(0.09, 0.05, 0.008, '#e8e6df', -0.08, 0.56, 0.138)); torso.add(bx(0.02, 0.45, 0.01, '#0d111c', 0, 0.42, 0.14)); }
  const neck = new THREE.Group(); neck.position.y = 0.74; torso.add(neck); neck.add(T.cyl(0.04, 0.045, 0.12, sk, 0, 0.05, 0, 10));
  const head = new THREE.Group(); head.position.y = 0.2; neck.add(head); const hd = new THREE.Mesh(new THREE.SphereGeometry(0.11, 18, 14), sk); hd.scale.set(0.9, 1.18, 0.98); hd.castShadow = true; head.add(hd);
  if (o.uniform) { head.add(T.cyl(0.115, 0.11, 0.07, m(UNIFORM), 0, 0.1, 0, 14)); const brim = rb(0.2, 0.015, 0.09, '#0b0e18', 0, 0.075, 0.1, 0.006); head.add(brim); head.add(bx(0.04, 0.025, 0.01, T.mat('#c9a24a', { metalness: 0.7 }), 0, 0.11, 0.115)); }
  const arms = []; for (const s of [-1, 1]) { const a = new THREE.Group(); a.position.set(s * 0.21, 0.64, 0); torso.add(a); const u = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.038, 0.3, 8), top); u.position.y = -0.15; a.add(u);
    const el = new THREE.Group(); el.position.y = -0.3; a.add(el); const f = new THREE.Mesh(new THREE.CylinderGeometry(0.036, 0.03, 0.28, 8), o.uniform || o.top ? top : sk); f.position.y = -0.14; el.add(f); const hand = rb(0.045, 0.1, 0.03, sk, 0, -0.32, 0, 0.014); el.add(hand);
    a.rotation.z = s * 0.12; el.rotation.x = -0.15; arms.push({ sh: a, el }); }
  Object.assign(g, { body, torso, neck, head, arms }); return g;
}
// posturas de escaparate
export function pose(mq, k) { const r = rng(k); mq.arms[0].sh.rotation.x = (r() - 0.5) * 0.8; mq.arms[1].sh.rotation.x = (r() - 0.5) * 0.8; mq.arms[0].el.rotation.x = -r() * 1.2; mq.arms[1].el.rotation.x = -r() * 1.2; mq.neck.rotation.y = (r() - 0.5) * 0.6; mq.torso.rotation.y = (r() - 0.5) * 0.3; }

// ---------- El Encargado ----------
// 2,3 m, traje gris de dependiente antiguo, guantes blancos, cabeza de maniquí lisa con una etiqueta de precio colgando de la frente.
export function encargado(o = {}) {
  const g = new THREE.Group(); const suit = m('#4a4d55'), suit2 = m('#3a3d44'), glove = T.mat('#f2efe8', { roughness: 0.6 }), sk = T.mat('#ece6da', { roughness: 0.3, metalness: 0.05 });
  for (const s of [-1, 1]) { const lg = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.05, 1.0, 8), suit2); lg.position.set(s * 0.09, 0.5, 0); lg.castShadow = true; g.add(lg); g.add(rb(0.1, 0.06, 0.26, '#0c0c0e', s * 0.09, 0.03, 0.06, 0.02)); }
  const upper = new THREE.Group(); upper.position.y = 1.0; g.add(upper);
  const coat = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.17, 0.95, 10), suit); coat.position.y = 0.45; coat.scale.z = 0.7; coat.castShadow = true; upper.add(coat);
  const sh = new THREE.Mesh(new THREE.SphereGeometry(0.22, 14, 10), suit); sh.scale.set(1.15, 0.38, 0.7); sh.position.y = 0.9; upper.add(sh);
  for (const s of [-1, 1]) { const lap = bx(0.08, 0.34, 0.012, suit2, s * 0.06, 0.72, 0.145); lap.rotation.z = s * 0.22; upper.add(lap); }
  upper.add(bx(0.07, 0.3, 0.01, '#e9e6df', 0, 0.72, 0.142)); upper.add(bx(0.03, 0.22, 0.012, '#5a1620', 0, 0.68, 0.148));
  for (let i = 0; i < 5; i++) { const pin = T.cyl(0.004, 0.004, 0.06, m('#cfd3da', { metalness: 0.9, roughness: 0.2 }), -0.14 + (i % 3) * 0.012, 0.78 + i * 0.015, 0.14, 4); pin.rotation.z = 0.6; upper.add(pin); }
  const neck = new THREE.Group(); neck.position.y = 1.0; upper.add(neck); neck.add(T.cyl(0.045, 0.05, 0.18, sk, 0, 0.07, 0, 10));
  const head = new THREE.Group(); head.position.y = 0.27; neck.add(head); const hd = new THREE.Mesh(new THREE.SphereGeometry(0.13, 20, 16), sk); hd.scale.set(0.88, 1.22, 0.98); hd.castShadow = true; head.add(hd);
  // etiqueta de precio colgando de un hilo
  const tag = new THREE.Group(); tag.position.set(0, 0.1, 0.12); head.add(tag);
  tag.add(new THREE.Mesh(new THREE.CylinderGeometry(0.0015, 0.0015, 0.1, 4), m('#a01818'))); tag.children[0].position.y = -0.05;
  const tt = tex(200, 300, (c, w, h) => { c.fillStyle = '#f4efe2'; c.beginPath(); c.moveTo(w / 2, 0); c.lineTo(w, 50); c.lineTo(w, h); c.lineTo(0, h); c.lineTo(0, 50); c.closePath(); c.fill(); c.fillStyle = '#222'; c.beginPath(); c.arc(w / 2, 34, 10, 0, 7); c.fill();
    c.fillStyle = '#1a1a1a'; const r = rng(9); let x = 26; while (x < w - 26) { const ww = 2 + Math.floor(r() * 5); c.fillRect(x, 150, ww, 80); x += ww + 2 + Math.floor(r() * 4); }
    c.font = '700 20px monospace'; c.textAlign = 'center'; c.fillText('0 0 0 0 0 1 3', w / 2, 252); c.font = '900 30px sans-serif'; c.fillStyle = '#a01818'; c.fillText(o.tagText || '— —', w / 2, 110); });
  const card = new THREE.Mesh(new THREE.PlaneGeometry(0.11, 0.165), new THREE.MeshStandardMaterial({ map: tt, side: THREE.DoubleSide, roughness: 0.9, emissive: new THREE.Color('#ffffff'), emissiveMap: tt, emissiveIntensity: 0.35 })); card.position.y = -0.18; tag.add(card);
  const arms = []; for (const s of [-1, 1]) { const a = new THREE.Group(); a.position.set(s * 0.25, 0.88, 0); upper.add(a); const u = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.045, 0.55, 8), suit); u.position.y = -0.27; a.add(u);
    const el = new THREE.Group(); el.position.y = -0.55; a.add(el); const f = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.04, 0.5, 8), suit); f.position.y = -0.25; el.add(f);
    el.add(rb(0.07, 0.14, 0.04, glove, 0, -0.56, 0, 0.02)); for (let k = 0; k < 4; k++) el.add(rb(0.012, 0.15, 0.012, glove, -0.022 + k * 0.015, -0.7, 0.008, 0.005));
    a.rotation.z = s * 0.06; arms.push({ sh: a, el }); }
  const fl = new THREE.PointLight('#dfe6ff', o.faceLight ?? 0.9, 2.2, 1.6); fl.position.set(0, 2.2, 0.7); g.add(fl);
  Object.assign(g, { upper, neck, head, tag, arms, faceLight: fl }); return g;
}

// ---------- Ramírez (guardia veterano) ----------
export function ramirez(o = {}) {
  const p = L.person({ top: UNIFORM, legs: UNIFORM2, shirt: '#c9d2df', hair: 'short', hairColor: '#cfcac2', skin: '#c99878', seated: o.seated, ...o });
  p.head.add(rb(0.12, 0.03, 0.03, '#d9d4cc', 0, -0.035, 0.13, 0.01));                     // bigote canoso
  p.head.add(T.cyl(0.15, 0.145, 0.08, m(UNIFORM), 0, 0.19, -0.005, 14)); p.head.add(rb(0.22, 0.016, 0.1, '#0b0e18', 0, 0.155, 0.12, 0.006)); p.head.add(bx(0.05, 0.03, 0.01, T.mat('#c9a24a', { metalness: 0.7 }), 0, 0.2, 0.15));
  p.torso.add(bx(0.07, 0.05, 0.01, T.mat('#c9a24a', { metalness: 0.7, roughness: 0.35 }), 0.11, 0.5, 0.128)); p.torso.add(bx(0.1, 0.05, 0.008, '#e8e6df', -0.11, 0.5, 0.128));
  p.torso.add(rb(0.07, 0.13, 0.04, '#111', 0.2, 0.1, 0.1, 0.01));                         // radio en el cinturón
  return p;
}
export function walkie() { const g = new THREE.Group(); g.add(rb(0.07, 0.15, 0.035, '#15171b', 0, 0.075, 0, 0.012)); g.add(T.cyl(0.008, 0.01, 0.12, m('#0c0d10'), 0.022, 0.2, 0, 8));
  const grill = tex(64, 64, (c, w, h) => { c.fillStyle = '#1b1d22'; c.fillRect(0, 0, w, h); c.fillStyle = '#050608'; for (let y = 6; y < h; y += 8) c.fillRect(6, y, w - 12, 3); }); const gp = new THREE.Mesh(new THREE.PlaneGeometry(0.05, 0.06), new THREE.MeshStandardMaterial({ map: grill })); gp.position.set(0, 0.06, 0.0181); g.add(gp);
  const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.044, 0.024), glow('#7dff9a', 0.6)); scr.position.set(0, 0.118, 0.0181); g.add(scr);
  const led = new THREE.Mesh(new THREE.SphereGeometry(0.006, 8, 6), glow('#ff2020', 0)); led.position.set(-0.022, 0.155, 0.012); g.add(led); g.add(T.cyl(0.009, 0.009, 0.012, m('#333'), -0.018, 0.156, 0, 10));
  const pl = new THREE.PointLight('#ff3030', 0, 0.25, 2); pl.position.set(-0.03, 0.17, 0.03); g.add(pl);
  g.set = (on) => { led.material.emissiveIntensity = on ? 3 : 0.2; pl.intensity = on ? 0.06 : 0; }; return g; }
export function cup() { const g = new THREE.Group(); g.add(T.cyl(0.04, 0.03, 0.11, m('#f1ece2'), 0, 0.055, 0, 16)); g.add(T.cyl(0.042, 0.042, 0.015, m('#3a2618'), 0, 0.112, 0, 16)); g.add(T.cyl(0.0405, 0.0405, 0.03, m('#8a5a2a'), 0, 0.06, 0, 16)); return g; }
export function flashlight() { const g = new THREE.Group(); const f = T.cyl(0.02, 0.026, 0.22, m('#22252b', { metalness: 0.6, roughness: 0.4 }), 0, 0, 0, 12); f.rotation.x = Math.PI / 2; g.add(f);
  const lens = new THREE.Mesh(new THREE.CircleGeometry(0.024, 16), glow('#fff4d6', 0)); lens.position.z = 0.111; g.add(lens);
  const sp = new THREE.SpotLight('#fff1cf', 0, 14, 0.32, 0.45, 1.4); sp.position.z = 0.12; sp.target.position.set(0, 0, 3); g.add(sp, sp.target);
  g.set = (k) => { lens.material.emissiveIntensity = 4 * k; sp.intensity = 14 * k; }; return g; }

// ---------- pasillo del centro comercial ----------
// eje del pasillo: -z. Tiendas en x=±7 (planta baja y primer piso), escalera eléctrica en el centro.
export function corridor(o = {}) {
  const g = new THREE.Group(); const Z0 = 6, Z1 = -64, WID = 14, UP = 4.6, ROOF = 9.4;
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(WID, Z0 - Z1), new THREE.MeshStandardMaterial({ map: floorTex(), roughness: 0.22, metalness: 0.15 })); floor.rotation.x = -Math.PI / 2; floor.position.z = (Z0 + Z1) / 2; floor.receiveShadow = true; g.add(floor);
  const shops = [], shutters = [], windows = [];
  for (const s of [-1, 1]) {
    for (let k = 0; k < 10; k++) { const zc = Z0 - 4 - k * 6.8; const idx = (k * 2 + (s > 0 ? 1 : 0)) % SHOPS.length; const [name, bg, fg] = SHOPS[idx];
      for (const [y0, floorN] of [[0, 0], [UP, 1]]) { if (floorN === 1 && k % 3 === 2) continue;
        const sh = new THREE.Group(); sh.position.set(s * WID / 2, y0, zc); g.add(sh);
        sh.add(bx(0.4, 3.6, 0.5, wallTex('#d8d2c6'), 0, 1.8, 3.15)); sh.add(bx(0.4, 0.8, 6.8, '#cfc8bb', 0, 3.8, 0));
        const sign = new THREE.Mesh(new THREE.PlaneGeometry(3.4, 0.6), new THREE.MeshStandardMaterial({ map: signTex(name, bg, fg), emissive: new THREE.Color('#ffffff'), emissiveMap: signTex(name, bg, fg), emissiveIntensity: o.signs ?? 0.55 })); sign.rotation.y = -s * Math.PI / 2; sign.position.set(-s * 0.21, 3.8, 0); sh.add(sign);
        // interior iluminado + vitrina
        const lit = (k + floorN + (s > 0 ? 1 : 0)) % 3 !== 0;
        const back = new THREE.Mesh(new THREE.PlaneGeometry(6.0, 3.4), new THREE.MeshStandardMaterial({ map: wallTex(lit ? '#efe3c8' : '#3a3a40'), emissive: new THREE.Color(lit ? '#ffe2b0' : '#000'), emissiveIntensity: lit ? 0.22 : 0, roughness: 1 })); back.rotation.y = -s * Math.PI / 2; back.position.set(s * 3.2, 1.7, 0); sh.add(back);
        const fl = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 6.0), m(lit ? '#8a7a66' : '#2a2a2e')); fl.rotation.x = -Math.PI / 2; fl.position.set(s * 1.6, 0.01, 0); sh.add(fl);
        for (const zz of [-3.4, 3.4]) { const sw = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 3.4), m('#bdb4a4')); sw.position.set(s * 1.6, 1.7, zz); sw.rotation.y = zz > 0 ? Math.PI : 0; sh.add(sw); }
        if (lit && k <= (o.litShops ?? 3)) { const pl = new THREE.PointLight('#ffd9a0', o.shopLight ?? 2.2, 6, 1.6); pl.position.set(s * 1.4, 2.9, 0); sh.add(pl); }
        const glass = new THREE.Mesh(new THREE.PlaneGeometry(6.0, 3.1), new THREE.MeshStandardMaterial({ color: '#0d1420', roughness: 0.05, metalness: 0.5, transparent: true, opacity: 0.22 })); glass.rotation.y = -s * Math.PI / 2; glass.position.set(-s * 0.02, 1.55, 0); sh.add(glass);
        const mqs = []; if (lit || floorN === 0) for (let q = 0; q < 3; q++) { const mq = mannequin({ top: ['#7a2f3a', '#2f4a6a', '#c9b27a', '#3d5a40', '#e5ddd0'][(k + q) % 5], legs: ['#222', '#3a3f4a', '#d8d0c0'][(k + q) % 3] }); mq.position.set(s * 0.9, 0, -1.8 + q * 1.8); mq.rotation.y = -s * Math.PI / 2 + (q - 1) * 0.25; pose(mq, k * 7 + q); sh.add(mq); mqs.push(mq); }
        // cortina metálica (baja desde arriba): .set(k 0..1)
        const shutter = new THREE.Mesh(new THREE.PlaneGeometry(6.0, 3.3), new THREE.MeshStandardMaterial({ map: shutterTex(), roughness: 0.55, metalness: 0.55, side: THREE.DoubleSide })); shutter.rotation.y = -s * Math.PI / 2;
        const box = bx(0.35, 0.3, 6.0, '#6f747b', -s * 0.1, 3.3, 0); sh.add(box); sh.add(shutter);
        shutter.set = (kk) => { kk = clamp(kk); shutter.visible = kk > 0.01; shutter.scale.y = Math.max(0.001, kk); shutter.position.set(-s * 0.12, 3.3 - 1.65 * kk, 0); }; shutter.set(o.shut ?? 0);
        shops.push({ g: sh, s, k, floorN, zc, mqs, lit, name }); shutters.push(shutter); windows.push(glass); }
    }
    // primer piso: pasarela, barandilla de cristal, luces empotradas
    const deck = bx(3.0, 0.35, Z0 - Z1, '#d9d3c7', s * (WID / 2 - 1.5), UP - 0.17, (Z0 + Z1) / 2); g.add(deck);
    g.add(bx(0.06, 0.06, Z0 - Z1, m('#b8bcc2', { metalness: 0.8, roughness: 0.25 }), s * (WID / 2 - 3.0), UP + 1.05, (Z0 + Z1) / 2));
    const rail = new THREE.Mesh(new THREE.PlaneGeometry(Z0 - Z1, 1.0), new THREE.MeshStandardMaterial({ color: '#a8c4d0', transparent: true, opacity: 0.16, roughness: 0.05, side: THREE.DoubleSide })); rail.rotation.y = Math.PI / 2; rail.position.set(s * (WID / 2 - 3.0), UP + 0.52, (Z0 + Z1) / 2); g.add(rail);
    for (let z = Z0 - 2; z > Z1; z -= 4) { const dl = new THREE.Mesh(new THREE.CircleGeometry(0.12, 16), glow('#fff6e2', 2.2)); dl.rotation.x = Math.PI / 2; dl.position.set(s * (WID / 2 - 1.5), UP - 0.36, z); g.add(dl); }
    for (let z = Z0 - 4; z > -34; z -= 12) { const pl = new THREE.PointLight('#f6ecda', o.deckLight ?? 3.0, 9, 1.4); pl.position.set(s * (WID / 2 - 1.6), UP - 0.6, z); g.add(pl); }
    for (let z = Z0 - 7; z > Z1; z -= 13.6) g.add(T.cyl(0.22, 0.22, UP, m('#cfc8bb'), s * (WID / 2 - 3.0), UP / 2, z, 16));
  }
  // techo con lucernario (noche)
  g.add(bx(WID, 0.3, Z0 - Z1, '#b9b3a8', 0, ROOF, (Z0 + Z1) / 2));
  const sky = new THREE.Mesh(new THREE.PlaneGeometry(WID - 6, Z0 - Z1 - 4), new THREE.MeshBasicMaterial({ color: '#16233c' })); sky.rotation.x = Math.PI / 2; sky.position.set(0, ROOF - 0.16, (Z0 + Z1) / 2); g.add(sky);
  for (let z = Z0 - 3; z > Z1; z -= 3.5) g.add(bx(WID - 6, 0.12, 0.12, '#7c8088', 0, ROOF - 0.25, z));
  // lámparas colgantes del atrio
  const lamps = []; for (let z = Z0 - 10; z > -45; z -= 16) { const lg = new THREE.Group(); lg.position.set(0, ROOF - 2.6, z); g.add(lg); lg.add(T.cyl(0.01, 0.01, 2.4, m('#333'), 0, 1.3, 0, 4)); lg.add(T.cyl(0.5, 0.7, 0.3, m('#e8e0cc', { side: THREE.DoubleSide }), 0, 0, 0, 20));
    const b = new THREE.Mesh(new THREE.SphereGeometry(0.2, 12, 8), glow('#fff0d0', 2.5)); b.position.y = -0.1; lg.add(b); const pl = new THREE.PointLight('#ffe6c0', o.lampLight ?? 5, 16, 1.3); pl.position.y = -0.4; lg.add(pl); lamps.push({ b, pl }); }
  // entrada principal (z = Z0): puertas de cristal, cortina metálica a medio bajar y el estacionamiento afuera
  const ent = new THREE.Group(); ent.position.z = Z0; g.add(ent);
  for (const s of [-1, 1]) ent.add(bx(4.6, UP * 2, 0.4, wallTex('#d8d2c6'), s * 4.7, UP, 0));
  ent.add(bx(4.8, UP * 2 - 3.4, 0.4, wallTex('#d8d2c6'), 0, 3.4 + (UP * 2 - 3.4) / 2, 0));
  const eg = new THREE.Mesh(new THREE.PlaneGeometry(4.8, 3.4), new THREE.MeshStandardMaterial({ color: '#0d1420', roughness: 0.05, metalness: 0.5, transparent: true, opacity: 0.25 })); eg.position.set(0, 1.7, 0); ent.add(eg);
  for (const x of [-1.2, 0, 1.2]) ent.add(bx(0.06, 3.4, 0.08, m('#9aa0a8', { metalness: 0.7, roughness: 0.3 }), x, 1.7, 0));
  ent.add(bx(5.0, 0.35, 0.5, '#6f747b', 0, 3.3, -0.1)); const es = new THREE.Mesh(new THREE.PlaneGeometry(4.8, 3.3), new THREE.MeshStandardMaterial({ map: shutterTex(), roughness: 0.55, metalness: 0.55, side: THREE.DoubleSide })); ent.add(es);
  es.set = (kk) => { kk = clamp(kk); es.visible = kk > 0.01; es.scale.y = Math.max(0.001, kk); es.position.set(0, 3.3 - 1.65 * kk, -0.25); }; es.set(o.entShut ?? 0.55);
  const ent2 = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 0.6), new THREE.MeshStandardMaterial({ map: signTex('GALERÍAS AURORA', '#0e1a2c', '#ffd98a'), emissive: new THREE.Color('#fff'), emissiveMap: signTex('GALERÍAS AURORA', '#0e1a2c', '#ffd98a'), emissiveIntensity: 0.6 })); ent2.position.set(0, 4.2, -0.22); ent2.rotation.y = Math.PI; ent.add(ent2);
  const park = new THREE.Mesh(new THREE.PlaneGeometry(60, 40), m('#1b1d22', { roughness: 0.9 })); park.rotation.x = -Math.PI / 2; park.position.set(0, 0, 20); ent.add(park);
  for (let i = 0; i < 6; i++) { const x = -12 + i * 5; for (let z of [6, 14]) ent.add(bx(0.12, 0.01, 4.5, '#c9c3b0', x, 0.01, z)); }
  for (const [x, z] of [[-6, 10], [6, 10], [0, 22], [-12, 20], [12, 20]]) { ent.add(T.cyl(0.06, 0.08, 6, m('#2a2d33'), x, 3, z, 8)); const hd = bx(0.8, 0.12, 0.3, '#2a2d33', x, 6, z); ent.add(hd); const b = new THREE.Mesh(new THREE.PlaneGeometry(0.6, 0.2), glow('#ffb35a', 3)); b.rotation.x = Math.PI / 2; b.position.set(x, 5.93, z); ent.add(b); const pl = new THREE.PointLight('#ffae55', 4, 12, 1.5); pl.position.set(x, 5.6, z); ent.add(pl); }
  for (const [x, z, c] of [[-4, 8.5, '#5a1620'], [3.5, 15.5, '#2f4a6a']]) { const car = new THREE.Group(); car.position.set(x, 0, z); ent.add(car); car.add(rb(1.8, 0.7, 4.2, c, 0, 0.55, 0, 0.15)); car.add(rb(1.6, 0.6, 2.2, m('#10151d', { roughness: 0.1, metalness: 0.6 }), 0, 1.15, -0.2, 0.12)); for (const [a, b2] of [[-0.85, 1.3], [0.85, 1.3], [-0.85, -1.3], [0.85, -1.3]]) car.add(T.cyl(0.33, 0.33, 0.24, m('#0c0c0e'), a, 0.33, b2, 12).rotateZ(Math.PI / 2)); }
  const back = bx(WID, ROOF, 0.4, wallTex('#cfc8bb'), 0, ROOF / 2, Z1); g.add(back);
  g.userData_ent = es;
  // escalera eléctrica en el centro (sube hacia -z)
  const esc = new THREE.Group(); esc.position.set(0, 0, -24); g.add(esc); const len = 9.2, ang = Math.atan2(UP, 8);
  const stepsTex = tex(64, 256, (c, w, h) => { c.fillStyle = '#5b6068'; c.fillRect(0, 0, w, h); c.fillStyle = '#2a2d33'; for (let y = 0; y < h; y += 16) c.fillRect(0, y, w, 5); c.fillStyle = '#e8c23a'; c.fillRect(0, 0, 4, h); c.fillRect(w - 4, 0, 4, h); }, [1, 10]);
  const ramp = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.1, len), new THREE.MeshStandardMaterial({ map: stepsTex, roughness: 0.5, metalness: 0.5 })); ramp.rotation.x = ang; ramp.position.set(0, UP / 2, -4); esc.add(ramp);
  for (const s of [-1, 1]) { const side = bx(0.12, 1.0, len, m('#c4c9cf', { metalness: 0.7, roughness: 0.3 }), s * 0.68, UP / 2 + 0.45, -4); side.rotation.x = ang; esc.add(side); const hr = bx(0.1, 0.08, len, '#111', s * 0.68, UP / 2 + 1.0, -4); hr.rotation.x = ang; esc.add(hr); }
  // carteles de salida
  for (const z of [-10, -40]) { const ex = new THREE.Mesh(new THREE.PlaneGeometry(0.6, 0.22), new THREE.MeshBasicMaterial({ map: tex(256, 96, (c, w, h) => { c.fillStyle = '#0b8a3a'; c.fillRect(0, 0, w, h); c.fillStyle = '#fff'; c.font = '900 52px sans-serif'; c.textAlign = 'center'; c.fillText('SALIDA', w / 2, 66); }), toneMapped: false })); ex.position.set(0, UP - 0.6, z); g.add(ex); }
  // bancos y macetas
  for (let z = -6; z > Z1; z -= 14) { g.add(rb(1.8, 0.45, 0.5, '#6b4a33', -2.6, 0.22, z, 0.06)); g.add(T.cyl(0.35, 0.3, 0.6, m('#d8d0c2'), 2.6, 0.3, z - 3, 14)); { const pt = new THREE.Mesh(new THREE.SphereGeometry(0.6, 10, 8), m('#2f5a3a', { flat: true })); pt.position.set(2.6, 1.0, z - 3); g.add(pt); } }
  // altavoces del techo (bajo la pasarela)
  const speakers = []; for (const s of [-1, 1]) for (let z = Z0 - 6; z > Z1; z -= 10) { const sp = T.cyl(0.16, 0.16, 0.05, m('#eeeae2'), s * (WID / 2 - 1.2), UP - 0.37, z, 24); g.add(sp);
    const gr = new THREE.Mesh(new THREE.CircleGeometry(0.135, 24), new THREE.MeshStandardMaterial({ map: TX.grille ||= tex(128, 128, (c, w) => { c.fillStyle = '#d8d4cc'; c.fillRect(0, 0, w, w); c.fillStyle = '#4a4a4a'; for (let y = 8; y < w; y += 11) for (let x = 8; x < w; x += 11) { c.beginPath(); c.arc(x, y, 3.2, 0, 7); c.fill(); } }) })); gr.rotation.x = Math.PI / 2; gr.position.set(s * (WID / 2 - 1.2), UP - 0.396, z); g.add(gr); speakers.push(sp); }
  g.userData = { shops, shutters, lamps, speakers, UP, ROOF, Z0, Z1, entShutter: g.userData_ent, esc, ramp, stepsTex }; return g;
}

// ---------- sala de cámaras ----------
// monitores con imágenes «de cámara» pintadas (no renderiza otras cámaras: barato y nítido). Origen en el centro de la sala.
export function controlRoom(o = {}) {
  const g = new THREE.Group(); const Wd = 4.6, D = 4.2, Hh = 2.7;
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(Wd, D), new THREE.MeshStandardMaterial({ map: T.tiles('#4a4e56', 6, [2, 2]), roughness: 0.7 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; g.add(fl);
  const wm = new THREE.MeshStandardMaterial({ map: wallTex('#8d9096'), roughness: 0.95 });
  g.add(bx(Wd, Hh, 0.1, wm, 0, Hh / 2, -D / 2)); g.add(bx(0.1, Hh, D, wm, -Wd / 2, Hh / 2, 0)); g.add(bx(0.1, Hh, D, wm, Wd / 2, Hh / 2, 0)); g.add(bx(Wd, 0.1, D, '#6c6f75', 0, Hh, 0));
  g.add(bx(Wd * 0.39, Hh, 0.1, wm, -1.4, Hh / 2, D / 2)); g.add(bx(Wd * 0.3, Hh, 0.1, wm, 1.6, Hh / 2, D / 2)); g.add(bx(1.0, 0.5, 0.1, wm, 0.25, Hh - 0.25, D / 2));
  const door = bx(0.95, 2.15, 0.05, '#5a5f68', 0.25, 1.075, D / 2 + 0.02); g.add(door);
  // escritorio + consola
  g.add(rb(3.6, 0.06, 0.9, '#3a3d44', 0, 0.76, -1.4, 0.02)); g.add(bx(3.6, 0.7, 0.05, '#2a2c31', 0, 0.38, -1.82)); for (const x of [-1.7, 1.7]) g.add(bx(0.05, 0.74, 0.85, '#2a2c31', x, 0.37, -1.4));
  g.add(rb(0.5, 0.025, 0.18, '#1b1c20', -0.3, 0.8, -1.2, 0.008)); g.add(rb(0.09, 0.025, 0.13, '#1b1c20', 0.15, 0.79, -1.2, 0.02));
  // pared de monitores 3×2 (+ uno grande)
  const mons = []; const cv = []; const cams = o.cams || ['CAM 01', 'CAM 02', 'CAM 03', 'CAM 05', 'CAM 07', 'CAM 09'];
  for (let i = 0; i < 6; i++) { const col = i % 3, row = Math.floor(i / 3); const x = -1.05 + col * 1.05, y = 1.95 - row * 0.62;
    g.add(rb(0.98, 0.58, 0.12, '#17181c', x, y, -1.95, 0.02)); const c = document.createElement('canvas'); c.width = 320; c.height = 180; const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace;
    const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 0.5), new THREE.MeshBasicMaterial({ map: tx, toneMapped: false, color: new THREE.Color(o.monK ?? 0.85, o.monK ?? 0.85, o.monK ?? 0.85) })); scr.position.set(x, y, -1.885); g.add(scr); mons.push({ scr, tx, c, name: cams[i] }); }
  const mpl = new THREE.PointLight('#9fc0ff', o.monLight ?? 1.6, 4, 1.5); mpl.position.set(0, 1.6, -1.2); g.add(mpl);
  // lámpara de techo (fluorescente)
  const tube = bx(1.2, 0.05, 0.16, glow('#eef4ff', o.tube ?? 1.6), 0, Hh - 0.07, 0.2); g.add(tube); const tl = new THREE.PointLight('#e6eeff', o.tubeLight ?? 2.4, 7, 1.4); tl.position.set(0, Hh - 0.3, 0.2); g.add(tl);
  // silla
  const chair = new THREE.Group(); chair.position.set(0, 0, -0.6); g.add(chair); chair.add(rb(0.5, 0.08, 0.5, '#1c1d21', 0, 0.48, 0, 0.03)); chair.add(rb(0.5, 0.6, 0.08, '#1c1d21', 0, 0.85, 0.24, 0.03)); chair.add(T.cyl(0.03, 0.03, 0.42, m('#555'), 0, 0.25, 0, 8)); chair.add(T.cyl(0.28, 0.28, 0.03, m('#222'), 0, 0.03, 0, 10));
  // objetos sobre la mesa
  const wk = walkie(); wk.position.set(0.55, 0.79, -1.25); wk.rotation.y = -0.3; g.add(wk);
  const thermos = T.cyl(0.05, 0.05, 0.28, m('#7a1d1d', { metalness: 0.3, roughness: 0.4 }), 1.0, 0.93, -1.5, 14); g.add(thermos);
  const cp = cup(); cp.position.set(-0.95, 0.79, -1.15); g.add(cp);
  const cal = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.7), new THREE.MeshStandardMaterial({ map: tex(200, 280, (c, w, h) => { c.fillStyle = '#f2ede2'; c.fillRect(0, 0, w, h); c.fillStyle = '#a01818'; c.fillRect(0, 0, w, 50); c.fillStyle = '#fff'; c.font = '900 30px sans-serif'; c.textAlign = 'center'; c.fillText('DICIEMBRE', w / 2, 36); c.fillStyle = '#333'; c.font = '600 18px sans-serif'; for (let d = 1; d <= 31; d++) c.fillText(String(d), 22 + ((d - 1) % 7) * 26, 80 + Math.floor((d - 1) / 7) * 38); c.strokeStyle = '#a01818'; c.lineWidth = 3; c.beginPath(); c.arc(22 + 5 * 26, 80 + 1 * 38 - 6, 14, 0, 7); c.stroke(); }) })); cal.position.set(-2.24, 1.6, -0.6); cal.rotation.y = Math.PI / 2; g.add(cal);
  const rules = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.56), new THREE.MeshStandardMaterial({ map: tex(210, 280, (c, w, h) => { c.fillStyle = '#efe9da'; c.fillRect(0, 0, w, h); c.fillStyle = '#1d2740'; c.fillRect(0, 0, w, 44); c.fillStyle = '#fff'; c.font = '900 22px sans-serif'; c.textAlign = 'center'; c.fillText('PROTOCOLO NOCTURNO', w / 2, 30); c.fillStyle = '#222'; c.textAlign = 'left'; c.font = '700 17px sans-serif'; ['1. CUENTA LOS MANIQUÍES', '   DE LA CAM 07: 12', '2. MÚSICA = NO TE MUEVAS', '3. NADIE ENTRA DESPUÉS', '   DEL CIERRE'].forEach((l, i) => c.fillText(l, 12, 80 + i * 34)); }) })); rules.position.set(2.24, 1.5, -0.9); rules.rotation.y = -Math.PI / 2; g.add(rules);
  g.userData = { mons, wk, thermos, cup: cp, chair, door, tube, tl, mpl }; return g;
}
// pinta las pantallas de la sala (imágenes simples de cámara)
export function paintMonitors(room, t, o = {}) { const r = rng(Math.floor(t * 8)); for (const mo of room.userData.mons) { const c = mo.c.getContext('2d'), w = 320, h = 180;
  c.fillStyle = '#20262c'; c.fillRect(0, 0, w, h); const gr = c.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, 'rgba(160,190,170,.35)'); gr.addColorStop(1, 'rgba(20,30,25,.2)'); c.fillStyle = gr; c.fillRect(0, 0, w, h);
  c.fillStyle = 'rgba(200,220,210,.22)'; c.beginPath(); c.moveTo(0, h); c.lineTo(w * 0.35, h * 0.45); c.lineTo(w * 0.65, h * 0.45); c.lineTo(w, h); c.fill();
  if (mo.name === 'CAM 07') { for (let i = 0; i < (o.count || 12); i++) { const x = 30 + (i % 6) * 48, y = 70 + Math.floor(i / 6) * 50; c.fillStyle = 'rgba(235,235,225,.8)'; c.beginPath(); c.arc(x, y, 6, 0, 7); c.fill(); c.fillRect(x - 6, y + 7, 12, 26); } }
  c.fillStyle = `rgba(255,255,255,${0.04 + r() * 0.03})`; for (let y = 0; y < h; y += 3) c.fillRect(0, y, w, 1);
  c.fillStyle = '#fff'; c.font = '700 16px monospace'; c.fillText(mo.name, 8, 20); c.fillStyle = '#ff3030'; c.beginPath(); c.arc(w - 18, 14, 5, 0, 7); c.fill(); c.fillStyle = '#fff'; c.fillText(o.clock || '22:05:12', w - 104, h - 10); mo.tx.needsUpdate = true; } }

// ---------- tienda de la CAM 07 (moda, primer piso) ----------
export function storeCam7(o = {}) {
  const g = new THREE.Group(); const Wd = 9, D = 8, Hh = 3.2;
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(Wd, D), new THREE.MeshStandardMaterial({ map: T.planks('#8a6e52', 18, [3, 3]), roughness: 0.6 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; g.add(fl);
  const wm = new THREE.MeshStandardMaterial({ map: wallTex('#e4dccd'), roughness: 1 });
  g.add(bx(Wd, Hh, 0.1, wm, 0, Hh / 2, -D / 2)); g.add(bx(0.1, Hh, D, wm, -Wd / 2, Hh / 2, 0)); g.add(bx(0.1, Hh, D, wm, Wd / 2, Hh / 2, 0)); g.add(bx(Wd, 0.1, D, '#cfc8bb', 0, Hh, 0));
  const sign = new THREE.Mesh(new THREE.PlaneGeometry(3, 0.5), new THREE.MeshStandardMaterial({ map: signTex('MODA LUNA', '#141414', '#f3e6c8'), emissive: new THREE.Color('#fff'), emissiveMap: signTex('MODA LUNA', '#141414', '#f3e6c8'), emissiveIntensity: 0.5 })); sign.position.set(0, 2.6, -D / 2 + 0.06); g.add(sign);
  for (const x of [-3.6, 3.6]) { const rack = new THREE.Group(); rack.position.set(x, 0, -1); g.add(rack); rack.add(T.cyl(0.015, 0.015, 1.5, m('#aaa', { metalness: 0.8 }), -0.8, 0.75, 0, 6)); rack.add(T.cyl(0.015, 0.015, 1.5, m('#aaa', { metalness: 0.8 }), 0.8, 0.75, 0, 6)); const bar = T.cyl(0.012, 0.012, 1.6, m('#aaa', { metalness: 0.8 }), 0, 1.5, 0, 6); bar.rotation.z = Math.PI / 2; rack.add(bar);
    for (let k = 0; k < 7; k++) rack.add(rb(0.04, 0.7, 0.45, ['#7a2f3a', '#2f4a6a', '#c9b27a', '#3d5a40', '#555', '#e5ddd0', '#5a3a6a'][k], -0.6 + k * 0.2, 1.12, 0, 0.01)); rack.rotation.y = Math.PI / 2; }
  for (let i = 0; i < 4; i++) { const pl = new THREE.PointLight('#fff2dc', o.light ?? 3.2, 7, 1.4); pl.position.set(-2.4 + (i % 2) * 4.8, Hh - 0.3, -2 + Math.floor(i / 2) * 3.6); g.add(pl); const dl = new THREE.Mesh(new THREE.CircleGeometry(0.14, 16), glow('#fff6e2', 2)); dl.rotation.x = Math.PI / 2; dl.position.copy(pl.position); dl.position.y = Hh - 0.051; g.add(dl); }
  // 12 maniquíes en 2 filas sobre tarimas
  const mqs = []; const cols = ['#7a2f3a', '#2f4a6a', '#c9b27a', '#3d5a40', '#e5ddd0', '#5a3a6a'];
  for (let i = 0; i < 12; i++) { const row = Math.floor(i / 6), col = i % 6; const mq = mannequin({ top: cols[(i * 5) % 6], legs: ['#222', '#3a3f4a', '#d8d0c0'][i % 3] }); mq.position.set(-2.5 + col * 1.0, 0, -2.2 + row * 1.9); mq.rotation.y = (col - 2.5) * -0.08; pose(mq, i + 3); g.add(mq); mqs.push(mq); }
  g.add(bx(6.4, 0.12, 1.2, '#d8d0c2', 0, 0.06, -2.2)); g.add(bx(6.4, 0.12, 1.2, '#d8d0c2', 0, 0.06, -0.3)); mqs.forEach(q => q.position.y = 0.12);
  // el 13 (de cara a la pared, esquina izquierda) y el 14 (uniforme)
  const m13 = mannequin({ top: '#e5ddd0', legs: '#222' }); m13.position.set(-4.0, 0, 0.8); m13.rotation.y = -Math.PI / 2; m13.visible = false; g.add(m13);
  const m14 = mannequin({ uniform: true }); m14.position.set(-3.35, 0, 1.05); m14.rotation.y = -1.94; m14.visible = false; g.add(m14);
  g.userData = { mqs, m13, m14, Hh, Wd, D }; return g;
}

// ---------- mundo estándar ----------
// coloca los tres sets lejos entre sí para poder cortar entre ellos con el mismo renderer
export const AT = { mall: [0, 0, 0], room: [60, 0, 0], store: [-60, 0, 0] };
export function world(o = {}) {
  const st = T.stage({ fov: o.fov || 50, sky: '#05070c', fog: o.fog || [14, 60], fogColor: '#070910', ambient: o.ambient ?? 0.35, ambientSky: '#6a7aa0', keyIntensity: 0.0, bloom: 0.5, bloomThreshold: 0.85 });
  T.getRenderer().toneMappingExposure = o.exposure ?? 1.0; st.scene.add(st.camera);
  st.sun.castShadow = false; const sets = o.sets || ['mall', 'room', 'store'];
  const mall = sets.includes('mall') ? corridor(o) : null; if (mall) { mall.position.set(...AT.mall); st.add(mall); }
  const room = sets.includes('room') ? controlRoom(o) : null; if (room) { room.position.set(...AT.room); st.add(room); }
  const store = sets.includes('store') ? storeCam7(o) : null; if (store) { store.position.set(...AT.store); st.add(store); }
  const ram = ramirez(); ram.position.set(AT.room[0] + 0.9, 0, -0.2); ram.rotation.y = -0.6; st.add(ram);
  const enc = encargado(o); enc.visible = false; st.add(enc);
  const you = ramirez({ top: UNIFORM, hairColor: '#2a201a', seated: true }); you.head.children.slice(-4).forEach(c => c.visible = false); you.visible = false; st.add(you);   // «tú», visto de espaldas en la foto
  const ds = L.dust(200, [-4, 0.5, -30, 4, 4, 0]); (mall || st.scene).add(ds);
  return { stage: st, mall, room, store, ram, enc, you, dust: ds, dispose: () => st.dispose() };
}
// posición en el mundo de un punto local de un set
export const at = (set, x, y, z) => [AT[set][0] + x, AT[set][1] + y, AT[set][2] + z];
export const cam = (S, fov, pos, look) => { const c = S.stage.camera; c.fov = fov; c.updateProjectionMatrix(); c.position.set(...pos); c.lookAt(...look); return c; };

// ---------- 2D ----------
// imagen de cámara de seguridad: tinte, líneas de escaneo, REC, nombre y reloj
export function cctv(g, t, name, clock, o = {}) {
  g.save(); g.fillStyle = 'rgba(60,90,70,.16)'; g.fillRect(0, 0, W, H); g.globalCompositeOperation = 'multiply'; g.fillStyle = 'rgba(200,225,205,1)'; g.fillRect(0, 0, W, H); g.restore();
  g.fillStyle = 'rgba(255,255,255,.035)'; for (let y = (t * 120) % 6; y < H; y += 6) g.fillRect(0, y, W, 2);
  const by = ((t * 0.25) % 1) * H; const gr = g.createLinearGradient(0, by - 60, 0, by + 60); gr.addColorStop(0, 'rgba(255,255,255,0)'); gr.addColorStop(0.5, 'rgba(255,255,255,.05)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, by - 60, W, 120);
  g.strokeStyle = 'rgba(255,255,255,.75)'; g.lineWidth = 5; const c = 60, s = 90; for (const [x, y, dx, dy] of [[c, c + 300, 1, 1], [W - c, c + 300, -1, 1], [c, H - c - 330, 1, -1], [W - c, H - c - 330, -1, -1]]) { g.beginPath(); g.moveTo(x, y + dy * s); g.lineTo(x, y); g.lineTo(x + dx * s, y); g.stroke(); }
  text(g, name, 100, 420, { size: 44, font: 'monospace', weight: 900, color: '#fff', align: 'left' });
  if (Math.floor(t * 2) % 2 === 0) { g.fillStyle = '#ff2a2a'; g.beginPath(); g.arc(W - 220, 405, 14, 0, 7); g.fill(); } text(g, 'REC', W - 150, 420, { size: 40, font: 'monospace', weight: 900, color: '#fff' });
  text(g, clock, W - 100, H - 420, { size: 46, font: 'monospace', weight: 900, color: '#fff', align: 'right' }); if (o.date !== false) text(g, '14-12 · GALERÍAS AURORA', 100, H - 420, { size: 30, font: 'monospace', weight: 700, color: 'rgba(255,255,255,.8)', align: 'left' });
}
// las 3 reglas: tarjeta grande al anunciarse que luego se encoge y se queda arriba (pila fija)
export const RULES = [['1', 'CUENTA LOS MANIQUÍES: SIEMPRE 12'], ['2', 'SI SUENA LA MÚSICA, NO TE MUEVAS'], ['3', 'NADIE ENTRA DESPUÉS DEL CIERRE']];
export function rulesStack(g, gt, times, o = {}) {
  RULES.forEach(([n, txt], i) => { const t0 = times[i]; if (t0 == null || gt < t0) return; const dt = gt - t0; const big = o.bigFor ?? 2.4;
    const k = ease.inOut(clamp((dt - big) / 0.45)); const pop = ease.outBack(clamp(dt / 0.35));
    const y = lerp(1180, 150 + i * 60, k), sc = lerp(1.0, 0.56, k) * pop, hl = o.highlight === i ? 0.5 + 0.5 * Math.sin(gt * 12) : 0;
    g.save(); g.translate(W / 2, y); g.scale(sc, sc); g.font = `900 44px "${FONTS.ui}"`; const tw = g.measureText(txt).width + 170;
    g.shadowColor = 'rgba(0,0,0,.6)'; g.shadowBlur = 20; g.fillStyle = hl ? `rgba(255,${60 + 120 * (1 - hl)},60,.96)` : 'rgba(200,16,46,.94)'; g.beginPath(); g.roundRect(-tw / 2, -46, tw, 92, 18); g.fill(); g.shadowBlur = 0; g.strokeStyle = '#fff'; g.lineWidth = 4; g.stroke();
    g.fillStyle = '#fff'; g.beginPath(); g.arc(-tw / 2 + 52, 0, 30, 0, 7); g.fill(); text(g, n, -tw / 2 + 52, 2, { size: 42, font: FONTS.ui, weight: 900, color: '#c8102e' }); text(g, txt, 34, 2, { size: 44, font: FONTS.ui, weight: 900, color: '#fff' }); g.restore(); });
}
// subtítulos sincronizados con las palabras reales de la voz (whisper): reparte el texto del guion sobre los tiempos medidos.
// Mismo estilo que LA CIRCULAR: trozos de 2–4 palabras, palabra activa en blanco con «pop».
export function captionClip(g, gt, clip, o = {}) {
  const t0 = clip.t, t1 = clip.t + clip.d; const until = o.until ?? t1 + 0.3; if (gt < t0 - 0.05 || gt >= until) return;
  const ws = clip.words, words = clip.text.split(' '), n = words.length;
  const times = words.map((_, i) => { if (!ws.length) return t0 + (i / n) * (t1 - t0); const f = (i / n) * ws.length; const j = Math.min(ws.length - 1, Math.floor(f)); return lerp(ws[j].s, ws[j].e, f - j); });
  let cur = 0; for (let i = 0; i < n; i++) if (gt >= times[i]) cur = i;
  const P = /[.,…:»?!]$/; const chunks = []; let ch = [], len = 0; words.forEach((w, i) => { if (ch.length && (ch.length >= 4 || len + w.length > 17)) { chunks.push(ch); ch = []; len = 0; } ch.push(i); len += w.length + 1; if (P.test(w)) { chunks.push(ch); ch = []; len = 0; } }); if (ch.length) chunks.push(ch);
  for (let i = chunks.length - 1; i > 0; i--) if (chunks[i].length === 1 && chunks[i - 1].reduce((q, j) => q + words[j].length + 1, 0) + words[chunks[i][0]].length <= 22 && !P.test(words[chunks[i - 1].at(-1)])) { chunks[i - 1].push(...chunks[i]); chunks.splice(i, 1); }
  const chunk = chunks.find(c => c.includes(cur)); const y = o.y ?? 560, size = o.size ?? 80;
  g.save(); g.font = `900 ${size}px "${FONTS.ui}"`; const sp = g.measureText(' ').width; const wd = chunk.map(j => g.measureText(words[j]).width); g.restore();
  let x = W / 2 - (wd.reduce((a, b) => a + b, 0) + sp * (chunk.length - 1)) / 2;
  chunk.forEach((j, k) => { const act = j === cur; const pop = act ? 1 + 0.07 * Math.exp(-(gt - times[j]) * 14) : 1;
    g.save(); g.translate(x + wd[k] / 2, y); g.scale(pop, pop); g.shadowColor = 'rgba(0,0,0,.9)'; g.shadowBlur = 20;
    text(g, words[j], 0, 0, { size, font: FONTS.ui, weight: 900, color: j <= cur ? (act ? (o.hot || '#ffffff') : '#d2d6de') : 'rgba(210,214,222,.45)' }); g.restore(); x += wd[k] + sp; });
}
export function watermark(g, txt = '@Archivo.Oscuro.lat') { text(g, txt, W - 52, 1655, { size: 30, font: FONTS.ui, weight: 800, color: 'rgba(255,255,255,.38)', align: 'right', spacing: 1 }); }
// tarjeta de personaje (lower third)
export function nameCard(g, t, name, sub, o = {}) { if (t < 0) return; const k = ease.outBack(clamp(t / 0.4)); g.save(); g.translate(70, o.y ?? 1330); g.scale(k, k);
  g.fillStyle = 'rgba(10,12,18,.82)'; g.beginPath(); g.roundRect(0, 0, 640, 130, 18); g.fill(); g.fillStyle = '#ff3b47'; g.fillRect(0, 0, 10, 130);
  text(g, name, 40, 46, { size: 50, font: FONTS.ui, weight: 900, color: '#fff', align: 'left' }); text(g, sub, 40, 98, { size: 30, font: FONTS.ui, weight: 700, color: '#c9cdd6', align: 'left' }); g.restore(); }
// barra de radio (voz de Central)
export function radioBar(g, t, on, o = {}) { const y = o.y ?? 1500; g.save(); g.fillStyle = 'rgba(10,12,18,.8)'; g.beginPath(); g.roundRect(W / 2 - 330, y - 70, 660, 140, 24); g.fill(); g.strokeStyle = on ? '#7dff9a' : '#555'; g.lineWidth = 3; g.stroke();
  text(g, 'CENTRAL · CANAL 4', W / 2 - 290, y - 26, { size: 30, font: 'monospace', weight: 900, color: on ? '#7dff9a' : '#888', align: 'left' });
  for (let i = 0; i < 30; i++) { const hh = on ? 8 + Math.abs(Math.sin(t * 13 + i * 0.7) * Math.sin(t * 5.3 + i * 0.3)) * 46 : 4; g.fillStyle = on ? '#7dff9a' : '#555'; g.fillRect(W / 2 - 290 + i * 19.5, y + 30 - hh / 2, 11, hh); } g.restore(); }
// tarjeta de «ahora suena» (la música ambiental)
export function nowPlaying(g, t, o = {}) { if (t < 0) return; const k = ease.outBack(clamp(t / 0.4)); g.save(); g.translate(W / 2, o.y ?? 1480); g.scale(k, k);
  g.fillStyle = 'rgba(16,16,20,.88)'; g.beginPath(); g.roundRect(-420, -110, 840, 220, 30); g.fill(); g.fillStyle = '#e8c23a'; g.beginPath(); g.roundRect(-385, -78, 156, 156, 18); g.fill();
  g.fillStyle = '#1a1a1a'; g.beginPath(); g.arc(-307, 0, 46, 0, 7); g.fill(); g.fillStyle = '#e8c23a'; g.beginPath(); g.arc(-307, 0, 12, 0, 7); g.fill();
  text(g, 'Música ambiental', -200, -38, { size: 44, font: FONTS.ui, weight: 900, color: '#fff', align: 'left' }); text(g, 'Galerías Aurora · Altavoces', -200, 8, { size: 30, font: FONTS.ui, weight: 700, color: '#a9aeb8', align: 'left' });
  const el = (o.elapsed ?? t) + 1, p = clamp(el / 180); g.fillStyle = 'rgba(255,255,255,.2)'; g.fillRect(-200, 52, 560, 8); g.fillStyle = '#fff'; g.fillRect(-200, 52, 560 * p, 8); g.beginPath(); g.arc(-200 + 560 * p, 56, 11, 0, 7); g.fill();
  const mm = (s) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`; text(g, mm(el), -200, 92, { size: 24, font: FONTS.ui, weight: 700, color: '#a9aeb8', align: 'left' }); text(g, '3:00', 360, 92, { size: 24, font: FONTS.ui, weight: 700, color: '#a9aeb8', align: 'right' }); g.restore(); }
