<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
QUANTIZATION-WITNESS — command reference
-->

# The quantization-witness command

The package installs one command, named after the project. Each implemented capability with a command is one subcommand group with one action:

```text
quantization-witness linear-lc compare DESIGN CANDIDATE
quantization-witness --help
```

Everything after the action goes unchanged to that capability, which prints one JSON document and chooses the exit code: 0 when the candidate agrees, 1 when it disagrees and 2 when an input or the arguments are inadmissible. A missing or unknown group, or another action, is an invalid invocation and exits 4 with a JSON report. The capability also runs as a module: `python -m quantization_witness.linear_lc DESIGN CANDIDATE`. See the [linear LC reference](linear-lc.md) and the [guide](../linear-lc.md).

::: quantization_witness.command
