import nibabel as nb
import nitransforms as nt
import numpy as np
import pytest

from nipost.resampling import resample_image, resample_series, resample_vol


def test_resample_vol_identity_recovers_data(ramp_volume):
    data = np.asanyarray(ramp_volume.dataobj)
    # target coordinates = source voxel grid (identity mapping)
    # coordinates must have shape (3, *target_shape) so shape[1:] matches fmap_hz.shape
    coordinates = np.indices(data.shape).astype('f4')  # shape (3, 5, 5, 5)
    fmap_hz = np.zeros(data.shape, dtype='f4')

    out = resample_vol(
        data=data,
        coordinates=coordinates,
        pe_info=(0, 0.0),
        fieldmap_gradient=None,
        hmc_xfm=None,
        fmap_hz=fmap_hz,
        order=1,
    )
    assert np.allclose(out, data, atol=1e-4)


def test_resample_series_identity_recovers_series(ramp_volume):
    vol = np.asanyarray(ramp_volume.dataobj)
    series = np.stack([vol, vol + 1], axis=-1)  # (5,5,5,2)
    # coordinates shape (3, 5, 5, 5) so shape[1:] matches fmap_hz.shape
    coordinates = np.indices(vol.shape).astype('f4')  # shape (3, 5, 5, 5)
    fmap_hz = np.zeros(vol.shape, dtype='f4')

    out = resample_series(
        data=series,
        coordinates=coordinates,
        pe_info=[(0, 0.0), (0, 0.0)],
        fieldmap_gradient=None,
        hmc_xfms=None,
        fmap_hz=fmap_hz,
        order=1,
        nthreads=1,
    )
    assert out.shape == series.shape
    assert np.allclose(out, series, atol=1e-4)


def test_resample_image_identity_to_same_grid(ramp_volume):
    vol = np.asanyarray(ramp_volume.dataobj)
    series = np.stack([vol, vol], axis=-1)
    source = nb.Nifti1Image(series, np.eye(4))
    target = nb.Nifti1Image(np.zeros((5, 5, 5), dtype='f4'), np.eye(4))

    out = resample_image(
        source=source,
        target=target,
        transforms=nt.TransformChain([nt.Affine()]),
        fieldmap=None,
        pe_info=None,
        order=1,
    )
    assert out.shape == series.shape
    assert np.allclose(np.asanyarray(out.dataobj), series, atol=1e-4)


def test_resample_image_header_describes_the_series(ramp_volume):
    """Geometry comes from the target; timing from the source; nothing else from either."""
    vol = np.asanyarray(ramp_volume.dataobj)
    source = nb.Nifti1Image(np.stack([vol, vol], axis=-1), np.eye(4))
    source.header.set_xyzt_units('mm', 'sec')
    source.header.set_zooms((1, 1, 1, 2.0))
    # A brain mask in template space, as fMRIPrep passes for MNI outputs
    target = nb.Nifti1Image(np.ones((5, 5, 5), dtype='u1'), np.eye(4))
    target.header.set_xyzt_units('mm')
    target.header.set_intent('label')
    target.header['cal_max'] = 1
    target.header['descrip'] = b'brain mask'
    target.set_sform(np.eye(4), code='mni')
    target.set_qform(np.eye(4), code='mni')

    out = resample_image(
        source=source,
        target=target,
        transforms=nt.Affine(),
        fieldmap=None,
        pe_info=None,
        order=1,
    )

    assert out.header.get_intent()[0] == 'none'
    assert out.header['cal_max'] == 0
    assert out.header['descrip'] == b''
    assert out.header.get_xyzt_units() == ('mm', 'sec')
    assert out.header.get_zooms() == (1, 1, 1, 2.0)
    assert out.header.get_sform(coded=True)[1] == 4
    assert out.header.get_qform(coded=True)[1] == 4


@pytest.mark.parametrize(('output_dtype', 'expected'), [('f4', 'f4'), ('f8', 'f8'), (None, 'f4')])
@pytest.mark.parametrize('n_volumes', [None, 2])
def test_resample_image_output_dtype(ramp_volume, output_dtype, expected, n_volumes):
    vol = np.asanyarray(ramp_volume.dataobj)
    data = vol if n_volumes is None else np.stack([vol] * n_volumes, axis=-1)

    out = resample_image(
        source=nb.Nifti1Image(data, np.eye(4)),
        target=ramp_volume,
        transforms=nt.Affine(),
        fieldmap=None,
        pe_info=None,
        output_dtype=output_dtype,
        order=1,
    )

    assert np.asanyarray(out.dataobj).dtype == expected
    assert out.get_data_dtype() == expected


def test_resample_image_non_nifti_source(ramp_volume):
    """A source without NIfTI time units (here MGH) resamples into a NIfTI target."""
    vol = np.asanyarray(ramp_volume.dataobj)
    source = nb.MGHImage(np.stack([vol, vol], axis=-1), np.eye(4))

    out = resample_image(
        source=source,
        target=ramp_volume,
        transforms=nt.Affine(),
        fieldmap=None,
        pe_info=None,
        order=1,
    )

    assert np.allclose(out.dataobj, source.dataobj, atol=1e-4)
    assert out.header.get_xyzt_units() == ('unknown', 'unknown')


def test_resample_image_non_nifti_target(ramp_volume):
    """A non-NIfTI target produces a non-NIFTI output."""
    vol = np.asanyarray(ramp_volume.dataobj)
    source = nb.Nifti1Image(np.stack([vol, vol], axis=-1), ramp_volume.affine)
    target = nb.MGHImage.from_image(ramp_volume)

    out = resample_image(
        source=source,
        target=target,
        transforms=nt.Affine(),
        fieldmap=None,
        pe_info=None,
        order=1,
    )

    assert np.allclose(out.dataobj, source.dataobj, atol=1e-4)
