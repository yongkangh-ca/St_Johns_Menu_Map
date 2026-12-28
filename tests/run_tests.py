"""Runs all tests, several at the same time: uv run python tests/run_tests.py

Ends with ALL TESTS PASSED and exit code 0, or lists what failed.
"""

import subprocess
import sys
from pathlib import Path

PROJECT_FOLDER = Path(__file__).parent.parent
TESTS_AT_THE_SAME_TIME = "4"


def main() -> int:
    command = [sys.executable, "-m", "pytest", "-q", "-n", TESTS_AT_THE_SAME_TIME, "tests"]
    exit_code = subprocess.run(command, cwd=PROJECT_FOLDER).returncode
    print("ALL TESTS PASSED" if exit_code == 0 else "SOME TESTS FAILED. See the list above.")
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
