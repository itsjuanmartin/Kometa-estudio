// series/la-circular/metro.js — escenario compartido de LA CIRCULAR (todas las partes).
// Tren de metro de noche en 3D low-poly "pulido": vagones con puertas que se abren, texturas, anuncios, plano de la línea,
// fluorescentes con parpadeo, polvo en el aire, estación a oscuras, chispas de frenado, personajes con articulaciones,
// El Revisor (cara de billete) y utilidades 2D (subtítulos estilo reels, panel LED, cartel, tarjetas A/B, grano, viñeta).
import { E, ease, clamp, lerp, text, FONTS, rng } from '/engine/core.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

export const W = 1080, H = 1920;
export const CAR = 18, GAP = 1, WID = 2.8, HGT = 2.3;
export const carZ = (i) => -i * (CAR + GAP);
export const DOORS = [-3, -9, -15];               // centro z (local) de las puertas laterales
export const JACKET = '#c08a2a';                  // la chaqueta mostaza del protagonista (y de su doble)
let T, THREE;
export function use(K) { T = K; THREE = K.THREE; }

// ---------- materiales y texturas ----------
const M = {}; const m = (c, o = {}) => (M[c + JSON.stringify(o)] ||= T.mat(c, { flat: true, ...o }));
const rb = (w, h, d, mat, x = 0, y = 0, z = 0, r = 0.03) => { const me = new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 2, Math.min(r, w / 2.2, h / 2.2, d / 2.2)), typeof mat === 'string' ? m(mat) : mat); me.position.set(x, y, z); me.castShadow = true; me.receiveShadow = true; return me; };
const bx = (w, h, d, mat, x = 0, y = 0, z = 0) => T.box(w, h, d, typeof mat === 'string' ? m(mat) : mat, x, y, z);
const tex = (w, h, f, rep) => T.canvasTex(w, h, f, rep);
const TX = {};
function floorTex() { return TX.floor ||= tex(512, 512, (g, w, h) => { g.fillStyle = '#2b2f37'; g.fillRect(0, 0, w, h); const r = rng(4);
  for (let i = 0; i < 1400; i++) { g.fillStyle = `rgba(${r() < 0.5 ? '0,0,0' : '255,255,255'},${r() * 0.05})`; g.fillRect(r() * w, r() * h, 2 + r() * 6, 2 + r() * 6); }
  g.fillStyle = 'rgba(255,255,255,.06)'; for (let y = 16; y < h; y += 32) for (let x = 16 + ((y / 32) % 2) * 16; x < w; x += 32) { g.beginPath(); g.arc(x, y, 6, 0, 7); g.fill(); } }, [2, 18]); }
function fabricTex() { return TX.fab ||= tex(256, 256, (g, w, h) => { g.fillStyle = '#b8521f'; g.fillRect(0, 0, w, h); const r = rng(8);
  for (let i = 0; i < 70; i++) { g.fillStyle = ['#d0682c', '#8e3c16', '#e2a040', '#5a2a14'][i % 4]; g.globalAlpha = 0.55; g.fillRect(r() * w, r() * h, 8 + r() * 20, 4 + r() * 6); }
  g.globalAlpha = 0.25; g.strokeStyle = '#000'; for (let y = 0; y < h; y += 6) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); } }, [2, 1]); }
function panelTex(base = '#a7aeb8') { return TX['p' + base] ||= tex(256, 256, (g, w, h) => { g.fillStyle = base; g.fillRect(0, 0, w, h); const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, 'rgba(255,255,255,.08)'); gr.addColorStop(1, 'rgba(0,0,0,.18)'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
  g.fillStyle = 'rgba(0,0,0,.25)'; g.fillRect(0, 0, 3, h); g.fillRect(0, 0, w, 2); const r = rng(2); for (let i = 0; i < 40; i++) { g.fillStyle = `rgba(0,0,0,${r() * 0.07})`; g.fillRect(r() * w, r() * h, 30 + r() * 60, 1 + r() * 3); } }, [6, 1]); }
function tilesTex() { return TX.tiles ||= tex(512, 512, (g, w, h) => { g.fillStyle = '#4a4d50'; g.fillRect(0, 0, w, h); const r = rng(11); const s = 32;
  for (let y = 0; y < h; y += s / 2) for (let x = 0; x < w; x += s) { const v = 150 + r() * 40; g.fillStyle = `rgb(${v},${v - 4},${v - 12})`; g.fillRect(x + 1, y + 1, s - 2, s / 2 - 2); }
  for (let i = 0; i < 30; i++) { const gr = g.createLinearGradient(0, 0, 0, 200); const x = r() * w; gr.addColorStop(0, 'rgba(40,30,20,.0)'); gr.addColorStop(1, 'rgba(40,30,20,.35)'); g.fillStyle = gr; g.fillRect(x, r() * h * 0.5, 4 + r() * 10, 200); } }, [8, 2]); }
function adTex(k) { k = Math.abs(k); return TX['ad' + k] ||= tex(512, 160, (g, w, h) => {
  const ads = [['#1d3b5c', '#f2e8d0', 'ACADEMIA DELTA', 'Aprueba en junio'], ['#efe6d2', '#a3262b', 'SE BUSCA', '¿Has visto a este gato?'], ['#2a2a2a', '#ffcc33', 'LÍNEA CIRCULAR', 'Servicio nocturno 01:30'], ['#5c1d2a', '#f6efe1', 'COLONIA NOCHE', 'Huele a ti'], ['#183a2c', '#e6f2e8', 'NO TE DUERMAS', 'Tu estación es importante']];
  const [bg, fg, t1, t2] = ads[((k % ads.length) + ads.length) % ads.length]; g.fillStyle = bg; g.fillRect(0, 0, w, h); g.fillStyle = fg; g.font = '900 52px sans-serif'; g.fillText(t1, 24, 72); g.font = '700 30px sans-serif'; g.globalAlpha = 0.8; g.fillText(t2, 24, 120);
  g.globalAlpha = 0.12; g.fillStyle = '#000'; for (let i = 0; i < 6; i++) g.fillRect(rng(k + i)() * w, 0, 3, h); }); }
const STATIONS = ['Las Acacias', 'Puerta Norte', 'San Lázaro', 'Cuatro Vientos', 'El Pinar', 'Arroyo Seco', 'La Fundición', 'Santa Inés', 'Los Molinos', 'Mirasierra Sur', 'Paseo del Río', '· · ·'];
function mapTex() { return TX.map ||= tex(512, 300, (g, w, h) => { g.fillStyle = '#f1ede4'; g.fillRect(0, 0, w, h); g.fillStyle = '#23308f'; g.fillRect(0, 0, w, 44); g.fillStyle = '#8a9096'; g.fillRect(8, 6, 32, 32); g.fillStyle = '#fff'; g.font = '900 28px sans-serif'; g.textAlign = 'center'; g.fillText('6', 24, 32); g.textAlign = 'left'; g.font = '900 26px sans-serif'; g.fillText('CIRCULAR · NOCTURNO', 52, 31);
  const cx = w / 2, cy = 172, R = 96; g.strokeStyle = '#8a9096'; g.lineWidth = 10; g.beginPath(); g.ellipse(cx, cy, R * 1.9, R, 0, 0, 7); g.stroke();
  STATIONS.forEach((s, i) => { const a = (i / STATIONS.length) * Math.PI * 2 - Math.PI / 2, x = cx + Math.cos(a) * R * 1.9, y = cy + Math.sin(a) * R; const last = i === STATIONS.length - 1;
    g.fillStyle = last ? '#333' : '#fff'; g.strokeStyle = last ? '#000' : '#5d636a'; g.lineWidth = 4; g.beginPath(); g.arc(x, y, 8, 0, 7); g.fill(); g.stroke();
    g.fillStyle = last ? '#7a1010' : '#222'; g.font = `${last ? 900 : 700} 15px sans-serif`; g.textAlign = Math.cos(a) > 0.2 ? 'left' : Math.cos(a) < -0.2 ? 'right' : 'center'; g.fillText(s, x + Math.cos(a) * 16, y + Math.sin(a) * 16 + 5); }); }); }
