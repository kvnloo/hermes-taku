import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SENSITIVE = re.compile(
    r"/(?:Users|home|Volumes)/|(?:~|\.)/\.hermes/|[A-Za-z]:\\Users\\"
    r"|\b(?:\d{1,3}\.){3}\d{1,3}\b|\b[\w.-]+\.(?:local|internal|ts\.net)\b"
    r"|\bt_[0-9a-f]{8}\b|\b\d{8}_\d{6}_[0-9a-f]+\b"
    r"|(?im:^[ \t]*(?:device_)?serial\s*[:=]\s*['\"]?[A-Z0-9]{6,}\b)",
    re.IGNORECASE,
)


class PrivacyTests(unittest.TestCase):
    def test_tracked_paths_and_text_contain_no_private_markers(self):
        paths = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).split(b"\0")[:-1]
        self.assertIn(b"plugin.yaml", paths)
        for raw in paths:
            name = raw.decode("utf-8")
            path = ROOT / name
            with self.subTest(path=name):
                self.assertFalse(path.is_symlink())
                self.assertNotIn(path.suffix.lower(), {".pyc", ".pyo"})
                text = path.read_text(encoding="utf-8")
                self.assertNotIn("\0", text)
                self.assertIsNone(SENSITIVE.search(name), "private marker in tracked path")
                self.assertIsNone(SENSITIVE.search(text), "private marker in tracked file")

    def test_detector_flags_synthetic_private_markers(self):
        for marker in (
            "/" + "Users" + "/example",
            "100.64." + "10.20",
            "lab" + ".local",
            "t_" + "01234567",
            "serial: " + "FAKE1234",
        ):
            with self.subTest(marker=marker):
                self.assertIsNotNone(SENSITIVE.search(marker))
