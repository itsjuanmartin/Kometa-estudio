// safe.js — capa de textos para Reels / TikTok / Shorts que NUNCA se sale del cuadro.
// Medido sobre una captura real de IG (iPhone alto): la app recorta ~98 px por lado, la cabecera tapa y < 260,
// la columna de iconos ocupa x > 880 entre y 1050–1720 y el usuario + descripción empiezan en y ≈ 1575.
// Regla: todo texto o tarjeta dentro de x 130–950 (centrado en 540, ancho ≤ 740) y y 300–1520.
import { ease, clamp, text, FONTS } from '/engine/core.js';
export const W = 1080, H = 1920;
export const SAFE = { x0: 170, x1: 910, y0: 300, y1: 1520, cx: 540, maxW: 700 };

// chip «PARTE N» arriba, centrado (fuera de la cabecera de IG y de las esquinas recortadas)
export function partChip(g, n, o = {}) { const y = o.y ?? 330; g.save(); g.globalAlpha = o.alpha ?? 0.9; g.font = `900 28px "${FONTS.ui}"`; const tw = g.measureText(`PARTE ${n}`).width + 70;
  g.fillStyle = 'rgba(0,0,0,.6)'; g.beginPath(); g.roundRect(SAFE.cx - tw / 2, y - 26, tw, 52, 26); g.fill(); g.fillStyle = '#ff3b47'; g.beginPath(); g.arc(SAFE.cx - tw / 2 + 26, y, 8, 0, 7); g.fill();
  text(g, `PARTE ${n}`, SAFE.cx + 12, y + 1, { size: 28, font: FONTS.ui, weight: 900, color: '#fff', spacing: 2 }); g.restore(); }

// regla fija (sticker rojo) — se encoge si no cabe en el ancho seguro
export function ruleSticker(g, t, txt, o = {}) { if (t < 0) return; const k = ease.outBack(clamp(t / 0.4)); const y = o.y ?? 400; let size = o.size ?? 30;
  g.save(); g.font = `900 ${size}px "${FONTS.ui}"`; let tw = g.measureText(txt).width + 100; if (tw > SAFE.maxW + 40) { size *= (SAFE.maxW - 60) / (tw - 100); g.font = `900 ${size}px "${FONTS.ui}"`; tw = g.measureText(txt).width + 100; }
  g.translate(SAFE.cx, y); g.scale(k, k); g.fillStyle = 'rgba(200,16,46,.92)'; g.beginPath(); g.roundRect(-tw / 2, -30, tw, 60, 14); g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 3; g.stroke();
  text(g, '⚠', -tw / 2 + 36, 2, { size: size + 2, font: FONTS.ui, weight: 900, color: '#fff' }); text(g, txt, 22, 2, { size, font: FONTS.ui, weight: 900, color: '#fff' }); g.restore(); }

// marca de agua: pequeña y centrada, encima de la descripción de la app y lejos de los iconos
export function watermark(g, txt = '@Archivo.Oscuro.lat', o = {}) { text(g, txt, SAFE.cx, o.y ?? 1500, { size: 27, font: FONTS.ui, weight: 800, color: 'rgba(255,255,255,.42)', spacing: 1 }); }

