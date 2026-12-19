// creepy.js — «la que te imita» (tu cara, pero mal) + efectos de susto 2D: aberración cromática, cortes glitch, grietas, suciedad de vidrio, grano.
// Compartido por las series (No te mires, La Circular…). Lienzo lógico 1080×1920.
const W = 1080, H = 1920;
const rr = (g, x, y, w, h, r, col) => { g.fillStyle = col; g.beginPath(); g.roundRect(x, y, w, h, r); g.fill(); };
const circ = (g, x, y, r, col) => { g.fillStyle = col; g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill(); };
const rng = (s) => () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
// «la que te imita»: TU cara, pero mal — piel gris muerta, cuencas negras enormes con pupilas mínimas, boca de oreja a oreja con dientes,
// pelo largo mojado, cuello largo, cabeza ladeada y tics. o.body=false → solo cabeza (centro de la cara en x,y).
export const twitch = (t, seed = 1) => { const u = t * 2.6 + seed * 7.1, k = Math.floor(u), r = Math.sin(k * 91.7 + seed * 13.3) * 43758.5453, f = r - Math.floor(r), ph = u - k; return f > 0.6 && ph < 0.16 ? (f - 0.8) * 2.2 : 0; };
export function wrong(g, x, y, s, o = {}) { const t = o.t ?? 0, open = o.open ?? 0.3, tilt = (o.tilt ?? 0.3) + twitch(t, o.seed || 1);
  g.save(); g.translate(x, y); g.scale(s, s); g.lineCap = 'round';
  if (o.body !== false) {
    g.fillStyle = '#030409'; g.beginPath(); g.moveTo(-56, -6); g.quadraticCurveTo(0, -26, 56, -6); g.lineTo(84, 360); g.lineTo(-84, 360); g.closePath(); g.fill();
    for (const sd of [-1, 1]) { g.strokeStyle = '#030409'; g.lineWidth = 15; g.beginPath(); g.moveTo(sd * 54, 4); g.quadraticCurveTo(sd * 92, 170, sd * 80, 340); g.stroke();
      g.strokeStyle = '#aeb4bd'; g.lineWidth = 5; for (let i = 0; i < 4; i++) { g.beginPath(); g.moveTo(sd * 80, 336); g.quadraticCurveTo(sd * (78 + i * 4), 380, sd * (70 + i * 7), 420 + (i === 1 || i === 2 ? 14 : 0)); g.stroke(); } }
    g.save(); g.rotate(tilt * 0.45); g.fillStyle = '#8f96a0'; g.fillRect(-11, -118, 22, 120); g.fillStyle = 'rgba(0,0,0,.35)'; g.fillRect(-11, -118, 7, 120); g.restore();
    g.translate(0, -118); g.rotate(tilt * 0.45); }
  g.rotate(o.body !== false ? tilt * 0.55 : tilt); const hy = o.body !== false ? -86 : 0;
  g.fillStyle = '#010103'; g.beginPath(); g.ellipse(0, hy - 8, 80, 104, 0, 0, 7); g.fill(); { const hg = g.createLinearGradient(0, hy, 0, hy + 250); hg.addColorStop(0, 'rgba(1,1,3,1)'); hg.addColorStop(0.7, 'rgba(1,1,3,.85)'); hg.addColorStop(1, 'rgba(1,1,3,0)'); g.fillStyle = hg; g.beginPath(); g.moveTo(-80, hy - 8); for (let i = 0; i <= 8; i++) { const xx = -88 + i * 22; g.lineTo(xx, hy + 200 + (i % 2) * 45); } g.lineTo(80, hy - 8); g.closePath(); g.fill(); }
  const fg = g.createLinearGradient(0, hy - 92, 0, hy + 92); fg.addColorStop(0, '#eceff3'); fg.addColorStop(0.55, '#b3b9c2'); fg.addColorStop(1, '#6f7681'); g.fillStyle = fg; g.beginPath(); g.ellipse(0, hy, 56, 92, 0, 0, 7); g.fill();
  g.fillStyle = 'rgba(35,40,55,.38)'; g.beginPath(); g.ellipse(-33, hy + 30, 12, 30, 0.2, 0, 7); g.fill(); g.beginPath(); g.ellipse(33, hy + 30, 12, 30, -0.2, 0, 7); g.fill();
  const ey = hy - 20;
  for (const [ex, rx, ry] of [[-24, 18, 26], [25, 22, 31]]) { const sg = g.createRadialGradient(ex, ey, 2, ex, ey, ry * 1.6); sg.addColorStop(0, 'rgba(0,0,0,1)'); sg.addColorStop(0.6, 'rgba(0,0,0,.9)'); sg.addColorStop(1, 'rgba(25,10,20,0)'); g.fillStyle = sg; g.beginPath(); g.ellipse(ex, ey, rx * 1.6, ry * 1.6, 0, 0, 7); g.fill();
    g.fillStyle = '#000'; g.beginPath(); g.ellipse(ex, ey, rx, ry, 0, 0, 7); g.fill(); g.save(); g.shadowColor = '#fff'; g.shadowBlur = 12; circ(g, ex + (o.look || 0) * 5, ey + 3, o.pupil ?? 3.4, '#f7f9ff'); g.restore(); }
  g.strokeStyle = 'rgba(8,6,12,.7)'; g.lineWidth = 3; for (const ex of [-26, 28]) { g.beginPath(); g.moveTo(ex, ey + 30); g.quadraticCurveTo(ex + 4, ey + 62, ex - 2, ey + 96); g.stroke(); }
  g.strokeStyle = 'rgba(60,30,50,.35)'; g.lineWidth = 2; for (const [a, b, c2, d] of [[-40, -6, -30, 14], [38, -4, 30, 18], [-12, hy - 70 - hy, 6, hy - 50 - hy]]) { g.beginPath(); g.moveTo(a, hy + b); g.lineTo(c2, hy + d); g.stroke(); }
  const my = hy + 44, mw = 52, mh = 6 + open * 46;
  g.fillStyle = '#090103'; g.beginPath(); g.moveTo(-mw, my - 6); g.quadraticCurveTo(0, my + mh * 1.25, mw, my - 6); g.quadraticCurveTo(0, my + mh * 0.25 - 4, -mw, my - 6); g.fill();
  g.strokeStyle = '#1c0408'; g.lineWidth = 3; g.beginPath(); g.moveTo(-mw, my - 6); g.lineTo(-mw - 10, my - 22); g.moveTo(mw, my - 6); g.lineTo(mw + 10, my - 22); g.stroke();
  if (open > 0.12) { g.fillStyle = '#e9e3d2'; for (let i = -5; i <= 5; i++) { const tx = i * 8.6, top = my - 4 + i * i * 0.12; g.beginPath(); g.moveTo(tx - 3.6, top); g.lineTo(tx + 3.6, top); g.lineTo(tx, top + 7 + open * 7); g.fill(); }
    for (let i = -4; i <= 4; i++) { const tx = i * 9, bot = my + mh * 0.72 - i * i * 0.25; g.beginPath(); g.moveTo(tx - 3.4, bot); g.lineTo(tx + 3.4, bot); g.lineTo(tx, bot - 6 - open * 5); g.fill(); } }
  g.strokeStyle = '#010103'; g.lineWidth = 7; for (let i = 0; i < 15; i++) { const sx = -66 + i * 9.4, sw = Math.sin(t * 1.4 + i * 1.7) * 5, side = Math.abs(sx) > 30, len = side ? 250 + (i % 3) * 30 : 46 + (i % 3) * 22;
    g.beginPath(); g.moveTo(sx * 0.55, hy - 94); g.quadraticCurveTo(sx * 1.08 + sw, hy - 30, sx * (side ? 1.12 : 1) + sw * 1.6, hy - 94 + len); g.stroke(); }
  g.restore(); }
