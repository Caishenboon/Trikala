"""Capability-protected loopback only. No hosting, user accounts or cloud APIs."""

import argparse
import json
import os
from pathlib import Path
import re
import secrets
import sqlite3
import sys
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = Path(__file__).resolve().parent
if __name__ == "__main__":
    sys.path.insert(0, str(HERE.parent))
    from solo.runtime import use_local_packages

    use_local_packages()

from solo.analysis import InputError, check
from solo.book import Book, MAX_IMPORT, legacy_copy
from solo.demo import seed

ASSETS = {
    "/": ("index.html", "text/html"),
    "/style.css": ("style.css", "text/css"),
    "/assets/lamp.png": ("assets/lamp.png", "image/png"),
    "/assets/nocturne.png": ("assets/nocturne.png", "image/png"),
    "/assets/dawn.png": ("assets/dawn.png", "image/png"),
    "/assets/tibetan.woff2": ("assets/tibetan.woff2", "font/woff2"),
    "/assets/mark.svg": ("assets/mark.svg", "image/svg+xml"),
    **{
        "/" + n + ".js": (n + ".js", "text/javascript")
        for n in ["app", "ui", "practice", "tools", "records", "figures"]
    },
}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def setup(self):
        super().setup()
        self.connection.settimeout(15)

    def respond(self, code, data=b"", mime="application/json"):
        self.send_response(code)
        self.send_header("Cache-Control", "private, no-store")
        self.send_header(
            "Content-Type",
            mime
            + ("; charset=utf-8" if not mime.startswith(("font/", "image/")) else ""),
        )
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Robots-Tag", "noindex, nofollow, noarchive")
        self.send_header(
            "Permissions-Policy", "camera=(), microphone=(), geolocation=()"
        )
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        self.send_header("Cross-Origin-Opener-Policy", "same-origin")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'; object-src 'none'; connect-src 'self'",
        )
        self.end_headers()
        self.wfile.write(data)

    def allowed(self):
        return (
            self.client_address[0] == "127.0.0.1"
            and self.headers.get_all("Host") == [self.server.host]
            and not any(
                k.lower().startswith(("forwarded", "x-forwarded", "x-real-ip"))
                for k in self.headers
            )
        )

    def do_GET(self):
        if not self.allowed():
            return self.respond(403)
        asset = ASSETS.get(self.path)
        if not asset or not (HERE / asset[0]).is_file():
            return self.respond(404)
        return self.respond(200, (HERE / asset[0]).read_bytes(), asset[1])

    def do_POST(self):
        if (
            not self.allowed()
            or self.path != "/book"
            or self.headers.get_all("Origin") != ["http://" + self.server.host]
            or self.headers.get_all("Content-Type") != ["application/json"]
            or "Transfer-Encoding" in self.headers
            or len(self.headers.get_all("Content-Length", [])) != 1
            or len(self.headers.get_all("X-Launch", [])) != 1
            or not secrets.compare_digest(
                self.headers.get("X-Launch", "").encode(), self.server.key.encode()
            )
        ):
            return self.respond(403)
        try:
            size = int(self.headers["Content-Length"])
            if not 0 < size <= MAX_IMPORT + 4096:
                return self.respond(413)
            body = json.loads(self.rfile.read(size))
            if size > 65536 and body.get("action") not in ("restore", "inspect"):
                return self.respond(413)
            result = self.server.book.perform(body)
            encoded = json.dumps(result, ensure_ascii=False, allow_nan=False).encode()
        except InputError as exc:
            return self.respond(422, json.dumps({"error": str(exc)}).encode())
        except sqlite3.Error:
            return self.respond(
                503,
                json.dumps(
                    {"error": "无法读写本机资料。请核对磁盘空间与目录权限。"}
                ).encode(),
            )
        except Exception:
            return self.respond(
                422,
                json.dumps(
                    {
                        "error": "无法核对该输入或快照。请检查日期、时区与必填项，原记录未改动。"
                    }
                ).encode(),
            )
        return self.respond(200, encoded)


def serve(book, browser):
    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        server.host = "127.0.0.1:" + str(server.server_port)
        server.key = secrets.token_urlsafe(32)
        server.book = book
        link = "http://" + server.host + "/#" + server.key
        print(
            "三际观 · "
            + ("临时体验卷，只用虚构资料" if book.demo else "本机卷 " + book.name),
            flush=True,
        )
        print("请用本机浏览器打开，不要转发。按 Ctrl+C 停止服务。", link, flush=True)
        if browser:
            try:
                opened = webbrowser.open(link)
            except (OSError, webbrowser.Error):
                opened = False
            if not opened:
                print(
                    "浏览器未自动打开。请在本机浏览器复制打开上面的完整地址。",
                    flush=True,
                )
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            with book.lock:
                book.close()


def run():
    parser = argparse.ArgumentParser(
        prog="start_solo.py", description="三际观 · 个人单机版"
    )
    parser.add_argument(
        "--local", required=True, action="store_true", help=argparse.SUPPRESS
    )
    parser.add_argument(
        "--no-browser", action="store_true", help="由自己打开终端中的临时入口"
    )
    parser.add_argument("--book", default="main", help="独立资料卷名，字母数字或短横线")
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--demo", action="store_true", help="体验虚构样例，不读取本地资料，关闭后清空"
    )
    group.add_argument("--restore", type=Path, help="从本机 JSON 备份恢复到空卷")
    group.add_argument(
        "--import-v1", type=Path, help="从已关闭的第一版 SQLite 副本导入空卷"
    )
    args = parser.parse_args()
    os.umask(0o077)
    if args.demo:
        book = Book(":memory:", demo=True, name="demo")
        seed(book)
        return serve(book, not args.no_browser)
    check(
        re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,39}", args.book),
        "资料卷名请使用字母、数字、短横线或下划线。",
    )
    folder = Path.home() / ".sanjiguan" / "books"
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    path = folder / ("book-" + args.book + ".sqlite3")
    check(not path.is_symlink(), "不支持链接到其他文件的资料卷。")
    book = Book(path, name=args.book)
    if args.restore or args.import_v1:
        check(not book.rows(), "目标已有内容，请使用 --book 指定新的空卷。")
        if args.restore:
            check(args.restore.stat().st_size <= MAX_IMPORT, "备份过大。")
            envelope = json.loads(args.restore.read_text("utf-8"))
        else:
            envelope = legacy_copy(args.import_v1)
        print("已验证并导入", book.restore(envelope)["count"], "条记录。", flush=True)
    return serve(book, not args.no_browser)


if __name__ == "__main__":
    try:
        run()
    except InputError as exc:
        sys.exit(str(exc))
    except (OSError, sqlite3.Error, ValueError, KeyError, TypeError) as exc:
        sys.exit(
            "未能打开资料或导入备份。请核对路径、格式、权限与可用空间。"
            + type(exc).__name__
        )
