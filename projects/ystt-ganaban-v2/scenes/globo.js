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
const [TOPO, LOGO, F_GER, F_LIS, F_DUN, F_CHU, F_WEL] = await Promise.all(['/assets/globe/topo_4k.jpg', '/projects/branding/ystt/logo_2026-12.png', '/assets/archivo/germania_modelo.jpg', '/assets/archivo/lista_negra.jpg', '/assets/archivo/dunkerque.jpg', '/assets/archivo/churchill.jpg', '/assets/archivo/wells.jpg'].map(img));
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
  c.position.set(o.dx || 0, (o.dy || 0), d / (o.push || 1)); c.lookAt(o.lx || 0, o.ly || 0, 0);
  S.sun.position.set(-3, 2.5, 5);
}
function layer(S, o) { const k = JSON.stringify(o, (k, v) => (typeof v === 'number' ? Math.round(v * 50) / 50 : typeof v === 'function' ? 'f' : v)); if (k === S.key) return; S.key = k; paintLayer(S.cv.getContext('2d'), 2048, 1024, o); S.lt.needsUpdate = true; }
// proyecta un lugar del globo a la pantalla (y dice si está del lado visible)
function screen(S, lat, lon, lift = 1.0) { const { THREE } = S; const v = new THREE.Vector3(...ll(lat, lon, lift)); S.spin.localToWorld(v); const cam = S.camera; const facing = v.clone().normalize().dot(cam.position.clone().sub(v).normalize()) > 0.05; v.project(cam); return { x: (v.x + 1) / 2 * W, y: (1 - v.y) / 2 * H, vis: facing }; }

