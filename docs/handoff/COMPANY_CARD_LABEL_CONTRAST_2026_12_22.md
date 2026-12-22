# Company card label contrast — 22 December 2026

The P01 company card used the legacy first-card white eyebrow on a light brand surface. A scoped brand rule now uses the black brand token for all four eyebrows. No copy, media, author document, arrows or layout was changed. The earlier request to delete Nikita client text remains paused.

CSS and manager/client entry cache versions are updated to 0.51-card-label1, including the generated client link. Root and canonical runtime copies match. Local browser comparison passed in both windows: all four labels compute black, backgrounds/title/body/image identity stay unchanged. The concurrent Nikita author ref advanced 10ecfb7 to a31540f; both uploaded P01 media blobs are identical across those refs, so the comparison normalized only the immutable source-ref URL prefix.

First model review: existing local Gemma endpoint, HTTP 200, nonempty response (300-token truncation retained locally). It supports the scoped cascade fix, conditional on DOM, token and no !important; actual computed styles checked all three. No model was launched. OpenSpec: 113/113 strict pass; diff check clean. Public verification is pending deployment.
