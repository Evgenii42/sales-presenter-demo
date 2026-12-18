## ADDED Requirements

### Requirement: Plain Russian display spelling
The prototype SHALL display Russian e instead of yo in text on manager, client and workspace pages, including document titles and dynamically rendered slide text.

#### Scenario: An author snapshot contains yo
- **WHEN** a published author snapshot renders text containing either case of yo
- **THEN** its displayed text uses the corresponding case of e
- **AND** its stored content, URLs and object identities remain intact

#### Scenario: Editor changes a text block
- **WHEN** a user leaves an edited contenteditable block containing yo
- **THEN** the displayed text uses e without interrupting the active edit
