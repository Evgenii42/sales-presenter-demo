## ADDED Requirements

### Requirement: Reviewed brand release
A reviewed brand release SHALL retain source provenance, obtain its first model review from local Gemma, and pass content and browser checks before being reported as verified. Together AI SHALL remain disabled until the user resumes it. Shared editor data SHALL survive publication.

#### Scenario: Correct an imported content issue
- **WHEN** model or browser review finds a reproducible defect in the imported brand edition
- **THEN** the defect and correction are recorded with the original negative evidence
- **AND** the relevant checks pass before the corrected release is published
