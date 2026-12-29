export const $ = (s, node = document) => node.querySelector(s);
export const $$ = (s, node = document) => [...node.querySelectorAll(s)];
export const esc = (x) =>
  String(x ?? "").replace(
    /[&<>"']/g,
    (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        c
      ],
  );
const shapes = {
  sun: '<circle cx="12" cy="12" r="5"/><path d="M12 2v2m7.1.9-1.5 1.5M22 12h-2m-.9 7.1-1.5-1.5M12 22v-2m-7.1-.9 1.5-1.5M2 12h2m.9-7.1 1.5 1.5"/>',
  leaf: '<path d="M12 21c-6-5-6-11 0-18 6 7 6 13 0 18ZM7.5 12C6 10 4 9 2 9c0 7 3 11 10 12 7-1 10-5 10-12-2 0-4 1-5.5 3"/>',
  book: '<path d="M12 6C9 4 6 3 2 4v15c4-1 7 0 10 2 3-2 6-3 10-2V4c-4-1-7 0-10 2v15M5 8l4 1m-4 3 4 1"/>',
  compass:
    '<circle cx="12" cy="12" r="9.2"/><path d="m16.3 7.7-2.5 6.1-6.1 2.5 2.5-6.1ZM12 1v2m0 18v2M1 12h2m18 0h2"/>',
  calendar:
    '<rect x="3" y="5" width="18" height="16" rx="3"/><path d="M7 3v4m10-4v4M3 10h18m-13 4h1m3 0h1m3 0h1m-9 3.5h1m3 0h1"/>',
  shield:
    '<path d="m12 2 8 3v6c0 5-3.5 8.5-8 11-4.5-2.5-8-6-8-11V5ZM8.5 11l2.5 2.5 5-5"/>',
  lock: '<rect x="4" y="10" width="16" height="11" rx="3"/><path d="M7 10V7a5 5 0 0 1 10 0v3m-5 4v3"/>',
  arrow: '<path d="M3 12h17M14 6l6 6-6 6"/>',
  back: '<path d="M21 12H4m6-6-6 6 6 6"/>',
  right: '<path d="m9 5 7 7-7 7"/>',
  left: '<path d="m15 5-7 7 7 7"/>',
  return: '<path d="M8 4 3 9l5 5M3 9h11a6 6 0 1 1 0 12h-3"/>',
  edit: '<path d="M14 5H6a3 3 0 0 0-3 3v10a3 3 0 0 0 3 3h10a3 3 0 0 0 3-3v-6M10 11 18 3a2 2 0 0 1 3 3l-8 8-4 1Z"/>',
  refresh:
    '<path d="M21 10a9 9 0 0 0-16-4L3 9m0-6v6h6M3 14a9 9 0 0 0 16 4l2-3m0 6v-6h-6"/>',
  gem: '<path d="m2 9 5-5h10l5 5-10 12L2 9ZM2 9h20M12 4 8 9l4 12 4-12-4-5Z"/>',
  change:
    '<path d="m2 14 5-6 3 3 4-6 8 10M2 18c4-2 6 2 10 0s6 2 10 0"/><circle cx="7" cy="4.5" r="1.5"/>',
  cycle:
    '<path d="M21 11a9 9 0 1 0-8 10c4-.4 7-4.4 6-8.5-1-4-5-6.5-9-5s-4 7.3 0 8.2S15 12 12 11"/>',
  sprout:
    '<path d="M12 21C12 10 14 5 22 4c0 6-3 9-9.5 9M12 16C11 11 8 8 2 9c.3 5 4.5 8 10 7M6 21h12"/>',
  heart:
    '<path d="M12 21C9 18 2 13 2 8a5.5 5.5 0 0 1 10-3 5.5 5.5 0 0 1 10 3c0 5-7 10-10 13Z"/>',
  time: '<circle cx="12" cy="12" r="9"/><path d="M12 6v6l4 3"/>',
  info: '<circle cx="12" cy="12" r="9.5"/><path d="M12 11v6m0-10v.5"/>',
  add: '<path d="M12 4v16M4 12h16"/>',
  close: '<path d="m5 5 14 14M19 5 5 19"/>',
  search: '<circle cx="10" cy="10" r="7"/><path d="m15 15 6 6"/>',
  download:
    '<path d="M12 3v12l-5-5m5 5 5-5M3 16v3a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-3"/>',
  print: '<path d="M6 9V3h12v6M6 17H3V9h18v8h-3M6 14h12v7H6z"/>',
  check: '<path d="m4 12 5 5L20 6"/>',
  stars:
    '<path d="m11 3 2.3 6.7L20 12l-6.7 2.3L11 21l-2.3-6.7L2 12l6.7-2.3ZM19 2v5m-2.5-2.5h5"/>',
  pillars: '<path d="M3 19h18M3 5h18M5 8v8m4.5-8v8m5-8v8M19 8v8"/>',
  coin: '<circle cx="12" cy="12" r="9.5"/><path d="M9 9h6v6H9Z"/>',
  waves: '<path d="M2 8q5-4 10 0t10 0M2 13q5-4 10 0t10 0M2 18q5-4 10 0t10 0"/>',
  external: '<path d="M14 3h7v7m0-7L10 14m0-9H4v15h15v-6"/>',
};
export const icon = (name, size = 19) =>
  `<svg aria-hidden="true" width="${size}" height="${size}" viewBox="0 0 24 24" stroke="currentColor" fill="none" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round">${shapes[name] || shapes.book}</svg>`;
export const btn = (raw, attrs, cls = "textbtn") =>
  `<button type="button" class="${cls}" ${attrs}>${raw}</button>`;
export const go = (to, label = esc(to), cls, attrs = "") =>
  btn(label, `data-go="${esc(to)}" ${attrs}`, cls);
export const act = (name, label, cls, attrs = "") =>
  btn(label, `data-act="${name}" ${attrs}`, cls);
export const readLink = (id, label, cls) =>
  go("阅读", label, cls, `data-id="${Number(id)}"`);
export const titleBlock = (title, hint = "", action = "") =>
  `<div class="heading"><div><h1>${esc(title)}</h1>${hint ? `<p>${esc(hint)}</p>` : ""}</div>${action}</div>`;
export const backTo = (page, label = page) =>
  go(page, icon("back", 16) + esc(label), "back");
export const line = (label, value) =>
  `<div class="line"><span>${esc(label)}</span><strong>${esc(value)}</strong></div>`;
export const detail = (label, value) =>
  `<details class="snapshot"><summary>${esc(label)}</summary><pre>${esc(JSON.stringify(value, null, 2))}</pre></details>`;
export const note = (raw, cls = "") =>
  `<div class="hint ${cls}">${icon("info", 17)}<div>${raw}</div></div>`;
export const blank = (title, subtitle = "", action = "") =>
  `<div class="empty"><div>${icon("book", 30)}</div><h3>${esc(title)}</h3><p>${esc(subtitle)}</p>${action}</div>`;
export const input = (
  name,
  label,
  type = "text",
  attrs = "required",
  cls = "",
) =>
  `<label class="field ${cls}"><span>${label}</span><input name="${name}" type="${type}" ${attrs}></label>`;
export const select = (
  name,
  label,
  options,
  def = "",
  placeholder = "请选择",
  attrs = "required",
) =>
  `<label class="field"><span>${label}</span><select name="${name}" ${attrs}>${placeholder === null ? "" : `<option value="">${esc(placeholder)}</option>`}${Object.entries(
    options,
  )
    .map(
      ([k, v]) =>
        `<option value="${esc(k)}" ${k === def ? "selected" : ""}>${esc(v)}</option>`,
    )
    .join("")}</select></label>`;
export const submit = (label) =>
  `<p class="form-error" role="alert" tabindex="-1" hidden></p><button class="btn primary" type="submit">${label}${icon("arrow", 17)}</button>`;
export const iso = (date) =>
  [
    String(date.getFullYear()).padStart(4, "0"),
    ...[date.getMonth() + 1, date.getDate()].map((n) =>
      String(n).padStart(2, "0"),
    ),
  ].join("-");
export const today = () => iso(new Date());
export const local = (d) => new Date(d + "T12:00:00");
export const zhDay = (d, year = false) =>
  local(d).toLocaleDateString("zh-CN", {
    ...(year ? { year: "numeric" } : {}),
    month: "long",
    day: "numeric",
  });
export const weekday = (d) =>
  local(d).toLocaleDateString("zh-CN", { weekday: "long" });
export const dayField = (d = today(), min = "0001-01-01") =>
  input(
    "day",
    "记录日期",
    "date",
    `required min="${esc(min)}" max="${today()}" value="${esc(d)}"`,
  );
export const pad = (n) => String(n).padStart(2, "0");
export const clockText = (n) => `${pad(Math.floor(n / 60))}:${pad(n % 60)}`;
export const labelFor = (m) =>
  ({ 记录: "研究素材", 易经: "三钱卦", 命势: "命势长图" })[m] || m;
export const deepLink = (url, label) =>
  `<a class="source" target="_blank" rel="noreferrer noopener" href="${esc(url)}">${esc(label)}${icon("external", 14)}</a>`;
export const kindNames = {
  lx_ye: "业象 · 行为",
  lx_yuan: "愿象 · 心愿",
  lx_meng: "梦象 · 梦境",
  lx_yuan_relation: "缘象 · 关系",
  lx_shi: "事象 · 事件",
  lx_ming: "命象 · 资料",
};
export const starHours = [..."子丑寅卯辰巳午未申酉戌亥"];
export const researchModes = ["六象", "命势", "宿世", "中阴", "缘契"];
export const privateModes = ["观修", "随记", "回看"];