function noiseTex() { return TX.noise ||= tex(256, 256, (g, w, h) => { const id = g.createImageData(w, h), r = rng(5); for (let i = 0; i < id.data.length; i += 4) { const v = r() * 255; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255; } g.putImageData(id, 0, 0); }); }
let _soft; export const softTex = () => (_soft ||= tex(128, 128, (g, w, h) => { const r = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(0.35, 'rgba(255,255,255,.5)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, w, h); }));

// ---------- personajes ----------
// person({ skin, top, shirt, legs, shoes, hair:'short'|'bun'|'long'|'none', hairColor, hood, seated, glasses })
export function person(o = {}) {
  const g = new THREE.Group(); const skin = o.skin || '#d2a184', top = o.top || '#3a4252', legs = o.legs || '#252a33', shoes = o.shoes || '#16181c';
  const seated = !!o.seated, hipY = seated ? 0.56 : 0.92;
  const body = new THREE.Group(); body.position.y = hipY; g.add(body);
  body.add(rb(0.36, 0.16, 0.22, legs, 0, 0, 0, 0.05));                                    // pelvis
  const torso = new THREE.Group(); body.add(torso);
  torso.add(rb(0.42, 0.56, 0.25, top, 0, 0.34, 0, 0.07));
  if (o.shirt) { torso.add(bx(0.12, 0.42, 0.02, o.shirt, 0, 0.38, 0.128)); torso.add(rb(0.2, 0.08, 0.06, top, -0.09, 0.6, 0.09, 0.02)); torso.add(rb(0.2, 0.08, 0.06, top, 0.09, 0.6, 0.09, 0.02)); }
  if (o.zip) torso.add(bx(0.012, 0.5, 0.01, '#222', 0, 0.36, 0.128));
  const neck = new THREE.Group(); neck.position.y = 0.64; torso.add(neck); neck.add(rb(0.1, 0.1, 0.1, skin, 0, 0.03, 0));
  const head = new THREE.Group(); head.position.y = 0.2; neck.add(head);
  head.add(rb(0.24, 0.28, 0.25, skin, 0, 0, 0, 0.08));
  head.add(rb(0.05, 0.07, 0.05, skin, 0, -0.01, 0.13, 0.02));                             // nariz
  for (const s of [-1, 1]) { head.add(rb(0.04, 0.07, 0.04, skin, s * 0.125, 0, 0, 0.015));
    if (!o.hood) { head.add(bx(0.05, 0.035, 0.01, '#f4f1ea', s * 0.058, 0.03, 0.126)); head.add(o.stare ? bx(0.01, 0.01, 0.012, '#000', s * 0.058, 0.03, 0.129) : bx(0.022, 0.028, 0.012, '#151515', s * 0.058, 0.028, 0.129)); head.add(bx(0.06, 0.014, 0.012, o.hairColor || '#2a201a', s * 0.06, 0.07, 0.127)); } }
  head.add(o.stare ? bx(0.11, 0.01, 0.01, '#3a1818', 0, -0.072, 0.126) : bx(0.07, 0.012, 0.01, '#5a3030', 0, -0.075, 0.126));
  if (o.glasses) for (const s of [-1, 1]) { const fr = new THREE.Mesh(new THREE.TorusGeometry(0.03, 0.006, 6, 16), m('#222')); fr.position.set(s * 0.058, 0.03, 0.135); head.add(fr); }
  const hc = o.hairColor || '#2a201a';
  if (o.hair === 'short' || o.hair === undefined) { head.add(rb(0.26, 0.09, 0.27, hc, 0, 0.13, -0.005, 0.04)); head.add(rb(0.26, 0.2, 0.06, hc, 0, 0.04, -0.12, 0.03)); }
  if (o.hair === 'bun') { head.add(rb(0.265, 0.11, 0.27, hc, 0, 0.12, 0, 0.05)); head.add(rb(0.265, 0.22, 0.07, hc, 0, 0.03, -0.12, 0.03)); head.add(rb(0.13, 0.13, 0.13, hc, 0, 0.14, -0.17, 0.06)); }
  if (o.hair === 'long') { head.add(rb(0.27, 0.1, 0.27, hc, 0, 0.13, 0, 0.05)); head.add(rb(0.28, 0.42, 0.08, hc, 0, -0.06, -0.12, 0.03)); }
  if (o.hood) { head.add(rb(0.33, 0.36, 0.34, top, 0, 0.03, -0.03, 0.12)); head.add(bx(0.2, 0.24, 0.02, '#07080a', 0, -0.01, 0.15)); }
  // brazos: hombro -> codo -> mano
  const arms = [], hands = [];
  for (const s of [-1, 1]) { const sh = new THREE.Group(); sh.position.set(s * 0.27, 0.56, 0); torso.add(sh);
    sh.add(rb(0.12, 0.31, 0.13, top, 0, -0.14, 0, 0.05)); const el = new THREE.Group(); el.position.y = -0.29; sh.add(el);
    el.add(rb(0.11, 0.28, 0.12, top, 0, -0.13, 0, 0.045)); const hd = rb(0.08, 0.1, 0.05, skin, 0, -0.32, 0, 0.025); el.add(hd); el.add(rb(0.03, 0.06, 0.03, skin, s * -0.04, -0.3, 0.02, 0.01));
    arms.push({ sh, el }); hands.push(hd); }
  // piernas: cadera -> rodilla
  const lgs = [];
  for (const s of [-1, 1]) { const hp = new THREE.Group(); hp.position.set(s * 0.1, 0, 0); body.add(hp);
    hp.add(rb(0.15, 0.46, 0.16, legs, 0, -0.23, 0, 0.05)); const kn = new THREE.Group(); kn.position.y = -0.45; hp.add(kn);
    kn.add(rb(0.13, 0.44, 0.14, legs, 0, -0.21, 0, 0.045)); kn.add(rb(0.13, 0.08, 0.26, shoes, 0, -0.44, 0.05, 0.035)); lgs.push({ hp, kn }); }
  if (seated) lgs.forEach(L => { L.hp.rotation.x = -Math.PI / 2 + 0.05; L.kn.rotation.x = Math.PI / 2 - 0.1; });
  arms.forEach(a => { a.sh.rotation.x = seated ? -0.25 : 0; a.el.rotation.x = seated ? -0.9 : -0.1; });
  Object.assign(g, { body, torso, neck, head, arms, hands, lgs });
  return g;
}

// El Revisor: >2 m, delgadísimo, abrigo azul marino, gorra de plato, cara = billete de cartón con dos agujeros.
export function revisor() {
  const g = new THREE.Group(); const navy = m('#1a2138'), navy2 = m('#141a2c'), pale = m('#d8d4c6'), gold = T.mat('#c9a24a', { metalness: 0.7, roughness: 0.35 });
  for (const s of [-1, 1]) { g.add(rb(0.07, 0.62, 0.08, '#0e1220', s * 0.075, 0.31, 0, 0.03)); g.add(rb(0.09, 0.06, 0.24, '#0a0a0c', s * 0.075, 0.03, 0.06, 0.02)); }
  const upper = new THREE.Group(); upper.position.y = 0.62; g.add(upper);                  // bisagra en la cintura (para agacharse)
  const coat = new THREE.Mesh(new THREE.CylinderGeometry(0.19, 0.25, 1.2, 8), navy); coat.position.y = 0.38; coat.castShadow = true; upper.add(coat);
  upper.add(rb(0.42, 0.42, 0.22, navy, 0, 1.08, 0, 0.06));
  for (const s of [-1, 1]) { const lap = bx(0.09, 0.3, 0.015, navy2, s * 0.06, 1.12, 0.115); lap.rotation.z = s * 0.2; upper.add(lap); }
  for (let i = 0; i < 5; i++) upper.add(bx(0.025, 0.025, 0.012, gold, 0.07, 1.2 - i * 0.17, 0.115 + (i > 1 ? 0.02 : 0)));
  upper.add(bx(0.36, 0.035, 0.24, '#0b0e18', 0, 0.62, 0));                                 // cinturón
  const neck = new THREE.Group(); neck.position.y = 1.3; upper.add(neck); neck.add(rb(0.06, 0.16, 0.06, pale, 0, 0.06, 0, 0.02));
  const head = new THREE.Group(); head.position.set(0, 0.25, 0.02); neck.add(head);
  const tc = tex(256, 320, (c, w, h) => { c.fillStyle = '#ebe3c6'; c.fillRect(0, 0, w, h); const r = rng(3); for (let i = 0; i < 300; i++) { c.fillStyle = `rgba(90,70,40,${r() * 0.08})`; c.fillRect(r() * w, r() * h, 3 + r() * 10, 2 + r() * 4); }
    c.fillStyle = '#c9bf9c'; c.fillRect(0, h * 0.78, w, 4); c.fillStyle = '#7a6f50'; c.font = '700 24px monospace'; c.textAlign = 'center'; c.fillText('Nº 0134', w / 2, h * 0.9); c.font = '700 15px monospace'; c.fillText('LÍNEA CIRCULAR', w / 2, h * 0.17);
    c.fillStyle = '#d2c79f'; for (let i = 0; i < 9; i++) { c.beginPath(); c.arc(18 + i * 27.5, h * 0.72, 5, 0, 7); c.fill(); } });
  const faceMat = new THREE.MeshStandardMaterial({ map: tc, roughness: 0.95, emissive: new THREE.Color('#ffffff'), emissiveMap: tc, emissiveIntensity: 0.45 });
  head.add(new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.31, 0.035), [pale, pale, pale, pale, faceMat, pale]));
  for (const x of [-0.055, 0.055]) { const hole = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.05, 16), T.basic('#000')); hole.rotation.x = Math.PI / 2; hole.position.set(x, 0.035, 0.005); head.add(hole); }
  head.add(T.cyl(0.165, 0.15, 0.1, navy, 0, 0.2, -0.01, 10)); head.add(T.cyl(0.205, 0.205, 0.03, navy, 0, 0.26, 0, 12));
  const brim = rb(0.25, 0.022, 0.13, '#0b0e18', 0, 0.16, 0.12, 0.01); brim.rotation.x = 0.25; head.add(brim);
  head.add(bx(0.07, 0.045, 0.01, gold, 0, 0.21, 0.165)); head.add(bx(0.33, 0.02, 0.01, gold, 0, 0.165, 0.15));
  const arms = []; for (const s of [-1, 1]) { const sh = new THREE.Group(); sh.position.set(s * 0.23, 1.25, 0); upper.add(sh);
    sh.add(rb(0.085, 0.55, 0.085, navy, 0, -0.27, 0, 0.03)); const el = new THREE.Group(); el.position.y = -0.53; sh.add(el);
    el.add(rb(0.075, 0.52, 0.075, navy, 0, -0.25, 0, 0.03)); el.add(rb(0.07, 0.2, 0.045, pale, 0, -0.6, 0, 0.02));
    for (let f = 0; f < 4; f++) el.add(rb(0.013, 0.17, 0.013, pale, -0.024 + f * 0.016, -0.78, 0.01, 0.005));
    arms.push({ sh, el }); }
  const punch = rb(0.05, 0.14, 0.1, T.mat('#8a8f98', { metalness: 0.75, roughness: 0.3 }), 0, -0.64, 0.06, 0.015); arms[1].el.add(punch);
  const fl = new THREE.PointLight('#bcd0ff', 2.0, 3.2, 1.5); fl.position.set(0, 2.05, 0.9); g.add(fl);
  const rim = new THREE.PointLight('#ff4a3a', 1.4, 3, 1.5); rim.position.set(0, 1.6, -0.9); g.add(rim);
  Object.assign(g, { upper, neck, head, arms, faceLight: fl });
  return g;
}

