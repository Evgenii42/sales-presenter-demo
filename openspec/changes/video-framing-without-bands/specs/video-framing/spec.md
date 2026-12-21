## ADDED Requirements

### Requirement: Preserve complete video without artificial side bands
The presentation SHALL size video frames to the intrinsic media ratio without cropping or dark side fill.

#### Scenario: Manager and client show a movie
- **WHEN** a16:9orlegacy1536x746video loads in either window
- **THEN** the complete picture retains its intrinsic ratio
- **AND** photo layout and authored content remain unchanged

#### Scenario: Captions and editor
- **WHEN** the movie is shown with captions below or editor tools
- **THEN** the template does not force a mismatching fixed height
- **AND** the movie remains uncropped
