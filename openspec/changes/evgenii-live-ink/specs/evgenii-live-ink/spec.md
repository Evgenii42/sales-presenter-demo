## ADDED Requirements

### Requirement: Evgenii can annotate a live local presentation
The exact Evgenii local-demo workspace SHALL offer temporary pen, circle and rectangle marks, chosen color/width, clear, undo and redo, synchronized to the client without changing video DOM or authored content.

#### Scenario: Draw and recover history
- **WHEN** a manager draws or clears marks
- **THEN** the client displays the same geometry
- **AND** undo and redo restore the bounded presentation history including a clear operation

#### Scenario: Preserve the active presentation
- **WHEN** needs are selected or a late client connects
- **THEN** current drawings and video DOM remain
- **AND** a real scene/media change clears temporary marks

### Requirement: Pointer preferences belong to the author version
The constructor SHALL save pointer type, color and size through its existing draft/export/publication flow, while leaving live marks temporary.

#### Scenario: Configure the client pointer
- **WHEN** the manager saves ring, dot, arrow or hidden preferences in edit mode
- **THEN** the client pointer uses those preferences and they survive draft reload
- **AND** live drawing shortcuts do not capture constructor or text-input edits

### Requirement: The experiment stays isolated and bounded
The runtime SHALL validate marks and apply explicit shape/point/history limits, exposing tools only in the authorized Evgenii local-demo workspace.

#### Scenario: Open another workspace or unsupported transport
- **WHEN** main, Katya, another author or Firebase-account mode opens
- **THEN** the new tools and state extension are inactive

#### Scenario: Refresh Evgenii safely
- **WHEN** the verified refresh is published
- **THEN** source/current/base/accepted copies match frozen main and old author ancestry remains
- **AND** other authors, main authored content and media remain unchanged
