## ADDED Requirements

### Requirement: Separate manager story actions
The manager story controls SHALL separate adjacent actions by at least 12px and the map-sharing panel by at least 16px, allowing action rows to wrap without horizontal overflow.

#### Scenario: View a detailed infrastructure story
- **WHEN** the change-story action, map link and map-sharing panel are visible
- **THEN** the actions do not touch each other or the sharing panel
- **AND** the same spacing applies to following-story controls

### Requirement: Preserve spacing in editor input groups
Editor form controls SHALL remain visually separated, with choice inputs beside their labels.

#### Scenario: Create a slide on a narrow screen
- **WHEN** the editor opens the new-slide dialog
- **THEN** the stage selector has a visible label and does not touch the slide-name input
- **AND** the detached-slide checkbox remains beside its text
