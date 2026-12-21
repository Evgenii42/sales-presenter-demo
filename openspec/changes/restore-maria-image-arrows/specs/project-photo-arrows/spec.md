## ADDED Requirements

### Requirement: Restore Maria's photo targets in the current main composition
The four overview arrows SHALL point to the same source-image pixels as Maria's reference without restoring removed text.

#### Scenario: Main hides the former introduction above the photo
- **WHEN** the current U01 overview is rendered
- **THEN** each arrow start and tip matches the original Maria photo coordinates
- **AND** the current title, introduction visibility, captions, media and all other records remain unchanged

#### Scenario: Manager and client use different viewport sizes
- **WHEN** the same main slide is displayed in either window
- **THEN** the arrow photo coordinates remain equivalent at both tested viewport sizes

#### Scenario: Another publication arrives before the fix
- **WHEN** a frozen remote ref changes
- **THEN** the release stops for reconciliation without force pushing
