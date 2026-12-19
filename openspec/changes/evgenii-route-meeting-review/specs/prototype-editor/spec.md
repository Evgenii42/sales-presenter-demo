## ADDED Requirements

### Requirement: Opt-in route presentation review
Only the flagged fourth-stage records in Evgenii's workspace SHALL use delayed automatic playback, private speed buttons and a client readiness handshake. Other workspaces and stages SHALL retain their content and previous playback policy.

#### Scenario: Present a route video
- **WHEN** a flagged video slide opens in presentation mode
- **THEN** its manager video starts approximately two seconds after the complete media file has downloaded, ends without looping and keeps its final frame
- **AND** manual play remains available before that download completes and cancels that pending automatic start
- **AND** the client follows play, pause, seek and speed without visible controls
- **AND** navigation, editing, manual play/pause or seeking cancels a pending automatic start

#### Scenario: The client is opened late or loads slowly
- **WHEN** a flagged client video becomes ready after the manager has started or paused
- **THEN** it requests the current frame-scoped playback state and converges to the manager state

### Requirement: Reviewed route content is an author change
Evgenii's route block SHALL contain the simplified destination film, a geographic future-metro explanation and only the two agreed transport modes. The current final, all accepted baselines and all other authors SHALL remain unchanged.

#### Scenario: Review both travel methods
- **WHEN** both transport choices are selected
- **THEN** both existing stories run in order and rejoin once before infrastructure
- **AND** no choice prompts for a selection instead of choosing a story silently
- **AND** budget, address and unrelated needs survive cleanup and reload

#### Scenario: Explain the future metro connection
- **WHEN** the future-metro film plays
- **THEN** it starts with the project and neighboring stations and smoothly pulls back to the Moscow metro and MCC network
- **AND** construction is distinguished from operating lines without promising opening dates or walking minutes

#### Scenario: The shared city film was already shown
- **WHEN** the second transport story reaches the same city film
- **THEN** automatic playback is suppressed for that already-shown film during this page session
- **AND** the manager can manually replay it
