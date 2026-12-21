## ADDED Requirements

### Requirement: Private video controls
Presentation video SHALL have no native controls in either canvas. Play, pause, replay, seek and speed controls SHALL appear only in the manager's separate panel, for existing and edited video slides.

#### Scenario: Control a clip without covering its labels
- **WHEN** the manager uses the external playback panel
- **THEN** both windows follow the same clip and time
- **AND** the client has neither playback controls nor the manager panel
- **AND** the manager panel disappears on slides without video

### Requirement: Seekable local video delivery
The development server SHALL support complete and single byte-range media requests so supplied WebM clips can be sought during local acceptance.

#### Scenario: Seek in a supplied clip
- **WHEN** the browser requests a valid byte range
- **THEN** the server returns the exact requested bytes with status 206 and Content-Range
- **AND** an unsatisfiable range receives status 416

### Requirement: Supplied route videos
Final stage four SHALL show the supplied overview, public-transport and car clips using the existing synchronized media mechanism without cropping map edges or obscuring source labels with old photograph overlays.

#### Scenario: Present a route clip
- **WHEN** the manager starts, pauses, seeks or replays a clip
- **THEN** the client follows the same media and position
- **AND** the final map remains visible after playback ends

### Requirement: Two sequential transport stories
The route entry SHALL offer public transport and car with multiple selection, sequential stories and one shared conclusion.

#### Scenario: Select both modes
- **WHEN** both transport modes are selected
- **THEN** each selected chain plays once before the shared morning and way-home slides
- **AND** Back and reload preserve the private choices
- **AND** duplicate intros and the separate personal-map slide are absent from compulsory navigation

### Requirement: Preserved content and editing
The increment SHALL preserve out-of-scope records, author documents, retired route records and the existing in-context map controls.

#### Scenario: Discuss a personal trip
- **WHEN** the manager reaches a route scene
- **THEN** the existing route map can be opened and shown to the client
- **AND** answers to the morning question remain available in the private request
- **AND** supplementary copy remains editable but collapsed outside editing
