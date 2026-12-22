## ADDED Requirements

### Requirement: Fit the presentation page to its content
The client and manager preview SHALL scale the full composition using its occupied content height, without an empty fixed canvas tail, and SHALL retain all text, media aspect and frame annotations.

#### Scenario: Wide movie on a client page
- **WHEN** a presentation movie is shown at1366x768,1920x1080 or2560x1080
- **THEN** the complete movie and its captions fit the page, with a compact heading/logo row and no artificial1000px page tail

#### Scenario: Whole-slide drawings or editing
- **WHEN** the slide contains drawings in whole-slide coordinates or editing is enabled
- **THEN** its original1200x1000 coordinate system and header layout remain intact

### Requirement: Give the manager preview more available width
The manager SHALL initially allocate40percent to tools and60percent to the preview within existing minimum sizes, retaining the user's saved divider preference.

#### Scenario: Existing panel preference
- **WHEN** a manager has saved a divider width
- **THEN** that preference is retained and can still be adjusted with the pointer or keyboard

### Requirement: Keep presentation state independent from layout
Layout updates SHALL preserve the video element, playback position, explicit scene navigation and privacy of manager controls and needs.

#### Scenario: Resize while a video plays
- **WHEN** the client viewport changes
- **THEN** the same video element continues without a layout-triggered seek, restart or exposed controls
