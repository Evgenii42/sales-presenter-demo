## ADDED Requirements

### Requirement: Isolate two author workspaces from the final presentation
The editor SHALL provide two separate author URLs and a final URL with independent published documents, drafts and preview channels.

#### Scenario: Publish an author copy
- **WHEN** an author publishes changes in their workspace
- **THEN** only that workspace document and its new media are written
- **AND** the other author and final documents remain unchanged

#### Scenario: Merge and synchronize the evening result
- **WHEN** the owner compares both published copies against their common base
- **THEN** independent changes are combined and conflicting changes require an explicit resolution
- **AND** a valid resolved result synchronizes the final document, both author copies and the common base atomically

#### Scenario: A concurrent publication appears
- **WHEN** a remote document or main ref changes during publication or synchronization
- **THEN** the stale write is rejected rather than retried as an overwrite

### Requirement: Support WebP images and WebM video in presentation media
The prototype SHALL support uploaded WebP images and WebM video in the presentation visual container, including persistence, publication and client playback.

#### Scenario: Replace an image with video
- **WHEN** the editor selects a valid WebM file
- **THEN** the slide shows a playable video in the same visual composition
- **AND** the local draft survives reload without embedding the video into the published JSON

#### Scenario: Show video to the client
- **WHEN** the manager plays, pauses or seeks a video
- **THEN** the matching client view follows that media state without receiving private editor controls

#### Scenario: Reject invalid media
- **WHEN** a file is malformed, unsupported or exceeds the published limit
- **THEN** the editor explains the issue and preserves the previous slide media and draft
