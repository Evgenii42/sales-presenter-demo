## ADDED Requirements

### Requirement: Consistent automatic playback
Every visible main video frame SHALL use the existing two-second playback policy without altering original media or author documents.

#### Scenario: Fully loaded movie
- **WHEN** a visible movie finishes full-file loading and two seconds elapse
- **THEN** the manager movie and synchronized client movie play without a manual click or slide navigation

#### Scenario: Manual streaming override
- **WHEN** the manager presses Play before complete download and then pauses
- **THEN** streaming starts immediately and the deferred automatic timer cannot restart it

#### Scenario: Rental calculation context
- **WHEN** the rental title frame is shown
- **THEN** its detached three-year total is absent from the client footer and its full explanation remains in manager knowledge
