<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
QUANTIZATION-WITNESS — repository foundation
-->

# Repository architecture

## Current executable tooling

**What it contains:** the repository's metadata, source-provenance, workflow, dependency-alignment, documentation, inventory and preflight controls.

**What each control does:** it inspects its fixed, declared local scope.

**What received metadata cannot do:** select another acceptance policy or grant domain authority.

Foundation qualification is in progress.

## Intended domain boundaries

| Record | Responsibility | Required evidence |
| --- | --- | --- |
| Linear LC comparison | A candidate frequency of one lossless LC mode against the analytic reference | Digests of the exact design and candidate bytes, tolerance and verdict |
| Linear LC design | Inductance and capacitance of one named mode | Profile, mode identity and SI units |
| Linear LC candidate | A claimed transition frequency for one design | Design digest, mode and unit stated |
| Spectrum comparison | Candidate transition frequencies of a multi-mode circuit against a reference | Mode assignment and tolerance stated |

## Isolation

- **Independent reference.** The reference never reads the candidate value.
- **Dependencies.** A dependency between the group's repositories is a pinned local release (a wheel and its digest), never a sibling path or an editable install, and it points one way only.

## Planned record schemas

- `quantization_witness.linear_lc_comparison.v1`
- `quantization_witness.linear_lc_design.v1`
- `quantization_witness.linear_lc_candidate.v1`
- `quantization_witness.spectrum_comparison.v1`

These are planned identifiers. None of them is registered or qualified here.

Read [validation tooling](validation-tooling.md) for the executable repository interfaces.
