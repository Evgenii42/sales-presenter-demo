## ADDED Requirements

### Requirement: Fill missing needs from explicit answers
The manager request SHALL receive recognized preferences from explicit story answers without replacing populated values or treating numeric answer slots as semantic meaning.

#### Scenario: Choose schools and sport
- **WHEN** the manager selects the authored school-and-kindergarten and sport answers
- **THEN** the matching needs chips are checked
- **AND** unknown household or purchase facts remain unknown

#### Scenario: Preserve an existing field
- **WHEN** a recognized answer suggests a value for an already populated field
- **THEN** the existing request value is preserved

#### Scenario: Preserve a manual clearing
- **WHEN** a manager clears a field or unchecks a need and saves
- **THEN** old answers do not refill it after opening the dialog or reloading

### Requirement: Keep the detailed ledger optional
The detailed answer ledger SHALL be closed by default below the main needs controls and remain available for arbitrary story choices.

#### Scenario: Open request details
- **WHEN** the manager opens the Needs dialog
- **THEN** the main needs controls appear before the closed story settings
- **AND** expanding the settings allows direct editing of story choices
