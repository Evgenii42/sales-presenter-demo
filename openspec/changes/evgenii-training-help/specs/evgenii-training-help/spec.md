## ADDED Requirements

### Requirement: Private manager learning entry
Only the final and Evgenii managers SHALL expose a question-mark action beside the bottom editor pencil, opening training videos and examples in an accessible modal.

#### Scenario: Open and close training
- **WHEN** a final or Evgenii manager activates the question-mark action
- **THEN** a labelled modal with close action and keyboard containment is shown
- **AND** Escape returns focus to the trigger
- **AND** other authors and client screens do not expose this entry

#### Scenario: Find the entry beside the pencil
- **WHEN** the manager looks at the bottom editor action
- **THEN** the question mark is adjacent on the same baseline without overlap
- **AND** there is no duplicate help entry in the header

### Requirement: Training and examples sections
The catalogue SHALL separate interface training from practical meeting examples.

#### Scenario: Choose a meeting example
- **WHEN** the manager opens Examples
- **THEN** the supplied full-meeting and Eco Bunino dialogue movies are available with their own chapters
- **AND** selecting the section alone does not download the movie
- **AND** switching movies preserves the current client presentation

### Requirement: Lazy training playback and chapters
The training catalogue SHALL support multiple ready/draft/preparing items and load movies only after explicit user activation.

#### Scenario: Watch a chapter
- **WHEN** the manager activates a video or timestamped chapter
- **THEN** the selected movie plays in the help dialog at that chapter
- **AND** opening help alone does not fetch movie bytes
- **AND** closing pauses and releases the movie source
- **AND** preparing items are not falsely playable

#### Scenario: Loading fails
- **WHEN** the catalogue or a movie cannot load
- **THEN** the dialog shows a useful retry state without an unhandled error

### Requirement: Presentation isolation
Training interactions SHALL NOT modify meeting choices, presentation state, current slide/media or authored documents.

#### Scenario: Manager learns while a client slide is open
- **WHEN** the manager opens help, seeks a chapter and closes help
- **THEN** both presentation windows retain their original slide and media DOM
- **AND** no training video or private help UI is broadcast to the client
