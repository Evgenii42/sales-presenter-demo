# Prototype editor

## Purpose

Дать команде возможность править демонстрационную презентацию прямо в интерфейсе, без отдельной базы и без изменения исходного сценария для каждой правки.

## Requirements

### Requirement: Author visual answers on custom slides
The editor SHALL configure a custom first-stage slide with no needs, shared intake or a private question with answer choices. Each answer SHALL select an independent image, text and captions through existing tools. Definitions SHALL publish in the snapshot; the client SHALL receive only the visual variant. Deleted slots SHALL not be reused. Configuration SHALL support undo and fresh-browser restoration.

#### Scenario: Switch answers without mixing content
- **WHEN** the manager selects two answers in turn
- **THEN** the client sees each answer's image and captions without the question controls
- **AND** returning to an answer restores its visual content

#### Scenario: Remove and replace an answer
- **WHEN** an author deletes a choice and adds another
- **THEN** the new choice starts with an unmodified default frame
- **AND** a disabled needs block stays hidden until editing is enabled

### Requirement: Fill empty slide text fields
The editor SHALL expose a text form for the client title, introductory paragraph, image context and private manager cue and action. New slides SHALL include ordinary client text slots. Empty values SHALL render without undefined. Editor placeholders SHALL remain outside published text. A form save SHALL be undoable as one operation.

#### Scenario: Fill a new slide
- **WHEN** the author fills the empty cue and client paragraphs through the text form
- **THEN** the manager sees all fields and the client sees only the client paragraphs
- **AND** publication and a fresh browser retain the same content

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
Shared edits SHALL use root presentation-edits.json and GitHub Contents API. A repository token SHALL be required and never stored or previewed. Publication SHALL replace the complete snapshot without merging remote records. A stale SHA SHALL be retried once. The latest API snapshot SHALL take precedence over stale Pages and drafts; superseded drafts SHALL remain as importable backups. Code releases SHALL preserve shared edits.

#### Scenario: Replace a prior publication
- **WHEN** the user publishes the current presentation
- **THEN** the complete current snapshot replaces the prior snapshot
- **AND** older unrelated records are not merged into it

#### Scenario: SHA changes during publication
- **WHEN** the first PUT returns 409
- **THEN** the editor reads a fresh SHA and retries the same snapshot once

#### Scenario: Invalid token
- **WHEN** GitHub rejects authentication with 401
- **THEN** the draft remains available and the UI explains that the editor code is not a GitHub token

#### Scenario: Read a new publication
- **WHEN** the API has a newer snapshot than Pages or a saved draft
- **THEN** the newer snapshot is displayed and an obsolete local draft remains available as a separate backup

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
- **THEN** the current snapshot is retried once with a fresh SHA
- **AND** a retry reuses the already uploaded identical image

### Requirement: Compatible image edit format
The editor SHALL read v1 and v2 edit files and migrate a v1 local draft. New shared image publications SHALL use schema v2. Local JSON export SHALL include unpublished image data once per path, while the published JSON SHALL contain no embedded pixel data.

#### Scenario: Import an older draft
- **WHEN** a v1 draft is present on first use of the new editor
- **THEN** its textual and object changes remain available
- **AND** future changes are saved in the new local storage format



### Requirement: Position captions on images
The prototype editor SHALL allow managers to position captions freely inside their image, including first-stage card captions. Positions SHALL use normalized coordinates and survive reload, JSON transfer, shared publication and client preview. Existing files without positions SHALL retain their original layout. Drawing tools and text editing SHALL continue to work.

#### Scenario: Move a caption
- **WHEN** an editor drags a caption on an image
- **THEN** its position changes within that image and is saved as a local draft
- **AND** undo restores the prior position

#### Scenario: Share a caption position
- **WHEN** an editor exports or publishes positions
- **THEN** another viewer displays the same relative positions at a different viewport width



### Requirement: Author slides within the first stage
The editor SHALL create, rename and delete slides within the first stage while retaining the ten authored stage names. A new slide SHALL show a Samolet image by default and SHALL support existing image, text, caption and drawing tools. Definitions, order and deletions SHALL be included in the complete snapshot and restored in a fresh browser. Deletion SHALL be undoable. Client state arriving before its definition SHALL wait safely.

#### Scenario: Complete an editing path
- **WHEN** an editor creates and renames a slide, replaces its image and publishes
- **THEN** a fresh browser can open the same slide with its title, picture and captions

#### Scenario: Delete an unnecessary slide
- **WHEN** an editor deletes an original or custom first-stage slide
- **THEN** the menu and next-step route omit it and undo can restore it
- **AND** publishing and reloading retain the deletion

### Requirement: Author ordinary and interactive screens across the story
The editor SHALL allow original and added screens in every stage to be configured as ordinary or interactive. Interactive screens SHALL have manager-only questions and stable independent visual states for each answer, with authored transitions.

