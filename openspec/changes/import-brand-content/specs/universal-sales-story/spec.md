## MODIFIED Requirements

### Requirement: Compare narrative editions on the same presentation state
The presenter SHALL compare baseline, Kimi, revised, Gemini, DeepSeek and brand copy on the same presentation state. Brand SHALL be the default and include customer copy, captions and private manager guidance. Edition changes SHALL preserve project, scene, visual variant, branch, layout and catalog filters. Earlier editions and existing functional scene and gate identifiers SHALL remain available.

#### Scenario: Compare after confirming a need
- **WHEN** the presenter has confirmed a need and switches editions or opens the comparison
- **THEN** the active scene and its visual remain tied to the same need
- **AND** all six editions are available and Gemini and DeepSeek highlight changes against the working revision
- **AND** private answers and first-lot verification stay in the presenter view

#### Scenario: Carry a confirmed need into the catalog
- **WHEN** the presenter reaches the catalog handoff in the revised, Gemini, DeepSeek or brand edition
- **THEN** the presenter sees an action to verify the confirmed need on the first suitable apartment
- **AND** only agreed room count and maximum price become catalog filters
- **AND** the presenter checks a route against the building of the apartment being considered

#### Scenario: Open the working brand edition
- **WHEN** the presenter selects the brand edition
- **THEN** the complete working copy and supplied photographs are displayed on the current presentation state
- **AND** private guidance remains in the manager interface and existing shared editor overrides remain available

#### Scenario: Follow the expanded main narrative
- **WHEN** the presenter follows the main brand route
- **THEN** dedicated environment, architecture and masterplan frames appear before the catalog
