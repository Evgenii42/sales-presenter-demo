## ADDED Requirements

### Requirement: Nikita becomes the exact primary presentation
The release SHALL promote the frozen Nikita document to final and advance main and Nikita to one common merge commit preserving both histories.

#### Scenario: Open either working presentation
- **WHEN** final or Nikita is opened
- **THEN** both load the exact same210-record source document and all authored graphs
- **AND** the current shared runtime and other author workspaces remain unchanged

#### Scenario: Preserve media and old main
- **WHEN** the merge is published
- **THEN** all102 referenced media resolve to verified existing blobs with source/canonical parity
- **AND** the named archive ref preserves the former main and final JSON

#### Scenario: Continue editing Nikita
- **WHEN** the next author edit is compared
- **THEN** the promoted changes are already accepted and only the new edit appears
- **AND** other authors keep their own accepted snapshots

#### Scenario: Guard the Git update
- **WHEN** either target ref moves before publication
- **THEN** the release stops for reconciliation
- **AND** publication otherwise atomically fast-forwards both refs without force
