## ADDED Requirements

### Requirement: Traceable meeting coverage audit
The route audit SHALL compare primary meeting decisions with actual published slide content and distinguish completed, partial, missing and ambiguous items.

#### Scenario: Review metro-map requirements
- **WHEN** a meeting passage requests a destination or future-line map
- **THEN** the audit checks the relevant published slide image
- **AND** a generic station photograph is not counted as the requested map

### Requirement: Preserve presentation during audit
The audit SHALL preserve runtime, shared presentation content and author documents while publishing its findings and evidence.

#### Scenario: Find an editorial gap
- **WHEN** the audit identifies a missing visual or an ambiguous instruction
- **THEN** it records the timestamp, actual state and recommended next step
- **AND** it does not silently delete or replace manually edited content
