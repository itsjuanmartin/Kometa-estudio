// Publicaciones pendientes del Centro de Canales. Un trabajo programado escribe data.json cada mañana.
const settingsOf = ctx => ctx.settings ?? Object.fromEntries(Object.entries(widget.settings).map(([key, s]) => [key, s.default]));
const FULL = { maxWidth: "infinity", maxHeight: "infinity" };
const system = ({ ground = { light: "#FFFFFF", dark: "#1F1F1F" }, well = { light: "#F4F4F4", dark: "#2C2C2C" }, ink = { light: "#1A1A1A", dark: "#EFEFEF" }, gray = { light: "#1A1A1AB3", dark: "#EFEFEFB3" }, accent = ink, muted = { light: "#1A1A1A9E", dark: "#EFEFEF8C" } } = {}) => {
  const t = (s, font, weight, o = {}) => Text(String(s), { font, weight, color: ink, lineLimit: 1, ...o });
  return { ground, well, ink, gray, accent, muted, t, second: (s, font = 15, o = {}) => t(s, font, "regular", { color: gray, ...o }),
    round: (icon, label, action, args, o) => Button({ action, args, hidden: o?.hidden }, Icon(icon, { label, font: 17, color: gray, width: 32, height: 32, ...o, hidden: undefined })),
    hero: (label, value, font = 34, o = {}) => VStack({ align: "leading", spacing: 2 }, t(label, 15, "regular", { color: gray }), t(value, font, "bold", { contentTransition: "numericText", accentable: true, ...o })),
    root: { containerBackground: { linear: [ground, ground] }, tint: accent, color: ink, lineGap: 3, padding: 4, ...FULL } }; };
const P = (light, dark) => ({ light, dark });
const GOLD = P("#8A5A00", "#FFC24A");
const { t, second, gray, muted, well, root } = system({ ground: P("#FFFFFF", "#151412"), well: P("#F3EFE6", "#26231E"), ink: P("#1C1A16", "#F2EEE6"), gray: P("#1C1A16B3", "#F2EEE6B3"), muted: P("#1C1A169E", "#F2EEE68C"), accent: GOLD });
const HOME = "https://claude.ai/artifact/GGoMm6EWXYMFBZvhTfRnWx";
const DAY = 86400000, WAIT = DAY, OLD = 2 * WAIT + 3600000, LEFT = { textAlign: "leading", maxWidth: "infinity", frameAlign: "leading" };
const dayAt = (year, month, day) => Date.UTC(year, month - 1, day) / DAY;
const FORMATS = new Map(), formatOf = (locale, options) => { const key = locale + JSON.stringify(options); if (!FORMATS.has(key)) FORMATS.set(key, new Intl.DateTimeFormat(locale, options)); return FORMATS.get(key); };
const dayOf = (when, zone) => {
  if (typeof when === "string" && /^\d{4}-\d{2}-\d{2}([T ][\d:.]+)?$/.test(when)) return dayAt(+when.slice(0, 4), +when.slice(5, 7), +when.slice(8, 10));
  if (typeof when === "number" && Math.abs(when) < 1e7) return when;
  const date = new Date(typeof when === "number" && when >= 1e9 && when < 4e9 ? when * 1000 : when ?? NaN), p = {};
  if (isNaN(date)) return NaN;
  for (const { type, value } of formatOf("en-US", { timeZone: zone, year: "numeric", month: "numeric", day: "numeric" }).formatToParts(date)) p[type] = +value;
  return dayAt(p.year, p.month, p.day);
};
const sayDay = (day, locale, options = { weekday: "short", month: "short", day: "numeric" }) => formatOf(locale, { ...options, timeZone: "UTC" }).format(new Date(day * DAY));
const daysFrom = (first, n) => Array.from({ length: n }, (_, i) => first + i);
const midnights = (now, n = 3) => Array.from({ length: n }, (_, i) => { const d = new Date(now); return { at: new Date(d.getFullYear(), d.getMonth(), d.getDate() + i + 1).getTime() + 1000, state: {} }; });
const text = v => (typeof v === "string" ? v.trim() : "");
const ES = "es-ES";

// Qué se ve: las pendientes (sin las que marcaste), de hoy y atrasadas primero.
function view(ctx) {
  const s = ctx.state, today = dayOf(ctx.now, ctx.timeZone), { option } = settingsOf(ctx);
  const all = s.items.filter(i => option === "Todos" || i.ch === option).map(i => ({ ...i, d: dayOf(i.day, ctx.timeZone), done: !!s.done[i.id] }))
    .filter(i => !isNaN(i.d) && i.d >= today - 7);
  const late = all.filter(i => i.d < today), rest = all.filter(i => i.d >= today);
  const rows = [...late, ...rest];
  const now = rows.filter(i => i.d <= today && !i.done);
  const next = rows.find(i => !i.done && i.d >= today) || rows.find(i => !i.done);
  return { today, rows, now, late: late.filter(i => !i.done).length, next, open: rows.filter(i => !i.done).length };
}
const countWord = n => n === 1 ? "1 vídeo" : n + " vídeos";

