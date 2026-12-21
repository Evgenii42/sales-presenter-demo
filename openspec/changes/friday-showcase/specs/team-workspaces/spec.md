## ADDED Requirements

### Requirement: Independent Friday showcase
The presentation SHALL offer a separate editable Friday plus7–9 workspace without reverting current runtime navigation or overwriting main and existing authors.

#### Scenario: Open the showcase
- **WHEN** friday-789 is opened
- **THEN** stages1–6 retain the Friday content after the Maria stage6 update
- **AND** stages7–9 retain current main content and the final conclusion
- **AND** both presentation windows use the current controls

#### Scenario: Publish the new workspace
- **WHEN** registration is pushed
- **THEN** the new branch and main registry change atomically without force
- **AND** existing authored documents and branches remain unchanged
