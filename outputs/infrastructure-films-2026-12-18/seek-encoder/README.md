# Cold-seek defect and bounded encoding fix

Published revision291ee7fb, main2dfb7b6, 18December2026. No presentation document, author ref, source movie or Resolve timeline changed by this investigation. Probe files are derivative evidence; none is bound or published as the final release.

## Reproduction

The live eight-film checker repeated its failure after70successful checks at E04.2. The manager video accepted `currentTime=19`, entered seeking, then raised `HTMLMediaError.code=3`, `PipelineStatus::PIPELINE_ERROR_DECODE`. The editor's media fallback changed source from Pages to rawGitHub and restarted at0. The client never received a completed `seeked` state. The apparent synchronization timeout was a consequence of this decoder failure.

The proposed control-refresh race was rejected by the captured evidence: correct current source, rangevalue0/max20, enabled controls, readyState4 and seekingfalse before the action; time19 immediately after it. Increasing waits would hide the real defect.

- `../stories-live-initial-failure-checks.json`: original failed result.
- `../stories-live-decode-failure-media.json`: permanent archive of the repeated decoder failure, both windows, buffered/seekable ranges, events and network responses. The generic failure filename may be replaced by later test failures.
- `../live-seek-isolation.json`: bare video without presenter reproduces code3 via Pages, rawGitHub and local1342.
- `../six-baseline-coldseek.json`: five other released films pass a fresh metadata-only near-end seek; E04.2 alone fails.

Root file, static copy and actual1342response have the same6121076bytes and SHA256 `2e1448ca4428b6c531f023ac9a2a5225a5aa93f85dae53fc68727c3c4cc941d9`. Full FFmpeg sequential decode succeeds. This does not establish reliable browser random access.

## Bounded probes

FFmpeg9.0.2-essentials_build-www.gyan.dev, libvpx-vp9. Encoder options and version output are retained locally here. Original parsed keyframes were0,5.12,10.24,15.36seconds. The isolated failing interval starts near the last group: fresh seeks15.96,16,16.04,19,19.96fail.

A stream-copy remux is not an accepted fix. One near-end probe passed, but the complete fresh chapter probe again failed in the last interval. Its compressed video content remained the same.

The new derivative from the exact native MP4 uses:

```text
-an -c:v libvpx-vp9 -crf 22 -b:v 0 -pix_fmt yuv420p
-r 25 -fps_mode cfr -g 25 -keyint_min 25
-deadline good -cpu-used 4 -threads 4
```

This combination passed12fresh browser seeks with real HTTP Range bytes:0; each internal chapter boundary±one frame and at the boundary; duration-1 followed by playback to `ended`; and the paused last frame. `short-gop-decode-receipt.json` also records complete500-frame decode,20seconds,1536×746,25fps and SHA256.

The experiment changes both GOP interval and encoder speed setting. It does not isolate a unique libvpx/Chromium root cause or prove that GOP alone is sufficient. No six-film mass replacement is justified by five passing originals. The parent plans to use the newer leaf-native E04.2 if its own cold-seek acceptance passes; this derivative is a fallback.

## Future delivery checks

`tools/convert-infrastructure-stories.py` now uses the tested flags while preserving its existing-target assertions. It never silently overwrites released WebM files.

Run the portable probe on each new leaf:

```text
node tools/probe-seek-derivative.cjs <relative.webm> --duration 20 --boundaries 4,10,16 --chapters
```

Supply actual duration and cumulative internal scene boundaries. The script starts its own real byte-range server over the exact existing file. It does not intercept requests, mock media, launch Resolve or call a generative model. Chrome may use hardware decoding. Each point uses a fresh page and unique URL. Results go to this directory using the source basename. A failed case is saved in the receipt and returns process exit code1; a complete pass returns0.

The last exact frame is tested while paused. Calling HTMLMediaElement.play after a seek recognized as ended can intentionally restart at zero; playback-to-end is therefore tested from duration-1 instead. This test correction does not suppress any decode error.

The full two-window checker now waits for actual manager seek completion, fails immediately on captured manager/client media errors, and records source, currentTime, readyState, errorcode/message, ranges and network failures. It does not treat an automatic fallback restart as successful synchronization. Published acceptance of a replacement remains pending the parent's release.
