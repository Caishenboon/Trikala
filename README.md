# Trikala · 三际观

**English** · [简体中文](README.zh-CN.md) · [Download the desktop edition](https://github.com/Caishenboon/Trikala/releases/latest)

What did you notice today? What would you like to do differently tomorrow?

Trikala is a private desktop journal with a Chinese interface. Begin with a reflection, write down one intention, and return to it later. The journal draws on public Nyingma teachings on the four thoughts that turn the mind and on compassion. A separate workspace offers traditional Chinese charts and the I Ching.

![Trikala 2 desktop home with a daily reflection, three chart shortcuts and a calendar](docs/desktop/home.png)

## Start offline

Download **Trikala-2.0.0-Desktop.zip** from [Releases](https://github.com/Caishenboon/Trikala/releases), then extract the entire folder. You need [Python 3.11 or newer](https://www.python.org/downloads/) with SQLite and a modern browser. Python dependencies, illustrations, and calendar data are included. No account, API key, Docker, Node.js, or database server is required.

| Platform | Launch from the extracted folder |
|---|---|
| Windows | Double-click `启动三际观.bat` or run `py -3 start_solo.py` |
| macOS | Open `启动三际观.command` or run `sh ./启动三际观.command` |
| Linux | Run `python3 start_solo.py` |

To try fictional entries in memory, run `python3 start_solo.py --demo` (Windows users can substitute `py -3`). The app opens your browser on a temporary loopback address. Keep the address private and stop the process with Ctrl+C. Closing the tab alone leaves the process running.

## Explore the desktop

- **今日 · Today** displays a daily question, pending reflections, and a calendar. Look up Gregorian, Chinese lunar, and Phugpa dates.
- **观修 · Reflection** offers a quiet timer and space to write. Return to an intention without scoring the day.
- **术数 · Charts** calculates BaZi and a limited San He Zi Wei chart, or records six physical three-coin throws for an I Ching reading.
- **三际录 · Journal** lets you search, replay the original result, and compare it with a new analysis.

| Reflection | Four Pillars |
|---|---|
| ![Timed reflection and writing](docs/desktop/reflection.png) | ![Four Pillars and solar terms](docs/desktop/bazi.png) |
| **Zi Wei Dou Shu** | **I Ching** |
| ![Twelve palaces](docs/desktop/ziwei.png) | ![Hexagrams with marked moving lines](docs/desktop/yijing.png) |

All screenshots show fictional data. Calculations run locally without AI. The [methods and comparisons](research/ALGORITHMS.md) describe what can be reproduced and where schools differ. Symbolic readings cannot establish a past life or validate predictions.

## Data and upgrades

The default SQLite book lives in `~/.sanjiguan/books/book-main.sqlite3`. Books and JSON backups are **unencrypted**. Protect your computer and exported files. Under **资料与备份**, export JSON before upgrading. Start a separate empty book with `python3 start_solo.py --book restored`, validate the backup there, restore it, then compare entries and replay a report. Keep the original until verified.

The [v1 web release](https://github.com/Caishenboon/Trikala/releases/tag/v1.0.0) used accounts and PostgreSQL. Desktop does not access or migrate that database. The full repository retains historical web files and regression tests at their original paths. Use `start_solo.py` for v2. The desktop ZIP omits the web stack.

## Verification and licensing

Run `python3 -X utf8 -S -m unittest discover -s desktop_tests -t .` from the extracted folder. See [desktop checks](research/CHECKS.md), [design and sources](research/DESIGN.md), and [third-party licenses](THIRD_PARTY_NOTICES.md).

Original software uses [AGPL-3.0-or-later](LICENSE). Original rule data, methodology documents, and non-software knowledge structures use CC BY-SA 4.0. Third-party materials retain their licenses. See the [trademark policy](TRADEMARKS.md).
