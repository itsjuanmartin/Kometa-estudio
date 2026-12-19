// globo.js — ESTILO NUEVO (prueba) del Short YSTT «¿Y si los nazis hubieran ganado?».
// Referencia en tendencia (series/investigacion/ref_pangea_reel.png): globo realista que gira y se acerca al lugar,
// etiquetas en mayúsculas con sombra, título serif en caja blanca sobre papel cuadriculado, subtítulo en caja gris.
// Mapa: NASA Blue Marble «Land shallow topo» (dominio público) · bordes: Natural Earth (dominio público).
// Sin símbolos nazis reales: el régimen ficticio se muestra con rojo y un emblema inventado.
import { E, registerShot, ease, clamp, lerp, text, FONTS } from '/engine/core.js';
import { EDL } from './_edl.js';
const W = 1080, H = 1920, CX = 540;
const CL = EDL.clips;
const norm = (s) => s.toLowerCase().normalize('NFD').replace(/[^a-z0-9]/g, '');
const wi = (i, word, nth = 0, end = false) => { const ws = CL[i].words.filter(w => norm(w.w) === norm(word)); const w = ws[Math.min(nth, ws.length - 1)]; return w ? (end ? w.e : w.s) : CL[i].t; };
const pop = (t, d = 0.35) => (t <= 0 ? 0 : ease.outBack(clamp(t / d)));
const GOLD = '#ffc928', RED = 'rgba(196,22,34,', SERIF = 'Playfair Display';

// ---------- recursos (se cargan antes del primer fotograma) ----------
const img = (src) => new Promise((ok, ko) => { const i = new Image(); i.onload = () => ok(i); i.onerror = ko; i.src = src; });
const [TOPO, LOGO] = await Promise.all([img('/assets/globe/topo_4k.jpg'), img('/projects/branding/ystt/logo_2026-12.png')]);
// el océano del mapa NASA es muy oscuro: se aclara a un azul vivo (como la referencia) sin tocar la tierra
const MAPC = (() => { const c = document.createElement('canvas'); c.width = TOPO.width; c.height = TOPO.height; const x = c.getContext('2d'); x.drawImage(TOPO, 0, 0);
  const d = x.getImageData(0, 0, c.width, c.height), p = d.data; for (let i = 0; i < p.length; i += 4) { const r = p[i], g = p[i + 1], b = p[i + 2]; const sea = clamp((b - Math.max(r, g) - 8) / 30) * clamp((90 - (r + g) / 2) / 40);
    if (sea > 0) { const depth = clamp(b / 120); p[i] = lerp(r, 20 + 40 * depth, sea); p[i + 1] = lerp(g, 90 + 70 * depth, sea); p[i + 2] = lerp(b, 170 + 60 * depth, sea); } } x.putImageData(d, 0, 0); return c; })();
const GEO = await (await fetch('/assets/globe/countries.json')).json();
for (const [w, f] of [['800', 'playfair-display-latin-800-normal.woff2'], ['900', 'playfair-display-latin-900-normal.woff2']]) { try { const ff = new FontFace(SERIF, `url(/node_modules/@fontsource/playfair-display/files/${f})`, { weight: w }); await ff.load(); document.fonts.add(ff); } catch (e) {} }

// lat/lon → posición en la esfera (misma convención de UV que THREE.SphereGeometry)
const ll = (lat, lon, r = 1) => { const ph = (lon + 180) * Math.PI / 180, th = (90 - lat) * Math.PI / 180; return [-Math.cos(ph) * Math.sin(th) * r, Math.cos(th) * r, Math.sin(ph) * Math.sin(th) * r]; };
const PLACES = { berlin: [52.52, 13.4], london: [51.5, -0.12], dunkirk: [51.03, 2.37] };
const EUR = new Set(['Germany', 'Austria', 'Poland', 'Czechia', 'France', 'Belgium', 'Netherlands', 'Luxembourg', 'Denmark', 'Norway', 'Italy', 'Hungary', 'Slovakia', 'Slovenia', 'Croatia', 'Serbia', 'Bosnia and Herz.', 'Montenegro', 'Albania', 'North Macedonia', 'Greece', 'Bulgaria', 'Romania', 'Ukraine', 'Belarus', 'Lithuania', 'Latvia', 'Estonia', 'United Kingdom', 'Ireland', 'Spain', 'Portugal', 'Switzerland', 'Moldova', 'Kosovo', 'Russia', 'Finland', 'Sweden']);
// distancia angular aproximada desde Berlín (para que la mancha roja se extienda)
const dist = (lat, lon) => { const [a, b] = PLACES.berlin; const r = Math.PI / 180; return Math.acos(clamp(Math.sin(lat * r) * Math.sin(a * r) + Math.cos(lat * r) * Math.cos(a * r) * Math.cos((lon - b) * r), -1, 1)) / r; };
const centroid = (geom) => { let sx = 0, sy = 0, n = 0; const polys = geom.type === 'Polygon' ? [geom.coordinates] : geom.coordinates; for (const p of polys) for (const [x, y] of p[0]) { sx += x; sy += y; n++; } return [sy / n, sx / n]; };
for (const f of GEO.features) f.c = centroid(f.geometry);

