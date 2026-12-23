# Design

Suggestions are a pure projection used by selectedChoices only when an authored definition opts in and no explicit Map entry exists. Empty Map entries are intentional overrides. Suggestions never enter that Map and are not source answers.

The vocabulary recognizes project topics plus family/parents/dog/quiet and finish kinds. Generic children=yes selects a broad child story, not separate age-specific school and daycare answers. Explicit interest in children does not assert that children live in the apartment. Household/purpose facts manually confirmed in the needs modal take precedence over conflicting earlier household answers.

Automatically filled fields and topics keep private provenance. Removing the last explicit source clears owned values, but a manual edit removes ownership. Ambiguous automatic scalar fields remain empty and owned while conflicting sources exist, so resolving the conflict can restore the unique value. New scalar suggestions do not overwrite existing manual values. Editor-only answer previews are excluded until a real deselect/reselect. Provenance survives session reload; legacy sessions without ownership retain their existing fields conservatively.

Reset clears intent, explicit overrides and ownership. The modal must not recreate empty overrides for all groups during that reset. Current scene/hero/title/video DOM and clock continue unchanged. No client-visible needs or new controls are added.
