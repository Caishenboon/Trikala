import {
  esc,
  icon,
  go,
  act,
  btn,
  input,
  select,
  note,
  submit,
  backTo,
  readLink,
  dayField,
  iso,
  local,
  today,
  zhDay,
  weekday,
  pad,
  deepLink,
} from "./ui.js";

export const themes = {
  precious: {
    name: "暇满难得",
    icon: "gem",
    short: "珍惜现有的条件",
    context:
      "传统所说的暇满，关心一个人是否有机会听闻与实践佛法。在这里，先看一看自己已有的时间、能力与支持。",
    questions: [
      "今天有哪一点自由，值得好好使用？",
      "哪一件平常的小事，背后有许多人的成全？",
      "有一段不被打扰的时间，我想用它做什么？",
    ],
  },
  change: {
    name: "寿命无常",
    icon: "change",
    short: "看见正在发生的变化",
    context:
      "人和境遇一直在变。想一想具体的人、事、物，看看这份变化怎样影响今天的取舍。",
    questions: [
      "哪一件总想着改天再做的事，今天就能开始？",
      "今天再看熟悉的地方，有什么已经不同？",
      "如果眼前的相聚有限，最想好好说一句什么？",
    ],
  },
  cycle: {
    name: "轮回过患",
    icon: "cycle",
    short: "觉察反复带来的苦",
    context:
      "轮回在佛教中有特定的生死观。日常书写可以从眼前的重复和不满足开始。这只是一个观察角度。",
    questions: [
      "最近反复做的哪件事，让我愈发疲惫？",
      "上一次短暂的满足过后，我又开始追逐什么？",
      "哪一种习惯看似让人安心，却又添了烦恼？",
    ],
  },
  action: {
    name: "因果不虚",
    icon: "sprout",
    short: "留意言行留下的影响",
    context:
      "业与果报属于传统信念。这里可以先分清动机、行动和已经看见的影响，给未知的原因留出位置。",
    questions: [
      "今天的一句话，在别人那里留下了什么？",
      "最近哪一步小小的改变，已经有了回应？",
      "当时想帮忙，实际又带来了什么影响？",
    ],
  },
  kindness: {
    name: "慈悲",
    icon: "heart",
    short: "愿自己和他人少受些苦",
    context:
      "慈悲是佛教多传统共有的主题。在四种转心思维之外，留一个位置给自己与他人的处境。",
    questions: [
      "今天谁需要我多听一会儿？",
      "怎样在照顾别人的同时，尊重自己的限度？",
      "有哪件力所能及的小事，能减轻一点负担？",
    ],
  },
};
export const topicKeys = Object.keys(themes);
const ordinal = (day) => Math.floor(Date.parse(day + "T00:00:00Z") / 86400000);
export const dayTopic = (day) => topicKeys[((ordinal(day) % 4) + 4) % 4];
export const question = (topic, day, step = 0) =>
  themes[topic].questions[
    (((Math.floor(ordinal(day) / 4) + step) % 3) + 3) % 3
  ];
const tibetan =
  '<span class="tibetan" lang="bo" title="四种转心思维">བློ་ལྡོག་རྣམ་བཞི</span>';
export function topicPicker(active = "") {
  const option = (k) => {
    const t = themes[k];
    return go(
      "观修",
      `<span class="sigil">${icon(t.icon, 22)}</span><span><b>${t.name}</b><small>${t.short}</small></span>${icon("right", 16)}`,
      "theme-option" + (k === active ? " active" : ""),
      `data-topic="${k}"${active === k ? ' aria-current="true"' : ""}`,
    );
  };
  return `<div class="panel topics"><div class="topic-title"><h2>四种转心思维</h2>${tibetan}</div>
 ${topicKeys.slice(0, 4).map(option).join("")}
 <div class="extra"><span>延伸反思</span></div>${option("kindness")}
 ${go("来处", icon("book", 16) + " 主题与出处", "textbtn muted")}</div>`;
}

