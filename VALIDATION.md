<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
QUANTIZATION-WITNESS — repository foundation
-->

# Validation

This checkout's repository foundation is under qualification. Another repository's tests or coverage do not qualify it.

**Not qualified here:**

- any registered record schema;
- any multi-mode spectrum or nonlinear model.

## Maintained scope

The Python repository controls and their dedicated tests are enrolled in:

- Ruff linting and formatting;
- strict mypy;
- native NumPy-style documentation;
- statement and branch coverage.

**Coverage target:** full meaningful coverage of every maintained source file.

**Test surface:** each repository control exposes a public entry point tested on both success and refusal paths.

## Linear LC

`quantization_witness.linear_lc`, run as `quantization-witness linear-lc compare`, compares a candidate transition frequency of one lossless LC mode with the analytic reference of its design.

**What its tests establish** (`tests/test_linear_lc.py`, `tests/test_command.py`):

- 10 nH and 1 pF give 1e10 rad/s; a candidate in rad/s or in Hz at the reference agrees, and the verdict follows the fixed relative tolerance of 1e-6;
- the tolerance itself agrees, compared with the relative error as rounded to binary64: at a reference of exactly 1 MHz, candidates 1 Hz below and above it agree and the next binary64 numbers beyond them disagree, in the library function, the command and the module's own process;
- an angular frequency passed as Hz is reported as a disagreement with a relative error of 2π − 1;
- a candidate that names other design bytes or another mode, another profile and an unknown unit are each refused for their stated reason;
- quantities are finite positive numbers: booleans, text, zero, negatives and non-finite values are refused, as are a reference or a relative error outside the binary64 range;
- the document limit is exact: 65,536 bytes are read and one byte more is refused; a missing path, a directory and a named pipe are refused; a repeated, missing or extra field is refused;
- the exit code is 0 for agreement, 1 for disagreement and 2 for an inadmissible input;
- every report satisfies the schema `quantization_witness.linear_lc_comparison.v1`, every admitted input satisfies `quantization_witness.linear_lc_design.v1` or `quantization_witness.linear_lc_candidate.v1`, the packaged copies are byte-identical to the repository's, and changed reports and refused inputs do not satisfy them.

**Limits.** The reference is analytic. The input schemas cannot express that a number is finite and representable as binary64; the reader enforces it. No comparison with a design tool or with measured spectroscopy is made.

**Installed artefact.** The preflight builds the wheel offline from the hash-locked environment, installs it in a fresh environment outside the checkout and runs the command from the installed package. It also checks that two builds from separate exports are byte-identical, and that removing or weakening any decision guard of the package makes a test fail.

## Local and CI entry points

- **Environment:** the selected interpreter and hash-locked dependencies in [Contributing](CONTRIBUTING.md).
- **Named make targets:** inspect their declared local scopes only.
- **Full runs:** full `make ci` and `make preflight` belong in CI or in an admitted pre-push environment.
- **Partial preflight:** records omitted checks as not run and never clears whole-repository acceptance.
- **Public CI:** runs on public material only.

## Evidence limits

- **Reports.** A report holds for its design bytes, mode, model and tolerance.
- **Workflows.** A static workflow policy check is not hosted execution.

**The maintained repository controls do not establish:**

- domain correctness;
- a release or DOI;
- hosted acceptance.
