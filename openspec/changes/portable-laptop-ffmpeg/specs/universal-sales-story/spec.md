## ADDED Requirements

### Requirement: Continue presentation editing on a laptop from immutable Git inputs

The project SHALL provide repository instructions, specifications and a new-chat prompt sufficient to continue the agreed presentation and edit existing movies through FFmpeg without requiring DaVinci Resolve.

#### Scenario: Recover current and archived context

- **WHEN** a new chat reads the laptop entry point
- **THEN** it SHALL identify the agreed Friday-based main, active Evgenii copy and separate archive
- **AND** it SHALL distinguish completed releases from historical experiments and pending work

#### Scenario: Render an existing movie from a portable timeline

- **WHEN** the developer runs a timeline referencing verified repository media
- **THEN** the tool SHALL produce a new WebM and frame-derived chapters using FFmpeg
- **AND** it SHALL preserve full-image framing and explicit audio policy
- **AND** it SHALL emit decoded-frame and source-hash evidence
- **AND** it SHALL NOT overwrite source media or publish content automatically

#### Scenario: Detect missing dependencies and unsafe input reuse

- **WHEN** a required binary, font, dependency or input is missing or a source hash differs
- **THEN** the workflow SHALL fail with a concrete diagnostic
- **AND** it SHALL NOT require an undisclosed absolute path from the previous PC

#### Scenario: Publish the handoff without changing the presentation

- **WHEN** the handoff package is pushed
- **THEN** main and author content refs SHALL remain unchanged
- **AND** the package SHALL explicitly distinguish existing Git inputs from external untransferred studio sources