const monthNames = [..."正二三四五六七八九十", "十一", "十二"];
const numbers = [
  "",
  "一",
  "二",
  "三",
  "四",
  "五",
  "六",
  "七",
  "八",
  "九",
  "十",
];
export function tibetDate(p) {
  if (!p) return "藏历对照范围外";
  const n = p.number;
  const date =
    n <= 10
      ? "初" + numbers[n]
      : n < 20
        ? "十" + numbers[n - 10]
        : n === 20
          ? "二十"
          : n < 30
            ? "廿" + numbers[n - 20]
            : "三十";
  return `藏历${p.leap ? "闰" : ""}${monthNames[p.month - 1]}月${date}${p.first ? " · 重日一" : p.second ? " · 重日二" : ""}`;
}
export function monthlyGrid(day, rows, month = day) {
  const d = local(month),
    y = d.getFullYear(),
    m = d.getMonth();
  const start = new Date(y, m, 1),
    last = new Date(y, m + 1, 0).getDate();
  const days = new Set(rows.map((r) => r.day));
  const nav = (delta, sym, label) =>
    act(
      "month",
      icon(sym, 17),
      "icon",
      `aria-label="${label}" data-month="${iso(new Date(y, m + delta, 1))}" ${(y <= 100 && delta < 0) || (y >= 9999 && delta > 0) ? "disabled" : ""}`,
    );
  return `<div class="month-head">${act("lookup", `<strong>${y} 年 ${m + 1} 月</strong>${icon("calendar", 16)}`, "month-jump", 'aria-label="跳转日期，查看三历"')}<div>${nav(-1, "left", "上个月")}${act("today", "今天", "tiny")}${nav(1, "right", "下个月")}</div></div>
 <div class="month" aria-label="按日期查看三际录">${[..."一二三四五六日"].map((d) => `<span>${d}</span>`).join("")}${"<i></i>".repeat((start.getDay() + 6) % 7)}
 ${Array.from({ length: last }, (_, i) => {
   const key = iso(new Date(y, m, i + 1)),
     marked = days.has(key);
   return btn(
     i + 1,
     `data-act="day" data-day="${key}" aria-label="${zhDay(key, true)}${marked ? "，有记录" : ""}" aria-pressed="${key === day}" ${key === today() ? 'aria-current="date"' : ""}`,
     (key === day ? "chosen " : "") +
       (marked ? "marked " : "") +
       (key === today() ? "is-today" : ""),
   );
 }).join("")}</div>
 <div class="key"><i></i>有记录<span>${act("lookup", "三历查日" + icon("right", 14), "textbtn muted", 'aria-haspopup="dialog"')}</span></div>`;
}
export function hero(topic, day, step) {
  const t = themes[topic],
    past = day !== today();
  return `<section class="landscape"><div class="hero-text">
 <div class="eyebrow"><i></i>${past ? "一日一思" : "今日一思"}<span>·</span>${topic === "kindness" ? "慈悲反思" : "四种转心思维" + tibetan}</div>
 <h1>${t.name}</h1><p id="question">${esc(question(topic, day, step))}</p>
 <div class="actions">${day > today() ? act("today", "回到今天" + icon("arrow", 18), "btn golden") : go("观修", "开始观修" + icon("arrow", 18), "btn golden", `data-topic="${topic}" data-day="${day}" data-step="${step}"`)}${act("prompt", icon("refresh", 15) + "换一问", "lightbtn")}</div>
 </div></section>`;
}
export function dateBar(day, cal) {
  const d = local(day);
  return `<div class="date-line"><div><div class="date">${icon("calendar", 21)}<strong>${d.getFullYear()}年${d.getMonth() + 1}月${d.getDate()}日</strong><span>${weekday(day).replace("星期", "周")}</span></div>
 ${go("来处", esc(tibetDate(cal.phugpa)) + icon("info", 14), "dharma-day", 'data-part="calendar-info"')}
 ${cal.chinese ? `<small>农历${esc(cal.chinese.replace(/^.+年/, ""))}</small>` : ""}</div>
 <div class="actions">${day !== today() ? act("today", "回到今天", "textbtn") : ""}${day <= today() ? go("随记", icon("edit", 18) + "写随记", "btn outline", `data-day="${day}"`) : ""}</div></div>`;
}

