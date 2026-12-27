# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# QUANTIZATION-WITNESS — independent linear-mode reference
"""Compare one lossless LC transition against an independently supplied frequency."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any, TextIO, TypeIs

__all__ = ["compare", "document", "main", "positive", "unique_fields"]

#: Identifier of the JSON Schema of the comparison report, hosted in ``schemas/`` and packaged.
SCHEMA_ID = "quantization_witness.linear_lc_comparison.v1"
#: Identifier of the JSON Schema of the design record.
DESIGN_SCHEMA_ID = "quantization_witness.linear_lc_design.v1"
#: Identifier of the JSON Schema of the candidate record.
CANDIDATE_SCHEMA_ID = "quantization_witness.linear_lc_candidate.v1"


def _is_object(value: object) -> TypeIs[dict[str, object]]:
    """Return whether ``value`` is a JSON object.

    JSON parsing gives every key of an object as a string, so only the container is checked.
    """
    return isinstance(value, dict)


def unique_fields(pairs: list[tuple[str, object]]) -> dict[str, object]:
    """Build one JSON object and refuse a repeated field.

    Parameters
    ----------
    pairs : list of (str, object)
        The fields of one JSON object in document order.

    Returns
    -------
    dict
        The object with each field once.

    Raises
    ------
    ValueError
        If a field is repeated.

    Examples
    --------
    >>> unique_fields([("mode", "A"), ("unit", "Hz")])
    {'mode': 'A', 'unit': 'Hz'}
    >>> unique_fields([("mode", "A"), ("mode", "B")])
    Traceback (most recent call last):
    ...
    ValueError: duplicate field: mode
    """
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate field: {key}")
        result[key] = value
    return result


def _integer(digits: str) -> int:
    # The interpreter refuses to convert very long numbers with a text of its own.
    try:
        return int(digits)
    except ValueError:
        raise ValueError("JSON integer has too many digits") from None


def document(path: Path, fields: set[str]) -> tuple[dict[str, object], str]:
    """Read one bounded JSON object with exactly the named fields.

    Parameters
    ----------
    path : Path
        A regular file of at most 65,536 bytes.
    fields : set of str
        The exact field names of the object.

    Returns
    -------
    tuple of (dict, str)
        The object and the SHA-256 of the exact bytes read.

    Raises
    ------
    ValueError
        If the path is not a regular file, the file is too large, the bytes are not
        UTF-8 JSON, a field is repeated or the field set differs.
    """
    if not path.is_file():
        raise ValueError("expected a regular input file")
    with path.open("rb") as source:
        raw = source.read(65537)
    if len(raw) > 65536:
        raise ValueError("input exceeds 65536 bytes")
    try:
        obj = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_fields, parse_int=_integer)
    except (UnicodeError, RecursionError, json.JSONDecodeError) as exc:
        raise ValueError("invalid UTF-8 JSON") from exc
    if not _is_object(obj) or set(obj) != fields:
        raise ValueError("unexpected document fields")
    return obj, hashlib.sha256(raw).hexdigest()


def positive(value: Any) -> float:
    """Return a finite positive number unchanged.

    Parameters
    ----------
    value : object
        A value read from a document or computed from one.

    Returns
    -------
    float
        The same value, when it is an integer or a float, finite and greater than zero.

    Raises
    ------
    ValueError
        If the value is another type, not finite, zero or negative.

    Examples
    --------
    >>> positive(2.5)
    2.5
    >>> positive(True)
    Traceback (most recent call last):
    ...
    ValueError: expected a finite positive quantity
    """
    try:
        admitted = type(value) in (float, int) and math.isfinite(value) and value > 0
    except OverflowError:  # An integer beyond the range of a float.
        admitted = False
    if not admitted:
        raise ValueError("expected a finite positive quantity")
    result: float = value
    return result


def compare(design_path: Path, candidate_path: Path) -> dict[str, object]:
    """Compare a candidate frequency with the analytic reference of its design.

    The reference is ``1 / (2π √(L C))`` of the design alone. The candidate must name the
    SHA-256 of the exact design bytes and the design's mode, and give its value in Hz
    or rad/s. The verdict is ``agrees`` when the relative error is at most 1e-6.

    Parameters
    ----------
    design_path : Path
        A ``linear-lc.v1`` design with ``mode``, ``inductance_H`` and ``capacitance_F``.
    candidate_path : Path
        A candidate with ``design_sha256``, ``mode``, ``value`` and ``unit``.

    Returns
    -------
    dict
        The comparison: both digests, the mode, the reference and candidate frequencies
        in Hz, the relative error, the tolerance, the evidence class and the verdict.

    Raises
    ------
    ValueError
        If a document, the profile, the mode, the design digest, a quantity or the unit
        fails admission, or the relative error is not finite.
    """
    design, design_sha = document(design_path, {"profile", "mode", "inductance_H", "capacitance_F"})
    candidate, candidate_sha = document(candidate_path, {"design_sha256", "mode", "value", "unit"})
    if design["profile"] != "linear-lc.v1":
        raise ValueError("unsupported design profile")
    mode = design["mode"]
    if not isinstance(mode, str) or not mode.strip() or candidate["mode"] != mode:
        raise ValueError("missing or incompatible mode identity")
    if candidate["design_sha256"] != design_sha:
        raise ValueError("candidate refers to different design bytes")
    inductance = positive(design["inductance_H"])
    capacitance = positive(design["capacitance_F"])
    # Take each square root first to avoid overflow in the product L*C.
    reference = positive((1.0 / math.tau) / math.sqrt(inductance) / math.sqrt(capacitance))
    frequency = positive(candidate["value"])
    if candidate["unit"] == "rad/s":
        frequency = positive(frequency / math.tau)
    elif candidate["unit"] != "Hz":
        raise ValueError("expected Hz or rad/s")
    error = abs(frequency - reference) / reference
    if not math.isfinite(error):
        raise ValueError("relative error outside supported numeric range")
    return {
        "profile": design["profile"],
        "design_sha256": design_sha,
        "candidate_sha256": candidate_sha,
        "mode": mode,
        "reference_Hz": reference,
        "candidate_Hz": frequency,
        "relative_error": error,
        "relative_tolerance": 1e-6,
        "evidence": "analytic",
        "verdict": "agrees" if error <= 1e-6 else "disagrees",
    }


def main(argv: Sequence[str] | None = None, *, output: TextIO | None = None) -> int:
    """Compare one candidate with its design and print the report.

    Parameters
    ----------
    argv : sequence of str or None, optional
        ``DESIGN CANDIDATE``, the two input files. Defaults to the process arguments.
    output : text stream or None, optional
        Report destination, defaulting to standard output.

    Returns
    -------
    int
        0 when the candidate agrees; 1 when it disagrees; 2 with an ``inadmissible``
        verdict naming the reason. A malformed invocation exits 2 through the
        argument parser.
    """
    stream = sys.stdout if output is None else output
    parser = argparse.ArgumentParser(
        prog="quantization-witness linear-lc compare", description=__doc__
    )
    parser.add_argument("design", type=Path)
    parser.add_argument("candidate", type=Path)
    paths = parser.parse_args(argv)
    try:
        result = compare(paths.design, paths.candidate)
    except (OSError, ValueError) as exc:
        reason = "cannot read input" if isinstance(exc, OSError) else str(exc)
        stream.write(json.dumps({"verdict": "inadmissible", "reason": reason}) + "\n")
        return 2
    stream.write(json.dumps(result, sort_keys=True, allow_nan=False) + "\n")
    return 0 if result["verdict"] == "agrees" else 1


if __name__ == "__main__":
    sys.exit(main())
