// series/la-guardia-de-noche/bodega.js — escenarios de las partes 3 y 4 de LA GUARDIA DE NOCHE.
// · bodega(): sótano con estanterías de cajas con nombre y fecha (Julián 97, Sonia 2008, Andrés 2019…),
//   la caja «RAMÍREZ · 1994 · DEVUELTO» (detalle escondido) y al fondo una caja nueva, abierta, con «TÚ · 15/12».
// · dock(): zona de carga por dentro (cortina metálica + botonera) y estacionamiento por fuera (farola, autos,
//   tu hermana con el celular) para la CAM 02.
// Se colocan lejos de los sets de mall.js (AT2) para cortar entre todos con el mismo renderer.
import { rng } from '/engine/core.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import * as L from '/series/la-circular/metro.js';
let T, THREE;
export function use(K) { T = K; THREE = K.THREE; }
const M = {}; const m = (c, o = {}) => (M[c + JSON.stringify(o)] ||= T.mat(c, o));
const rb = (w, h, d, mat, x = 0, y = 0, z = 0, r = 0.03) => { const me = new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 2, Math.min(r, w / 2.2, h / 2.2, d / 2.2)), typeof mat === 'string' ? m(mat) : mat); me.position.set(x, y, z); me.castShadow = true; me.receiveShadow = true; return me; };
const bx = (w, h, d, mat, x = 0, y = 0, z = 0) => T.box(w, h, d, typeof mat === 'string' ? m(mat) : mat, x, y, z);
const glow = (c, k = 1) => new THREE.MeshStandardMaterial({ color: '#000', emissive: new THREE.Color(c), emissiveIntensity: k, roughness: 1 });
const TX = {};
export const AT2 = { bodega: [140, 0, 0], dock: [-140, 0, 0] };
export const at2 = (set, x, y, z) => [AT2[set][0] + x, AT2[set][1] + y, AT2[set][2] + z];

const concrete = (base = '#6d6a64') => TX['c' + base] ||= T.canvasTex(256, 256, (g, w, h) => { g.fillStyle = base; g.fillRect(0, 0, w, h); const r = rng(11);
  for (let i = 0; i < 260; i++) { g.fillStyle = `rgba(${r() < 0.5 ? '0,0,0' : '255,255,255'},${r() * 0.05})`; g.beginPath(); g.arc(r() * w, r() * h, 2 + r() * 18, 0, 7); g.fill(); } }, [4, 4]);
const cardboard = () => TX.card ||= T.canvasTex(128, 128, (g, w, h) => { g.fillStyle = '#9b7a52'; g.fillRect(0, 0, w, h); const r = rng(5); for (let i = 0; i < 60; i++) { g.fillStyle = `rgba(60,40,20,${r() * 0.1})`; g.fillRect(0, r() * h, w, 1 + r() * 2); }
  g.fillStyle = 'rgba(200,180,140,.5)'; g.fillRect(w / 2 - 8, 0, 16, h); });
// etiqueta blanca de caja: nombre grande + año (+ sello rojo opcional)
function labelTex(name, year, stamp) { return TX['l' + name + year + stamp] ||= T.canvasTex(256, 160, (g, w, h) => { g.fillStyle = '#efeadf'; g.fillRect(0, 0, w, h); g.strokeStyle = '#2a2622'; g.lineWidth = 4; g.strokeRect(6, 6, w - 12, h - 12);
  g.fillStyle = '#1b1814'; g.textAlign = 'center'; g.font = `900 ${name.length > 7 ? 40 : 50}px sans-serif`; g.fillText(name, w / 2, 70); g.font = '700 38px monospace'; g.fillText(year, w / 2, 122);
  if (stamp) { g.save(); g.translate(w / 2, h / 2 + 8); g.rotate(-0.18); g.strokeStyle = '#c3121f'; g.lineWidth = 6; g.strokeRect(-110, -28, 220, 56); g.fillStyle = '#c3121f'; g.font = '900 36px sans-serif'; g.fillText(stamp, 0, 13); g.restore(); } }); }
