import asyncio

import nibabel as nb
import nitransforms as nt
import numpy as np
from numpy.testing import assert_allclose

from nipost import resample_image
from nipost._async import worker


def test_worker_runs_job_and_returns_result():
    async def main():
        sem = asyncio.Semaphore(1)
        return await worker(lambda: 6 * 7, sem)

    assert asyncio.run(main()) == 42


def test_resample_image_inside_running_event_loop(ramp_volume):
    """Callers with a running event loop (Jupyter, async services) can resample."""
    series = np.stack([ramp_volume.get_fdata(dtype='f4')] * 2, axis=-1)

    async def main():
        return resample_image(
            source=nb.Nifti1Image(series, ramp_volume.affine),
            target=ramp_volume,
            transforms=nt.Affine(),
            fieldmap=None,
            pe_info=None,
            nthreads=2,
            order=1,
        )

    out = asyncio.run(main())
    assert_allclose(np.asanyarray(out.dataobj), series, atol=1e-4)
