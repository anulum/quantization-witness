# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# QUANTIZATION-WITNESS — linear LC comparison tests
"""Tests of the linear LC comparison: verdicts, exact bounds, refusals and the schemas."""

from __future__ import annotations

import hashlib
import io
import json
import math
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
from importlib import resources
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator
from jsonschema.protocols import Validator

from quantization_witness.linear_lc import (
    CANDIDATE_SCHEMA_ID,
    DESIGN_SCHEMA_ID,
    SCHEMA_ID,
    compare,
    document,
    main,
    positive,
    unique_fields,
)

ROOT = Path(__file__).resolve().parents[1]
COVERED = [
    *(sys.executable, "-m", "coverage", "run"),
    *("--branch", "--parallel-mode", "--source=src"),
]
EX = ROOT / "examples/linear-lc"
PATHS = [str(EX / "design.json"), str(EX / "candidate.json")]
DESIGN: dict[str, Any] = {
    "profile": "linear-lc.v1",
    "mode": "A",
    "inductance_H": 1e-8,
    "capacitance_F": 1e-12,
}
REFERENCE = (1.0 / math.tau) / math.sqrt(1e-8) / math.sqrt(1e-12)
QUANTITY_REASON = "expected a finite positive quantity"
MODE_REASON = "missing or incompatible mode identity"
#: A design whose reference is exactly 1,000,000 Hz in binary64.
MEGAHERTZ: dict[str, Any] = {
    "inductance_H": 1,
    "capacitance_F": float.fromhex("0x1.c84f5f1a32338p-46"),
}
#: Candidates 1 Hz from that reference, each between its two neighbouring binary64 numbers,
#: with the exit code of the comparison.
TOLERANCE_EDGE = [
    (math.nextafter(999_999.0, 0.0), 1),
    (999_999.0, 0),
    (math.nextafter(999_999.0, math.inf), 0),
    (math.nextafter(1_000_001.0, 0.0), 0),
    (1_000_001.0, 0),
    (math.nextafter(1_000_001.0, math.inf), 1),
]


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _files(
    directory: Path, design: dict[str, Any] | bytes | None = None, **candidate: object
) -> tuple[Path, Path]:
    directory.mkdir(exist_ok=True)
    first, second = directory / "design.json", directory / "candidate.json"
    raw = design if isinstance(design, bytes) else json.dumps({**DESIGN, **(design or {})}).encode()
    first.write_bytes(raw)
    base = {"design_sha256": _sha(raw), "mode": "A", "value": 1e10, "unit": "rad/s"}
    second.write_text(json.dumps({**base, **candidate}), encoding="utf-8")
    return first, second


def _compare(
    directory: Path, design: dict[str, Any] | bytes | None = None, **candidate: object
) -> dict[str, Any]:
    report: dict[str, Any] = compare(*_files(directory, design, **candidate))
    return report


def _refused(
    reason: str, directory: Path, design: dict[str, Any] | None = None, **candidate: object
) -> None:
    with pytest.raises(ValueError, match=reason):
        _compare(directory, design, **candidate)


def _run(arguments: list[str]) -> tuple[int, str]:
    stream = io.StringIO()
    return main(arguments, output=stream), stream.getvalue()


def _module(arguments: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [*COVERED, "-m", "quantization_witness.linear_lc", *arguments],
        cwd=ROOT,
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": str(ROOT / "src")},
        capture_output=True,
        text=True,
        timeout=300,
        check=False,
    )


def test_angular_candidate_agrees_with_the_analytic_reference(tmp_path: Path) -> None:
    """10 nH and 1 pF resonate at 1e10 rad/s, about 1.59155 GHz."""
    design, candidate = _files(tmp_path)
    report: dict[str, Any] = compare(design, candidate)
    error = report.pop("relative_error")
    assert report == {
        "profile": "linear-lc.v1",
        "design_sha256": _sha(design.read_bytes()),
        "candidate_sha256": _sha(candidate.read_bytes()),
        "mode": "A",
        "reference_Hz": REFERENCE,
        "candidate_Hz": 1e10 / math.tau,
        "relative_tolerance": 1e-6,
        "evidence": "analytic",
        "verdict": "agrees",
    }
    assert 0 <= error < 1e-12
    assert math.isclose(REFERENCE, 1591549430.9189534, rel_tol=1e-15)


