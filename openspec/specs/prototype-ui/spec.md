# Presentation interface

## Purpose

Сохранить текущий каркас презентации и разделение клиентского и менеджерского экранов при дальнейших правках.

## Requirements

### Requirement: Figma presentation shell
The prototype SHALL use top navigation for six phases, manager tools on the left and a live client preview on the right. The desktop divider SHALL support pointer and keyboard resizing with a minimum of 460px per pane when the viewport permits.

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
