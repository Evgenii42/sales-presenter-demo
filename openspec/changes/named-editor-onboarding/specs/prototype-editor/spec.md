## ADDED Requirements

### Requirement: Start with named author onboarding
The modern workspace registry SHALL support a final-only state with author creation available and SHALL exclude the retired template editors from the active list without deleting their data.

#### Scenario: No authors are registered
- **WHEN** the registry contains only final
- **THEN** the team dashboard shows final and the creation form
- **AND** comparing no author snapshots succeeds without enabling an empty release

#### Scenario: Create the first named author
- **WHEN** a user supplies a unique ID, name and authorized owner token
- **THEN** the existing registration flow creates an isolated author copy from final

### Requirement: Space the creation action
The registration action SHALL be visually separated from the ID input and panel edge on desktop and mobile.

#### Scenario: Display the registration form
- **WHEN** the form is displayed at desktop or mobile width
- **THEN** the button has 20 px of space above and at least 26 px of panel padding below
