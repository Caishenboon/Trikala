import {
  $,
  $$,
  esc,
  icon,
  go,
  act,
  detail,
  today,
  clockText,
  note,
  blank,
} from "./ui.js";
import {
  dayTopic,
  calendarDetails,
  lookupDialog,
  question,
  practice,
  jot,
  sources,
  monthlyGrid,
  themes,
} from "./practice.js";
import {
  toolModes,
  toolForm,
  toolsIndex,
  examples,
  applyLunar,
  switchConversion,
  coinsChanged,
} from "./tools.js";
import { home, historyView, filtered, readPage, privacy } from "./records.js";

const main = $("main");
const launch = location.hash.slice(1);
const key = /^[A-Za-z0-9_-]{43}$/.test(launch)
  ? launch
  : sessionStorage.getItem("launch");
if (key) sessionStorage.setItem("launch", key);
history.replaceState(null, "", "/");
const state = {
  rows: [],
  book: {},
  current: null,
  page: "今日",
  day: today(),
  month: today(),
  topic: dayTopic(today()),
  step: 0,
};
const nav = {
  今日: ["sun", "观三际"],
  观修: ["leaf", "静坐与反思"],
  三际录: ["book", "阅往迹"],
  术数: ["compass", "察诸象"],
};
const fresh = () => ({ filter: "全部", dayFilter: "", query: "", limit: 40 });
let filters = fresh(),
  restoreFile = null,
  dirty = false,
  busy = false,
  notification,
  revision = 0,
  searchSeq = 0;
let timerId = 0,
  elapsed = 0,
  start = 0;
