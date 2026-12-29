import {
  $,
  $$,
  esc,
  icon,
  go,
  act,
  input,
  select,
  note,
  submit,
  backTo,
  titleBlock,
  line,
  detail,
  today,
  blank,
  kindNames,
  starHours,
  researchModes,
  labelFor,
} from "./ui.js";
import { dial, engraving } from "./figures.js";
import { writingField } from "./practice.js";

const methods = {
  八字: [
    "四柱八字",
    "按节气排四柱",
    "公历与出生地",
    "按民用时间排四柱。时刻不详时，逐一查看可能的时辰。",
  ],
  紫微: [
    "紫微斗数",
    "查十二宫与主星",
    "三合 · 闰月同月",
    "可先对照农历，核实后查看命身宫、十二宫与十四主星。",
  ],
  易经: [
    "易经三钱",
    "记实投，排六爻",
    "实投 · 京房纳甲",
    "由下往上记录六次投钱，查看本卦与之卦。填日干可加纳甲。",
  ],
};
const study = {
  六象: ["六象合参", "按日期梳理自己的行为、心愿和经历。"],
  命势: ["命势长图", "回看经历的先后，不评吉凶。"],
  缘契: ["缘契", "整理自己在关系中的观察，不推断他人想法。"],
  宿世: ["宿世意象", "回看印象深刻的梦境与意象，不据此判断前世。"],
  中阴: ["中阴专题", "将生者的过渡状态作为反思素材，不推断死亡或往生。"],
};
const copy = (mode) => methods[mode]?.[0] || study[mode]?.[0] || "研究素材";
const forms = ["八字", "紫微", "易经", "记录"];
export const toolModes = [...forms, ...researchModes];
export const examples = {
  八字: {
    title: "示例城 · 四柱",
    day: "2000-02-05",
    clock: "12:30",
    place: "示例城",
    zone: "Asia/Shanghai",
    lat: "31.23",
    lon: "121.47",
  },
  紫微: {
    title: "正月初一 · 三合",
    conversion: "reference",
    day: "2000-02-05",
    clock: "00:30",
    zone: "Asia/Shanghai",
    sex: "male",
    target: "2026",
  },
  易经: {
    title: "实物三钱 · 示例",
    1: "222",
    2: "223",
    3: "233",
    4: "333",
    5: "222",
    6: "233",
    stem: "甲",
  },
  记录: {
    title: "一段梦 · 雨过石桥",
    note: "梦中经过一座石桥，雨刚停。没有明显的情绪。",
    day: "2024-01-01",
  },
};
export function quickTools() {
  return `<section class="quick-tools" aria-label="常用术数">
    ${Object.entries(methods).map(([key, [name, hint]]) => go(key,
      `${engraving(key)}<span><strong>${name}</strong><small>${hint}</small></span>${icon("right", 17)}`,
      "quick-tool",
    )).join("")}
  </section>`;
}
export function toolsIndex(rows) {
  const count = rows.filter((r) => r.mode === "记录").length;
  return `${titleBlock("术数", "独立的传统工具。可用虚构例子试算，所有计算都在本机完成。", go("三际录", "计算记录" + icon("right", 16), "textbtn", 'data-filter="计算"'))}
 <div class="tool-cards">${Object.entries(methods)
   .map(([key, [name, , sub, summary]]) =>
     go(
       key,
       `${engraving(key)}<span class="method-title">${name}</span><small>${sub}</small><span class="desc">${summary}</span><strong>${key === "易经" ? "记录六爻" : "开始排盘"}${icon("arrow", 17)}</strong>`,
       "method-card panel",
     ),
   )
   .join("")}</div>
 <div class="heading study-head"><div><h2>三际观研究专题</h2><p>只按所选素材的日期整理。观修、随记和回看均不参与。</p></div>${go("记录", icon("add", 17) + "记研究素材", "btn outline")}</div>
 <section class="panel research"><div class="material-info"><span>${count ? `本卷有 ${count} 条研究素材` : "还没有研究素材，可以先写一件事或一段梦。"}</span>${count ? go("三际录", "查看素材" + icon("right", 14), "textbtn", 'data-filter="素材"') : ""}</div>
 ${researchModes.map((m) => go(m, `<b>${copy(m)}</b><span>${study[m][1]}</span>${icon("right", 17)}`, "tool-row")).join("")}</section>
 ${note("专题采用探索性规则，与宁玛派教法无关。排盘的一致性不能证明现实预测有效。" + go("来处", "了解边界"))}`;
}
const zone = () =>
  input(
    "zone",
    "IANA 时区",
    "text",
    'required list="zones" value="Asia/Shanghai"',
  ) +
  '<datalist id="zones"><option>Asia/Shanghai</option><option>Asia/Hong_Kong</option><option>Asia/Taipei</option><option>Asia/Singapore</option><option>Asia/Tokyo</option><option>Europe/London</option><option>America/New_York</option><option>America/Los_Angeles</option><option>UTC</option></datalist>';
