## ADDED Requirements

### Requirement: Audit concurrent editing against the deployed implementation
The review SHALL distinguish deployed behavior, simulated API behavior, isolated real API checks and unimplemented architectural plans, and SHALL preserve reproducible evidence for failures.

#### Scenario: Exercise overlapping writes
- **WHEN** editors save and publish concurrently from isolated browser contexts or shared-profile tabs
- **THEN** the audit records preserved changes, conflicts, draft recovery and any lost updates
- **AND** test writes do not modify active production presentation documents

#### Scenario: Report a model finding
- **WHEN** local Gemma raises a potential defect
- **THEN** the report distinguishes reproduced failures, code-only risks and unsupported findings
