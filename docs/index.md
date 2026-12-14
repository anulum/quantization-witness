<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
QUANTIZATION-WITNESS — repository foundation
-->

# Quantization Witness

Quantization Witness is being built as an independent evidence tool that verifies claimed transition frequencies against a physical circuit model computed from the exact design bytes. Its current executable surface is repository validation tooling and a comparison of one lossless LC transition with its analytic reference, run as `quantization-witness linear-lc compare`. It has no spectrum or import command, no registered record format and no multi-mode or nonlinear model.

A candidate that names other design bytes, another mode or an unknown unit is refused, and a disagreement is reported, never adjusted.

Quantization Witness is part of the **SCPN Quantum Computing Systems** group (SCPN-QUANTUM-COMPUTING-SYSTEMS). The [group and project map](https://github.com/anulum/scpn-quantum-control/blob/main/docs/ecosystem.md) shows the group's repositories, their dependencies and where this repository sits.

Read [Architecture](ARCHITECTURE.md), [validation tooling](validation-tooling.md), [data boundaries](THREAT_MODEL.md) and the [repository boundary decision](adr/0001-repository-boundary.md).
