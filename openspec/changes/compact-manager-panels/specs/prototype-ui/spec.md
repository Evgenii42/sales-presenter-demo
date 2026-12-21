## ADDED Requirements

### Requirement: Compact manager presentation controls
The manager interface SHALL reduce unnecessary outer spacing and retain usable controls throughout all visible presentation stages without changing authored media coordinates.

#### Scenario: Review any stage on a desktop screen
- **WHEN** a scene is opened at1366x768 or1600x1000
- **THEN** the authored canvas remains1200x1000
- **AND** no horizontal page overflow is introduced
- **AND** the client has no manager controls

### Requirement: Collapsible manager cards
Manager cards SHALL be collapsible while retaining their state and values independently of authored presentation data.

#### Scenario: Collapse and reopen a card
- **WHEN** the manager activates the disclosure control
- **THEN** the body hides and aria-expanded reflects the state
- **AND** expanding restores the same controls and entered values
- **AND** the choice is remembered in the same workspace/browser

#### Scenario: Enter editing mode
- **WHEN** the editor is enabled
- **THEN** enhanced card bodies remain available for editing
- **AND** disclosure controls do not intercept authoring interactions

#### Scenario: Present to the client
- **WHEN** a card is collapsed by the manager
- **THEN** the client slide, playback and saved needs remain unchanged

### Requirement: Consistent manager disclosure icons
Native details and enhanced manager cards SHALL use matching chevrons in size, stroke, color, placement and open/closed direction.

#### Scenario: Compare two header types
- **WHEN** a native and enhanced panel are both open or both closed
- **THEN** their chevrons have the same18pxgeometry and black1.7stroke
- **AND** their header insets match

### Requirement: Separate chapter tabs from the scrollbar
The top navigation SHALL provide a clear gap between the selected-tab border and the horizontal scrollbar while retaining compact, readable tabs.

#### Scenario: Scroll the chapter navigation
- **WHEN** the manager scrolls at normal or enlarged display scale
- **THEN** the selected-tab border does not touch the scrollbar
- **AND** chapter labels and scroll buttons remain usable
