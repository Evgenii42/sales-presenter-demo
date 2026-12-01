# Project portability

## Purpose

Позволить продолжить работу на другой машине без доступа к старому домашнему каталогу.

## Requirements

### Requirement: Repository handoff
The repository SHALL include canonical application sources, media, OpenSpec, historical working artifacts, research records, portable setup instructions and an agent kickoff prompt. It SHALL exclude credentials, model weights, installed dependencies, private connection files and temporary Figma asset URLs.

#### Scenario: New workstation
- **WHEN** a developer clones the repository and follows START_HERE
- **THEN** the prototype and browser tests can run using documented dependencies without old machine paths
- **AND** missing model/API access is explicit and does not block offline interface work

### Requirement: Reproducible evidence
Review scores, failed attempts, unresolved work and historical artifacts SHALL retain their original status. UI review scores SHALL NOT be used as evidence of Russian marketing quality or sales conversion improvement.

#### Scenario: Continue research
- **WHEN** a new agent opens the model research materials
- **THEN** it can distinguish implemented UI changes, archived experiments and work still awaiting independent or human validation

### Requirement: Gemma first review
The first model review of future work SHALL always be performed by Gemma. If Gemma is unavailable, the first review SHALL remain pending and SHALL NOT be silently replaced by another model. External Together AI review SHALL follow the internal review threshold.

#### Scenario: Gemma unavailable on new machine
- **WHEN** Gemma has not been connected or its endpoint is unavailable
- **THEN** the agent reports that first model review is pending
- **AND** independent implementation and browser checks may continue without claiming review acceptance
