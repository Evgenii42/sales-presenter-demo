# Keep need selection on the current slide

## Why
Choosing a need on a graph currently navigates immediately, and some summary controls jump back to the block entry. The user requires selecting needs without leaving the original slide in every working copy.

## What Changes
- Graph alternatives toggle a private meeting choice and refresh its planned route without navigating.
- Opening a separate choice node focuses its options without automatically entering a selected branch.
- Summary need buttons update selection without returning to the block entry.
- Preserve explicit Next, Back, ordinary screen navigation, multi-branch sequence, editor preview and all author content.
- Sync compatible runtime only to the five registered active Git refs.

## Impact
manager.js, route-graph.js and their script cache keys. Author JSON, baseline, accepted snapshots, media, graphs and other content stay exact. No backend change.
