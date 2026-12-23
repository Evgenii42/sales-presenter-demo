# Shared selected-video prefetch

## Why

Immediate-next image warming misses the next movie behind a static prologue. Archived common-frame versions also disable warming through an ambiguous record count, and manager/client currently download the same speculative asset separately.

## What Changes

- Resolve the actual common-frame key using the rendering source and scan at most 12 already-selected future frames for the first movie.
- Keep one manager-owned speculative request and transfer its completed Blob over the existing editor channel.
- Client adopts only matching desired assets within existing caps; native playback remains the cold fallback.
- Retain completed warm assets across static prologues and out-of-order scene/editor messages.

## Impact

Shared editor/pool plus a read-only manager common-frame predicate and cache versions. No authored content, videos, graph or author refs.
