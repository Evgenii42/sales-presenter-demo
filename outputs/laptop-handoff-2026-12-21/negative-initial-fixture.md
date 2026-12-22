# Retained initial test failure

The first mixed-source acceptance render completed with 18 fully decoded frames and the expected chapter/audio checks, but the test's subsequent screenshot command passed `-ss .48`. This FFmpeg build rejects that lexical duration. The test stopped with `Invalid duration for option ss: .48`; no passing acceptance report was produced for that run.

The fixture now uses `-ss 0.48`. The renderer already formats times with Python str(float), producing the full `0.48` form. A new versioned fixture/output is used for the rerun; the failed run is retained under the ignored local-video directory.
