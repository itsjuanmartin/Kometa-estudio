// Anillos del día por cuenta (YSTT o Kometa), al estilo Apple Watch. Un trabajo programado escribe data.json cada mañana;
// lo que marcas en el widget cuenta al momento.
const settingsOf = ctx => ctx.settings ?? Object.fromEntries(Object.entries(widget.settings).map(([key, s]) => [key, s.default]));
const FULL = { maxWidth: "infinity", maxHeight: "infinity" };
const LEFT = { textAlign: "leading", maxWidth: "infinity", frameAlign: "leading" };
const DAY = 86400000, OLD = 2 * DAY + 3600000;
const THEMES = {
  YSTT: { ground: "#0A1030", ink: "#F2F5FF", gray: "#F2F5FFB8", muted: "#F2F5FF8C", late: "#FF8A80",
    rings: [["Publicaciones", "film-strip", "#3DDCFF"], ["Loops", "repeat", "#A493FF"], ["Historias", "circle-dashed", "#FF74B4"]] },
  Kometa: { ground: "#100D08", ink: "#F7EEDC", gray: "#F7EEDCB8", muted: "#F7EEDC8C", late: "#FF8A80",
    rings: [["Publicaciones", "film-strip", "#F5B841"], ["Loops", "repeat", "#FF8C52"], ["Historias", "circle-dashed", "#F3E2B8"]], sales: "#6BE39A" },
};
const ymd = (ms, zone) => new Intl.DateTimeFormat("en-CA", { timeZone: zone, year: "numeric", month: "2-digit", day: "2-digit" }).format(new Date(ms));
const midnights = (now, n = 3) => Array.from({ length: n }, (_, i) => { const d = new Date(now); return { at: new Date(d.getFullYear(), d.getMonth(), d.getDate() + i + 1).getTime() + 1000, state: {} }; });
const MONTHS = ["ene.", "feb.", "mar.", "abr.", "may.", "jun.", "jul.", "ago.", "sept.", "oct.", "nov.", "dic."];
const WD = ["D", "L", "M", "X", "J", "V", "S"];
const str = v => (typeof v === "string" ? v.trim() : "");
const num = v => (typeof v === "number" && isFinite(v) ? v : 0);

// Lo que se ve de la cuenta elegida: anillos, filas y lo que falta.
function view(ctx) {
  const s = ctx.state, acc = settingsOf(ctx).option === "Kometa" ? "Kometa" : "YSTT", th = THEMES[acc];
  const today = ymd(ctx.now, ctx.timeZone), day = s.day || today;
  const items = s.items.filter(i => i.ch === acc).map(i => {
    const o = s.mk[day + "|" + i.id], full = i.nt > 0 && i.nd >= i.nt;
    const done = o === undefined ? full : o, p = o === undefined ? (i.nt ? i.nd / i.nt : 0) : (o ? 1 : 0);
    return { ...i, done, p };
  });
  const st = s.stories.find(x => x.ch === acc) || { done: 0, total: 2 };
  const sDone = Math.min(st.total, s.sk[day + "|" + acc] ?? st.done);
  const part = k => { const l = items.filter(i => i.kind === k); return { n: l.length, d: l.filter(i => i.done).length, p: l.length ? l.reduce((a, i) => a + i.p, 0) / l.length : 0 }; };
  const posts = part("post"), loops = part("loop"), stories = { n: st.total, d: sDone, p: st.total ? sDone / st.total : 0 };
  const stRows = Array.from({ length: st.total }, (_, k) => ({ id: "st" + k, story: k, title: "Historia " + (k + 1), done: k < sDone, kind: "story" }));
  const rows = [...items, ...stRows];
  const left = [[posts.n - posts.d, "publicación", "publicaciones"], [loops.n - loops.d, "loop", "loops"], [stories.n - stories.d, "historia", "historias"]].filter(x => x[0] > 0);
  const month = today.slice(0, 7), sales = num(s.sales[month]);
  return { acc, th, today, day, isToday: day === today, parts: [posts, loops, stories], rows, left, open: left.reduce((a, x) => a + x[0], 0),
    sales, monthWord: MONTHS[+today.slice(5, 7) - 1], old: s.at && ctx.now - s.at > OLD, week: s.week.filter(w => w.ch === acc) };
}
const leftWords = v => v.left.map(([n, a, b]) => n + " " + (n === 1 ? a : b)).join(" · ");