let _fxc = null;
const fxc = (g) => { const c = g.canvas; if (!_fxc || _fxc.width !== c.width) { _fxc = document.createElement('canvas'); _fxc.width = c.width; _fxc.height = c.height; } return _fxc; };
// aberración cromática: copia roja desplazada a un lado y cian al otro (screen)
export function rgbSplit(g, d) { if (d <= 0.3) return; const c = g.canvas, k = c.width / W, tmp = fxc(g), x = tmp.getContext('2d'); g.save(); g.setTransform(1, 0, 0, 1, 0, 0);
  for (const [col, dx] of [['#ff2020', d], ['#20e0ff', -d]]) { x.globalCompositeOperation = 'copy'; x.drawImage(c, 0, 0); x.globalCompositeOperation = 'multiply'; x.fillStyle = col; x.fillRect(0, 0, tmp.width, tmp.height);
    g.globalCompositeOperation = 'screen'; g.globalAlpha = 0.55; g.drawImage(tmp, dx * k, 0); } g.restore(); }
// cortes horizontales tipo glitch
export function slices(g, amt, seed) { const c = g.canvas, k = c.width / W, r = rng(seed); g.save(); g.setTransform(1, 0, 0, 1, 0, 0); for (let i = 0; i < 8; i++) { const y = r() * c.height, h = (16 + r() * 110) * k, dx = (r() - 0.5) * amt * k; g.drawImage(c, 0, y, c.width, h, dx, y, c.width, h); } g.restore(); }
// grietas de vidrio desde un punto
export function cracks(g, x, y, R, a = 1, seed = 5) { const r = rng(seed); g.save(); g.globalAlpha = a; g.strokeStyle = 'rgba(235,242,255,.85)'; g.lineWidth = 3; for (let i = 0; i < 14; i++) { let ang = i / 14 * Math.PI * 2 + r() * 0.3, px = x, py = y; g.beginPath(); g.moveTo(px, py); const n = 4 + Math.floor(r() * 4); for (let j = 0; j < n; j++) { const L = R / n * (0.6 + r() * 0.8); ang += (r() - 0.5) * 0.5; px += Math.cos(ang) * L; py += Math.sin(ang) * L; g.lineTo(px, py); } g.stroke(); }
  g.lineWidth = 2; for (let ring = 1; ring <= 3; ring++) { g.beginPath(); for (let i = 0; i <= 14; i++) { const ang = i / 14 * Math.PI * 2, rr2 = R * ring * 0.22 * (0.8 + r() * 0.4); const px = x + Math.cos(ang) * rr2, py = y + Math.sin(ang) * rr2; i ? g.lineTo(px, py) : g.moveTo(px, py); } g.stroke(); } g.restore(); }
