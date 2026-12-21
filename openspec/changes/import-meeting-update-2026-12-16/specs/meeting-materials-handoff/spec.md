## ADDED Requirements

### Requirement: Preserve meeting source materials
The repository SHALL preserve all ten supplied meeting update files with original filenames, bytes and SHA-256 hashes, and SHALL provide a readable index for the next contributor.

#### Scenario: Retrieve the meeting package
- **WHEN** a contributor opens content/meeting-2026-12-16
- **THEN** all five videos, the DOCX, transcript, PDF, HTML guide and complete ZIP are available
- **AND** the manifest permits verification against the supplied originals

### Requirement: Distinguish discussion from current decisions
Meeting notes SHALL distinguish historical proposals, unresolved questions and later superseding user instructions. The import SHALL preserve current runtime, shared presentation edits and author workspaces.

#### Scenario: A meeting suggestion was superseded
- **WHEN** meeting notes propose removing a slide that later user instructions restored
- **THEN** the handoff identifies the later decision and does not apply the historical removal

### Requirement: Preserve video kit and verification limits
The complete video kit SHALL remain available as supplied. Extracted source files SHALL retain relative references. File integrity checks SHALL NOT be described as video rendering, browser acceptance or factual validation.

#### Scenario: Continue video production
- **WHEN** a contributor opens the extracted guide and kit
- **THEN** the supplied editable examples and original archive are available
- **AND** unperformed render and acceptance checks remain explicit