def test_cyclic_candidate_and_tolerance(tmp_path: Path) -> None:
    """A value in Hz is compared as given; the verdict follows the 1e-6 relative tolerance."""
    exact = _compare(tmp_path, value=REFERENCE, unit="Hz")
    assert (exact["verdict"], exact["relative_error"], exact["candidate_Hz"]) == (
        "agrees",
        0.0,
        REFERENCE,
    )
    assert _compare(tmp_path, value=REFERENCE * (1 + 5e-7), unit="Hz")["verdict"] == "agrees"
    assert _compare(tmp_path, value=REFERENCE * (1 - 5e-7), unit="Hz")["verdict"] == "agrees"
    assert _compare(tmp_path, value=REFERENCE * (1 + 2e-6), unit="Hz")["verdict"] == "disagrees"


@pytest.mark.parametrize(("value", "code"), TOLERANCE_EDGE)
def test_the_tolerance_itself_agrees(value: float, code: int, tmp_path: Path) -> None:
    """A computed relative error equal to the tolerance agrees; the next number beyond disagrees.

    1 Hz in 1 MHz is exactly 1/1,000,000, which is greater than the binary64 number 1e-6. The
    comparison's division rounds it to that number, so the rounded error decides, not the exact one.
    """
    assert float(Fraction(1, 1_000_000)) == 1e-6 < Fraction(1, 1_000_000)
    design, candidate = _files(tmp_path, MEGAHERTZ, value=value, unit="Hz")
    report = compare(design, candidate)
    assert (report["reference_Hz"], report["candidate_Hz"]) == (1_000_000.0, value)
    assert report["relative_error"] == float(abs(Fraction(value) - 1_000_000) / 1_000_000)
    assert report["verdict"] == ("disagrees" if code else "agrees")
    text = json.dumps(report, sort_keys=True) + "\n"
    assert _run([str(design), str(candidate)]) == (code, text)


def test_a_mislabelled_angular_frequency_disagrees(tmp_path: Path) -> None:
    """An angular frequency passed as Hz is off by a factor of 2π and disagrees."""
    report = _compare(tmp_path, unit="Hz")
    assert report["verdict"] == "disagrees"
    assert math.isclose(report["relative_error"], math.tau - 1, rel_tol=1e-12)


def test_integer_quantities_are_admitted_unchanged(tmp_path: Path) -> None:
    """Integers are quantities too, and an integer candidate in Hz is reported as written."""
    report = _compare(tmp_path, {"inductance_H": 1, "capacitance_F": 1}, value=1, unit="rad/s")
    assert (report["reference_Hz"], report["candidate_Hz"], report["verdict"]) == (
        1 / math.tau,
        1 / math.tau,
        "agrees",
    )
    whole = _compare(tmp_path, value=1591549431, unit="Hz")
    assert (whole["candidate_Hz"], type(whole["candidate_Hz"]), whole["verdict"]) == (
        1591549431,
        int,
        "agrees",
    )


def test_design_profile_and_digest_are_checked(tmp_path: Path) -> None:
    """Another profile, or a candidate naming other design bytes, is refused."""
    _refused("unsupported design profile", tmp_path, {"profile": "linear-lc.v2"})
    _refused("candidate refers to different design bytes", tmp_path, design_sha256="0" * 64)


def test_mode_identity_is_required(tmp_path: Path) -> None:
    """The candidate names the design's mode, which is a non-blank string."""
    assert _compare(tmp_path, {"mode": " q0 "}, mode=" q0 ")["mode"] == " q0 "
    _refused(MODE_REASON, tmp_path, mode="B")
    _refused(MODE_REASON, tmp_path, {"mode": "  "}, mode="  ")
    _refused(MODE_REASON, tmp_path, {"mode": 7}, mode=7)


@pytest.mark.parametrize("value", [True, "1", None, 0, 0.0, -1.0, math.nan, math.inf])
def test_quantities_are_finite_positive_numbers(value: object, tmp_path: Path) -> None:
    """A boolean, text, zero, a negative or a non-finite quantity is refused."""
    _refused(QUANTITY_REASON, tmp_path, {"inductance_H": value})
    _refused(QUANTITY_REASON, tmp_path, {"capacitance_F": value})
    _refused(QUANTITY_REASON, tmp_path, value=value)
    with pytest.raises(ValueError, match=QUANTITY_REASON):
        positive(value)


