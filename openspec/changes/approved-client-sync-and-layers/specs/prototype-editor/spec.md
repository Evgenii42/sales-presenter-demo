## ADDED Requirements

### Requirement: Synchronize only the approved client content slice
An explicitly approved source snapshot SHALL be copied into registered workspaces through descendant commits while preserving manager fields, navigation, later scenes and application code.

#### Scenario: Approve Maria content through the start of infrastructure
- **WHEN** the approved 17 frame records and their media are synchronized
- **THEN** all four active copies contain the same client slice
- **AND** their individual manager fields and unrelated records are preserved

#### Scenario: A sync write acknowledgment is lost
- **WHEN** a pending ref update may already have succeeded
- **THEN** retry inspects the recorded candidate SHA and completes the same plan without resetting completed branches

### Requirement: Share drawing and caption stacking in both views
The editor SHALL provide front/back actions for drawings and captions using one persisted stacking order in manager and client views.

#### Scenario: Bring an arrow above a caption
- **WHEN** an editor selects the arrow and brings it to the front
- **THEN** its pixels cover the caption at the overlap in both views
- **AND** sending it backward reverses that order in both views

#### Scenario: Select a covered caption
- **WHEN** another object covers a caption
- **THEN** the caption remains selectable in the object list and can be brought forward

#### Scenario: Reload published layers
- **WHEN** the edit snapshot is saved and reloaded
- **THEN** layer order is retained with undo, preview and publication
- **AND** legacy generic-field readers preserve the stored settings

### Requirement: Preserve client description line breaks
Client description paragraphs SHALL render explicit newlines in both views without changing the saved words.

#### Scenario: Add a description line
- **WHEN** the editor enters Enter in a description textarea or Shift+Enter inline
- **THEN** the description displays separate lines in the manager preview and client screen

### Requirement: Keep editor placeholders out of shared geometry
Editor-only placeholders SHALL NOT shift the shared slide geometry relative to the client view.

#### Scenario: A slide has an empty optional header
- **WHEN** editing mode is enabled or disabled
- **THEN** a drawing overlaps the same caption position in both modes