// suciedad del vidrio: manchas y rayones (siempre iguales por espejo)
export function dirt(g, x, y, w, h, seed = 3) { const r = rng(seed); g.save(); for (let i = 0; i < 9; i++) { const cx = x + r() * w, cy = y + r() * h, rad = 30 + r() * Math.min(w, h) * 0.3; const gr = g.createRadialGradient(cx, cy, 0, cx, cy, rad); gr.addColorStop(0, `rgba(210,220,240,${0.05 + r() * 0.06})`); gr.addColorStop(1, 'rgba(210,220,240,0)'); g.fillStyle = gr; g.fillRect(cx - rad, cy - rad, rad * 2, rad * 2); }
  g.strokeStyle = 'rgba(220,230,255,.10)'; g.lineWidth = 1.5; for (let i = 0; i < 22; i++) { const sx = x + r() * w, sy = y + r() * h, L = 20 + r() * 120, an = r() * Math.PI; g.beginPath(); g.moveTo(sx, sy); g.lineTo(sx + Math.cos(an) * L, sy + Math.sin(an) * L); g.stroke(); } g.restore(); }
// grano fino de película (textura de ruido)
let _noise = null;
export function filmGrain(g, t, a = 0.09) { if (!_noise) { _noise = [0, 1, 2, 3].map(kk => { const c = document.createElement('canvas'); c.width = 540; c.height = 960; const x = c.getContext('2d'), id = x.createImageData(540, 960); let sd = 77 + kk * 991; for (let i = 0; i < id.data.length; i += 4) { sd = (sd * 1664525 + 1013904223) >>> 0; const v = sd >>> 24; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255; } x.putImageData(id, 0, 0); return c; }); }
  g.save(); g.globalCompositeOperation = 'overlay'; g.globalAlpha = a; g.drawImage(_noise[Math.floor(t * 24) % 4], 0, 0, W, H); g.restore(); }
