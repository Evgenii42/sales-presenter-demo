## ADDED Requirements

### Requirement: Author ordinary and interactive screens across the story
The editor SHALL allow original and added screens in every stage to be configured as ordinary or interactive. Interactive screens SHALL have manager-only questions and stable independent visual states for each answer, with authored transitions.

#### Scenario: Configure an original screen
- **WHEN** an editor changes an original screen to interactive and adds answers
- **THEN** the manager can select an answer and the client sees its visual state without the question or answer controls
- **AND** changing back to ordinary restores a usable base frame without interactive inputs

### Requirement: Create connected screens and choice nodes in menus
The editor SHALL allow new base screens and named choice nodes to be created in the current stage menu, connected to existing and added nodes, and published through the shared JSON without rebuilding.

#### Scenario: Author and reopen a new route
- **WHEN** an editor creates a base screen and a choice node, connects them, and publishes
- **THEN** actual presentation navigation and the menu graph follow those connections
- **AND** a new browser loading the published snapshot restores the nodes, screen type, visual states and connections
