## ADDED Requirements

### Requirement: Bounded selected successor
The runtime SHALL fetch at most one uniquely resolved published successor from the existing Next projection, with one speculative request, an 8 MiB file limit and a 16 MiB retained limit per window.

#### Scenario: Selection changes while warming
- **WHEN** another next target is selected
- **THEN** only obsolete speculative work is cancelled and current DOM, title, source and playback time remain unchanged

#### Scenario: Unresolved choice or editor preview
- **WHEN** Next is unresolved, its common record is ambiguous, or editing is active
- **THEN** speculative media requests do not start

### Requirement: Scoped ownership and fallback
Cache entries SHALL be scoped by workspace, source ref, publication revision and path, and SHALL release unleased object URLs on eviction or page hide. A non-persisted page hide SHALL release all entries; persisted BFCache suspension SHALL preserve connected player leases and stop speculation.

#### Scenario: Browser retains the page in BFCache
- **WHEN** pagehide is persisted and pageshow later restores the page
- **THEN** the connected current player's Blob URL remains valid, speculative work stops while suspended, and the next route is recalculated on restoration

#### Scenario: Completed successor is opened
- **WHEN** explicit Next opens a cached target
- **THEN** its completed Blob is leased to that target without cancelling its current player and the existing full-load plus 2000 ms autoplay policy remains in effect

#### Scenario: Error, cancellation or constrained connection
- **WHEN** speculation fails, exceeds limits, or Save-Data or a slow effective connection is active
- **THEN** normal media loading remains available and speculative errors do not alter presentation state

#### Scenario: Another publication or workspace
- **WHEN** the same path occurs in another publication or workspace
- **THEN** a cache entry from the first scope is not reused
