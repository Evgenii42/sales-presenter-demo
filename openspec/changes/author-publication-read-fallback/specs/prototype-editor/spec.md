## ADDED Requirements

### Requirement: Preserve author overlays during remote read failures
The presentation SHALL apply a valid published snapshot belonging to the requested workspace when anonymous GitHub API reads fail. It SHALL NOT silently replace that snapshot with the unedited base slide.

#### Scenario: Anonymous API limit with a deployed author snapshot
- **WHEN** GitHub API returns 403 and the public raw read also fails
- **THEN** the requested workspace's deployed texts, metadata, arrows and caption positions appear in both views
- **AND** publication still checks the current authenticated branch content before any write

#### Scenario: Public raw branch remains available
- **WHEN** Contents API fails but the same workspace's raw document is valid
- **THEN** that document is applied without sending an API credential to raw

#### Scenario: No valid author snapshot exists
- **WHEN** neither a deployed nor a remote workspace snapshot is available
- **THEN** entering the editor fails without publishing an empty replacement
