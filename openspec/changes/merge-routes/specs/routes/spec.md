## ADDED Requirements

### Requirement: Combined route discovery and stories
The final fourth stage SHALL preserve the authored brand visuals while exposing sales needs choices and a shared personal-route check.

#### Scenario: Choose transport modes
- **WHEN** the manager selects automobile and public transport
- **THEN** both detailed stories play sequentially
- **AND** the personal-route summary appears once before infrastructure
- **AND** walking alone leads directly to the personal-route check
- **AND** choices are visible in the main needs dialog and survive reload

#### Scenario: Check the customer's route
- **WHEN** the manager records morning tasks and a destination
- **THEN** the existing planner can create a Yandex route with the selected travel mode
- **AND** the manager can start and stop sharing the map and return to the slide
- **AND** the client sees the scaled slide or shared map without private needs or guidance

#### Scenario: Preserve author work
- **WHEN** the combined fourth stage is published
- **THEN** the eleven frames retain their media, captions, placements and icon metadata
- **AND** other stages and author branches remain unchanged
