## ADDED Requirements

### Requirement: Fill empty slide text fields
The editor SHALL expose a text form for the client title, introductory paragraph, image context and private manager cue and action. New slides SHALL include ordinary client text slots. Empty values SHALL render without undefined. Editor placeholders SHALL remain outside published text. A form save SHALL be undoable as one operation.

#### Scenario: Fill a new slide
- **WHEN** the author fills the empty cue and client paragraphs through the text form
- **THEN** the manager sees all fields and the client sees only the client paragraphs
- **AND** publication and a fresh browser retain the same content

### Requirement: Author visual answers on custom slides
The editor SHALL configure a custom first-stage slide with no needs, shared intake or a private question with answer choices. Each answer SHALL select an independent image, text and captions through existing tools. Definitions SHALL publish in the snapshot; the client SHALL receive only the visual variant. Deleted slots SHALL not be reused. Configuration SHALL support undo and fresh-browser restoration.

#### Scenario: Switch answers without mixing content
- **WHEN** the manager selects two answers in turn
- **THEN** the client sees each answer's image and captions without the question controls
- **AND** returning to an answer restores its visual content

#### Scenario: Remove and replace an answer
- **WHEN** an author deletes a choice and adds another
- **THEN** the new choice starts with an unmodified default frame
- **AND** a disabled needs block stays hidden until editing is enabled