// subtítulo palabra a palabra con tiempos reales (clip de _edl.js); trozos de ≤ 3–4 palabras, ancho ≤ 700 px
export function captionClip(g, gt, clip, o = {}) {
  const t0 = clip.t, t1 = clip.t + clip.d; const until = o.until ?? t1 + 0.3; if (gt < t0 - 0.05 || gt >= until) return;
  const ws = clip.words, words = clip.text.split(' '), n = words.length;
  const times = words.map((_, i) => { if (!ws.length) return t0 + (i / n) * (t1 - t0); const f = (i / n) * ws.length; const j = Math.min(ws.length - 1, Math.floor(f)); return ws[j].s + (ws[j].e - ws[j].s) * (f - j); });
  let cur = 0; for (let i = 0; i < n; i++) if (gt >= times[i]) cur = i;
  const P = /[.,…:»?!]$/; const chunks = []; let ch = [], len = 0;
  words.forEach((w, i) => { if (ch.length && (ch.length >= 4 || len + w.length > 15)) { chunks.push(ch); ch = []; len = 0; } ch.push(i); len += w.length + 1; if (P.test(w)) { chunks.push(ch); ch = []; len = 0; } }); if (ch.length) chunks.push(ch);
  for (let i = chunks.length - 1; i > 0; i--) if (chunks[i].length === 1 && chunks[i - 1].reduce((q, j) => q + words[j].length + 1, 0) + words[chunks[i][0]].length <= 18 && !P.test(words[chunks[i - 1].at(-1)])) { chunks[i - 1].push(...chunks[i]); chunks.splice(i, 1); }
  const chunk = chunks.find(c => c.includes(cur)); const y = o.y ?? 640; let size = o.size ?? 74;
  g.save(); g.font = `900 ${size}px "${FONTS.ui}"`; let sp = g.measureText(' ').width; let wd = chunk.map(j => g.measureText(words[j]).width); let tot = wd.reduce((a, b) => a + b, 0) + sp * (chunk.length - 1);
  if (tot > SAFE.maxW) { const f = SAFE.maxW / tot; size *= f; sp *= f; wd = wd.map(x => x * f); tot = SAFE.maxW; } g.restore();
  let x = SAFE.cx - tot / 2;
  chunk.forEach((j, k) => { const act = j === cur; const pop = act ? 1 + 0.07 * Math.exp(-(gt - times[j]) * 14) : 1;
    const boxed = o.box && act && words[j].replace(/[^\p{L}\p{N}]/gu, '').length >= 5;   // palabra clave en caja blanca (estilo tendencia)
    g.save(); g.translate(x + wd[k] / 2, y); g.scale(pop, pop);
    if (boxed) { g.fillStyle = '#fff'; g.beginPath(); g.roundRect(-wd[k] / 2 - 16, -size * 0.62, wd[k] + 32, size * 1.2, 14); g.fill(); text(g, words[j], 0, 0, { size, font: FONTS.ui, weight: 900, color: '#0b0d12' }); }
    else { g.shadowColor = 'rgba(0,0,0,.95)'; g.shadowBlur = 22; text(g, words[j], 0, 0, { size, font: FONTS.ui, weight: 900, color: j <= cur ? (act ? (o.hot || '#ffd84a') : '#ffffff') : 'rgba(235,238,244,.5)' }); }
    g.restore(); x += wd[k] + sp; });
}

// contador centrado (más arriba que la barra de la app)
export function counter(g, t, label, n, o = {}) { const k = ease.outBack(clamp(t / 0.3)); const b = o.bumpAt || 0; const pop = 1 + 0.25 * Math.exp(-Math.max(0, t - b) * 8) * (t >= b ? 1 : 0);
  g.save(); g.translate(SAFE.cx, o.y ?? 1330); g.scale(k, k); g.fillStyle = 'rgba(10,10,14,.78)'; g.beginPath(); g.roundRect(-330, -66, 660, 132, 24); g.fill(); g.strokeStyle = '#ff9a1f'; g.lineWidth = 4; g.stroke();
  text(g, label, -300, 0, { size: 32, font: FONTS.ui, weight: 900, color: '#ffcf8a', align: 'left' }); g.save(); g.translate(250, 2); g.scale(pop, pop); text(g, String(n), 0, 0, { size: 86, font: FONTS.ui, weight: 900, color: '#ff9a1f', glow: 20, glowColor: '#ff9a1f' }); g.restore(); g.restore(); }

// encoge cualquier capa ancha (p. ej. tarjetas A/B de 900 px) al área segura
export function fit(g, s, fn, cy = 960) { g.save(); g.translate(SAFE.cx, cy); g.scale(s, s); g.translate(-SAFE.cx, -cy); fn(); g.restore(); }

// guías (solo para comprobar fotogramas: ?safe=1 o o.show)
export function guides(g) { g.save(); g.strokeStyle = 'rgba(0,255,120,.8)'; g.lineWidth = 3; g.setLineDash([16, 10]); g.strokeRect(SAFE.x0, SAFE.y0, SAFE.x1 - SAFE.x0, SAFE.y1 - SAFE.y0);
  g.fillStyle = 'rgba(255,0,60,.18)'; g.fillRect(0, 0, W, 260); g.fillRect(0, 0, 98, H); g.fillRect(W - 98, 0, 98, H); g.fillRect(880, 1050, 200, 670); g.fillRect(0, 1575, W, H - 1575); g.restore(); }

// Cámara que viaja con la voz: devuelve un factor de zoom (≥1) que empuja hacia adelante cada vez que el narrador
// dice una de las palabras marcadas (times = segundos globales). Uso 2D: zoom(g, Z.wordPush(gt, [t1, t2]), x, y).
// Uso 3D: fov = base / Z.wordPush(...). amt = cuánto empuja cada palabra; dur = cuánto tarda en asentarse.
export function wordPush(gt, times, o = {}) { const amt = o.amt ?? 0.06, dur = o.dur ?? 0.5; let z = 1;
  for (const t of times) { const k = gt - t; if (k > 0) z += amt * (k < dur ? 1 - Math.pow(1 - k / dur, 3) : 1); } return z; }
