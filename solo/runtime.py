"""Install nothing. Use only the three audited, portable Python wheels in this release."""

from hashlib import sha256
from pathlib import Path
import sys
import zoneinfo

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def use_local_packages():
    if sys.version_info < (3, 11):
        raise SystemExit("三际观需要 Python 3.11 或更高版本。建议使用 3.12。")
    wheels = HERE / "wheels"
    files = []
    for row in (wheels / "SHA256SUMS").read_text("ascii").splitlines():
        digest, name = row.split()
        path = wheels / name
        if not path.is_file() or sha256(path.read_bytes()).hexdigest() != digest:
            raise SystemExit("离线依赖不完整，请从原包重新解压。")
        files.append(str(path))
    sys.path[:0] = [str(ROOT), *files] + [
        str(ROOT / "packages" / p / "src")
        for p in ("sanji-engine", "upstream-adapters", "oracle-adapters")
    ]
    # Use the same tzdb for civil conversions on Windows, macOS and Linux.
    zoneinfo.reset_tzpath(())
    zoneinfo.ZoneInfo.clear_cache()
