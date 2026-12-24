## ADDED Requirements

### Requirement: Manager navigation reflects stage visibility
The manager graph, slide strip and private story groups SHALL omit exits to hidden stages while preserving authored graph data.

#### Scenario: Hidden legacy finishing stage
- **WHEN** stage10 is hidden and the manager opens stage9 navigation
- **THEN** the graph and story-choice dialog SHALL omit the legacy stage10 exit/group
- **AND** the actual closing slide SHALL show the catalogue completion label without a choice prompt

#### Scenario: Enabled stage or graph inspection
- **WHEN** stage10 is enabled or the graph is inspected in editing mode
- **THEN** its original graph exit SHALL remain available for the appropriate workflow
- **AND** graph links and validation SHALL remain unchanged
