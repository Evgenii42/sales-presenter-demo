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

### Requirement: Author disconnected placeholders and extensible choices
The editor SHALL allow disconnected screen and choice-node definitions directly from the graph dialog, and SHALL label them as unconnected. It SHALL allow up to twenty stable answer slots with arbitrary labels and explicit destinations. Used graph components SHALL be reachable and end at a valid continuation.

#### Scenario: Add a walking story
- **WHEN** an editor creates an unconnected screen, adds a third answer named walking to the original travel question and assigns the screen as its destination
- **THEN** selecting that answer opens its independent visual and follows its authored continuation
- **AND** walking is not silently substituted by public transport

### Requirement: Edit narrative text above the visual
The editor SHALL expose the paragraph below the heading and above the image on original and added screens, for both ordinary and answer-specific visuals.

#### Scenario: Restore the route introduction
- **WHEN** an editor opens text settings on a route screen
- **THEN** the introduction above the image can be changed and is reflected in the scaled client composition
