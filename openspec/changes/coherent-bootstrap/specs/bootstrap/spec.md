## ADDED Requirements

### Requirement: Coherent initial presentation
The presentation SHALL expose the selected workspace document before displaying its first substantive stage frame, and SHALL preserve the active session preview as the client authority.

#### Scenario: Slow publication
- **WHEN** the workspace document is pending
- **THEN** a loading notice is shown instead of a built-in default frame
- **AND** the latest queued client state is applied after reconciliation

#### Scenario: Provider failure
- **WHEN** API and raw reads fail
- **THEN** only the deployed snapshot of the selected workspace is used
- **AND** an unavailable workspace produces an explicit error

### Requirement: Repeated state preserves media
Identical previews and frame events SHALL preserve the current media element and playback position. Selecting needs SHALL continue to update choices and the future itinerary without changing the current visual.

#### Scenario: Duplicate preview
- **WHEN** the same document and media ref arrive again
- **THEN** duplicate hydration and reconciliation are skipped

#### Scenario: Overlapping publication reads
- **WHEN** two callers request publication before the first read finishes
- **THEN** both await the same request
