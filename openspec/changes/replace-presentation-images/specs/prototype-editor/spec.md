## ADDED Requirements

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
