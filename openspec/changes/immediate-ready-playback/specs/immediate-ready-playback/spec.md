## ADDED Requirements

### Requirement: Immediate native-ready playback
The manager SHALL start an eligible presentation movie when its native player has sufficient data to play, without a two-second delay and without an extra full-file fetch solely to confirm autoplay readiness.

#### Scenario: Native data becomes ready
- **WHEN** an eligible movie becomes natively ready outside editing
- **THEN** the manager attempts playback immediately and retains existing client synchronization

### Requirement: Explicit control remains authoritative
An automatic attempt SHALL NOT override a manual pause, seek, editor visit, completed movie or rejected play attempt during the same node/key/source visit.

#### Scenario: Manager pauses the movie
- **WHEN** the manager pauses the current movie and readiness events recur
- **THEN** the movie remains paused until an explicit Play or Replay

### Requirement: Current file keeps network priority
Starting playback SHALL NOT mark a partly buffered movie fully loaded for selected-next speculation.

#### Scenario: Movie can play with only a partial buffer
- **WHEN** the current movie starts with sufficient but partial native data
- **THEN** its full-media marker is not set until full native buffering is confirmed
