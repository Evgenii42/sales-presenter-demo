# Design

One pointer-type catalogue serves constructor and live UI: arrow, ring, dot, crosshair, hidden. A presentation-local override is separate from authored settings. Selecting a type cancels unfinished drawing and returns the cursor tool, retaining completed marks. Routine editor reconciles and scene changes retain the override; reload uses authored defaults. The constructor opens with the effective live type and can save it into the existing three fields. Explicit constructor Save clears the override even if saving the original default produces identical effective settings. Cancel leaves it intact.

No presentation JSON, baseline, accepted, media, other author refs or Firebase rules change. Existing packet validation accepts the additional exact enum, bounds unchanged. Crosshair is fixed CSS geometry; clients never receive the select. Cache release0.54-ink4 covers both HTML and the client-link URL. Main+Evgenii advance together from frozen1d885d8; all other refs stay fixed.

Gemma request timed out; no successful new model review is claimed. Existing owner permission to proceed without model review on failure applies. Browser and unit checks remain mandatory. First focused test observed the type packet before the subsequent pointer-position packet; corrected to wait for actual visible final client state rather than a partial intermediate update.

Arrow appearance: the original .pointer rule supplied border-radius50%, clipping the arrow tip into a rounded background. The arrow now explicitly resets border-radius to0; focused checks verify the actual computed radius and polygon clip, not just the type attribute.
