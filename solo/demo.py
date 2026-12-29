"""Synthetic notes only. The preview never touches a personal directory."""

from datetime import date, timedelta


def seed(book):
    today = date.today()

    def add(mode, title, offset=0, **values):
        if mode in ("观修", "记录", "随记"):
            values["day"] = (today - timedelta(days=offset)).isoformat()
        return book.perform(
            dict(action="save", data=dict(mode=mode, title=title, **values))
        )["id"]

    add(
        "观修",
        "等水烧开的几分钟",
        4,
        theme="precious",
        seconds="178",
        prompt="今天有哪些常被忽略的条件，让我有余地做一件重要的事？",
        note="早上有半小时安静。平常一坐下就去翻消息，今天给自己沏了壶茶，读完了搁置的几页。",
        intent="",
    )
    a = add(
        "记录",
        "溪流与桥",
        3,
        note="梦里看见溪水绕过石桥，没有明显的情绪。",
    )
    add(
        "八字",
        "示例城 · 四柱",
        day="2000-02-05",
        clock="12:30",
        place="示例城",
        lat="31.23",
        lon="121.47",
        zone="Asia/Shanghai",
    )
    add(
        "易经",
        "六次实投的记录",
        **dict(zip("123456", ["222", "223", "233", "333", "222", "233"])),
        stem="甲",
    )
    add("随记", "一场短雨", 2, note="小路还是那条小路。下了一场雨，墙角的青苔变亮了。")
    add(
        "观修",
        "先听完，再回答",
        1,
        theme="kindness",
        seconds="300",
        prompt="今天谁可能需要一点耐心，而不是一个答案？",
        note="朋友讲到搬家的烦恼，我几次想提建议。停下来以后，才听见他真正担心的是离开熟悉的街区。",
        intent="明晚打个电话，先听他说说新住处。",
    )
