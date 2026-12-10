// doc.js — EP04 v2 «documental de impacto»: real NASA / Wikimedia imagery, 3D satellite globe,
// fast cuts (1–3 s), kinetic word-by-word captions, punchy typography. 1920x1080 @ 24 fps.
import { E, registerShot, ease, clamp, lerp, prog, rng } from '/engine/core.js';
import { loadPhotos } from '/engine/photo.js';
import { SA, CMP, GEO } from './geo.js';

const W = 1920, H = 1080, YEL = '#ffd21f', RED = '#e8322a', INK = '#0b0b0f', CREAM = '#fff6e4';
await Promise.all([['Anton', '/assets/fonts/Anton-Regular.ttf'], ['Bebas', '/assets/fonts/BebasNeue-Regular.ttf'], ['Elite', '/assets/fonts/SpecialElite-Regular.ttf']].map(async ([n, u]) => {
  try { const b = await (await fetch(u)).arrayBuffer(); const f = new FontFace(n, b); await f.load(); document.fonts.add(f); } catch (e) { console.log('font', n, e.message); }
}));
const R_ = '/project/assets/real/', A_ = '/project/assets/';
const IMG = await loadPhotos(Object.fromEntries([
  ...['chuqui', 'soja', 'unasur', 'salar_atacama', 'amazon_mouth', 'earth', 'earth_limb', 'sa_night', 'sa_coast_night', 'amazon', 'andes', 'chile_andes', 'atacama', 'saopaulo', 'bsas', 'brazil_coast', 'planalto', 'casarosada', 'maracana', 'protesta2', 'uyuni', 'rio', 'machupicchu', 'bolivar', 'brasilia', 'iguazu'].map(k => [k, R_ + k + '.jpg']),
  ...['sa', 'rusia', 'canada', 'china', 'eeuu'].map(k => ['sat_' + k, A_ + 'sat_' + k + '.jpg'])]));
const SAT = await (await fetch(A_ + 'sat.json')).json();
const WORDS = await (await fetch('/project/timeline/words.json')).json();

// ---------- small helpers ----------
const sm = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
const pop = (t, at, d = 0.3) => (t < at ? 0 : ease.outBack(prog(t, at, at + d)));
const inn = (t, at, d = 0.25) => ease.out(prog(t, at, at + d));
function TX(g, s, x, y, size, col = '#fff', o = {}) {
  g.save(); g.font = `${size}px "${o.font || 'Anton'}"`; g.textAlign = o.align || 'center'; g.textBaseline = 'middle';
  if (o.ls) g.letterSpacing = o.ls + 'px'; if (o.alpha != null) g.globalAlpha *= o.alpha;
  if (o.shadow !== 0) { g.shadowColor = 'rgba(0,0,0,.65)'; g.shadowBlur = o.shadow ?? size * 0.25; g.shadowOffsetY = size * 0.04; }
  const sw = o.stroke ?? size * 0.1; if (sw) { g.lineJoin = 'round'; g.strokeStyle = o.sc || INK; g.lineWidth = sw; g.strokeText(s, x, y); g.shadowColor = 'transparent'; }
  g.fillStyle = col; g.fillText(s, x, y); g.restore();
}
const tw = (g, s, size, font = 'Anton') => { g.save(); g.font = `${size}px "${font}"`; const w = g.measureText(s).width; g.restore(); return w; };
function box(g, x, y, w, h, fill, r = 10) { g.beginPath(); g.roundRect(x, y, w, h, r); g.fillStyle = fill; g.fill(); }
// photo covering the frame with a Ken Burns move; o: { z:[z0,z1], fx:[a,b], fy:[a,b], filter, dur }
function cover(g, img, t, dur, o = {}) {
  if (!img) { g.fillStyle = '#111'; g.fillRect(0, 0, W, H); return; }
  const k = sm(t / dur), z = lerp(...(o.z || [1.05, 1.18]), o.lin ? t / dur : k);
  const fx = lerp(...(o.fx || [0.5, 0.5]), k), fy = lerp(...(o.fy || [0.5, 0.5]), k);
  const s = Math.max(W / img.width, H / img.height) * z, iw = img.width * s, ih = img.height * s;
  g.save(); if (o.filter) g.filter = o.filter;
  g.drawImage(img, clamp(W / 2 - iw * fx, W - iw, 0), clamp(H / 2 - ih * fy, H - ih, 0), iw, ih); g.restore();
}
function shake(g, t, at, amp = 14, d = 0.35) { const k = t - at; if (k < 0 || k > d) return; const a = amp * (1 - k / d); g.translate(Math.sin(k * 90) * a, Math.cos(k * 70) * a); }
function vignette(g, a = 0.55) { const v = g.createRadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, W * 0.62); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, `rgba(0,0,0,${a})`); g.fillStyle = v; g.fillRect(0, 0, W, H); }
function flash(g, t, at = 0, d = 0.18, col = '#fff') { const k = t - at; if (k < 0 || k > d) return; g.save(); g.globalAlpha = (1 - k / d) ** 2; g.fillStyle = col; g.fillRect(0, 0, W, H); g.restore(); }
function tint(g, col, a, op = 'source-over') { g.save(); g.globalCompositeOperation = op; g.globalAlpha = a; g.fillStyle = col; g.fillRect(0, 0, W, H); g.restore(); }
function letterbox(g, h = 0) { if (!h) return; g.fillStyle = '#000'; g.fillRect(0, 0, W, h); g.fillRect(0, H - h, W, h); }
function lightLeak(g, t, col = 'rgba(255,150,60,', x = 0.15) { const cx = W * (x + 0.1 * Math.sin(t * 0.7)); const r = g.createRadialGradient(cx, -100, 0, cx, -100, 900); r.addColorStop(0, col + '.45)'); r.addColorStop(1, col + '0)'); g.save(); g.globalCompositeOperation = 'screen'; g.fillStyle = r; g.fillRect(0, 0, W, H); g.restore(); }
// rgb split glitch on a short window
function glitch(g, t, at, d = 0.25) { const k = t - at; if (k < 0 || k > d) return; const c = g.canvas, r = rng(Math.floor(k * 60) + 3); g.save(); g.setTransform(1, 0, 0, 1, 0, 0); for (let i = 0; i < 7; i++) { const y = r() * c.height, h = 10 + r() * 60, dx = (r() - 0.5) * 120; g.drawImage(c, 0, y, c.width, h, dx, y, c.width, h); } g.globalCompositeOperation = 'screen'; g.globalAlpha = 0.35; g.drawImage(c, 8, 0); g.restore(); }
// label tag (yellow box, black text)
function tag(g, s, x, y, size, t, at, o = {}) { const k = pop(t, at, 0.28); if (k <= 0) return; const w = tw(g, s, size, o.font || 'Anton') + size * 0.7, h = size * 1.35; g.save(); g.translate(x, y); g.rotate(o.rot ?? -0.02); g.scale(k, k); g.shadowColor = 'rgba(0,0,0,.5)'; g.shadowBlur = 24; box(g, -w / 2, -h / 2, w, h, o.bg || YEL, 6); g.shadowColor = 'transparent'; TX(g, s, 0, 2, size, o.col || INK, { stroke: 0, shadow: 0, font: o.font }); g.restore(); }
// ticking counter
const fmt = (n) => Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, '.');

// ---------- maps (geo.js px space; continent 1000 px tall) ----------
const COUNTRIES = Object.keys(SA);
function pathOf(g, polys) { g.beginPath(); for (const p of polys) { p.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.closePath(); } }
const centroid = (polys) => { let sx = 0, sy = 0, n = 0; for (const p of polys) for (const [x, y] of p) { sx += x; sy += y; n++; } return [sx / n, sy / n]; };
const CEN = Object.fromEntries(COUNTRIES.map(k => [k, centroid(SA[k])]));
function satImg(g, key) { const m = SAT[key]; g.drawImage(IMG['sat_' + key], m.x, m.y, m.w, m.h); }
// sat continent; o.split 0..1 pieces drift apart; o.borders alpha; o.gold glow alpha; o.dimOcean
function satMap(g, t, o = {}) {
  const split = o.split || 0, r = rng(9);
  if (o.ocean !== false) { g.save(); g.globalAlpha = o.oceanA ?? 0.35; satImg(g, 'sa'); g.restore(); }
  for (const k of COUNTRIES) {
    const [cx, cy] = CEN[k], d = Math.hypot(cx, cy) || 1, a = (r() - 0.5) * 0.5;
    const dx = split * (cx / d * 120 + Math.cos(a) * 30), dy = split * (cy / d * 120 + Math.sin(a) * 30);
    g.save(); g.translate(dx, dy); if (split) { g.translate(cx, cy); g.rotate(a * split * 0.5); g.translate(-cx, -cy); }
    if (o.gold) { g.save(); g.shadowColor = YEL; g.shadowBlur = 60 * o.gold; pathOf(g, SA[k]); g.fillStyle = `rgba(255,210,31,${0.25 * o.gold})`; g.fill(); g.restore(); }
    g.save(); pathOf(g, SA[k]); g.clip(); satImg(g, 'sa'); if (o.tintCol) { g.globalAlpha = o.tintA ?? 0.3; g.fillStyle = o.tintCol; g.fillRect(-800, -800, 1600, 1600); } g.restore();
    if (o.borders) { pathOf(g, SA[k]); g.strokeStyle = `rgba(255,255,255,${o.borders})`; g.lineWidth = 2.2; g.lineJoin = 'round'; g.stroke(); }
    if (o.gold) { pathOf(g, SA[k]); g.strokeStyle = `rgba(255,210,31,${o.gold * (1 - (o.goldInner ?? 0.6))})`; g.lineWidth = 2; g.stroke(); }
    g.restore();
  }
  if (o.outline) { g.save(); g.shadowColor = YEL; g.shadowBlur = 30; for (const k of COUNTRIES) { pathOf(g, SA[k]); g.strokeStyle = `rgba(255,210,31,${o.outline})`; g.lineWidth = 5; g.stroke(); } g.restore(); for (const k of COUNTRIES) { g.save(); pathOf(g, SA[k]); g.clip(); satImg(g, 'sa'); g.restore(); } }
}
function satShape(g, key, alpha = 1, glowCol = null) {
  g.save(); g.globalAlpha = alpha; if (glowCol) { g.save(); g.shadowColor = glowCol; g.shadowBlur = 40; pathOf(g, CMP[key]); g.fillStyle = glowCol; g.fill(); g.restore(); }
  pathOf(g, CMP[key]); g.clip(); satImg(g, key); g.restore(); g.save(); g.globalAlpha = alpha; pathOf(g, CMP[key]); g.strokeStyle = 'rgba(255,255,255,.8)'; g.lineWidth = 2.5; g.stroke(); g.restore();
}
function space(g, t, seed = 5) { g.fillStyle = '#03040a'; g.fillRect(0, 0, W, H); const r = rng(seed); for (let i = 0; i < 260; i++) { const x = r() * W, y = r() * H, s = r() * 1.8 + 0.3; g.globalAlpha = 0.3 + 0.7 * Math.abs(Math.sin(t * (0.5 + r()) + i)); g.fillStyle = '#fff'; g.fillRect(x, y, s, s); } g.globalAlpha = 1; const neb = g.createRadialGradient(W * 0.8, H * 0.2, 0, W * 0.8, H * 0.2, 900); neb.addColorStop(0, 'rgba(40,70,140,.35)'); neb.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = neb; g.fillRect(0, 0, W, H); }