const dateInput = () =>
  input(
    "day",
    "公历出生日期",
    "date",
    `required min="1600-01-01" max="${today()}"`,
  );
const titleInput = (mode) =>
  input(
    "title",
    "存档标题",
    "text",
    `required maxlength="60" value="${copy(mode)} · ${today()}"`,
    "wide",
  );
function birthForm() {
  return `<div class="fields">${dateInput()}${input("clock", "当地时刻 <small>未知可留空</small>", "time", "")}${input("place", "出生地", "text", 'required maxlength="120" placeholder="市或县"')}${zone()}
 ${input("lon", "经度 <small>东正西负</small>", "number", 'required step="any" min="-180" max="180" placeholder="121.47"')}
 ${input("lat", "纬度 <small>北正南负</small>", "number", 'required step="any" min="-90" max="90" placeholder="31.23"')}</div>
 ${note("采用出生地法定时间，按节气瞬时定年月，午夜换日。经纬度用作出生资料，不作真太阳时校正。未填写时刻会枚举时段。")}`;
}
function starForm() {
  return `<div class="fields">${select("conversion", "农历资料", { reference: "公历对照后确认", manual: "手动核对" }, "reference", null)}${zone()}</div>
 <div id="reference" class="calc-box"><div class="fields">${dateInput()}${input("clock", "当地时刻", "time")}</div>
 ${act("lunar", "对照农历" + icon("arrow", 16), "btn outline")}<small>限 1901 至 2099 年，出生时 UTC+8。其他情况请选择手动核对。</small>
 <div id="lunar-out" role="status"></div></div>
 <div class="fields" id="lunar-fields" hidden>
 ${input("legal", "公历法定时间 <small>须含 UTC 偏移</small>", "text", 'required placeholder="2000-02-05T00:30:00+08:00"', "wide")}
 ${input("year", "农历年", "number", 'required min="1600" max="2600"')}${input("month", "农历月", "number", 'required min="1" max="12"')}
 ${input("lunar", "农历日", "number", 'required min="1" max="30"')}${select("hour", "时支", starHours)}
 <label class="check wide"><input type="checkbox" name="leap"> 闰月，按同月法处理</label>
 </div>
 <div class="fields">${select("sex", "排盘性别", { female: "女", male: "男" })}${input("target", "目标年", "number", `required min="1600" max="3000" value="${new Date().getFullYear()}"`)}</div>
 <label class="check"><input type="checkbox" name="confirmed" required>我已核对公历时差、农历日期、闰月和时支</label>`;
}
export function switchConversion(form) {
  const manual = form.elements.conversion.value === "manual";
  $("#reference").hidden = manual;
  $("#lunar-fields").hidden = !manual;
  for (const field of $$("input,#reference select", $("#reference")))
    field.disabled = manual;
  for (const field of $$("input,select", $("#lunar-fields")))
    field.disabled = !manual;
  $("#lunar-out").textContent = "";
  form.elements.confirmed.checked = false;
}
export function applyLunar(form, v) {
  const c = form.elements;
  for (const k of ["legal", "year", "month", "lunar", "hour"])
    c[k].value = v[k];
  c.leap.checked = v.leap;
  c.confirmed.checked = false;
  $("#lunar-out").innerHTML =
    `<strong>${esc(v.label)} · ${starHours[v.hour]}时</strong>
 <span>${v.year} 年 ${v.leap ? "闰" : ""}${v.month} 月 ${v.lunar} 日　${esc(v.legal)}</span><small>${esc(v.version)} · 请核对后勾选确认</small>`;
}
const lineNames = [..."初二三四五上"];
const sumNames = { 6: "老阴 · 动", 7: "少阳", 8: "少阴", 9: "老阳 · 动" };
function coinsForm() {
  return `<p>用三枚钱同时实投，正面记 3，反面记 2。从初爻开始投六次，每次输入三位，也可点按录入。</p>
 <div class="tosses">${lineNames
   .map(
     (
       l,
       i,
     ) => `<div class="toss"><label>${l}爻<input name="${i + 1}" inputmode="numeric" pattern="[23]{3}" placeholder="— — —" title="每次输入三个 2 或 3" required maxlength="3"></label>
 <div class="coin-pair">${[3, 2].map((k) => act("coin", `${k === 3 ? "正" : "反"} ${k}`, "tiny", `data-index="${i + 1}" data-value="${k}"`)).join("")}${act("coin", icon("return", 16), "icon", `data-index="${i + 1}" aria-label="撤回${l}爻一枚"`)}</div>
 <output aria-live="polite"></output></div>`,
   )
   .join("")}</div>
 ${select("stem", "起卦日干 <small>可选 · 按已核实的日干加排京房纳甲</small>", Object.fromEntries([..."甲乙丙丁戊己庚辛壬癸"].map((x) => [x, x])), "", "只看本卦与之卦", "")}`;
}
export function coinsChanged(form) {
  for (const tr of $$(".toss", form)) {
    const v = $("input", tr).value;
    const sum = [...v].reduce((n, x) => n + Number(x), 0);
    $("output", tr).textContent = /^[23]{3}$/.test(v)
      ? `${sum} · ${sumNames[sum]}`
      : v && !/^[23]+$/.test(v)
        ? "请填 2 或 3"
        : "";
    for (const b of $$("[data-value]", tr)) b.disabled = v.length === 3;
  }
}
function materialForm() {
  return `<div class="fields">${input("day", "发生日期", "date", `required min="1600-01-01" max="${today()}" value="${today()}"`)}</div>
 ${writingField("原始观察", "只写自己的经验，避免记录他人的隐私。")}${note("正文留给自己回顾，专题只使用日期。")}`;
}
function sourcesForm(rows) {
  return `<fieldset><legend>选择要使用的研究素材</legend><p class="sub">新素材不会自动进入旧报告，重算沿用原先的选择。</p>
 ${rows.map((r) => `<label class="source-item"><input type="checkbox" name="sources" value="${r.id}"><span>${esc(r.title)}<small>${esc(r.day)}</small></span></label>`).join("")}</fieldset>${go("记录", icon("add", 16) + "新建素材")}`;
}
export function toolForm(mode, rows) {
  const history = rows.filter((r) => r.mode === "记录");
  const intro =
    methods[mode]?.[3] || study[mode]?.[1] || "单独存放用于规则研究的线索。";
  const empty = researchModes.includes(mode) && !history.length;
  const content = empty
    ? blank(
        "还没有可使用的素材",
        "先记录一件事、一个愿望或一段梦。",
        go("记录", "写研究素材", "btn primary"),
      )
    : `<form data-mode="${mode}" class="panel daily-form" autocomplete="off">
 ${({ 八字: birthForm, 紫微: starForm, 易经: coinsForm, 记录: materialForm }[mode] || (() => sourcesForm(history)))()}
 ${titleInput(mode)}
 <div class="form-actions">${submit(mode === "记录" ? "保存研究素材" : researchModes.includes(mode) ? "整理并存入三际录" : "计算并存入三际录")}</div></form>`;
  return `<div class="narrow tool-form">${backTo("术数")}${titleBlock(copy(mode), intro, forms.includes(mode) ? act("example", "填入虚构示例", "btn outline") : "")}${content}
 <p class="under">三际枢 · 研究用规则，未经正式审校。所有计算均可离线运行。</p></div>`;
}

