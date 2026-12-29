"""Only fictional input and ephemeral profiles. Never open a user's default book."""

from contextlib import contextmanager
from dataclasses import dataclass
import http.client
import json
import os
from pathlib import Path
import signal
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


@dataclass(repr=False)
class Instance:
    origin: str
    key: str

    @property
    def link(self):
        return self.origin + "/#" + self.key

    def call(
        self,
        body=None,
        *,
        headers=None,
        path="/book",
        method="POST",
        omit=(),
        repeat=None,
    ):
        host = self.origin.removeprefix("http://")
        connection = http.client.HTTPConnection(host, timeout=45)
        try:
            data = json.dumps(body or {"action": "state"}, ensure_ascii=False).encode()
            meta = {
                "Host": host,
                "Origin": self.origin,
                "Content-Type": "application/json",
                "X-Launch": self.key,
                "Content-Length": str(len(data)),
            }
            meta.update(headers or {})
            connection.putrequest(
                method, path, skip_host=True, skip_accept_encoding=True
            )
            for name, value in meta.items():
                if name not in omit:
                    connection.putheader(name, value)
                    if repeat == name:
                        connection.putheader(name, value)
            connection.endheaders(data)
            r = connection.getresponse()
            payload = r.read()
            if payload and r.getheader("Content-Type").startswith("application/json"):
                payload = json.loads(payload)
            return r.status, payload, dict(r.getheaders())
        finally:
            connection.close()


@contextmanager
def launch(home, *args):
    home = Path(home)
    home.mkdir(exist_ok=True, parents=True)
    proc = subprocess.Popen(
        [
            sys.executable,
            "-I",
            "-X",
            "utf8",
            str(ROOT / "start_solo.py"),
            "--no-browser",
            *map(str, args),
        ],
        env={**os.environ, "HOME": str(home), "USERPROFILE": str(home)},
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        cwd=home,
    )
    try:
        for line in proc.stdout:
            if "http://127.0.0.1:" in line:
                origin, key = line.split()[-1].split("/#")
                yield Instance(origin, key)
                return
        raise RuntimeError(proc.stderr.read()[-500:])
    finally:
        if proc.poll() is None:
            proc.send_signal(signal.SIGINT) if os.name == "posix" else proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=5)
        proc.stdout.close()
        proc.stderr.close()