// ---------- flags (simplified, drawn) ----------
function star(g, x, y, r, col) { g.beginPath(); for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, rr = i % 2 ? r * 0.45 : r; g.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr); } g.closePath(); g.fillStyle = col; g.fill(); }
const hz = (g, w, h, cols, wts) => { const tot = (wts || cols.map(() => 1)).reduce((a, b) => a + b, 0); let y = 0; cols.forEach((c, i) => { const hh = h * (wts ? wts[i] : 1) / tot; g.fillStyle = c; g.fillRect(0, y, w, hh + 1); y += hh; }); };
const FLAGS = {
  argentina: (g, w, h) => { hz(g, w, h, ['#74acdf', '#fff', '#74acdf']); g.beginPath(); g.arc(w / 2, h / 2, h * 0.11, 0, 7); g.fillStyle = '#f6b40e'; g.fill(); },
  brasil: (g, w, h) => { g.fillStyle = '#009b3a'; g.fillRect(0, 0, w, h); g.beginPath(); g.moveTo(w / 2, h * 0.1); g.lineTo(w * 0.92, h / 2); g.lineTo(w / 2, h * 0.9); g.lineTo(w * 0.08, h / 2); g.closePath(); g.fillStyle = '#fedf00'; g.fill(); g.beginPath(); g.arc(w / 2, h / 2, h * 0.23, 0, 7); g.fillStyle = '#002776'; g.fill(); },
  chile: (g, w, h) => { hz(g, w, h, ['#fff', '#d52b1e']); g.fillStyle = '#0039a6'; g.fillRect(0, 0, w / 3, h / 2); star(g, w / 6, h / 4, h * 0.13, '#fff'); },
  colombia: (g, w, h) => hz(g, w, h, ['#fcd116', '#003893', '#ce1126'], [2, 1, 1]),
  ecuador: (g, w, h) => { hz(g, w, h, ['#ffdd00', '#034ea2', '#ed1c24'], [2, 1, 1]); g.beginPath(); g.ellipse(w / 2, h / 2, h * 0.12, h * 0.16, 0, 0, 7); g.fillStyle = '#7a5a2a'; g.fill(); },
  peru: (g, w, h) => { g.fillStyle = '#d91023'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; g.fillRect(w / 3, 0, w / 3, h); },
  venezuela: (g, w, h) => { hz(g, w, h, ['#ffcc00', '#00247d', '#cf142b']); for (let i = 0; i < 8; i++) { const a = Math.PI * (1.15 + i * 0.1); star(g, w / 2 + Math.cos(a) * h * 0.28, h * 0.68 + Math.sin(a) * h * 0.28, h * 0.04, '#fff'); } },
  bolivia: (g, w, h) => hz(g, w, h, ['#d52b1e', '#f9e300', '#007934']),
  paraguay: (g, w, h) => { hz(g, w, h, ['#d52b1e', '#fff', '#0038a8']); g.beginPath(); g.arc(w / 2, h / 2, h * 0.1, 0, 7); g.strokeStyle = '#2a6a2a'; g.lineWidth = h * 0.03; g.stroke(); },
  uruguay: (g, w, h) => { for (let i = 0; i < 9; i++) { g.fillStyle = i % 2 ? '#0038a8' : '#fff'; g.fillRect(0, i * h / 9, w, h / 9 + 1); } g.fillStyle = '#fff'; g.fillRect(0, 0, w * 0.38, h * 5 / 9); g.beginPath(); g.arc(w * 0.19, h * 0.27, h * 0.12, 0, 7); g.fillStyle = '#fcd116'; g.fill(); },
  guyana: (g, w, h) => { g.fillStyle = '#009e49'; g.fillRect(0, 0, w, h); g.beginPath(); g.moveTo(0, 0); g.lineTo(w, h / 2); g.lineTo(0, h); g.closePath(); g.fillStyle = '#fcd116'; g.fill(); g.beginPath(); g.moveTo(0, h * 0.05); g.lineTo(w * 0.48, h / 2); g.lineTo(0, h * 0.95); g.closePath(); g.fillStyle = '#ce1126'; g.fill(); },
  surinam: (g, w, h) => { hz(g, w, h, ['#377e3f', '#fff', '#b40a2d', '#fff', '#377e3f'], [2, 1, 4, 1, 2]); star(g, w / 2, h / 2, h * 0.17, '#ecc81d'); },
  union: (g, w, h, t = 0) => { g.fillStyle = '#1f7a4d'; g.fillRect(0, 0, w, h); g.fillStyle = '#1d4f9a'; g.fillRect(0, h * 0.72, w, h * 0.28); g.beginPath(); g.arc(w / 2, h * 0.4, h * 0.15, 0, 7); g.fillStyle = YEL; g.fill(); for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2 + t * 0.3; star(g, w / 2 + Math.cos(a) * h * 0.29, h * 0.4 + Math.sin(a) * h * 0.29, h * 0.04, '#fff'); } },
};
const ORDER = ['brasil', 'argentina', 'colombia', 'peru', 'venezuela', 'chile', 'ecuador', 'bolivia', 'paraguay', 'uruguay', 'guyana', 'surinam'];
const flagCache = {};
function flagCanvas(name, t = 0) { if (name !== 'union' && flagCache[name]) return flagCache[name]; const c = document.createElement('canvas'); c.width = 600; c.height = 400; FLAGS[name](c.getContext('2d'), 600, 400, t); if (name !== 'union') flagCache[name] = c; return c; }
// waving flag drawn in vertical slices with lighting
function wavingFlag(g, name, x, y, w, t, amp = 1) {
  const c = flagCanvas(name, t), h = w * 2 / 3, N = 60;
  for (let i = 0; i < N; i++) { const u = i / N, off = Math.sin(u * 7 - t * 6) * 14 * amp * u, sw = w / N; g.drawImage(c, u * 600, 0, 600 / N + 1, 400, x - w / 2 + u * w, y - h / 2 + off, sw + 1, h); const l = Math.cos(u * 7 - t * 6) * 0.22 * amp * u; g.fillStyle = l > 0 ? `rgba(255,255,255,${l})` : `rgba(0,0,0,${-l})`; g.fillRect(x - w / 2 + u * w, y - h / 2 + off, sw + 1, h); }
}

// ---------- kinetic captions (word by word, 1–3 word chunks) ----------
const CHUNKS = (() => { const out = []; let cur = []; WORDS.forEach((w, i) => { cur.push(w); const end = /[.,;:?!…]$/.test(w.word) || cur.length >= 3 || (WORDS[i + 1] && WORDS[i + 1].start - w.end > 0.25); if (end) { out.push(cur); cur = []; } }); if (cur.length) out.push(cur); return out; })();
const KEY = /^(sudam[ée]rica|rusia|tú|no|uno|solo|grande|presidente|doce|bandera|pasaporte|capital|idioma|dinero|selección|fútbol|tristes|difícil|dieciocho|diecisiete|diez|español|portugués|crisis|pequeños|divididos|planeta|carpeta)$/i;
function captions(g, gt, o = {}) {
  const ci = CHUNKS.findIndex(c => gt >= c[0].start - 0.05 && gt < (CHUNKS[CHUNKS.indexOf(c) + 1]?.[0].start ?? c[c.length - 1].end + 0.6));
  if (ci < 0) return; const ch = CHUNKS[ci]; const size = o.size || 92, y = o.y || 905;
  const words = ch.map(w => w.word.replace(/[¿?¡!…,.;:]/g, '').toUpperCase()).filter(Boolean); if (!words.length) return;
  const gap = size * 0.28, ws = words.map(s => tw(g, s, size)); const total = ws.reduce((a, b) => a + b, 0) + gap * (words.length - 1);
  let x = W / 2 - total / 2; const k0 = ease.outBack(prog(gt, ch[0].start - 0.05, ch[0].start + 0.12));
  g.save(); g.translate(W / 2, y); g.scale(0.85 + 0.15 * k0, 0.85 + 0.15 * k0); g.translate(-W / 2, -y);
  words.forEach((s, i) => { const w = ch[i]; const on = gt >= w.start - 0.03; const isKey = KEY.test(s.toLowerCase()); const col = on && (isKey || i === words.findIndex((_, j) => gt >= ch[j].start && (j === words.length - 1 || gt < ch[j + 1].start))) ? YEL : '#fff';
    const kk = on ? ease.outBack(prog(gt, w.start - 0.03, w.start + 0.1)) : 0.0; g.save(); g.translate(x + ws[i] / 2, y); g.scale(0.7 + 0.3 * kk, 0.7 + 0.3 * kk); TX(g, s, 0, 0, size, col, { alpha: on ? 1 : 0.0, stroke: size * 0.16, shadow: 30 }); g.restore(); x += ws[i] + gap; });
  g.restore();
}

// ---------- 3D satellite globe ----------
const D2R = Math.PI / 180;
function invSA(x, y) { const lat = GEO.cy - y / GEO.S; const lon = GEO.lon0 + (x / GEO.S + GEO.cx) / Math.cos(lat * D2R); return [lon, lat]; }
function overlayTex(T, draw) { const c = document.createElement('canvas'); c.width = 4096; c.height = 2048; const g = c.getContext('2d'); const P = (lon, lat) => [(lon + 180) / 360 * 4096, (90 - lat) / 180 * 2048]; draw(g, P); const tx = new T.THREE.CanvasTexture(c); tx.colorSpace = T.THREE.SRGBColorSpace; tx.anisotropy = 8; return tx; }
function globe(T, o = {}) {
  const { THREE } = T; const R = T.getRenderer(); const scene = new THREE.Scene(); scene.background = new THREE.Color('#02030a');
  const cam = new THREE.PerspectiveCamera(o.fov || 30, W / H, 0.1, 1000); cam.position.set(0, 0, 4.2);
  const tex = new THREE.Texture(IMG.earth); tex.needsUpdate = true; tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  const tilt = new THREE.Group(), spin = new THREE.Group(); tilt.add(spin); scene.add(tilt);
  const earth = new THREE.Mesh(new THREE.SphereGeometry(1, 128, 96), new THREE.MeshPhongMaterial({ map: tex, shininess: 12, specular: new THREE.Color('#223344') })); spin.add(earth);
  const lines = overlayTex(T, (g, P) => { g.lineJoin = 'round'; for (const k of COUNTRIES) for (const p of SA[k]) { g.beginPath(); p.forEach(([x, y], i) => { const [u, v] = P(...invSA(x, y)); i ? g.lineTo(u, v) : g.moveTo(u, v); }); g.closePath(); g.strokeStyle = '#ffffff'; g.lineWidth = 2.5; g.stroke(); } });
  const gold = overlayTex(T, (g, P) => { g.lineJoin = 'round'; g.shadowColor = YEL; g.shadowBlur = 18; for (const k of COUNTRIES) for (const p of SA[k]) { g.beginPath(); p.forEach(([x, y], i) => { const [u, v] = P(...invSA(x, y)); i ? g.lineTo(u, v) : g.moveTo(u, v); }); g.closePath(); g.fillStyle = 'rgba(255,200,30,.22)'; g.fill(); g.strokeStyle = 'rgba(255,215,60,.9)'; g.lineWidth = 3; g.stroke(); } });
  const mk = (map, r) => { const m = new THREE.Mesh(new THREE.SphereGeometry(r, 128, 96), new THREE.MeshBasicMaterial({ map, transparent: true, opacity: 0, depthWrite: false })); spin.add(m); return m; };
  const L = mk(lines, 1.002), G = mk(gold, 1.003);
  // atmosphere (fresnel)
  const atm = null && new THREE.Mesh(new THREE.SphereGeometry(1.06, 96, 64), new THREE.ShaderMaterial({ transparent: true, side: THREE.BackSide, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: 'varying vec3 vN; varying vec3 vP; void main(){ vN = normalize(normalMatrix*normal); vec4 mv = modelViewMatrix*vec4(position,1.); vP = mv.xyz; gl_Position = projectionMatrix*mv; }',
    fragmentShader: 'varying vec3 vN; varying vec3 vP; void main(){ float f = pow(0.72 - dot(normalize(vN), normalize(-vP)), 3.0); gl_FragColor = vec4(0.35,0.65,1.0,1.0)*clamp(f*3.2,0.,1.); }' }));
  // stars
  const r = rng(4), pos = new Float32Array(2400 * 3); for (let i = 0; i < 2400; i++) { const u = r() * 2 - 1, a = r() * Math.PI * 2, s = Math.sqrt(1 - u * u); pos.set([s * Math.cos(a) * 200, u * 200, s * Math.sin(a) * 200], i * 3); }
  const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.BufferAttribute(pos, 3)); scene.add(new THREE.Points(sg, new THREE.PointsMaterial({ color: '#ffffff', size: 0.6, sizeAttenuation: true, transparent: true, opacity: 0.8 })));
  const sun = new THREE.DirectionalLight('#ffffff', 2.6); sun.position.set(-3, 1.5, 4); scene.add(sun); scene.add(new THREE.AmbientLight('#8090b0', 0.55));
  const face = (lon, lat) => { spin.rotation.y = Math.PI / 2 - (lon + 180) * D2R; tilt.rotation.x = lat * D2R; };
  return { scene, cam, L, G, face, earth, render: () => { R.setClearColor('#02030a', 1); R.render(scene, cam); }, dispose() { [tex, lines, gold].forEach(x => x.dispose()); } };
}
// keys: [{t, lon, lat, d}] camera distance d from center; easing between
function gKey(t, keys) { if (t <= keys[0].t) return keys[0]; for (let i = 1; i < keys.length; i++) if (t <= keys[i].t) { const a = keys[i - 1], b = keys[i], k = ease.inOut((t - a.t) / (b.t - a.t)); return { lon: lerp(a.lon, b.lon, k), lat: lerp(a.lat, b.lat, k), d: lerp(a.d, b.d, k), x: lerp(a.x || 0, b.x || 0, k) }; } return keys[keys.length - 1]; }

