// portada.js — LA GUARDIA DE NOCHE · portada de la Parte 1 (cámara 7 con el maniquí de uniforme marcado).
import { registerShot, text, FONTS } from '/engine/core.js';
import * as L from '/series/la-circular/metro.js';
import * as G from '/series/la-guardia-de-noche/mall.js';
const { W, H } = G;

// cinta roja inclinada con texto
function tape(g, str, x, y, rot, o = {}) { g.save(); g.translate(x, y); g.rotate(rot); g.shadowColor = 'rgba(0,0,0,.5)'; g.shadowBlur = 18; g.fillStyle = o.bg || '#d8232f'; g.fillRect(-(o.w || 420) / 2, -48, o.w || 420, 96); g.shadowBlur = 0;
  text(g, str, 0, 2, { size: o.size || 64, font: FONTS.ui, weight: 900, color: o.color || '#fff', spacing: 6 }); g.restore(); }
// etiqueta de precio blanca colgando de un hilo
function priceTag(g, x, y, rot) { g.save(); g.translate(x, y); g.rotate(rot); g.shadowColor = 'rgba(0,0,0,.55)'; g.shadowBlur = 30; g.fillStyle = '#f4f1ea';
  const w = 900, h = 300; g.beginPath(); g.moveTo(-w / 2 + 70, -h / 2); g.lineTo(w / 2, -h / 2); g.lineTo(w / 2, h / 2); g.lineTo(-w / 2 + 70, h / 2); g.lineTo(-w / 2, 0); g.closePath(); g.fill(); g.shadowBlur = 0;
  g.fillStyle = '#111'; g.beginPath(); g.arc(-w / 2 + 70, 0, 20, 0, 7); g.fill();
  text(g, 'LA GUARDIA', 50, -52, { size: 104, font: FONTS.ui, weight: 900, color: '#121212', spacing: 4 }); text(g, 'DE NOCHE', 50, 62, { size: 104, font: FONTS.ui, weight: 900, color: '#b3121f', spacing: 8 });
  g.restore(); }

registerShot('cover', { kind: '3d',
  init(K) { G.use(K); const S = G.world({ exposure: 1.2, ambient: 0.55, sets: ['store'] }); S.ram.visible = false; const u = S.store.userData; u.m13.visible = true; u.m14.visible = true; return S; },
  draw(S) { G.cam(S, 50, G.at('store', -0.4, 2.4, 4.6), G.at('store', -3.45, 1.0, 0.0)); },
  overlay(g, t, info, S) {
    G.cctv(g, 0.1, '', '01:04:07', { date: false });
    L.look(g, 0, { vig: 0.55, grain: 0.05 });
    const tg = g.createLinearGradient(0, 0, 0, 760); tg.addColorStop(0, 'rgba(0,0,0,.82)'); tg.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = tg; g.fillRect(0, 0, W, 760);
    const bg = g.createLinearGradient(0, H - 700, 0, H); bg.addColorStop(0, 'rgba(0,0,0,0)'); bg.addColorStop(1, 'rgba(0,0,0,.85)'); g.fillStyle = bg; g.fillRect(0, H - 700, W, 700);
    const [x, y] = L.toScreen(S.stage.camera, ...G.at('store', -3.35, 1.5, 1.05)); L.redCircle(g, 1, x, y, 200);
    tape(g, 'PARTE 1', 250, 140, -0.06, { w: 400 });
    priceTag(g, W / 2 + 30, 320, -0.04);
    g.fillStyle = '#ff2a2a'; g.beginPath(); g.arc(112, 560, 14, 0, 7); g.fill(); text(g, 'CAM 07 · REC', 140, 575, { size: 42, font: 'monospace', weight: 900, color: '#fff', align: 'left' });
    text(g, 'SIEMPRE SON 12.', W / 2, H - 250, { size: 70, font: FONTS.ui, weight: 900, color: '#fff', spacing: 3, stroke: 10, strokeColor: 'rgba(0,0,0,.6)' });
    text(g, 'ESTA NOCHE HAY 14.', W / 2, H - 160, { size: 70, font: FONTS.ui, weight: 900, color: '#ff3b47', spacing: 3, stroke: 10, strokeColor: 'rgba(0,0,0,.6)' });
    text(g, '@Archivo.Oscuro.lat', W / 2, H - 70, { size: 30, font: FONTS.ui, weight: 800, color: 'rgba(255,255,255,.45)', spacing: 1 });
  } });
