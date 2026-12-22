## ADDED Requirements

### Requirement: Need selection preserves the complete current frame
During a meeting, selecting or clearing answers SHALL retain the common slide's
title, introduction, media element, source and playback clock in both windows.
Answers SHALL update private needs and the future ordered itinerary only.

#### Scenario: Choose children and quiet on the same opening
- **WHEN** the manager selects children and quiet or clears either answer
- **THEN** the opening frame and its video remain unchanged in both windows
- **AND** explicit Next starts the chosen branches sequentially

#### Scenario: Edit an answer-specific frame
- **WHEN** the editor explicitly previews an answer frame
- **THEN** the existing answer-specific visual remains editable

### Requirement: Nikita block six consists of separate nonlooping episodes
Nikita's five selected stories SHALL contain six, four, two, three and two
independent episodes. Each SHALL preserve native geometry and supplied facts,
stop after playback, and require explicit Next to advance. The opening SHALL
also stop after playback. Full-download autoplay SHALL retain its 2000 ms delay.

#### Scenario: Finish children then show quiet
- **WHEN** children and quiet are selected and the manager advances
- **THEN** S61.1 through S61.6 play separately, then S65.1 and S65.2
- **AND** the route reaches B07 once without replaying the opening or old films