// capa de países pintada en una textura equirectangular (2048×1024) que se repinta cuando cambia
function paintLayer(ctx, w, h, o) {
  ctx.clearRect(0, 0, w, h);
  const px = ([lon, lat]) => [(lon + 180) / 360 * w, (90 - lat) / 180 * h];
  const path = (geom) => { ctx.beginPath(); const polys = geom.type === 'Polygon' ? [geom.coordinates] : geom.coordinates; for (const p of polys) for (const ring of p) { ring.forEach((c, i) => { const [x, y] = px(c); i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); }); ctx.closePath(); } };
  for (const f of GEO.features) {
    const n = f.properties.n; let red = 0;
    if (o.spread > 0) { const d = dist(...f.c); const reach = o.spread * 95; red = clamp((reach - d) / 12); if (o.only && !o.only(f)) red = 0; }
    if (red > 0) { path(f.geometry); ctx.fillStyle = RED + (0.5 * red) + ')'; ctx.fill(); ctx.strokeStyle = `rgba(255,120,110,${0.8 * red})`; ctx.lineWidth = 1.6; ctx.stroke(); }
    else if (o.borders) { path(f.geometry); ctx.strokeStyle = 'rgba(255,255,255,.35)'; ctx.lineWidth = 1.2; ctx.stroke(); }
    if (o.hot && o.hot.includes(n)) { path(f.geometry); ctx.fillStyle = `rgba(255,201,40,${0.28 * o.hotA})`; ctx.fill(); ctx.shadowColor = GOLD; ctx.shadowBlur = 10; ctx.strokeStyle = `rgba(255,214,80,${o.hotA})`; ctx.lineWidth = 3.2; ctx.stroke(); ctx.shadowBlur = 0; }
  }
}

