"""Smoke tests for the public desktop/headless entry point."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class CliTests(unittest.TestCase):
    def test_headless_runs_outside_project_directory(self):
        # Absolute paths and package imports must not depend on the working directory.
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "preview.png"
            result = subprocess.run(
                [sys.executable, str(ROOT / "main.py"), "--headless",
                 "--output", str(output)],
                cwd=temp,
                check=True,
                capture_output=True,
                text=True,
                timeout=60,
            )
            self.assertIn("Simulation OK: 40 particles, t=1.00", result.stdout)
            self.assertTrue(output.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))
