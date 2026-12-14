<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
QUANTIZATION-WITNESS — repository foundation
-->

<p align="center">
  <img src="docs/assets/quantization_witness_header.png" width="1280" alt="Quantization Witness — separate analytic and candidate frequencies meet on a single LC-mode axis">
</p>

# Quantization Witness

[![Repository correctness](https://github.com/anulum/quantization-witness/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/anulum/quantization-witness/actions/workflows/ci.yml)
[![Sponsor](https://img.shields.io/badge/Sponsor-GitHub%20Sponsors-ea4aaa?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/anulum)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-anulum-ffdd00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/anulum)
[![License: AGPL v3](https://img.shields.io/badge/License-AGPL_v3-blue.svg)](https://www.gnu.org/licenses/agpl-3.0)

Quantization Witness is being built as an independent evidence tool: it verifies transition frequencies claimed for a superconducting circuit against a physical circuit model, with explicit mode identity, units and design provenance. It covers:

- a design record identified by the digest of its exact bytes;
- a candidate frequency that names that design, its mode and its unit;
- an independent reference computed from the design alone;
- a comparison report with a fixed tolerance and a stated verdict.

Quantization Witness is part of the **SCPN Quantum Computing Systems** group (SCPN-QUANTUM-COMPUTING-SYSTEMS). The [group and project map](https://github.com/anulum/scpn-quantum-control/blob/main/docs/ecosystem.md) shows the group's repositories, their dependencies and where this repository sits.

**What this checkout holds:** repository validation tooling, documentation and the first implemented capability, a comparison of one lossless LC transition with its analytic reference. Full foundation qualification is in progress.

There is no spectrum or import command, no registered record format, and no multi-mode spectrum, nonlinear junction model or design-tool import.

**What does not exist yet:**

- a multi-mode spectrum comparison;
- a nonlinear junction model;
- an import from a design tool;
- a registered record schema.

## Boundary

**What this project owns:**

| Record | Scope |
|---|---|
| Linear LC comparison | A candidate frequency of one lossless LC mode against the analytic reference |
| Linear LC design | Inductance and capacitance of one named mode |
| Linear LC candidate | A claimed transition frequency for one design |
| Spectrum comparison | Candidate transition frequencies of a multi-mode circuit against a reference |

**Static imports:** none from the group's other repositories; it reads their public records by digest. A dependency between the group's repositories is a pinned local release (a wheel and its digest), never a sibling path or an editable install, and it points one way only.

**Records read without importing their code:**

| Source | Records consumed |
|---|---|
| Circuit designs | design records as exact bytes, identified by digest |
| Candidate results | frequencies claimed by a design tool or a solver, each naming its design |

**Downstream:** library and command-line users, and the Studio typed-document viewer, read its reports by digest.

**Explicit non-claims and operating boundaries:**

- A candidate that names other design bytes, another mode or an unknown unit is refused.
- The reference is computed from the design alone and never from the candidate.
- It is independent of what it checks: it never imports another repository's internals and reads only public records and releases, by digest.

## Current tooling

Repository controls inspect:

- metadata and source attribution;
- workflows and dependency alignment;
- native documentation and repository inventory;
- preflight orchestration.

Metadata declares computational-prototype maturity with one implemented capability, the linear LC comparison, and an empty claim inventory.

## Linear LC

`quantization_witness.linear_lc` compares a transition frequency claimed for one lossless LC mode with the analytic reference computed from the design alone. The command `quantization-witness linear-lc compare DESIGN CANDIDATE` reads a design and a candidate that names the exact design bytes, and prints the reference, the candidate in Hz, the relative error and the verdict. It exits 0 for agreement within a fixed relative tolerance of 1e-6, 1 for disagreement and 2 for an inadmissible input. The evidence is analytic; it is not a statement about a measured device. See the [linear LC reference](docs/api/linear-lc.md), the [guide](docs/linear-lc.md) and [Validation](VALIDATION.md#linear-lc).

- Use the exact environment in [Contributing](CONTRIBUTING.md).
- Full CI and preflight belong in CI or in an explicitly admitted pre-push environment.
- See [Validation](VALIDATION.md) for the maintained validation scope.

## Intended evidence

Every comparison report will name the exact design and candidate bytes, the mode, the reference and its origin, the tolerance and the verdict, and a disagreement will be reported as such, never adjusted.

Of the planned record schemas, the linear LC comparison, design and candidate schemas are qualified here, through the comparison and its tests. None is registered.

## Documentation and support

Read [Architecture](ARCHITECTURE.md), [support](SUPPORT.md), [security reporting](SECURITY.md) and [citation metadata](CITATION.cff).

**Not claimed:**

- a hosted service, released package or DOI;
- a public CI status;
- a multi-mode spectrum, a nonlinear circuit model or agreement with measured spectroscopy.

## Licence

Source is licensed under [AGPL-3.0-or-later](LICENSE). A commercial licence is available through the contact in [NOTICE](NOTICE.md).

<p align="center">
  <a href="https://www.anulum.li">
    <img src="docs/assets/protoscience_logo.png" height="44" alt="PROTOSCIENCE">
  </a>
  <br><br>
  <a href="https://www.anulum.li">
    <img src="docs/assets/brand/anulum_aaa_transparent.png" height="70" alt="ANULUM">
  </a>
  &nbsp;&nbsp;&nbsp;&nbsp;
  <a href="https://www.anulum.li">
    <img src="docs/assets/fortis_studio_logo.jpg" height="70" alt="Fortis Studio">
  </a>
  <br>
  <em>Developed by <a href="https://www.anulum.li">ANULUM</a> / Fortis Studio under PROTOSCIENCE</em>
</p>

## Text and data mining reservation

The rightsholder, Miroslav Šotek (ANULUM), expressly reserves the use of the
works in this repository for text and data mining, including the collection of
this content for, and its use in, training, fine-tuning or evaluating machine
learning and artificial intelligence models, in accordance with Article 4(3) of
Directive (EU) 2019/790 and the national provisions transposing it.

No permission for such use has been granted beyond what the licence in
`LICENSE` grants. This reservation does not change that licence: uses the
licence permits remain permitted on its terms, including its attribution and
share-alike conditions.

Reservation made on 2026-12-02. Requests for permission: contact the
rightsholder through the contact listed in this repository.
