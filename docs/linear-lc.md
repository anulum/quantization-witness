<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
QUANTIZATION-WITNESS — linear LC comparison
-->

# Checking one LC transition

`quantization_witness.linear_lc` checks a transition frequency claimed for one lossless LC mode against the analytic reference computed from the design alone.

## Run it

From the repository root:

```sh
quantization-witness linear-lc compare examples/linear-lc/design.json examples/linear-lc/candidate.json
```

The example has 10 nH and 1 pF, which gives approximately 1.59155 GHz, and the candidate agrees. `python -m quantization_witness.linear_lc` with the same two files prints the same report.

The command exits 0 when the candidate agrees within the fixed relative tolerance of 1e-6, 1 when it disagrees, and 2 with an `inadmissible` verdict and its reason when an input is refused.

## The two inputs

| File | Fields |
|---|---|
| design | `profile` = `linear-lc.v1`, `mode`, `inductance_H`, `capacitance_F` |
| candidate | `design_sha256`, `mode`, `value`, `unit` |

The design names one mode with its inductance in henry and its capacitance in farad. The candidate names the SHA-256 of the exact design bytes, including any final newline, repeats the mode and gives its value in `Hz` or `rad/s`. Each file is a regular file of at most 65,536 bytes holding one JSON object with exactly these fields; a repeated field is refused. Quantities are finite positive numbers. The JSON Schemas `quantization_witness.linear_lc_design.v1` and `quantization_witness.linear_lc_candidate.v1` describe the two records.

## The reference and the verdict

The reference is 1 / (2π √(*L* *C*)) in Hz. It is computed from the design and never reads the candidate. A candidate in `rad/s` is divided by 2π before the comparison. The relative error is the absolute difference divided by the reference.

A candidate that names other design bytes or another mode is refused, because it is a claim about a different object. An angular frequency passed as `Hz` is admitted and reported as a disagreement: it is off by a factor of 2π.

## The report

The report carries both digests, the mode, the reference and candidate frequencies in Hz, the relative error, the tolerance, the evidence class `analytic` and the verdict. Its structure is the JSON Schema `quantization_witness.linear_lc_comparison.v1`.

## Limits

The reference is analytic and holds for a single lossless linear mode. Multi-mode spectra, nonlinear junctions, imports from a design tool and measured spectroscopy need their own validation. Agreement says that the candidate matches this model; it does not say that a device behaves this way.