def test_positive_returns_its_argument() -> None:
    """A finite positive integer or float passes through unchanged."""
    assert (positive(5e-324), positive(1), type(positive(1))) == (5e-324, 1, int)
    assert positive(1.5) == 1.5


def test_unit_is_hz_or_rad_per_second(tmp_path: Path) -> None:
    """Another unit is refused, and an angular value that underflows in Hz is refused."""
    _refused("expected Hz or rad/s", tmp_path, unit="GHz")
    _refused(QUANTITY_REASON, tmp_path, value=5e-324, unit="rad/s")
    assert _compare(tmp_path, value=5e-324, unit="Hz")["verdict"] == "disagrees"


def test_results_outside_binary64_are_refused(tmp_path: Path) -> None:
    """A reference or a relative error that overflows is refused, as is an integer too large."""
    _refused(QUANTITY_REASON, tmp_path, {"inductance_H": 5e-324, "capacitance_F": 5e-324})
    huge = {"inductance_H": 1e300, "capacitance_F": 1e300}
    _refused(
        "relative error outside supported numeric range", tmp_path, huge, value=1e308, unit="Hz"
    )
    assert _compare(tmp_path, huge, value=1e-300, unit="Hz")["verdict"] == "disagrees"
    _refused(QUANTITY_REASON, tmp_path, value=10**400, unit="Hz")


def test_document_size_limit_is_exact(tmp_path: Path) -> None:
    """A document of exactly 65,536 bytes is read and one byte more is refused."""
    raw = json.dumps(DESIGN).encode().ljust(65536)
    assert _compare(tmp_path, raw)["design_sha256"] == _sha(raw)
    with pytest.raises(ValueError, match="input exceeds 65536 bytes"):
        _compare(tmp_path, raw + b" ")


def test_document_is_a_regular_file(tmp_path: Path) -> None:
    """A missing path and a directory are refused before anything is read."""
    _, candidate = _files(tmp_path)
    for path in (tmp_path / "absent.json", tmp_path):
        with pytest.raises(ValueError, match="expected a regular input file"):
            compare(path, candidate)
        with pytest.raises(ValueError, match="expected a regular input file"):
            document(path, {"mode"})


def test_a_named_pipe_is_refused_without_blocking(tmp_path: Path) -> None:
    """A named pipe is not a regular file and is refused at once.

    A writer lets a mutant that omits the check read an empty JSON object and reach EOF.
    If the guard refuses the FIFO, the cleanup reader releases the waiting writer.
    """
    fifo = tmp_path / "events"
    os.mkfifo(fifo)
    with ThreadPoolExecutor(max_workers=1) as pool:
        writer = pool.submit(fifo.write_bytes, b"{}")
        try:
            with pytest.raises(ValueError, match="expected a regular input file"):
                document(fifo, {"mode"})
        finally:
            reader = os.open(fifo, os.O_RDONLY | os.O_NONBLOCK)
            try:
                written = writer.result(timeout=300)
                assert written == 2
            finally:
                os.close(reader)


def test_document_is_one_closed_object(tmp_path: Path) -> None:
    """Exactly the named fields are read; a repeated, missing or extra field is refused."""
    path = tmp_path / "record.json"
    path.write_bytes(b'{"mode": "A", "value": 1}')
    assert document(path, {"mode", "value"}) == ({"mode": "A", "value": 1}, _sha(path.read_bytes()))
    for fields in ({"mode"}, {"mode", "value", "unit"}):
        with pytest.raises(ValueError, match="unexpected document fields"):
            document(path, fields)
    path.write_bytes(b"[]")
    with pytest.raises(ValueError, match="unexpected document fields"):
        document(path, set())
    path.write_bytes(b'{"mode": "A", "mode": "B"}')
    with pytest.raises(ValueError, match="duplicate field: mode"):
        document(path, {"mode"})
    for raw in (b"", b"{", b"\xff", b"[" * 60000):
        path.write_bytes(raw)
        with pytest.raises(ValueError, match="^invalid UTF-8 JSON$"):
            document(path, {"mode"})
    path.write_bytes(b'{"mode": ' + b"9" * 5000 + b"}")
    with pytest.raises(ValueError, match="^JSON integer has too many digits$"):
        document(path, {"mode"})
    assert unique_fields([("a", 1), ("b", 2)]) == {"a": 1, "b": 2}