export function practice(topic, day, step) {
  const t = themes[topic],
    prompt = question(topic, day, step);
  const title = `${t.name} · ${zhDay(day)}`;
  return `<div class="practice-intro">${backTo("今日")}<span>${icon("lock", 15)} 仅存本卷，不参与术数计算</span></div>
 <div class="practice-layout"><aside>${topicPicker(topic)}</aside>
 <section><div class="writing-head"><span class="eyebrow"><i></i>${topic === "kindness" ? "延伸反思" : "宁玛派传统 · 日常反思"}</span>
 <h1>${t.name}</h1><p>${t.context}</p></div>
 <form class="panel daily-form" data-mode="观修" autocomplete="off">
 <div class="prompt"><p id="question">${esc(prompt)}</p>${act("prompt", icon("refresh", 15) + "换一问", "textbtn muted")}</div>
 <input type="hidden" name="prompt" value="${esc(prompt)}"><input type="hidden" name="theme" value="${topic}"><input type="hidden" name="seconds" value="0">
 <div class="timer"><span>${icon("time", 18)} 静坐计时 <small>可选</small></span><div>
 <select aria-label="静坐时长" id="minutes">${[3, 5, 10, 15].map((n) => `<option value="${n}">${n} 分钟</option>`).join("")}</select>
 <output id="timer" aria-live="off">03:00</output>${act("start", "开始", "timer-btn")}${act("reset", icon("refresh", 16), "icon", 'aria-label="重置计时"')}</div></div>
 ${writingField("此刻的观察", "写一件具体的事，记下所见和感受。")}
 ${input("intent", "想做的一件小事 <small>可选 · 之后回看</small>", "text", 'maxlength="240" placeholder="如，晚饭后给朋友打个电话"')}
 <div class="fields">${input("title", "标题", "text", `required maxlength="60" value="${esc(title)}"`)}${dayField(day)}</div>
 <div class="form-actions">${submit("存入三际录")}</div></form>
 <p class="under">书写问题为原创。定时或直接书写都可以。${go("来处", "阅读传统背景")}</p></section></div>`;
}

export function writingField(label, placeholder) {
  return `<label class="field"><span>${label}</span><textarea rows="5" name="note" maxlength="2000" required placeholder="${esc(placeholder)}"></textarea></label>`;
}

export function jot(day, original = null) {
  const mode = original ? "回看" : "随记";
  const head = original
    ? `<article class="origin-note">${readLink(original.id, esc(original.title) + icon("right", 15))}<p>${esc(original.intent || original.excerpt)}</p><small>${zhDay(original.day, true)} · ${esc(original.mode)}</small></article>`
    : "";
  return `<div class="narrow">${backTo("三际录")}<h1>${original ? "回看这一天" : "写一则随记"}</h1><p class="sub">${original ? "看看后来发生了什么，原文会保留下来。" : "留下一点见闻。这里的内容不会进入术数和研究工具。"}</p>
 ${head}<form data-mode="${mode}" class="panel daily-form" autocomplete="off">
 <div class="fields">${input("title", "标题", "text", `required maxlength="60" value="${esc(original ? "回看 · " + [...original.title].slice(0, 26).join("") : "随记 · " + zhDay(day))}"`)}${dayField(day, original?.day)}</div>
 ${original ? select("outcome", "这次回看", { 已做到: "已做到", 想调整: "想调整", 继续观察: "继续观察" }, "继续观察", null) : ""}
 ${writingField(original ? "发生了什么改变？" : "随记正文", original ? "看见了什么？还有什么想调整的？" : "只写给自己的几行字…")}
 <div class="form-actions">${submit(original ? "保存回看" : "存入三际录")}</div></form></div>`;
}

