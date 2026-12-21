## ADDED Requirements

### Requirement: Import supplied content into one author workspace
An approved author import SHALL transfer supplied copy and media into that author's frozen branch without changing final content, other authors or accepted baselines.

#### Scenario: Nikita provides a standalone prototype archive
- **WHEN** the archive contains main slides, aggregate branch stories, questions and images
- **THEN** the main slides and all branch introductions are available in Nikita's workspace with supplied manager/client content
- **AND** existing detailed branch slides are retained after the supplied introductions
- **AND** the archive scripts are never executed

#### Scenario: The author publishes concurrently
- **WHEN** the branch head differs from the frozen import base
- **THEN** the stale update is refused without force or overwriting that publication
