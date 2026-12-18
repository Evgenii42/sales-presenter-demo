## ADDED Requirements

### Requirement: Preserve both school stories
The final children's infrastructure story SHALL include Nikita's school frame as an independent ordinary slide after Maria's school composition and before the daycare frame.

#### Scenario: Navigate the children's story
- **WHEN** the manager continues from Maria's E01.2
- **THEN** the new "Как устроена школа" scene shows the source photo, both captions, body text and private guidance
- **AND** next opens E01.3 while back returns to Maria's unchanged E01.2
- **AND** the client sees the same composition without private guidance

#### Scenario: Select several infrastructure priorities
- **WHEN** children and another priority are selected
- **THEN** the added school frame appears once in the children's chain before the next selected story and common conclusion
- **AND** all other authored content and author refs remain unchanged
