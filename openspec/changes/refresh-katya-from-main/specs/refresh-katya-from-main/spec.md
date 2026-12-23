## ADDED Requirements

### Requirement: Katya receives the current primary changes safely
The Katya workspace SHALL refresh from the frozen current main when its published document has no independent edits.

#### Scenario: Open updated Katya
- **WHEN** her existing link is reloaded
- **THEN** all seven new field values match current primary exactly
- **AND** current/base/accepted copies match the primary document

#### Scenario: Protect local feedback
- **WHEN** an unpublished draft exists against the older base
- **THEN** the unchanged recovery mechanism preserves a complete downloadable draft before applying the new base
- **AND** no automatic merge of local feedback is claimed

#### Scenario: Preserve the primary and other authors
- **WHEN** the refresh is published
- **THEN** root main content, runtime, media and other author branches/documents remain unchanged
- **AND** only Katya cache/baseline/accepted/receipt and stale primary canonical mirror are synchronized

#### Scenario: Guard concurrent work
- **WHEN** source main or target Katya moves during preparation
- **THEN** publication stops for reconciliation without force or overwriting newer edits
