## ADDED Requirements

### Requirement: Preserve literal Zhanna stage labels
The presenter SHALL expose all ten numbered stages with titles copied literally from the detailed primary Zhanna diagram, preserving source cell references. Finish SHALL remain stage 10 with a direct transition from selection and a return to candidates. The compiler SHALL reject renamed stage titles.

#### Scenario: Check source labels
- **WHEN** content is compiled
- **THEN** each of the ten stage titles matches its referenced source cell
- **AND** the stage is not relabeled as an additional stage

### Requirement: Compact manager reference layout
The manager SHALL see three primary cards: a conversation cue and action, optional collapsible knowledge with source links, and current needs. Scene links SHALL be available in a header disclosure. Notes and alternate projects SHALL be available on disclosure without multiplying primary cards. Controls SHALL remain usable by keyboard. Private fields SHALL not be sent to the client.

#### Scenario: Change a need while presenting
- **WHEN** the manager changes a current need
- **THEN** the underlying request and relevant visual update without restarting the presentation
- **AND** the client receives the visual state without the answer controls or notes

#### Scenario: Open complete needs
- **WHEN** the manager opens the complete request from a later stage
- **THEN** the existing intake opens and returns to the previous scene after saving

#### Scenario: No knowledge exists
- **WHEN** a scene has no knowledge text or source
- **THEN** the knowledge card is hidden without an empty placeholder

#### Scenario: Collapse knowledge
- **WHEN** the manager collapses available knowledge and changes scene
- **THEN** the available knowledge stays collapsed and can be reopened by keyboard


### Requirement: Common authored first-stage content
The brand opening SHALL show the common authored text and four cards from the brand stage-1 document before intake, with the company card first and the three presentation steps following. Purpose selection SHALL not replace this common introduction. Stage 2 SHALL retain the company and project-selection narrative. Historical editions SHALL remain available for comparison.

#### Scenario: Start for any purpose
- **WHEN** a meeting starts in the brand edition
- **THEN** the common opening uses the source text and four cards before needs intake
- **AND** an extra hero does not duplicate those cards

## MODIFIED Requirements

### Requirement: Follow the primary Zhanna story
The presentation SHALL follow the primary Zhanna diagram, using brand materials as draft content within that structure. It SHALL expose numbered navigation for its ten stages with literal source titles. Intake SHALL precede project selection, the general purchase-value frame SHALL remain available to every client, and the masterplan SHALL precede layout selection. Detailed branches SHALL return to the appropriate main stage. Photo source sections SHALL remain traceable.

#### Scenario: Begin a meeting
- **WHEN** a manager starts the presentation
- **THEN** the flow presents an introduction, confirms or completes needs, introduces the company and opens project selection
- **AND** a layout teaser does not interrupt intake before project selection

#### Scenario: Open a detail and return
- **WHEN** the manager opens a school, leisure or architecture detail
- **THEN** the active navigation identifies its corresponding stage
- **AND** completing it returns to that stage's main continuation

#### Scenario: Inspect finish after selecting a candidate
- **WHEN** the manager opens finish stage 10
- **THEN** the manager can review finish details and return to candidate selection without restarting the story