// ---------- scenes ----------
const SC = {
  // 3D globe: params.keys camera path; lines/gold opacity timelines
  globe: { kind: '3d', init: (T) => globe(T),
    draw(S0, t, p) { const k = gKey(t, p.keys); S0.face(k.lon, k.lat); S0.cam.position.set(k.x || 0, 0, k.d); S0.cam.lookAt(k.x || 0, 0, 0);
      S0.L.material.opacity = p.lines ? clamp((t - p.lines[0]) / 0.3) * (p.lines[1] != null ? 1 - clamp((t - p.lines[1]) / 0.4) : 1) * 0.85 : 0;
      S0.G.material.opacity = p.gold != null ? clamp((t - p.gold) / 0.6) * (0.8 + 0.2 * Math.sin(t * 4)) : 0; S0.d = k.d; },
    overlay(g, t, p, S0) { halo(g, S0.d || 4); vignette(g, 0.5); if (p.tag) tag(g, p.tag[0], p.tag[1] ?? 960, p.tag[2] ?? 150, p.tag[3] ?? 64, t, p.tag[4] ?? 0.2); if (p.big) bigWord(g, t, p.big); if (p.fl) flash(g, t, 0, 0.25); } },
  // flat satellite map: split (pieces apart) / merge
  satMap: { draw(g, t, p) { space(g, t); const k = sm(t / p.dur), s = lerp(p.s0 ?? 0.78, p.s1 ?? 0.86, k);
      let split = p.split ? (p.split === 'out' ? ease.out(prog(t, 0.05, 0.9)) : 1 - ease.inOut(prog(t, p.mergeAt ?? 0.3, (p.mergeAt ?? 0.3) + 1.2))) : 0;
      g.save(); g.translate(960, 545); if (p.shake) shake(g, t, p.shake, 18); g.scale(s, s);
      satMap(g, t, { split, borders: p.borders ?? (split > 0.02 ? 0.9 : 0.4), gold: p.gold != null ? clamp((t - p.gold) / 0.5) : 0, tintCol: p.red ? '#ff1a1a' : null, tintA: p.red ? 0.35 * clamp(t / 0.4) : 0, oceanA: p.ocean ?? 0.25 });
      g.restore(); if (p.crack) for (let i = 0; i < 3; i++) flash(g, t, p.crack + i * 0.25, 0.1, '#fff');
      if (p.tag) tag(g, p.tag[0], p.tag[1] ?? 960, p.tag[2] ?? 140, p.tag[3] ?? 64, t, p.tag[4] ?? 0.2, { bg: p.tag[5] }); vignette(g, 0.45); if (p.fl) flash(g, t); } },
  // real photo with Ken Burns + optional grade, tags, stamps
  photo: { draw(g, t, p) { g.save(); if (p.shake != null) shake(g, t, p.shake, 16); cover(g, IMG[p.img], t, p.dur, { z: p.z || [1.04, 1.16], fx: p.fx, fy: p.fy, filter: p.filter });
      g.restore(); if (p.red) tint(g, '#ff1010', 0.28 * clamp(t / 0.3), 'multiply'); if (p.warm) lightLeak(g, t); if (p.dark) tint(g, '#000', p.dark);
      vignette(g, p.vig ?? 0.55); if (p.stamps) p.stamps.forEach(([s, x, y, at, rot]) => stamp(g, s, x, y, t, at, rot));
      if (p.tag) tag(g, p.tag[0], p.tag[1] ?? 960, p.tag[2] ?? 140, p.tag[3] ?? 64, t, p.tag[4] ?? 0.15, { bg: p.tag[5], col: p.tag[6] });
      if (p.big) bigWord(g, t, p.big); if (p.real) realStamp(g, t, p.real); if (p.credit) TX(g, p.credit, 1890, 1058, 18, 'rgba(255,255,255,.75)', { font: 'Bebas', align: 'right', stroke: 0, shadow: 6 }); if (p.fl) flash(g, t, 0, 0.2); if (p.gl != null) glitch(g, t, p.gl); } },
  // full-screen typography slam
  slam: { draw(g, t, p) { g.fillStyle = p.bg || '#000'; g.fillRect(0, 0, W, H); if (p.under) { g.save(); g.globalAlpha = 0.35; cover(g, IMG[p.under], t + 2, 4, { z: [1.2, 1.25], filter: 'grayscale(1) contrast(1.3)' }); g.restore(); }
      bigWord(g, t, { s: p.s, at: 0, size: p.size || 330, col: p.col || '#fff', y: p.y }); if (p.sub) TX(g, p.sub, 960, 760, 54, YEL, { font: 'Bebas', ls: 4, alpha: inn(t, 0.25) }); flash(g, t, 0, 0.12); } },
  // the folder on the desk (no cartoon): wood, folder, title typing
  folder: { draw(g, t, p) { desk(g, t); const k = sm(t / p.dur); g.save(); g.translate(960, 560); const z = lerp(p.z0 ?? 0.9, p.z1 ?? 1.15, k); g.scale(z, z); g.rotate(-0.03);
      g.shadowColor = 'rgba(0,0,0,.6)'; g.shadowBlur = 50; g.shadowOffsetY = 20; box(g, -520, -350, 1040, 700, '#c9a86a', 8); g.shadowColor = 'transparent'; box(g, -470, -395, 330, 70, '#c09a58', 8);
      g.fillStyle = 'rgba(80,50,20,.08)'; for (let i = 0; i < 40; i++) g.fillRect(-520, -350 + i * 17.5, 1040, 2);
      const title = 'ESTADOS UNIDOS DE SUDAMÉRICA', n = p.type != null ? Math.floor(clamp((t - p.type) / 0.9) * title.length) : (p.full ? title.length : 0);
      TX(g, 'CONFIDENCIAL', -300, -250, 40, RED, { font: 'Elite', stroke: 0, shadow: 0 }); TX(g, 'DESPACHO PRESIDENCIAL · 06:00', 240, -250, 30, '#3a2a18', { font: 'Elite', stroke: 0, shadow: 0 });
      TX(g, title.slice(0, n), 0, -20, 64, '#1a1208', { font: 'Elite', stroke: 0, shadow: 0 }); if (n && n < title.length && (t * 6 % 1) < 0.6) g.fillRect(tw(g, title.slice(0, n), 64, 'Elite') / 2 + 6, -55, 6, 70);
      if (p.stampAt != null) { const s = pop(t, p.stampAt, 0.22); if (s > 0) { g.save(); g.translate(240, 190); g.rotate(-0.18); g.scale(2 - s, 2 - s); g.globalAlpha = clamp(s); g.strokeStyle = RED; g.lineWidth = 10; g.strokeRect(-250, -60, 500, 120); TX(g, 'APROBADO', 0, 4, 92, RED, { font: 'Anton', stroke: 0, shadow: 0 }); g.restore(); } }
      g.restore(); g.save(); g.globalCompositeOperation = 'multiply'; const lamp = g.createRadialGradient(700, 300, 50, 700, 300, 1300); lamp.addColorStop(0, 'rgba(255,240,210,1)'); lamp.addColorStop(1, 'rgba(60,40,30,1)'); g.fillStyle = lamp; g.fillRect(0, 0, W, H); g.restore(); lightLeak(g, t, 'rgba(255,170,90,', 0.2); vignette(g, 0.6); if (p.fl) flash(g, t, 0, 0.2); } },
  // twelve flags slamming in, then collapsing into the union flag
  flags: { draw(g, t, p) { g.fillStyle = '#05060a'; g.fillRect(0, 0, W, H); const fw = 400, fh = 267, gx = 60, gy = 40;
      const merge = p.merge != null ? ease.inOut(prog(t, p.merge, p.merge + 0.45)) : 0;
      ORDER.forEach((n, i) => { const at = i * (p.step ?? 0.055), k = pop(t, at, 0.18); if (k <= 0) return; const c = i % 4, r = Math.floor(i / 4); let x = 960 + (c - 1.5) * (fw + gx), y = 540 + (r - 1) * (fh + gy) - 30;
        x = lerp(x, 960, merge); y = lerp(y, 520, merge); g.save(); g.translate(x, y); g.scale(k * (1 - merge * 0.6), k * (1 - merge * 0.6)); g.globalAlpha = 1 - merge; g.shadowColor = 'rgba(0,0,0,.6)'; g.shadowBlur = 20; g.drawImage(flagCanvas(n), -fw / 2, -fh / 2, fw, fh); g.restore(); });
      if (false) { const n = Math.min(12, Math.floor(t / (p.step ?? 0.055)) + 1); TX(g, String(n), 960, 540, 260, YEL, { alpha: 1 - merge, stroke: 18 }); }
      if (merge > 0.6) { const k = pop(t, p.merge + 0.3, 0.35); g.save(); g.translate(960, 500); g.scale(k, k); wavingFlag(g, 'union', 0, 0, 900, t, 1); g.restore(); lightLeak(g, t, 'rgba(255,210,90,', 0.5); }
      vignette(g, 0.5); } },
  // passport
  passport: { draw(g, t, p) { g.fillStyle = '#0a0b10'; g.fillRect(0, 0, W, H); const k = ease.outBack(prog(t, 0, 0.45)), rot = lerp(-0.9, -0.08, ease.out(prog(t, 0, 0.7))) + Math.sin(t * 1.4) * 0.02;
      g.save(); g.translate(960, 520); g.scale(k, k); g.transform(Math.cos(rot) * 1, 0, 0, 1, 0, 0); g.rotate(0.06); g.shadowColor = 'rgba(0,0,0,.7)'; g.shadowBlur = 60; g.shadowOffsetY = 30; box(g, -270, -380, 540, 760, '#5a1424', 18); g.shadowColor = 'transparent';
      const gr = g.createLinearGradient(-270, -380, 270, 380); gr.addColorStop(0, 'rgba(255,255,255,.12)'); gr.addColorStop(0.5, 'rgba(255,255,255,0)'); gr.addColorStop(1, 'rgba(0,0,0,.25)'); box(g, -270, -380, 540, 760, gr, 18);
      TX(g, 'ESTADOS UNIDOS', 0, -250, 54, '#e8c66a', { stroke: 0, shadow: 0 }); TX(g, 'DE SUDAMÉRICA', 0, -185, 54, '#e8c66a', { stroke: 0, shadow: 0 });
      g.beginPath(); g.arc(0, 20, 95, 0, 7); g.strokeStyle = '#e8c66a'; g.lineWidth = 7; g.stroke(); for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; star(g, Math.cos(a) * 128, 20 + Math.sin(a) * 128, 13, '#e8c66a'); } star(g, 0, 20, 55, '#e8c66a');
      TX(g, 'PASAPORTE', 0, 250, 66, '#e8c66a', { font: 'Bebas', stroke: 0, shadow: 0, ls: 10 }); TX(g, 'PASSAPORTE · PASSPORT', 0, 310, 28, '#c8a65a', { font: 'Bebas', stroke: 0, shadow: 0, ls: 4 });
      const sh = (t * 0.6) % 2 - 0.5; const s2 = g.createLinearGradient(-270 + sh * 1000, 0, -70 + sh * 1000, 0); s2.addColorStop(0, 'rgba(255,240,200,0)'); s2.addColorStop(0.5, 'rgba(255,240,200,.28)'); s2.addColorStop(1, 'rgba(255,240,200,0)'); box(g, -270, -380, 540, 760, s2, 18); g.restore(); lightLeak(g, t, 'rgba(255,190,90,', 0.75); vignette(g, 0.5); flash(g, t, 0, 0.12); } },
  // "PRESIDENTE: TÚ" over a real palace photo
  you: { draw(g, t, p) { cover(g, IMG[p.img || 'casarosada'], t, p.dur, { z: [1.1, 1.32], fy: [0.5, 0.42], filter: 'contrast(1.1) saturate(1.1)' }); tint(g, '#000', 0.35); vignette(g, 0.6);
      const k = pop(t, p.at ?? 0.9, 0.3); if (k > 0) { g.save(); g.translate(960, 470); g.scale(k, k); box(g, -560, -170, 1120, 340, 'rgba(10,10,14,.82)', 12); TX(g, 'PRESIDENTE', 0, -105, 62, '#fff', { font: 'Bebas', ls: 12, stroke: 0 }); TX(g, 'TÚ', 0, 45, 170, YEL, { stroke: 0 }); g.restore(); }
      if (p.credit) TX(g, p.credit, 1890, 1058, 18, 'rgba(255,255,255,.75)', { font: 'Bebas', align: 'right', stroke: 0, shadow: 6 }); flash(g, t, p.at ?? 0.9, 0.15); } },
  // capital: night lights + pins jumping between cities
  capitals: { draw(g, t, p) { space(g, t); g.save(); g.translate(960, 545); g.scale(0.86, 0.86); satMap(g, t, { borders: 0.35, oceanA: 0.2, tintCol: '#000814', tintA: 0.55 }); const C = [['BOGOTÁ', -74.1, 4.7], ['LIMA', -77, -12], ['BRASILIA', -47.9, -15.8], ['BUENOS AIRES', -58.4, -34.6], ['SANTIAGO', -70.7, -33.4], ['QUITO', -78.5, -0.2]];
      const ll = (lon, lat) => [((lon - GEO.lon0) * Math.cos(lat * D2R) - GEO.cx) * GEO.S, -(lat - GEO.cy) * GEO.S];
      C.forEach(([n, lon, lat], i) => { const at = 0.15 + i * 0.32, [x, y] = ll(lon, lat), k = pop(t, at, 0.25); if (k <= 0) return; const hot = t > at && t < at + 0.45; g.save(); g.translate(x, y); g.scale(k, k);
        const r = g.createRadialGradient(0, 0, 0, 0, 0, 60); r.addColorStop(0, 'rgba(255,210,31,.9)'); r.addColorStop(1, 'rgba(255,210,31,0)'); g.fillStyle = r; g.beginPath(); g.arc(0, 0, 60, 0, 7); g.fill(); g.beginPath(); g.arc(0, 0, 11, 0, 7); g.fillStyle = hot ? YEL : '#fff'; g.fill(); TX(g, n, 0, -42, hot ? 46 : 34, hot ? YEL : '#fff', { stroke: 7 }); g.restore(); });
      g.restore(); tag(g, '¿DÓNDE VA LA CAPITAL?', 960, 110, 60, t, 0.05); vignette(g, 0.5); } },
  // language split
  lang: { draw(g, t, p) { const k = ease.inOut(prog(t, 0, 0.35)); g.save(); g.beginPath(); g.rect(0, 0, 960 * k + 0.1, H); g.clip(); cover(g, IMG.machupicchu, t, p.dur, { z: [1.15, 1.25], filter: 'saturate(1.15)' }); tint(g, '#000', 0.35); TX(g, '¡HOLA!', 480, 470, 170, '#fff'); TX(g, 'ESPAÑOL', 480, 620, 56, YEL, { font: 'Bebas', ls: 8 }); g.restore();
      g.save(); g.beginPath(); g.rect(W - 960 * k, 0, 960, H); g.clip(); cover(g, IMG.rio, t, p.dur, { z: [1.25, 1.15], filter: 'saturate(1.15)' }); tint(g, '#000', 0.35); TX(g, 'OLÁ!', 1440, 470, 170, '#fff'); TX(g, 'PORTUGUÉS', 1440, 620, 56, YEL, { font: 'Bebas', ls: 8 }); g.restore();
      g.fillStyle = YEL; g.fillRect(956, 0, 8, H * k); vignette(g, 0.4); } },
  // money: currency symbols raining + "¿UNA MONEDA?"
  money: { draw(g, t, p) { cover(g, IMG.saopaulo, t, p.dur, { z: [1.3, 1.5], filter: 'brightness(.6)' }); const syms = ['$', 'R$', 'S/', 'Bs', '₲', 'G$', '$U', 'Bs.S']; const r = rng(11);
      for (let i = 0; i < 26; i++) { const x = r() * W, sp = 500 + r() * 600, y = ((r() * H + t * sp) % (H + 300)) - 150, s = 60 + r() * 90; g.save(); g.translate(x, y); g.rotate(Math.sin(t * 3 + i) * 0.6); g.beginPath(); g.arc(0, 0, s * 0.62, 0, 7); g.fillStyle = '#d9a72a'; g.fill(); g.strokeStyle = '#8a6410'; g.lineWidth = 5; g.stroke(); TX(g, syms[i % syms.length], 0, 3, s * 0.55, '#5a3e08', { stroke: 0, shadow: 0 }); g.restore(); }
      tag(g, '¿QUÉ PASA CON TU DINERO?', 960, 130, 62, t, 0.05); vignette(g, 0.55); } },
  // Bolívar: portrait push + redacted quote
  bolivar: { draw(g, t, p) { g.fillStyle = '#0a0806'; g.fillRect(0, 0, W, H); const img = IMG.bolivar; const k = sm(t / p.dur), z = lerp(p.z0 ?? 1, p.z1 ?? 1.25, k);
      const s = H / img.height * z * (p.zoom || 1); g.save(); g.filter = 'sepia(.45) contrast(1.15) brightness(.9)'; g.drawImage(img, (p.x ?? 560) - img.width * s * (p.fx ?? 0.5), 540 - img.height * s * (p.fy ?? 0.45), img.width * s, img.height * s); g.restore();
      const gr = g.createLinearGradient(900, 0, 1400, 0); gr.addColorStop(0, 'rgba(10,8,6,0)'); gr.addColorStop(1, 'rgba(10,8,6,1)'); g.fillStyle = gr; g.fillRect(900, 0, 1020, H);
      if (p.name) { TX(g, 'SIMÓN BOLÍVAR', 1420, 430, 96, '#fff', { stroke: 0, alpha: inn(t, 0.2) }); TX(g, '1783 – 1830', 1420, 520, 50, YEL, { font: 'Bebas', ls: 8, stroke: 0, alpha: inn(t, 0.4) }); }
      if (p.quote) { const a = inn(t, 0.15); TX(g, '«', 1080, 360, 160, YEL, { stroke: 0, alpha: a }); for (let i = 0; i < 3; i++) { const w = [520, 430, 300][i], kk = ease.out(prog(t, 0.3 + i * 0.25, 0.6 + i * 0.25)); g.fillStyle = '#111'; g.fillRect(1120, 430 + i * 90, w * kk, 62); } TX(g, 'LA FRASE MÁS TRISTE', 1420, 760, 60, '#fff', { font: 'Bebas', ls: 6, stroke: 0, alpha: inn(t, 1.0) }); TX(g, 'AL FINAL DEL VÍDEO', 1420, 830, 44, YEL, { font: 'Bebas', ls: 6, stroke: 0, alpha: inn(t, 1.3) }); }
      TX(g, 'José Gil de Castro · Dominio público', 1890, 1058, 18, 'rgba(255,255,255,.6)', { font: 'Bebas', align: 'right', stroke: 0, shadow: 0 }); vignette(g, 0.6); if (p.fl) flash(g, t, 0, 0.2); } },
  // size comparison on satellite imagery, sequential
  compare: { draw(g, t, p) { space(g, t, 7); const sc = 0.62; g.save(); g.translate(470, 540); g.scale(sc, sc); satMap(g, t, { oceanA: 0, borders: 0.25, gold: 0.9 }); g.restore(); TX(g, 'SUDAMÉRICA UNIDA', 470, 120, 60, YEL); TX(g, '17,8 M km²', 470, 195, 64, '#fff');
      const show = (key, x, y, name, km, at, scl = sc) => { const k = pop(t, at, 0.4); if (k <= 0) return; g.save(); g.translate(x, y); g.scale(scl * k, scl * k); satShape(g, key, 1); g.restore(); TX(g, name, x, 120, 60, '#fff', { alpha: clamp(k) }); TX(g, km, x, 195, 64, '#fff', { alpha: clamp(k) }); };
      if (p.who === 'rusia') show('rusia', 1360, 540, 'RUSIA', '17,1 M km²', 0.05);
      if (p.who === 'canada') show('canada', 1360, 540, 'CANADÁ', '10 M km²', 0.05);
      if (p.who === 'chus') { show('china', 1090, 540, 'CHINA', '9,6 M km²', 0.05); show('eeuu', 1640, 540, 'EE. UU.', '9,8 M km²', 0.3); }
      TX(g, 'MISMA ESCALA · IMAGEN SATELITAL NASA', 960, 1045, 26, 'rgba(255,255,255,.7)', { font: 'Bebas', ls: 4, stroke: 0 }); if (p.crown) { const k = pop(t, p.crown, 0.35); if (k > 0) tag(g, 'Nº 1 DEL MUNDO', 470, 790, 54, t, p.crown); } flash(g, t, 0, 0.12); vignette(g, 0.4); } },
  // area counter over satellite map
  counter: { draw(g, t, p) { space(g, t, 3); const k = sm(t / p.dur); g.save(); g.translate(1180, 545); g.scale(lerp(0.82, 0.9, k), lerp(0.82, 0.9, k)); satMap(g, t, { oceanA: 0.15, borders: 0.2, gold: 0.8 }); g.restore();
      const v = 17800000 * ease.out(prog(t, 0.1, p.dur - 0.5)); TX(g, fmt(v), 520, 470, 150, '#fff', { align: 'center' }); TX(g, 'KM²', 520, 590, 80, YEL, { font: 'Bebas', ls: 10 }); TX(g, 'CASI 18 MILLONES', 520, 690, 56, '#fff', { font: 'Bebas', ls: 6, alpha: inn(t, p.dur - 0.6) }); tag(g, '≈ 1 DE CADA 8 KM² DE TIERRA DEL PLANETA', 520, 790, 40, t, 1.4); chapter(g, t, 'CAPÍTULO 1 · LO QUE TIENES'); source(g, 'CIA WORLD FACTBOOK'); vignette(g, 0.4); } },
  // fly line Colombia -> Tierra del Fuego over satellite map
  route: { draw(g, t, p) { space(g, t); const k = sm(t / p.dur); g.save(); g.translate(960, 545 + lerp(250, -250, k)); const s = 1.35; g.scale(s, s); satMap(g, t, { oceanA: 0.3, borders: 0.3 });
      const a = [-74, 11], b = [-68.5, -54.8]; const ll = (lon, lat) => [((lon - GEO.lon0) * Math.cos(lat * D2R) - GEO.cx) * GEO.S, -(lat - GEO.cy) * GEO.S];
      const N = 80, pr = ease.inOut(prog(t, 0.2, p.dur - 0.2)); g.beginPath(); for (let i = 0; i <= N * pr; i++) { const u = i / N, lon = lerp(a[0], b[0], u) + Math.sin(u * Math.PI) * 6, lat = lerp(a[1], b[1], u); const [x, y] = ll(lon, lat); i ? g.lineTo(x, y) : g.moveTo(x, y); } g.strokeStyle = YEL; g.lineWidth = 5 / s; g.setLineDash([16, 10]); g.shadowColor = YEL; g.shadowBlur = 16; g.stroke(); g.setLineDash([]);
      const [ax, ay] = ll(...a); TX(g, 'COLOMBIA', ax + 10, ay - 40, 34, '#fff', { stroke: 6 }); if (pr > 0.95) { const [bx, by] = ll(...b); TX(g, 'TIERRA DEL FUEGO', bx + 30, by + 40, 30, '#fff', { stroke: 6 }); } g.restore(); tag(g, '≈ 7.600 KM DE NORTE A SUR', 1450, 540, 52, t, 1.2); chapter(g, t, 'CAPÍTULO 1 · LO QUE TIENES'); vignette(g, 0.5); } },
};
function halo(g, d) { const r = 0.97 * (H / 2) / Math.tan(15 * D2R) / Math.sqrt(d * d - 1), R = r * 1.22; const gr = g.createRadialGradient(960, 540, 0, 960, 540, R); gr.addColorStop(0, 'rgba(110,170,255,0)'); gr.addColorStop(0.97 * r / R, 'rgba(110,170,255,0)'); gr.addColorStop(r / R, 'rgba(120,180,255,.6)'); gr.addColorStop(1.05 * r / R, 'rgba(80,140,255,.22)'); gr.addColorStop(1, 'rgba(60,120,255,0)'); g.save(); g.globalCompositeOperation = 'screen'; g.fillStyle = gr; g.fillRect(0, 0, W, H); g.restore(); }