const tick = i => Button({ action: "toggle", args: { id: i.id } },
  Icon(i.done ? "check-circle" : "circle", { font: 20, style: i.done ? "fill" : undefined, color: i.done ? GOLD : gray, width: 32, height: 32, label: i.done ? "Subido" : "Por subir" }));
const RED = P("#B3261E", "#FF8A80");
const dayWord = (i, today) => i.d < today ? "Atrasado" : i.d === today ? "Hoy" : i.d === today + 1 ? "Mañana" : sayDay(i.d, ES, { weekday: "short", day: "numeric" });
// Una fila: a la izquierda la hora y el día; el título (toca para abrir el Home); el círculo para marcar subido.
const row = (i, today, h, meta) => HStack({ spacing: 12, height: h, ...LEFT },
  VStack({ align: "leading", spacing: 6, width: 64 },
    t(i.time, 13, "semibold", { color: i.done ? muted : (i.d < today ? RED : GOLD), monospacedDigit: true }),
    t(dayWord(i, today), 13, "regular", { color: i.d < today && !i.done ? RED : muted, lineLimit: 1, minScale: 0.8 })),
  VStack({ align: "leading", spacing: 2, ...LEFT },
    t(i.title, 13, "semibold", { lineLimit: 2, color: i.done ? muted : undefined, ...LEFT }),
    meta ? second(i.ch + " · " + i.nets, 13, { color: muted, ...LEFT }) : null),
  tick(i));

