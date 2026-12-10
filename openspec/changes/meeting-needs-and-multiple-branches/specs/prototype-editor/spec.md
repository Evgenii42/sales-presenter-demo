## ADDED Requirements

### Requirement: Keep a private request throughout the meeting
The manager SHALL retain confirmed needs and branch choices for the full meeting, including stage changes and reload, without publishing them to the shared document or client screen.

#### Scenario: Continue a meeting after reload
- **WHEN** a manager saves needs and later reloads the same meeting
- **THEN** the private needs and selected branches are restored
- **AND** a different meeting or workspace does not inherit them

### Requirement: Present selected branches sequentially
A story fork SHALL accept multiple answers and visit their branches in choice order before a single common continuation.

#### Scenario: Two transport branches
- **WHEN** metro and car are selected
- **THEN** the metro branch completes before the car branch starts
- **AND** their shared summary appears once after both branches

#### Scenario: Nested unanswered fork
- **WHEN** a selected branch reaches a nested fork with no answer
- **THEN** traversal stops there for a choice instead of skipping to the second branch

#### Scenario: Return through history
- **WHEN** the manager goes Back and then Next
- **THEN** the selected itinerary is deterministic and does not lose or duplicate pending branches

### Requirement: Hide empty manager scaffolding
The interface SHALL omit audience labels, hide blank guidance and replace an empty request form with its Needs menu button.

#### Scenario: No needs or guidance entered
- **WHEN** no request values are known and the saved action is blank
- **THEN** unknown-value request fields and the empty action box are hidden
- **AND** the Needs button and editor access to blank fields remain available
