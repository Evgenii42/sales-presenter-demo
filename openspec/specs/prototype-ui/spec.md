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

### Requirement: Follow the detailed transport source
The prototype SHALL use the detailed stage-four brand diagram with six automobile topics and three public-transport topics. It SHALL retain known needs privately and offer only transport-related inputs in this stage.

#### Scenario: A previously known mode is reused
- **WHEN** the manager opens stage four with a confirmed transport mode
- **THEN** the matching route presentation and relevant topics are available without another general needs questionnaire
- **AND** Yandex routing, the Moscow metro map and optional tab sharing remain available

#### Scenario: A route mode changes
- **WHEN** the manager compares travel modes for a previously entered destination
- **THEN** the entered destination and origin remain available and the saved result is not misrepresented as a current result for the new mode


### Requirement: Author real stage-four transitions without rebuilding
The manager menu SHALL display the stage-four transition graph. In editor mode, the graph SHALL be editable and persisted through the existing full-snapshot JSON publication mechanism. Changes SHALL control actual navigation without rebuilding the site.

#### Scenario: A transition is changed and published
- **WHEN** the editor changes a valid connection and publishes the snapshot
- **THEN** the graph and available navigation follow the new connection immediately
- **AND** a new manager session loading that snapshot uses the same connections

#### Scenario: A graph is invalid
- **WHEN** an authored graph has unknown nodes, a cycle, or no reachable exit
- **THEN** it is rejected with a useful message and the last valid navigation remains usable

#### Scenario: Private navigation stays private
- **WHEN** the manager opens or edits the route graph
- **THEN** the client continues displaying the current slide or chosen shared map, without manager controls or answers

### Requirement: Keep progression controls focused on the current story
The manager footer SHALL omit the direct criteria-selection shortcut while retaining the current story progression, back navigation and final selection step.

#### Scenario: Start a chosen travel story
- **WHEN** the manager confirms a travel mode
- **THEN** the selected story starts through the main progression button without an adjacent direct criteria-selection shortcut
- **AND** final apartment selection remains available at its regular story stage

### Requirement: Present infrastructure from the supplied stage-five documents
The prototype SHALL present the four named infrastructure directions from the primary Zhanna structure, expanded by the brand stage-five content. Each direction SHALL form a sequential story and merge before the environment stage, with meaningful visual captions, per-screen manager facts and a relevant infrastructure map action.

#### Scenario: A known need selects the relevant story
- **WHEN** an existing confirmed need identifies children, an active lifestyle, remote work or parents
- **THEN** the corresponding infrastructure direction is initially selected without repeating the general questionnaire
- **AND** the manager can confirm or change that direction privately

#### Scenario: Complete each infrastructure story
- **WHEN** the manager starts any of the four directions
- **THEN** its source-based screens follow their authored order and meet at the infrastructure conclusion
- **AND** the next step opens environment and landscaping

#### Scenario: Use visual and factual evidence
- **WHEN** an infrastructure screen is shown
- **THEN** the client sees a scaled visual narrative with value captions and the manager sees a relevant factual note
- **AND** illustrative counts, unknown opening dates and admission guarantees are not presented as verified facts

#### Scenario: Edit and show the infrastructure map
- **WHEN** an editor changes valid stage-five links or configures the entry screen type
- **THEN** actual navigation follows the configured graph and the full-snapshot publication remains available
- **AND** the manager can open the relevant live map and use existing sharing and stop controls without exposing private needs

### Requirement: Present source based stages six through ten
The prototype SHALL present stages six through ten using the methodologist schema, the detailed brand stage six page and available source material, preserving their exact stage names.

#### Scenario: Follow a relevant story
- **WHEN** the manager selects an environment, architecture, value or finish direction
- **THEN** the client sees a sequential visual story that converges before the next stage
- **AND** the manager can return to its choice screen without reentering known needs

#### Scenario: Choose an apartment and finish
- **WHEN** the manager reaches selection and finish
- **THEN** real saved plans, existing life scenarios and the current catalog controls remain available
- **AND** completing finish returns to candidates without an automatic repeated finish loop

#### Scenario: Edit a source story
- **WHEN** editing mode is enabled on a source choice screen
- **THEN** its source answers, independent visuals and destinations are editable and persist through the shared JSON mechanism

#### Scenario: Distinguish confirmed content from assumptions
- **WHEN** sources omit a current specification, available finish, tariff, tour or return forecast
- **THEN** the prototype does not promise it as a current fact
- **AND** manager guidance identifies the specific check needed for the selected building or apartment