def test_entry_point_prints_the_report(capsys: pytest.CaptureFixture[str]) -> None:
    """The entry point prints the comparison of the example and exits 0."""
    code, text = _run(PATHS)
    report = json.loads(text)
    assert code == 0
    assert text == json.dumps(report, sort_keys=True) + "\n"
    assert report == compare(Path(PATHS[0]), Path(PATHS[1]))
    assert (report["mode"], report["verdict"]) == ("resonator-A", "agrees")
    assert main(PATHS) == 0
    assert capsys.readouterr().out == text


def test_entry_point_exit_codes_follow_the_verdict(tmp_path: Path) -> None:
    """Disagreement exits 1, and an inadmissible input exits 2 with its reason."""
    code, text = _run([str(path) for path in _files(tmp_path / "hz", unit="Hz")])
    assert (code, json.loads(text)["verdict"]) == (1, "disagrees")
    cases: list[tuple[tuple[Path, Path], str]] = [
        (_files(tmp_path / "mode", mode="B"), MODE_REASON),
        (_files(tmp_path / "unit", unit="GHz"), "expected Hz or rad/s"),
        (_files(tmp_path / "nan", value=math.nan), QUANTITY_REASON),
        (_files(tmp_path / "big", value=10**400), QUANTITY_REASON),
        ((tmp_path / "absent.json", Path(PATHS[1])), "expected a regular input file"),
    ]
    closed = _files(tmp_path / "closed")
    closed[1].chmod(0)  # The system refuses to open it and would name the path.
    cases.append((closed, "cannot read input"))
    for paths, reason in cases:
        code, text = _run([str(path) for path in paths])
        assert (code, json.loads(text)) == (2, {"verdict": "inadmissible", "reason": reason})


def test_entry_point_refuses_runaway_nesting(tmp_path: Path) -> None:
    """A document nested too deeply to parse is inadmissible."""
    design, candidate = _files(tmp_path)
    design.write_bytes(b"[" * 60000)
    code, text = _run([str(design), str(candidate)])
    assert (code, json.loads(text)) == (
        2,
        {"verdict": "inadmissible", "reason": "invalid UTF-8 JSON"},
    )


def test_entry_point_needs_two_files(capsys: pytest.CaptureFixture[str]) -> None:
    """A malformed invocation exits 2 through the argument parser."""
    with pytest.raises(SystemExit) as raised:
        _run(PATHS[:1])
    assert raised.value.code == 2
    assert "quantization-witness linear-lc compare" in capsys.readouterr().err


def test_module_runs_as_a_script() -> None:
    """``python -m quantization_witness.linear_lc`` reads its process arguments and exits with the entry point's code."""
    result = _module(PATHS)
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)["verdict"] == "agrees"


@pytest.mark.parametrize(("value", "code"), TOLERANCE_EDGE)
def test_module_exits_zero_at_the_tolerance_itself(value: float, code: int, tmp_path: Path) -> None:
    """The module's own process gives the same exit codes 1 Hz beside a reference of 1 MHz."""
    paths = _files(tmp_path, MEGAHERTZ, value=value, unit="Hz")
    result = _module([str(path) for path in paths])
    assert result.returncode == code, result.stderr
    report = json.loads(result.stdout)
    assert (report["reference_Hz"], report["candidate_Hz"]) == (1_000_000.0, value)
    assert report["verdict"] == ("disagrees" if code else "agrees")


