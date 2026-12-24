## ADDED Requirements

### Requirement: Manager can resize the client pointer live
The Evgenii local-demo pointer controls SHALL offer an8–48px size slider whose unset default is16px.

#### Scenario: Resize during a presentation
- **WHEN** the manager moves the size slider
- **THEN** the client uses that size and retains the selected pointer type
- **AND** video DOM, paused time and authored content remain unchanged

#### Scenario: Retain and save a size
- **WHEN** a scene or need changes or a late client connects
- **THEN** the current live size remains
- **AND** constructor Save can persist it through the existing fields and draft reload

#### Scenario: Preserve explicit settings and scope
- **WHEN** an existing authored size is present
- **THEN** it remains the default instead of being overwritten by16px
- **AND** main, Katya and client windows do not gain manager size controls