// ---------- capa 2D (estilo referencia) ----------
// REGLA (19/12): todo texto va CENTRADO en su caja y cada caja se mide con measureText (nada de cajas fijas «descuadradas»).
const fmt = (n) => String(n).replace(/\B(?=(\d{3})+(?!\d))/g, '.');
const VY0 = 600, VY1 = 1520, VCY = (VY0 + VY1) / 2;           // ventana de contenido entre las dos franjas de papel
function paperBands(g) {
  const band = (y0, y1) => { g.fillStyle = '#efefec'; g.fillRect(0, y0, W, y1 - y0); g.strokeStyle = 'rgba(40,40,60,.08)'; g.lineWidth = 2; for (let x = 0; x <= W; x += 36) { g.beginPath(); g.moveTo(x, y0); g.lineTo(x, y1); g.stroke(); } for (let y = y0 - (y0 % 36); y < y1; y += 36) { g.beginPath(); g.moveTo(0, y); g.lineTo(W, y); g.stroke(); } };
  band(0, VY0); band(VY1, H);
  const sh = (y, up) => { const gr = g.createLinearGradient(0, y, 0, y + (up ? -26 : 26)); gr.addColorStop(0, 'rgba(0,0,0,.35)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(0, up ? y - 26 : y, W, 26); };
  sh(VY0, false); sh(VY1, true);
}
function fitFont(g, str, size, maxW, weight = 900, font = SERIF) { g.font = `${weight} ${size}px "${font}"`; const w = g.measureText(str).width; return w > maxW ? size * maxW / w : size; }
// título serif en caja blanca, dos líneas centradas; el logo nuevo como medalla centrada sobre el borde superior
function titleBox(g, a = 1) {
  const l1 = '¿Y si los nazis', l2 = 'hubieran ganado?'; const s = Math.min(fitFont(g, l1, 84, 900), fitFont(g, l2, 84, 900));
  g.font = `900 ${s}px "${SERIF}"`; const bw = Math.max(g.measureText(l1).width, g.measureText(l2).width) + 120, bx = CX - bw / 2, by = 300, bh = 268;
  g.save(); g.globalAlpha = a; g.shadowColor = 'rgba(0,0,0,.18)'; g.shadowBlur = 24; g.shadowOffsetY = 6; g.fillStyle = 'rgba(255,255,255,.97)'; g.beginPath(); g.roundRect(bx, by, bw, bh, 34); g.fill(); g.shadowColor = 'transparent';
  text(g, l1, CX, by + bh * 0.36, { size: s, font: SERIF, weight: 900, color: '#111' }); text(g, l2, CX, by + bh * 0.74, { size: s, font: SERIF, weight: 900, color: '#111' });
  g.restore();
}
// etiqueta de lugar (mayúsculas, blanca con sombra, como «SUDAMÉRICA» en la referencia)
function placeLabel(g, x, y, str, k = 1, o = {}) { if (k <= 0) return; const s = pop(k * 0.35, 0.35); g.save(); g.translate(x, y); g.scale(s, s);
  if (o.pin) { g.fillStyle = o.col || '#fff'; g.beginPath(); g.arc(0, 40, 9, 0, 7); g.fill(); g.strokeStyle = 'rgba(0,0,0,.6)'; g.lineWidth = 3; g.stroke(); for (let r = 0; r < 2; r++) { const p = ((o.gt || 0) * 0.8 + r / 2) % 1; g.strokeStyle = `rgba(255,255,255,${0.7 * (1 - p)})`; g.lineWidth = 4; g.beginPath(); g.arc(0, 40, 12 + p * 60, 0, 7); g.stroke(); } }
  g.shadowColor = 'rgba(0,0,0,.85)'; g.shadowBlur = 10; g.shadowOffsetY = 3; text(g, str, 0, -6, { size: o.size || 54, font: FONTS.ui, weight: 900, color: o.col || '#fff', spacing: 1, stroke: 7, strokeColor: '#0a0a0a' }); g.restore(); }
// píldora de dato centrada: etiqueta pequeña arriba + dato grande dorado, caja ajustada al texto
function chip(g, lt, l1, l2, y = 1290, o = {}) { if (lt < 0) return; const k = ease.out(clamp(lt / 0.3));
  g.save(); g.font = `900 38px "${FONTS.ui}"`; const w1 = g.measureText(l1).width; const s2 = fitFont(g, l2, o.size || 62, 820, 900, FONTS.ui); g.font = `900 ${s2}px "${FONTS.ui}"`; const w2 = g.measureText(l2).width; const bw = Math.max(w1, w2) + 80, bh = 54 + s2 * 1.05;
  g.globalAlpha = k; g.translate(CX, y + (1 - k) * 30); g.fillStyle = 'rgba(20,24,34,.86)'; g.beginPath(); g.roundRect(-bw / 2, -bh / 2, bw, bh, 22); g.fill(); g.strokeStyle = 'rgba(255,201,40,.6)'; g.lineWidth = 3; g.stroke();
  text(g, l1, 0, -bh / 2 + 32, { size: 34, font: FONTS.ui, weight: 900, color: '#e8e8ee', spacing: 2 }); text(g, l2, 0, bh / 2 - s2 * 0.62, { size: s2, font: FONTS.ui, weight: 900, color: o.col || GOLD }); g.restore(); }
// subtítulo en caja gris translúcida (texto centrado vertical y horizontal), palabra actual en amarillo
function caption(g, gt, y = 1440) {
  const c = CL.find(c => gt >= c.t - 0.05 && gt < c.t + c.d + 0.25); if (!c) return;
  const ws = c.words; let cur = 0; ws.forEach((w, i) => { if (gt >= w.s) cur = i; });
  const chunks = []; let ch = [], len = 0; ws.forEach((w, i) => { if (ch.length && (ch.length >= 5 || len + w.w.length > 24)) { chunks.push(ch); ch = []; len = 0; } ch.push(i); len += w.w.length + 1; if (/[.,?]$/.test(w.w)) { chunks.push(ch); ch = []; len = 0; } }); if (ch.length) chunks.push(ch);
  const chunk = chunks.find(k => k.includes(cur)); if (!chunk) return;
  const fix = (s, i) => (c.id === 'c00' && i === 0 ? '¿Y' : s).replace(/^sí$/, 'si').replace('guerra.', c.id === 'c00' ? 'guerra?' : 'guerra.').replace('vídeo', 'video');
  g.save(); const S0 = 52; g.font = `800 ${S0}px "${FONTS.ui}"`; const sp = g.measureText(' ').width; const wd = chunk.map(j => g.measureText(fix(ws[j].w, j)).width); const tot = wd.reduce((a, b) => a + b, 0) + sp * (chunk.length - 1);
  const m = g.measureText('Hg'); const asc = m.actualBoundingBoxAscent, desc = m.actualBoundingBoxDescent; const bh = asc + desc + 44;
  g.fillStyle = 'rgba(62,64,70,.80)'; g.beginPath(); g.roundRect(CX - tot / 2 - 36, y - bh / 2, tot + 72, bh, 24); g.fill();
  const base = y + (asc - desc) / 2; let x = CX - tot / 2; chunk.forEach((j, k) => { g.fillStyle = j === cur ? GOLD : '#fff'; g.textAlign = 'left'; g.textBaseline = 'alphabetic'; g.fillText(fix(ws[j].w, j), x, base); x += wd[k] + sp; }); g.restore();
}
// sello grande centrado en la ventana: 'real' | 'casi' (el golpe se oye DESPUÉS de la palabra)
function stamp(g, lt, kind, y = 780) {
  if (lt < 0 || lt > 2.4) return; const a = clamp(Math.min(lt / 0.05, (2.4 - lt) / 0.25)); const s = lt < 0.15 ? 2.2 - 1.2 * (lt / 0.15) : 1;
  const col = kind === 'real' ? '#d0312d' : '#e8870e', l2 = kind === 'real' ? 'PASÓ DE VERDAD' : 'CASI PASA';
  g.save(); g.globalAlpha = a; g.translate(CX, y); g.rotate(-0.06); g.scale(s, s);
  g.font = `900 70px "${FONTS.ui}"`; const bw = g.measureText(l2).width + 110, bh = 200;
  g.fillStyle = 'rgba(255,250,240,.96)'; g.beginPath(); g.roundRect(-bw / 2, -bh / 2, bw, bh, 22); g.fill(); g.strokeStyle = col; g.lineWidth = 12; g.stroke(); g.lineWidth = 4; g.beginPath(); g.roundRect(-bw / 2 + 16, -bh / 2 + 16, bw - 32, bh - 32, 14); g.stroke();
  text(g, 'ESTO', 0, -40, { size: 44, font: FONTS.ui, weight: 900, color: col, spacing: 12 }); text(g, l2, 0, 28, { size: 70, font: FONTS.ui, weight: 900, color: col, spacing: 3 }); g.restore();
}
function bigWord(g, lt, str, y, o = {}) { if (lt < 0) return; const k = pop(lt, 0.3); const s = fitFont(g, str, o.size || 104, 940, 900, FONTS.ui); g.save(); g.translate(CX, y); g.rotate(o.rot ?? 0); g.scale(k, k); g.shadowColor = 'rgba(0,0,0,.8)'; g.shadowBlur = 18; text(g, str, 0, 0, { size: s, font: FONTS.ui, weight: 900, color: o.col || '#fff', stroke: 14, strokeColor: '#0a0a0a', spacing: 1 }); g.restore(); }
// foto de archivo llenando la ventana con zoom lento (Ken Burns); fx/fy = punto de interés (0–1)
function photoView(g, im, k, o = {}) {
  const z = lerp(o.z0 ?? 1.0, o.z1 ?? 1.15, k), vw = W, vh = VY1 - VY0; const sc = Math.max(vw / im.width, vh / im.height) * z;
  const fx = o.fx ?? 0.5, fy = o.fy ?? 0.5; const dw = im.width * sc, dh = im.height * sc; const x = clamp(vw / 2 - fx * dw, vw - dw, 0), y = VY0 + clamp(vh / 2 - fy * dh, vh - dh, 0);
  g.save(); g.beginPath(); g.rect(0, VY0, vw, vh); g.clip(); g.filter = o.filter || 'sepia(.35) contrast(1.08) brightness(.95)'; g.drawImage(im, x, y, dw, dh); g.filter = 'none';
  const v = g.createRadialGradient(CX, VCY, 250, CX, VCY, 820); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, `rgba(0,0,0,${o.vig ?? 0.55})`); g.fillStyle = v; g.fillRect(0, VY0, vw, vh);
  if (o.credit) { g.font = `700 20px "${FONTS.ui}"`; g.fillStyle = 'rgba(255,255,255,.55)'; g.textAlign = 'right'; g.textBaseline = 'alphabetic'; g.fillText(o.credit, W - 24, VY1 - 18); }
  g.restore(); return { x, y, s: sc };
}
// tarjeta de foto (retrato) con marco blanco y leve giro
function photoCard(g, im, lt, x, y, h, o = {}) { if (lt < 0) return; const k = pop(lt, 0.4); const w = h * im.width / im.height;
  g.save(); g.translate(x, y); g.rotate(o.rot ?? -0.04); g.scale(k, k); g.shadowColor = 'rgba(0,0,0,.5)'; g.shadowBlur = 30; g.shadowOffsetY = 10; g.fillStyle = '#f6f3ea'; g.fillRect(-w / 2 - 18, -h / 2 - 18, w + 36, h + 36); g.shadowColor = 'transparent';
  g.filter = 'sepia(.25) contrast(1.05)'; g.drawImage(im, -w / 2, -h / 2, w, h); g.filter = 'none'; g.restore(); }
function fadeIn(g, t, info) { if (info.shot.start > 0 && t < 0.25) { g.fillStyle = `rgba(0,0,0,${0.85 * (1 - t / 0.25)})`; g.fillRect(0, VY0, W, VY1 - VY0); } }
function frame(g, t, info, o = {}) { paperBands(g); titleBox(g, info.globalT < 0.4 ? ease.out(info.globalT / 0.4) : 1); if (!o.noCap) caption(g, info.globalT); fadeIn(g, t, info); }
const push = (gt, ts, amt = 0.05) => { let z = 1; for (const x of ts) { const k = gt - x; if (k > 0) z += amt * (k < 0.5 ? 1 - Math.pow(1 - k / 0.5, 3) : 1); } return z; };
const shakeG = (g, gt, at, d = 0.4, amp = 14) => { const k = gt - at; if (k < 0 || k > d) return; const a = amp * (1 - k / d); g.translate(Math.sin(gt * 71) * a, Math.cos(gt * 53) * a); };
const NOT_AMERICAS = (f) => !['North America', 'South America', 'Oceania', 'Antarctica'].includes(f.properties.c);
// ciudad de noche con estandartes del régimen ficticio (emblema inventado)
function emblem(g, x, y, r) { g.fillStyle = '#f4efe4'; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); g.fillStyle = '#16141a'; for (const dy of [-0.32, 0.18]) { g.beginPath(); g.moveTo(x - r * 0.55, y + r * (dy + 0.22)); g.lineTo(x, y + r * (dy - 0.2)); g.lineTo(x + r * 0.55, y + r * (dy + 0.22)); g.lineTo(x + r * 0.55, y + r * (dy + 0.42)); g.lineTo(x, y + r * dy); g.lineTo(x - r * 0.55, y + r * (dy + 0.42)); g.closePath(); g.fill(); } }
function nightCity(g, gt, z = 1) {
  g.save(); g.beginPath(); g.rect(0, VY0, W, VY1 - VY0); g.clip(); g.translate(CX, VCY + 200); g.scale(z, z); g.translate(-CX, -(VCY + 200));
  const sk = g.createLinearGradient(0, VY0, 0, VY1); sk.addColorStop(0, '#3a0c12'); sk.addColorStop(1, '#120507'); g.fillStyle = sk; g.fillRect(-200, VY0 - 200, W + 400, VY1 - VY0 + 400);
  for (const [x, a0] of [[120, 0.45], [960, -0.45]]) { const a = a0 + Math.sin(gt * 0.7 + x) * 0.18; g.save(); g.translate(x, VY1); g.rotate(a); const gr = g.createLinearGradient(0, 0, 0, -1100); gr.addColorStop(0, 'rgba(255,236,200,.32)'); gr.addColorStop(1, 'rgba(255,236,200,0)'); g.fillStyle = gr; g.beginPath(); g.moveTo(-26, 0); g.lineTo(26, 0); g.lineTo(150, -1100); g.lineTo(-150, -1100); g.closePath(); g.fill(); g.restore(); }
  const bld = (x, w, h, c) => { g.fillStyle = c; g.fillRect(x, VY1 - h, w, h); for (let yy = VY1 - h + 40; yy < VY1 - 60; yy += 70) for (let xx = x + 24; xx < x + w - 40; xx += 62) { g.fillStyle = Math.sin(xx * 7.3 + yy * 1.7) > 0.25 ? 'rgba(255,200,110,.85)' : 'rgba(0,0,0,.35)'; g.fillRect(xx, yy, 28, 40); } };
  bld(-40, 380, 760, '#2a1c1e'); bld(330, 330, 860, '#231719'); bld(650, 470, 700, '#2c1d1f');
  for (const [bx, by, bh, ph] of [[70, VY1 - 700, 520, 0], [420, VY1 - 820, 600, 1], [790, VY1 - 640, 460, 2]]) { const sw = Math.sin(gt * 1.5 + ph) * 5, w = 130;
    g.fillStyle = '#a8121e'; g.beginPath(); g.moveTo(bx, by); g.lineTo(bx + w, by); g.lineTo(bx + w + sw, by + bh); g.lineTo(bx + w / 2 + sw, by + bh - 34); g.lineTo(bx + sw, by + bh); g.closePath(); g.fill(); emblem(g, bx + w / 2 + sw * 0.5, by + bh * 0.36, 40); }
  g.restore();
}

