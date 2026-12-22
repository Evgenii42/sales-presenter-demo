## ADDED Requirements

### Requirement: Approved architecture pair in Nikita
Nikita SHALL show the unchanged supplied architecture overview on B07 and approved acousticsr03 on S71.1 while preserving other authored content.

#### Scenario: Manager opens either approved scene
- **WHEN** B07 or S71.1 is selected in Nikita
- **THEN** both windows show the approved matching WebM with contain and no loop, manager chapters can seek the client video, client controls remain hidden, and the existing delayed autoplay policy is retained

#### Scenario: Other stories and authors remain intact
- **WHEN** the approved pair is published
- **THEN** graph, titles, cues, geometry, other records, main story and other author refs remain unchanged, and the unapproved third film is not included
