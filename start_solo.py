"""三际观 · 单机入口。无需安装依赖，也不读取任何 .env 文件。"""

import os
import sys
import runpy
from pathlib import Path


def main():
    if sys.version_info < (3, 11):
        sys.exit("请使用 Python 3.11 或更新版本启动三际观。推荐 3.12。")
    root = Path(__file__).resolve().parent
    if (
        sys.flags.isolated
        and sys.flags.no_site
        and sys.flags.dont_write_bytecode
        and sys.flags.utf8_mode
    ):
        sys.argv[1:1] = ["--local"]
        runpy.run_path(str(root / "solo/server.py"), run_name="__main__")
        return
    # Keep optional import paths relative to the caller. Child imports ignore
    # PYTHONPATH, user packages, site hooks and cwd.
    command = [
        sys.executable,
        "-I",
        "-B",
        "-S",
        "-X",
        "utf8",
        str(root / "solo/server.py"),
        "--local",
        *sys.argv[1:],
    ]
    if os.name == "nt":
        # The Windows C runtime would otherwise split filenames at spaces.
        from subprocess import list2cmdline

        command = [list2cmdline([part]) for part in command]
    os.execv(sys.executable, command)


if __name__ == "__main__":
    main()
