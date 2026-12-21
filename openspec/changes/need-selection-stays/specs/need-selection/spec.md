## ADDED Requirements

### Requirement: Need choices do not navigate
Selecting or deselecting a need SHALL preserve the current slide in both manager and client windows while persisting the selection, updating graph highlights and planning the next slide.

#### Scenario: Manager selects two alternatives
- **WHEN** the manager selects two need options on a slide or its graph
- **THEN** both windows remain on the original slide and both needs remain selected
- **AND** pressing Next enters the first selected path, then the next path and the common merge once

#### Scenario: Manager changes a need on a summary
- **WHEN** a need option is changed on a block summary
- **THEN** the summary remains visible rather than opening the block entry

### Requirement: Separate choice focus and advance
Opening a choice node SHALL expose its options without auto-navigation. Explicit Next and ordinary screen navigation SHALL remain available.

#### Scenario: Manager opens a branching node
- **WHEN** a manager opens an N-node with a previously selected option
- **THEN** no slide transition occurs until an explicit navigation action

### Requirement: Consistent runtime without content replacement
The fix SHALL apply to all five active working refs while preserving their author documents, media, layout, graph links, base and accepted snapshots exactly.

#### Scenario: Runtime is published
- **WHEN** the compatible runtime is synced to active author refs
- **THEN** only runtime files and script cache keys change and public checks confirm selections stay on the current slide in every copy
