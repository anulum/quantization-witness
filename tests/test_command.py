# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# QUANTIZATION-WITNESS — command tests
"""Tests of the ``quantization-witness`` command dispatch."""

from __future__ import annotations

import io
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from quantization_witness import __version__, linear_lc
from quantization_witness.command import main

ROOT = Path(__file__).resolve().parents[1]
COVERED = [
    *(sys.executable, "-m", "coverage", "run"),
    *("--branch", "--parallel-mode", "--source=src"),
]
EX = ROOT / "examples/linear-lc"
ARGUMENTS = [str(EX / name) for name in ("design.json", "candidate.json")]
_INVALID = '{"code": "invalid_arguments", "status": "invalid_invocation"}\n'


def _run(arguments: list[str]) -> tuple[int, str]:
    stream = io.StringIO()
    return main(arguments, output=stream), stream.getvalue()


def test_package_declares_its_development_version() -> None:
    """The package identity carries the first development version."""
    assert __version__ == "0.1.0.dev0"


def test_group_passes_its_arguments_unchanged() -> None:
    """The linear-lc group prints exactly what the capability's own entry point prints."""
    direct = io.StringIO()
    assert linear_lc.main(ARGUMENTS, output=direct) == 0
    assert _run(["linear-lc", "compare", *ARGUMENTS]) == (0, direct.getvalue())


def test_group_refusal_keeps_its_exit_code(tmp_path: Path) -> None:
    """A group's own refusal passes through with its report and exit code."""
    code, text = _run(["linear-lc", "compare", str(tmp_path / "absent.json"), *ARGUMENTS[1:]])
    assert (code, json.loads(text)) == (
        2,
        {"verdict": "inadmissible", "reason": "expected a regular input file"},
    )


@pytest.mark.parametrize(
    "arguments",
    [
        [],
        ["unknown"],
        ["linear-lc"],
        ["linear-lc", "spectrum", "x"],
        ["compare", "linear-lc"],
        ["--help", "linear-lc"],
    ],
)
def test_unknown_group_or_action_is_an_invalid_invocation(arguments: list[str]) -> None:
    """No group, an unknown group or another action exits 4 with a JSON report."""
    assert _run(arguments) == (4, _INVALID)


@pytest.mark.parametrize("flag", ["--help", "-h"])
def test_help_lists_the_group(flag: str) -> None:
    """Help names the group with its action and exits zero."""
    code, text = _run([flag])
    assert code == 0
    assert "linear-lc  compare DESIGN CANDIDATE" in text


def test_command_reads_the_arguments_and_output_of_its_process(tmp_path: Path) -> None:
    """An entry script like the installed command's reads a real process's arguments and output."""
    script = tmp_path / "quantization-witness"
    script.write_text(
        "import sys\n\nfrom quantization_witness.command import main\n\nsys.exit(main())\n"
    )
    result = subprocess.run(
        [*COVERED, str(script), "--help"],
        cwd=ROOT,
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": str(ROOT / "src")},
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.startswith("usage: quantization-witness GROUP ACTION ARGUMENTS\n")
