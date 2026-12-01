## ADDED Requirements

### Requirement: Preserve source hierarchy and provenance
The content package SHALL use the user-designated Zhanna diagram as the structural basis and the PM content diagram as partial brand copy. It SHALL preserve page and cell identifiers, connections, source filenames and the distinction between customer copy, manager guidance, alternatives and unfinished material.

#### Scenario: Continue on another workstation
- **WHEN** a team member opens the imported content package
- **THEN** the original stages, supplied copy and mapped presentation scenes are available with their sources
- **AND** unfinished items are not represented as approved content

### Requirement: Publish optimized photographs
Every imported photograph published with the prototype SHALL use WebP, with its longest side at most 1920 pixels. Duplicate source bytes SHALL produce one media asset while all filenames and source folders remain in a portable manifest. Original source files SHALL remain unchanged.

#### Scenario: Photograph appears in multiple sections
- **WHEN** identical photo bytes are supplied under different names or folders
- **THEN** one WebP asset is generated and every source description and section references it

### Requirement: Bound unverified claims
Conflicting or time-sensitive statements from supplied documents SHALL retain source attribution and an unresolved status until checked. The customer edition SHALL NOT promise an investment return, guaranteed school admission, current availability or a universal journey duration from these materials.

#### Scenario: Sources disagree on a building finish
- **WHEN** the knowledge base and PDF describe different finishes for a building
- **THEN** the conflict is recorded for the manager and the customer copy requests confirmation for the selected apartment

### Requirement: Honest workstation verification
The handoff SHALL distinguish internal file checks from browser execution, team acceptance and model review. No model or provider SHALL be called on this workstation under the current user instruction.

#### Scenario: Models are absent
- **WHEN** content is prepared on this workstation
- **THEN** internal checks may run and Gemma first review remains pending for the other workstation