const NAMES = [['JULIÁN', '1997'], ['SONIA', '2008'], ['ANDRÉS', '2019'], ['MARIO', '1999'], ['LUCÍA', '2003'], ['TOMÁS', '2011'], ['ELENA', '2001'], ['RAÚL', '2015'], ['NORMA', '1998'], ['IVÁN', '2006'],
  ['PEDRO', '2013'], ['ROSA', '2017'], ['HUGO', '2002'], ['DIANA', '2009'], ['FÉLIX', '2021'], ['CLARA', '2005'], ['OMAR', '2012'], ['NADIA', '2016'], ['GABRIEL', '2004'], ['IRMA', '2010']];
function box(name, year, stamp, o = {}) { const g = new THREE.Group(); const w = o.w ?? 0.62, h = o.h ?? 0.44, d = o.d ?? 0.5;
  const b = bx(w, h, d, new THREE.MeshStandardMaterial({ map: cardboard(), roughness: 0.95 }), 0, h / 2, 0); g.add(b);
  if (name) { const lt = labelTex(name, year, stamp); const lab = new THREE.Mesh(new THREE.PlaneGeometry(0.34, 0.21), new THREE.MeshStandardMaterial({ map: lt, roughness: 0.9, emissive: new THREE.Color('#fff'), emissiveMap: lt, emissiveIntensity: o.labelGlow ?? 0.18 }));
    lab.position.set(0, h * 0.52, d / 2 + 0.003); g.add(lab); g.userData.label = lab; }
  return g; }

