"""Tests for scripts/retry.sh. Run: python3 -m unittest discover tests"""

import subprocess
import tempfile
import unittest
from pathlib import Path

RETRY = Path(__file__).resolve().parent.parent / "scripts" / "retry.sh"
# Counts its runs in $1 and fails with status 7 until run number $2.
FLAKY = 'echo x >> "$1"; [ "$(wc -l < "$1")" -ge "$2" ] || exit 7'


class Retry(unittest.TestCase):
    def run_flaky(self, succeeds_on: int) -> tuple[int, int]:
        """(exit status, number of runs) of `retry.sh 3 0` on a command that first succeeds on that run."""
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "a log"
            cmd = [str(RETRY), "3", "0", "bash", "-c", FLAKY, "flaky", str(log), str(succeeds_on)]
            status = subprocess.run(cmd, capture_output=True, timeout=30).returncode
            return status, len(log.read_text().splitlines())

    def test_stops_at_the_first_success(self):
        self.assertEqual(self.run_flaky(1), (0, 1))
        self.assertEqual(self.run_flaky(3), (0, 3))

    def test_gives_up_with_the_commands_status(self):
        self.assertEqual(self.run_flaky(4), (7, 3))


if __name__ == "__main__":
    unittest.main()
