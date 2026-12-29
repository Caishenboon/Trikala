"""Development comparison against a separate rational implementation (not packaged)."""

from datetime import date
from pathlib import Path
from hashlib import sha256
import sys

module = Path(sys.argv[1]).resolve()
assert module.name == "tibetan_calendar.py"
assert (
    sha256(module.read_bytes()).hexdigest()
    == "05fa24260561fa626cb359f3741ae6cacf1ef44b1220f75f160ce3e017692745"
)
sys.path.insert(0, str(module.parent))
from tibetan_calendar import tibetan_calendar_for_year

table = (Path(__file__).resolve().parents[2] / "solo/assets/phugpa.bin").read_bytes()
first = date(1990, 1, 1)
seen = set()
differences = []
for y in range(1990, 2061):
    for m in tibetan_calendar_for_year(y).months:
        for v in m.days:
            if not v.gregorian or v.gregorian.year != y:
                continue
            i = (v.gregorian - first).days
            assert i not in seen
            seen.add(i)
            c, n, month, day = table[4 * i : 4 * i + 4]
            left = (
                1027 + (c - 1) * 60 + n - 1,
                month & 127,
                bool(month & 128),
                day & 127,
                bool(day & 128),
            )
            right = (v.year, v.month, v.is_leap_month, v.day, v.is_leap_day)
            if left != right:
                differences.append((v.gregorian.isoformat(), left, right))
print(
    "Civil dates:",
    len(seen),
    "differing:",
    len(differences),
    "first differences:",
    differences[:5],
)
assert len(seen) * 4 == len(table)
assert not differences