#### Scenario: Configure an original screen
- **WHEN** an editor changes an original screen to interactive and adds answers
- **THEN** the manager can select an answer and the client sees its visual state without the question or answer controls
- **AND** changing back to ordinary restores a usable base frame without interactive inputs


### Requirement: Create connected screens and choice nodes in menus
The editor SHALL allow new base screens and named choice nodes to be created in the current stage menu, connected to existing and added nodes, and published through the shared JSON without rebuilding.

#### Scenario: Author and reopen a new route
- **WHEN** an editor creates a base screen and a choice node, connects them, and publishes
- **THEN** actual presentation navigation and the menu graph follow those connections
- **AND** a new browser loading the published snapshot restores the nodes, screen type, visual states and connections


### Requirement: Author disconnected placeholders and extensible choices
The editor SHALL allow disconnected screen and choice-node definitions directly from the graph dialog, and SHALL label them as unconnected. It SHALL allow up to twenty stable answer slots with arbitrary labels and explicit destinations. Used graph components SHALL be reachable and end at a valid continuation.

#### Scenario: Add a walking story
- **WHEN** an editor creates an unconnected screen, adds a third answer named walking to the original travel question and assigns the screen as its destination
- **THEN** selecting that answer opens its independent visual and follows its authored continuation
- **AND** walking is not silently substituted by public transport


### Requirement: Edit narrative text above the visual
The editor SHALL expose the paragraph below the heading and above the image on original and added screens, for both ordinary and answer-specific visuals.

#### Scenario: Restore the route introduction
- **WHEN** an editor opens text settings on a route screen
- **THEN** the introduction above the image can be changed and is reflected in the scaled client composition

### Requirement: Enter authored branch choices consistently
The manager SHALL be able to enter an authored screen through its choice node from either the graph, the travel-choice controls or the selected-story action. Extra transport-stage graph choices SHALL be reflected beside the native choices, with updated labels. Choice nodes SHALL be resolved before opening a screen.

#### Scenario: Select a walking branch
- **WHEN** a valid graph adds a walking choice node with a pd continuation
- **THEN** clicking that node or selecting its travel button and starting the story opens its actual screen
- **AND** the client sees that screen without the manager choice controls

#### Scenario: Change a previously selected custom branch
- **WHEN** the manager chooses a native travel answer after a custom branch
- **THEN** the native answer determines the next screen without a stale custom override

#### Scenario: Restore an edited authored branch
- **WHEN** a branch is renamed in the editor and the page is reloaded
- **THEN** the travel button uses the current label and follows the same authored links


### Requirement: Isolate two author workspaces from the final presentation
The editor SHALL provide two separate author URLs and a final URL with independent published documents, drafts and preview channels.

#### Scenario: Publish an author copy
- **WHEN** an author publishes changes in their workspace
- **THEN** only that workspace document and its new media are written
- **AND** the other author and final documents remain unchanged

#### Scenario: Merge and synchronize the evening result
- **WHEN** the owner compares both published copies against their common base
- **THEN** independent changes are combined and conflicting changes require an explicit resolution
- **AND** a valid resolved result synchronizes the final document, both author copies and the common base atomically

#### Scenario: A concurrent publication appears
- **WHEN** a remote document or main ref changes during publication or synchronization
- **THEN** the stale write is rejected rather than retried as an overwrite

### Requirement: Support WebP images and WebM video in presentation media
The prototype SHALL support uploaded WebP images and WebM video in the presentation visual container, including persistence, publication and client playback.

#### Scenario: Replace an image with video
- **WHEN** the editor selects a valid WebM file
- **THEN** the slide shows a playable video in the same visual composition
- **AND** the local draft survives reload without embedding the video into the published JSON

#### Scenario: Show video to the client
- **WHEN** the manager plays, pauses or seeks a video
- **THEN** the matching client view follows that media state without receiving private editor controls

#### Scenario: Reject invalid media
- **WHEN** a file is malformed, unsupported or exceeds the published limit
- **THEN** the editor explains the issue and preserves the previous slide media and draft


### Requirement: Browse immutable workspace content history
The editor SHALL show the registered workspace ref and paginated commits for its content file, frozen to a head SHA, and SHALL validate a selected snapshot without changing the presentation.

#### Scenario: Inspect an old save
- **WHEN** the editor selects a commit from an older page
- **THEN** its validated content metadata and commit link are shown
- **AND** the current presentation and draft remain unchanged

### Requirement: Restore content without rewriting Git history
A confirmed restore SHALL archive the local draft and append a content-only commit using a non-force ref update, retaining application code and referenced historical media.

#### Scenario: Continue after a restore
- **WHEN** an editor confirms a historical snapshot with a write token
- **THEN** the former head remains the parent of the restore commit
- **AND** normal editing and publication continue from the restored state

#### Scenario: Another commit appears
- **WHEN** the workspace head changes after history was loaded
- **THEN** a different remote payload is not overwritten
- **AND** the local draft remains recoverable