// ---------- mundo 3D: globo + atmósfera + estrellas ----------
function world(K) {
  const { THREE } = K; const S = K.stage({ sky: '#030614', fog: false, ambient: 0.9, keyIntensity: 2.2, keyPos: [-4, 3, 6], bloom: 0.5, bloomThreshold: 0.92 });
  S.hemi.color.set('#cfe0ff'); S.hemi.groundColor.set('#0a1020');
  const tex = new THREE.CanvasTexture(MAPC); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8; tex.needsUpdate = true;
  const tilt = new THREE.Group(), spin = new THREE.Group(); tilt.add(spin); S.add(tilt);
  const globe = new THREE.Mesh(new THREE.SphereGeometry(1, 160, 120), new THREE.MeshStandardMaterial({ map: tex, bumpMap: tex, bumpScale: 0.012, roughness: 0.75, metalness: 0, emissiveMap: tex, emissive: new THREE.Color('#ffffff'), emissiveIntensity: 0.35 })); spin.add(globe);
  const cv = document.createElement('canvas'); cv.width = 2048; cv.height = 1024; const lt = new THREE.CanvasTexture(cv); lt.colorSpace = THREE.SRGBColorSpace; lt.anisotropy = 8;
  const layer = new THREE.Mesh(new THREE.SphereGeometry(1.002, 160, 120), new THREE.MeshBasicMaterial({ map: lt, transparent: true, depthWrite: false })); spin.add(layer);
  // atmósfera (brillo azul en el borde, como la referencia)
  const atm = new THREE.Mesh(new THREE.SphereGeometry(1.12, 96, 64), new THREE.ShaderMaterial({ transparent: true, side: THREE.BackSide, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: 'varying vec3 vN; varying vec3 vP; void main(){ vN = normalize(normalMatrix*normal); vec4 p = modelViewMatrix*vec4(position,1.); vP = p.xyz; gl_Position = projectionMatrix*p; }',
    fragmentShader: 'varying vec3 vN; varying vec3 vP; void main(){ float f = pow(clamp(0.72 + dot(normalize(vN), normalize(vP)), 0., 1.), 3.0); gl_FragColor = vec4(0.35,0.62,1.0,1.0)*f*0.55; }' }));
  S.add(atm);
  const rim = new THREE.Mesh(new THREE.SphereGeometry(1.004, 96, 64), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: 'varying vec3 vN; varying vec3 vP; void main(){ vN = normalize(normalMatrix*normal); vec4 p = modelViewMatrix*vec4(position,1.); vP = p.xyz; gl_Position = projectionMatrix*p; }',
    fragmentShader: 'varying vec3 vN; varying vec3 vP; void main(){ float f = pow(1.0 - abs(dot(normalize(vN), normalize(-vP))), 2.5); gl_FragColor = vec4(0.45,0.7,1.0,1.0)*f*0.6; }' }));
  S.add(rim);
  // estrellas
  const sg = new THREE.BufferGeometry(); const pts = []; let s = 7; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 2500; i++) { const a = rnd() * Math.PI * 2, b = Math.acos(2 * rnd() - 1), r = 60; pts.push(r * Math.sin(b) * Math.cos(a), r * Math.cos(b), r * Math.sin(b) * Math.sin(a)); }
  sg.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3)); S.add(new THREE.Points(sg, new THREE.PointsMaterial({ color: '#dfe8ff', size: 0.12, sizeAttenuation: true, transparent: true, opacity: 0.8 })));
  return Object.assign(S, { THREE, tilt, spin, globe, cv, lt, key: '' });
}
// orienta el globo para que (lat, lon) mire a la cámara; dist = distancia de cámara (1 = superficie)
function aim(S, lat, lon, d, o = {}) {
  S.spin.rotation.y = -(lon + 90) * Math.PI / 180; S.tilt.rotation.x = lat * Math.PI / 180;
  const c = S.camera; c.fov = o.fov || 34; c.aspect = W / H; c.updateProjectionMatrix();
  c.position.set(o.dx || 0, (o.dy || 0), d); c.lookAt(o.lx || 0, o.ly || 0, 0);
  S.sun.position.set(-3, 2.5, 5);
}
function layer(S, o) { const k = JSON.stringify(o, (k, v) => (typeof v === 'number' ? Math.round(v * 50) / 50 : typeof v === 'function' ? 'f' : v)); if (k === S.key) return; S.key = k; paintLayer(S.cv.getContext('2d'), 2048, 1024, o); S.lt.needsUpdate = true; }
// proyecta un lugar del globo a la pantalla (y dice si está del lado visible)
function screen(S, lat, lon, lift = 1.0) { const { THREE } = S; const v = new THREE.Vector3(...ll(lat, lon, lift)); S.spin.localToWorld(v); const cam = S.camera; const facing = v.clone().normalize().dot(cam.position.clone().sub(v).normalize()) > 0.05; v.project(cam); return { x: (v.x + 1) / 2 * W, y: (1 - v.y) / 2 * H, vis: facing }; }

