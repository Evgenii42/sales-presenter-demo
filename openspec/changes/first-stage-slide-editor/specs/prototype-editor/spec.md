## ADDED Requirements

### Requirement: Author slides within the first stage
The editor SHALL create, rename and delete slides within the first stage while retaining the ten authored stage names. A new slide SHALL show a Samolet image by default and SHALL support existing image, text, caption and drawing tools. Definitions, order and deletions SHALL be included in the complete snapshot and restored in a fresh browser. Deletion SHALL be undoable. Client state arriving before its definition SHALL wait safely.

#### Scenario: Complete an editing path
- **WHEN** an editor creates and renames a slide, replaces its image and publishes
- **THEN** a fresh browser can open the same slide with its title, picture and captions

#### Scenario: Delete an unnecessary slide
- **WHEN** an editor deletes an original or custom first-stage slide
- **THEN** the menu and next-step route omit it and undo can restore it
- **AND** publishing and reloading retain the deletion
