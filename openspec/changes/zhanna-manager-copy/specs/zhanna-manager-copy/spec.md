## ADDED Requirements

### Requirement: Import only Zhanna manager copy edits
The primary presentation SHALL import the49new published manager text edits from the frozen Zhanna snapshot while preserving the newer Nikita presentation.

#### Scenario: Show updated manager text
- **WHEN** an affected active frame is opened
- **THEN** the manager cue, additional text and reference fields equal the source author's published values
- **AND** intentional empty actions remain empty
- **AND** manager text stays outside the client stage

#### Scenario: Retain client content
- **WHEN** the scripts are imported
- **THEN** videos, client text, captions, objects, positions, graphs and hidden screens remain unchanged
- **AND** newer acoustic, clinic and finish information is not replaced by inherited stale source text

#### Scenario: Continue team editing
- **WHEN** subsequent changes are compared
- **THEN** the49imported manager edits are accepted and Zhanna's other9non-script changes remain pending
- **AND** main and Nikita share one release commit and exact document

#### Scenario: Guard the source
- **WHEN** either target or source ref changes during preparation
- **THEN** the release stops for reconciliation instead of overwriting concurrent edits