widget = {
  layout: 2,
  settings: { option: { title: "Canal", type: "list", choices: ["Todos", "YSTT", "Kometa"], default: "Todos" } },
  initialState: { at: 0, items: [], done: {} }, refreshMinutes: 60,
  async load(ctx) {
    const d = storage.get("data", null), at = d && typeof d.at === "string" ? Date.parse(d.at) : NaN;
    ctx.state.at = isNaN(at) ? 0 : at;
    ctx.state.items = (d && Array.isArray(d.items) ? d.items : []).filter(i => i && text(i.id) && text(i.title) && text(i.day)).slice(0, 20)
      .map(i => ({ id: text(i.id), day: text(i.day), time: text(i.time), ch: text(i.ch), title: text(i.title), nets: text(i.nets) }));
    const keep = {}; for (const i of ctx.state.items) if (ctx.state.done[i.id]) keep[i.id] = true;
    ctx.state.done = keep;
  },
  actions: {
    async reset(ctx) { ctx.state.done = {}; },
    async toggle(ctx, args) { const id = args?.id; if (!id) return; if (ctx.state.done[id]) delete ctx.state.done[id]; else ctx.state.done[id] = true; },
  },
  timeline(ctx) { return [...midnights(ctx.now, 3), { at: ctx.state.at + Math.max(OLD, DAY), state: {} }].filter(e => e.at > ctx.now).sort((a, b) => a.at - b.at); },
  render(ctx) {
    const f = ctx.family, H = ctx.height, s = ctx.state, v = view(ctx), small = f === "small", tall = f === "large" || f === "extraLarge" || f === "extraWide", xl = f === "extraLarge";
    const base = { ...root, spacing: 0, align: "leading" };
    const old = s.at > 0 && ctx.now - s.at >= OLD;
    const head = n => n === 0 ? (v.open ? "Nada para hoy" : "Todo subido") : countWord(n) + " para hoy";
    // Sin datos o sin nada pendiente.
    if (!v.rows.length || !v.open) {
      const big = !s.at ? "Aún sin datos" : "Todo subido", note = !s.at ? "Llegan mañana" : "Nada pendiente", undo = v.rows.length > 0;
      return VStack({ ...base, padding: { horizontal: 4, bottom: 4 } },
        Icon(s.at ? "check-circle" : "calendar", { font: tall ? 64 : small ? 40 : 44, style: "duotone", color: GOLD, fill: well, label: big }), Spacer(),
        t(big, tall ? 28 : small ? 17 : 20, "bold", { ...LEFT }), undo ? Button({ action: "reset", padding: { top: 8 } }, HStack({ spacing: 6, height: 32, padding: { horizontal: 12 }, border: { color: { color: P("#1C1A16", "#F2EEE6"), opacity: 0.2 }, width: 1 }, cornerRadius: 16 }, small ? null : Icon("arrow-counter-clockwise", { font: 17, color: P("#1C1A16", "#F2EEE6") }), t("Deshacer", 15, "semibold"))) : old ? Text({ date: s.at, style: "relative", font: 15, color: gray, lineLimit: 1, ...LEFT }) : second(note, 15, { ...LEFT, padding: { top: 4 } }));
    }
    const header = Header({ height: 32 }, t(small ? (old ? "Al " + sayDay(dayOf(s.at, ctx.timeZone), ES, { day: "numeric", month: "numeric" }) : v.now.length ? v.now.length + " hoy" : "Próximos") : head(v.now.length), 17, small ? "bold" : "semibold", { minScale: 0.8, ...LEFT }));
    const meta = old ? HStack({ spacing: 4, height: 18, ...LEFT }, second("Datos de", small ? 13 : 15), Text({ date: s.at, style: "relative", font: small ? 13 : 15, color: gray, lineLimit: 1, ...LEFT })) : null;
    if (small) {
      const h = H - 68;
      const one = i => VStack({ spacing: 0, height: h, ...LEFT },
        t(i.title, 13, "semibold", { lineLimit: 4, color: i.done ? muted : undefined, ...LEFT, frameAlign: "topLeading" }),
        Spacer({ minLength: 0 }),
        HStack({ spacing: 4, ...LEFT }, t(i.d === v.today ? i.time : dayWord(i, v.today), 13, "semibold", { color: i.done ? muted : (i.d < v.today ? RED : GOLD), ...LEFT }), tick(i)));
      return VStack({ ...base, padding: { horizontal: 4, bottom: 4 } }, List({ id: "pend", spacing: 0 }, header, v.rows.map(one)));
    }
    if (!tall) {
      const h = (H - (old ? 86 : 68)) / 2;
      return VStack({ ...base, padding: { horizontal: 4, bottom: 4 } }, meta, List({ id: "pend", spacing: 0 }, header, v.rows.map(i => row(i, v.today, h, false))));
    }
    const wide = f === "extraWide", heroH = 84, nx = v.next;
    const hero = HStack({ spacing: 16, height: heroH, ...LEFT },
      VStack({ align: "leading", spacing: 2, ...LEFT },
        t("Por subir hoy", 15, "regular", { color: gray }),
        t(countWord(v.now.length), 34, "bold", { contentTransition: "numericText", accentable: true }),
        nx ? t("Siguiente: " + nx.time + " " + dayWord(nx, v.today).toLowerCase(), 15, "regular", { color: gray, ...LEFT }) : null),
      Icon("calendar-check", { font: 56, style: "duotone", color: GOLD, fill: well, label: "Calendario" }));
    const week = daysFrom(v.today, 7).map(d => ({ d, n: v.rows.filter(i => i.d === d && !i.done).length }));
    const top = Math.max(1, ...week.map(w => w.n));
    const bars = (xl || wide) ? VStack({ align: "leading", spacing: 6, height: 120, ...LEFT },
      t("Próximos 7 días", 15, "semibold"),
      HStack({ spacing: 8, align: "bottom", height: 64, ...LEFT }, week.map((w, k) => ZStack({ align: "bottom", height: 64, maxWidth: "infinity" },
        Capsule({ fill: w.n ? (k === 0 ? GOLD : { color: GOLD, opacity: 0.45 }) : { color: P("#1C1A16", "#F2EEE6"), opacity: 0.18 }, width: 18, height: Math.max(8, 64 * w.n / top) })))),
      HStack({ spacing: 8, ...LEFT }, week.map(w => t((w.n ? w.n + " " : "") + sayDay(w.d, ES, { weekday: "narrow" }), 13, "regular", { color: gray, maxWidth: "infinity", textAlign: "center" })))) : null;
    const listH = H - 40 - (wide ? 0 : heroH + 8 + (old ? 18 : 0)) - (xl ? 136 : 0);
    const n = Math.max(1, Math.floor((listH - 32) / 48)), rh = (listH - 32) / n;
    const list = List({ id: "pend", spacing: 0 }, Header({ height: 32 }, t("Pendientes", 17, "semibold", { minScale: 0.8, ...LEFT })), v.rows.map(i => row(i, v.today, rh, false)));
    if (wide) return HStack({ ...root, spacing: 32, align: "top", padding: { horizontal: 4, bottom: 4 } },
      VStack({ align: "leading", spacing: 16, ...FULL, frameAlign: "topLeading" }, hero, meta, Spacer({ minLength: 0 }), bars),
      VStack({ align: "leading", spacing: 0, ...FULL }, list));
    return VStack({ ...base, padding: { horizontal: 4, bottom: 4 } }, hero, meta, Spacer({ minLength: 8, maxHeight: 8 }), list, xl ? Spacer({ minLength: 16, maxHeight: 16 }) : null, bars);
  },
  extraWide: ctx => widget.render(ctx),
  lockScreen: {
    circular: ctx => { const v = view(ctx); return VStack({ spacing: 0 }, Text("hoy", { font: 13, color: "secondary" }), Text(String(v.now.length), { font: 28, weight: "bold", lineLimit: 1, minScale: 0.6 })); },
    rectangular: ctx => { const v = view(ctx), nx = v.next; return VStack({ align: "leading", spacing: 0, maxWidth: "infinity", frameAlign: "leading" },
      Text("Por subir hoy", { font: 15, weight: "semibold", lineLimit: 1 }),
      Text(countWord(v.now.length), { font: 15, lineLimit: 1 }),
      Text(nx ? "Sig. " + nx.time + " · " + nx.ch : "Nada pendiente", { font: 15, color: "secondary", lineLimit: 1 })); },
    inline: ctx => { const v = view(ctx); return Text(v.now.length ? countWord(v.now.length) + " por subir" : "Nada por subir hoy"); },
  },
};
