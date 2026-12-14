<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
QUANTIZATION-WITNESS — repository foundation
-->

# Decision: keep independent quantization checks in Quantization Witness

## Context

A transition frequency reported by the same tool that designed the circuit cannot be checked against itself. An independent tool that reads the exact design bytes, computes its own reference and states a fixed tolerance lets a claimed frequency be verified the same way by anyone.

## Decision

**What Quantization Witness owns:**

- linear LC comparison;
- linear LC design;
- linear LC candidate;
- spectrum comparison.

**What it imports:** none from the group's other repositories; it reads their public records by digest.

**Owned elsewhere:**

| Responsibility | Owner |
|---|---|
| device control and design screens | SCPN QC Control |
| model simulation | SCPN QC Sim |
| analysis of measured spectroscopy | SCPN QC Analysis |

## Consequences

**What can be qualified now:** repository governance and validation tooling, before domain code exists.

**What it cannot qualify:** unimplemented schemas, checks or records.

**Architectural consequences:**

- Designs and candidates are identified by digest.
- Reports state the tolerance and never adjust a disagreement.
- A dependency between the group's repositories is a pinned local release (a wheel and its digest), never a sibling path or an editable install, and it points one way only.
