# Stable needs and Nikita episodes

The regression test fails against original handoff manager.js on the first U05
answer because the original media DOM node is replaced. With the fix, 51 real
manager/client browser checks pass with no runtime exceptions.

All 31 nonempty branch combinations follow the expected 6/4/2/3/2 episode chains
and converge once on B07. All 18 native-size VP9 files decode completely and match
their declared SHA-256, frame counts and source audio availability. The source
MP4s have no audio. The renderer removes only ten transition frames at each join,
not the meaningful scenes or their readable holds. Total output: 2966 frames.

179 preexisting Nikita records remain exact against head 880e73c. The only layout
change restores the 17 episode screens from skipped-slides. The stage-six graph
is exact. The shared main content, accepted snapshots and other author documents
are outside this content update. The runtime patch is general to need groups.

Node 24.24, Python 3.12.16, Pillow 12.3, FFmpeg 7.1.6 with VP9/Opus available.
Dependencies installed from package-lock. Doctor passes; the two-second portable
example and 11 portable-video checks pass. OpenSpec strict validation: 107/107.
25 conservative need-interpretation and 8 sequence checks also pass.

Full npm test stops in the historical brand-data harness with
`ReferenceError: activeAuthoringDoc is not defined`. No full-suite success is
claimed. Gemma was disabled by the owner on this computer; Together stays off.
No model review or artistic approval is claimed.

Publication receipt and fresh remote heads are recorded separately after push.
