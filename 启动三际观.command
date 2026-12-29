#!/bin/sh
cd "$(dirname "$0")" || exit 1
if ! command -v python3 >/dev/null 2>&1; then
    echo "未找到 Python。请安装带 SQLite 的 Python 3.11 或更新版本。"
    exit 1
fi
exec python3 -I -B -S -X utf8 start_solo.py "$@"
