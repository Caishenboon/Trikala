"""Run desktop checks with no installed site packages, even in web CI."""
from pathlib import Path
import subprocess
import sys
import unittest


class DesktopRelease(unittest.TestCase):
    def test_offline_suite(self):
        subprocess.run(
            [sys.executable, "-B", "-S", "-X", "utf8", "-m", "unittest",
             "discover", "-s", "desktop_tests", "-t", "."],
            cwd=Path(__file__).resolve().parents[1],
            check=True,
        )