// ---------- escenas ----------
const W3 = (K) => world(K);
const SC = {
  // 0–5.5 · gancho: el globo gira del Atlántico a Europa; desde Alemania la mancha roja se traga el mundo; AÑO 1962
  despertar: { kind: '3d', init: W3,
    draw(S, t, info) { const gt = info.globalT; const tN = wi(0, 'nazis'), tG = wi(0, 'guerra');
      const k = ease.inOut(clamp(gt / 4.6)); aim(S, lerp(18, 42, k), lerp(-55, 12, k), lerp(8.2, 5.0, k) - 0.3 * ease.out(clamp((gt - tG) / 0.6)), { push: push(gt, [wi(0, 'despertar')], 0.04) });
      layer(S, { borders: true, spread: ease.inOut(clamp((gt - tN + 0.1) / 1.6)) }); },
    overlay(g, t, info, S) { const gt = info.globalT; const b = screen(S, ...PLACES.berlin); const tb = gt - wi(0, 'nazis') + 0.2; if (b.vis && tb > 0) placeLabel(g, b.x, b.y - 34, 'ALEMANIA', clamp(tb / 0.3), { pin: true, gt, size: 46 });
      chip(g, gt - wi(0, '1962', 0, true), 'AÑO', '1962'); frame(g, t, info); } },

  // 5.5–11.7 · altavoz en la calle, el mismo himno: ciudad de noche con estandartes, ondas del altavoz
  altavoz: { kind: '2d', draw(g, t, info) { const gt = info.globalT; const tA = wi(1, 'altavoz');
      nightCity(g, gt, 1.0 + 0.02 * t + (push(gt, [tA, wi(1, 'himno')], 0.05) - 1));
      g.save(); g.beginPath(); g.rect(0, VY0, W, VY1 - VY0); g.clip();
      g.fillStyle = '#0c0c10'; g.fillRect(176, 760, 22, 800); g.save(); g.translate(200, 770); g.rotate(-0.28); g.fillStyle = '#3b3f46'; g.beginPath(); g.moveTo(0, -30); g.lineTo(0, 30); g.lineTo(200, 96); g.lineTo(200, -96); g.closePath(); g.fill(); g.fillStyle = '#16181c'; g.fillRect(-46, -36, 50, 72); g.restore();
      if (gt > tA) for (let k = 0; k < 4; k++) { const ph = ((gt - tA) * 1.5 + k / 4) % 1; g.strokeStyle = `rgba(255,236,200,${0.75 * (1 - ph)})`; g.lineWidth = 9; g.beginPath(); g.arc(420, 720, 60 + ph * 480, -0.9, 0.35); g.stroke(); }
      g.restore();
      if (gt < wi(1, 'himno')) chip(g, gt - wi(1, 'siete'), 'SON LAS', '7:00 · SIN DESPERTADOR', 1290); if (gt > wi(1, 'himno')) chip(g, gt - wi(1, 'himno'), 'TODOS LOS DÍAS', 'EL MISMO HIMNO', 1290);
      frame(g, t, info); } },

  // 11.7–16.3 · la escuela: el mapa «oficial», medio mundo rojo; CENSURADO tras «nada más»
  escuela: { kind: '3d', init: W3,
    draw(S, t, info) { const gt = info.globalT; aim(S, 30, lerp(-10, 40, ease.inOut(clamp(t / 4.6))), 5.6, { push: push(gt, [wi(2, 'escuela'), wi(2, 'ellos')], 0.05) }); layer(S, { borders: true, spread: 2.2, only: NOT_AMERICAS }); },
    overlay(g, t, info) { const gt = info.globalT; chip(g, gt - wi(2, 'escuela'), 'LO QUE ENSEÑAN EN LA ESCUELA', '1945: «GANAMOS»', 1290);
      const tc = gt - wi(2, 'nada', 0, true) - 0.03; if (tc > 0) { const s = tc < 0.14 ? 2 - tc / 0.14 : 1; g.save(); g.translate(CX, 820); g.rotate(-0.12); g.scale(s, s); g.font = `900 100px "${FONTS.ui}"`; const w = g.measureText('CENSURADO').width + 80; g.strokeStyle = '#e2202c'; g.lineWidth = 12; g.beginPath(); g.roundRect(-w / 2, -80, w, 160, 18); g.stroke(); text(g, 'CENSURADO', 0, 4, { size: 100, font: FONTS.ui, weight: 900, color: '#e2202c', spacing: 4 }); g.restore(); }
      frame(g, t, info); } },

  // 16.3–20.3 · Berlín → GERMANIA (zoom, borde dorado, tachado, ondas)
  germania: { kind: '3d', init: W3,
    draw(S, t, info) { const gt = info.globalT; const k = ease.inOut(clamp(t / 3.2)); aim(S, 52.5, 13.4, lerp(4.6, 2.55, k));
      layer(S, { borders: true, spread: 1, only: (f) => EUR.has(f.properties.n) || f.properties.c === 'Africa', hot: ['Germany'], hotA: ease.out(clamp((gt - wi(3, 'Berlín')) / 0.4)) }); },
    overlay(g, t, info, S) { const gt = info.globalT; const b = screen(S, ...PLACES.berlin); const tG = wi(3, 'Germania'), tX = wi(3, 'Berlín', 1, true);
      if (b.vis) {
        if (gt < tG) { placeLabel(g, b.x, b.y - 44, 'BERLÍN', clamp((gt - wi(3, 'Berlín')) / 0.35), { pin: true, gt, size: 60 });
          if (gt > tX) { const p = clamp((gt - tX) / 0.15); g.save(); g.font = `900 60px "${FONTS.ui}"`; const hw = g.measureText('BERLÍN').width / 2 + 16; g.strokeStyle = '#e2202c'; g.lineWidth = 12; g.lineCap = 'round'; g.beginPath(); g.moveTo(b.x - hw, b.y - 50); g.lineTo(b.x - hw + 2 * hw * p, b.y - 50); g.stroke(); g.restore(); } }
        else { placeLabel(g, b.x, b.y - 44, 'GERMANIA', clamp((gt - tG) / 0.35), { pin: true, gt, size: 74, col: GOLD });
          const tc = gt - wi(3, 'capital'); if (tc > 0) for (let r = 0; r < 3; r++) { const p = (tc * 0.7 + r / 3) % 1; g.strokeStyle = `rgba(226,32,44,${0.8 * (1 - p)})`; g.lineWidth = 8; g.beginPath(); g.arc(b.x, b.y, 30 + p * 420, 0, 7); g.stroke(); } } }
      chip(g, gt - wi(3, 'capital'), 'NUEVO NOMBRE', 'CAPITAL DEL MUNDO'); frame(g, t, info); } },

  // 20.3–26.3 · la cúpula (foto real de la maqueta) y la lluvia adentro
  cupula: { kind: '2d', draw(g, t, info) { const gt = info.globalT; const tIn = wi(4, 'dentro') - 0.05; const d = info.shot.end - info.shot.start;
      photoView(g, F_GER, ease.inOut(clamp(t / d)), { z0: 1.05, z1: 1.45 * push(gt, [wi(4, 'cúpula'), wi(4, 'grande')], 0.04), fx: 0.48, fy: 0.32, credit: 'Foto: Bundesarchiv, Bild 146-1986-029-02 / CC-BY-SA 3.0', filter: gt > tIn ? 'sepia(.35) contrast(1.1) brightness(.7)' : undefined });
      if (gt > wi(4, 'cúpula')) placeLabel(g, CX - 20, 760, 'GRAN SALÓN', clamp((gt - wi(4, 'cúpula')) / 0.35), { size: 54 });
      if (gt > tIn) { const lt = gt - tIn; g.save(); g.beginPath(); g.rect(0, VY0, W, VY1 - VY0); g.clip(); g.fillStyle = `rgba(30,40,55,${0.35 * clamp(lt / 0.5)})`; g.fillRect(0, VY0, W, VY1 - VY0);
        let s = 9; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647; g.strokeStyle = `rgba(210,225,240,${0.55 * clamp(lt / 0.4)})`; g.lineWidth = 3; for (let i = 0; i < 220; i++) { const x0 = rnd() * W, sp = 1400 + rnd() * 600, ph = rnd(); const y = VY0 + ((lt * sp + ph * 920) % 920); g.beginPath(); g.moveTo(x0, y); g.lineTo(x0 - 8, y + 46); g.stroke(); } g.restore();
        bigWord(g, lt - 0.4, '¿LLUVIA ADENTRO?', 760, { col: '#d6e8f8', size: 86 }); }
      chip(g, gt - wi(4, 'grande', 0, true), 'LA CÚPULA', 'MÁS GRANDE DEL MUNDO', 1290);
      frame(g, t, info); } },

  // 26.3–36.4 · ESTO CASI PASA · la orden · lista en 1950 · ≈290 m vs Estatua de la Libertad · 180.000 personas
  casi: { kind: '2d', draw(g, t, info) { const gt = info.globalT; const tO = wi(6, 'orden'), t50 = wi(7, '1950'), t300 = wi(8, '300'), t180 = wi(8, '180');
      g.save(); g.beginPath(); g.rect(0, VY0, W, VY1 - VY0); g.clip();
      if (gt < t300 - 0.3) { // escritorio con la orden
        photoView(g, F_GER, 1, { z0: 1.45, z1: 1.45, fx: 0.48, fy: 0.32, filter: 'grayscale(1) brightness(.35) blur(3px)', vig: 0.7 });
        const z = push(gt, [tO, t50], 0.05); g.translate(CX, VCY); g.scale(z, z); g.translate(-CX, -VCY);
        const pk = ease.out(clamp((gt - wi(6, 'Hitler') + 0.2) / 0.45)); g.save(); g.translate(CX, VCY + (1 - pk) * 700); g.rotate(-0.03);
        g.shadowColor = 'rgba(0,0,0,.5)'; g.shadowBlur = 30; g.fillStyle = '#f3ead2'; g.fillRect(-300, -390, 600, 780); g.shadowColor = 'transparent';
        g.strokeStyle = 'rgba(43,33,28,.16)'; g.lineWidth = 3; for (let y = -170; y < 300; y += 44) { g.beginPath(); g.moveTo(-240, y); g.lineTo(240, y); g.stroke(); }
        text(g, 'DECRETO', 0, -300, { size: 70, font: SERIF, weight: 900, color: '#1a1410' }); text(g, 'GERMANIA · BERLÍN', 0, -228, { size: 34, font: FONTS.ui, weight: 900, color: '#8a1a1a', spacing: 3 });
        const sp = clamp((gt - wi(6, 'firmó')) / 0.6); if (sp > 0) { g.strokeStyle = '#1a2a5a'; g.lineWidth = 6; g.lineCap = 'round'; g.beginPath(); const n = Math.floor(40 * sp); for (let i = 0; i <= n; i++) { const u = i / 40, x = -180 + u * 360, y = 250 + Math.sin(u * 22) * 22 * (1 - u * 0.5) - u * 26; i ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke(); }
        const ts = gt - t50 - 0.05; if (ts > 0) { const s = ts < 0.14 ? 2 - ts / 0.14 : 1; g.save(); g.translate(60, 40); g.rotate(-0.15); g.scale(s, s); g.font = `900 80px "${FONTS.ui}"`; const w = g.measureText('1950').width + 140; g.strokeStyle = '#c0392b'; g.lineWidth = 9; g.beginPath(); g.roundRect(-w / 2, -80, w, 160, 16); g.stroke(); text(g, 'LISTA EN', 0, -34, { size: 38, font: FONTS.ui, weight: 900, color: '#c0392b', spacing: 4 }); text(g, '1950', 0, 28, { size: 80, font: FONTS.ui, weight: 900, color: '#c0392b', spacing: 6 }); g.restore(); }
        g.restore();
      } else { // comparación de tamaño
        const lt = gt - t300 + 0.3, k = ease.out(clamp(lt / 1.0)); const sk = g.createLinearGradient(0, VY0, 0, VY1); sk.addColorStop(0, '#20304a'); sk.addColorStop(1, '#5a6a7a'); g.fillStyle = sk; g.fillRect(0, VY0, W, VY1 - VY0);
        const GY = VY1 - 70; g.fillStyle = '#2a2a30'; g.fillRect(0, GY, W, 80); const scale = 760 / 300; // px por metro
        const hD = 290 * scale * k; g.save(); g.translate(360, GY); const dg = g.createLinearGradient(-300, 0, 300, 0); dg.addColorStop(0, '#5f7a6a'); dg.addColorStop(0.45, '#9ab8a4'); dg.addColorStop(1, '#4a5f52'); g.fillStyle = dg;
        g.beginPath(); g.moveTo(-300, 0); g.lineTo(-300, -hD * 0.3); g.ellipse(0, -hD * 0.3, 300, hD * 0.7, 0, Math.PI, 0); g.lineTo(300, 0); g.closePath(); g.fill(); g.restore();
        const hS = 93 * scale * k; g.save(); g.translate(920, GY); g.fillStyle = '#7fa89a'; g.fillRect(-36, -hS * 0.42, 72, hS * 0.42); g.beginPath(); g.moveTo(-22, -hS * 0.42); g.lineTo(22, -hS * 0.42); g.lineTo(13, -hS * 0.9); g.lineTo(-13, -hS * 0.9); g.closePath(); g.fill(); g.beginPath(); g.arc(0, -hS * 0.93, 14, 0, 7); g.fill(); g.fillRect(8, -hS * 1.02, 8, hS * 0.16); g.restore();
        if (lt > 0.5) { text(g, '≈ 290 m', 360, GY - hD - 50, { size: 64, font: FONTS.ui, weight: 900, color: '#fff', stroke: 8, strokeColor: '#000' }); text(g, '93 m', 920, GY - hS - 46, { size: 40, font: FONTS.ui, weight: 900, color: '#fff', stroke: 6, strokeColor: '#000' }); text(g, 'ESTATUA DE LA LIBERTAD', 860, GY + 36, { size: 24, font: FONTS.ui, weight: 900, color: '#ddd' }); }
      }
      g.restore();
      const tc = gt - t180; if (tc > 0) chip(g, tc, 'ADENTRO CABÍAN', fmt(Math.round(lerp(0, 180000, ease.out(clamp(tc / 0.9))))) + ' PERSONAS', 1290);
      stamp(g, gt - wi(5, 'pasa', 0, true) - 0.02, 'casi');
      frame(g, t, info); } },

  // 36.4–41.5 · Inglaterra cae: flechas cruzan el canal; llega la «lista»
  invasion: { kind: '3d', init: W3,
    draw(S, t, info) { const gt = info.globalT; aim(S, 52, -1, lerp(4.4, 3.2, ease.inOut(clamp(t / 4))), { push: push(gt, [wi(9, 'Inglaterra')], 0.05) });
      layer(S, { borders: true, spread: 1, only: (f) => (EUR.has(f.properties.n) && f.properties.n !== 'United Kingdom' && f.properties.n !== 'Ireland') || f.properties.c === 'Africa' || (f.properties.n === 'United Kingdom' && gt > wi(9, 'cayó')) }); },
    overlay(g, t, info, S) { const gt = info.globalT; const uk = screen(S, 52.8, -1.6), fr = screen(S, 49.5, 2.5);
      const ta = gt - wi(9, 'mar'); if (ta > 0) for (let i = 0; i < 4; i++) { const p = ease.out(clamp((ta - i * 0.12) / 0.7)); const x0 = fr.x + (i - 1.5) * 60, y0 = fr.y, x1 = uk.x + (i - 1.5) * 50, y1 = uk.y + 40; const ex = lerp(x0, x1, p), ey = lerp(y0, y1, p);
        g.strokeStyle = '#111'; g.lineWidth = 12; g.lineCap = 'round'; g.beginPath(); g.moveTo(x0, y0); g.lineTo(ex, ey); g.stroke(); const an = Math.atan2(y1 - y0, x1 - x0); g.fillStyle = '#111'; g.beginPath(); g.moveTo(ex + Math.cos(an) * 26, ey + Math.sin(an) * 26); g.lineTo(ex + Math.cos(an + 2.4) * 26, ey + Math.sin(an + 2.4) * 26); g.lineTo(ex + Math.cos(an - 2.4) * 26, ey + Math.sin(an - 2.4) * 26); g.closePath(); g.fill(); }
      placeLabel(g, uk.x - 40, uk.y - 80, 'INGLATERRA', clamp((gt - wi(9, 'Inglaterra')) / 0.35), { size: 58, col: gt > wi(9, 'cayó') ? '#ff8a80' : '#fff' });
      chip(g, gt - wi(10, 'invasión'), 'PLAN DE INVASIÓN', 'OPERACIÓN LEÓN MARINO');
      const tl = gt - wi(10, 'lista'); if (tl > 0) { const k = pop(tl, 0.35); g.save(); g.translate(CX + 220, 980); g.rotate(0.06); g.scale(k, k); g.shadowColor = 'rgba(0,0,0,.6)'; g.shadowBlur = 24; g.fillStyle = '#121014'; g.beginPath(); g.roundRect(-150, -200, 300, 400, 16); g.fill(); g.shadowColor = 'transparent'; text(g, 'LISTA', 0, -20, { size: 64, font: SERIF, weight: 900, color: '#e8dcc0' }); text(g, 'NEGRA', 0, 50, { size: 50, font: SERIF, weight: 900, color: '#e8dcc0' }); g.restore(); }
      frame(g, t, info); } },

  // 41.5–52 · ESTO PASÓ DE VERDAD · la lista existe (página real) · +2.800 nombres · Churchill · H. G. Wells
  lista: { kind: '2d', draw(g, t, info) { const gt = info.globalT; const tN = wi(13, 'nombres'), tCh = wi(14, 'Churchill') - 0.15, tWe = wi(15, 'escritor') - 0.15; const d = info.shot.end - info.shot.start;
      photoView(g, F_LIS, ease.inOut(clamp(t / d)), { z0: 1.0, z1: 1.6, fx: 0.5, fy: lerp(0.2, 0.75, clamp(t / d)), filter: 'sepia(.5) contrast(1.15) brightness(.98)', vig: 0.45, credit: 'Sonderfahndungsliste G.B. (1940), p. 231 · dominio público' });
      if (gt > tCh) { g.fillStyle = `rgba(0,0,0,${0.55 * clamp((gt - tCh) / 0.3)})`; g.fillRect(0, VY0, W, VY1 - VY0); }
      if (gt > tN - 0.3 && gt < tCh) chip(g, gt - tN + 0.3, 'NOMBRES PARA ARRESTAR', '+' + fmt(Math.round(lerp(0, 2800, ease.out(clamp((gt - tN + 0.3) / 0.8))))), 1290, { col: '#ff6a5a', size: 72 });
      if (gt > tCh && gt < tWe) { photoCard(g, F_CHU, gt - tCh, CX, 1010, 520); placeLabel(g, CX, 700, 'WINSTON CHURCHILL', clamp((gt - tCh) / 0.3), { size: 56 }); }
      if (gt > tWe) { photoCard(g, F_WEL, gt - tWe, CX, 1010, 520, { rot: 0.04 }); placeLabel(g, CX, 700, 'H. G. WELLS', clamp((gt - tWe) / 0.3), { size: 60 }); chip(g, gt - tWe - 0.5, 'ESCRITOR DE', '«LA GUERRA DE LOS MUNDOS»', 1290, { size: 52 }); }
      stamp(g, gt - wi(11, 'verdad', 0, true) - 0.02, 'real');
      frame(g, t, info); } },

  // 52–54.6 · ¿Y por qué tu mundo no es así? Por un error. (el rojo se retira)
  porque: { kind: '3d', init: W3,
    draw(S, t, info) { const gt = info.globalT; aim(S, 40, lerp(5, -10, clamp(t / 2.5)), lerp(5.6, 6.6, ease.out(clamp(t / 1.5)))); layer(S, { borders: true, spread: 1.4 * (1 - ease.inOut(clamp(t / 0.9))), only: NOT_AMERICAS }); },
    overlay(g, t, info) { const gt = info.globalT; const tE = wi(17, 'error', 0, true) + 0.03; g.save(); shakeG(g, gt, tE, 0.3, 10); bigWord(g, gt - tE, 'POR UN ERROR', 900, { col: '#ff4a3a', rot: -0.04 }); g.restore(); frame(g, t, info); } },

  // 54.6–57.9 · Mayo 1940: zoom a Dunkerque; +300.000 soldados
  dunkerque: { kind: '3d', init: W3,
    draw(S, t, info) { const gt = info.globalT; aim(S, 51.0, 2.4, lerp(4.8, 2.35, ease.inOut(clamp(t / 2.8))), { push: push(gt, [wi(18, '300')], 0.04) }); layer(S, { borders: true, spread: 0 , hot: ['France'], hotA: 0.6 }); },
    overlay(g, t, info, S) { const gt = info.globalT; const dk = screen(S, ...PLACES.dunkirk); if (dk.vis) placeLabel(g, dk.x, dk.y - 44, 'DUNKERQUE', clamp((t - 0.6) / 0.35), { pin: true, gt, size: 60 });
      chip(g, gt - wi(18, 'mayo'), 'MAYO', '1940'); if (gt > wi(18, '300')) chip(g, gt - wi(18, '300'), 'SOLDADOS ALIADOS', '+' + fmt(Math.round(lerp(0, 300000, ease.out(clamp((gt - wi(18, '300')) / 0.9))))), 1290);
      frame(g, t, info); } },

  // 57.9–62.1 · la playa (foto real) · ¡ALTO! tras «detenerse»
  playa: { kind: '2d', draw(g, t, info) { const gt = info.globalT; const d = info.shot.end - info.shot.start; const ta = wi(18, 'detenerse', 0, true) + 0.02;
      g.save(); shakeG(g, gt, ta, 0.35, 12); photoView(g, F_DUN, ease.inOut(clamp(t / d)), { z0: 1.05, z1: 1.3, fx: 0.55, fy: 0.45, credit: 'Foto: Imperial War Museum (NYP 68075) · dominio público' }); g.restore();
      placeLabel(g, CX, 760, 'ATRAPADOS EN LA PLAYA', clamp(t / 0.35), { size: 52 });
      const tf = gt - ta; if (tf > 0) { const s = tf < 0.14 ? 2.2 - 1.2 * tf / 0.14 : 1; g.save(); g.translate(CX, 1010); g.scale(s, s); g.rotate(-0.06); g.beginPath(); for (let i = 0; i < 8; i++) { const a = Math.PI / 8 + i * Math.PI / 4; g.lineTo(Math.cos(a) * 200, Math.sin(a) * 200); } g.closePath(); g.fillStyle = '#c0392b'; g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 14; g.stroke(); text(g, 'ALTO', 0, 6, { size: 110, font: FONTS.ui, weight: 900, color: '#fff', spacing: 4 }); g.restore();
        chip(g, tf - 0.3, 'ORDEN DE HITLER', 'DETENERSE', 1290, { col: '#ff6a5a' }); }
      frame(g, t, info); } },

  // 62.1–64.4 · «Tres días.» contador + ESTO PASÓ DE VERDAD
  dias: { kind: '2d', draw(g, t, info) { const gt = info.globalT;
      photoView(g, F_DUN, 1, { z0: 1.3, z1: 1.3, fx: 0.55, fy: 0.45, filter: 'sepia(.35) brightness(.55)' });
      const tT = wi(19, 'Tres'); const dd = Math.min(3, 1 + Math.floor(Math.max(0, gt - tT) / 0.3)); const k = pop(gt - tT + 0.2, 0.35);
      if (k > 0) { g.save(); g.translate(CX, 1000); g.scale(k, k); g.shadowColor = 'rgba(0,0,0,.5)'; g.shadowBlur = 30; g.fillStyle = '#fbf7ee'; g.beginPath(); g.roundRect(-210, -170, 420, 340, 28); g.fill(); g.shadowColor = 'transparent'; g.fillStyle = '#c0392b'; g.beginPath(); g.roundRect(-210, -170, 420, 96, [28, 28, 0, 0]); g.fill();
        text(g, 'DÍA', 0, -122, { size: 50, font: FONTS.ui, weight: 900, color: '#fff', spacing: 8 }); text(g, `${dd} / 3`, 0, 50, { size: 130, font: FONTS.ui, weight: 900, color: '#1a1410' }); g.restore(); }
      stamp(g, gt - wi(20, 'verdad', 0, true) - 0.02, 'real', 760);
      frame(g, t, info); } },

  // 64.4–70.6 · +900 barcos cruzan el canal (botes de pesca, yates de vecinos) hasta Dunkerque
  canal: { kind: '3d', init: W3,
    draw(S, t, info) { const gt = info.globalT; aim(S, 51.15, 1.8, lerp(1.55, 1.38, ease.inOut(clamp(t / 6))), { push: push(gt, [wi(21, '900'), wi(21, 'Dunkerque')], 0.03) }); layer(S, { borders: true, spread: 0 }); },
    overlay(g, t, info, S) { const gt = info.globalT; const t9 = wi(21, '900'); const n = Math.floor(clamp((gt - t9 + 0.6) / 4) * 120) + 8;
      let s = 21; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
      for (let i = 0; i < n; i++) { const u = rnd(); const from = [lerp(51.36, 51.07, u), lerp(1.42, 1.15, u)], v2 = rnd(); const to = [lerp(51.02, 51.09, v2) - 0.03, lerp(2.1, 2.6, v2)]; const sp = 0.12 + rnd() * 0.1, ph = rnd();
        const p = (ph + gt * sp) % 1; const q = p < 0.5 ? p * 2 : 2 - p * 2; const lat = lerp(from[0], to[0], q), lon = lerp(from[1], to[1], q); const v = screen(S, lat, lon, 1.001); if (!v.vis) continue;
        g.save(); g.translate(v.x, v.y); g.rotate(p < 0.5 ? 0.25 : Math.PI + 0.25); g.scale(1.5, 1.5); g.strokeStyle = '#111'; g.lineWidth = 3; g.beginPath(); g.moveTo(14, 0); g.lineTo(-10, -6); g.lineTo(-10, 6); g.closePath(); g.stroke(); g.fillStyle = ['#ffffff', '#ffe08a', '#ffb0a0'][i % 3]; g.beginPath(); g.moveTo(14, 0); g.lineTo(-10, -6); g.lineTo(-10, 6); g.closePath(); g.fill(); g.strokeStyle = 'rgba(255,255,255,.45)'; g.lineWidth = 2; g.beginPath(); g.moveTo(-12, 0); g.lineTo(-34, 0); g.stroke(); g.restore(); }
      const dk = screen(S, ...PLACES.dunkirk), dv = screen(S, 51.13, 1.31); placeLabel(g, dk.x, dk.y - 44, 'DUNKERQUE', clamp((t - 0.3) / 0.4), { pin: true, gt, size: 56, col: GOLD }); placeLabel(g, dv.x - 140, dv.y - 90, 'INGLATERRA', clamp(t / 0.4), { size: 46 });
      if (gt > t9 - 0.2) chip(g, gt - t9 + 0.2, 'EN 3 DÍAS', '+' + Math.round(lerp(0, 900, ease.out(clamp((gt - t9 + 0.2) / 1.2)))) + ' BARCOS', 1290);
      if (gt > wi(21, 'botes') - 0.1 && gt < wi(21, 'yates') - 0.1) bigWord(g, gt - wi(21, 'botes') + 0.1, 'BOTES DE PESCA', 760, { size: 70 });
      if (gt > wi(21, 'yates') - 0.1 && gt < wi(21, 'Dunkerque')) bigWord(g, gt - wi(21, 'yates') + 0.1, 'YATES DE VECINOS', 760, { size: 70 });
      frame(g, t, info); } },

  // 70.6–73.4 · «Si esos barcos no llegan… hoy vivirías aquí»: el mundo entero se vuelve rojo, golpe tras «aquí»
  aqui: { kind: '3d', init: W3,
    draw(S, t, info) { const gt = info.globalT; const tA = wi(22, 'aquí', 0, true) + 0.02; S.hemi.intensity = lerp(0.9, 0.35, clamp(t / 1.5));
      aim(S, 40, lerp(-20, 10, ease.inOut(clamp(t / 2.7))), lerp(6.6, 4.8, ease.inOut(clamp(t / 2.7))) - (gt > tA ? 0.5 * ease.out(clamp((gt - tA) / 0.4)) : 0)); layer(S, { borders: true, spread: lerp(0.3, 2.6, ease.inOut(clamp((t - 0.3) / 1.8))) }); },
    overlay(g, t, info) { const gt = info.globalT; const tA = wi(22, 'aquí', 0, true) + 0.02; if (gt > tA) { g.save(); shakeG(g, gt, tA, 0.5, 16); g.fillStyle = `rgba(255,40,40,${0.45 * Math.exp(-(gt - tA) * 8)})`; g.fillRect(0, VY0, W, VY1 - VY0); bigWord(g, gt - tA, 'HOY VIVIRÍAS AQUÍ', 900, { size: 96 }); g.restore(); }
      frame(g, t, info); } },

  // 73.4–80.3 · ¿Tú qué harías? A / B · Te leo en los comentarios
  dilema: { kind: '2d', draw(g, t, info) { const gt = info.globalT; const tA = wi(24, 'Opción'), tB = wi(25, 'Opción'), tC = wi(26, 'comentarios');
      g.fillStyle = '#1a0a0c'; g.fillRect(0, VY0, W, VY1 - VY0); g.save(); g.globalAlpha = 0.25; photoView(g, F_DUN, 1, { z0: 1.3, z1: 1.3, filter: 'grayscale(1) brightness(.5)' }); g.restore();
      bigWord(g, gt - wi(23, 'Tú') + 0.2, '¿TÚ QUÉ HARÍAS?', 720, { col: GOLD, size: 86 });
      const card = (lt, y, L, txt, col, on) => { if (lt < 0) return; const k = pop(lt, 0.4) * (on ? 1.04 : 1); g.save(); g.translate(CX, y); g.scale(k, k);
        const s = fitFont(g, txt, 58, 640, 900, FONTS.ui); const bw = 860, bh = 190; g.shadowColor = 'rgba(0,0,0,.5)'; g.shadowBlur = 24; g.fillStyle = '#fbf7ee'; g.beginPath(); g.roundRect(-bw / 2, -bh / 2, bw, bh, 28); g.fill(); g.shadowColor = 'transparent';
        g.fillStyle = col; g.beginPath(); g.arc(-bw / 2 + 105, 0, 66, 0, 7); g.fill(); text(g, L, -bw / 2 + 105, 4, { size: 84, font: FONTS.ui, weight: 900, color: '#fff' });
        text(g, txt, 70, 2, { size: s, font: FONTS.ui, weight: 900, color: '#1a1410' }); g.restore(); };
      card(gt - tA, 930, 'A', 'OBEDECER PARA SOBREVIVIR', '#5a5e64', gt > tA && gt < tB); card(gt - tB, 1150, 'B', 'UNIRTE A LA RESISTENCIA', '#c0392b', gt > tB && gt < tC);
      const tc = gt - tC + 0.35; if (tc > 0) { const k = pop(tc); g.save(); g.translate(CX, 1350); g.scale(k, k); g.font = `900 44px "${FONTS.ui}"`; const w = g.measureText('TE LEO EN LOS COMENTARIOS').width + 80; g.fillStyle = GOLD; g.beginPath(); g.roundRect(-w / 2, -44, w, 88, 44); g.fill(); text(g, 'TE LEO EN LOS COMENTARIOS', 0, 2, { size: 44, font: FONTS.ui, weight: 900, color: '#1a1410' }); g.restore(); }
      frame(g, t, info, { noCap: gt > tA - 0.1 }); } },

  // 80.3–fin · logo nuevo + SÍGUENOS / GUÁRDALO
  pedido: { kind: '2d', draw(g, t, info) { const gt = info.globalT; const tS = wi(27, 'Síguenos'), tG = wi(27, 'guarda');
      const sk = g.createRadialGradient(CX, 900, 50, CX, 900, 800); sk.addColorStop(0, '#1a2a5a'); sk.addColorStop(1, '#03050f'); g.fillStyle = sk; g.fillRect(0, VY0, W, VY1 - VY0);
      let s = 3; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647; for (let i = 0; i < 120; i++) { g.fillStyle = `rgba(255,255,255,${0.3 + 0.5 * Math.abs(Math.sin(gt * 2 + i))})`; g.fillRect(rnd() * W, VY0 + rnd() * (VY1 - VY0), 3, 3); }
      const k = pop(t, 0.5), r = 230; g.save(); g.translate(CX, 880); g.scale(k * (1 + 0.02 * Math.sin(gt * 3)), k * (1 + 0.02 * Math.sin(gt * 3))); g.shadowColor = 'rgba(255,201,40,.7)'; g.shadowBlur = 60; g.beginPath(); g.arc(0, 0, r, 0, 7); g.clip(); g.drawImage(LOGO, -r, -r, 2 * r, 2 * r); g.restore();
      g.save(); g.translate(CX, 880); g.rotate(gt * 1.2); g.strokeStyle = 'rgba(255,214,80,.9)'; g.lineWidth = 6; g.beginPath(); g.arc(0, 0, r + 22, 0, 1.2); g.stroke(); g.beginPath(); g.arc(0, 0, r + 22, Math.PI, Math.PI + 1.2); g.stroke(); g.restore();
      const btn = (lt, y, label, col, ink) => { if (lt < 0) return; const kk = pop(lt, 0.35); g.save(); g.translate(CX, y); g.scale(kk, kk); g.font = `900 56px "${FONTS.ui}"`; const w = g.measureText(label).width + 120; g.fillStyle = col; g.beginPath(); g.roundRect(-w / 2, -58, w, 116, 58); g.fill(); text(g, label, 0, 2, { size: 56, font: FONTS.ui, weight: 900, color: ink }); g.restore(); };
      btn(gt - tS, 1230, gt > tS + 0.9 ? 'SIGUIENDO ✓' : 'SÍGUENOS', gt > tS + 0.9 ? '#6a6a70' : '#e0302a', '#fff'); btn(gt - tG, 1370, gt > tG + 0.6 ? 'GUARDADO ✓' : 'GUÁRDALO', GOLD, '#1a1410');
      frame(g, t, info, { noCap: true }); } },
};
for (const shot of E.shots) { const def = SC[shot.params?.scene]; if (def) registerShot(shot.id, def); }