// ---------- bodega del sótano ----------
// puerta en z=+7 (mirando hacia el pasillo, -z), pasillo central en x=0, estanterías en x=±1.9, fondo en z=-11
export function bodega(o = {}) {
  const g = new THREE.Group(); const Wd = 8, Z0 = 7, Z1 = -12, Hh = 5.2;
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(Wd, Z0 - Z1), new THREE.MeshStandardMaterial({ map: concrete('#5d5a55'), roughness: 0.85 })); fl.rotation.x = -Math.PI / 2; fl.position.z = (Z0 + Z1) / 2; fl.receiveShadow = true; g.add(fl);
  const wm = new THREE.MeshStandardMaterial({ map: concrete('#4a4c50'), roughness: 1 });
  g.add(bx(0.2, Hh, Z0 - Z1, wm, -Wd / 2, Hh / 2, (Z0 + Z1) / 2)); g.add(bx(0.2, Hh, Z0 - Z1, wm, Wd / 2, Hh / 2, (Z0 + Z1) / 2)); g.add(bx(Wd, Hh, 0.2, wm, 0, Hh / 2, Z1)); g.add(bx(Wd, 0.2, Z0 - Z1, '#2e2f33', 0, Hh, (Z0 + Z1) / 2));
  // pared de la puerta con hueco
  g.add(bx(2.9, Hh, 0.2, wm, -2.55, Hh / 2, Z0)); g.add(bx(2.9, Hh, 0.2, wm, 2.55, Hh / 2, Z0)); g.add(bx(2.2, Hh - 2.4, 0.2, wm, 0, 2.4 + (Hh - 2.4) / 2, Z0));
  const doorPivot = new THREE.Group(); doorPivot.position.set(-1.1, 0, Z0); g.add(doorPivot); const door = bx(1.1, 2.38, 0.06, '#5b5f66', 0.55, 1.19, 0); doorPivot.add(door);
  const sgT = T.canvasTex(512, 220, (c, w, h) => { c.fillStyle = '#f2d21c'; c.fillRect(0, 0, w, h); c.fillStyle = '#111'; c.fillRect(0, 0, w, 14); c.fillRect(0, h - 14, w, 14); c.textAlign = 'center'; c.font = '900 64px sans-serif'; c.fillText('SOLO PERSONAL', w / 2, 92); c.font = '900 76px sans-serif'; c.fillText('BODEGA', w / 2, 176); });
  for (const side of [1, -1]) { const sg = new THREE.Mesh(new THREE.PlaneGeometry(0.72, 0.31), new THREE.MeshStandardMaterial({ map: sgT, roughness: 0.6, emissive: new THREE.Color('#fff'), emissiveMap: sgT, emissiveIntensity: 0.25 })); sg.position.set(0.55, 1.6, side * 0.035); if (side < 0) sg.rotation.y = Math.PI; door.add(sg); }
  // estanterías metálicas
  const steel = m('#6f747c', { metalness: 0.6, roughness: 0.45 }); const levels = [0.25, 1.25, 2.25, 3.25, 4.25]; const boxes = []; let ni = 0; const r = rng(17);
  for (const s of [-1, 1]) { const x = s * 1.9;
    for (let z = 5.6; z >= -10.4; z -= 2.0) for (const dz of [-0.98, 0.98]) g.add(bx(0.06, 4.6, 0.06, steel, x + s * 0.32, 2.3, z + dz)); // postes
    for (const y of levels) { g.add(bx(0.7, 0.05, 17, steel, x, y, -2.4)); }
    for (let z = 5.0; z >= -10.0; z -= 0.78) for (let li = 0; li < levels.length; li++) { if (r() < 0.12) continue; const y = levels[li] + 0.025; const [nm, yr] = NAMES[ni++ % NAMES.length];
      const bb = box(nm, yr, null, { labelGlow: 0.12 }); bb.position.set(x, y, z); bb.rotation.y = -s * Math.PI / 2 + (r() - 0.5) * 0.08; g.add(bb); boxes.push(bb); } }
  // las tres del guion, a la altura de los ojos y bien iluminadas (estantería izquierda, nivel 2)
  const named = {}; for (const [k, [nm, yr], z] of [['julian', NAMES[0], 2.6], ['sonia', NAMES[1], 1.82], ['andres', NAMES[2], 1.04]]) { const bb = box(nm, yr, null, { labelGlow: 0.3 }); bb.position.set(-1.9, 1.275, z); bb.rotation.y = Math.PI / 2; g.add(bb); named[k] = bb; }
  for (const b of boxes) if (Math.abs(b.position.x + 1.9) < 0.1 && Math.abs(b.position.y - 1.275) < 0.05 && b.position.z < 3.0 && b.position.z > 0.6) b.visible = false;
  // detalle escondido: RAMÍREZ · 1994 · DEVUELTO, estantería derecha junto a la puerta
  const dev = box('RAMÍREZ', '1994', 'DEVUELTO', { labelGlow: 0.35 }); dev.position.set(1.9, 1.275, 4.2); dev.rotation.y = -Math.PI / 2; g.add(dev);
  for (const b of boxes) if (Math.abs(b.position.x - 1.9) < 0.1 && Math.abs(b.position.y - 1.275) < 0.05 && Math.abs(b.position.z - 4.2) < 0.5) b.visible = false;
  // caja que abres (en el suelo del pasillo) y la caja nueva del fondo, con tu nombre
  const open = box('', '', null, { w: 0.7, h: 0.48, d: 0.55 }); open.position.set(-0.6, 0, -1.6); open.rotation.y = 0.3; g.add(open);
  const yours = box('TÚ', '15/12', null, { w: 0.7, h: 0.5, d: 0.56, labelGlow: 0.5 }); yours.position.set(0.15, 0, -10.2); g.add(yours);
  for (const [s, k] of [[-1, 0], [1, 1]]) { const flap = bx(0.7, 0.012, 0.28, new THREE.MeshStandardMaterial({ map: cardboard(), roughness: 0.95 }), 0, 0, 0); const p = new THREE.Group(); p.position.set(0.15, 0.5, -10.2 + s * 0.28); p.rotation.x = s * 1.9; flap.position.z = s * 0.14; p.add(flap); g.add(p); }
  // focos colgantes (poca luz, amarillenta)
  const lamps = []; for (const z of [4.5, 0.5, -3.5, -7.5]) { const pl = new THREE.PointLight('#ffd9a0', o.lamp ?? 2.6, 7.5, 1.5); pl.position.set(0, 3.9, z); g.add(pl); g.add(T.cyl(0.006, 0.006, 1.1, m('#111'), 0, 4.65, z, 4)); const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.07, 10, 8), glow('#ffe7b8', 3)); bulb.position.set(0, 4.05, z); g.add(bulb); lamps.push({ pl, bulb }); }
  const yl = new THREE.SpotLight('#fff0d0', o.yourLight ?? 10, 6, 0.4, 0.6, 1.3); yl.position.set(0.15, 3.6, -8.2); yl.target.position.set(0.15, 0.4, -10.2); g.add(yl, yl.target);
  // contraluz de la puerta (pasillo iluminado detrás): para la silueta de Ramírez
  const back = new THREE.PointLight('#cfe0ff', o.back ?? 6, 6, 1.4); back.position.set(0, 2.2, Z0 + 1.6); g.add(back); const panel = new THREE.Mesh(new THREE.PlaneGeometry(2.2, 2.4), glow('#9fb6d8', o.backPanel ?? 0.9)); panel.position.set(0, 1.2, Z0 + 2.2); panel.rotation.y = Math.PI; g.add(panel);
  g.userData = { door, doorPivot, named, dev, open, yours, lamps, back, panel, Z0, Z1 }; return g;
}

