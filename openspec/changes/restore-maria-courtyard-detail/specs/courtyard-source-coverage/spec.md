## ADDED Requirements

### Requirement: Authored courtyard detail SHALL survive film conversion
The four courtyard films SHALL use the published author media overrides and retain meaningful photo-registered labels and arrows. A coverage manifest SHALL record every included source and intentional exception.

#### Scenario: Author replaced a source photograph
- **WHEN** a source key contains a historical photo name but images.hero.src supplies a replacement
- **THEN** the exported composition uses the replacement and the authored annotation geometry

#### Scenario: Photo moves during the film
- **WHEN** native motion changes the photograph scale or position
- **THEN** registered annotation layers move in the same parent composition

### Requirement: Scoped delivery SHALL preserve existing author work
Only the four film records of evgeniiz SHALL change; other stages, graph edges, final and other author documents SHALL remain exact.

#### Scenario: Multiple courtyard stories selected
- **WHEN** a manager selects several existing courtyard interests
- **THEN** the new films play in the existing sequence before the shared next stage

#### Scenario: Illustrative pet scene
- **WHEN** the film uses an illustrative dog training or shop visual
- **THEN** it displays an illustration label and does not claim a photographed operator or guaranteed service