const pillars = (c) =>
  ["year", "month", "day", "hour"].map((k) => c.pillars[k]?.ganzhi || "未知");
const state = (s) =>
  ({
    insufficient: "资料不足",
    provisional: "暂定",
    contested: "相争",
    decisive: "规则成断",
    disabled: "停用",
  })[s] || s;
function fourPillars(x, r) {
  const d = x.data,
    c = r.candidates[0],
    ref = x.comparison;
  const edges = r.candidates.flatMap((v) => {
    const t = v.unknown_time_interval,
      j = v.pillars?.month?.next_jie;
    if (!t || !j) return [];
    const w = j.wall_datetime;
    if (
      w > d.day + "T" + t.start_local_inclusive &&
      w < d.day + "T" + t.end_local_exclusive
    ) {
      return [
        esc(j.name) +
          "位于 " +
          esc(t.start_local_inclusive.slice(0, 5)) +
          "–" +
          esc(t.end_local_exclusive.slice(0, 5)) +
          " 内（当地 " +
          esc(w.slice(11, 19)) +
          "）。原规则只在区间起点取样，这一段后半程可能有另一组年月柱。请核实时刻后再计算。",
      ];
    }
    return [];
  });
  const result = d.clock
    ? `<div class="pillars">${dial()}${pillars(c)
        .map(
          (v, i) =>
            `<div><small>${"年月日时"[i]}柱</small><strong>${esc(v)}</strong></div>`,
        )
        .join("")}</div>`
    : `${note("时刻未知，下表以各时段的起点取样。区间含起点、不含终点，不能据此认定真实出生时刻。")}${edges.length ? note(edges.join(" "), "warning") : ""}
 <div class="candidate-row header"><span>当地时段</span><span>年</span><span>月</span><span>日</span><span>时</span></div>
 ${r.candidates
   .map((v) => {
     const t = v.unknown_time_interval;
     return `<div class="candidate-row"><span>${esc(t?.start_local_inclusive?.slice(0, 5))}–${esc(t?.end_local_exclusive?.slice(0, 5))}</span>${pillars(
       v,
     )
       .map((p) => `<b>${esc(p)}</b>`)
       .join("")}</div>`;
   })
   .join("")}`;
  const dif = ref?.different?.length;
  const comparison = !ref
    ? note(
        "没有独立对照。对照限已知时刻、当地为 UTC+8 且处于 1901 至 2099 年之间的输入。",
      )
    : `<div class="compare"><h3>${dif ? esc(ref.different.join("、")) + "柱有分歧" : "两份四柱一致"}</h3>
 ${line("三际枢 · 民用午夜", ref.native.join("　"))}${line("lunar-python · sect 2", ref.pillars.join("　"))}
 <p class="sub">${dif ? "节气边界的秒级差异或晚子时的时干口径，都可能导致分歧。这里保留两份结果，不替你选择。" : "同一民用日期与时刻，与 lunar-python 1.4.8 对照。此处仅检查排盘结构。"}</p></div>`;
  const nodes = c?.pillars?.month;
  return `<h2>四柱八字 · ${esc(r.candidate_count)} 组候选</h2><p class="sub">${esc(d.day)}　${esc(d.clock || "时刻未知")}　${esc(d.place)} · ${esc(d.zone)}</p>${result}
 ${r.candidate_truncated ? note("候选数达到上限，未完整展示全部时段。", "warning") : ""}
 ${d.clock && nodes ? ["previous_jie", "next_jie"].map((k, i) => line((i ? "后" : "前") + "一节 · " + nodes[k].name, nodes[k].wall_datetime.replace("T", " "))).join("") : ""}
 ${comparison}<p class="under">以立春换年，以节换月，按民用午夜换日。未作真太阳时修正。</p>`;
}
function stars(x, r) {
  const d = x.data;
  return `<h2>命宫在${esc(r.life_palace.branch)} · 身宫在${esc(r.body_palace.branch)} · ${esc(r.five_element_bureau.name)}</h2><p class="sub">农历 ${esc(d.year)} 年 ${d.leap ? "闰" : ""}${esc(d.month)} 月 ${esc(d.lunar)} 日　${esc(r.hour_branch)}时 · ${d.conversion === "reference" ? "lunar-python 对照后确认" : "手核农历"}</p>
 ${d.leap ? note("本卷按闰月同月法排盘。《紫微斗数全书》卷二另有按次月安命身的例子，结果可能不同。", "warning") : ""}
 <div class="palaces">${[..."巳午未申辰酉卯戌寅丑子亥"]
   .map((branch) => {
     const p = r.twelve_palaces.find((v) => v.branch === branch);
     const cycle = r.decade_cycles.find((c) => c.branch === branch);
     const annual = branch === r.annual_position.branch;
     return `<div data-branch="${branch}" class="${p.name === "命宫" || p.is_body_palace ? "key-palace" : ""}"><div><strong>${esc(p.name)}${p.is_body_palace ? " · 身" : ""}</strong><small>${annual ? '<span class="annual-mark">流年</span>' : ""}${esc(p.ganzhi)}</small></div>
 <p>${esc(p.major_stars.join(" · ") || "无主星")}</p>${cycle ? `<small>${esc(cycle.start_age)}–${esc(cycle.end_age)} 岁</small>` : ""}</div>`;
   })
   .join(
     "",
   )}<section class="plate">${dial()}<small>三合 · 闰月同月</small><strong>${esc(r.five_element_bureau.name)}</strong><p>命在${esc(r.life_palace.branch)}　身在${esc(r.body_palace.branch)}</p><small>${esc(r.annual_position.target_year)} 年流年在${esc(r.annual_position.branch)}</small></section></div>
 <p class="sub">按地支定宫，年龄范围为大限。空宫仅表示没有所列十四主星。</p>
 ${line("生年四化", r.birth_year_transformations.map((t) => t.star + "化" + t.label).join("　"))}${line("流年位置", r.annual_position.target_year + " 年 · " + r.annual_position.branch)}
 <details><summary>查看大限</summary>${r.decade_cycles.map((c) => line(`${c.start_age} 至 ${c.end_age} 岁`, c.branch + " · " + (c.direction === "forward" ? "顺行" : "逆行"))).join("")}</details>
 ${note("限三合候选及闰月同月法。仅展示现有星曜范围。生年四化、大限和流年位置仍待独立审校。")}`;
}
const bar = (p, moving) =>
  `<span class="yao ${p ? "yang" : "yin"}${moving ? " moving" : ""}" aria-hidden="true"><i></i><i></i></span>`;
