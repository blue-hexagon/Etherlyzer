import subprocess
import sys
from collections.abc import Callable

import pytest


@pytest.fixture
def run_cli() -> Callable[..., subprocess.CompletedProcess[str]]:
    def run(*args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [
                sys.executable,
                "-m",
                "etherlyzer.application.cli.parser",
                *args,
            ],
            capture_output=True,
            text=True,
            timeout=15,
        )

    return run


@pytest.fixture
def assert_output() -> Callable[[subprocess.CompletedProcess[str], str], None]:
    def check(result: subprocess.CompletedProcess[str], expected: str) -> None:
        assert result.returncode == 0, (
            f"stdout:\n{result.stdout}\nstderr:\n{result.stderr}"
        )
        assert "\x1b" not in result.stdout, (
            f"Unexpected escape character in stdout: {result.stdout!r}"
        )
        assert result.stdout == f"{expected}\n"
        assert result.stderr == ""

    return check
