### Fixed

- `resample_image()` and `resample_series()` work inside a running event loop, such as
  Jupyter's, rather than raising `RuntimeError`. Volumes are resampled in a thread pool.

### Removed

- `nipost.resampling.resample_series_async()`; use `resample_series()`.
