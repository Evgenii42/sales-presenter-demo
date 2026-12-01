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



### Requirement: Replace presentation images
The editor SHALL let a manager replace the main illustration and company-card images using an existing library asset or an uploaded JPG/PNG/WebP. It SHALL offer placement, preview and original-image restore. Caption edits SHALL remain associated with the same frame; drawings SHALL be cleared by default unless the editor chooses to keep them.

#### Scenario: Replace a picture
- **WHEN** an editor uploads a valid raster and confirms replacement
- **THEN** the image changes in the manager preview and linked client view
- **AND** it survives a page reload and can be undone with the previous drawings restored

### Requirement: Publish image files without another host
New picture bytes SHALL be validated, optimized and stored outside undo snapshots. Shared publication SHALL write separate media/editor assets to GitHub and only relative paths to the shared JSON. It SHALL preserve existing different files, keep JSON unchanged on failed asset upload and reuse an identical uploaded asset on retry.

#### Scenario: JSON conflict after asset upload
- **WHEN** the image file is uploaded but the JSON SHA becomes stale
- **THEN** publication does not overwrite shared JSON
- **AND** a retry reuses the already uploaded identical image

### Requirement: Compatible image edit format
The editor SHALL read v1 and v2 edit files and migrate a v1 local draft. New shared image publications SHALL use schema v2. Local JSON export SHALL include unpublished image data once per path, while the published JSON SHALL contain no embedded pixel data.

#### Scenario: Import an older draft
- **WHEN** a v1 draft is present on first use of the new editor
- **THEN** its textual and object changes remain available
- **AND** future changes are saved in the new local storage format