// ================= v3: explanatory data scenes =================
function source(g, s) { TX(g, 'FUENTE: ' + s, 40, 1052, 22, 'rgba(255,255,255,.7)', { font: 'Bebas', align: 'left', stroke: 0, shadow: 6, ls: 2 }); }
function chapter(g, t, s) { const k = inn(t, 0, 0.3); g.save(); g.globalAlpha = k; box(g, 40, 34, tw(g, s, 30, 'Bebas') + 40, 46, 'rgba(0,0,0,.55)', 6); g.fillStyle = YEL; g.fillRect(40, 34, 6, 46); TX(g, s, 62, 58, 30, '#fff', { font: 'Bebas', align: 'left', stroke: 0, shadow: 0, ls: 3 }); g.restore(); }
function person(g, x, y, s, col) { g.fillStyle = col; g.beginPath(); g.arc(x, y - 26 * s, 11 * s, 0, 7); g.fill(); g.beginPath(); g.roundRect(x - 13 * s, y - 12 * s, 26 * s, 34 * s, [12 * s, 12 * s, 3 * s, 3 * s]); g.fill(); }
function hbar(g, x, y, w, h, col, label, val, o = {}) { box(g, x, y - h / 2, Math.max(w, 4), h, col, 6); TX(g, label, x - 18, y, o.ls || 40, o.lc || '#fff', { font: 'Bebas', align: 'right', stroke: 0, ls: 2 }); TX(g, val, x + w + 16, y, o.vs || 44, o.vc || '#fff', { align: 'left', stroke: 0 }); }
const AREA = [['SUDAMÉRICA UNIDA', 17.8, YEL], ['RUSIA', 17.1, '#e8504a'], ['CANADÁ', 10.0, '#e8504a'], ['EE. UU.', 9.8, '#e8504a'], ['CHINA', 9.6, '#e8504a']];
Object.assign(SC, {
  // overlay the rival country ON TOP of South America at the same scale + live ranking
  overlay: { draw(g, t, p) { space(g, t, 7); chapter(g, t, 'CAPÍTULO 1 · LO QUE TIENES');
      const sc = 0.74; g.save(); g.translate(600, 560); g.scale(sc, sc); satMap(g, t, { oceanA: 0, borders: 0.2, gold: 0.7 });
      const who = p.who === 'chus' ? ['china', 'eeuu'] : [p.who];
      who.forEach((k, i) => { const a = ease.out(prog(t, 0.1 + i * 0.35, 0.6 + i * 0.35)); if (a <= 0) return; const off = p.who === 'chus' ? [[-60, -150], [60, 260]][i] : [0, 0];
        g.save(); g.translate(lerp(900, off[0], a), off[1]); g.globalAlpha = 0.8; satShape(g, k, 1); pathOf(g, CMP[k]); g.fillStyle = 'rgba(232,80,74,.35)'; g.fill(); g.lineWidth = 5; g.strokeStyle = '#ff6a5a'; g.stroke(); g.restore(); });
      g.restore();
      const order = { rusia: 2, canada: 3, chus: 5 }[p.who]; const x0 = 1260, bw = 520;
      TX(g, 'SUPERFICIE (MILLONES DE KM²)', x0 + 180, 250, 40, '#fff', { font: 'Bebas', ls: 3, stroke: 0 });
      AREA.slice(0, order).forEach(([n, v, c], i) => { const k = ease.out(prog(t, i < order - (p.who === 'chus' ? 2 : 1) ? 0 : 0.15, 0.7)); hbar(g, x0, 330 + i * 95, bw * v / 17.8 * k, 56, c, n, (v * k).toFixed(1).replace('.', ','), { ls: 36 }); });
      if (p.note) tag(g, p.note, 1460, 840, 50, t, p.noteAt ?? 0.8);
      source(g, 'ONU / CIA WORLD FACTBOOK · MAPA: NASA'); vignette(g, 0.35); flash(g, t, 0, 0.1); } },
  // which language: Brazil portuguese, rest spanish
  langMap: { draw(g, t, p) { space(g, t, 2); const k = sm(t / p.dur); g.save(); g.translate(760, 560); const s = lerp(0.8, 0.86, k); g.scale(s, s);
      for (const c of COUNTRIES) { g.save(); pathOf(g, SA[c]); g.clip(); satImg(g, 'sa'); const br = c === 'brasil', en = c === 'guyana' || c === 'surinam' || c === 'guayana'; const a = inn(t, br ? 0.9 : 0.2, 0.4) * 0.55; g.globalAlpha = a; g.fillStyle = br ? '#20b36a' : en ? '#8a8a9a' : '#f0b81a'; g.fillRect(-800, -800, 1600, 1600); g.restore(); pathOf(g, SA[c]); g.strokeStyle = 'rgba(255,255,255,.5)'; g.lineWidth = 2; g.stroke(); }
      g.restore(); const L = [['ESPAÑOL', '#f0b81a', '9 PAÍSES · ~230 M', 0.2], ['PORTUGUÉS', '#20b36a', 'BRASIL · ~215 M', 0.9]];
      L.forEach(([n, c, sub, at], i) => { const a = inn(t, at, 0.3); g.save(); g.globalAlpha = a; box(g, 1290, 330 + i * 190, 40, 40, c, 6); TX(g, n, 1350, 350 + i * 190, 80, '#fff', { align: 'left', stroke: 0 }); TX(g, sub, 1352, 420 + i * 190, 40, '#c8d0e0', { font: 'Bebas', align: 'left', ls: 3, stroke: 0 }); g.restore(); });
      TX(g, '(+ INGLÉS EN GUYANA Y NEERLANDÉS EN SURINAM)', 1350, 720, 30, '#9aa3b5', { font: 'Bebas', align: 'left', ls: 2, stroke: 0, alpha: inn(t, 1.6) }); chapter(g, t, 'CAPÍTULO 1 · LO QUE TIENES'); vignette(g, 0.4); } },
  // population: 1 icon = 10 million people
  people: { draw(g, t, p) { g.fillStyle = '#07080d'; g.fillRect(0, 0, W, H); chapter(g, t, 'CAPÍTULO 1 · LO QUE TIENES');
      const rows = p.solo ? [['SUDAMÉRICA', 44, YEL, 0.3, '440 M']] : [['SUDAMÉRICA', 44, YEL, -9, '440 M'], ['EE. UU.', 34, '#e8eef8', p.us ?? 0.2, '340 M'], ['UNIÓN EUROPEA', 45, '#4a8ef0', p.eu ?? 2.7, '450 M']];
      const s = p.solo ? 1.5 : 1.0, dx = p.solo ? 70 : 26.5, y0 = p.solo ? 470 : 300, dy = 220;
      rows.forEach(([n, cnt, col, at, lab], r) => { const y = y0 + r * dy, x0 = p.solo ? 130 : 400; const shown = Math.floor(clamp((t - at) / 1.1) * cnt + (t > at ? 1 : 0));
        if (t < at) return; TX(g, n, p.solo ? 960 : 380, y - (p.solo ? 150 : 0) - 0, p.solo ? 70 : 44, col === YEL ? YEL : '#fff', { font: 'Bebas', align: p.solo ? 'center' : 'right', ls: 3, stroke: 0 });
        const perRow = p.solo ? 24 : 45; for (let i = 0; i < Math.min(shown, cnt); i++) { const cx = x0 + (i % perRow) * dx, cy = y + Math.floor(i / perRow) * 90 * s * 0.9 + 20; const k = ease.outBack(clamp((t - at - i / cnt * 1.1) / 0.2)); g.save(); g.translate(cx, cy); g.scale(k, k); person(g, 0, 0, s, col); g.restore(); }
        const lx = p.solo ? 960 : x0 + Math.min(shown, perRow) * dx + 30; TX(g, lab, lx, p.solo ? y + 260 : y, p.solo ? 110 : 64, col, { align: p.solo ? 'center' : 'left', alpha: inn(t, at + 0.9) }); });
      box(g, 1480, 100, 400, 54, 'rgba(255,255,255,.08)', 27); person(g, 1520, 140, 0.8, '#fff'); TX(g, '= 10 MILLONES DE PERSONAS', 1705, 128, 32, '#fff', { font: 'Bebas', ls: 2, stroke: 0 });
      if (p.note) tag(g, p.note, 1500, 870, 50, t, p.noteAt); source(g, 'ONU, WORLD POPULATION PROSPECTS 2024 (APROX.)'); vignette(g, 0.4); flash(g, t, 0, 0.1); } },
  // chapter card
  card: { draw(g, t, p) { cover(g, IMG[p.img], t, p.dur, { z: [1.15, 1.3], filter: 'brightness(.45) saturate(.9)' }); const k = pop(t, 0.05, 0.3); g.save(); g.translate(960, 520); g.scale(k, k); TX(g, p.kicker, 0, -110, 50, YEL, { font: 'Bebas', ls: 12, stroke: 0 }); TX(g, p.title, 0, 20, 190, '#fff'); g.restore(); g.fillStyle = YEL; g.fillRect(960 - 300 * inn(t, 0.2, 0.5), 650, 600 * inn(t, 0.2, 0.5), 8); vignette(g, 0.6); flash(g, t, 0, 0.12); } },
  // GDP tower: blocks stack country by country
  gdp: { draw(g, t, p) { g.fillStyle = '#07080d'; g.fillRect(0, 0, W, H); chapter(g, t, 'CAPÍTULO 2 · LA ECONOMÍA');
      const B = [['BRASIL', 2.17, '#20b36a', 1.45], ['ARGENTINA', 0.63, '#74acdf', 2.0], ['COLOMBIA', 0.42, '#f6c21a', 2.65], ['CHILE', 0.33, '#e8504a', 3.15], ['PERÚ', 0.29, '#d0303a', 3.65], ['RESTO (7 PAÍSES)', 0.43, '#8a93a8', 4.05]];
      const base = 960, sc = 175, x = 560, w = 360; let y = base, sum = 0;
      g.strokeStyle = 'rgba(255,255,255,.12)'; g.lineWidth = 2; for (let i = 0; i <= 4; i++) { const yy = base - i * sc; g.beginPath(); g.moveTo(300, yy); g.lineTo(1100, yy); g.stroke(); TX(g, String(i), 280, yy, 30, '#7a8296', { font: 'Bebas', align: 'right', stroke: 0 }); }
      B.forEach(([n, v, c, at]) => { const k = ease.outBounce ? ease.out(prog(t, at, at + 0.35)) : ease.out(prog(t, at, at + 0.35)); if (k <= 0) { return; } const hgt = v * sc, yy = lerp(-200, y - hgt, k); box(g, x, yy, w, hgt - 4, c, 6); if (hgt > 40) TX(g, n, x + w / 2, yy + hgt / 2, Math.min(46, hgt * 0.6), '#fff', { font: 'Bebas', ls: 2, stroke: 0 }); TX(g, v.toFixed(2).replace('.', ','), x + w + 20, yy + hgt / 2, 38, c, { align: 'left', stroke: 0, alpha: k }); y -= hgt; sum += v * k; });
      const tot = clamp((t - 5.6) / 0.6); if (tot > 0) { const ty = base - 4.27 * sc; g.setLineDash([14, 10]); g.strokeStyle = YEL; g.lineWidth = 4; g.beginPath(); g.moveTo(x - 40, ty); g.lineTo(1500, ty); g.stroke(); g.setLineDash([]); TX(g, '4,3 BILLONES $', 1480, ty - 70, 96, YEL, { align: 'right', alpha: tot }); TX(g, 'AL AÑO, TODOS JUNTOS', 1480, ty + 40, 40, '#fff', { font: 'Bebas', align: 'right', ls: 3, stroke: 0, alpha: tot }); }
      TX(g, '1 BILLÓN = 1.000.000 DE MILLONES', 1480, 900, 34, '#9aa3b5', { font: 'Bebas', align: 'right', ls: 2, stroke: 0, alpha: inn(t, 6.2) }); TX(g, 'BILLONES DE DÓLARES AL AÑO', 300, 150, 36, '#9aa3b5', { font: 'Bebas', align: 'left', ls: 3, stroke: 0 }); source(g, 'FMI, PIB NOMINAL 2024 (DÓLARES)'); vignette(g, 0.35); } },
  // world ranking with SA sliding into place
  rank: { draw(g, t, p) { g.fillStyle = '#07080d'; g.fillRect(0, 0, W, H); chapter(g, t, 'CAPÍTULO 2 · LA ECONOMÍA'); TX(g, 'LAS ECONOMÍAS MÁS GRANDES DEL MUNDO (BILLONES DE $ AL AÑO)', 960, 140, 50, '#fff', { font: 'Bebas', ls: 4, stroke: 0 });
      const R = [['1', 'EE. UU.', 29.2], ['2', 'CHINA', 18.7], ['3', 'ALEMANIA', 4.7], ['4', 'SUDAMÉRICA', 4.3, 1], ['5', 'JAPÓN', 4.0], ['6', 'INDIA', 3.9]];
      const ins = ease.inOut(prog(t, 0.5, 1.2)), bw = 1150 / 29.2;
      let slot = 0; R.forEach(([pos, n, v, sa]) => { const target = 250 + (+pos - 1) * 115; let y; if (sa) y = lerp(1100, target, ins); else { const before = +pos <= 3 ? +pos - 1 : lerp(+pos - 2, +pos - 1, ins); y = 250 + before * 115; }
        const col = sa ? YEL : '#5a6478'; const k = sa ? 1 : inn(t, 0, 0.4); hbar(g, 560, y, bw * v * (sa ? ins : k), 76, col, n, v.toString().replace('.', ','), { lc: sa ? YEL : '#fff', ls: 44, vc: sa ? YEL : '#fff' }); TX(g, sa ? String(Math.round(lerp(7, 4, ins))) : pos, 120, y, 60, sa ? YEL : '#7a8296', { stroke: 0 }); });
      if (t > 1.4) tag(g, 'TOP 6 MUNDIAL', 1450, 720, 60, t, 1.4); source(g, 'FMI 2024 · UNIÓN EUROPEA NO INCLUIDA COMO PAÍS'); vignette(g, 0.35); flash(g, t, 0, 0.1); } },
  // income per person
  perCapita: { draw(g, t, p) { g.fillStyle = '#07080d'; g.fillRect(0, 0, W, H); chapter(g, t, 'CAPÍTULO 2 · LA ECONOMÍA'); TX(g, 'RIQUEZA POR PERSONA (PIB PER CÁPITA, $ AL AÑO)', 960, 150, 50, '#fff', { font: 'Bebas', ls: 3, stroke: 0 });
      const D = [['EE. UU.', 86000, '#5a6478'], ['ALEMANIA', 55000, '#5a6478'], ['JAPÓN', 33000, '#5a6478'], ['SUDAMÉRICA', 9800, YEL]]; const base = 900, sc = 600 / 86000;
      D.forEach(([n, v, c], i) => { const x = 420 + i * 360, k = ease.out(prog(t, 0.1 + i * 0.15, 0.8 + i * 0.15)); const h = v * sc * k; box(g, x - 110, base - h, 220, h, c, 8); person(g, x, base + 70, 1.4, c === YEL ? YEL : '#c8d0e0'); TX(g, n, x, base + 135, 40, c === YEL ? YEL : '#fff', { font: 'Bebas', ls: 3, stroke: 0 }); TX(g, '$' + fmt(v * k), x, base - h - 45, 54, c === YEL ? YEL : '#fff', { stroke: 0 }); });
      if (t > 1.3) tag(g, '≈ 9 VECES MENOS QUE UN ESTADOUNIDENSE', 1240, 300, 46, t, 1.3, { bg: '#e8504a', col: '#fff' }); source(g, 'FMI 2024 (APROX.)'); vignette(g, 0.35); } },
  // the world's table: SA moves from the back row to the table
  table: { draw(g, t, p) { g.fillStyle = '#0a0b12'; g.fillRect(0, 0, W, H); chapter(g, t, 'CAPÍTULO 2 · LA ECONOMÍA'); const sp = g.createRadialGradient(960, 420, 50, 960, 420, 800); sp.addColorStop(0, 'rgba(255,230,170,.22)'); sp.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = sp; g.fillRect(0, 0, W, H);
      g.save(); g.translate(960, 460); g.scale(1, 0.42); g.beginPath(); g.arc(0, 0, 560, 0, 7); g.fillStyle = '#4a2e1e'; g.fill(); g.lineWidth = 14; g.strokeStyle = '#2a1a10'; g.stroke(); g.restore(); TX(g, 'DONDE SE DECIDE EL MUNDO', 960, 460, 40, 'rgba(255,230,180,.8)', { font: 'Bebas', ls: 6, stroke: 0 });
      const seats = [['EE. UU.', -420, 0], ['CHINA', 420, 0], ['UE', -300, 150], ['JAPÓN', 300, 150], ['INDIA', -300, -150], ['ALEMANIA', 300, -150]];
      seats.forEach(([n, dx, dy]) => { const x = 960 + dx * 1.15, y = 460 + dy * 0.95; box(g, x - 100, y - 32, 200, 64, 'rgba(20,22,30,.92)', 32); TX(g, n, x, y + 2, 40, '#fff', { font: 'Bebas', ls: 2, stroke: 0 }); });
      const k = ease.inOut(prog(t, 0.9, 2.0)); const x = lerp(960, 960, k), y = lerp(960, 460 + 190, k), s = lerp(0.8, 1.15, k);
      g.save(); g.translate(x, y); g.scale(s, s); g.shadowColor = YEL; g.shadowBlur = 30 * k; box(g, -150, -34, 300, 68, YEL, 34); g.shadowColor = 'transparent'; TX(g, 'SUDAMÉRICA', 0, 3, 44, INK, { stroke: 0, shadow: 0 }); g.restore();
      TX(g, 'FILA DE ATRÁS', 960, 1030, 30, '#7a8296', { font: 'Bebas', ls: 4, stroke: 0, alpha: 1 - k }); vignette(g, 0.45); } },
});

