## ADDED Requirements

### Requirement: One working presentation and private needs
The UI SHALL expose one working edition without a model picker or rehearsal block. Opening cards SHALL contain no outgoing links. Manager preview and client SHALL display the same fixed composition with only a scale change. Complete needs SHALL open in a manager-only modal without navigating the client, and SHALL apply only on Save.

#### Scenario: Inspect the client composition
- **WHEN** the client viewport differs from the manager preview
- **THEN** the same composition is scaled and its cards do not reflow into a different arrangement

#### Scenario: Edit complete needs
- **WHEN** the manager opens, edits or cancels the needs modal
- **THEN** the client remains on the current slide and sees no private form
- **AND** Save updates the confirmed request without an extra client slide
