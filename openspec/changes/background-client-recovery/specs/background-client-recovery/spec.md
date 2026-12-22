## ADDED Requirements

### Requirement: Authoritative recovery without stealing focus
The client SHALL continue processing hidden scene/editor/media updates and SHALL request fresh scene and editor/playback state when becoming visible, on pageshow and on resume. Background recovery SHALL reuse existing readiness channels without new polling or focus, resize, popup or fullscreen actions.

#### Scenario: Hidden navigation and paused seek
- **WHEN** the manager changes scene, pauses, seeks and changes speed while the client is hidden
- **THEN** the client accepts current state and recovers the latest scene and video position on return without replaying from zero or forcing a paused or ended movie to play

#### Scenario: Client resumes from an obsolete scene key
- **WHEN** a client restores with an obsolete scene key
- **THEN** it requests both fresh public scene and unconditional editor state rather than relying only on key-gated media-ready

### Requirement: Private observed client status
The manager SHALL display a compact private status derived from actual client visibility and observed paused state, scoped to the current workspace/session. It SHALL distinguish hidden visibility from a same-source paused mismatch while the manager plays, without inferring capture status from visibility.

#### Scenario: Hidden video is browser-paused
- **WHEN** a current client reports native paused while the manager plays the same source
- **THEN** the manager reports that mismatch privately without a modal, toast or focus change

#### Scenario: Session changes or client status expires
- **WHEN** a new session opens or client reports become stale
- **THEN** old-session reports are cleared and expired reports do not claim a current visible or playing state

### Requirement: Explicit separate client window
A plain explicit click on the client button SHALL open a normal resizable client window in the same browser profile, reusing a stable target scoped to the current workspace and session. The manager and client SHALL retain distinct role titles across navigation. Only that explicit click SHALL focus or create the client window.

#### Scenario: Manager opens or reopens the client screen
- **WHEN** the manager clicks the client button while presenting
- **THEN** a separate native window opens or the existing client window is reused without resetting the current manager player

#### Scenario: Browser blocks the popup
- **WHEN** window.open returns no handle
- **THEN** the usable client href remains available through the normal anchor path and a quiet private hint explains browser popup permission