// ================= v4: full episode scenes =================
const ICON = {
  battery: (g, s) => { box(g, -60 * s, -100 * s, 120 * s, 200 * s, '#e8eef8', 14 * s); box(g, -25 * s, -118 * s, 50 * s, 20 * s, '#e8eef8', 4 * s); box(g, -45 * s, -10 * s, 90 * s, 95 * s, '#39d37a', 8 * s); },
  drop: (g, s) => { g.beginPath(); g.moveTo(0, -100 * s); g.bezierCurveTo(70 * s, -10 * s, 70 * s, 80 * s, 0, 80 * s); g.bezierCurveTo(-70 * s, 80 * s, -70 * s, -10 * s, 0, -100 * s); g.fillStyle = '#4aa8ff'; g.fill(); },
  barrel: (g, s) => { box(g, -55 * s, -80 * s, 110 * s, 160 * s, '#2a2a30', 16 * s); g.fillStyle = '#4a4a55'; g.fillRect(-55 * s, -40 * s, 110 * s, 10 * s); g.fillRect(-55 * s, 30 * s, 110 * s, 10 * s); },
};
// stat card over a real photo: big value + label + optional fraction pie / icon
function pie(g, x, y, r, f, col) { g.beginPath(); g.arc(x, y, r, 0, 7); g.fillStyle = 'rgba(255,255,255,.15)'; g.fill(); g.beginPath(); g.moveTo(x, y); g.arc(x, y, r, -Math.PI / 2, -Math.PI / 2 + f * Math.PI * 2); g.closePath(); g.fillStyle = col; g.fill(); }
function subscribeOverlay(g, t, at, x = 1520, y = 290) { const k = pop(t, at, 0.35); if (k <= 0) return; const lt = t - at, press = lt > 1.1; g.save(); g.translate(x, y); g.scale(k, k); box(g, -330, -70, 660, 140, 'rgba(12,12,16,.92)', 70); g.beginPath(); g.arc(-255, 0, 48, 0, 7); g.fillStyle = YEL; g.fill(); TX(g, '?', -255, 4, 60, INK, { stroke: 0, shadow: 0 });
  TX(g, 'Y SI TE TOCARÁ', -180, -18, 40, '#fff', { align: 'left', stroke: 0, shadow: 0 }); TX(g, 'decide conmigo cada semana', -180, 26, 28, '#aab', { font: 'Bebas', align: 'left', stroke: 0, shadow: 0, ls: 1 });
  box(g, 110, -36, 190, 72, press ? '#3a3a44' : '#e8322a', 36); TX(g, press ? 'SUSCRITO ✓' : 'SUSCRIBIRME', 205, 3, 30, '#fff', { font: 'Bebas', stroke: 0, shadow: 0, ls: 1 });
  const cx = lerp(420, 220, ease.inOut(prog(lt, 0.4, 1.0))), cy = lerp(160, 20, ease.inOut(prog(lt, 0.4, 1.0))); g.fillStyle = '#fff'; g.strokeStyle = '#000'; g.lineWidth = 3; g.beginPath(); g.moveTo(cx, cy); g.lineTo(cx + 26, cy + 30); g.lineTo(cx + 12, cy + 30); g.lineTo(cx + 20, cy + 48); g.lineTo(cx + 12, cy + 50); g.lineTo(cx + 4, cy + 34); g.lineTo(cx - 6, cy + 42); g.closePath(); g.fill(); g.stroke();
  if (press && lt < 1.5) { g.beginPath(); g.arc(205, 0, (lt - 1.1) * 300, 0, 7); g.strokeStyle = `rgba(255,255,255,${1 - (lt - 1.1) / 0.4})`; g.lineWidth = 4; g.stroke(); } g.restore(); }