#### Scenario: The restore acknowledgment is lost
- **WHEN** explicit retry finds the selected payload already saved
- **THEN** the existing commit is acknowledged without a second restore commit


#### Scenario: A live client sees restored media
- **WHEN** a restore brings back uploaded media absent from the previously loaded head
- **THEN** the client preview resolves that media at the restored commit without a page reload

### Requirement: Start a separate workspace from a historical snapshot
An editor with owner access SHALL be able to create a named registered copy from a selected snapshot, using the current final content as its merge baseline and preserving the source workspace.

#### Scenario: Complete interrupted registration
- **WHEN** the author branch was initialized but registry CAS failed
- **THEN** retry with the same ID and source marker completes registration
- **AND** existing edits in that author branch are preserved

#### Scenario: Reuse historical media
- **WHEN** a selected snapshot references WebP or WebM missing from current main
- **THEN** the new branch includes those immutable Git blobs
- **AND** an existing UUID with different content blocks the operation

### Requirement: Explain history operations and protect credentials
History operations SHALL show real progress, bound API requests, block repeated submission while pending, and keep tokens out of persistent storage.

#### Scenario: A restore takes time
- **WHEN** GitHub has not completed a requested write
- **THEN** the stage and elapsed time remain visible and cancel is disabled
- **AND** the token is cleared after the attempt or leaving the dialog


### Requirement: Author optional icon headers on every frame
Every original, added and answer-specific frame SHALL support an optional header above its heading with title, location and ordered icon captions. Its editor template SHALL be empty until manually filled.

#### Scenario: An empty header
- **WHEN** an editor opens any frame
- **THEN** the header can be filled from an empty template or toolbar action
- **AND** the client sees no placeholder or blank icon rows

#### Scenario: Change header items
- **WHEN** an editor adds, reorders or removes icon caption rows and saves
- **THEN** the frame shows the resulting content in the same scaled composition for the manager and client
- **AND** cancel preserves the previous content

#### Scenario: A different answer
- **WHEN** another answer-specific frame is selected
- **THEN** its header can be authored independently without overwriting the first answer header

#### Scenario: Choose ordinary importance markers
- **WHEN** an editor chooses an icon for a caption
- **THEN** common symbols for importance, information, questions, checks and flags are available before location-specific categories
- **AND** the selected symbol is previewed beside the selector

### Requirement: Persist icon header changes in existing workspace documents
Header changes SHALL use the existing validated edit document, undo, local storage, preview and publication flow without changing sibling content fields or introducing a separate service.

#### Scenario: Reload published metadata
- **WHEN** header edits are published and opened in a fresh browser
- **THEN** the same captions and icon choices are rendered for that frame
- **AND** the current author workspace publication scope is preserved

### Requirement: Preserve explicit caption line breaks
Image captions SHALL preserve explicit newline characters through editing, local persistence, publication and client rendering.

#### Scenario: Make a two-line caption
- **WHEN** an editor enters Shift+Enter while editing a caption on the slide or Enter in its text dialog
- **THEN** the saved caption contains a newline and appears on separate lines in both views


### Requirement: Synchronize only the approved client content slice
An explicitly approved source snapshot SHALL be copied into registered workspaces through descendant commits while preserving manager fields, navigation, later scenes and application code.

#### Scenario: Approve Maria content through the start of infrastructure
- **WHEN** the approved 17 frame records and their media are synchronized
- **THEN** all four active copies contain the same client slice
- **AND** their individual manager fields and unrelated records are preserved

#### Scenario: A sync write acknowledgment is lost
- **WHEN** a pending ref update may already have succeeded
- **THEN** retry inspects the recorded candidate SHA and completes the same plan without resetting completed branches

### Requirement: Share drawing and caption stacking in both views
The editor SHALL provide front/back actions for drawings and captions using one persisted stacking order in manager and client views.

#### Scenario: Bring an arrow above a caption
- **WHEN** an editor selects the arrow and brings it to the front
- **THEN** its pixels cover the caption at the overlap in both views
- **AND** sending it backward reverses that order in both views

#### Scenario: Select a covered caption
- **WHEN** another object covers a caption
- **THEN** the caption remains selectable in the object list and can be brought forward

#### Scenario: Reload published layers
- **WHEN** the edit snapshot is saved and reloaded
- **THEN** layer order is retained with undo, preview and publication
- **AND** legacy generic-field readers preserve the stored settings

### Requirement: Preserve client description line breaks
Client description paragraphs SHALL render explicit newlines in both views without changing the saved words.

#### Scenario: Add a description line
- **WHEN** the editor enters Enter in a description textarea or Shift+Enter inline
- **THEN** the description displays separate lines in the manager preview and client screen

### Requirement: Keep editor placeholders out of shared geometry
Editor-only placeholders SHALL NOT shift the shared slide geometry relative to the client view.

#### Scenario: A slide has an empty optional header
- **WHEN** editing mode is enabled or disabled
- **THEN** a drawing overlaps the same caption position in both modes
