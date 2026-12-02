## ADDED Requirements

### Requirement: Mirror the live map and return to the slide
The Samolet map link SHALL target https://samolet.ru/flats/?view_mode=map. Preparing capture SHALL replace the slide with a map waiting view in both windows. Captured frames SHALL appear in both previews. The manager SHALL have an explicit return button that stops capture and restores the current slide without clearing needs. Reloading a demo manager tab SHALL preserve its linked client session; a fresh manager tab SHALL start an independent meeting.

#### Scenario: Cancel before capture starts
- **WHEN** the manager returns to the presentation before the picker resolves
- **THEN** both windows restore the current slide
- **AND** a delayed picker response cannot restart the stopped stream

#### Scenario: Connect and reload
- **WHEN** a late client joins pending capture or the manager reloads
- **THEN** the client remains connected to the current meeting and receives the current mode

### Requirement: Present the Moscow company and project stage
Stage two SHALL retain its source name and contain only its own slides in the slide menu. Project selection SHALL be explicit. The comparison list SHALL include only Moscow projects, including New Moscow. P02 SHALL use the same scaled composition in both views. Managers SHALL be able to open the official Samolet map and share that browser tab; clients SHALL receive only its frames. Ending or cancelling capture SHALL retain the story.

#### Scenario: Stay within the stage
- **WHEN** a manager opens the stage-two slide menu
- **THEN** it offers no shortcut disguised as a slide to the next stage
- **AND** selecting a project explicitly starts that project's story

#### Scenario: Show the official map
- **WHEN** the manager selects the Samolet map tab for capture
- **THEN** the client sees its live frames with the project-map heading
- **AND** manager fields remain absent from the client view
- **AND** stopping capture reveals the current slide again

## MODIFIED Requirements

### Requirement: Figma presentation shell
The prototype SHALL use top navigation for the ten authored stages, manager tools on the left and a live client preview on the right. The desktop divider SHALL support pointer and keyboard resizing with a minimum of 460px per pane when the viewport permits.

#### Scenario: Resize panes
- **WHEN** the manager adjusts the divider
- **THEN** both panels retain their content and the shared slide scales within the preview
