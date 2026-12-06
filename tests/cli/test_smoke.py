import subprocess

import pytest


@pytest.mark.parametrize(
    "arguments",
    [
        ["--help"],
        ["extract", "--help"],
        ["inspect", "--help"],
        ["format", "--help"],
        ["whois", "--help"],
        ["validate", "--help"],
        ["translate", "--help"],
        ["sync", "--help"],
        ["registries", "--help"],
    ],
)
def test_command_works(run_cli, assert_output, arguments):
    result = run_cli(*arguments)

    assert result.returncode == 0, (
        f"Command failed: etherlyzer {' '.join(arguments)}\n"
        f"stdout:\n{result.stdout}\n"
        f"stderr:\n{result.stderr}"
    )
    assert result.stdout.strip()
