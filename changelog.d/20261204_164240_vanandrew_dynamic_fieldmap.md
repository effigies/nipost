### Added

- `resample_image(fieldmap_space='source')` applies a dynamic fieldmap: one field per
  source volume, on the voxel grid of the source, each sampled after head motion. With
  `fieldmap_gradient='estimate'`, each volume is multiplied by the Jacobian of its own
  field, from central differences along its phase-encoding axis.

### Changed

- `resample_image()` arguments after `transforms` are keyword-only.
