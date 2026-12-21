## ADDED Requirements

### Requirement: Storage closing slide and selectable needs
The final third stage SHALL contain Nikita's storage slide as a fifth frame and expose topic-matched needs choices using the existing editor model.

#### Scenario: Record client needs during the overview
- **WHEN** the manager selects family, school, sport or mandatory-condition answers
- **THEN** the selections are highlighted and available in the main needs dialog
- **AND** multiple mandatory conditions can be selected
- **AND** answers persist across frames and reload
- **AND** manager-only controls and answers stay private from the client

#### Scenario: Finish the third stage
- **WHEN** the manager advances from the leisure frame
- **THEN** the copied storage slide appears as the final frame of stage three
- **AND** next leads to routes and back returns to leisure
- **AND** the stage menu includes the added frame
- **AND** no answer is required to advance through the stage