// ---------- capa 2D (estilo referencia) ----------
function paperBands(g, top = 600, bot = 1520) {
  const band = (y0, y1) => { g.fillStyle = '#efefec'; g.fillRect(0, y0, W, y1 - y0); g.strokeStyle = 'rgba(40,40,60,.08)'; g.lineWidth = 2; for (let x = 0; x < W; x += 36) { g.beginPath(); g.moveTo(x, y0); g.lineTo(x, y1); g.stroke(); } for (let y = y0 - (y0 % 36); y < y1; y += 36) { g.beginPath(); g.moveTo(0, y); g.lineTo(W, y); g.stroke(); } };
  band(0, top); band(bot, H);
  const sh = (y, up) => { const gr = g.createLinearGradient(0, y, 0, y + (up ? -26 : 26)); gr.addColorStop(0, 'rgba(0,0,0,.35)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(0, up ? y - 26 : y, W, 26); };
  sh(top, false); sh(bot, true);
}
function titleBox(g, gt, l1, l2) {
  const k = ease.out(clamp(gt / 0.4)); g.save(); g.globalAlpha = k; g.translate(0, (1 - k) * -30);
  g.shadowColor = 'rgba(0,0,0,.18)'; g.shadowBlur = 24; g.shadowOffsetY = 6; g.fillStyle = 'rgba(255,255,255,.96)'; g.beginPath(); g.roundRect(40, 285, 1000, 290, 34); g.fill(); g.shadowColor = 'transparent';
  g.drawImage(LOGO, 70, 318, 96, 96);
  text(g, l1, CX + 40, 362, { size: 80, font: SERIF, weight: 900, color: '#111' }); text(g, l2, CX, 486, { size: 84, font: SERIF, weight: 900, color: '#111' });
  g.restore();
}
// etiqueta de lugar (mayúsculas, blanca con sombra, como «SUDAMÉRICA» en la referencia)
function placeLabel(g, x, y, str, a = 1, o = {}) { if (a <= 0) return; const k = pop(a * 0.35 / 0.35 * (o.t ?? 1), 0.35); g.save(); g.globalAlpha = clamp(a); g.translate(x, y); g.scale(k, k);
  if (o.pin) { g.fillStyle = o.col || '#fff'; g.beginPath(); g.arc(0, 34, 9, 0, 7); g.fill(); g.strokeStyle = 'rgba(0,0,0,.6)'; g.lineWidth = 3; g.stroke(); for (let r = 0; r < 2; r++) { const p = ((o.gt || 0) * 0.8 + r / 2) % 1; g.strokeStyle = `rgba(255,255,255,${0.7 * (1 - p)})`; g.lineWidth = 4; g.beginPath(); g.arc(0, 34, 12 + p * 60, 0, 7); g.stroke(); } }
  g.shadowColor = 'rgba(0,0,0,.85)'; g.shadowBlur = 10; g.shadowOffsetY = 3; text(g, str, 0, -10, { size: o.size || 54, font: FONTS.ui, weight: 900, color: o.col || '#fff', spacing: 1, stroke: 7, strokeColor: '#0a0a0a' }); g.restore(); }
// chip de dato a la izquierda (como «MILLONES DE AÑOS» en la referencia)
function chip(g, gt, l1, l2, y = 1300) { if (gt < 0) return; const k = ease.out(clamp(gt / 0.35)); g.save(); g.translate(-420 * (1 - k), 0);
  g.fillStyle = 'rgba(20,24,34,.82)'; g.beginPath(); g.roundRect(-20, y - 70, 600, 140, 20); g.fill(); text(g, l1, 40, y - 24, { size: 40, font: FONTS.ui, weight: 900, color: '#fff', align: 'left' }); text(g, l2, 40, y + 28, { size: 56, font: FONTS.ui, weight: 900, color: GOLD, align: 'left' }); g.restore(); }
// subtítulo en caja gris translúcida, palabra actual en amarillo
function caption(g, gt, sceneName, y = 1440) {
  const c = CL.find(c => c.shot === sceneName && gt >= c.t - 0.05 && gt < c.t + c.d + 0.25); if (!c) return;
  const ws = c.words; let cur = 0; ws.forEach((w, i) => { if (gt >= w.s) cur = i; });
  const chunks = []; let ch = [], len = 0; ws.forEach((w, i) => { if (ch.length && (ch.length >= 5 || len + w.w.length > 24)) { chunks.push(ch); ch = []; len = 0; } ch.push(i); len += w.w.length + 1; if (/[.,?]$/.test(w.w)) { chunks.push(ch); ch = []; len = 0; } }); if (ch.length) chunks.push(ch);
  const chunk = chunks.find(k => k.includes(cur)); if (!chunk) return;
  const fix = (s) => s.replace(/^sí$/, 'si').replace(/^Y$/, '¿Y').replace('guerra.', 'guerra?');
  g.save(); g.font = `800 52px "${FONTS.ui}"`; const sp = g.measureText(' ').width; const wd = chunk.map(j => g.measureText(fix(ws[j].w)).width); const tot = wd.reduce((a, b) => a + b, 0) + sp * (chunk.length - 1);
  g.fillStyle = 'rgba(70,72,78,.78)'; g.beginPath(); g.roundRect(CX - tot / 2 - 34, y - 46, tot + 68, 92, 22); g.fill();
  let x = CX - tot / 2; chunk.forEach((j, k) => { const act = j === cur; text(g, fix(ws[j].w), x + wd[k] / 2, y + 2, { size: 52, font: FONTS.ui, weight: 800, color: act ? GOLD : '#fff' }); x += wd[k] + sp; }); g.restore();
}
function fadeIn(g, t, info) { if (info.shot.start > 0 && t < 0.25) { g.fillStyle = `rgba(0,0,0,${0.85 * (1 - t / 0.25)})`; g.fillRect(0, 0, W, H); } }

// ---------- escenas de prueba ----------
const SC = {
  // GANCHO 0–5.5 s: el globo gira del Atlántico a Europa; desde Berlín una mancha roja se traga el mundo; «1962»
  despertar: { kind: '3d', init: (K) => world(K),
    draw(S, t, info) { const gt = info.globalT; const tN = wi(0, 'nazis'), tG = wi(0, 'guerra');
      const k = ease.inOut(clamp(gt / 4.6)); aim(S, lerp(18, 42, k), lerp(-55, 12, k), lerp(8.2, 5.0, k) - 0.3 * ease.out(clamp((gt - tG) / 0.6)), { ly: -0.05 });
      layer(S, { borders: true, spread: ease.inOut(clamp((gt - tN + 0.1) / 1.6)) }); },
    overlay(g, t, info, S) { const gt = info.globalT; paperBands(g, 600, 1520); titleBox(g, gt, '¿Y si los nazis', 'hubieran ganado?');
      const b = screen(S, ...PLACES.berlin); const tb = gt - wi(0, 'nazis') + 0.2; if (b.vis && tb > 0) placeLabel(g, b.x, b.y - 30, 'ALEMANIA', clamp(tb / 0.3), { pin: true, gt, col: '#fff', size: 46 });
      const t6 = gt - wi(0, '1962', 0, true); chip(g, t6, 'AÑO', '1962', 1290);
      caption(g, gt, 'despertar'); } },

  // BERLÍN → GERMANIA 16.3–20.4 s: zoom a Berlín, Alemania con borde dorado, «BERLÍN» tachado → «GERMANIA», ondas «capital del mundo»
  germania: { kind: '3d', init: (K) => world(K),
    draw(S, t, info) { const gt = info.globalT; const k = ease.inOut(clamp(t / 3.2));
      aim(S, 52.5, 13.4, lerp(4.6, 2.55, k), { ly: -0.02 });
      layer(S, { borders: true, spread: 1, only: (f) => EUR.has(f.properties.n) || f.properties.c === 'Africa', hot: ['Germany'], hotA: ease.out(clamp((gt - wi(3, 'Berlín')) / 0.4)) }); },
    overlay(g, t, info, S) { const gt = info.globalT; paperBands(g, 600, 1520); titleBox(g, gt - info.shot.start + 1, '¿Y si los nazis', 'hubieran ganado?');
      const b = screen(S, ...PLACES.berlin); const tG = wi(3, 'Germania'), tX = wi(3, 'Berlín', 1, true);
      if (b.vis) {
        if (gt < tG) { placeLabel(g, b.x, b.y - 40, 'BERLÍN', 1, { pin: true, gt, size: 60, t: clamp((gt - wi(3, 'Berlín')) / 0.35) });
          if (gt > tX) { const p = clamp((gt - tX) / 0.15); g.strokeStyle = '#e2202c'; g.lineWidth = 12; g.lineCap = 'round'; g.beginPath(); g.moveTo(b.x - 120, b.y - 48); g.lineTo(b.x - 120 + 240 * p, b.y - 48 - 10 * p); g.stroke(); } }
        else { const tg = gt - tG; placeLabel(g, b.x, b.y - 40, 'GERMANIA', 1, { pin: true, gt, size: 74, col: GOLD, t: clamp(tg / 0.35) });
          const tc = gt - wi(3, 'capital'); if (tc > 0) for (let r = 0; r < 3; r++) { const p = (tc * 0.7 + r / 3) % 1; g.strokeStyle = `rgba(226,32,44,${0.8 * (1 - p)})`; g.lineWidth = 8; g.beginPath(); g.arc(b.x, b.y - 6, 30 + p * 420, 0, 7); g.stroke(); } }
      }
      chip(g, gt - wi(3, 'capital'), 'NUEVO NOMBRE', 'CAPITAL DEL MUNDO', 1290);
      caption(g, gt, 'germania'); fadeIn(g, t, info); } },
};
for (const shot of E.shots) { const def = SC[shot.params?.scene]; if (def) registerShot(shot.id, def); }
