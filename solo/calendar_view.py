"""A local, bounded civil date table. No ritual times or school-specific claims."""

from datetime import date, timedelta
from hashlib import sha256
from pathlib import Path

from lunar_python import Solar

START = date(1990, 1, 1)
END = date(2060, 12, 31)
TABLE = (Path(__file__).parent / "assets/phugpa.bin").read_bytes()
if (
    sha256(TABLE).hexdigest()
    != "d8c5a51706d61adad07f8d51f4db2b02efaab8cc0ab7514e1053f35647f490cc"
):
    raise RuntimeError("藏历对照表校验失败，请重新解压。")


def raw(day):
    if not START <= day <= END:
        return None
    i = (day - START).days * 4
    cycle, year, month, number = TABLE[i : i + 4]
    return dict(
        cycle=cycle,
        year=year,
        month=month & 127,
        leap=bool(month & 128),
        number=number & 127,
        first=bool(number & 128),
    )


def phugpa(day):
    value = raw(day)
    if not value:
        return None
    prior = raw(day - timedelta(days=1)) if day > START else None
    value["second"] = bool(prior and prior["first"])
    return value


def calendar_day(iso):
    d = date.fromisoformat(iso)
    result = {"day": d.isoformat(), "phugpa": phugpa(d)}
    if 1901 <= d.year <= 2099:
        result["chinese"] = Solar.fromYmd(d.year, d.month, d.day).getLunar().toString()
    return result
