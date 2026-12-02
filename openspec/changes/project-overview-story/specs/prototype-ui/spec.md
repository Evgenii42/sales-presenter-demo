## ADDED Requirements

### Requirement: Present stage three as a linear project overview
The prototype SHALL present the current brand edition of Eco Bunino stage three as four sequential photo slides grounded in the supplied Zhanna and brand diagrams. It SHALL NOT offer scene-specific answer branches or change overview artwork based on previously collected needs.

#### Scenario: A known need does not replace the overview
- **WHEN** a manager confirms school, car travel, rental or another need before selecting Eco Bunino
- **THEN** U01 through U04 retain their overview title, artwork and captions, with no answer selector, repeat household/future/priority form or skip recommendation
- **AND** the client receives the same composition scaled to its viewport

#### Scenario: Previously collected needs remain available privately
- **WHEN** the manager views a stage-three overview slide
- **THEN** known needs appear as non-editable chips only in the manager pane, with corrections available through the private needs dialog
- **AND** an empty request is explicitly described without inferred values or a large free-text input

#### Scenario: New manager receives usable reference information
- **WHEN** the manager opens the reference on any overview slide
- **THEN** it contains concrete project information and advice on applying it, including relevant fact limitations, rather than just a knowledge-base link
- **AND** it can be collapsed and edited using the existing editor without sending it to the client
