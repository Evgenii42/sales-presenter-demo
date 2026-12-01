# Prototype editor

## Purpose

Дать команде возможность править демонстрационную презентацию прямо в интерфейсе, без отдельной базы и без изменения исходного сценария для каждой правки.

## Requirements

### Requirement: Small editor entry
The manager view SHALL provide a small pencil button in the bottom-right corner. Prototype code 8378 SHALL reveal editing tools and SHALL NOT authorize GitHub writes. The client view SHALL NOT expose the editor controls.

#### Scenario: Open and close editing
- **WHEN** a manager enters the correct code using the small pencil button
- **THEN** the editor toolbar appears
- **AND** closing the tools or reloading hides the toolbar without discarding the draft

### Requirement: Edit presentation text and caption count
The editor SHALL support inline editing of client titles, context, captions and manager content. It SHALL allow adding, deleting and reordering image caption pills, including an empty set. Editing SHALL NOT collect client answers or meeting notes.

#### Scenario: Change caption set
- **WHEN** an editor changes a caption, adds another or deletes the last remaining caption
- **THEN** the preview displays exactly that set and undo can restore the prior state

#### Scenario: Edit manager cue
- **WHEN** an editor changes a manager cue
- **THEN** the manager view displays the new cue
- **AND** the client presentation does not display the cue

### Requirement: Draw and transform objects
The editor SHALL provide circle, square, pencil, arrow and text tools on the scene image. Objects SHALL support selection, movement, resize, color, line width and deletion. Coordinates SHALL remain anchored to the source image across cover/contain layouts. Text glyphs SHALL retain their proportions.

#### Scenario: Draw across two views
- **WHEN** the editor draws on the manager preview and the linked client screen has a different image viewport
- **THEN** the drawing remains tied to the same image location

### Requirement: Reorder existing blocks
The editor SHALL support drag handles and earlier/later controls for navigation items, manager cards, client sections and caption pills within their existing container. This SHALL change visual order only and SHALL NOT rewrite branching or the next-scene graph.

#### Scenario: Reorder navigation
- **WHEN** an editor moves a navigation item
- **THEN** its label and click destination stay attached to its scene identifier
- **AND** the story graph is unchanged

### Requirement: Draft and import safety
The editor SHALL persist local drafts, support undo/redo and validated JSON import/export, and treat imported text as text. Invalid IDs, reserved field names, coordinates, excessive counts or malformed paths SHALL be rejected without a global application error.

#### Scenario: Import invalid object
- **WHEN** an imported pencil has no points or an object has no valid ID
- **THEN** the editor shows an error and preserves the existing draft

### Requirement: Publish through GitHub
Shared edits SHALL be stored in the root presentation-edits.json using GitHub Contents API. A user-supplied repository write token SHALL be required and SHALL NOT enter localStorage, exported data or preview messages. The editor SHALL compare per-record baselines and file SHA before writing, preserve unrelated records and reject conflicting updates. Existing shared edits SHALL survive interface releases.

#### Scenario: Conflict
- **WHEN** another editor changes the same record after the local draft was created
- **THEN** publication stops and does not overwrite the remote edit
- **AND** the user can export the draft, discard local changes, reload and reconcile manually

#### Scenario: Empty or unsupported shared file
- **WHEN** GitHub returns an empty file or a response without supported Base64 content
- **THEN** the editor shows a clear message about the shared JSON instead of silently replacing it
