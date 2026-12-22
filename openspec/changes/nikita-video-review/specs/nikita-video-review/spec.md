## ADDED Requirements

### Requirement: Complete current review catalog
The page SHALL list every active Nikita video fragment with its source version, story and real duration.

#### Scenario: Reviewer opens the catalog
- **WHEN** the page opens
- **THEN**40distinct active video files are grouped by block and story
- **AND** movie bytes are not fetched before user action.

### Requirement: Local review notes
Notes SHALL remain associated with the exact source version and support explicit timestamped exports.

#### Scenario: Manifest changes a video
- **WHEN** a new source hash replaces an older video
- **THEN** old notes remain under the previous version
- **AND** new-version notes begin separately.

#### Scenario: Local storage is full
- **WHEN** saving throws a storage error
- **THEN** the page shows the failure
- **AND** in-memory notes can still be exported.

### Requirement: Controlled playback
Only one video SHALL play at a time, and time deep links SHALL seek while paused.

#### Scenario: Reviewer follows a time link
- **WHEN** a valid video and time fragment is opened
- **THEN** the correct video seeks to that time without autoplay.
