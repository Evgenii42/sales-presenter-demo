## ADDED Requirements

### Requirement: Manager itinerary SHALL remain a compact single row
The private itinerary SHALL occupy at most 40 CSS pixels in height on supported desktop layouts, regardless of story length. It SHALL be visually smaller than the main stage menu.

#### Scenario: Long selected story
- **WHEN** selected slides exceed available width
- **THEN** the list remains one row with horizontal scrolling and working scroll controls, and the active item is revealed

#### Scenario: Truncated title
- **WHEN** a slide title is visually shortened
- **THEN** the full title remains available through a tooltip and an accessible label

#### Scenario: Short labels
- **WHEN** a long heading is shown in the compact itinerary
- **THEN** a short meaningful label is used, while the full authored heading remains unchanged

#### Scenario: Active item reaches an edge
- **WHEN** the manager selects an item at the edge of the visible list
- **THEN** the list reveals its previous and next items when they exist and fit, or centers the item with visible neighboring edges on narrow layouts

#### Scenario: No selected story
- **WHEN** continuation requires an interest selection
- **THEN** the existing choose-story action remains available in the same compact row