// ---------- vagón ----------
export function carriage(i, o = {}) {
  const g = new THREE.Group(); g.position.z = carZ(i); const zc = -CAR / 2;
  const wallM = new THREE.MeshStandardMaterial({ map: panelTex('#a3abb6'), roughness: 0.75 }), lowM = new THREE.MeshStandardMaterial({ map: panelTex('#3c4a60'), roughness: 0.8 });
  const floor = bx(WID, 0.1, CAR, new THREE.MeshStandardMaterial({ map: floorTex(), roughness: 0.95 }), 0, -0.05, zc); floor.receiveShadow = true; g.add(floor);
  g.add(bx(WID, 0.08, CAR, '#b7bcc3', 0, HGT, zc)); g.add(bx(1.0, 0.03, CAR, '#8e959e', 0, HGT - 0.04, zc));
  for (let k = 0; k < 18; k++) g.add(bx(0.6, 0.012, 0.25, '#5a6068', 0, HGT - 0.06, -0.5 - k));   // rejillas de ventilación
  const segs = [[0, -2.35], [-3.65, -8.35], [-9.65, -14.35], [-15.65, -CAR]];
  const glassM = new THREE.MeshStandardMaterial({ color: '#0a0f18', roughness: 0.08, metalness: 0.6, transparent: true, opacity: 0.6 });
  const leaves = [];
  for (const s of [-1, 1]) {
    const xw = s * WID / 2;
    for (const [a, b] of segs) { const L = a - b, zm = (a + b) / 2;
      g.add(bx(0.08, 0.92, L, lowM, xw, 0.46, zm)); g.add(bx(0.08, 0.42, L, wallM, xw, HGT - 0.21, zm));
      const gl = new THREE.Mesh(new THREE.PlaneGeometry(L, 0.96), glassM); gl.rotation.y = -s * Math.PI / 2; gl.position.set(xw + s * 0.02, 1.4, zm); g.add(gl);
      const np = Math.max(1, Math.round(L / 1.6)); for (let k = 0; k <= np; k++) g.add(bx(0.1, 0.98, 0.12, wallM, xw, 1.4, a - (k * L) / np));
      g.add(bx(0.06, 0.04, L, '#8d949d', xw - s * 0.05, 0.93, zm));
      // banco
      const bl = L - 0.35; if (bl > 0.6) { g.add(rb(0.46, 0.1, bl, new THREE.MeshStandardMaterial({ map: fabricTex(), roughness: 1 }), s * (WID / 2 - 0.28), 0.45, zm, 0.03)); g.add(rb(0.08, 0.48, bl, new THREE.MeshStandardMaterial({ map: fabricTex(), roughness: 1 }), s * (WID / 2 - 0.09), 0.72, zm, 0.03));
        g.add(bx(0.42, 0.38, bl - 0.1, '#20242c', s * (WID / 2 - 0.27), 0.2, zm)); for (const e of [a - 0.17, b + 0.17]) g.add(rb(0.44, 0.4, 0.05, '#9aa1aa', s * (WID / 2 - 0.27), 0.68, e, 0.02)); }
      // anuncios encima de las ventanas
      const na = Math.floor(L / 1.5); for (let k = 0; k < na; k++) { const ad = new THREE.Mesh(new THREE.PlaneGeometry(1.25, 0.36), new THREE.MeshStandardMaterial({ map: adTex(i * 7 + k * 3 + (s > 0 ? 1 : 0) + Math.round(zm)), roughness: 0.6 })); ad.rotation.y = -s * Math.PI / 2; ad.position.set(xw - s * 0.045, HGT - 0.2, a - (k + 0.5) * (L / na)); g.add(ad); }
    }
    for (const dz of DOORS) { g.add(bx(0.12, 2.0, 0.08, '#7d858f', xw, 1.0, dz - 0.69)); g.add(bx(0.12, 2.0, 0.08, '#7d858f', xw, 1.0, dz + 0.69)); g.add(bx(0.12, 0.3, 1.46, wallM, xw, 2.15, dz));
      const lamp = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.05, 0.12), new THREE.MeshStandardMaterial({ color: '#331a00', emissive: new THREE.Color('#ff8a1a'), emissiveIntensity: 0 })); lamp.position.set(xw - s * 0.07, 2.12, dz); g.add(lamp);
      for (const side of [-1, 1]) { const lf = new THREE.Group(); lf.position.set(xw - s * 0.02, 0, dz + side * 0.33); g.add(lf);
        lf.add(rb(0.04, 1.96, 0.64, '#9099a5', 0, 0.98, 0, 0.015)); const dw = new THREE.Mesh(new THREE.PlaneGeometry(0.4, 0.7), glassM); dw.rotation.y = -s * Math.PI / 2; dw.position.set(-s * 0.025, 1.45, 0); lf.add(dw);
        lf.add(bx(0.045, 0.06, 0.64, '#e0b13a', 0, 1.0, 0)); leaves.push({ lf, side, dz, base: dz + side * 0.33, s, lamp }); }
      if (o.map !== false && s < 0) { const mp = new THREE.Mesh(new THREE.PlaneGeometry(0.62, 0.36), new THREE.MeshStandardMaterial({ map: mapTex(), roughness: 0.5 })); mp.rotation.y = Math.PI / 2; mp.position.set(xw + 0.07, 2.05, dz - 1.05); g.add(mp); } }
  }
  // barras
  const brass = T.mat('#d9ad3a', { metalness: 0.6, roughness: 0.3 });
  for (const x of [-0.85, 0.85]) { const bar = T.cyl(0.018, 0.018, CAR - 0.4, brass, x, 1.98, zc, 8); bar.rotation.x = Math.PI / 2; g.add(bar); }
  for (const dz of DOORS) for (const x of [-0.6, 0.6]) g.add(T.cyl(0.022, 0.022, HGT, brass, x, HGT / 2, dz - x * 0.0));
  for (const z of [-6, -12]) g.add(T.cyl(0.022, 0.022, HGT, brass, 0, HGT / 2, z));
  // testeros con puerta de paso
  for (const zz of [0, -CAR]) { g.add(bx(0.9, HGT, 0.06, wallM, -0.95, HGT / 2, zz)); g.add(bx(0.9, HGT, 0.06, wallM, 0.95, HGT / 2, zz)); g.add(bx(0.6, 0.35, 0.06, wallM, 0, HGT - 0.17, zz)); g.add(bx(0.07, 1.95, 0.08, '#6a727c', -0.5, 0.97, zz)); g.add(bx(0.07, 1.95, 0.08, '#6a727c', 0.5, 0.97, zz)); }
  // fluorescentes en carcasas + luces
  const tubeM = new THREE.MeshStandardMaterial({ color: '#ffffff', emissive: new THREE.Color('#d6e4ff'), emissiveIntensity: 1.6 }); const tubes = [];
  for (let k = 0; k < 8; k++) for (const x of [-0.75, 0.75]) { g.add(rb(0.2, 0.05, 1.6, '#c9ced4', x, HGT - 0.05, -1.2 - k * 2.2, 0.02)); const tb = bx(0.12, 0.03, 1.5, k === 5 && x > 0 ? tubeM.clone() : tubeM, x, HGT - 0.085, -1.2 - k * 2.2); g.add(tb); tubes.push(tb); }
  const bad = tubes[11].material;
  const lights = []; for (const zz of [-3, -9, -15]) { const L = new THREE.PointLight('#cfdcff', 4, 9, 1.6); L.position.set(0, HGT - 0.3, zz); g.add(L); lights.push(L); }
  const emerg = new THREE.PointLight('#ff3a2a', 0, 9, 1.5); emerg.position.set(0, HGT - 0.2, zc); g.add(emerg);
  const emBox = new THREE.Mesh(new THREE.BoxGeometry(0.25, 0.06, 0.12), new THREE.MeshStandardMaterial({ color: '#400', emissive: new THREE.Color('#ff2a1a'), emissiveIntensity: 0 })); emBox.position.set(0, HGT - 0.07, zc); g.add(emBox);
  let lvl = 1;
  g.set = (on, t = 0) => { lvl = on; const fl = on > 0 ? 1 - 0.08 * Math.max(0, Math.sin(t * 37) * Math.sin(t * 13.3)) : 0;
    tubeM.emissiveIntensity = 1.6 * on * fl; lights.forEach(L => (L.intensity = 4 * on * fl)); emerg.intensity = 2.2 * (1 - on); emBox.material.emissiveIntensity = 3 * (1 - on);
    bad.emissiveIntensity = on * (Math.sin(t * 23) * Math.sin(t * 7.1) > 0.35 ? 0.15 : 1.6); };
  g.doors = (open, side = -1, beep = 0) => { for (const L of leaves) if (L.s === side) { L.lf.position.z = L.base + L.side * 0.62 * ease.inOut(clamp(open)); L.lamp.material.emissiveIntensity = beep; } };
  g.set(1);
  return g;
}

