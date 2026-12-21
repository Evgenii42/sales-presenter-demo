## ADDED Requirements

### Requirement: Scope to stage five
The migration SHALL preserve all scenes outside stage five, all other stage graphs and all existing visual compositions, including the user's manual edits.

#### Scenario: Preserve completed stages
- **WHEN** stage-five manager copy is migrated
- **THEN** records and layouts for every other stage remain structurally identical
- **AND** existing photos, annotations, captions, positions, titles and upper facts remain unchanged

### Requirement: Follow the reviewed manager format
Every visible stage-five frame SHALL show matching Nikita manager speech and keep its explanatory prose in the blue manager block, with no duplicate prose above or below the client image.

#### Scenario: Match meaning rather than numeric ID
- **WHEN** the current arena frame and source activities frame share E01.5
- **THEN** the arena uses the source arena speech from E01.7
- **AND** the source nearby-activities story remains a separate frame

#### Scenario: Retain manual manager edits
- **WHEN** the user has already moved prose or changed manager speech
- **THEN** those reviewed manager values remain unchanged
- **AND** all answer variants retain the same completed prose migration

#### Scenario: Preserve multiline descriptions
- **WHEN** the blue manager copy contains a list or paragraph breaks
- **THEN** stage five displays the stored line breaks
- **AND** all other stages retain their previous rendering and styling

### Requirement: Keep substantially different alternatives
Substantially different source stories SHALL remain as independent ordinary slides that can later be deleted with the existing editor.

#### Scenario: Select several priorities
- **WHEN** the manager selects multiple infrastructure stories
- **THEN** their new alternatives appear in their corresponding ordered chains before one shared conclusion
- **AND** no working deletion marker is shown to the client
