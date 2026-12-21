## ADDED Requirements

### Requirement: Approved stage-six author replacement
The transfer SHALL replace only stage six in Nikita's author document with Maria's frozen published stage-six content and behavior.

#### Scenario: Maria has edited visuals and hidden slides
- **WHEN** the approved transfer is applied
- **THEN** Nikita displays Maria's images, captions, annotations, metadata and answer-specific frames
- **AND** her stage-six graph and hidden/skipped status govern the presentation
- **AND** target-only stage-six introductions no longer appear

#### Scenario: Another author publishes during preparation
- **WHEN** either frozen author head has changed before application
- **THEN** the transfer refuses its stale plan
- **AND** it does not force-update or reset any branch

#### Scenario: Transfer is available on Pages
- **WHEN** a user opens Nikita's workspace URL
- **THEN** the transferred stage is available from his author ref and deployed fallback snapshot
- **AND** all other stages, author base and final presentation remain unchanged