// exterior del tren (para planos desde el andén o la vía)
export function trainShell(n = 3) {
  const g = new THREE.Group(); const body = T.mat('#c9ccd2', { roughness: 0.45, metalness: 0.35 }), stripe = m('#c8102e'), dark = m('#15171b');
  for (let i = 0; i < n; i++) { const z0 = carZ(i), zc = z0 - CAR / 2;
    for (const s of [-1, 1]) { g.add(bx(0.02, 0.3, CAR, stripe, s * (WID / 2 + 0.06), 0.75, zc)); }
    g.add(rb(WID + 0.12, 0.3, CAR, body, 0, HGT + 0.12, zc, 0.12));
    g.add(bx(WID - 0.2, 0.55, CAR - 1, dark, 0, -0.3, zc));
    for (const zz of [z0 - 2.5, z0 - 3.6, z0 - CAR + 3.6, z0 - CAR + 2.5]) for (const s of [-1, 1]) { const wh = T.cyl(0.42, 0.42, 0.12, m('#2a2c30'), s * 1.0, -0.62, zz, 18); wh.rotation.z = Math.PI / 2; g.add(wh); g.wheels = (g.wheels || []).concat([[s * 1.0, -1.04, zz]]); }
  }
  const cab = new THREE.Group(); g.add(cab); cab.add(rb(WID + 0.12, HGT + 0.5, 0.5, body, 0, HGT / 2 + 0.05, 0.2, 0.15)); cab.add(bx(WID - 0.5, 0.8, 0.05, '#0b0e14', 0, 1.6, 0.47));
  const dest = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 0.2), new THREE.MeshBasicMaterial({ map: tex(512, 72, (c, w, h) => { c.fillStyle = '#100800'; c.fillRect(0, 0, w, h); c.fillStyle = '#ff9a1f'; c.font = '900 52px monospace'; c.textAlign = 'center'; c.fillText('CIRCULAR', w / 2, 56); }) })); dest.position.set(0, 2.2, 0.48); cab.add(dest);
  const hm = new THREE.MeshStandardMaterial({ color: '#fff', emissive: new THREE.Color('#fff4d8'), emissiveIntensity: 4 }); for (const s of [-1, 1]) cab.add(T.cyl(0.11, 0.11, 0.05, hm, s * 0.95, 0.55, 0.47, 14).rotateX(Math.PI / 2));
  const hl = new THREE.SpotLight('#fff1d0', 60, 60, 0.45, 0.5, 1.2); hl.position.set(0, 0.6, 0.6); hl.target.position.set(0, -0.4, 20); cab.add(hl, hl.target);
  return g;
}

// túnel con luces que pasan
export function tunnel() {
  const g = new THREE.Group(); const mm = new THREE.MeshBasicMaterial({ color: '#ffb35a' }); const items = [];
  for (const s of [-1, 1]) { g.add(bx(0.3, 4.5, 400, '#15161a', s * 3.0, 1.0, -100));
    for (let k = 0; k < 14; k++) { const b = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.08, 0.9), mm); b.position.set(s * 2.75, 1.55 + s * 0.1, 0); g.add(b); items.push({ b, off: k * 5 + (s > 0 ? 2.3 : 0) }); } }
  // andén iluminado y vacío que pasa a toda velocidad por las ventanillas de la izquierda
  const plat = new THREE.Group(); g.add(plat); const pm = new THREE.MeshStandardMaterial({ map: tilesTex(), emissive: new THREE.Color('#fff4e0'), emissiveMap: tilesTex(), emissiveIntensity: 0.9 });
  plat.add(bx(0.1, 3.2, 34, pm, -2.85, 1.2, 0)); plat.add(bx(1.3, 0.1, 34, '#8a8780', -2.2, -0.02, 0));
  for (let k = -3; k <= 3; k++) plat.add(bx(0.3, 3, 0.3, '#d8d2c4', -2.5, 1.4, k * 5));
  const pl = new THREE.PointLight('#fff0d8', 0, 10, 1.4); pl.position.set(-2.3, 2, 0); plat.add(pl); plat.visible = false;
  g.update = (t, speed = 38, plats = []) => { for (const it of items) it.b.position.z = 15 - (((t * speed + it.off) % 70) + 70) % 70;
    plat.visible = false; pl.intensity = 0; for (const at of plats) { const z = 45 - (t - at) * 55; if (z > -60 && z < 45) { plat.visible = true; plat.position.z = z; pl.intensity = 12; } } };
  return g;
}

// estación a oscuras (andén a la izquierda del tren, x < 0)
export function darkStation(o = {}) {
  const g = new THREE.Group(); const L = o.len || 70, z0 = o.z || -9;
  g.add(bx(5.2, 1.2, L, new THREE.MeshStandardMaterial({ map: tilesTex(), color: '#5a5a5a', roughness: 0.95 }), -4.1, -0.6, z0));
  g.add(bx(0.35, 0.02, L, '#b8902a', -1.72, 0.012, z0));
  g.add(bx(0.4, 6, L, new THREE.MeshStandardMaterial({ map: tilesTex(), roughness: 0.9 }), -6.9, 2.5, z0));
  g.add(bx(14, 0.4, L, '#1a1b1e', -1, 4.6, z0));
  for (let k = -3; k <= 3; k++) { g.add(rb(0.5, 4.4, 0.5, '#4a4c50', -4.4, 2.2, z0 + k * 8, 0.05)); }
  const sign = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 0.6), new THREE.MeshStandardMaterial({ roughness: 0.9, map: tex(512, 96, (c, w, h) => { c.fillStyle = '#d9d6cc'; c.fillRect(0, 0, w, h); c.fillStyle = '#6e7378'; c.fillRect(8, 8, 80, h - 16); c.fillStyle = '#e8e6e0'; c.font = '900 70px sans-serif'; c.textAlign = 'center'; c.fillText('6', 48, 74); c.fillStyle = '#1e2770'; c.fillRect(96, 8, w - 104, h - 16);
    const r = rng(9); c.fillStyle = '#6a5a4a'; for (let i = 0; i < 28; i++) c.fillRect(110 + r() * 360, 24 + r() * 50, 10 + r() * 30, 4 + r() * 12); }) })); sign.rotation.y = Math.PI / 2; sign.position.set(-6.68, 2.6, z0 + 4); g.add(sign);
  for (const zz of [z0 - 10, z0 + 14]) { g.add(rb(1.6, 0.08, 0.4, '#3a2a20', -5.9, 0.45, zz, 0.02)); }
  // vías
  g.add(bx(3.2, 0.1, L, '#1a1714', 0, -1.15, z0)); for (const x of [-0.72, 0.72]) g.add(bx(0.07, 0.12, L, T.mat('#7a7c80', { metalness: 0.8, roughness: 0.35 }), x, -1.04, z0));
  for (let k = 0; k < L / 0.7; k++) g.add(bx(2.4, 0.06, 0.22, '#2e2620', 0, -1.1, z0 - L / 2 + k * 0.7));
  const far = new THREE.PointLight('#9fb4d8', 0.6, 14, 1.6); far.position.set(-5, 3.5, z0 - 22); g.add(far);
  const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.06, 8, 6), new THREE.MeshStandardMaterial({ emissive: new THREE.Color('#cfe0ff'), emissiveIntensity: 3 })); bulb.position.copy(far.position); g.add(bulb);
  g.update = (t) => { const on = Math.sin(t * 9) * Math.sin(t * 2.3) > -0.4 ? 1 : 0.1; far.intensity = 0.6 * on; bulb.material.emissiveIntensity = 3 * on; };
  return g;
}

