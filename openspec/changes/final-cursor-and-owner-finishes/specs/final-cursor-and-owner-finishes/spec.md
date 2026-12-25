## ADDED Requirements

### Requirement: Final presentation cursor controls
The local final manager SHALL expose the existing cursor types, size and temporary drawing controls with a10px authored default and synchronize them to its client.

#### Scenario: Manager adjusts a live pointer
- **WHEN** a final manager changes cursor type/size or draws temporary marks
- **THEN** the client SHALL receive the same pointer/marks
- **AND** current video nodes and playback state SHALL be preserved
- **AND** temporary changes SHALL NOT write presentation content

### Requirement: Supplied finishing media
The final presentation SHALL use the owner's three replacement films in its existing finish branches, with browser-compatible playback and preserved dimensions/durations.

#### Scenario: Replacement source requires compatibility conversion
- **WHEN** a supplied source fails native browser decoding
- **THEN** its original SHALL remain preserved
- **AND** a verified compatible delivery copy SHALL replace only its active finish record
- **AND** stale chapter timings SHALL NOT carry into the new montage

#### Scenario: Compatible movie is the selected successor
- **WHEN** a static MP4 reference is selected for bounded prefetch
- **THEN** existing size, count, scope and saver limits SHALL still apply
- **AND** a missing MIME header SHALL resolve to video/mp4
