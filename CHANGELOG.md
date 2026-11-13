# Changelog

<!-- scriv-insert-here -->

<a id='changelog-0.2.0'></a>
# 0.2.0 — 2026-11-12

## Added

- `nipost.transforms.collapse_transforms` reduces a transform to its fewest
  transforms, merging each run of affines.

- `reconstruct_gradient` evaluates the fieldmap's gradient at the voxels of a target space.

## Changed

- `reconstruct_fieldmap` drops `fmap_reference` and evaluates the splines exactly at
  each target voxel, for any transform, instead of reconstructing on an intermediate
  grid and resampling.

- `resample_image(fieldmap_gradient=...)` replaces `jacobian=`. Each frame is multiplied by
  its own Jacobian, following head motion and its `pe_info`, with fold-over clipped to 0.
  Without a gradient, no intensity modulation is applied.

## Fixed

- Cubic spline reconstruction outside the fieldmap field of view.
  Edge weights were extrapolated from the basis polynomial, rather
  than tapering across the spline support.
  Instead of falling to zero, the reconstructed field would flip
  sign and grow in magnitude.

- Targets with flipped voxel axes (e.g. LAS) no longer receive the field in the
  wrong voxel order.
- Target voxels outside the fieldmap's field of view no longer receive 0 Hz; the
  field tapers smoothly to zero past the coefficient support.

## Removed

- `grid_bspline_weights` and `aligned` are removed from `nipost.fieldmap`.

<a id='changelog-0.1.0'></a>
# 0.1.0 — 2026-10-19

## Added

- `nipost.resample_image()` and related API for resampling images from a raw dataset
  using minimal derivatives.
- `nipost.bids.collect_derivatives()` to perform spec-driven discovery of derivatives
  in a BIDS Derivatives dataset.