// polvo flotando en la luz
export function dust(n, box, seed = 3) {
  const r = rng(seed), base = [], pos = new Float32Array(n * 3); for (let i = 0; i < n; i++) base.push([box[0] + r() * (box[3] - box[0]), box[1] + r() * (box[4] - box[1]), box[2] + r() * (box[5] - box[2]), r() * 6]);
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const p = new THREE.Points(geo, new THREE.PointsMaterial({ color: '#dfe8ff', size: 0.02, map: softTex(), transparent: true, opacity: 0.55, depthWrite: false, blending: THREE.AdditiveBlending }));
  p.update = (t) => { for (let i = 0; i < n; i++) { const [x, y, z, ph] = base[i]; pos[i * 3] = x + Math.sin(t * 0.3 + ph) * 0.15; pos[i * 3 + 1] = y + Math.sin(t * 0.21 + ph * 2) * 0.1; pos[i * 3 + 2] = z + Math.cos(t * 0.25 + ph) * 0.15; } geo.attributes.position.needsUpdate = true; };
  return p;
}
// chispas de frenado: emisor en un punto, partículas balísticas
export function sparks(n = 160, seed = 5) {
  const r = rng(seed), pos = new Float32Array(n * 3), P = []; for (let i = 0; i < n; i++) P.push({ ph: r(), vx: (r() - 0.5) * 2, vy: 1 + r() * 2.5, vz: 2 + r() * 5 });
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const pts = new THREE.Points(geo, new THREE.PointsMaterial({ color: '#ffb347', size: 0.07, map: softTex(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
  const light = new THREE.PointLight('#ff9a3a', 0, 5, 1.5); pts.add(light);
  pts.update = (t, amt = 1) => { for (let i = 0; i < n; i++) { const p = P[i], k = ((t * 1.6 + p.ph) % 1) * 0.55; pos[i * 3] = p.vx * k; pos[i * 3 + 1] = p.vy * k - 4.9 * k * k; pos[i * 3 + 2] = p.vz * k; if (amt <= 0) pos[i * 3 + 1] = -99; }
    geo.attributes.position.needsUpdate = true; pts.material.opacity = amt; light.intensity = 3 * amt * (0.7 + 0.3 * Math.sin(t * 50)); };
  return pts;
}

// mundo estándar: 3 vagones + túnel o estación + personajes
export function world(o = {}) {
  const st = T.stage({ fov: o.fov || 60, sky: '#020306', fog: o.fog || [12, 46], fogColor: '#020308', ambient: o.ambient ?? 0.12, ambientSky: '#30406a', keyIntensity: 0.0, bloom: 0.6, bloomThreshold: 0.8 });
  T.getRenderer().toneMappingExposure = o.exposure || 0.85;
  st.scene.add(st.camera);
  const train = new THREE.Group(); st.add(train);
  const cars = [0, 1, 2].map(i => { const c = carriage(i); train.add(c); return c; });
  if (o.shell) train.add(trainShell());
  const tun = o.station ? null : st.add(tunnel());
  const sta = o.station ? st.add(darkStation()) : null;
  const amparo = person({ seated: true, top: '#6b4a78', legs: '#3a3346', hair: 'bun', hairColor: '#b9b4ae', skin: '#d8ad90', glasses: true }); amparo.position.set(-0.95, 0, -6.6); amparo.rotation.y = Math.PI / 2; train.add(amparo);
  const cart = new THREE.Group(); cart.add(rb(0.34, 0.55, 0.26, new THREE.MeshStandardMaterial({ map: tex(128, 128, (g, w, h) => { const n = 8; for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { g.fillStyle = (x + y) % 2 ? '#a3262b' : '#e9dcc4'; g.fillRect(x * w / n, y * h / n, w / n, h / n); } }), roughness: 0.9 }), 0, 0.42, 0, 0.04));
  cart.add(T.cyl(0.012, 0.012, 0.5, m('#777'), 0, 0.92, -0.11, 6)); cart.add(T.cyl(0.02, 0.02, 0.22, m('#222'), 0, 1.17, -0.11, 6).rotateZ(Math.PI / 2));
  for (const x of [-0.15, 0.15]) cart.add(T.cyl(0.07, 0.07, 0.04, m('#111'), x, 0.07, 0, 12).rotateZ(Math.PI / 2)); cart.position.set(-0.5, 0, -6.0); train.add(cart);
  const chaval = person({ seated: true, top: '#2c4636', legs: '#22252c', hood: true, zip: true }); chaval.position.set(0.95, 0, -9.6); chaval.rotation.y = -Math.PI / 2; chaval.neck.rotation.x = 0.45; chaval.arms.forEach(a => { a.sh.rotation.x = -0.5; a.el.rotation.x = -1.2; }); train.add(chaval);
  const phone = new THREE.Mesh(new THREE.BoxGeometry(0.075, 0.15, 0.01), new THREE.MeshStandardMaterial({ color: '#000', emissive: new THREE.Color('#9fc8ff'), emissiveIntensity: 2.5 })); phone.position.set(0.66, 0.92, -9.6); phone.rotation.set(-1.0, -Math.PI / 2, 0); train.add(phone);
  const pl = new THREE.PointLight('#8fb8ff', 1.0, 1.3, 2); pl.position.set(0.6, 1.05, -9.6); train.add(pl);
  const rev = revisor(); train.add(rev);
  const ds = dust(260, [-1.3, 0.3, -18, 1.3, 2.2, 0]); train.add(ds);
  return { stage: st, train, cars, tun, sta, amparo, cart, chaval, chavalPhone: phone, rev, dust: ds, dispose: () => st.dispose() };
}
export const sway = (c, t, a = 1) => { c.position.x += Math.sin(t * 1.7) * 0.012 * a; c.position.y += Math.sin(t * 9.3) * 0.005 * a + Math.sin(t * 2.1) * 0.01 * a; c.rotation.z += Math.sin(t * 1.3) * 0.005 * a; };
export const handheld = (c, t, a = 1) => { c.position.x += (Math.sin(t * 1.1) + Math.sin(t * 2.7) * 0.5) * 0.006 * a; c.position.y += (Math.sin(t * 1.4) + Math.sin(t * 3.1) * 0.4) * 0.005 * a; c.rotation.z += Math.sin(t * 0.9) * 0.004 * a; };

// ---------- 2D ----------
// Subtítulos estilo reels: frases cortas de 2–4 palabras, la palabra activa en blanco y negrita, el resto gris.
export function caption(g, t, str, t0, t1, o = {}) {
  const until = o.until ?? t1 + 0.35; if (t < t0 || t >= until) return;
  const words = str.split(' '); const tot = words.reduce((s, w) => s + w.length + 2, 0); let acc = 0; const times = words.map(w => { const a = t0 + (acc / tot) * (t1 - t0); acc += w.length + 2; return a; });
  let cur = 0; for (let i = 0; i < words.length; i++) if (t >= times[i]) cur = i;
  const chunks = []; let ch = [], len = 0; words.forEach((w, i) => { if (ch.length && (ch.length >= 4 || len + w.length > 17)) { chunks.push(ch); ch = []; len = 0; } ch.push(i); len += w.length + 1; if (/[.,…:»?]$/.test(w)) { chunks.push(ch); ch = []; len = 0; } }); if (ch.length) chunks.push(ch);
  for (let i = chunks.length - 1; i > 0; i--) if (chunks[i].length === 1 && chunks[i - 1].reduce((q, j) => q + words[j].length + 1, 0) + words[chunks[i][0]].length <= 22 && !/[.,…:»?]$/.test(words[chunks[i - 1].at(-1)])) { chunks[i - 1].push(...chunks[i]); chunks.splice(i, 1); }
  const chunk = chunks.find(c => c.includes(cur)); const y = o.y ?? 470, size = o.size ?? 82;
  g.save(); g.font = `900 ${size}px "${FONTS.ui}"`; const sp = g.measureText(' ').width; const ws = chunk.map(j => g.measureText(words[j]).width); g.restore();
  let x = W / 2 - (ws.reduce((a, b) => a + b, 0) + sp * (chunk.length - 1)) / 2;
  chunk.forEach((j, k) => { const act = j === cur; const pop = act ? 1 + 0.06 * Math.exp(-(t - times[j]) * 14) : 1;
    g.save(); g.translate(x + ws[k] / 2, y); g.scale(pop, pop); g.shadowColor = 'rgba(0,0,0,.85)'; g.shadowBlur = 18;
    text(g, words[j], 0, 0, { size, font: FONTS.ui, weight: 900, color: j <= cur ? (act ? '#ffffff' : '#c9cdd6') : 'rgba(200,205,214,.45)' }); g.restore(); x += ws[k] + sp; });
}
const _led = {};
export function led(g, str, cx, cy, o = {}) {
  const px = o.px || 16, col = o.color || '#ff9a1f', key = str + px;
  if (!_led[key]) { const c = document.createElement('canvas'); c.width = 240; c.height = 16; const x = c.getContext('2d'); x.fillStyle = '#fff'; x.font = '900 14px monospace'; x.textBaseline = 'top'; x.fillText(str, 0, 1);
    const w = Math.ceil(x.measureText(str).width), d = x.getImageData(0, 0, 240, 16).data, pts = []; for (let yy = 0; yy < 16; yy++) for (let xx = 0; xx < w; xx++) pts.push([xx, yy, d[(yy * 240 + xx) * 4] > 110]); _led[key] = { w, pts }; }
  const { w, pts } = _led[key], ox = cx - (w * px) / 2, oy = cy - 8 * px;
  g.save(); if (o.alpha != null) g.globalAlpha *= o.alpha; g.fillStyle = '#0b0705'; g.strokeStyle = '#3a3a3a'; g.lineWidth = 8; g.beginPath(); g.roundRect(ox - px * 1.6, oy - px * 1.0, w * px + px * 3.2, 16 * px + px * 1.6, 18); g.fill(); g.stroke();
  for (const [x, y, on] of pts) { g.beginPath(); g.arc(ox + x * px + px / 2, oy + y * px + px / 2, px * 0.38, 0, 7); if (on) { g.shadowColor = col; g.shadowBlur = px * 1.4; g.fillStyle = col; } else { g.shadowBlur = 0; g.fillStyle = '#24160b'; } g.fill(); }
  g.restore();
}
export function sign(g, cx, cy, a = 1) { // guiño sutil a la Circular 6: placa gris con el número + banda azul
  g.save(); g.globalAlpha = a; const w = 900, h = 190, bw = 170;
  g.fillStyle = '#f4f4f2'; g.beginPath(); g.roundRect(cx - w / 2 - 10, cy - h / 2 - 10, w + 20, h + 20, 22); g.fill();
  g.fillStyle = '#8a9096'; g.beginPath(); g.roundRect(cx - w / 2, cy - h / 2, bw, h, 14); g.fill();
  text(g, '6', cx - w / 2 + bw / 2, cy + 8, { size: 160, font: FONTS.ui, weight: 900, color: '#fff' });
  const gr = g.createLinearGradient(0, cy - h / 2, 0, cy + h / 2); gr.addColorStop(0, '#2a37a8'); gr.addColorStop(1, '#1a2378');
  g.fillStyle = gr; g.beginPath(); g.roundRect(cx - w / 2 + bw + 14, cy - h / 2, w - bw - 14, h, 14); g.fill();
  text(g, 'LA CIRCULAR', cx + (bw + 14) / 2, cy + 6, { size: 92, font: FONTS.ui, weight: 900, color: '#fff', spacing: 2 }); g.restore();
}
export const vignette = (g, a = 0.7) => { const v = g.createRadialGradient(W / 2, H / 2, 300, W / 2, H / 2, 1150); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, `rgba(0,0,0,${a})`); g.fillStyle = v; g.fillRect(0, 0, W, H); };
let _grain = null;
export function grain(g, t, a = 0.07) { if (!_grain) { _grain = [0, 1, 2, 3].map(k => { const c = document.createElement('canvas'); c.width = 540; c.height = 960; const x = c.getContext('2d'), id = x.createImageData(540, 960); let s = 99 + k * 777; for (let i = 0; i < id.data.length; i += 4) { s = (s * 1664525 + 1013904223) >>> 0; const v = s >>> 24; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255; } x.putImageData(id, 0, 0); return c; }); }
  g.save(); g.globalAlpha = a; g.globalCompositeOperation = 'overlay'; g.drawImage(_grain[Math.floor(t * 24) % 4], 0, 0, W, H); g.restore(); }
// barras de color y líneas de escaneo muy sutiles (look "cinta de seguridad")
export function look(g, t, o = {}) { vignette(g, o.vig ?? 0.72); grain(g, t, o.grain ?? 0.08); }
// proyectar un punto 3D a la pantalla 2D (para números flotantes, etiquetas)
export function toScreen(cam, x, y, z) { const v = new THREE.Vector3(x, y, z).project(cam); return [(v.x + 1) / 2 * W, (1 - v.y) / 2 * H, v.z < 1]; }
// tarjetas A/B estilo videojuego
export function abCards(g, t, A, B, o = {}) {
  const k = ease.outBack(clamp(t / 0.45)), k2 = ease.outBack(clamp((t - 0.18) / 0.45));
  g.save(); g.fillStyle = `rgba(0,0,0,${0.55 * clamp(t / 0.3)})`; g.fillRect(0, 0, W, H); g.restore();
  text(g, o.title || '¿QUÉ HACES?', W / 2, 330, { size: 92, font: FONTS.ui, weight: 900, color: '#fff', alpha: clamp(t / 0.3), spacing: 4 });
  const card = (cy, kk, col, glow, letter, line1, line2, icon) => { if (kk <= 0) return; g.save(); g.translate(W / 2, cy); g.scale(kk, kk); g.rotate((letter === 'A' ? -1 : 1) * 0.015);
    const w = 900, h = 520; g.shadowColor = glow; g.shadowBlur = 50; g.fillStyle = '#0d0f16'; g.beginPath(); g.roundRect(-w / 2, -h / 2, w, h, 34); g.fill(); g.shadowBlur = 0;
    g.lineWidth = 10; g.strokeStyle = col; g.stroke(); g.fillStyle = col; g.beginPath(); g.roundRect(-w / 2 + 34, -h / 2 + 34, 150, 150, 26); g.fill();
    text(g, letter, -w / 2 + 109, -h / 2 + 112, { size: 120, font: FONTS.ui, weight: 900, color: '#fff' });
    if (icon) { g.save(); g.translate(150, -40); icon(g); g.restore(); }
    text(g, line1, -w / 2 + 50, 120, { size: 58, font: FONTS.ui, weight: 900, color: '#fff', align: 'left' }); text(g, line2, -w / 2 + 50, 190, { size: 46, font: FONTS.ui, weight: 800, color: '#c9cdd6', align: 'left' });
    g.restore(); };
  const bob = (p) => Math.sin(t * 2.4 + p) * 6;
  card(800 + bob(0), k, '#2f7bff', 'rgba(47,123,255,.7)', 'A', A[0], A[1], A[2]);
  card(1400 + bob(1.5), k2, '#ff2e3e', 'rgba(255,46,62,.7)', 'B', B[0], B[1], B[2]);
  if (o.timer) { const p = clamp(1 - (t - 0.6) / o.timer); g.fillStyle = 'rgba(255,255,255,.15)'; g.fillRect(140, 1720, 800, 14); g.fillStyle = p < 0.3 ? '#ff2e3e' : '#fff'; g.fillRect(140, 1720, 800 * p, 14); }
}


// ---------- iPhone con WhatsApp (modo oscuro) ----------
export const WA = { bg: '#0b141a', bar: '#1f2c34', inBub: '#1f2c34', outBub: '#005c4b', green: '#00a884', grey: '#8696a0', text: '#e9edef', tick: '#53bdeb' };
// iphone({ onDraw(g,w,h) }) -> grupo 3D (pantalla con CanvasTexture que se repinta en .paint())
export function iphone(o = {}) {
  const g = new THREE.Group(); const cv = document.createElement('canvas'); cv.width = 430; cv.height = 900; const st = new THREE.CanvasTexture(cv); st.colorSpace = THREE.SRGBColorSpace; st.anisotropy = 8;
  const frame = T.mat(o.color || '#3a3a3e', { metalness: 0.85, roughness: 0.25 });
  g.add(new THREE.Mesh(new RoundedBoxGeometry(0.0716, 0.1476, 0.0083, 4, 0.009), frame));
  const glass = new THREE.Mesh(new RoundedBoxGeometry(0.0696, 0.1456, 0.0006, 4, 0.0003), T.mat('#050505', { roughness: 0.1 })); glass.position.z = 0.0041; g.add(glass);
  const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.0672, 0.1432), new THREE.MeshBasicMaterial({ map: st, toneMapped: false })); scr.position.z = 0.00445; g.add(scr);
  for (const [y, h] of [[0.035, 0.008], [0.022, 0.014], [0.005, 0.014]]) g.add(rb(0.002, h, 0.004, frame, -0.0365, y, 0, 0.0008));
  g.add(rb(0.002, 0.022, 0.004, frame, 0.0365, 0.02, 0, 0.0008));
  g.paint = (fn) => { const c = cv.getContext('2d'); c.save(); c.beginPath(); c.roundRect(0, 0, 430, 900, 58); c.clip(); fn(c, 430, 900); c.restore(); c.fillStyle = '#000'; c.beginPath(); c.roundRect(150, 22, 130, 38, 19); c.fill(); st.needsUpdate = true; };
  return g;
}
function iosBar(c, w, time = '01:34', batt = 12, dark = true) { c.fillStyle = dark ? '#fff' : '#000'; c.font = '700 26px -apple-system, Helvetica, sans-serif'; c.textAlign = 'left'; c.fillText(time, 48, 52);
  c.textAlign = 'right'; c.font = '700 20px sans-serif'; c.fillText(`${batt}`, w - 46, 50); c.strokeStyle = c.fillStyle; c.lineWidth = 2; c.strokeRect(w - 106, 33, 38, 20); c.fillStyle = batt < 20 ? '#ff453a' : c.fillStyle; c.fillRect(w - 103, 36, 32 * batt / 100, 14);
  c.fillStyle = dark ? '#fff' : '#000'; for (let i = 0; i < 4; i++) c.fillRect(w - 170 + i * 9, 50 - (i + 1) * 4.5, 6, (i + 1) * 4.5); }
const waIcon = (c, x, y, s) => { c.fillStyle = WA.green; c.beginPath(); c.roundRect(x, y, s, s, s * 0.24); c.fill(); c.fillStyle = '#fff'; c.beginPath(); c.arc(x + s / 2, y + s / 2 - 1, s * 0.3, 0, 7); c.fill(); c.beginPath(); c.moveTo(x + s * 0.28, y + s * 0.78); c.lineTo(x + s * 0.34, y + s * 0.6); c.lineTo(x + s * 0.45, y + s * 0.7); c.fill(); c.fillStyle = WA.green; c.beginPath(); c.arc(x + s / 2, y + s / 2 - 1, s * 0.2, 0, 7); c.fill(); };
// pantalla bloqueada iOS con notificación de WhatsApp
export function drawLock(c, w, h, t, o = {}) {
  const gr = c.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#1b2440'); gr.addColorStop(1, '#05070d'); c.fillStyle = gr; c.fillRect(0, 0, w, h); iosBar(c, w, o.time, o.batt);
  c.fillStyle = 'rgba(255,255,255,.85)'; c.textAlign = 'center'; c.font = '600 24px sans-serif'; c.fillText(o.date || 'sábado, 14 de diciembre', w / 2, 150); c.font = '700 120px -apple-system, Helvetica, sans-serif'; c.fillStyle = '#fff'; c.fillText(o.time || '01:34', w / 2, 270);
  (o.notes || []).forEach((n, i) => { if (t < n.at) return; const k = ease.outBack(clamp((t - n.at) / 0.35)); const y = 330 + i * 128; c.save(); c.translate(w / 2, y + 55); c.scale(k, k); c.translate(-w / 2, -(y + 55));
    c.fillStyle = 'rgba(60,64,72,.82)'; c.beginPath(); c.roundRect(22, y, w - 44, 112, 26); c.fill(); waIcon(c, 40, y + 20, 48);
    c.textAlign = 'left'; c.fillStyle = '#fff'; c.font = '700 23px sans-serif'; c.fillText(n.from, 104, y + 42); c.fillStyle = 'rgba(255,255,255,.55)'; c.font = '500 18px sans-serif'; c.textAlign = 'right'; c.fillText('ahora', w - 42, y + 42);
    c.textAlign = 'left'; c.fillStyle = 'rgba(255,255,255,.92)'; c.font = '500 22px sans-serif'; c.fillText(n.text, 104, y + 80); c.restore(); });
  c.fillStyle = 'rgba(255,255,255,.7)'; c.beginPath(); c.roundRect(w / 2 - 70, h - 26, 140, 8, 4); c.fill(); }
// chat de WhatsApp (oscuro). msgs: [{at, text, me, time}], typing: [t0,t1]
export function drawWA(c, w, h, t, o = {}) {
  c.fillStyle = WA.bg; c.fillRect(0, 0, w, h); c.globalAlpha = 0.05; c.strokeStyle = '#fff'; c.lineWidth = 2; const r = rng(3); for (let i = 0; i < 60; i++) { c.beginPath(); c.arc(r() * w, 130 + r() * h, 6 + r() * 12, 0, 4 + r() * 3); c.stroke(); } c.globalAlpha = 1;
  c.fillStyle = WA.bar; c.fillRect(0, 0, w, 150); iosBar(c, w, o.time, o.batt);
  c.strokeStyle = WA.green; c.lineWidth = 4; c.beginPath(); c.moveTo(34, 98); c.lineTo(22, 110); c.lineTo(34, 122); c.stroke();
  c.fillStyle = o.avatar || '#6b7c93'; c.beginPath(); c.arc(78, 110, 26, 0, 7); c.fill(); c.fillStyle = '#fff'; c.font = '800 24px sans-serif'; c.textAlign = 'center'; c.fillText((o.name || 'Mamá')[0], 78, 119);
  const typing = o.typing && t > o.typing[0] && t < o.typing[1];
  c.textAlign = 'left'; c.fillStyle = WA.text; c.font = '700 27px sans-serif'; c.fillText(o.name || 'Mamá', 116, 106); c.font = '500 19px sans-serif'; c.fillStyle = typing ? WA.green : WA.grey; c.fillText(typing ? 'escribiendo…' : (o.status || 'en línea'), 116, 132);
  c.fillStyle = WA.green; c.beginPath(); c.roundRect(w - 120, 96, 30, 22, 5); c.fill(); c.beginPath(); c.roundRect(w - 62, 98, 26, 22, 12); c.fill();
  let y = 190; c.fillStyle = 'rgba(31,44,52,.9)'; c.beginPath(); c.roundRect(w / 2 - 50, y - 26, 100, 34, 10); c.fill(); c.fillStyle = WA.grey; c.font = '600 17px sans-serif'; c.textAlign = 'center'; c.fillText('HOY', w / 2, y - 3); y += 34;
  for (const mm of o.msgs || []) { if (t < mm.at) continue; c.font = '500 25px sans-serif'; const lines = wrapTxt(c, mm.text, 270); const bw = Math.max(...lines.map(l => c.measureText(l).width)) + 110, bh = 22 + lines.length * 32;
    const k = ease.outBack(clamp((t - mm.at) / 0.28)); const x = mm.me ? w - 20 - bw : 20; c.save(); c.translate(x + (mm.me ? bw : 0), y); c.scale(k, k); c.translate(-(x + (mm.me ? bw : 0)), -y);
    c.fillStyle = mm.me ? WA.outBub : WA.inBub; c.beginPath(); c.roundRect(x, y, bw, bh, 16); c.fill(); c.fillStyle = WA.text; c.textAlign = 'left'; lines.forEach((l, i) => c.fillText(l, x + 18, y + 38 + i * 32));
    c.fillStyle = 'rgba(233,237,239,.6)'; c.font = '500 15px sans-serif'; c.textAlign = 'right'; c.fillText(mm.time || '01:34', x + bw - (mm.me ? 40 : 14), y + bh - 10); if (mm.me) { c.fillStyle = WA.tick; c.fillText('✓✓', x + bw - 12, y + bh - 10); } c.restore(); y += bh + 12; }
  if (typing) { c.fillStyle = WA.inBub; c.beginPath(); c.roundRect(20, y, 96, 50, 16); c.fill(); for (let i = 0; i < 3; i++) { c.fillStyle = `rgba(233,237,239,${0.35 + 0.65 * (Math.sin(t * 9 - i * 1.2) > 0)})`; c.beginPath(); c.arc(46 + i * 22, y + 25, 6, 0, 7); c.fill(); } }
  c.fillStyle = WA.bar; c.fillRect(0, h - 104, w, 104); c.fillStyle = '#2a3942'; c.beginPath(); c.roundRect(16, h - 90, w - 110, 56, 28); c.fill(); c.fillStyle = WA.grey; c.font = '500 22px sans-serif'; c.textAlign = 'left'; c.fillText('Mensaje', 70, h - 54);
  c.fillStyle = WA.green; c.beginPath(); c.arc(w - 50, h - 62, 28, 0, 7); c.fill(); c.fillStyle = '#fff'; c.beginPath(); c.roundRect(w - 56, h - 78, 12, 22, 6); c.fill(); }
// llamada entrante de WhatsApp
export function drawCall(c, w, h, t, o = {}) {
  const gr = c.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#0e2a24'); gr.addColorStop(1, '#0b141a'); c.fillStyle = gr; c.fillRect(0, 0, w, h); iosBar(c, w, o.time, o.batt);
  c.fillStyle = '#6b7c93'; c.beginPath(); c.arc(w / 2, 300, 90 * (1 + 0.04 * Math.sin(t * 6)), 0, 7); c.fill(); c.fillStyle = '#fff'; c.font = '800 80px sans-serif'; c.textAlign = 'center'; c.fillText((o.name || 'Mamá')[0], w / 2, 328);
  c.font = '700 40px sans-serif'; c.fillText(o.name || 'Mamá', w / 2, 460); c.fillStyle = WA.grey; c.font = '500 22px sans-serif'; c.fillText('Llamada de voz de WhatsApp', w / 2, 500);
  for (const [x, col] of [[w / 2 - 110, '#ff3b30'], [w / 2 + 110, WA.green]]) { c.fillStyle = col; c.beginPath(); c.arc(x, h - 170, 46, 0, 7); c.fill(); }
  c.fillStyle = '#fff'; c.font = '700 20px sans-serif'; c.fillText('Rechazar', w / 2 - 110, h - 95); c.fillText('Aceptar', w / 2 + 110, h - 95); }
function wrapTxt(c, s, maxW) { const out = []; let cur = ''; for (const w of s.split(' ')) { const tr = cur ? cur + ' ' + w : w; if (c.measureText(tr).width > maxW && cur) { out.push(cur); cur = w; } else cur = tr; } if (cur) out.push(cur); return out; }

// ---------- ganchos de retención (2D) ----------
// pegatina fija con la regla (se queda arriba durante todo el vídeo una vez anunciada)
export function ruleSticker(g, t, txt = 'NO BAJES EN ESTACIONES A OSCURAS', o = {}) { if (t < 0) return; const k = ease.outBack(clamp(t / 0.4)); const y = o.y ?? 150;
  g.save(); g.translate(W / 2, y); g.scale(k, k); g.font = `900 34px "${FONTS.ui}"`; const tw = g.measureText(txt).width + 120;
  g.fillStyle = 'rgba(200,16,46,.92)'; g.beginPath(); g.roundRect(-tw / 2, -34, tw, 68, 14); g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 3; g.stroke();
  text(g, '⚠', -tw / 2 + 42, 2, { size: 36, font: FONTS.ui, weight: 900, color: '#fff' }); text(g, txt, 24, 2, { size: 34, font: FONTS.ui, weight: 900, color: '#fff' }); g.restore(); }
// banner de notificación tipo iOS que cae desde arriba (aunque el móvil no esté en plano)
export function notifBanner(g, t, from, msg, o = {}) { if (t < 0 || t > (o.dur || 2.6)) return; const k = ease.out(clamp(t / 0.35)) * (1 - ease.inOut(clamp((t - (o.dur || 2.6) + 0.35) / 0.35)));
  const y = -140 + k * (o.y ?? 260); g.save(); g.shadowColor = 'rgba(0,0,0,.6)'; g.shadowBlur = 30; g.fillStyle = 'rgba(40,44,52,.94)'; g.beginPath(); g.roundRect(50, y, W - 100, 150, 36); g.fill(); g.shadowBlur = 0;
  waIcon(g, 84, y + 35, 80); text(g, from, 190, y + 55, { size: 36, font: FONTS.ui, weight: 900, color: '#fff', align: 'left' }); text(g, 'ahora', W - 90, y + 55, { size: 28, font: FONTS.ui, weight: 700, color: 'rgba(255,255,255,.55)', align: 'right' });
  text(g, msg, 190, y + 105, { size: 32, font: FONTS.ui, weight: 700, color: 'rgba(255,255,255,.9)', align: 'left' }); g.restore(); }
// contador que salta (estaciones, asientos…)
export function counter(g, t, label, n, o = {}) { const k = ease.outBack(clamp(t / 0.3)); const pop = 1 + 0.25 * Math.exp(-Math.max(0, t - (o.bumpAt || 0)) * 8) * (t >= (o.bumpAt || 0) ? 1 : 0);
  g.save(); g.translate(W / 2, o.y ?? 1560); g.scale(k, k); g.fillStyle = 'rgba(10,10,14,.75)'; g.beginPath(); g.roundRect(-330, -70, 660, 140, 24); g.fill(); g.strokeStyle = '#ff9a1f'; g.lineWidth = 4; g.stroke();
  text(g, label, -300, 0, { size: 34, font: FONTS.ui, weight: 900, color: '#ffcf8a', align: 'left' }); g.save(); g.translate(250, 2); g.scale(pop, pop); text(g, String(n), 0, 0, { size: 90, font: FONTS.ui, weight: 900, color: '#ff9a1f', glow: 20, glowColor: '#ff9a1f' }); g.restore(); g.restore(); }
// círculo rojo dibujado a mano + flecha (para señalar el detalle escondido)
export function redCircle(g, t, x, y, r = 120, o = {}) { const k = clamp(t / 0.45); if (k <= 0) return; g.save(); g.strokeStyle = '#ff2e3e'; g.lineWidth = 10; g.lineCap = 'round'; g.shadowColor = '#ff2e3e'; g.shadowBlur = 16;
  g.beginPath(); for (let i = 0; i <= 60 * k; i++) { const a = -1.2 + (i / 60) * Math.PI * 2.15, rr = r * (1 + 0.06 * Math.sin(i * 0.5)); i ? g.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr * 0.9) : g.moveTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr * 0.9); } g.stroke(); g.restore(); }
