import json
import os
import stat
import tempfile
import unittest
from pathlib import Path

from .launcher import launch


class LocalOnly(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)

    def test_port_trust_boundary(self):
        with launch(self.home) as app:
            self.assertTrue(app.origin.startswith("http://127.0.0.1:"))
            self.assertEqual(43, len(app.key))
            self.assertEqual(200, app.call()[0])
            for h in ("Origin", "Host", "Content-Length", "Content-Type", "X-Launch"):
                with self.subTest(header=h):
                    self.assertEqual(403, app.call(omit=[h])[0])
                    self.assertEqual(403, app.call(repeat=h)[0])
            for headers in [
                {"Host": "localhost"},
                {"Host": "example.invalid"},
                {"Origin": "null"},
                {"Origin": "https://example.invalid"},
                {"X-Launch": "expired"},
                {"Content-Type": "text/plain"},
                {"Forwarded": "for=127.0.0.1"},
                {"X-Real-IP": "127.0.0.1"},
                {"X-Forwarded-Host": "example.invalid"},
                {"Transfer-Encoding": "chunked"},
            ]:
                self.assertEqual(403, app.call(headers=headers)[0])
            self.assertEqual(413, app.call(headers={"Content-Length": "-1"})[0])
            self.assertEqual(
                413, app.call(headers={"Content-Length": str(65 * 1024 * 1024)})[0]
            )
            self.assertEqual(404, app.call(method="GET")[0])
            for path in (
                "/.env",
                "/solo/server.py",
                "/../start_solo.py",
                "/assets/phugpa.bin",
                "/" + next(self.home.rglob("*.sqlite3")).name,
            ):
                self.assertEqual(404, app.call(path=path, method="GET")[0])
            status, body, h = app.call(method="GET", path="/")
            self.assertEqual(200, status)
            self.assertNotIn(app.key.encode(), body)
            self.assertIn("frame-ancestors 'none'", h["Content-Security-Policy"])
            self.assertIn("connect-src 'self'", h["Content-Security-Policy"])
            self.assertIn("no-store", h["Cache-Control"])
            self.assertEqual("no-referrer", h["Referrer-Policy"])

    def test_restart_and_key_rotation(self):
        note = {"mode": "随记", "title": "虚构", "day": "2024-02-01", "note": "一行"}
        with launch(self.home) as old:
            self.assertEqual(200, old.call({"action": "save", "data": note})[0])
            self.assertEqual(
                422, old.call({"action": "save", "data": {**note, "note": "  "}})[0]
            )
            backup = old.call({"action": "export"})[1]
            self.assertEqual(1, backup["count"])
        with launch(self.home) as app:
            self.assertNotEqual(old.key, app.key)
            self.assertEqual(403, app.call(headers={"X-Launch": old.key})[0])
            self.assertEqual(note, app.call({"action": "read", "id": 1})[1]["data"])
        db = self.home / ".sanjiguan" / "books" / "book-main.sqlite3"
        self.assertTrue(db.is_file())
        if os.name == "posix":
            for file in (db, db.parent, db.parent.parent):
                self.assertFalse(stat.S_IMODE(file.stat().st_mode) & 0o077)
        export = self.home / "虚构.json"
        export.write_text(json.dumps(backup), encoding="utf-8")
        with launch(self.home, "--book", "copy", "--restore", export) as app:
            self.assertEqual(backup, app.call({"action": "export"})[1])
        with self.assertRaisesRegex(RuntimeError, "目标已有内容"):
            with launch(self.home, "--restore", export):
                self.fail("A non-empty destination must never be overwritten")

    def test_demo_and_no_remote_bind_option(self):
        with launch(self.home, "--demo") as app:
            self.assertEqual({"demo": True, "name": "demo", "count": 6}, app.call()[1])
            backup = app.call({"action": "export"})[1]
            self.assertEqual(422, app.call({"action": "restore", "backup": backup})[0])
        self.assertFalse((self.home / ".sanjiguan").exists())
        for args in (
            ("--host", "0.0.0.0"),
            ("--book", "../outside"),
            ("--demo", "--restore", "missing.json"),
        ):
            with self.assertRaises(RuntimeError):
                with launch(self.home, *args):
                    self.fail("Invalid flag should never launch")