// Un anillo: la pista tenue y el arco de color.
const ring = (d, lw, color, p) => ZStack({ width: d, height: d },
  Circle({ stroke: { color, opacity: 0.22 }, lineWidth: lw, width: d - lw, height: d - lw }),
  Circle({ trim: [0, Math.max(0.001, Math.min(1, p))], stroke: color, lineWidth: lw, lineCap: "round", rotation: -90, width: d - lw, height: d - lw, hidden: p <= 0 }));
const rings = (v, d, label = true) => {
  const lw = Math.max(5, Math.round(d * 0.12)), gap = Math.max(2, Math.round(lw * 0.25));
  return ZStack({ width: d, height: d, accentable: true, label: label ? "Anillos del día" : undefined },
    ...v.parts.map((x, i) => ring(d - i * 2 * (lw + gap), lw, v.th.rings[i][2], x.n ? x.p : 0)));
};
const T = (v, s, font, weight, o = {}) => Text(String(s), { font, weight, color: v.th.ink, lineLimit: 1, ...o });
const value = x => x.n ? x.d + " de " + x.n : "—";

// Al lado de los anillos: lo que falta en grande y una línea de color por anillo (Kometa suma las ventas).
const line = (v, label, val, color, h, extra) => HStack({ spacing: 6, height: h, ...LEFT },
  T(v, label, 15, "semibold", { color, maxWidth: "infinity", frameAlign: "leading" }),
  T(v, val, 15, "semibold", { color, monospacedDigit: true, contentTransition: "numericText" }), ...(extra || []));
const legend = v => VStack({ align: "leading", spacing: 0, ...LEFT },
  T(v, head(v), 28, "bold", { minScale: 0.7, height: 34, ...LEFT }),
  ...v.parts.map((x, i) => line(v, v.th.rings[i][0], value(x), v.th.rings[i][2], 18)),
  null);

// Una fila: hora (o fecha si va atrasada), título y el círculo para marcarla. En pequeño, la hora y el tipo; en mediano, el título.
// En Kometa la primera fila son las ventas del mes, con − y +.
const KIND = { post: 0, loop: 1, story: 2 }, KW = { post: "Post", loop: "Loop", story: "Historia" };
const when = r => r.kind === "story" ? "IG" : r.late ? r.day.slice(8, 10) + "/" + r.day.slice(5, 7) : r.time;
const row = (v, r, h, mode) => {
  if (r.kind === "sale") return HStack({ spacing: 4, height: h, ...LEFT },
    Icon("currency-eur", { font: 15, color: v.th.sales, width: 20 }),
    T(v, mode === "short" ? String(v.sales) : "Ventas " + v.monthWord + ": " + v.sales, 13, "semibold", { color: v.th.sales, monospacedDigit: true, contentTransition: "numericText", ...LEFT }),
    Button({ action: "sale", args: { by: -1 }, hidden: v.sales <= 0 }, Icon("minus", { font: 15, color: v.th.gray, width: 32, height: 32, label: "Quitar una venta" })),
    Button({ action: "sale", args: { by: 1 } }, Icon("plus", { font: 15, weight: "bold", color: v.th.sales, width: 32, height: 32, label: "Sumar una venta" })));
  const c = r.done ? v.th.muted : r.late ? v.th.late : v.th.rings[KIND[r.kind]][2];
  return HStack({ spacing: 10, height: h, ...LEFT },
    mode === "short" ? Icon(v.th.rings[KIND[r.kind]][1], { font: 15, color: c, width: 18 }) : null,
    mode === "short" ? T(v, r.kind === "story" ? "IG " + (r.story + 1) : when(r), 13, "semibold", { color: c, monospacedDigit: true, ...LEFT }) : null,
    mode === "full" ? T(v, when(r), 13, "semibold", { width: 44, color: c, monospacedDigit: true, textAlign: "leading", frameAlign: "leading", lineLimit: 2 }) : null,
    mode !== "short" ? T(v, r.kind === "story" ? KW.story + " " + (r.story + 1) : r.title, 13, "semibold", { lineLimit: 2, color: r.done ? v.th.muted : v.th.ink, ...LEFT }) : null,
    Button({ action: r.kind === "story" ? "story" : "toggle", args: r.kind === "story" ? { i: r.story } : { id: r.id }, width: 32, height: 32, layoutPriority: 1 },
      Icon(r.done ? "check-circle" : "circle", { font: 20, style: r.done ? "fill" : undefined, color: r.done ? v.th.rings[KIND[r.kind]][2] : v.th.gray, width: 32, height: 32,
        label: r.done ? "Publicado" : "Por publicar" })));
};
const head = v => !v.isToday ? "Ayer" : v.open ? "Falta " + v.open : "Todo listo";
const list = (v, rh, mode, title, hh = 28) => List({ id: "hoy", spacing: 0 },
  Header({ height: hh }, title || T(v, "Hoy", 15, "semibold", { minScale: 0.8, maxWidth: "infinity", frameAlign: "leading" })),
  [...(v.acc === "Kometa" ? [{ id: "sale", kind: "sale" }] : []), ...v.rows].map(r => row(v, r, rh, mode)));
