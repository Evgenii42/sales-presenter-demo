## ADDED Requirements

### Requirement: Private apartment story classification
The manager SHALL choose room count and whether children will live in the apartment using the existing private meeting needs.

#### Scenario: An answer changes
- **WHEN** the manager selects rooms or children on stage nine
- **THEN** the current slide remains unchanged
- **AND** the needs dialog and catalog filters share the answer
- **AND** reloading preserves the answer privately

#### Scenario: The presence of children is unknown
- **WHEN** a non-studio room count is selected with an unknown children answer
- **THEN** no family or solo scenario is guessed

#### Scenario: A studio is selected
- **WHEN** the room count is studio
- **THEN** the scenario key is universal
- **AND** the existing children answer remains intact

### Requirement: Reversible finishing visibility
Only the opted-in presentations SHALL hide the finishing stage while retaining all its content for recovery.

#### Scenario: Selection reaches its conclusion
- **WHEN** finishing is hidden and the manager reaches U20
- **THEN** the presentation ends at apartment selection without transitioning to finishing

#### Scenario: Another author's presentation is opened
- **WHEN** the author's document has no visibility opt-in
- **THEN** its original ten stages remain available