function askOverlay(g, t, at, s, x = 400, y = 150) { const k = pop(t, at, 0.35); if (k <= 0) return; g.save(); g.translate(x, y); g.scale(k, k); box(g, -340, -60, 680, 120, 'rgba(255,255,255,.96)', 22); g.beginPath(); g.moveTo(-250, 58); g.lineTo(-210, 58); g.lineTo(-260, 100); g.closePath(); g.fillStyle = 'rgba(255,255,255,.96)'; g.fill(); TX(g, '💬', -290, 2, 52, '#000', { stroke: 0, shadow: 0 }); TX(g, s, 20, 4, 44, INK, { stroke: 0, shadow: 0 }); g.restore(); }
const ll2 = (lon, lat) => [((lon - GEO.lon0) * Math.cos(lat * D2R) - GEO.cx) * GEO.S, -(lat - GEO.cy) * GEO.S];
Object.assign(SC, {
  stat: { draw(g, t, p) { cover(g, IMG[p.img], t, p.dur, { z: p.z || [1.08, 1.22], fx: p.fx, fy: p.fy, filter: 'brightness(.55) saturate(1.1)' }); const gr = g.createLinearGradient(0, 0, 1100, 0); gr.addColorStop(0, 'rgba(5,6,10,.9)'); gr.addColorStop(1, 'rgba(5,6,10,0)'); g.fillStyle = gr; g.fillRect(0, 0, W, H);
      if (p.kicker) TX(g, p.kicker, 120, 260, 46, YEL, { font: 'Bebas', align: 'left', ls: 6, stroke: 0, alpha: inn(t, 0.1) });
      const k = pop(t, 0.2, 0.35); g.save(); g.translate(120, 420); g.scale(k, k); TX(g, p.value, 0, 0, p.vs || 170, '#fff', { align: 'left' }); g.restore();
      (p.lines || []).forEach((l, i) => TX(g, l, 124, 560 + i * 64, 52, i ? '#c8d0e0' : '#fff', { font: 'Bebas', align: 'left', ls: 3, stroke: 0, alpha: inn(t, 0.45 + i * 0.15) }));
      if (p.pie != null) { const f = p.pie * ease.out(prog(t, 0.4, 1.4)); pie(g, 1450, 480, 230, f, YEL); TX(g, Math.round(f * 100) + '%', 1450, 480, 110, '#fff', { stroke: 0 }); if (p.pieLabel) TX(g, p.pieLabel, 1450, 770, 40, '#fff', { font: 'Bebas', ls: 3, stroke: 0 }); }
      if (p.icon) { const kk = pop(t, 0.5, 0.4); g.save(); g.translate(1450, 500); g.scale(kk * 1.6, kk * 1.6); ICON[p.icon](g, 1); g.restore(); }
      if (p.chapter) chapter(g, t, p.chapter); if (p.src) source(g, p.src); if (p.credit) TX(g, p.credit, 1890, 1058, 18, 'rgba(255,255,255,.75)', { font: 'Bebas', align: 'right', stroke: 0, shadow: 6 }); vignette(g, 0.45); flash(g, t, 0, 0.1); } },
  // satellite map with highlighted countries, labels, pins, reactions
  mapHi: { draw(g, t, p) { space(g, t, 4); const k = sm(t / p.dur), s = lerp(p.s0 ?? 0.82, p.s1 ?? 0.9, k); const fx = p.fx ?? 0, fy = p.fy ?? 0; g.save(); g.translate(p.cx ?? 820, 545); g.scale(s, s); g.translate(-fx, -fy);
      const hi = p.hi || [], gone = p.gone || []; const a = inn(t, 0.1, 0.4);
      for (const c of COUNTRIES) { const isH = hi.includes(c), isG = gone.includes(c) && t > (p.goneAt ?? 0); g.save(); pathOf(g, SA[c]); g.clip(); satImg(g, 'sa'); g.globalAlpha = a * (isH ? 0.45 : isG ? 0.8 : 0.5); g.fillStyle = isH ? (p.col || YEL) : isG ? '#000' : '#05060a'; g.fillRect(-800, -800, 1600, 1600); g.restore();
        pathOf(g, SA[c]); g.strokeStyle = isH ? (p.col || YEL) : 'rgba(255,255,255,.35)'; g.lineWidth = isH ? 4 : 1.5; g.stroke(); }
      (p.pins || []).forEach(([n, lon, lat, at, react]) => { const [x, y] = ll2(lon, lat), kk = pop(t, at ?? 0.2, 0.3); if (kk <= 0) return; g.save(); g.translate(x, y); g.scale(kk / s, kk / s); g.beginPath(); g.arc(0, 0, 14, 0, 7); g.fillStyle = YEL; g.fill(); g.strokeStyle = '#000'; g.lineWidth = 4; g.stroke(); TX(g, n, 0, -46, 44, '#fff', { stroke: 8 }); if (react) { const rk = pop(t, react[1], 0.3); if (rk > 0) { g.save(); g.translate(react[2] ?? 0, 85); g.scale(rk, rk); box(g, -tw(g, react[0], 46, 'Bebas') / 2 - 20, -34, tw(g, react[0], 46, 'Bebas') + 40, 68, '#e8322a', 8); TX(g, react[0], 0, 2, 46, '#fff', { font: 'Bebas', stroke: 0, shadow: 0, ls: 1 }); g.restore(); } } g.restore(); });
      (p.labels || []).forEach(([n, c, at, dx, dy]) => { const [x, y] = CEN[c]; TX(g, n, x + (dx || 0), y + (dy || 0), 46 / s, '#fff', { alpha: inn(t, at ?? 0.3), stroke: 8 / s }); });
      if (p.tri) { const pts = p.tri.map(([lo, la]) => ll2(lo, la)); const tk = ease.out(prog(t, 0.3, 1.0)); g.save(); g.globalAlpha = tk; g.beginPath(); pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.closePath(); g.fillStyle = 'rgba(255,255,255,.25)'; g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 5 / s; g.setLineDash([12 / s, 8 / s]); g.stroke(); g.setLineDash([]); g.restore(); }
      g.restore(); if (p.tag) tag(g, p.tag[0], p.tag[1] ?? 1450, p.tag[2] ?? 160, p.tag[3] ?? 60, t, p.tag[4] ?? 0.3, { bg: p.tag[5], col: p.tag[6] }); if (p.side) p.side.forEach(([s2, y, size, col, at]) => TX(g, s2, 1480, y, size, col || '#fff', { font: 'Bebas', ls: 3, alpha: inn(t, at ?? 0.4) }));
      if (p.stamp) stamp(g, p.stamp[0], p.stamp[1] ?? 1400, p.stamp[2] ?? 540, t, p.stamp[3] ?? 0.5, -0.1); if (p.crack) { const ck = prog(t, p.crack, p.crack + 0.5); if (ck > 0) { g.save(); g.strokeStyle = '#fff'; g.lineWidth = 6; g.shadowColor = '#fff'; g.shadowBlur = 20; g.beginPath(); const r = rng(5); let x = 820, y = 100; g.moveTo(x, y); while (y < 1000 * ck) { x += (r() - 0.5) * 120; y += 60; g.lineTo(x, y); } g.stroke(); g.restore(); } }
      if (p.chapter) chapter(g, t, p.chapter); if (p.src) source(g, p.src); vignette(g, 0.4); if (p.fl) flash(g, t, 0, 0.15); } },
  // bar comparison (generic): rows [[label, value, color, valueText]]
  bars: { draw(g, t, p) { if (p.img) { cover(g, IMG[p.img], t, p.dur, { z: [1.1, 1.2], filter: 'brightness(.25) saturate(.8)' }); } else { g.fillStyle = '#07080d'; g.fillRect(0, 0, W, H); } if (p.chapter) chapter(g, t, p.chapter);
      TX(g, p.title, 960, 170, 54, '#fff', { font: 'Bebas', ls: 4, stroke: 0 }); const mx = Math.max(...p.rows.map(r => r[1])); const n = p.rows.length, gap = Math.min(130, 560 / n);
      p.rows.forEach(([lab, v, col, vt], i) => { const kk = ease.out(prog(t, 0.15 + i * 0.18, 0.9 + i * 0.18)); hbar(g, 620, 300 + i * gap, 1000 * v / mx * kk, Math.min(84, gap * 0.62), col || '#5a6478', lab, vt || String(v), { lc: col === YEL ? YEL : '#fff', vc: col === YEL ? YEL : '#fff', ls: 44 }); });
      if (p.tag) tag(g, p.tag[0], p.tag[1] ?? 1400, p.tag[2] ?? 820, p.tag[3] ?? 52, t, p.tag[4] ?? 1.2, { bg: p.tag[5], col: p.tag[6] }); if (p.src) source(g, p.src); vignette(g, 0.35); flash(g, t, 0, 0.1); } },
  // the TÚ moment: presidential credential that becomes a viewfinder pointing at the viewer
  youCard: { draw(g, t, p) { g.fillStyle = '#050508'; g.fillRect(0, 0, W, H); const sp = g.createRadialGradient(960, 480, 40, 960, 480, 900); sp.addColorStop(0, 'rgba(255,215,120,.28)'); sp.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = sp; g.fillRect(0, 0, W, H);
      const k = ease.outBack(prog(t, 0, 0.4)); g.save(); g.translate(960, 500); g.scale(k * (1 + t * 0.03), k * (1 + t * 0.03)); g.rotate(-0.025);
      g.shadowColor = 'rgba(0,0,0,.8)'; g.shadowBlur = 60; box(g, -560, -320, 1120, 640, '#f3ead6', 26); g.shadowColor = 'transparent'; box(g, -560, -320, 1120, 110, '#1f7a4d', [26, 26, 0, 0]); g.fillStyle = '#1d4f9a'; g.fillRect(-560, -215, 1120, 18);
      TX(g, 'ESTADOS UNIDOS DE SUDAMÉRICA', 0, -268, 52, '#fff', { stroke: 0, shadow: 0 }); TX(g, 'CREDENCIAL PRESIDENCIAL Nº 001', 0, -160, 34, '#7a6a50', { font: 'Bebas', ls: 6, stroke: 0, shadow: 0 });
      // photo slot: viewfinder + silhouette of "you"
      box(g, -500, -110, 340, 400, '#1a1c24', 10); g.save(); g.beginPath(); g.rect(-500, -110, 340, 400); g.clip(); const n = rng(Math.floor(t * 24)); for (let i = 0; i < 300; i++) { g.fillStyle = `rgba(255,255,255,${n() * 0.08})`; g.fillRect(-500 + n() * 340, -110 + n() * 400, 3, 3); }
      g.fillStyle = '#3a3e4c'; g.beginPath(); g.arc(-330, 40, 70, 0, 7); g.fill(); g.beginPath(); g.ellipse(-330, 260, 140, 110, 0, Math.PI, 0); g.fill(); TX(g, '?', -330, 46, 90, YEL, { stroke: 0, shadow: 0, alpha: 0.9 }); g.restore();
      g.strokeStyle = '#fff'; g.lineWidth = 6; [[-490, -100, 1, 1], [-170, -100, -1, 1], [-490, 280, 1, -1], [-170, 280, -1, -1]].forEach(([x, y, a, b]) => { g.beginPath(); g.moveTo(x, y + 40 * b); g.lineTo(x, y); g.lineTo(x + 40 * a, y); g.stroke(); });
      if ((t * 2) % 1 < 0.6) { g.beginPath(); g.arc(-470, -80, 10, 0, 7); g.fillStyle = '#e8322a'; g.fill(); TX(g, 'REC', -425, -80, 24, '#fff', { font: 'Bebas', stroke: 0, shadow: 0 }); }
      TX(g, 'NOMBRE', -100, -60, 34, '#7a6a50', { font: 'Bebas', align: 'left', ls: 4, stroke: 0, shadow: 0 }); const nm = 'TÚ'; const typed = nm.slice(0, Math.floor(clamp((t - (p.type ?? 0.25)) / 0.25) * nm.length + 0.001)); TX(g, typed, -100, 40, 170, '#1a1208', { align: 'left', stroke: 0, shadow: 0 });
      TX(g, 'CARGO', -100, 150, 34, '#7a6a50', { font: 'Bebas', align: 'left', ls: 4, stroke: 0, shadow: 0 }); TX(g, 'PRESIDENTE DE 440 MILLONES', -100, 205, 54, '#1a1208', { align: 'left', stroke: 0, shadow: 0, alpha: inn(t, 0.5) });
      if (p.seal) { const sk = pop(t, p.seal, 0.22); if (sk > 0) { g.save(); g.translate(400, 210); g.rotate(-0.2); g.scale(2 - sk, 2 - sk); g.globalAlpha = clamp(sk); g.beginPath(); g.arc(0, 0, 95, 0, 7); g.strokeStyle = RED; g.lineWidth = 9; g.stroke(); TX(g, 'OFICIAL', 0, 4, 46, RED, { stroke: 0, shadow: 0 }); g.restore(); } }
      g.restore(); if (p.line) TX(g, p.line, 960, 905, 58, YEL, { font: 'Bebas', ls: 5, alpha: inn(t, p.lineAt ?? 0.6) }); vignette(g, 0.5); flash(g, t, 0, 0.15); } },
  // vote: UNIÓN vs CADA UNO
  vote: { draw(g, t, p) { const k = ease.inOut(prog(t, 0, 0.4)); g.save(); g.beginPath(); g.rect(0, 0, 960 * k, H); g.clip(); g.fillStyle = '#0d3a26'; g.fillRect(0, 0, 960, H); wavingFlag(g, 'union', 480, 430, 520, t, 0.8); TX(g, 'UNIÓN', 480, 740, 150, YEL); g.restore();
      g.save(); g.beginPath(); g.rect(W - 960 * k, 0, 960, H); g.clip(); g.fillStyle = '#1a1420'; g.fillRect(960, 0, 960, H); ORDER.forEach((n, i) => g.drawImage(flagCanvas(n), 1110 + (i % 4) * 170, 230 + Math.floor(i / 4) * 125, 150, 100)); TX(g, 'CADA UNO', 1440, 740, 150, '#fff'); g.restore();
      const vk = pop(t, 0.5, 0.3); g.save(); g.translate(960, 520); g.scale(vk, vk); g.beginPath(); g.arc(0, 0, 90, 0, 7); g.fillStyle = '#000'; g.fill(); g.strokeStyle = YEL; g.lineWidth = 6; g.stroke(); TX(g, 'VS', 0, 4, 80, YEL, { stroke: 0 }); g.restore();
      if (p.ask) askOverlay(g, t, p.ask, 'ESCRIBE: UNIÓN o CADA UNO'); vignette(g, 0.4); } },
  // currencies cards
  currencies: { draw(g, t, p) { cover(g, IMG.paulista || IMG.saopaulo, t, p.dur, { z: [1.1, 1.2], filter: 'brightness(.3)' }); chapter(g, t, 'CAPÍTULO 4 · EL DINERO'); const C = [['REAL', 'R$', '#20b36a', 'BRASIL'], ['PESO', '$', '#74acdf', 'ARGENTINA'], ['PESO', '$', '#e8504a', 'CHILE'], ['SOL', 'S/', '#d0303a', 'PERÚ'], ['GUARANÍ', '₲', '#3a6ad0', 'PARAGUAY'], ['DÓLAR', 'US$', '#6a8a5a', 'ECUADOR']];
      C.forEach(([n, sy, col, c], i) => { const at = (p.at || [0.1, 0.7, 1.3, 1.9, 2.5, 3.5])[i], kk = pop(t, at, 0.3); if (kk <= 0) return; const x = 330 + (i % 3) * 630, y = 330 + Math.floor(i / 3) * 360; g.save(); g.translate(x, y); g.scale(kk, kk); g.rotate((i % 2 ? 1 : -1) * 0.03); g.shadowColor = 'rgba(0,0,0,.6)'; g.shadowBlur = 30; box(g, -260, -130, 520, 260, col, 16); g.shadowColor = 'transparent'; g.strokeStyle = 'rgba(255,255,255,.5)'; g.lineWidth = 4; g.strokeRect(-240, -110, 480, 220); TX(g, sy, -150, 0, 120, 'rgba(255,255,255,.95)', { stroke: 0 }); TX(g, n, 90, -30, 70, '#fff', { stroke: 0 }); TX(g, c, 90, 45, 38, 'rgba(255,255,255,.85)', { font: 'Bebas', ls: 4, stroke: 0, shadow: 0 }); g.restore(); });
      if (p.ecu != null) tag(g, 'ECUADOR USA EL DÓLAR DESDE EL 2000', 960, 940 - 40, 46, t, p.ecu, { bg: '#fff' }); vignette(g, 0.4); } },
  // inflation: price tags
  inflation: { draw(g, t, p) { g.fillStyle = '#07080d'; g.fillRect(0, 0, W, H); chapter(g, t, 'CAPÍTULO 4 · EL DINERO'); TX(g, 'LO QUE COSTABA 100…', 960, 160, 60, '#fff', { font: 'Bebas', ls: 4, stroke: 0 });
      const k = ease.inOut(prog(t, 0.4, 2.4)); [['ARGENTINA 2023', 100 + 211 * k, '#74acdf', 520, '+211 %'], ['PERÚ 2023', 100 + 3.2 * k, '#d0303a', 1400, '+3 %']].forEach(([n, v, col, x, pct], i) => { if (p.peru == null && i) return; const kk = i ? inn(t, p.peru, 0.4) : 1; g.save(); g.globalAlpha = kk; g.translate(x, 520); box(g, -260, -200, 520, 400, '#14161e', 20); g.fillStyle = col; g.fillRect(-260, -200, 520, 16); TX(g, n, 0, -130, 50, '#fff', { font: 'Bebas', ls: 4, stroke: 0 }); TX(g, '$' + Math.round(v), 0, 10, 170, i ? '#fff' : (v > 250 ? '#ff5a4a' : '#fff'), { stroke: 0 }); TX(g, pct, 0, 145, 60, i ? '#8ad0a0' : '#ff5a4a', { stroke: 0, alpha: clamp(k * 2) }); g.restore(); });
      if (p.tag) tag(g, p.tag, 960, 830, 50, t, p.tagAt ?? 1.8, { bg: '#e8322a', col: '#fff' }); source(g, 'INDEC (ARGENTINA) · INEI (PERÚ), INFLACIÓN ANUAL 2023'); vignette(g, 0.35); } },
  // coin minting (SUR / regional coin)
  coin: { draw(g, t, p) { g.fillStyle = '#07080d'; g.fillRect(0, 0, W, H); if (p.chapter) chapter(g, t, p.chapter); const sp = g.createRadialGradient(960, 480, 20, 960, 480, 700); sp.addColorStop(0, 'rgba(255,200,90,.25)'); sp.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = sp; g.fillRect(0, 0, W, H);
      const rot = Math.cos(t * 2.2), kk = pop(t, 0, 0.4); g.save(); g.translate(960, 470); g.scale(kk * Math.max(0.05, Math.abs(rot)), kk); g.beginPath(); g.arc(0, 0, 250, 0, 7); g.fillStyle = '#d9a72a'; g.fill(); g.lineWidth = 16; g.strokeStyle = '#8a6410'; g.stroke(); g.beginPath(); g.arc(0, 0, 200, 0, 7); g.lineWidth = 4; g.strokeStyle = '#b8861a'; g.stroke(); TX(g, p.sym || 'SUR', 0, 10, 140, '#5a3e08', { stroke: 0, shadow: 0 }); g.restore();
      if (p.title) TX(g, p.title, 960, 820, 80, '#fff', { alpha: inn(t, 0.3) }); if (p.sub) TX(g, p.sub, 960, 900, 44, YEL, { font: 'Bebas', ls: 4, stroke: 0, alpha: inn(t, 0.5) }); if (p.stamp) stamp(g, p.stamp, 1400, 300, t, p.stampAt ?? 0.8, 0.12); vignette(g, 0.4); } },
  // jersey with stars
  jersey: { draw(g, t, p) { g.fillStyle = '#07080d'; g.fillRect(0, 0, W, H); chapter(g, t, 'CAPÍTULO 5 · EL FÚTBOL'); g.save(); g.translate(960, 560); const s = 1.1; g.scale(s, s);
      g.beginPath(); g.moveTo(-150, -260); g.lineTo(-330, -170); g.lineTo(-260, -40); g.lineTo(-200, -80); g.lineTo(-200, 260); g.lineTo(200, 260); g.lineTo(200, -80); g.lineTo(260, -40); g.lineTo(330, -170); g.lineTo(150, -260); g.quadraticCurveTo(0, -170, -150, -260); g.closePath(); const jg = g.createLinearGradient(-200, 0, 200, 0); jg.addColorStop(0, '#1f7a4d'); jg.addColorStop(0.5, '#28a868'); jg.addColorStop(1, '#1f7a4d'); g.fillStyle = jg; g.fill(); g.fillStyle = '#1d4f9a'; g.fillRect(-200, 140, 400, 40); g.beginPath(); g.arc(0, 20, 60, 0, 7); g.fillStyle = YEL; g.fill();
      const groups = [['BRASIL', 5, p.br ?? 0.1], ['ARGENTINA', 3, p.ar ?? 9], ['URUGUAY', 2, p.uy ?? 9]]; let idx = 0; groups.forEach(([n, c, at]) => { for (let i = 0; i < c; i++, idx++) { const kk = pop(t, at + i * 0.08, 0.25); if (kk <= 0) continue; const col = idx % 5, row = Math.floor(idx / 5); star(g, -150 + col * 75, -200 + row * 60 + (col % 2) * 10, 26 * kk, YEL); } }); g.restore();
      groups.forEach(([n, c, at], i) => { if (t < at) return; TX(g, `${n} ${'★'.repeat(c)}`, 1560, 380 + i * 90, 50, '#fff', { font: 'Bebas', ls: 3, alpha: inn(t, at) }); }); const total = groups.reduce((a, [, c, at]) => a + (t > at ? c : 0), 0); if (total) TX(g, total + ' ESTRELLAS', 360, 520, 100, YEL);
      if (p.tag) tag(g, p.tag, 360, 650, 46, t, p.tagAt ?? 0.4); source(g, 'FIFA · MUNDIALES GANADOS HASTA 2022'); vignette(g, 0.4); } },
  // world cup slots: many flags -> one
  slots: { draw(g, t, p) { g.fillStyle = '#07080d'; g.fillRect(0, 0, W, H); chapter(g, t, 'CAPÍTULO 5 · EL FÚTBOL'); TX(g, p.title || 'PLAZAS EN EL MUNDIAL', 960, 160, 56, '#fff', { font: 'Bebas', ls: 4, stroke: 0 }); const F = ['brasil', 'argentina', 'uruguay', 'colombia', 'ecuador', 'paraguay'];
      const one = p.one != null ? ease.inOut(prog(t, p.one, p.one + 0.5)) : 0; F.forEach((n, i) => { const x = 360 + i * 240, y = 470; const kk = pop(t, 0.1 + i * 0.1, 0.25); if (kk <= 0) return; g.save(); g.translate(lerp(x, 960, one), y); g.scale(kk * (1 - one * 0.5), kk * (1 - one * 0.5)); g.globalAlpha = i && one ? 1 - one : 1; g.drawImage(flagCanvas(n), -100, -67, 200, 134); g.restore(); if (one > 0.3 && i) { g.save(); g.globalAlpha = one; g.strokeStyle = '#e8322a'; g.lineWidth = 10; g.beginPath(); g.moveTo(x - 90, y - 60); g.lineTo(x + 90, y + 60); g.stroke(); g.restore(); } });
      if (one > 0.6) { const k2 = pop(t, p.one + 0.4, 0.3); g.save(); g.translate(960, 470); g.scale(k2, k2); wavingFlag(g, 'union', 0, 0, 330, t, 0.6); g.restore(); TX(g, p.oneText || 'UNA SOLA', 960, 720, 110, YEL, { alpha: k2 }); } else TX(g, '6 SELECCIONES', 960, 720, 90, '#fff', { alpha: inn(t, 0.4) }); source(g, 'FIFA · PLAZAS DE CONMEBOL MUNDIAL 2026'); vignette(g, 0.4); } },
  // lineup on pitch
  lineup: { draw(g, t, p) { g.fillStyle = '#0d3a1e'; g.fillRect(0, 0, W, H); for (let i = 0; i < 10; i++) { g.fillStyle = i % 2 ? '#0f4222' : '#0d3a1e'; g.fillRect(i * 192, 0, 192, H); } g.strokeStyle = 'rgba(255,255,255,.5)'; g.lineWidth = 5; g.strokeRect(120, 80, 1680, 920); g.beginPath(); g.moveTo(960, 80); g.lineTo(960, 1000); g.stroke(); g.beginPath(); g.arc(960, 540, 130, 0, 7); g.stroke(); g.strokeRect(120, 330, 220, 420); chapter(g, t, 'CAPÍTULO 5 · EL FÚTBOL');
      const P = [['brasil', 230, 540, 'POR', 'gk'], ['argentina', 230, 540, 'POR', 'gk2'], ['uruguay', 520, 300, 'DEF'], ['brasil', 520, 460, 'DEF'], ['argentina', 520, 620, 'DEF'], ['colombia', 520, 780, 'DEF'], ['ecuador', 860, 380, 'MED'], ['uruguay', 860, 700, 'MED'], ['argentina', 1050, 540, 'MED'], ['brasil', 1400, 300, 'DEL'], ['argentina', 1450, 540, 'DEL'], ['colombia', 1400, 780, 'DEL']];
      P.forEach(([n, x, y, role, gk], i) => { const at = gk === 'gk' ? 0.1 : gk === 'gk2' ? 0.5 : (p.field ?? 1.2) + i * 0.12; if (role !== 'POR' && t < at) return; const k = pop(t, at, 0.3); let xx = x, yy = y; if (gk === 'gk') xx -= 70 * k; if (gk === 'gk2') { xx += 70 * k; if (p.bench != null && t > p.bench) { const b = ease.inOut(prog(t, p.bench, p.bench + 0.6)); xx = lerp(xx, 260, b); yy = lerp(yy, 1040, b); } } g.save(); g.translate(xx, yy); g.scale(k, k); g.beginPath(); g.arc(0, 0, 58, 0, 7); g.save(); g.clip(); g.drawImage(flagCanvas(n), -90, -60, 180, 120); g.restore(); g.lineWidth = 7; g.strokeStyle = '#fff'; g.stroke(); g.restore(); });
      if (p.bench != null && t > p.bench + 0.5) tag(g, 'AL BANQUILLO… Y UN PAÍS ENFADADO', 960, 990, 44, t, p.bench + 0.5, { bg: '#e8322a', col: '#fff' }); if (p.tag) tag(g, p.tag, 960, 140, 54, t, p.tagAt ?? 1.5); vignette(g, 0.35); } },
  // old document (Congress of Panama)
  oldDoc: { draw(g, t, p) { g.fillStyle = '#1a120a'; g.fillRect(0, 0, W, H); const k = sm(t / p.dur); g.save(); g.translate(960, 540); g.scale(lerp(1, 1.08, k), lerp(1, 1.08, k)); g.rotate(0.02); g.shadowColor = 'rgba(0,0,0,.7)'; g.shadowBlur = 50; box(g, -560, -420, 1120, 840, '#e8d8b0', 6); g.shadowColor = 'transparent'; g.globalAlpha = 0.15; g.fillStyle = '#8a6a3a'; for (let i = 0; i < 30; i++) g.fillRect(-560, -420 + i * 28, 1120, 1); g.globalAlpha = 1;
      TX(g, p.title, 0, -330, 64, '#3a2410', { font: 'Elite', stroke: 0, shadow: 0 }); TX(g, p.sub || '', 0, -260, 36, '#6a4a2a', { font: 'Elite', stroke: 0, shadow: 0 });
      (p.items || []).forEach(([s, ok, at], i) => { const a = inn(t, at, 0.2); TX(g, s, -380, -160 + i * 78, 44, '#2a1a08', { font: 'Elite', align: 'left', stroke: 0, shadow: 0, alpha: a }); if (ok != null && t > at + 0.25) TX(g, ok ? '✓' : '✗', 380, -160 + i * 78, 60, ok ? '#2a7a3a' : '#b0201a', { stroke: 0, shadow: 0 }); });
      g.restore(); if (p.stamp) stamp(g, p.stamp, 1380, 780, t, p.stampAt ?? 1, -0.15); tint(g, '#3a2410', 0.18, 'multiply'); vignette(g, 0.65); } },
  // steps timeline (my choice)
  steps: { draw(g, t, p) { g.fillStyle = '#07080d'; g.fillRect(0, 0, W, H); TX(g, p.title || 'MI PLAN', 960, 170, 64, YEL, { font: 'Bebas', ls: 6, stroke: 0 }); const S2 = p.items; const n = S2.length, x0 = 260, dx = (1400) / (n - 1);
      g.strokeStyle = 'rgba(255,255,255,.2)'; g.lineWidth = 8; g.beginPath(); g.moveTo(x0, 520); g.lineTo(x0 + dx * (n - 1), 520); g.stroke(); S2.forEach(([s, at, bad], i) => { const kk = pop(t, at, 0.3); if (kk <= 0) return; const x = x0 + i * dx; g.strokeStyle = bad ? '#e8322a' : YEL; g.beginPath(); g.moveTo(x0 + Math.max(0, i - 1) * dx, 520); g.lineTo(x, 520); g.stroke(); g.save(); g.translate(x, 520); g.scale(kk, kk); g.beginPath(); g.arc(0, 0, 46, 0, 7); g.fillStyle = bad ? '#e8322a' : YEL; g.fill(); TX(g, String(i + 1), 0, 3, 50, INK, { stroke: 0, shadow: 0 }); g.restore(); TX(g, s, x, 640, 44, bad ? '#ff7a6a' : '#fff', { font: 'Bebas', ls: 2, stroke: 0, alpha: kk }); });
      vignette(g, 0.35); } },
  // BRA vs ARG
  versus: { draw(g, t, p) { const k = ease.out(prog(t, 0, 0.35)); g.fillStyle = '#000'; g.fillRect(0, 0, W, H); g.save(); g.translate(lerp(-500, 0, k), 0); g.drawImage(flagCanvas('brasil'), 0, 0, 960, H); g.restore(); g.save(); g.translate(lerp(500, 0, k), 0); g.drawImage(flagCanvas('argentina'), 960, 0, 960, H); g.restore(); tint(g, '#000', 0.35);
      shake(g, t, 0.35, 20); const vk = pop(t, 0.35, 0.25); g.save(); g.translate(960, 470); g.scale(vk, vk); g.beginPath(); g.arc(0, 0, 130, 0, 7); g.fillStyle = '#000'; g.fill(); g.strokeStyle = YEL; g.lineWidth = 10; g.stroke(); TX(g, 'VS', 0, 6, 120, YEL, { stroke: 0 }); g.restore(); if (p.text) TX(g, p.text, 960, 760, 110, '#fff', { alpha: inn(t, p.textAt ?? 0.8) }); flash(g, t, 0.35, 0.15); vignette(g, 0.5); } },
  // outro
  outro: { draw(g, t, p) { space(g, t, 9); g.save(); g.translate(960, 470); g.scale(0.55, 0.55); satMap(g, t, { oceanA: 0, borders: 0.3, gold: 0.8 }); g.restore(); TX(g, p.q || '¿QUÉ PAÍS SE SALDRÍA PRIMERO?', 960, 150, 70, '#fff', { alpha: inn(t, 0.2) }); if (p.ask != null) askOverlay(g, t, p.ask, 'TU RESPUESTA EN COMENTARIOS', 960, 330); if (p.subAt != null) subscribeOverlay(g, t, p.subAt, 960, 640); vignette(g, 0.4); } },
});

