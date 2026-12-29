"""Optional desktop acceptance with Playwright. Entirely synthetic, isolated homes."""

from contextlib import contextmanager
from datetime import date, timedelta
import json
from hashlib import sha256
import os
from pathlib import Path
import shutil
import sys
import tempfile

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from desktop_tests.launcher import launch
from desktop_tests.test_book import make_v1


class Desktop:
    def __init__(self, page, folder):
        self.p = page
        self.folder = folder
        self.errors = []
        self.external = []
        self.pages = set()
        self.shots = []
        self.requests = 0
        self.origin = None
        self.audit = os.environ.get("AXEJS")
        self.violations = {}
        if self.audit:
            source = Path(self.audit).read_bytes()
            assert (
                sha256(source).hexdigest()
                == "66a8aaa95a8b044a7fd74a5435873bf04ff65a1ca75567c921b7509742085a14"
            ), "Expected axe-core 4.12.1"
            page.add_init_script(script=source.decode("utf-8"))
        page.set_default_timeout(6500)
        page.on("pageerror", lambda error: self.errors.append(str(error)[:300]))
        page.on(
            "console",
            lambda m: (
                self.errors.append(m.text.split("#")[0][:250])
                if m.type == "error"
                and not m.text.startswith("Failed to load resource")
                else None
            ),
        )
        page.route("**/*", self.route)

    def route(self, route):
        if route.request.url.startswith(self.origin + "/"):
            self.requests += 1
            route.continue_()
        else:
            self.external.append(route.request.resource_type)
            route.abort()

    def open(self, app):
        self.origin = app.origin
        self.p.goto(app.link)
        self.p.locator(".landscape").wait_for()
        assert self.p.url == self.origin + "/"
        self.p.evaluate("document.fonts.ready")
        expect(self.p.locator(".landscape h1")).to_have_text("愿众生找到自己的路。")
        expect(self.p.locator(".landscape [lang=en]")).to_have_text("May all beings find their own path.")
        assert not self.p.locator("#question, [data-act=prompt]").count()
        self.check()

    def check(self):
        self.p.locator("main[aria-busy]").wait_for(state="detached")
        assert not self.errors, self.errors
        assert not self.external, self.external
        self.pages.add(self.p.title())
        width = self.p.evaluate("({width:innerWidth,body:document.body.scrollWidth})")
        assert width["body"] <= width["width"], (width, self.p.title())
        errors = self.p.evaluate("""[...document.querySelectorAll('button,input,select,textarea')].filter(b=>{
        const r=b.getBoundingClientRect()
        return r.width>0 && (r.x < -1 || r.right>innerWidth+1 || r.height==0)
        }).map(b=>b.name||b.innerText.slice(0,25))""")
        assert not errors, errors

    def shot(self, name, full=True):
        self.check()
        if self.audit:
            findings = self.p.evaluate("""async () => {
              const outcome = await axe.run(document,{runOnly:{type:"tag", values:["wcag2a","wcag2aa","wcag21a","wcag21aa","wcag22aa"]}})
              return outcome.violations.map(rule=>({id:rule.id,nodes:rule.nodes.map(node=>({selector:node.target,reason:node.failureSummary}))}))
            }""")
            print("axe", name, json.dumps(findings, ensure_ascii=False), flush=True)
            if findings:
                self.violations[name] = findings
        if not self.folder:
            return
        self.p.locator("#toast").wait_for(state="hidden")
        self.p.evaluate("document.fonts.ready")
        scroll = self.p.evaluate("window.scrollY")
        if full:
            self.p.evaluate("window.scrollTo(0,0)")
        self.p.screenshot(
            path=self.folder / (name + ".png"), full_page=full, animations="disabled"
        )
        if full:
            self.p.evaluate("y => window.scrollTo(0, y)", scroll)
        self.shots.append(name)

    def click(self, selector):
        self.p.locator(selector).first.click()
        self.check()

    def action(self, k):
        self.click('[data-act="' + k + '"]')

    def goto(self, page):
        self.click('nav [data-go="' + page + '"]')

    def field(self, k):
        return self.p.locator('[name="' + k + '"]').first

    def submit(self, ok=True):
        self.click("button[type=submit]")
        if ok:
            self.p.locator(".reader").wait_for()
        else:
            self.p.locator(".form-error:visible").wait_for()

    def has(self, text):
        expect(self.p.locator("main")).to_contain_text(text)

    def tool(self, mode, example=False):
        self.goto("术数")
        self.click('main [data-go="' + mode + '"]')
        if example:
            self.action("example")

    def replay(self):
        self.action("verify")
        self.has("重放一致")

    def close_overlay(self):
        self.p.locator("#toast").wait_for(state="hidden")

    def demo(self, app):
        self.open(app)
        p = self.p
        self.shot("01-今日")
        assert p.locator(".quick-tool .engraving").count() == 3
        for mode in ("八字", "紫微", "易经"):
            self.click(f'.quick-tool[data-go="{mode}"]')
            assert p.locator("form").get_attribute("data-mode") == mode
            self.goto("今日")
        for w, h in [(1024, 768), (1280, 800), (900, 780), (1680, 1050)]:
            p.set_viewport_size(dict(width=w, height=h))
            self.check()
            if w == 1280:
                self.shot("02-笔记本", False)
        p.set_viewport_size(dict(width=1440, height=960))
        self.action("lookup")
        p.locator("#lookup-field").fill("2024-05-23")
        self.has("藏历四月十五")
        self.has("农历二〇二四年四月十六")
        self.shot("02b-三历查日", False)
        self.action("jump-day")
        self.has("2024年5月23日")
        self.action("lookup")
        p.locator("#lookup-field").fill("2024-03-24")
        self.has("重日二")
        self.action("close-lookup")
        self.action("today")
        self.action("month")
        self.click('[data-act="month"][aria-label="下个月"]')
        self.action("today")
        self.click(".month button.marked:not(.chosen)")
        self.has("的记录")
        self.click(".group [data-go=三际录]")
        self.has("共")
        self.goto("今日")
        self.click(".dharma-day")
        self.has("Phugpa")
        assert p.locator('a[target="_blank"][rel*="noreferrer"]').count() >= 6
        self.shot("03-来处")
        self.goto("今日")
        self.click(".golden")
        assert self.p.evaluate(
            'document.fonts.ready.then(()=>document.fonts.check("19px Tibetan","བློ"))'
        )
        text = p.locator("#question").inner_text()
        self.action("prompt")
        selected = p.locator("#question").inner_text()
        assert selected != text
        assert self.field("prompt").input_value() == selected
        self.has("静坐计时")
        for k in ("precious", "change", "cycle", "action", "kindness", "change"):
            self.click('.topics [data-topic="' + k + '"]')
            assert self.field("theme").input_value() == k
        self.action("prompt")
        self.action("start")
        expect(p.locator("#timer")).not_to_have_text("03:00")
        self.action("start")
        assert int(self.field("seconds").input_value()) >= 1
        self.action("start")
        self.action("reset")
        assert self.field("seconds").input_value() == "0"
        p.locator("#minutes").select_option("5")
        assert p.locator("#timer").inner_text() == "05:00"
        self.field("note").fill(
            "旧车站围起了施工的蓝布。小时候回家的那条路，下个月就要换个方向走了。"
        )
        self.field("intent").fill("周末回去走一遍，给旧站台画一张小画。")
        self.field("title").fill("走过旧车站")
        self.shot("04-观修书写")
        self.click('.utilities [data-act="lookup"]')
        p.once("dialog", lambda dialog: dialog.dismiss())
        self.action("jump-day")
        self.action("close-lookup")
        assert self.field("title").input_value() == "走过旧车站"
        p.once("dialog", lambda dialog: dialog.dismiss())
        self.goto("术数")
        self.has("此刻的观察")
        self.submit()
        self.has("走过旧车站")
        self.click('main [data-go="回看"]')
        self.field("outcome").select_option("已做到")
        self.field("note").fill("傍晚到了车站。站牌还在，画了十分钟。")
        self.shot("05-回看")
        self.submit()
        self.click(".origin-note [data-go=阅读]")
        self.has("后续回看")
        self.has("已做到")
        self.shot("06-回看关联")
        self.goto("今日")
        self.click(".review-group [data-go=回看]")
        self.field("outcome").select_option("继续观察")
        self.field("note").fill("聊过一会儿，约好下周再打电话。")
        self.submit()
        self.goto("三际录")
        self.click('[data-filter="待回看"]')
        self.has("先听完")
        assert "旧车站" not in p.locator("#result-list").inner_text()
        self.click(".book-btn")
        self.has("体验卷不接受备份导入")
        assert p.locator("input[type=file]").count() == 0
        self.shot("07-体验卷隐私")
        self.goto("三际录")
        self.click('[data-id="3"]')
        self.click('[data-copy="3"]')
        assert self.field("clock").input_value() == "12:30"
        self.field("clock").fill("23:00")
        self.submit()
        self.has("时柱有分歧")
        self.replay()
        assert app.call({"action": "read", "id": 3})[1]["data"]["clock"] == "12:30"
        self.tool("紫微", True)
        self.field("confirmed").check()
        self.submit()
        self.click("[data-copy]")
        assert not self.field("confirmed").is_checked()
        self.field("day").fill("2023-03-22")
        self.action("lunar")
        self.field("confirmed").check()
        self.field("title").fill("闰二月初一 · 同月法")
        self.submit()
        self.has("另有按次月")
        self.replay()
        self.shot("07b-闰月口径")
        self.goto("三际录")
        self.click('[data-id="4"]')
        self.click('[data-copy="4"]')
        assert self.field("1").input_value() == "222"
        self.submit()
        self.has("解 之 节")
        print(
            "PASS demo, fonts, journal, 5 themes, timer, review, dates and desktop resizing",
            flush=True,
        )

    def personal(self, app, folder):
        self.open(app)
        p = self.p
        self.shot("08-全新空卷")
        self.tool("命势")
        self.has("还没有可使用的素材")
        self.shot("09-素材空态")
        self.goto("今日")
        self.click('main [data-go="随记"]')
        self.field("title").fill("渡口的午后")
        paragraphs = [
            "河岸的步道一直修到渡口，旧候船室也换了颜色。小时候等船，有时能看见有人在窗外卖一筐橘子。那时哪有这么多椅子，我们就把书包垫在石阶上。",
            "今天是为了看一棵树去的。记得它伸到水边，叶子细长，一有风就翻出一层银白。一路走过去，岸边只有几根重新刷过漆的栏杆。我忍不住怀疑是不是记错了路。",
            "看见一个老人正收起鱼竿，我问他这里从前有没有一棵柳树。他想了一会儿，朝上游指了指。顺着那方向再走一段，果然看见一片树荫。原来渡口向下游移了几百米。",
            "树还在，河也还在，站着看它们的地方却已经变了。回家前给母亲打了个电话，问起从前上船的事。她说我总是嫌那条路太远。",
        ]
        text = (
            "\\n\\n".join(paragraphs * 4).replace("\\n", "\n")
            + "<img src=x onerror=alert(1)>"
            + "甲" * 120
        )
        self.field("note").fill(text[:1950])
        self.submit()
        self.has("<img src=x onerror=alert(1)>")
        assert not p.locator("main img").count()
        self.shot("10-长文", False)
        self.goto("术数")
        self.shot("11-术数")
        self.tool("八字", True)
        for name, value in (
            ("day", "2024-03-10"),
            ("clock", "02:30"),
            ("zone", "America/New_York"),
        ):
            self.field(name).fill(value)
        self.submit(False)
        self.has("跳时而不存在")
        self.shot("12-夏令时错误")
        self.field("day").fill("2024-11-03")
        self.field("clock").fill("01:30")
        self.submit(False)
        self.has("两种可能")
        self.field("clock").fill("")
        self.submit(False)
        self.has("不能可靠枚举")
        self.field("zone").fill("Asia/Shanghai")
        self.field("day").fill("2024-02-04")
        self.field("clock").fill("16:27")
        self.field("title").fill("立春前后 · 两套口径")
        self.submit()
        self.has("年、月柱有分歧")
        self.has("甲辰")
        self.has("癸卯")
        self.replay()
        assert p.locator(".pillars strong").all_text_contents() == ["甲辰", "丙寅", "戊戌", "庚申"]
        for tile in p.locator(".pillars > div").all():
            box = tile.bounding_box()
            text = tile.locator("strong").bounding_box()
            assert abs(box["x"] + box["width"] / 2 - text["x"] - text["width"] / 2) < 1
        self.shot("13-四柱节气对照")
        self.action("again")
        self.has("重算前的原报告")
        self.replay()
        self.click(".proof details:nth-of-type(2) summary")
        self.shot("14-重算与指纹")
        self.click(".proof details.snapshot summary")
        self.action("raw")
        self.has("结果与重放轨迹")
        self.click("#raw details summary")
        self.has("bazi-four-pillars")
        self.tool("八字", True)
        self.field("day").fill("2024-02-04")
        self.field("clock").fill("")
        self.field("title").fill("时刻未知 · 跨立春")
        self.submit()
        self.has("13 组候选")
        self.has("原规则只在区间起点取样")
        self.replay()
        self.shot("15-时刻未知")
        self.tool("八字", True)
        self.field("clock").fill("23:00")
        self.submit()
        self.has("时柱有分歧")
        self.replay()
        self.tool("紫微", True)
        self.has("正月初一")
        self.field("confirmed").check()
        self.shot("16-紫微核对")
        self.field("day").fill("2000-02-06")
        assert not self.field("confirmed").is_checked()
        self.field("day").fill("2000-02-05")
        self.action("lunar")
        self.field("confirmed").check()
        self.submit()
        self.has("命宫在寅")
        self.has("武曲 · 天相")
        assert p.locator(".palaces>div").count() == 12
        assert p.locator(".palaces [data-branch=寅]").inner_text().startswith("命宫")
        assert (
            p.locator(".palaces [data-branch=巳]").bounding_box()["y"]
            < p.locator(".palaces [data-branch=寅]").bounding_box()["y"]
        )
        self.replay()
        assert p.locator(".palaces [data-branch=午] .annual-mark").count() == 1
        self.shot("17-紫微十二宫")
        self.tool("紫微", True)
        self.field("conversion").select_option("manual")
        self.field("legal").fill("2000-02-05T00:30:00+08:00")
        for name, value in (("year", "2000"), ("month", "1"), ("lunar", "1")):
            self.field(name).fill(value)
        self.field("hour").select_option("0")
        self.field("confirmed").check()
        self.submit()
        self.has("手核农历")
        self.replay()
        self.tool("易经", True)
        for i, value in enumerate(("222", "223", "233", "333", "222", "233"), 1):
            assert self.field(str(i)).input_value() == value
        self.click('[data-index="1"]:not([data-value])')
        self.click('[data-index="1"][data-value="2"]')
        assert self.field("1").input_value() == "222"
        self.shot("18-三钱实投")
        self.submit()
        self.has("解 之 节")
        self.has("戊寅")
        self.replay()
        base, changed = p.locator(".hexagram").all()
        assert base.locator(".moving").count() == 3
        assert base.get_attribute("aria-label").count("动") == 3
        assert changed.locator(".moving").count() == 0
        self.shot("19-京房纳甲")
        self.tool("易经", True)
        self.field("stem").select_option("")
        for i in range(1, 7):
            self.field(str(i)).fill("223")
        self.submit()
        self.has("乾 · 静卦")
        assert p.locator(".hexagram").count() == 1
        assert not p.locator(".hexagram .moving").count()
        self.shot("19b-静卦")
        self.has("未指定日干")
        self.replay()
        self.p.set_viewport_size(dict(width=1280, height=850))
        for i, year in enumerate([2021, 2022, 2024]):
            self.tool("记录", True)
            self.field("day").fill(str(year) + "-02-03")
            assert not p.locator("[name=direction], [name=tags], [name=kind]").count()
            self.field("title").fill(["种下树苗", "雨过石桥", "约定取消"][i])
            self.field("note").fill(
                ["一起种了三棵树。", "在梦里过桥。", "取消了当时的约定。"][i]
            )
            self.submit()
        for mode in ("命势", "六象", "缘契", "宿世", "中阴"):
            self.tool(mode)
            if mode == "命势":
                self.submit(False)
                self.has("请逐条选择研究记录")
            sources = p.locator('input[name="sources"]')
            assert sources.count() == 3
            for check in sources.all():
                check.check()
            self.submit()
            self.replay()
            self.has("资料不足")
            self.click(".report details summary")
            self.has("2021-02-03")
            self.has("2024-02-03")
            if mode == "命势":
                self.shot("20-日期回顾")
            elif mode == "六象":
                self.shot("21-六象")
            elif mode == "宿世":
                self.shot("22-象征边界")
        self.goto("三际录")
        self.shot("23-历史", False)
        p.locator("input[type=search]").fill("立春前后")
        self.has("共 2 条")
        self.shot("24-搜索")
        p.locator("input[type=search]").fill("查不到的虚构文字")
        self.has("没有找到")
        self.action("clear")
        self.click('[data-filter="素材"]')
        self.has("共 3 条")
        p.locator("#date-filter").fill("2022-02-03")
        self.has("共 1 条")
        self.has("雨过石桥")
        self.action("clear")
        self.click(".book-btn")
        self.shot("25-备份说明")
        backup = folder / "example.json"
        with p.expect_download() as info:
            self.action("download")
        info.value.save_as(backup)
        payload = json.loads(backup.read_text(encoding="utf-8"))
        assert payload["count"] == 17, payload["count"]
        p.locator("#import").set_input_files(backup)
        self.has("只能校验")
        assert not p.locator("[data-act=restore]").count()
        print(
            "PASS actual save, browse, reports, errors, unknown time, 8 replays, compare, search, 17-item JSON",
            flush=True,
        )
        return backup, payload

    def recover(self, app, backup, payload):
        self.open(app)
        self.click(".book-btn")
        p = self.p
        bad = backup.with_name("changed.json")
        bad.write_text(json.dumps(dict(payload, sha256="0" * 64)), encoding="utf-8")
        p.locator("#import").set_input_files(bad)
        self.has("校验失败")
        self.shot("26-备份损坏")
        p.locator("#import").set_input_files(backup)
        self.has("完整性校验通过")
        self.shot("27-空卷恢复")
        self.action("restore")
        self.has("共 17 条")
        assert app.call({"action": "export"})[1] == payload
        self.click(".entry-row")
        self.replay()
        print(
            "PASS reject corrupt backup, restore from real browser download and replay",
            flush=True,
        )

    def imported(self, app):
        self.open(app)
        self.click('[data-go="阅读"][data-id="2"]')
        self.has("旧版 1.0")
        self.replay()
        self.action("again")
        self.has("仅整理了所选记录的日期")
        self.replay()
        self.shot("28-原版重算差异")
        print("PASS read-only V1 import, replay, dates-only reanalysis", flush=True)


