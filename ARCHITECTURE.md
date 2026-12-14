<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
QUANTIZATION-WITNESS — repository foundation
-->

# Architecture

## Current executable surface

The checkout contains:

- repository validation tooling;
- dedicated tests;
- workflow definitions;
- native documentation.

One domain component of Quantization Witness is implemented: the linear LC comparison `quantization_witness.linear_lc`. The metadata lists it as the only capability and its report, design and candidate schemas as the qualified record formats; the claim inventory is empty.

## Intended data flow

1. **Identify.** The design is read as exact bytes and identified by digest; the candidate must name that digest and the mode.
2. **Compute.** The reference is computed from the design alone.
3. **Compare.** The candidate is converted to the reference unit and compared under a fixed relative tolerance.
4. **Report.** The verdict is reported with both digests, both frequencies and the relative error.

## Ownership

**This project owns** the planned Quantization Witness records and their boundary rules.

**Owned elsewhere:**

| Responsibility | Owner |
|---|---|
| device control and design screens | SCPN QC Control |
| model simulation | SCPN QC Sim |
| analysis of measured spectroscopy | SCPN QC Analysis |

## Interpretation

- **Analytic evidence.** Agreement means the candidate matches the model's reference, not a measured device.
- **Disagreement is a result.** A mislabelled unit or a changed design shows as disagreement or refusal.

Read [the documentation architecture](docs/ARCHITECTURE.md) for the planned records, domain rules and schema identifiers.
