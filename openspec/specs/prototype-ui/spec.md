# Presentation interface

## Purpose

Сохранить текущий каркас презентации и разделение клиентского и менеджерского экранов при дальнейших правках.

## Requirements

### Requirement: Introduce company scale with the source infographic
The first visual of stage two SHALL use the company-scale infographic from the supplied Draw.io stage-two reference. The complete image SHALL be contained without cropping in both scaled views. Existing company description and the apartment-map flow SHALL remain available. Undated source figures SHALL have a manager-only verification note. The photograph library and shared user edits SHALL be retained.

#### Scenario: Show company scale before project choice
- **WHEN** the manager opens P02
- **THEN** both views display the complete source infographic instead of a project photograph
- **AND** the manager can still open and share the apartment map
- **AND** the manager sees the source-figure verification note separately from the client

### Requirement: Mirror the live map and return to the slide
The Samolet map link SHALL target https://samolet.ru/flats/?view_mode=map. Preparing capture SHALL replace the slide with a map waiting view in both windows. Captured frames SHALL appear in both previews. The manager SHALL have an explicit return button that stops capture and restores the current slide without clearing needs. Reloading a demo manager tab SHALL preserve its linked client session; a fresh manager tab SHALL start an independent meeting.

#### Scenario: Cancel before capture starts
- **WHEN** the manager returns to the presentation before the picker resolves
- **THEN** both windows restore the current slide
- **AND** a delayed picker response cannot restart the stopped stream

#### Scenario: Connect and reload
- **WHEN** a late client joins pending capture or the manager reloads
- **THEN** the client remains connected to the current meeting and receives the current mode

### Requirement: Present the Moscow company and project stage
Stage two SHALL retain its source name and contain only its own slides in the slide menu. Project selection SHALL be explicit. The comparison list SHALL include only Moscow projects, including New Moscow. P02 SHALL use the same scaled composition in both views. Managers SHALL be able to open the official Samolet map and share that browser tab; clients SHALL receive only its frames. Ending or cancelling capture SHALL retain the story.

#### Scenario: Stay within the stage
- **WHEN** a manager opens the stage-two slide menu
- **THEN** it offers no shortcut disguised as a slide to the next stage
- **AND** selecting a project explicitly starts that project's story

#### Scenario: Show the official map
- **WHEN** the manager selects the Samolet map tab for capture
- **THEN** the client sees its live frames with the project-map heading
- **AND** manager fields remain absent from the client view
- **AND** stopping capture reveals the current slide again

### Requirement: Figma presentation shell
The prototype SHALL use top navigation for the ten authored stages, manager tools on the left and a live client preview on the right. The desktop divider SHALL support pointer and keyboard resizing with a minimum of 460px per pane when the viewport permits.

#### Scenario: Resize panes
- **WHEN** the manager drags the divider or presses arrow keys while it is focused
- **THEN** the pane widths update, remain usable and persist locally

### Requirement: Public and private views
The client screen SHALL show the visual story and image captions while manager answers, cues and notes remain outside the client interface. A session SHALL synchronize scenes and selected visual variants across its two windows.

#### Scenario: Confirm a need
- **WHEN** the manager selects a transport or need variant
- **THEN** the client image, text or captions update for that variant
- **AND** manager answer fields remain private

### Requirement: Responsive presentation
The prototype SHALL remain usable from a 390px viewport through desktop sizes. The mobile menu SHALL remain within the viewport. Image captions SHALL appear as pills without arbitrary arrows to unrelated image positions. Apartment plans SHALL remain fully visible.

#### Scenario: Narrow viewport
- **WHEN** the prototype opens on a narrow viewport
- **THEN** the client preview appears above the manager tools and phase navigation scrolls within its own container



### Requirement: One working presentation and private needs
The UI SHALL expose one working edition without a model picker or rehearsal block. Opening cards SHALL contain no outgoing links. Manager preview and client SHALL display the same fixed composition with only a scale change. Complete needs SHALL open in a manager-only modal without navigating the client, and SHALL apply only on Save.

#### Scenario: Inspect the client composition
- **WHEN** the client viewport differs from the manager preview
- **THEN** the same composition is scaled and its cards do not reflow into a different arrangement

#### Scenario: Edit complete needs
- **WHEN** the manager opens, edits or cancels the needs modal
- **THEN** the client remains on the current slide and sees no private form
- **AND** Save updates the confirmed request without an extra client slide


### Requirement: Present stage three as a linear project overview
The prototype SHALL present the current brand edition of Eco Bunino stage three as four sequential photo slides grounded in the supplied Zhanna and brand diagrams. It SHALL NOT offer scene-specific answer branches or change overview artwork based on previously collected needs.

#### Scenario: A known need does not replace the overview
- **WHEN** a manager confirms school, car travel, rental or another need before selecting Eco Bunino
- **THEN** U01 through U04 retain their overview title, artwork and captions, with no answer selector, repeat household/future/priority form or skip recommendation
- **AND** the client receives the same composition scaled to its viewport

#### Scenario: Previously collected needs remain available privately
- **WHEN** the manager views a stage-three overview slide
- **THEN** known needs appear as non-editable chips only in the manager pane, with corrections available through the private needs dialog
- **AND** an empty request is explicitly described without inferred values or a large free-text input

#### Scenario: New manager receives usable reference information
- **WHEN** the manager opens the reference on any overview slide
- **THEN** it contains concrete project information and advice on applying it, including relevant fact limitations, rather than just a knowledge-base link
- **AND** it can be collapsed and edited using the existing editor without sending it to the client
