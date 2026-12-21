## ADDED Requirements

### Requirement: Expose the meeting itinerary consistently
The manager SHALL see selected story nodes and paths on the graph and the actual next slide near navigation, using the same ordered itinerary as Next.

#### Scenario: The first of two selected stories ends
- **WHEN** the first selected branch reaches its last slide
- **THEN** the next-slide cue names the second selected branch
- **AND** Next starts that branch before showing the common merge

### Requirement: Edit every choice through private needs
Source answers, authored answers and explicit graph targets SHALL be represented in the private Needs modal and retained throughout the meeting.

#### Scenario: Change a budget without changing stories
- **WHEN** the manager saves an unrelated need in the modal
- **THEN** all previously selected stories remain selected

#### Scenario: Cancel a changed story selection
- **WHEN** the manager changes story checkboxes then cancels
- **THEN** the saved meeting itinerary is unchanged

### Requirement: Clear one fork separately
The manager SHALL be able to clear the current fork without clearing other request values.

#### Scenario: Clear infrastructure stories
- **WHEN** the manager clears the infrastructure fork
- **THEN** its selected stories and highlights are removed and stay cleared after reload
- **AND** the budget and other request values are preserved
