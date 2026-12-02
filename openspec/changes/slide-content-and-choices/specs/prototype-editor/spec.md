## ADDED Requirements

### Requirement: Fill empty slide text fields
The editor SHALL expose a text form for the client title, introductory paragraph, image context and private manager cue and action. New slides SHALL include ordinary client text slots. Empty values SHALL render without undefined. Editor placeholders SHALL remain outside published text. A form save SHALL be undoable as one operation.

#### Scenario: Fill a new slide
- **WHEN** the author fills the empty cue and client paragraphs through the text form
- **THEN** the manager sees all fields and the client sees only the client paragraphs
- **AND** publication and a fresh browser retain the same content