// párpados que se abren (despertar en primera persona)
export function eyelids(g, t, dur = 1.6) { if (t > dur) return; const k = ease.inOut(clamp(t / dur)); const blink = t > dur * 0.35 && t < dur * 0.5 ? 0.6 : 0; const open = Math.max(0, k - blink);
  const h = (H / 2) * (1 - open); g.fillStyle = '#000'; g.beginPath(); g.moveTo(0, 0); g.lineTo(W, 0); g.lineTo(W, h); g.quadraticCurveTo(W / 2, h + 160 * (1 - open), 0, h); g.fill();
  g.beginPath(); g.moveTo(0, H); g.lineTo(W, H); g.lineTo(W, H - h); g.quadraticCurveTo(W / 2, H - h - 160 * (1 - open), 0, H - h); g.fill(); g.fillStyle = `rgba(0,0,0,${0.6 * (1 - k)})`; g.fillRect(0, 0, W, H); }
// interferencia: franjas desplazadas + separación de color
export function glitch(g, t, amt = 1, seed = 1) { if (amt <= 0) return; const r = rng(Math.floor(t * 30) + seed); for (let i = 0; i < 9 * amt; i++) { const y = r() * H, h = 6 + r() * 50; g.fillStyle = `rgba(${r() < 0.5 ? '255,40,60' : '40,200,255'},${0.18 * amt})`; g.fillRect((r() - 0.5) * 80 * amt, y, W, h); }
  g.fillStyle = `rgba(255,255,255,${0.05 * amt})`; for (let y = 0; y < H; y += 6) g.fillRect(0, y, W, 2); }
// chip "PARTE N" arriba a la izquierda
export function partChip(g, n, o = {}) { g.save(); g.globalAlpha = o.alpha ?? 0.85; g.fillStyle = 'rgba(0,0,0,.55)'; g.beginPath(); g.roundRect(40, 60, 210, 54, 27); g.fill(); g.fillStyle = '#ff3b47'; g.beginPath(); g.arc(70, 87, 9, 0, 7); g.fill();
  text(g, `PARTE ${n}`, 92, 88, { size: 28, font: FONTS.ui, weight: 900, color: '#fff', align: 'left', spacing: 2 }); g.restore(); }
