### Changed

- `resample_image()` raises `ValueError` for inputs it used to accept silently: a `fieldmap`
  without `pe_info` (which disabled distortion correction), more head-motion transforms or
  `pe_info` entries than source volumes, a target-space `fieldmap` or `fieldmap_gradient` off the
  voxel grid of `target`, a non-finite `fieldmap`, and an unknown `fieldmap_space`.

### Fixed

- Too few head-motion transforms or `pe_info` entries raise `ValueError` rather than `IndexError`.