def _validator(schema_id: str) -> Validator:
    schema = json.loads((ROOT / "schemas" / f"{schema_id}.schema.json").read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    assert schema["$id"] == schema_id
    return Draft202012Validator(schema)


@pytest.mark.parametrize("schema_id", [SCHEMA_ID, DESIGN_SCHEMA_ID, CANDIDATE_SCHEMA_ID])
def test_packaged_schemas_equal_repository_schemas(schema_id: str) -> None:
    """Keep each packaged schema byte-identical to the repository's schema."""
    name = schema_id.removeprefix("quantization_witness.")
    packaged = resources.files("quantization_witness").joinpath(f"schemas/{name}.schema.json")
    assert packaged.read_bytes() == (ROOT / "schemas" / f"{schema_id}.schema.json").read_bytes()


def test_every_report_satisfies_the_schema(tmp_path: Path) -> None:
    """Agreeing and disagreeing reports in both units validate, as does an error of exactly zero."""
    validator = _validator(SCHEMA_ID)
    reports = (
        compare(Path(PATHS[0]), Path(PATHS[1])),
        _compare(tmp_path),
        _compare(tmp_path, unit="Hz"),
        _compare(tmp_path, value=REFERENCE, unit="Hz"),
        _compare(tmp_path, value=1591549431, unit="Hz"),
        _compare(tmp_path, {"mode": " q0 "}, mode=" q0 "),
    )
    for report in reports:
        assert list(validator.iter_errors(json.loads(json.dumps(report)))) == []


@pytest.mark.parametrize(
    "change",
    [
        {"profile": "linear-lc.v2"},
        {"evidence": "measured"},
        {"verdict": "inadmissible"},
        {"relative_tolerance": 1e-3},
        {"relative_error": -1e-9},
        {"reference_Hz": 0},
        {"candidate_Hz": 0},
        {"candidate_Hz": "1"},
        {"design_sha256": "A" * 64},
        {"design_sha256": "0" * 63},
        {"design_sha256": "0" * 65},
        {"candidate_sha256": "0" * 63},
        {"candidate_sha256": "0" * 65},
        {"mode": " "},
        {"extra": 1},
    ],
)
def test_the_schema_refuses_a_changed_report(change: dict[str, Any], tmp_path: Path) -> None:
    """A report with a changed constant, bound, format or field does not satisfy the schema."""
    report = _compare(tmp_path)
    assert list(_validator(SCHEMA_ID).iter_errors({**report, **change})) != []
    without = {key: value for key, value in report.items() if key != "verdict"}
    assert list(_validator(SCHEMA_ID).iter_errors(without)) != []


def test_admitted_inputs_satisfy_their_schemas(tmp_path: Path) -> None:
    """The example and every input the comparison admits validate against the input schemas."""
    designs, candidates = _validator(DESIGN_SCHEMA_ID), _validator(CANDIDATE_SCHEMA_ID)
    pairs = [
        (Path(PATHS[0]), Path(PATHS[1])),
        _files(tmp_path / "a"),
        _files(tmp_path / "b", {"inductance_H": 1, "capacitance_F": 1}, value=1, unit="Hz"),
        _files(tmp_path / "c", {"mode": " q0 "}, mode=" q0 "),
    ]
    for design, candidate in pairs:
        compare(design, candidate)
        assert list(designs.iter_errors(json.loads(design.read_bytes()))) == []
        assert list(candidates.iter_errors(json.loads(candidate.read_bytes()))) == []


@pytest.mark.parametrize(
    "change",
    [
        {"profile": "linear-lc.v2"},
        {"mode": "  "},
        {"mode": 7},
        {"inductance_H": 0},
        {"capacitance_F": 0},
        {"capacitance_F": -1.0},
        {"inductance_H": True},
        {"capacitance_F": "1e-12"},
    ],
)
def test_a_refused_design_does_not_satisfy_its_schema(
    change: dict[str, Any], tmp_path: Path
) -> None:
    """A design the comparison refuses also fails the design schema."""
    assert list(_validator(DESIGN_SCHEMA_ID).iter_errors({**DESIGN, **change})) != []
    assert list(_validator(DESIGN_SCHEMA_ID).iter_errors({**DESIGN, "note": "x"})) != []
    with pytest.raises(ValueError):
        _compare(tmp_path, change, mode=change.get("mode", "A"))


@pytest.mark.parametrize(
    "change",
    [
        {"unit": "GHz"},
        {"value": 0},
        {"value": True},
        {"value": "1e10"},
        {"mode": ""},
        {"design_sha256": "0" * 63},
        {"design_sha256": "0" * 65},
    ],
)
def test_a_refused_candidate_does_not_satisfy_its_schema(
    change: dict[str, Any], tmp_path: Path
) -> None:
    """A candidate the comparison refuses also fails the candidate schema."""
    _, path = _files(tmp_path, None, **change)
    record = json.loads(path.read_bytes())
    assert list(_validator(CANDIDATE_SCHEMA_ID).iter_errors(record)) != []
    assert list(_validator(CANDIDATE_SCHEMA_ID).iter_errors({**record, "note": "x"})) != []
    with pytest.raises(ValueError):
        compare(tmp_path / "design.json", path)
