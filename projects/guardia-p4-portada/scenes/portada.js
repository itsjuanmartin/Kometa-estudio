// portada.js — LA GUARDIA DE NOCHE · portada de la Parte 4 · FINAL (tu hermana en el hueco 13 del círculo de maniquíes).
import { registerShot, text, FONTS } from '/engine/core.js';
import * as L from '/series/la-circular/metro.js';
import * as G from '/series/la-guardia-de-noche/mall.js';
import * as B from '/series/la-guardia-de-noche/bodega.js';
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

const CIRC = [0, 1.7], R = 1.45, N = 13; const slot = (i, r = R) => { const a = Math.PI + i * Math.PI * 2 / N; return [CIRC[0] + Math.sin(a) * r, CIRC[1] + Math.cos(a) * r, a + Math.PI]; };
registerShot('cover', { kind: '3d',
  init(K) { G.use(K); const S = G.world({ sets: ['store'], exposure: 1.25, ambient: 0.5, light: 1.0 }); S.ram.visible = false; const { THREE } = K; const u = S.store.userData; u.m13.visible = false;
    u.mqs.forEach((mq, i) => { const [x, z, ry] = slot(i + 1); mq.position.set(x, 0, z); mq.rotation.set(0, ry, 0); mq.arms.forEach(A => { A.sh.rotation.x = -0.1; A.el.rotation.x = -0.2; }); mq.neck.rotation.y = 0; });
    const [x0, z0, r0] = slot(0); const sis = L.person({ top: '#6b2f3e', legs: '#22252e', hair: 'long', hairColor: '#2b1b14', skin: '#d6a688', shoes: '#111' }); sis.position.set(...G.at('store', x0, 0, z0)); sis.rotation.y = r0; S.stage.add(sis); S.sis = sis;
    S.enc.visible = true; const [ex, ez] = slot(0, R + 0.7); S.enc.position.set(...G.at('store', ex + 0.35, 0, ez)); S.enc.rotation.y = 0; S.enc.faceLight.intensity = 2.4;
    const sp = new THREE.SpotLight('#ffe9c4', 14, 7, 0.45, 0.5, 1.3); sp.position.set(...G.at('store', x0, 3.0, z0 + 0.6)); sp.target.position.set(...G.at('store', x0, 0, z0)); S.stage.add(sp, sp.target);
    const fl = new THREE.PointLight('#ffd9b8', 0.9, 4.5, 1.4); fl.position.set(0.3, 0.2, 0.2); S.stage.camera.add(fl); return S; },
  draw(S) { G.cam(S, 40, G.at('store', 0.1, 2.35, 4.6), G.at('store', 0, 1.25, 0.2)); },
  overlay(g, t, info, S) {
    L.look(g, 0, { vig: 0.6, grain: 0.05 });
    const tg = g.createLinearGradient(0, 0, 0, 760); tg.addColorStop(0, 'rgba(0,0,0,.85)'); tg.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = tg; g.fillRect(0, 0, W, 760);
    const bg = g.createLinearGradient(0, H - 760, 0, H); bg.addColorStop(0, 'rgba(0,0,0,0)'); bg.addColorStop(1, 'rgba(0,0,0,.9)'); g.fillStyle = bg; g.fillRect(0, H - 760, W, 760);
    tape(g, 'PARTE 4 · FINAL', 330, 140, -0.06, { w: 560, size: 56 });
    priceTag(g, W / 2 + 30, 320, -0.04);
    const p = new S.stage.camera.position.constructor(); S.sis.head.getWorldPosition(p); const [x, y] = L.toScreen(S.stage.camera, p.x, p.y - 0.35, p.z); L.redCircle(g, 1, x, y, 200);
    text(g, 'SOLO UNO SALE', W / 2, H - 250, { size: 70, font: FONTS.ui, weight: 900, color: '#fff', spacing: 2, stroke: 10, strokeColor: 'rgba(0,0,0,.6)' });
    text(g, 'A LAS CINCO.', W / 2, H - 160, { size: 70, font: FONTS.ui, weight: 900, color: '#ff3b47', spacing: 2, stroke: 10, strokeColor: 'rgba(0,0,0,.6)' });
    text(g, '@Archivo.Oscuro.lat', W / 2, H - 70, { size: 30, font: FONTS.ui, weight: 800, color: 'rgba(255,255,255,.45)', spacing: 1 });
  } });