def main():
    if not __debug__:
        raise SystemExit("Run without -O")
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
        profile = Path(tmp)
        dest = Path(os.environ["SHOTS"]).resolve() if os.environ.get("SHOTS") else None
        if dest:
            dest.mkdir(parents=True, exist_ok=True)
        exe = os.environ.get("CHROMIUM") or shutil.which("chromium")
        browser = pw.chromium.launch(executable_path=exe)
        page = browser.new_page(
            viewport={"width": 1440, "height": 960},
            locale="zh-CN",
            timezone_id="Asia/Shanghai",
            accept_downloads=True,
            service_workers="block",
        )
        ui = Desktop(page, dest)
        print("Chromium", browser.version, flush=True)
        try:
            with launch(profile, "--demo") as app:
                ui.demo(app)
            with launch(profile) as app:
                backup, payload = ui.personal(app, profile)
            with launch(profile) as app:
                ui.open(app)
                ui.goto("三际录")
                ui.has("共 17 条")
                ui.click(".entry-row")
                ui.replay()
                assert app.call({"action": "export"})[1] == payload
                print("PASS original book unchanged after service restart", flush=True)
            with launch(profile, "--book", "copy") as app:
                ui.recover(app, backup, payload)
            old = profile / "synthetic-v1.sqlite3"
            make_v1(old)
            with launch(profile, "--book", "old", "--import-v1", old) as app:
                ui.imported(app)
            assert not ui.violations, list(ui.violations)
            print(
                json.dumps(
                    dict(
                        pages=sorted(ui.pages),
                        externalRequests=ui.external,
                        errors=ui.errors,
                        localRequests=ui.requests,
                        screenshots=ui.shots,
                    ),
                    ensure_ascii=False,
                )
            )
        except Exception:
            print(page.title(), page.locator("main").inner_text()[-420:], ui.errors)
            raise
        finally:
            browser.close()


if __name__ == "__main__":
    main()
