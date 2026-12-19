## ADDED Requirements

### Requirement: Exact scoped film replacement
The release SHALL bind the supplied r02 WebM masters only to the six named scene families in evgeniiz, including their existing saved variants, and SHALL preserve every other record, graph, need and editor ref.

#### Scenario: Existing scene has saved variants
- **WHEN** a targeted scene has multiple saved records
- **THEN** each existing variant uses its corresponding new master
- **AND** no unrelated record, layout or branch is rewritten

### Requirement: Precise manager navigation
The release SHALL preserve 5297 source frames and expose 50 manager-only chapters with per-film times derived from frame indices at 25 fps.

#### Scenario: Manager selects a chapter after settled playback
- **WHEN** the manager pauses and selects any chapter
- **THEN** the customer video reaches the same exact chapter time
- **AND** the customer window shows no player controls or chapter menu

### Requirement: Ordinary labels and retained practical context
The release SHALL keep ordinary existing slide titles, add no extra visible status labels, and correct obsolete reference chapter pointers without losing factual distinctions between station-to-station time, full journeys and future infrastructure.

#### Scenario: Reviewer opens a new gallery card
- **WHEN** a supplied r02 film is displayed in the gallery
- **THEN** its ordinary name, notes and prior-film comparison are available without an added status badge
- **AND** the supplied movie remains unchanged and attribution is reachable

### Requirement: Actual public verification
The release SHALL verify all six downloaded public files and the published author document, and SHALL record first local Gemma review as text-only rather than visual approval.

#### Scenario: Pages deployment completes
- **WHEN** the six files are publicly available
- **THEN** their exact sizes and hashes match the source masters and public browser tests pass without source mocks