export function sources() {
  const external = deepLink;
  return `<div class="narrow credits">${backTo("今日")}<h1>来处与边界</h1><p class="sub">正文离线可读。标有外链的资料仅在主动打开时访问。</p>
 <section><h2>四种转心思维 ${tibetan}</h2>
 <p>主题次序参考宁玛派巴楚仁波切《普贤上师言教》共同外前行的前四个主题。它们也见于其他藏传佛教传统。这里的提问是为日常生活写的个人反思，未收入仪轨或需要传承指导的修法。</p>
 ${topicKeys.map((k) => `<h3>${themes[k].name}</h3><p>${themes[k].context}</p>`).join("")}
 <div class="sources">${external("https://www.rigpawiki.org/index.php?title=Four_thoughts", "Rigpa Wiki · 四种思维")}${external("https://rigpawiki.org/index.php?title=The_Words_of_My_Perfect_Teacher", "书目与科判")}${external("https://www.lotsawahouse.org/tibetan-masters/alak-zenkar/patrul-biography", "巴楚仁波切传记")}${external("https://www.dalailama.com/messages/world-peace/the-medicine-of-altruism", "慈悲与利他")}</div></section>
 <section id="calendar-info" tabindex="-1"><h2>藏历与农历</h2>
 <p>藏历采用 Phugpa（时轮历算的一种传统），按公历日查对，支持 1990 至 2060 年。遇到重日会标明先后，也可能跳过某个日号。不同传承、历书和换日口径会有差异。此处不计算仪轨时刻、节日或吉日。</p>
 <p>对照表由 @hnw/date-tibetan 1.0.2 生成，并与同一历算体系的另一份实现逐日比对。农历采用 lunar-python 1.4.8，显示范围为 1901 至 2099 年。两种历法分开标注。</p>
 <div class="sources">${external("https://arxiv.org/abs/1401.6285", "Janson · Tibetan calendar")}${external("https://github.com/hnw/date-tibetan", "藏历生成库")}${external("https://github.com/dorjeduck/tibcal", "藏历对照实现")}${external("https://github.com/6tail/lunar-python", "农历与四柱对照")}</div></section>
 <section><h2>单独使用的术数工具</h2><p>八字、紫微和易经源自各自的传统。三际枢处理结构计算，也保留三际观的原创研究规则。它们与宁玛派观修相互独立。个人观察和随记不会自动成为计算依据。</p>
 <p>排盘可以复核。研究规则未经正式审校，不能用来证明前世、往生或预测命运。重放只检验同一快照能否得到相同结果。</p>
 ${go("术数", "进入独立工具" + icon("arrow", 16))}</section></div>`;
}

export function calendarDetails(cal) {
  const p = cal.phugpa;
  return `<h3>${esc(zhDay(cal.day, true))} · ${esc(weekday(cal.day))}</h3><p>${esc(tibetDate(p))}</p>
  <p>${p ? `第 ${p.cycle} 个绕迥 · 第 ${p.year} 年` : "Phugpa 对照仅支持 1990 至 2060 年"}</p>
  <p>${cal.chinese ? "农历" + esc(cal.chinese) : "农历对照范围外"}</p>`;
}

export function lookupDialog(cal) {
  return `<dialog id="lookup" aria-labelledby="lookup-title"><div class="group-head"><h2 id="lookup-title">查一个日子</h2>
  ${act("close-lookup", icon("close"), "icon", 'aria-label="关闭日期窗口"')}</div>
  <label class="field"><span>公历日期</span><input id="lookup-field" type="date" required min="1901-01-01" max="2099-12-31" value="${esc(cal.day)}"></label>
  <div id="lookup-result" aria-live="polite">${calendarDetails(cal)}</div>
  <p class="sub">按公历日查对。一个绕迥为六十年。闰月、重日按 Phugpa 历算标注。</p>
  <div class="actions">${act("jump-day", "查看这一天" + icon("arrow", 16), "btn primary")}${go("来处", "历法出处", "textbtn", 'data-part="calendar-info"')}</div></dialog>`;
}
