import {
  esc,
  icon,
  go,
  act,
  readLink,
  backTo,
  blank,
  note,
  detail,
  line,
  titleBlock,
  clockText,
  today,
  zhDay,
  privateModes,
  labelFor,
  starHours,
} from "./ui.js";
import {
  dateBar,
  hero,
  monthlyGrid,
  themes,
  lookupDialog,
} from "./practice.js";
import { report, quickTools } from "./tools.js";

const symbols = {
  观修: "leaf",
  随记: "edit",
  回看: "return",
  记录: "book",
  八字: "pillars",
  紫微: "stars",
  易经: "coin",
  命势: "waves",
};
function status(r, rows) {
  if (!r.intent) return "";
  const latest = rows.find((v) => v.parent === r.id && v.mode === "回看");
  return latest?.outcome || "待回看";
}
export const pending = (rows) =>
  rows.filter(
    (r) => r.mode === "观修" && r.intent && status(r, rows) !== "已做到",
  );
const label = (r, all) =>
  [labelFor(r.mode), themes[r.theme]?.name, r.outcome || status(r, all)]
    .filter(Boolean)
    .join(" · ");
const byDay = (a, b) => b.day.localeCompare(a.day) || b.id - a.id;
export function entryRow(r, rows, compact = false) {
  const date =
    r.day === today()
      ? "今天"
      : zhDay(r.day, !r.day.startsWith(today().slice(0, 4)));
  return readLink(
    r.id,
    `<span class="entry-icon">${icon(symbols[r.mode] || "compass", 20)}</span>
 <span class="entry-info"><strong>${esc(r.title)}</strong><small>${esc(label(r, rows))}</small>${!compact && r.excerpt ? `<span>${esc(r.excerpt)}</span>` : ""}</span>
 <span class="entry-date">${esc(date)}</span>${icon("right", 16)}`,
    "entry-row",
  );
}
function datesView(rows, day) {
  const subset = rows.filter((r) => r.day === day);
  return `<div class="group"><div class="group-head"><h2>${zhDay(day)}的记录</h2>${go("三际录", "按日查看" + icon("right", 16), "textbtn muted", `data-day="${day}"`)}</div>
 ${subset.length ? subset.map((r) => entryRow(r, rows, true)).join("") : blank(day > today() ? "还没到这一天" : "这天还没留下记录", day > today() ? "可以查看未来的历法日期。" : "回忆一件具体的事，给它留几行字。", day <= today() ? go("随记", "补一则随记", "btn outline", `data-day="${day}"`) : act("today", "回到今天", "btn outline"))}</div>`;
}
function todayView(rows) {
  const next = pending(rows);
  const r = next[0],
    recent = rows.filter((v) => v.id !== r?.id).sort(byDay);
  return `${
    r
      ? `<div class="group review-group">
 <div class="follow-up"><div><div class="review-label">${icon("return", 15)} 待回看${next.length > 1 ? go("三际录", `全部 ${next.length} 条${icon("right", 15)}`, "textbtn muted", 'data-filter="待回看"') : ""}</div><p>${esc(r.intent)}</p>${readLink(r.id, esc(zhDay(r.day)) + " · " + esc(r.title) + icon("right", 14), "subtle-link")}</div>
 ${go("回看", "写回看" + icon("arrow", 16), "btn outline", `data-id="${r.id}"`)}</div></div>`
      : ""
  }
 <div class="group recent"><div class="group-head"><h2>最近记录</h2>${go("三际录", "全部三际录" + icon("right", 16), "textbtn muted")}</div>
 ${
   recent.length
     ? recent
         .slice(0, 4)
         .map((r) => entryRow(r, rows, true))
         .join("")
     : blank(
         "给今天留几行字",
         "从上面的提问开始，或记下一件小事。",
         go("随记", icon("edit", 16) + "写第一则随记", "btn outline"),
       )
 }</div>`;
}
export function home(state, cal) {
  const { rows, day, topic, step, month } = state;
  return `${dateBar(day, cal)}
 ${hero(topic, day, step)}
 ${quickTools()}
 <div class="home-grid">
 <div class="day-entries">${day === today() ? todayView(rows) : datesView(rows, day)}</div>
 <section id="calendar" class="calendar panel" aria-label="月历">${monthlyGrid(day, rows, month)}</section>
 </div>${lookupDialog(cal)}`;
}
const filters = ["全部", "观修", "随记", "回看", "待回看", "计算", "素材"];
export function historyView(rows, opts) {
  const { query, filter, dayFilter } = opts;
  return `${titleBlock("三际录", "观修和随记按日期收存，计算报告可以重放核对。", go("随记", icon("edit", 17) + "写随记", "btn primary"))}
 <div class="list-tools"><label class="search">${icon("search", 19)}<input type="search" placeholder="搜索标题或内容" aria-label="搜索标题或内容" value="${esc(query)}" autocomplete="off"></label>
 <div class="actions"><label class="day-search">${icon("calendar", 18)}<input type="date" id="date-filter" aria-label="筛选日期" value="${esc(dayFilter)}"></label>${act("clear", "清除筛选", "textbtn muted")}</div></div>
 <div class="tabs">${filters.map((f) => act("filter", f, "tag", `aria-pressed="${filter === f}" data-filter="${f}"`)).join("")}</div>
 <div id="result-list">${filtered(rows, opts)}</div>`;
}
export function filtered(rows, opts, ids = null) {
  const { filter, dayFilter, query } = opts;
  const selection = filter === "待回看" ? pending(rows) : rows;
  const found = selection.filter(
    (r) =>
      (!dayFilter || r.day === dayFilter) &&
      (!ids || ids.has(r.id)) &&
      (filter === "全部" ||
        filter === "待回看" ||
        filter === r.mode ||
        (filter === "计算" &&
          !privateModes.includes(r.mode) &&
          r.mode !== "记录") ||
        (filter === "素材" && r.mode === "记录")),
  );
  if (!found.length) {
    if (!rows.length)
      return blank(
        "这是一本空卷",
        "先写一则随记，或选择观修主题。",
        go("观修", "去观修", "btn primary"),
      );
    if (filter === "待回看" && !query && !dayFilter)
      return blank(
        "暂时没有待回看的行动",
        "写观修时记下一件想做的事，之后可以回来看看。",
        go("观修", "去观修", "btn outline"),
      );
    return blank(
      "没有找到符合条件的记录",
      "试试其他日期或关键词。",
      act("clear", "查看全部", "btn outline"),
    );
  }
  const groups = new Map();
  for (const r of found.sort(byDay).slice(0, opts.limit)) {
    const key = r.day.slice(0, 7);
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(r);
  }
  return `<small class="list-count" role="status">共 ${found.length} 条</small>${[...groups].map(([yearMonth, entries]) => `<section class="journal-month"><h2>${Number(yearMonth.slice(0, 4))} 年 ${Number(yearMonth.slice(5))} 月</h2><div class="panel">${entries.map((r) => entryRow(r, rows)).join("")}</div></section>`).join("")}
 ${found.length > opts.limit ? act("more", "再看一些记录", "btn outline") : ""}`;
}
const labels = {
  title: "标题",
  day: "公历日期",
  place: "出生地",
  clock: "时刻",
  zone: "时区",
  lat: "纬度",
  lon: "经度",
  sex: "排盘性别",
  target: "目标年",
  legal: "公历法定时间",
  conversion: "农历来源",
  confirmed: "已核对",
  year: "农历年",
  month: "农历月",
  lunar: "农历日",
  hour: "时支",
  leap: "闰月",
  stem: "日干",
  mode: "类型",
};
const translations = {
  sex: { male: "男", female: "女" },
  hour: starHours,
  conversion: { manual: "手动核对", reference: "公历对照" },
  leap: { on: "是" },
  confirmed: { on: "是" },
};
function evidence(x, rows, id) {
  const d = x.data;
  const inputs = Object.entries(d)
    .map(([k, v]) =>
      line(labels[k] || "第 " + k + " 爻", translations[k]?.[v] || v || "未填"),
    )
    .join("");
  return `<section class="panel proof"><h2>来源与重放</h2>
 <div class="actions">${act("verify", icon("shield", 18) + "重放核对", "btn outline")}${act("again", "按当前版本重算" + icon("arrow", 17), "btn primary")}${["八字", "紫微", "易经"].includes(d.mode) ? go(d.mode, icon("edit", 16) + "调整资料另算", "textbtn", `data-copy="${Number(id)}"`) : ""}</div>
 <p id="proof-message" role="status"></p><p class="sub">重放使用原始输入和规则，核对全部输出。重算按当前版本和时间另存一份，原报告保留。</p>
 ${x.sources.length ? `<h3>手选的研究素材</h3>${x.sources.map((i) => readLink(i, esc(rows.find((r) => r.id === i)?.title) + " " + icon("right", 14), "source-link")).join("")}` : ""}
 <details><summary>查看录入资料</summary>${inputs}</details>
 <details><summary>三际枢版本与输出指纹</summary>
 ${x.results
   .map(
     (r, i) =>
       line("规则包", x.requests[i].ruleset_bundle_id) +
       line("输出指纹", r.output_hash) +
       (x.prior
         ? line("前次规则", x.previous_rules?.[i] || "沿用旧卷记录") +
           line("前次指纹", x.prior[i]) +
           line(
             "与前次比较",
             r.output_hash === x.prior[i]
               ? "输出指纹相同"
               : "指纹变化，可能含时间差异",
           )
         : ""),
   )
   .join("")}</details>
 <details class="snapshot"><summary>检查原始输入、结果与轨迹</summary><p class="sub">原始内容可能包含未审校的象征性假设和本机个人资料。</p>${act("raw", "展开完整快照", "btn outline", `data-id="${id}"`)}<div id="raw"></div></details>
 </section>`;
}
function journal(x, id, rows) {
  const d = x.data,
    t = themes[d.theme];
  const review = d.mode === "回看",
    material = d.mode === "记录";
  const parent = rows.find((v) => v.id === x.parent);
  const more = parent
    ? `<div class="origin-note">${readLink(parent.id, "原记录 · " + esc(parent.title) + icon("right", 15))}<p>${esc(parent.intent || parent.excerpt)}</p></div>`
    : "";
  return `${more}<section class="panel journal-text">${t ? `<div class="topic-inline">${icon(t.icon, 22)}${t.name}${+d.seconds ? `<small>静坐 ${clockText(+d.seconds)}</small>` : ""}</div>` : ""}
 ${review ? `<p class="tag accent">${esc(d.outcome)}</p>` : ""}
 ${d.prompt ? `<h2>${esc(d.prompt)}</h2>` : ""}
 <p class="prose">${esc(d.note)}</p>
 ${d.intent ? `<div class="resolution"><small>想做的一件小事</small><p>${esc(d.intent)}</p></div>` : ""}
 <div class="actions">${material ? go("术数", "选择研究专题" + icon("arrow", 17), "btn primary") : go("回看", icon("return", 17) + (review ? "再写回看" : "写回看"), "btn outline", `data-id="${review ? x.parent : id}"`)}
 ${go("三际录", "返回三际录", "textbtn muted")}</div></section>`;
}
export function readPage(id, x, rows) {
  const d = x.data,
    calc = !!x.results.length;
  const own = rows.find((r) => r.id === id),
    children = rows.filter((r) => r.parent === id);
  return `<div class="reader">
 <div class="read-top">${backTo("三际录")}${act("print", icon("print", 17) + "打印", "textbtn muted")}</div>
 <div class="reader-heading"><span class="eyebrow">${esc(labelFor(d.mode))}　/　${zhDay(own.day, true)}</span><h1>${esc(d.title)}</h1>
 ${calc && x.parent ? readLink(x.parent, icon("return", 15) + "查看重算前的原报告") : ""}</div>
 ${
   calc
     ? `<section class="panel report">${report(x)}</section>
 <p class="under">本报告由本机三际枢生成。排盘和研究规则未经正式审校，不作命运判断。</p>
 ${evidence(x, rows, id)}`
     : journal(x, id, rows)
 }
 ${children.length ? `<section class="group"><h2>${calc ? "后续重算" : "后续回看"}</h2>${children.map((r) => entryRow(r, rows)).join("")}</section>` : ""}</div>`;
}
export function privacy(state) {
  const { demo, name } = state.book,
    count = state.rows.length;
  return `<div class="narrow">${backTo("今日")}<h1>资料与备份</h1><p class="sub">${demo ? "临时体验卷" : "本机卷 · " + esc(name)}　/　${count} 条记录</p>
 ${demo ? note("这里是临时体验卷。请使用虚构资料，关闭服务后内容不保留。为保护隐私，体验卷不接受备份导入。", "warning") : note("资料和备份均为明文。仅在你信任的电脑使用，保持系统账户和磁盘加密，不要把备份传到群聊或共享目录。")}
 <div class="panel book-settings"><h2>导出完整备份</h2><p>包括全部正文、输入、计算快照和关联记录。使用 SHA-256 检查完整性，不能确认文件来源。请只恢复自己保存的文件。</p>
 ${act("download", icon("download", 18) + "导出 JSON", "btn primary")}<p class="under">单个 JSON 导入上限 64 MiB。大卷请在停止服务后另存 SQLite 文件。</p></div>
 ${
   demo
     ? ""
     : `<div class="panel book-settings"><h2>从备份恢复</h2>
 <p>先校验文件与重放结果，确认后再写入。只向空卷恢复，现有内容不会被替换。</p>${count ? `<p>本卷已有资料。先在终端启动另一空卷，再从本页恢复。</p><code>python3 start_solo.py --book recovered</code>` : ""}
 <label class="field"><span>选择自己的 JSON 备份</span><input type="file" id="import" accept=".json,application/json"></label>
 <div id="inspect" role="status"></div></div>
 <div class="panel book-settings"><h2>本机位置</h2><p>在个人主目录下保存，退出后再次启动相同卷名即可继续。</p><code>.sanjiguan/books/book-${esc(name)}.sqlite3</code><p class="sub">需要复制原库时请先在终端按 Ctrl+C 关闭程序。旧版本只通过说明中的显式导入读取。</p></div>`
 }
 <p class="under">打开的临时地址仅本次启动有效，不要分享。关闭网页不会自动停止程序。</p></div>`;
}