function bigWord(g, t, b) { const k = pop(t, b.at ?? 0, 0.22); if (k <= 0) return; g.save(); g.translate(960, b.y ?? 500); const s = lerp(1.6, 1, clamp(k)); g.scale(s, s); g.globalAlpha = clamp(k * 2); TX(g, b.s, 0, 0, b.size || 260, b.col || '#fff', { stroke: (b.size || 260) * 0.06, shadow: 60 }); g.restore(); }
function stamp(g, s, x, y, t, at, rot = -0.12) { const k = pop(t, at, 0.2); if (k <= 0) return; g.save(); g.translate(x, y); g.rotate(rot); g.scale(2 - k, 2 - k); g.globalAlpha = clamp(k); const w = tw(g, s, 84) + 70; g.strokeStyle = RED; g.lineWidth = 9; g.strokeRect(-w / 2, -62, w, 124); g.fillStyle = 'rgba(232,50,42,.12)'; g.fillRect(-w / 2, -62, w, 124); TX(g, s, 0, 4, 84, RED, { stroke: 0, shadow: 0 }); g.restore(); }
function realStamp(g, t, at) { const k = pop(t, at, 0.25); if (k <= 0) return; g.save(); g.translate(1650, 150); g.rotate(0.08); g.scale(k, k); box(g, -180, -38, 360, 76, 'rgba(232,50,42,.92)', 6); TX(g, 'IMAGEN REAL', 0, 3, 44, '#fff', { font: 'Bebas', ls: 4, stroke: 0, shadow: 0 }); g.restore(); }
function desk(g, t) { const gr = g.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, '#3a2416'); gr.addColorStop(1, '#1e120a'); g.fillStyle = gr; g.fillRect(0, 0, W, H); const r = rng(21); g.strokeStyle = 'rgba(0,0,0,.25)'; g.lineWidth = 2; for (let i = 0; i < 70; i++) { const y = r() * H; g.beginPath(); g.moveTo(0, y); for (let x = 0; x <= W; x += 80) g.lineTo(x, y + Math.sin(x * 0.004 + i) * 10); g.stroke(); } }

// ---------- register: every shot gets captions on top ----------
for (const shot of E.shots) {
  const p = shot.params || {}; const def = SC[p.scene]; if (!def) continue;
  const DATA = ['overlay', 'people', 'gdp', 'rank', 'perCapita', 'table', 'counter', 'langMap', 'compare', 'bars', 'steps', 'inflation', 'jersey', 'slots', 'coin', 'oldDoc', 'vote', 'outro', 'lineup']; const cap = (g, info) => { const lt = info.globalT - shot.start; if (p.subAt != null && p.scene !== 'outro') subscribeOverlay(g, lt, p.subAt); if (p.askT) askOverlay(g, lt, p.askAt ?? 0.3, p.askT); if (shot.captions !== false && p.cap !== false) captions(g, info.globalT, DATA.includes(p.scene) ? { y: 1000, size: 60 } : { y: p.capY }); };
  if (def.kind === '3d') registerShot(shot.id, { kind: '3d', init: def.init, draw: (S0, t, info, T) => def.draw(S0, t, info, T), overlay: (g, t, info, S0) => { def.overlay?.(g, t, info, S0); cap(g, info); } });
  else registerShot(shot.id, { draw: (g, t, info) => { def.draw(g, t, info); cap(g, info); } });
}
