# First Gemma review disposition

Actual response retained in gemma-response.json. It is not a visual or executable approval.

- Concat timestamps: accepted as a practical risk. All intermediates normalize to 25fps, square pixels, 1920×1080 and 48k stereo PCM where audio is preserved. The concat list now includes explicit frame-derived durations. Actual decoded output, encoded chapter boundaries, mixed-source audio and contain framing are tested separately.
- Binary detection: the concern that doctor can pass with one binary missing is not supported by code; doctor resolves and executes both binaries and checks the VP9/Opus encoders. Missing tools fail before rendering. No previous-PC paths are stored in the portable tool.
- Source rate/4K claims: the model confused delivery settings with input settings. Output is intentionally 25fps/1080p. Source frame rates are parsed as exact Fraction values; source images/videos are contained, not restricted to 1080p. The acceptance fixture exercises 30fps input to 25fps output.
- Frame rounding: the calculation uses Fraction, not floating-point math. Each source duration is explicitly quantized to an integer output-frame interval and the EDL records both source and output intervals. Frame/chapter assertions compare the actual encoded output. No claim of sub-frame exactness for source-rate conversion is made.
- Audio: each segment has a finite frame-derived duration, 48k PCM intermediate audio and explicit silence for inputs without audio. Test the actual nonzero tone, silence and audio-track presence. Existing audio removal is blocked unless explicitly confirmed.
- One-frame sampling: duplicate head/mid/tail QA samples for a one-frame clip are intentional boundary evidence; those are not duplicate creative frames inserted in the movie.
- Intermediates: intentionally retained for inspection/recovery under ignored outputs/local-video. Documentation states the storage cost and distinguishes these local temporary products from Git source assets. No destructive automatic cleanup was added.

Independent functional/media checks remain required. A test-fixture screenshot duration typo was found during the first actual run and retained in negative-initial-fixture.md before correction.