// ---------- zona de carga + estacionamiento ----------
// cortina en z=0 (x de -2 a 2), dentro z<0, fuera z>0
export function dock(o = {}) {
  const g = new THREE.Group();
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(10, 8), new THREE.MeshStandardMaterial({ map: concrete('#66645f'), roughness: 0.85 })); fl.rotation.x = -Math.PI / 2; fl.position.z = -4; fl.receiveShadow = true; g.add(fl);
  const wm = new THREE.MeshStandardMaterial({ map: concrete('#7a7b7e'), roughness: 1 }); const wo = new THREE.MeshStandardMaterial({ map: concrete('#8a8478'), roughness: 1 });
  for (const [mat, dz] of [[wm, -0.12], [wo, 0.12]]) { g.add(bx(4, 6, 0.2, mat, -4, 3, dz)); g.add(bx(4, 6, 0.2, mat, 4, 3, dz)); g.add(bx(4, 2.6, 0.2, mat, 0, 4.7, dz)); }
  g.add(bx(0.2, 6, 8, wm, -5, 3, -4)); g.add(bx(0.2, 6, 8, wm, 5, 3, -4)); g.add(bx(10, 0.2, 8, '#3a3b3e', 0, 6, -4)); g.add(bx(10, 6, 0.2, wm, 0, 3, -8));
  const shTex = T.canvasTex(256, 256, (c, w, h) => { c.fillStyle = '#8d939b'; c.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 16) { const gr = c.createLinearGradient(0, y, 0, y + 16); gr.addColorStop(0, '#b3b9c1'); gr.addColorStop(0.5, '#7d838b'); gr.addColorStop(1, '#5b6068'); c.fillStyle = gr; c.fillRect(0, y, w, 16); } }, [2, 3]);
  const shutter = new THREE.Group(); g.add(shutter); const sh = bx(4, 3.4, 0.06, new THREE.MeshStandardMaterial({ map: shTex, metalness: 0.5, roughness: 0.5 }), 0, 1.7, 0); shutter.add(sh);
  g.add(bx(0.12, 3.4, 0.16, '#3a3c40', -2.04, 1.7, 0)); g.add(bx(0.12, 3.4, 0.16, '#3a3c40', 2.04, 1.7, 0)); g.add(bx(4.3, 0.3, 0.4, '#3a3c40', 0, 3.55, 0));
  // botonera junto a la cortina (por dentro): caja amarilla, botón verde (abrir) y rojo (cerrar)
  const pad = new THREE.Group(); pad.position.set(2.55, 1.3, -0.16); g.add(pad); pad.add(rb(0.22, 0.34, 0.08, '#e0b21a', 0, 0, 0, 0.02));
  const bUp = T.cyl(0.04, 0.04, 0.04, glow('#2bd96a', 1.2), 0, 0.07, -0.05, 14); bUp.rotation.x = Math.PI / 2; pad.add(bUp); const bDn = T.cyl(0.04, 0.04, 0.04, glow('#ff2a2a', 1.0), 0, -0.07, -0.05, 14); bDn.rotation.x = Math.PI / 2; pad.add(bDn);
  const lab = T.canvasTex(200, 60, (c, w, h) => { c.fillStyle = '#111'; c.fillRect(0, 0, w, h); c.fillStyle = '#f2d21c'; c.font = '900 30px sans-serif'; c.textAlign = 'center'; c.fillText('CORTINA', w / 2, 41); });
  const pl0 = new THREE.Mesh(new THREE.PlaneGeometry(0.22, 0.066), new THREE.MeshBasicMaterial({ map: lab })); pl0.position.set(0, 0.22, -0.045); pl0.rotation.y = Math.PI; pad.add(pl0);
  const tube = bx(1.4, 0.06, 0.16, glow('#eef4ff', 1.6), 0, 5.4, -2.5); g.add(tube); const tl = new THREE.PointLight('#dfe8ff', o.inLight ?? 3.0, 9, 1.4); tl.position.set(0, 5.0, -2.5); g.add(tl);
  // ---- fuera: estacionamiento ----
  const asp = T.canvasTex(512, 512, (c, w, h) => { c.fillStyle = '#2a2b2d'; c.fillRect(0, 0, w, h); const r = rng(8); for (let i = 0; i < 900; i++) { c.fillStyle = `rgba(255,255,255,${r() * 0.05})`; c.fillRect(r() * w, r() * h, 2, 2); }
    c.fillStyle = 'rgba(235,225,180,.55)'; for (let x = 0; x < w; x += 64) c.fillRect(x, 0, 5, h * 0.35); for (let x = 0; x < w; x += 64) c.fillRect(x, h * 0.65, 5, h * 0.35); }, [3, 3]);
  const out = new THREE.Mesh(new THREE.PlaneGeometry(46, 40), new THREE.MeshStandardMaterial({ map: asp, roughness: 0.9 })); out.rotation.x = -Math.PI / 2; out.position.set(0, 0.001, 20.2); out.receiveShadow = true; g.add(out);
  g.add(bx(46, 0.15, 2.4, '#55524c', 0, 0.075, 1.3));                                                     // banqueta frente a la cortina
  // farola de sodio
  const post = new THREE.Group(); post.position.set(-3.2, 0, 3.4); g.add(post); post.add(T.cyl(0.07, 0.09, 6.2, m('#2a2c30', { metalness: 0.6 }), 0, 3.1, 0, 8)); post.add(bx(1.2, 0.08, 0.1, '#2a2c30', 0.55, 6.15, 0)); const lampH = bx(0.5, 0.12, 0.26, glow('#ffb35a', 2.2), 1.05, 6.08, 0); post.add(lampH);
  const sod = new THREE.SpotLight('#ffb066', o.sodium ?? 60, 16, 0.75, 0.55, 1.3); sod.position.set(-2.15, 6.0, 3.4); sod.target.position.set(-0.5, 0, 3.0); g.add(sod, sod.target);
  const post2 = post.clone(); post2.position.set(4.6, 0, 19); post2.rotation.y = Math.PI; g.add(post2);
  const sod2 = new THREE.SpotLight('#ffb066', (o.sodium ?? 60) * 0.7, 18, 0.8, 0.6, 1.3); sod2.position.set(3.5, 6.0, 19); sod2.target.position.set(1.8, 0, 19); g.add(sod2, sod2.target);
  const fill = new THREE.PointLight('#6f86b8', o.moon ?? 1.4, 40, 1.0); fill.position.set(0, 12, 20); g.add(fill);
  // autos
  const cars = []; const car = (col, x, z, ry, lights) => { const c = new THREE.Group(); c.position.set(x, 0, z); c.rotation.y = ry; g.add(c); c.add(rb(1.8, 0.7, 4.2, col, 0, 0.62, 0, 0.18)); c.add(rb(1.6, 0.55, 2.2, col, 0, 1.2, -0.2, 0.18)); c.add(bx(1.5, 0.45, 2.0, m('#0c1016', { metalness: 0.4, roughness: 0.2 }), 0, 1.2, -0.2));
    for (const sx of [-0.85, 0.85]) for (const sz of [-1.35, 1.35]) { const wh = T.cyl(0.34, 0.34, 0.22, m('#101112'), sx, 0.34, sz, 14); wh.rotation.z = Math.PI / 2; c.add(wh); }
    const hl = []; for (const sx of [-0.6, 0.6]) { const h = bx(0.34, 0.14, 0.05, glow(lights ? '#fff4d0' : '#555', lights ? 3 : 0.2), sx, 0.75, 2.11); c.add(h); hl.push(h); }
    if (lights) { const sp = new THREE.SpotLight('#fff1cf', 25, 18, 0.45, 0.5, 1.2); sp.position.set(0, 0.8, 2.2); sp.target.position.set(0, 0, 9); c.add(sp, sp.target); c.userData.beam = sp; }
    c.userData.hl = hl; cars.push(c); return c; };
  const sisCar = car('#7a1f2b', 4.6, 7.5, Math.PI + 0.25, o.carLights ?? true);
  car('#3a4a5a', -6.5, 12, 0.1); car('#d8d4c8', -1.0, 16, Math.PI - 0.05); car('#2b2b2e', 5.5, 19, 0.15); car('#5a6a4a', -5.0, 22, Math.PI); car('#9aa0a8', 2.0, 25, 0.05);
  // tu hermana, sola junto a la cortina, con el celular encendido
  const sis = L.person({ top: '#6b2f3e', legs: '#22252e', hair: 'long', hairColor: '#2b1b14', skin: '#d6a688', shoes: '#111' }); sis.position.set(0.9, 0, 3.2); sis.rotation.y = Math.PI * 0.95; g.add(sis);
  const phone = new THREE.Group(); const scr = bx(0.075, 0.15, 0.01, glow('#cfe6ff', 2.0), 0, 0, 0); phone.add(scr); const pl = new THREE.PointLight('#bcd6ff', 0.8, 1.2, 2); pl.position.set(0, 0, 0.15); phone.add(pl); g.add(phone);
  g.userData = { shutter, sh, pad, bUp, bDn, sis, phone, cars, sisCar, sod, tube, tl, post }; return g;
}
// coloca el celular en la mano de la hermana (mirándolo o bajado)
export function sisPhone(D, look) { const s = D.userData.sis; s.arms?.forEach?.(() => {}); const p = D.userData.phone; const k = look ? 1 : 0;
  p.position.set(s.position.x + 0.02 * Math.sin(s.rotation.y), lerp1(0.95, 1.38, k), s.position.z + Math.cos(s.rotation.y) * lerp1(0.18, 0.3, k)); p.rotation.set(-lerp1(1.2, 0.5, k), s.rotation.y, 0);
  if (s.neck) s.neck.rotation.x = lerp1(0.05, 0.45, k); }
const lerp1 = (a, b, k) => a + (b - a) * k;
