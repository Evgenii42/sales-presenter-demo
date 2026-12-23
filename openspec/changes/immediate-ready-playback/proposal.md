# Immediate ready playback

## Why

The owner removed the two-second delay. The current manager also downloads the entire file a second time solely to confirm autoplay readiness, wasting bandwidth before playback.

## What Changes

- Start eligible presentation videos when the native player can play, without an artificial timer or a confirmation fetch.
- Preserve manual controls, editor suppression, one-show policy, ended hold and client synchronization.
- Record the rest of the requested improvements in a durable main-only content backlog.

## Impact

Shared media-controls runtime and its root build mirror. No authored content, media, author refs or navigation changes.
