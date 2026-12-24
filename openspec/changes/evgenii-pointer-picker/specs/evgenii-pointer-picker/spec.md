## ADDED Requirements

### Requirement: Cursor type is directly selectable during presentation
Evgenii local-demo managers SHALL select arrow, ring, dot, crosshair or hidden client pointer directly beside the live drawing controls.

#### Scenario: Change the visible client pointer
- **WHEN** the manager selects a pointer type
- **THEN** the client uses that type on the next synchronized state
- **AND** drawing mode stops without replacing video or modifying authored content

#### Scenario: Keep a live choice
- **WHEN** needs or the current slide change
- **THEN** the selected live pointer type remains

#### Scenario: Save the type for the version
- **WHEN** the manager opens pointer settings in the constructor
- **THEN** the current live type is selected initially
- **AND** explicit Save persists the choice through the existing editor and takes precedence over a live override

#### Scenario: Preserve scope and privacy
- **WHEN** a client, main or Katya opens
- **THEN** no manager pointer-type select is exposed there
- **AND** presentation data and other author branches remain unchanged
