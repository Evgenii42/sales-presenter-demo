## ADDED Requirements

### Requirement: Stable finish choice
Nikita stage9 SHALL keep its common scene unchanged when finish choices are selected.

#### Scenario: Manager chooses several finishes
- **WHEN** the manager selects two or three finish options
- **THEN** only future navigation and checkmarks change
- **AND** explicit Next presents each selected film followed by one layout film and one closing.

### Requirement: Grounded layout and finish examples
The films SHALL preserve official plan geometry and distinguish dated plans, illustrative furniture and finish-package examples.

#### Scenario: Client sees four apartment formats
- **WHEN** the layout film plays
- **THEN** studio, one-, two- and three-room examples are shown with schematic furniture
- **AND** no current price, availability or furniture inclusion is claimed.

### Requirement: Preserve meeting closing
The existing private meeting projection SHALL retain saved budget, family, rooms and catalog parameters.

#### Scenario: End of selected films
- **WHEN** the manager reaches the closing
- **THEN** both windows show saved needs and budget
- **AND** editing and media controls remain manager-only.
