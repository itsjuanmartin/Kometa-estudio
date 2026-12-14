// portada.js — LA GUARDIA DE NOCHE · portada de la Parte 2 (Ramírez te tiende la mano en el segundo piso).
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
  init(K) { G.use(K); const S = G.world({ exposure: 1.15, ambient: 0.45, sets: ['mall'], deckLight: 1.2 }); S.mall.userData.lamps.forEach(l => { l.pl.intensity = 1.4; l.b.material.emissiveIntensity = 0.7; });
    S.ram.visible = true; S.ram.position.set(-5.4, 4.6, -23.0); S.ram.rotation.y = 0.05; S.ram.arms[1].sh.rotation.x = -1.35; S.ram.arms[1].el.rotation.x = -0.15; S.ram.neck.rotation.x = 0.05;
    const { THREE } = K; const pl = new THREE.PointLight('#ffe2b8', 5, 7, 1.5); pl.position.set(-4.6, 4.6 + 2.2, -21.2); S.stage.add(pl); return S; },
  draw(S) { G.cam(S, 44, [-5.0, 4.6 + 1.5, -19.7], [-5.4, 4.6 + 1.85, -23]); },
  overlay(g, t, info, S) {
    L.look(g, 0, { vig: 0.6, grain: 0.05 });
    const tg = g.createLinearGradient(0, 0, 0, 760); tg.addColorStop(0, 'rgba(0,0,0,.85)'); tg.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = tg; g.fillRect(0, 0, W, 760);
    const bg = g.createLinearGradient(0, H - 760, 0, H); bg.addColorStop(0, 'rgba(0,0,0,0)'); bg.addColorStop(1, 'rgba(0,0,0,.9)'); g.fillStyle = bg; g.fillRect(0, H - 760, W, 760);
    tape(g, 'PARTE 2', 250, 140, -0.06, { w: 400 });
    priceTag(g, W / 2 + 30, 320, -0.04);
    L.redCircle(g, 1, 540, 1010, 190);
    text(g, '¿VIVO?', 800, 800, { size: 54, font: FONTS.ui, weight: 900, color: '#ff3b47', stroke: 8, strokeColor: 'rgba(0,0,0,.6)' });
    text(g, 'DESAPARECIÓ EN 1994.', W / 2, H - 250, { size: 70, font: FONTS.ui, weight: 900, color: '#fff', spacing: 2, stroke: 10, strokeColor: 'rgba(0,0,0,.6)' });
    text(g, 'ESTA NOCHE TE LLAMA.', W / 2, H - 160, { size: 70, font: FONTS.ui, weight: 900, color: '#ff3b47', spacing: 2, stroke: 10, strokeColor: 'rgba(0,0,0,.6)' });
    text(g, '@Archivo.Oscuro.lat', W / 2, H - 70, { size: 30, font: FONTS.ui, weight: 800, color: 'rgba(255,255,255,.45)', spacing: 1 });
  } });
