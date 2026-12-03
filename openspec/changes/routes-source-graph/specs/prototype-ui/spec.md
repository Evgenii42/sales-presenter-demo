## ADDED Requirements

### Requirement: Follow the detailed transport source
The prototype SHALL use the detailed stage-four brand diagram with six automobile topics and three public-transport topics. It SHALL retain known needs privately and offer only transport-related inputs in this stage.

#### Scenario: A previously known mode is reused
- **WHEN** the manager opens stage four with a confirmed transport mode
- **THEN** the matching route presentation and relevant topics are available without another general needs questionnaire
- **AND** Yandex routing, the Moscow metro map and optional tab sharing remain available

#### Scenario: A route mode changes
- **WHEN** the manager compares travel modes for a previously entered destination
- **THEN** the entered destination and origin remain available and the saved result is not misrepresented as a current result for the new mode

### Requirement: Author real stage-four transitions without rebuilding
The manager menu SHALL display the stage-four transition graph. In editor mode, the graph SHALL be editable and persisted through the existing full-snapshot JSON publication mechanism. Changes SHALL control actual navigation without rebuilding the site.

#### Scenario: A transition is changed and published
- **WHEN** the editor changes a valid connection and publishes the snapshot
- **THEN** the graph and available navigation follow the new connection immediately
- **AND** a new manager session loading that snapshot uses the same connections

#### Scenario: A graph is invalid
- **WHEN** an authored graph has unknown nodes, a cycle, or no reachable exit
- **THEN** it is rejected with a useful message and the last valid navigation remains usable

#### Scenario: Private navigation stays private
- **WHEN** the manager opens or edits the route graph
- **THEN** the client continues displaying the current slide or chosen shared map, without manager controls or answers
