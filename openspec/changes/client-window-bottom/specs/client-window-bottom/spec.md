## ADDED Requirements

### Requirement: Initial client position at the bottom edge
On a plain explicit opening click, the manager SHALL request a client window aligned with the bottom of the current screen work area. Positioning SHALL remain within available screen bounds and SHALL preserve the existing separate-window and fallback behavior.

#### Scenario: First opening on a screen with a taskbar
- **WHEN** a new client window is created
- **THEN** its initial geometry uses available screen bounds and its outer bottom is aligned above the taskbar when the browser permits positioning

#### Scenario: Manager has moved an existing client
- **WHEN** the button reuses an existing client window or background state changes
- **THEN** the application does not move or resize that window
