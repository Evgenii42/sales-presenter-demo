# Design

Retain the existing manager-owned playback implementation: full-file download confirmation, two seconds, synchronized client playback, manual Play while streaming, pause/seek cancellation, leave cancellation, meeting-once guard, and no automatic slide navigation. Repair authored flags and future import logic rather than changing the playback runtime. Verify every visible video scene with real browser events and explicit local data fixtures, then verify the public release without fixtures.
