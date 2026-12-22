# Selected next media

## Why
At an explicit transition, both windows start loading the next movie. Manager autoplay additionally fetches the complete file and discards its buffer. Avoidable waiting can be moved into the time spent presenting the current frame.

## What Changes
- Warm one uniquely resolved published hero from the actual Next projection, after current media is ready.
- Lease a completed bounded Blob to the next DOM element. Preserve ordinary loading on misses and errors.
- Disable speculation during editing and on constrained connections. Scope entries by workspace, media source ref, publication revision and path.

## Impact
Runtime only; no authored data, graphs, accepted snapshots or media changes. No change to loaded-plus-2-second autoplay or playback controls. Deployment remains separate from this reviewable branch.
