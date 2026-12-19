## ADDED Requirements
### Requirement: Linear architecture story
The presenter SHALL show stage seven as one ordered story without mandatory topic selection in every workspace.

#### Scenario: Follow the story
- **WHEN** a manager opens stage seven and presses Next repeatedly
- **THEN** all nine configured screens appear in order and the last screen leads to stage eight
- **AND** other stage content and authored records remain unchanged

### Requirement: Private slow playback
The manager SHALL have 0.5, 0.75, 1 and 1.5 playback presets in every workspace.

#### Scenario: Choose slow playback
- **WHEN** the manager chooses a slow preset
- **THEN** only the selected video changes playback rate
- **AND** the client follows the same rate without visible playback controls
