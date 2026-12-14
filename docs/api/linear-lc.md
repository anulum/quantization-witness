<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
QUANTIZATION-WITNESS — linear LC reference
-->

# Linear LC

`quantization_witness.linear_lc` compares a candidate transition frequency of one lossless LC mode with the analytic reference 1 / (2π √(*L* *C*)) of its design.

```text
quantization-witness linear-lc compare DESIGN CANDIDATE
```

The report names the SHA-256 of the exact design and candidate bytes, the mode, both frequencies in Hz, the relative error, the fixed tolerance of 1e-6 and the verdict. Three JSON Schemas are hosted in `schemas/` and packaged with the module: `quantization_witness.linear_lc_comparison.v1` for the report, and `quantization_witness.linear_lc_design.v1` and `quantization_witness.linear_lc_candidate.v1` for the inputs. The [guide](../linear-lc.md) defines the inputs and the verdict.

**Limits.** The evidence is analytic and holds for a single lossless linear mode. It is not a statement about a measured device.

::: quantization_witness.linear_lc
