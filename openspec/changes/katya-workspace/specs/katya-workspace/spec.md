## ADDED Requirements

### Requirement: Katya receives an isolated exact primary copy
The workspace registry SHALL include Катя with ID katya and a dedicated codex/edit/katya ref initialized from the frozen primary document.

#### Scenario: Open Katya
- **WHEN** her workspace link is opened
- **THEN** the document, graph and media references equal the source primary presentation
- **AND** her own baseline and accepted snapshot start with zero pending changes

#### Scenario: Edit and comment during a test
- **WHEN** Katya opens the existing editor and saves quoted text in a manager field
- **THEN** it remains in her ordinary workspace draft and survives reload
- **AND** main and the client stage remain unchanged
- **AND** no new comment UI or build is introduced

#### Scenario: Share her edits
- **WHEN** she wants to deliver changes
- **THEN** the existing authenticated Publish or JSON export workflow is available
- **AND** only her workspace ref/path is the author publication target

#### Scenario: Preserve other workspaces
- **WHEN** Katya is registered
- **THEN** existing documents, media, runtime and other author branches remain unchanged
- **AND** main and Nikita remain synchronized