const age = (v, ctx) => v.old ? Text({ date: ctx.state.at, style: "relative", font: 13, color: v.th.muted, lineLimit: 1 }) : null;

// Semana: 7 anillos pequeños (solo en iPad).
const week = (v, w) => HStack({ spacing: 0, ...LEFT }, ...v.week.slice(-7).map(x => VStack({ spacing: 4, width: w / 7 },
  rings({ th: v.th, parts: [x.p, x.l, x.s].map(p => ({ n: p < 0 ? 0 : 1, d: 0, p: Math.max(0, p) })) }, 34, false),
  T(v, WD[new Date(x.day + "T12:00:00Z").getUTCDay()], 13, x.day === v.today ? "bold" : "regular", { color: x.day === v.today ? v.th.ink : v.th.muted }))));

widget = {
  layout: 2,
  settings: { option: { title: "Cuenta", type: "list", choices: ["YSTT", "Kometa"], default: "YSTT" } },
  initialState: { at: 0, day: "", items: [], stories: [], week: [], mk: {}, sk: {}, sales: {} },
  refreshMinutes: 60,
  async load(ctx) {
    const d = storage.get("data", null), s = ctx.state;
    if (!d || typeof d !== "object") return;
    const at = Date.parse(d.at);
    s.at = isNaN(at) ? 0 : at;
    s.day = /^\d{4}-\d{2}-\d{2}$/.test(str(d.day)) ? d.day : "";
    s.items = (Array.isArray(d.items) ? d.items : []).filter(i => i && typeof i === "object" && str(i.id)).slice(0, 16).map(i => ({
      id: str(i.id), ch: str(i.ch), day: str(i.day), time: str(i.time), kind: i.kind === "loop" ? "loop" : "post",
      title: str(i.title) || "Sin título", nt: num(i.nt), nd: num(i.nd), late: !!i.late }));
    s.stories = (Array.isArray(d.stories) ? d.stories : []).filter(x => x && typeof x === "object").map(x => ({ ch: str(x.ch), done: num(x.done), total: Math.max(0, Math.min(4, num(x.total))) }));
    s.week = (Array.isArray(d.week) ? d.week : []).filter(x => x && typeof x === "object" && str(x.day)).map(x => ({ ch: str(x.ch), day: str(x.day), p: num(x.p), l: num(x.l), s: num(x.s) }));
    for (const k of ["mk", "sk"]) for (const key of Object.keys(s[k])) if (!key.startsWith(s.day + "|")) delete s[k][key];
  },
  timeline(ctx) { return [...midnights(ctx.now, 3), { at: ctx.state.at + OLD, state: {} }].filter(e => e.at > ctx.now).sort((a, b) => a.at - b.at); },
  actions: {
    async toggle(ctx, args) {
      const s = ctx.state, v = view(ctx), it = v.rows.find(r => r.id === args?.id);
      if (it) s.mk[v.day + "|" + it.id] = !it.done;
    },
    async story(ctx, args) {
      const s = ctx.state, v = view(ctx), i = num(args?.i), d = v.parts[2].d;
      s.sk[v.day + "|" + v.acc] = i < d ? i : i + 1;
    },
    async sale(ctx, args) {
      const s = ctx.state, m = ymd(ctx.now, ctx.timeZone).slice(0, 7);
      s.sales[m] = Math.max(0, num(s.sales[m]) + (args?.by < 0 ? -1 : 1));
    },
  },
  render(ctx) {
    const v = view(ctx), f = ctx.family, W = ctx.width - 40, H = ctx.height - 40;
    const root = { containerBackground: v.th.ground, color: v.th.ink, tint: v.th.rings[0][2], padding: 4, ...FULL };
    if (!ctx.state.at && !ctx.state.items.length) return (f === "small" ? VStack : HStack)({ ...root, spacing: 12 },
      rings(v, f === "small" ? 56 : 90, false), VStack({ align: "leading", spacing: 2, ...LEFT }, T(v, "Sin datos", 17, "semibold"), T(v, "Por la mañana", 13, "regular", { color: v.th.gray })));
    if (f === "small") return VStack({ ...root }, list(v, Math.floor((H - 50) / 2), "short", HStack({ spacing: 8, maxWidth: "infinity", frameAlign: "leading" }, rings(v, 44),
      VStack({ align: "leading", spacing: 0 }, T(v, String(v.open), 28, "bold", { contentTransition: "numericText", accentable: true }))), 50),
      v.old ? HStack({ height: 16, ...LEFT }, age(v, ctx)) : null);
    if (f === "medium") return HStack({ ...root, spacing: 14 }, VStack({ spacing: 6, width: 84 }, rings(v, 84), v.old ? age(v, ctx) : T(v, v.acc, 13, "semibold", { color: v.th.gray })),
      VStack({ ...LEFT, maxHeight: "infinity" }, list(v, Math.floor((H - 28) / 2), "title", T(v, head(v), 15, "bold", { minScale: 0.8, maxWidth: "infinity", frameAlign: "leading" }))));
    const dr = 88, wk = f === "extraLarge" ? 64 : 0;
    const hero = HStack({ spacing: 16, height: dr, ...LEFT }, rings(v, dr), VStack({ align: "leading", spacing: 0, ...LEFT }, legend(v)));
    const fit = listH => { const n = Math.max(1, Math.floor((listH - 28) / 48)); return Math.floor((listH - 28) / n); };
    const meta = v.old ? HStack({ height: 16, ...LEFT }, age(v, ctx)) : null;
    if (f === "extraWide") return HStack({ ...root, spacing: 24, align: "top" },
      VStack({ spacing: 16, width: 330 }, hero, meta, week(v, 330)), VStack({ ...LEFT, maxHeight: "infinity" }, list(v, fit(H), "full")));
    return VStack({ ...root, spacing: 8 }, hero, meta, wk ? HStack({ height: wk, ...LEFT }, week(v, W)) : null, list(v, fit(H - dr - 8 - (wk ? wk + 8 : 0) - (v.old ? 24 : 0)), "full"));
  },
  lockScreen: {
    circular: ctx => rings(view(ctx), 56),
    rectangular: ctx => { const v = view(ctx); return VStack({ align: "leading", spacing: 0, ...LEFT },
      Text(v.acc + (v.isToday ? " · hoy" : " · ayer"), { font: 15, weight: "bold", lineLimit: 1 }),
      Text(v.open ? "Falta: " + leftWords(v) : "Todo publicado", { font: 13, lineLimit: 2, ...LEFT })); },
    inline: ctx => { const v = view(ctx); return Text(v.open ? v.acc + ": faltan " + v.open : v.acc + ": todo publicado"); },
  },
};
