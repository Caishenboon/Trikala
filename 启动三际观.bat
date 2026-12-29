@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0" || exit /b 1
where py >nul 2>&1
if not errorlevel 1 (
    py -3 -I -B -S -X utf8 start_solo.py %*
    goto finished
)
where python >nul 2>&1
if errorlevel 1 (
    echo 未找到 Python。请安装带 SQLite 的 Python 3.11 或更新版本，再打开本文件。
    pause
    exit /b 1
)
python -I -B -S -X utf8 start_solo.py %*
:finished
if errorlevel 1 (
    echo 请检查 Python 版本和完整解压的文件夹。
    pause
    exit /b 1
)
endlocal
