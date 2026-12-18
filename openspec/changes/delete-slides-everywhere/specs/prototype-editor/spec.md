## ADDED Requirements

### Requirement: Delete visual slides throughout the story
The editor SHALL allow deleting source and custom slides in every stage and branch while preserving logical transition conditions and undo.

#### Scenario: Delete a branch detail
- **WHEN** an editor deletes a detail screen
- **THEN** Next skips its visual frame and continues through the selected story
- **AND** undo restores the frame and reload preserves the deletion draft

#### Scenario: Delete a question or merge
- **WHEN** an editor deletes a question or convergence frame
- **THEN** its logical routing remains usable without showing the deleted client frame
