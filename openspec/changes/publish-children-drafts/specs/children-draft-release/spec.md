## ADDED Requirements

### Requirement: Scoped draft binding
The release SHALL bind school v5 to E01.1 and garden v4 to E01.3 only in evgeniiz, SHALL use the existing ordinary titles without additional visible draft or status labels in either preview or gallery, and SHALL preserve other records and author refs.

#### Scenario: Two drafts replace previous media
- **WHEN** a reviewer opens E01.1 or E01.3 in Evgenii's published copy
- **THEN** the supplied film plays with its ordinary title and original precise chapters
- **AND** school v4 is excluded and all other scenes remain exact

### Requirement: Exact media and honest limitations
The release SHALL preserve supplied binary masters and previous films, and SHALL document unverified school and garden claims without claiming client readiness or a visual Gemma approval.

#### Scenario: Reviewer checks the public files
- **WHEN** both files have deployed to Pages
- **THEN** their downloaded sizes and hashes match the supplied source masters
- **AND** the review evidence records full decoding, local text-only Gemma findings and real public playback checks

### Requirement: Manager-only controls
Video playback controls and chapter navigation SHALL remain in the manager window only.

#### Scenario: Manager seeks a chapter
- **WHEN** playback has started in both windows and the manager pauses and selects a chapter
- **THEN** the customer video reaches that timestamp without exposing video controls
