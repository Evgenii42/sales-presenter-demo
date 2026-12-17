# First three final stages aligned with the meeting

Latest user authorization explicitly applies meeting decisions to main stages 1–3. This supersedes earlier choices to use Nikita's entire opening/map slide and to expand the overview to five frames. Author refs are not updated by this operation.

Frozen inputs: final c1c0bd90d99d35002221a612a6e66d9d2f0fe441, Maria e13d62ac9d650c24b86f379e0f90235c6a3aba46, Nikita c39313ba0158ef9e648b6260ef780bbe488f4093. Registered author paths and complete snapshots are in change.json and source-snapshots.json.

## Result

- P01 uses Maria's exact client cards/photos/copy and Nikita's current speech and knowledge.
- P02 restores Maria's company infographic, title and copy, removing Nikita's panorama and extra pills. Nikita's speech and knowledge remain. The live project-map controls remain available.
- Stage three contains one U01 overview, with Maria's full photograph, four pills, four arrows and four metadata facts. Nikita's family question and speech are retained. The next screen is U05, not another overview or storage frame.
- U02/U03/U04 and the extra storage/condition custom frame are skipped; their stored records are preserved for recovery. Other stage-three graph links are replaced by U01 -> U05.
- Source supplementary text is retained in manager-cue-action. A per-record flag presents it as a native closed disclosure. A manager can expand it; entering the editor opens it for normal editing. Leaving the editor closes it. Client pages have no manager disclosure or source controls.
- No client prose was rewritten or removed in this pass: the whole right-hand composition matches Maria, including source fallback text. Later content/copy shortening is a separate editorial choice.
- U01 aliases 0–3 use identical compositions so family choices cannot restore an older image or captions. Other records and stage graphs are preserved.

## Checks and limitations

38 focused browser assertions passed, covering exact source compositions in both views, source speech/knowledge, original infographic size and contain fit, actual project-hub selection, direct overview-to-routes navigation, fresh family answer persistence/reload, all three answer visuals, menu removal of extra frames, editable retained copy, undo and closing editor, and unchanged later data. Three candidate screenshots were inspected. Strict OpenSpec validation passed 60 items.

The first candidate run failed a needs assertion after deliberately selecting contradictory family choices in sequence. Existing autofill fills empty request fields and preserves known values; the test incorrectly expected a previously filled field to be overwritten. Its initial checks are retained. The corrected test first verifies an actual fresh meeting choice and its persistence, then independently verifies all answer-specific visual aliases. No broad change to private-meeting autofill was made.

Gemma was the first model reviewer and returned no blockers. Its suggestion to copy answers into the shared U05 record was rejected: meeting answers belong to private meeting state, and copying them into shared content would be incorrect. The focused real-browser persistence test confirms the existing mechanism.

The full existing package test chain is running on its empty-document fixture, separately from candidate-content acceptance. Its actual per-script results are saved under regression/. No Together AI requests were made. Source project facts are preserved from the requested author versions; travel times, dates and capacities were not externally revalidated in this composition task.

Publication and live acceptance are recorded after deployment.
