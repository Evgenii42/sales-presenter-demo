# Design

The source video has no dark encoded borders. Fixed frame height and contain expose a navy background when template and movie ratios differ. Stage-scoped video-only CSS resets the frame/video height and aspect to auto, keeps width100%/contain and white fill. Caption-below pseudo spacer is disabled only for video. Image selectors are unchanged. Shared Pages runtime applies the correction across workspaces without changing author refs.