const api = async (action, params = {}, raw = false) => {
  const body =
    typeof params === "string"
      ? `{"action":"${action}","backup":${params}}`
      : JSON.stringify({
          action,
          offset: -new Date().getTimezoneOffset(),
          ...params,
        });
  let r;
  try {
    r = await fetch("/book", {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-Launch": key || "" },
      body,
      cache: "no-store",
      credentials: "omit",
      redirect: "error",
    });
  } catch {
    throw new Error(
      "没有连上本机程序。请检查终端是否仍在运行，重新启动后请用新入口。",
    );
  }
  if (r.status === 403)
    throw new Error("本次入口无效或已过期。请从启动窗口打开完整的临时地址。");
  if (r.status === 413) throw new Error("文件或内容超过单次导入上限。");
  if (!r.ok) {
    const value = await r.json().catch(() => null);
    throw new Error(value?.error || "本机请求未完成，请重试。");
  }
  return raw ? await r.blob() : await r.json();
};
function toast(message) {
  const t = $("#toast");
  t.hidden = false;
  t.textContent = message;
  clearTimeout(notification);
  notification = setTimeout(() => (t.hidden = true), 3200);
}
function problem(error) {
  const e = $(".form-error") || $("#proof-message") || $("#inspect");
  if (e) {
    e.hidden = false;
    e.textContent = error.message;
    e.classList.add("form-error");
    e.setAttribute("tabindex", "-1");
    e.focus();
  } else toast(error.message);
}
function clearProblem() {
  const e = $(".form-error");
  if (e) e.hidden = true;
}
function header() {
  const tab = toolModes.includes(state.page)
    ? "术数"
    : ["回看", "随记", "阅读"].includes(state.page)
      ? "三际录"
      : state.page;
  $("nav").innerHTML = Object.entries(nav)
    .map(([k, [symbol, subtitle]]) =>
      go(
        k,
        icon(symbol, 21) + `<span>${k}<small>${subtitle}</small></span>`,
        "nav-item",
        k === tab ? 'aria-current="page"' : "",
      ),
    )
    .join("");
  const utility = (page, symbol, name, cls) =>
    go(page, icon(symbol, 18) + name, cls, state.page === page ? 'aria-current="page"' : "");
  $(".utilities").innerHTML =
    act("lookup", icon("calendar", 18) + "三历查日", "source-btn", 'aria-haspopup="dialog"') +
    utility("来处", "info", "主题与来处", "source-btn") +
    utility("备份", "shield", "资料与备份", "book-btn");
  $(".volume").innerHTML =
    `<span class="signal"></span>${state.book.demo ? "临时体验卷" : "本机卷"}${icon("lock", 14)}`;
  $("footer").innerHTML =
    `<div>${icon("shield", 16)}${state.book.demo ? "临时体验 · 只用虚构资料，服务关闭后清空" : "仅存本机 · 无需账号，可离线使用"}</div><div>${go("来处", "主题与来处")}${go("备份", "资料与备份")}</div>`;
}
function setPrompt() {
  state.step = (state.step + 1) % 3;
  const next = question(state.topic, state.day, state.step);
  $("#question").textContent = next;
  const openPractice = $(".landscape [data-go='观修']");
  if (openPractice) openPractice.dataset.step = String(state.step);
  const target = $('input[name="prompt"]');
  if (target) target.value = next;
}
function timePassed() {
  const limit = Number($("#minutes")?.value || 3) * 60;
  return Math.min(
    limit,
    Math.floor((elapsed + (start ? performance.now() - start : 0)) / 1000),
  );
}
function tick() {
  const limit = Number($("#minutes").value) * 60,
    seconds = timePassed(),
    done = seconds >= limit;
  const display = $("#timer");
  display.textContent = clockText(limit - seconds);
  $('input[name="seconds"]').value = String(seconds);
  if (done && start) {
    clearInterval(timerId);
    start = 0;
    elapsed = limit * 1000;
    toast("计时结束，慢慢写下观察。");
  }
  $("#minutes").disabled = !!(elapsed || start);
  $('[data-act="start"]').textContent = done
    ? "已完成"
    : start
      ? "暂停"
      : elapsed
        ? "继续"
        : "开始";
  $('[data-act="start"]').disabled = done;
}
function stopTimer() {
  clearInterval(timerId);
  timerId = 0;
  elapsed = 0;
  start = 0;
}
function toggleTimer() {
  if (start) {
    elapsed += performance.now() - start;
    start = 0;
    clearInterval(timerId);
  } else {
    start = performance.now();
    timerId = setInterval(tick, 250);
  }
  tick();
}
function leave() {
  if (!dirty && !start) return true;
  return window.confirm(
    "还有未保存的内容或计时。离开后将放弃本次编辑，确定离开吗？",
  );
}
const homeRoute = () => ({ page: "今日", day: today() });
async function render(route, method = "push") {
  const seq = ++revision,
    page = route.page,
    d = route.day || today();
  const validTopic = Object.hasOwn(themes, route.topic)
    ? route.topic
    : dayTopic(d);
  const target = {
    ...state,
    page,
    day: d,
    month: route.month || d,
    topic: validTopic,
    step: Number(route.step || 0),
    id: Number(route.id) || null,
    current: null,
  };
  let content;
  if (page === "今日") {
    const cal = await api("calendar", { day: d });
    content = home(target, cal);
  } else if (page === "三际录") {
    filters = route.filters || {
      ...fresh(),
      filter: route.filter || "全部",
      dayFilter: route.day || "",
    };
    content = historyView(target.rows, filters);
  } else if (page === "观修") {
    if (d > today()) target.day = today();
    content = practice(validTopic, target.day, target.step);
  } else if (page === "回看") {
    const r = target.rows.find((v) => v.id === target.id);
    if (!r) throw new Error("需要先打开要回看的记录。");
    content = jot(today(), r);
  } else if (page === "随记") content = jot(d);
  else if (page === "来处") content = sources();
  else if (page === "备份") content = privacy(target);
  else if (page === "术数") content = toolsIndex(target.rows);
  else if (toolModes.includes(page)) {
    content = toolForm(page, target.rows);
    if (route.copy) {
      const source = await api("read", { id: Number(route.copy) });
      if (source.data.mode !== page || !["八字", "紫微", "易经"].includes(page))
        throw new Error("无法带入这份资料。");
      target.current = source;
    }
  } else if (page === "阅读") {
    const x = await api("read", { id: target.id });
    target.current = x;
    content = readPage(target.id, x, target.rows);
  } else throw new Error("入口无效，请回到今日。");
  if (seq !== revision) return;
  if (method === "push") history.pushState(route, "", "/");
  if (method === "replace") history.replaceState(route, "", "/");
  Object.assign(state, target);
  stopTimer();
  dirty = false;
  restoreFile = null;
  document.title = `${page === "阅读" ? "三际录" : page} · 三际观`;
  header();
  main.dataset.page = page;
  main.innerHTML = content;
  main.focus({ preventScroll: true });
  window.scrollTo({ top: 0, behavior: "instant" });
  if (page === "紫微") switchConversion($("form"));
  if (route.copy && target.current) {
    const form = $("form");
    const d = target.current.data;
    for (const field of form.elements) {
      if (!field.name || field.name === "confirmed") continue;
      if (field.type === "checkbox") field.checked = d[field.name] === "on";
      else if (field.name === "conversion")
        field.value = d.conversion || "manual";
      else if (Object.hasOwn(d, field.name)) field.value = d[field.name];
    }
    form.elements.title.value = "另算 · " + [...d.title].slice(0, 27).join("");
    form.insertAdjacentHTML(
      "beforebegin",
      note(
        "已带入原报告的资料。核实后修改并另存，本次会生成一条新记录，原报告不变。",
      ),
    );
    if (page === "紫微") {
      switchConversion(form);
      if (form.elements.conversion.value === "reference") await lunar(form);
    }
  }
  if (page === "易经") coinsChanged($("form"));
  if (page === "三际录" && filters.query) await showMatches();
  if (route.part === "calendar-info") {
    $("#calendar-info").focus();
    $("#calendar-info").scrollIntoView({ block: "start" });
  }
}
async function navigate(b) {
  const page = b.dataset.go;
  if (!leave()) return;
  if (page === "今日" || page === "三际录") await refresh();
  await render({ ...b.dataset, page });
}
async function refresh() {
  state.rows = await api("list");
}
async function showMatches() {
  const query = filters.query.trim(),
    seq = ++searchSeq;
  const ids = query
    ? new Set((await api("list", { query })).map((r) => r.id))
    : null;
  if (state.page !== "三际录" || seq !== searchSeq) return;
  history.replaceState(
    { page: "三际录", filters: { ...filters, query: "" } },
    "",
    "/",
  );
  $("#result-list").innerHTML = filtered(state.rows, filters, ids);
  for (const b of $$(".tag[data-filter]"))
    b.setAttribute("aria-pressed", String(b.dataset.filter === filters.filter));
}
async function save(form) {
  const mode = form.dataset.mode;
  if (mode === "观修") tick();
  const formData = new FormData(form),
    data = Object.fromEntries(formData);
  delete data.sources;
  data.mode = mode;
  const request = { data };
  if (mode === "回看") request.parent = state.id;
  const ids = formData.getAll("sources").map(Number);
  if (ids.length) request.sources = ids;
  if (mode === "紫微" && data.conversion === "reference") {
    if (!$("#lunar-out").textContent)
      throw new Error("请先点「对照农历」，核对换算结果。");
    for (const k of ["legal", "year", "month", "lunar", "hour"])
      data[k] = form.elements[k].value;
    if (form.elements.leap.checked) data.leap = "on";
  }
  const saved = await api("save", request);
  dirty = false;
  stopTimer();
  await refresh();
  await render({ page: "阅读", id: saved.id }, "replace");
  toast("已存入三际录");
}
async function lunar(form) {
  const field = form.elements;
  for (const k of ["day", "clock", "zone"])
    if (!field[k].reportValidity()) return;
  const values = () => ({
    day: field.day.value,
    clock: field.clock.value,
    zone: field.zone.value.trim(),
  });
  const snapshot = values();
  const ref = await api("lunar", snapshot);
  if (
    JSON.stringify(values()) === JSON.stringify(snapshot) &&
    field.conversion.value === "reference"
  )
    applyLunar(form, ref);
}
async function action(b) {
  const k = b.dataset.act,
    f = $("form");
  if (k === "lookup") {
    if (!$("#lookup")) {
      const cal = await api("calendar", { day: today() });
      main.insertAdjacentHTML("beforeend", lookupDialog(cal));
    }
    $("#lookup").showModal();
    return;
  }
  if (k === "close-lookup") {
    $("#lookup").close();
    return;
  }
  if (k === "jump-day") {
    const field = $("#lookup-field");
    if (!field.reportValidity() || !leave()) return;
    $("#lookup").close();
    await render({ page: "今日", day: field.value }, "replace");
    return;
  }
  if (k === "prompt") {
    setPrompt();
    return;
  }
  if (k === "start") {
    toggleTimer();
    return;
  }
  if (k === "reset") {
    stopTimer();
    tick();
    return;
  }
  if (k === "month") {
    state.month = b.dataset.month;
    $("#calendar").innerHTML = monthlyGrid(state.day, state.rows, state.month);
    return;
  }
  if (k === "today" || k === "day") {
    const fromMonth = !!b.closest("#calendar");
    await render({ page: "今日", day: b.dataset.day || today() }, "replace");
    if (fromMonth) {
      $("#calendar").scrollIntoView({ block: "nearest", behavior: "instant" });
      $("#calendar .chosen")?.focus({ preventScroll: true });
    }
    return;
  }
  if (k === "more") {
    filters.limit += 40;
    await showMatches();
    return;
  }
  if (k === "filter") {
    filters.limit = 40;
    filters.filter = b.dataset.filter;
    await showMatches();
    return;
  }
  if (k === "clear") {
    await render({ page: "三际录" }, "replace");
    return;
  }
  if (k === "print") {
    window.print();
    return;
  }
  if (k === "example") {
    if (
      dirty &&
      !window.confirm("使用虚构示例将替换这张表单上尚未保存的内容，继续吗？")
    )
      return;
    for (const [name, value] of Object.entries(examples[state.page]))
      f.elements.namedItem(name).value = value;
    if (state.page === "易经") coinsChanged(f);
    if (state.page === "紫微") {
      switchConversion(f);
      await lunar(f);
    }
    dirty = false;
    toast("已填入虚构示例，可以修改");
    return;
  }
  if (k === "coin") {
    const c = f.elements.namedItem(b.dataset.index);
    c.value = b.dataset.value
      ? (c.value + b.dataset.value).slice(0, 3)
      : c.value.slice(0, -1);
    dirty = true;
    coinsChanged(f);
    return;
  }
  if (k === "lunar") {
    await lunar(f);
    return;
  }
  if (k === "verify") {
    const result = await api("verify", { id: state.id });
    const msg = $("#proof-message");
    msg.hidden = false;
    msg.className = "verified";
    msg.textContent = result.message;
    return;
  }
  if (k === "again") {
    const saved = await api("again", { id: state.id });
    await refresh();
    await render({ page: "阅读", id: saved.id });
    toast("已另存重算结果，原卷保留");
    return;
  }
  if (k === "raw") {
    $("#raw").innerHTML =
      detail("输入快照", state.current.requests) +
      detail("结果与重放轨迹", state.current.results);
    b.hidden = true;
    return;
  }
  if (k === "download") {
    const data = await api("export", {}, true);
    const url = URL.createObjectURL(data),
      a = document.createElement("a");
    a.href = url;
    a.download = `sanjiguan-${state.book.name}-${today()}.json`;
    document.body.append(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 30000);
    toast(
      data.size > 64 * 1024 * 1024
        ? "超过 JSON 导入上限，请同时复制已关闭的 SQLite 文件。"
        : "已发起下载，请妥善保存明文备份。",
    );
    return;
  }
  if (k === "restore" && restoreFile) {
    const result = await api("restore", restoreFile);
    restoreFile = null;
    await refresh();
    await render({ page: "三际录" }, "replace");
    toast(`已恢复 ${result.count} 条记录`);
    return;
  }
}
async function inspect(file) {
  restoreFile = null;
  $("#inspect").textContent = "";
  if (!file) return;
  if (file.size > 64 * 1024 * 1024)
    throw new Error("文件超过 64 MiB，未导入。");
  const raw = await file.text();
  try {
    JSON.parse(raw);
  } catch {
    throw new Error("无法读取此 JSON 文件。原卷未改动。");
  }
  $("#inspect").textContent = "正在核对备份与重放结果…";
  const result = await api("inspect", raw);
  restoreFile = raw;
  $("#inspect").hidden = false;
  $("#inspect").className = "";
  $("#inspect").innerHTML =
    `<p>完整性校验通过，共 ${result.count} 条。</p><code>${esc(result.checksum)}</code>${state.rows.length ? "<p>本卷已有资料，只能校验。请用空卷恢复。</p>" : act("restore", "确认恢复到本卷", "btn primary")}`;
}
async function task(fn) {
  if (busy) return;
  busy = true;
  main.setAttribute("aria-busy", "true");
  try {
    clearProblem();
    await fn();
  } catch (e) {
    problem(e);
  } finally {
    busy = false;
    main.removeAttribute("aria-busy");
  }
}
document.addEventListener("click", (e) => {
  const b = e.target.closest("button[data-go],button[data-act]");
  if (!b || b.disabled) return;
  task(() => (b.dataset.go ? navigate(b) : action(b)));
});
main.addEventListener("submit", (e) => {
  e.preventDefault();
  task(() => save(e.target));
});
main.addEventListener("input", (e) => {
  const c = e.target;
  if (c.type === "search") {
    filters.query = c.value;
    filters.limit = 40;
    showMatches().catch(problem);
    return;
  }
  if (!c.form) return;
  clearProblem();
  if (c.id === "minutes") {
    stopTimer();
    tick();
    return;
  }
  dirty = true;
  if (state.page === "易经") coinsChanged(c.form);
  if (state.page === "紫微") {
    if (["zone", "clock", "day"].includes(c.name))
      $("#lunar-out").textContent = "";
    if (!["confirmed", "title", "target", "sex"].includes(c.name))
      c.form.elements.confirmed.checked = false;
  }
});
main.addEventListener("change", (e) => {
  const c = e.target;
  if (c.name === "conversion") switchConversion(c.form);
  if (c.id === "lookup-field") {
    const day = c.value;
    const out = $("#lookup-result");
    if (!c.checkValidity()) {
      out.textContent = "请填写 1901 至 2099 年的日期。";
      return;
    }
    api("calendar", { day })
      .then((cal) => {
        if (c.value === day) out.innerHTML = calendarDetails(cal);
      })
      .catch((e) => {
        out.textContent = e.message;
      });
    return;
  }
  if (c.id === "date-filter") {
    filters.dayFilter = c.value;
    filters.limit = 40;
    showMatches().catch(problem);
  }
  if (c.id === "import") task(() => inspect(c.files[0]));
});
window.addEventListener("popstate", (e) => {
  if (!leave()) {
    history.pushState(
      { page: state.page, day: state.day, topic: state.topic, id: state.id },
      "",
      "/",
    );
    return;
  }
  task(() => render(e.state || homeRoute(), "replace"));
});
window.addEventListener("beforeunload", (e) => {
  if (dirty || start) {
    e.preventDefault();
    e.returnValue = "";
  }
});
try {
  state.book = await api("state");
  await refresh();
  await render(homeRoute(), "replace");
} catch (e) {
  main.innerHTML =
    blank("本机卷未能打开", e.message) +
    note("请从当前启动窗口重新打开，不要把临时地址发给别人。");
}
