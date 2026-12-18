// Portada de LA CIRCULAR · Parte 1 — todo dentro del recorte 3:4 de la cuadrícula de IG (y 300–1500) y del ancho seguro.
import { E, registerShot, text, FONTS } from '/engine/core.js';
import * as L from '/series/la-circular/metro.js';
import * as Z from '/series/safe.js';
const { W, H } = L;
registerShot('s01', { kind: '3d',
  init(K) { L.use(K); const S = L.world({ exposure: 0.95 }); S.cars[1].set(1); S.cars[2].set(0); S.rev.visible = true; S.rev.position.set(0.05, 0, -13.4); S.rev.neck.rotation.x = 0.3; S.rev.head.rotation.z = 0.25; S.rev.faceLight.intensity = 1.1; return S; },
  draw(S, t) { S.cars[0].set(1, 1); S.tun.update(2, 42); S.dust.update(1); const c = S.stage.camera; c.fov = 27; c.updateProjectionMatrix(); c.position.set(0.85, 1.3, -9.9); c.lookAt(0.0, 2.3, -13.4); },
  overlay(g) { const top = g.createLinearGradient(0, 0, 0, 900); top.addColorStop(0, 'rgba(0,0,0,.85)'); top.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = top; g.fillRect(0, 0, W, 900);
    const bot = g.createLinearGradient(0, 1150, 0, H); bot.addColorStop(0, 'rgba(0,0,0,0)'); bot.addColorStop(1, 'rgba(0,0,0,.9)'); g.fillStyle = bot; g.fillRect(0, 1150, W, H - 1150);
    L.look(g, 0, { vig: 0.6, grain: 0.05 });
    L.led(g, 'PARTE 1', W / 2, 470, { px: 12 });
    Z.fit(g, 0.74, () => L.sign(g, W / 2, 700), 700);
    text(g, 'ÚLTIMO TREN · 01:34', W / 2, 850, { size: 44, font: FONTS.ui, weight: 900, color: '#fff', spacing: 6 });
    g.save(); g.fillStyle = 'rgba(200,16,46,.94)'; g.beginPath(); g.roundRect(W / 2 - 350, 1310, 700, 170, 18); g.fill(); g.restore();
    text(g, 'LE QUEDAN 3 ASIENTOS', W / 2, 1362, { size: 48, font: FONTS.ui, weight: 900, color: '#fff', spacing: 0 });
    text(g, 'PARA LLEGAR A TI.', W / 2, 1430, { size: 48, font: FONTS.ui, weight: 900, color: '#fff', spacing: 0 });
    Z.watermark(g, '@Archivo.Oscuro.lat', { y: 1525 }); } });
