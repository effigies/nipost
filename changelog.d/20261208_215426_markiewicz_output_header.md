### Fixed

- `resample_image()` output takes its geometry from `target` and its timing from `source`, and
  nothing else from either header: resampling into a mask no longer labels the BOLD series as
  a label image. The header dtype matches `output_dtype`.
