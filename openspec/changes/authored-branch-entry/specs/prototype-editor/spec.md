## ADDED Requirements

### Requirement: Enter authored branch choices consistently
The manager SHALL be able to enter an authored screen through its choice node from either the graph, the travel-choice controls or the selected-story action. Extra transport-stage graph choices SHALL be reflected beside the native choices, with updated labels. Choice nodes SHALL be resolved before opening a screen.

#### Scenario: Select a walking branch
- **WHEN** a valid graph adds a walking choice node with a pd continuation
- **THEN** clicking that node or selecting its travel button and starting the story opens its actual screen
- **AND** the client sees that screen without the manager choice controls

#### Scenario: Change a previously selected custom branch
- **WHEN** the manager chooses a native travel answer after a custom branch
- **THEN** the native answer determines the next screen without a stale custom override

#### Scenario: Restore an edited authored branch
- **WHEN** a branch is renamed in the editor and the page is reloaded
- **THEN** the travel button uses the current label and follows the same authored links
