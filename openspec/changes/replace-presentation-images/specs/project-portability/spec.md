## MODIFIED Requirements

### Requirement: Gemma first review
The first model review of future work SHALL always be performed by Gemma. If Gemma is unavailable, the first review SHALL remain pending and SHALL NOT be silently replaced by another model. Together AI requests SHALL remain disabled under the user instruction dated 2026-12-01 until the user explicitly resumes them. Existing external review evidence SHALL be preserved. Local Gemma and independent browser checks MAY continue.

#### Scenario: Gemma unavailable on new machine
- **WHEN** Gemma has not been connected or its endpoint is unavailable
- **THEN** the agent reports that first model review is pending
- **AND** independent implementation and browser checks may continue without claiming review acceptance

#### Scenario: Together AI is paused
- **WHEN** the user pauses Together AI to conserve resources
- **THEN** the agent makes no new Together AI requests, including fallback or final review
- **AND** saved review reports remain available while local Gemma and browser checks continue
