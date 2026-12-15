# SPDX-License-Identifier: AGPL-3.0-or-later
# Commercial license available
# © Concepts 1996–2026 Miroslav Šotek. All rights reserved.
# © Code 2020–2026 Miroslav Šotek. All rights reserved.
# ORCID: 0009-0009-3560-0851
# Contact: www.anulum.li | protoscience@anulum.li
# QUANTIZATION-WITNESS — command
"""Run the ``quantization-witness`` command: one entry point, one subcommand group per capability.

The command carries the project's name. The first group compares a candidate
frequency of one lossless LC mode with the analytic reference:

.. code-block:: text

    quantization-witness linear-lc compare DESIGN CANDIDATE

Everything after the action goes unchanged to the capability's own entry point,
:func:`quantization_witness.linear_lc.main`, which writes the report and chooses the exit code.
The capability also runs as a module: ``python -m quantization_witness.linear_lc DESIGN CANDIDATE``.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Callable, Sequence
from typing import TextIO

from quantization_witness import linear_lc

__all__ = ["main"]

_GROUPS: dict[str, tuple[str, Callable[..., int]]] = {"linear-lc": ("compare", linear_lc.main)}

_USAGE = (
    "usage: quantization-witness GROUP ACTION ARGUMENTS\n"
    "groups:\n"
    "  linear-lc  compare DESIGN CANDIDATE\n"
    "Run 'quantization-witness GROUP ACTION --help' for a group's usage.\n"
    "Exit 0 agrees, 1 disagrees, 2 inadmissible input or arguments, 4 invalid invocation.\n"
)


def main(argv: Sequence[str] | None = None, *, output: TextIO | None = None) -> int:
    """Run one subcommand group and return its exit code.

    Parameters
    ----------
    argv : sequence of str or None, optional
        The group name, its action and that action's arguments, for example
        ``linear-lc compare DESIGN CANDIDATE``. Defaults to the
        process arguments. ``--help`` prints the groups.
    output : text stream or None, optional
        Report destination, defaulting to standard output. It is passed on to the group.

    Returns
    -------
    int
        The group's exit code. 4, with a JSON ``invalid_invocation`` report, when no
        known group and action are named. Help exits zero.

    Examples
    --------
    >>> import io
    >>> stream = io.StringIO()
    >>> main(["linear-lc", "spectrum"], output=stream)
    4
    >>> stream.getvalue().splitlines()
    ['{"code": "invalid_arguments", "status": "invalid_invocation"}']
    """
    stream = sys.stdout if output is None else output
    arguments = list(sys.argv[1:] if argv is None else argv)
    if arguments in (["--help"], ["-h"]):
        stream.write(_USAGE)
        return 0
    group = _GROUPS.get(arguments[0]) if arguments else None
    if group is None or arguments[1:2] != [group[0]]:
        report = {"code": "invalid_arguments", "status": "invalid_invocation"}
        stream.write(json.dumps(report, sort_keys=True, ensure_ascii=False) + "\n")
        return 4
    return group[1](arguments[2:], output=stream)
