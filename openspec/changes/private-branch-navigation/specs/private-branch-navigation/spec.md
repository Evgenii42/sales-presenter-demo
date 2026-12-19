## ADDED Requirements

### Requirement: Manager SHALL see the selected slide itinerary
The manager SHALL see a persistent ordered list of available slides in the current block beside the visual, with the current slide highlighted and the actual next slide named.

#### Scenario: Several interests selected
- **WHEN** several stories are selected
- **THEN** the list follows the same sequence as Next, first one selected branch then the next, excluding unselected, hidden and skipped slides and decision nodes

#### Scenario: Jump within the list
- **WHEN** the manager clicks an available slide
- **THEN** the slide opens and existing interests and meeting needs remain unchanged

#### Scenario: No story selected
- **WHEN** the graph cannot resolve a next slide
- **THEN** the list does not invent a branch and provides the existing story-selection action

### Requirement: Branch navigation SHALL remain private
The navigation SHALL be outside the shared composition and absent from the client window and published content documents.

#### Scenario: Map sharing
- **WHEN** a live map is shown
- **THEN** the private slide list is hidden until normal presentation resumes

#### Scenario: Author changes the graph or title
- **WHEN** an author saves an in-browser content change
- **THEN** the manager list reflects the current graph and titles without changing the author's content or rebuilding the site
