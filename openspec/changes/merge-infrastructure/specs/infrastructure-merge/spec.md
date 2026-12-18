## ADDED Requirements

### Requirement: Combined fifth-stage content
The final presentation SHALL combine Maria's completed infrastructure composition and two custom frames with Nikita's four needs-based introductions, preserving unrelated content and author refs.

#### Scenario: Review the combined story
- **WHEN** the manager opens stage five
- **THEN** the four priorities lead to their introductions, authored detail frames and one shared conclusion before stage six
- **AND** skipped working frames remain recoverable without displaying deletion markers
- **AND** client images, captions, icons and arrows match the manager's presentation canvas

### Requirement: Reuse confirmed infrastructure needs
An authored question with infer-known-needs enabled SHALL infer matching options from confirmed topics using answer text, while explicit selections take precedence.

#### Scenario: Needs confirmed in the preceding stage
- **WHEN** the manager enters infrastructure after confirming school, sport, shops or health
- **THEN** the matching priorities are selected without repeating discovery
- **AND** several selected priorities play sequentially before the common conclusion

#### Scenario: Manager clears a suggestion
- **WHEN** the manager explicitly clears all options
- **THEN** inferred topics do not silently restore that selection on navigation or reload

#### Scenario: No opted-in question
- **WHEN** an authored question has no infer-known-needs flag
- **THEN** its existing selection behavior remains unchanged

### Requirement: Consistent private infrastructure guidance
The knowledge-card reference SHALL use the rendered slide title, and an authored infrastructure entry SHALL avoid repeating its question in a native heading while retaining its map action.

#### Scenario: Manager edits the client heading
- **WHEN** the manager saves a new heading through the slide text editor
- **THEN** the private knowledge reference shows that same heading
- **AND** the configured question appears once with the infrastructure map still available