function hexagrams(x, r) {
  const extra = x.requests[1]?.input_snapshot.adapter_results[0].output.primary;
  const reversed = r.lines.slice().reverse();
  const drawing = (name, kind, field) => {
    const moving = (line) => field === "base_polarity" && line.moving;
    const labels = reversed.map((line) =>
      (line[field] ? "阳" : "阴") + (moving(line) ? "动" : ""),
    );
    return `<div><small>${kind} · 第 ${esc(name.sequence)} 卦</small><strong>${esc(name.name)}</strong>
      <div class="hexagram" role="img" aria-label="${kind}自上而下，${labels.join("、")}">${reversed.map((l) => bar(l[field], moving(l))).join("")}</div></div>`;
  };
  return `<h2>${esc(r.base_hexagram.name)}${r.has_transformed_hexagram ? " 之 " + esc(r.transformed_hexagram.name) : " · 静卦"}</h2>
 <div class="hexagrams">${dial()}${drawing(r.base_hexagram, "本卦", "base_polarity")}${r.has_transformed_hexagram ? icon("arrow", 25) + drawing(r.transformed_hexagram, "之卦", "transformed_polarity") : ""}</div>
 <h3>${extra ? `京房纳甲 · ${esc(x.data.stem)}日` : "六爻明细"}</h3>
 <p class="sub">按卦图从上爻往下读。${r.has_transformed_hexagram ? "本卦右侧的小圆圈标出动爻。" : ""}${extra ? "只列结构，未选用神。" : "未指定日干，未加排纳甲。"}</p>
 ${reversed
   .map((l) => {
     const v = extra?.lines.find((y) => y.position === l.line_position);
     return `<div class="hex-line"><strong>${lineNames[l.line_position - 1]}爻</strong><span>${esc(l.coin_values.join(" + "))} = ${esc(l.sum)}</span><span class="${l.moving ? "accent" : ""}">${sumNames[l.sum]}</span>${v ? `<span>${esc([v.najia, v.liuqin, v.liushen, v.shiying].filter(Boolean).join("　"))}</span>` : ""}</div>`;
   })
   .join("")}`;
}
function chart(buckets) {
  const values = buckets.flatMap((b) =>
    b.candle ? [b.candle.high, b.candle.low] : [],
  );
  const limit = Math.max(1, ...values.map(Math.abs)),
    w = Math.max(300, buckets.length * 65 + 25);
  const cy = (value) => 88 - (70 * value) / limit;
  const x = (i) => 25 + ((i + 0.5) * (w - 32)) / buckets.length;
  const marks = buckets
    .map((b, i) => {
      const cx = x(i),
        c = b.candle;
      const title = esc(
        b.start + " 年 · " + (c ? "收 " + c.close : "没有资料"),
      );
      return `<g class="${b.segment === "projected_future" ? "projected" : ""}"><title>${title}</title><text x="${cx}" y="185" text-anchor="middle">${esc(b.start)}</text>
 ${c ? `<line x1="${cx}" x2="${cx}" y1="${cy(c.high)}" y2="${cy(c.low)}" class="wick"/><rect x="${cx - 8}" y="${Math.min(cy(c.open), cy(c.close)) - 1}" width="16" height="${Math.abs(cy(c.close) - cy(c.open)) + 2}" rx="1" class="${c.close >= c.open ? "grow" : "fall"}"/><text x="${cx}" y="${cy(c.high) - 6}" text-anchor="middle">${esc(c.close)}</text>` : `<text x="${cx}" y="72" text-anchor="middle">缺</text>`}</g>`;
    })
    .join("");
  return `<div class="chart" tabindex="0" role="region" aria-label="逐年相对势位图，可横向滚动。下方有完整表格"><svg viewBox="0 0 ${w} 202" width="${w}" height="202" preserveAspectRatio="none" aria-hidden="true"><text x="5" y="92">0</text><path d="M20 88 H${w}" class="zero"/>${marks}</svg></div>`;
}
function trend(x, r) {
  const t = r.deterministic_report;
  const old = x.requests[0].ruleset_bundle_id.endsWith("v1.0.0");
  return `<h2>三际断章 · ${esc(t.chapter)}</h2>
 ${old ? note("旧版 1.0 误将中性素材计为反证。仅供核对原档，重算只整理日期。", "warning") : note("旧版 1.1 的历史评分仅供核对原档，重算只整理日期。")}
 ${x.changes?.length ? `<h3>与原卷收值的差异</h3>${x.changes.map((v) => line(v.year + " 年", (v.before ?? "缺") + " → " + (v.after ?? "缺"))).join("")}` : x.parent ? "<p>各年收值未变。</p>" : ""}
 <p class="statement">${esc(t.image_text)}</p>${line("往际", t.past)}${line("当下", t.current)}${line("未来", t.future)}
 <h3>逐年势位</h3><p class="sub">数字为规则收值。空年不补值，虚线框为规则推演。</p>${chart(r.buckets)}
 <details><summary>逐年明细与资料缺口</summary>${r.buckets.map((b) => line(b.start + (b.segment === "projected_future" ? " · 推演" : ""), b.candle ? `开 ${b.candle.open}　高 ${b.candle.high}　低 ${b.candle.low}　收 ${b.candle.close}　支持 ${b.support_count}　反证 ${b.counter_count}` : "资料不足")).join("")}</details>
 <details><summary>断章原文与依据</summary><p>${esc(t.plain_interpretation)}</p><p>${esc(t.life_trend_summary)}</p>${detail("查阅原始断章", t)}</details>`;
}
function studyReport(mode, r) {
  if (mode === "六象")
    return `<h2>六象合参 · ${esc(state(r.status))}</h2><p class="sub">以下为信号数。没有方向证据的维度也可能被原规则标为「暂定」，不能据此推断倾向。</p>${r.candidates.map((c) => line(kindNames[c.dimension_id], state(c.status) + "　支持 " + c.supporting_signal_ids.length + "　反证 " + c.counterevidence_signal_ids.length)).join("")}`;
  return `<h2>${copy(mode)} · ${esc(state(r.status))}</h2><p>${study[mode][1]}</p>
 ${line("支持记录", r.supporting_record_ids.length)}${line("反证记录", r.counterevidence_record_ids.length)}
 ${line("资料缺口", r.missing_facts.map((k) => ({ minimum_independent_records: "独立记录不足", minimum_time_span: "时间跨度不足" })[k] || k).join("、") || "规则未列出")}
 ${note("该输出只是一种探索性整理。规则生成的候选无独立事实依据，不据此认定前世、他人关系或往生。")}${detail("查看生成假设与原始依据", r.candidates)}`;
}
export function report(x) {
  const m = x.data.mode,
    modules = x.results[0].module_results;
  if (x.requests[0].run_id === "solo-dates-v1") {
    const snapshot = x.requests[0].input_snapshot;
    const days = (snapshot.factors || snapshot.facts).map((v) => v.occurred_on).sort();
    const limit = {
      命势: "无法据此推算吉凶或未来事件。",
      六象: "无法据此判断行为、心愿或梦境的倾向。",
      缘契: "无法据此判断关系走向或他人的想法。",
      宿世: "梦境或意象无法证实前世。",
      中阴: "无法据此判断死亡或往生。",
    }[m];
    return `<h2>${copy(m)} · 资料不足</h2><p>仅整理了所选记录的日期。${limit}</p>
      <details><summary>查看时间线 · ${days.length} 条记录</summary>${days.map((day,i) => line("记录 " + (i + 1), day)).join("")}</details>`;
  }
  const r = (modules.inference || Object.values(modules)[0]).result;
  const fn = { 八字: fourPillars, 紫微: stars, 易经: hexagrams, 命势: trend }[
    m
  ];
  return fn ? fn(x, r) : studyReport(m, r);
}
