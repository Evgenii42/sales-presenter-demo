## ADDED Requirements

### Requirement: Private Evgenii learning entry
Only the Evgenii manager SHALL expose a question-mark action opening training videos in an accessible modal.

#### Scenario: Open and close training
- **WHEN** an Evgenii manager activates the question-mark action
- **THEN** a labelled modal with close action and keyboard containment is shown
- **AND** Escape returns focus to the trigger
- **AND** final, other authors and client screens do not expose this entry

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
