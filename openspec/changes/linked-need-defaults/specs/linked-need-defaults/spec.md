## ADDED Requirements

### Requirement: Matching future story suggestions
An opted-in authored fork SHALL suggest matching stories from known explicit meeting intent unless that fork has an explicit local selection, including an explicit empty selection.

#### Scenario: Children were already selected
- **WHEN** the household has children and the manager opens an opted-in broad child-story fork
- **THEN** its child story is preselected without asserting the children's ages

### Requirement: Manual values own their state
Removing a source answer SHALL clear only automatically derived values; manually edited values and explicit fork overrides SHALL survive.

#### Scenario: A manager overrides a suggestion
- **WHEN** the manager clears the suggested child story and later changes an upstream need
- **THEN** the explicit empty selection remains unchanged, including after reload

### Requirement: Suggestions do not become answers
Derived suggestions and editor-only previews SHALL NOT feed back as explicit meeting answers.

#### Scenario: Source is removed
- **WHEN** the only explicit source for a suggested story is removed
- **THEN** its suggestion disappears without being retained by its own prior inferred state

### Requirement: Current scene remains stable
Changing a need SHALL update future navigation and manager controls while preserving current scene, client title, media DOM and playback clock.

#### Scenario: Needs change during playback
- **WHEN** the manager edits household needs during the current video
- **THEN** both windows retain their current video nodes and playback continues
