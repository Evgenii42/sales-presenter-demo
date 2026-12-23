## ADDED Requirements

### Requirement: Warm the selected next movie
The manager SHALL resolve the actual published common frame and warm at most one selected successor movie, looking through at most 12 static future frames of the selected itinerary.

#### Scenario: A static prologue precedes a movie
- **WHEN** the chosen story begins with a static prologue
- **THEN** the upcoming movie may be warmed without guessing another unselected branch or changing the current scene

### Requirement: One speculative downloader
Only the manager SHALL download speculative media. The client SHALL adopt matching completed Blobs under the existing retained caps and use native loading when warm data is unavailable.

#### Scenario: Both windows are open
- **WHEN** the selected movie is fully prefetched
- **THEN** both windows can reuse that completed file after an explicit transition without a second speculative download

### Requirement: Ordered lease handoff
Out-of-order scene and editor messages SHALL NOT revoke the warm file before the client attaches and leases its current media node.

#### Scenario: Next metadata arrives first
- **WHEN** a future descriptor arrives before the current scene update
- **THEN** the client keeps its prior desired file until current media is attached

### Requirement: Existing caps and explicit controls remain
The pool SHALL preserve its 8 MiB per file, 16 MiB and two-entry retained limits, current-file network priority, manual controls, editor suppression and BFCache behavior.

#### Scenario: The selected file is too large
- **WHEN** its size exceeds the speculative limit
- **THEN** it remains available through ordinary native loading and the cap is not increased implicitly
