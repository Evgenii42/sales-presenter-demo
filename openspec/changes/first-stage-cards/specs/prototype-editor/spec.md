## ADDED Requirements

### Requirement: Position captions on images
The prototype editor SHALL allow managers to position captions freely inside their image, including first-stage card captions. Positions SHALL use normalized coordinates and survive reload, JSON transfer, shared publication and client preview. Existing files without positions SHALL retain their original layout. Drawing tools and text editing SHALL continue to work.

#### Scenario: Move a caption
- **WHEN** an editor drags a caption on an image
- **THEN** its position changes within that image and is saved as a local draft
- **AND** undo restores the prior position

#### Scenario: Share a caption position
- **WHEN** an editor exports or publishes positions
- **THEN** another viewer displays the same relative positions at a different viewport width
