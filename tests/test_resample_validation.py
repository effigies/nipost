"""resample_image rejects inputs that do not describe one consistent series."""

import nibabel as nb
import nitransforms as nt
import numpy as np
import pytest

from nipost import resample_image

SHAPE = (6, 7, 5)
PE_INFO = [(1, 0.05)] * 4
SHIFTED = nb.affines.from_matvec(np.eye(3), [2, 0, 0])


def img(shape, affine=None, fill=0.0):
    return nb.Nifti1Image(
        np.full(shape, fill, dtype='f4'), np.eye(4) if affine is None else affine
    )


def hmc(n):
    return nt.linear.LinearTransformsMapping([nt.Affine()] * n)


@pytest.mark.parametrize(
    ('kwargs', 'match'),
    [
        pytest.param({'pe_info': None}, 'fieldmap requires pe_info', id='target-field-no-pe'),
        pytest.param(
            {'pe_info': None, 'fieldmap': img((*SHAPE, 4)), 'fieldmap_space': 'source'},
            'fieldmap requires pe_info',
            id='source-field-no-pe',
        ),
        pytest.param({'transforms': hmc(6)}, 'one per volume; got 6', id='extra-hmc'),
        pytest.param({'transforms': hmc(3)}, 'one per volume; got 3', id='missing-hmc'),
        pytest.param(
            {'source': img(SHAPE), 'pe_info': PE_INFO[:1], 'transforms': hmc(2)},
            'one per volume; got 2',
            id='3d-source-hmc',
        ),
        pytest.param({'pe_info': PE_INFO[:1]}, 'one per volume; got 1', id='short-pe-info'),
        pytest.param({'fieldmap': img(SHAPE, SHIFTED)}, 'grid of target', id='field-affine'),
        pytest.param({'fieldmap': img((5, 7, 5))}, 'grid of target', id='field-shape'),
        pytest.param(
            {'fieldmap_gradient': img((*SHAPE, 1, 3), SHIFTED)},
            'grid of target',
            id='gradient-affine',
        ),
        pytest.param(
            {'fieldmap_gradient': img((*SHAPE, 3))}, 'grid of target', id='gradient-shape'
        ),
        pytest.param({'fieldmap_space': 'Volume'}, "Unknown fieldmap space 'Volume'", id='space'),
        pytest.param({'fieldmap': img(SHAPE, fill=np.nan)}, 'must be finite', id='nan-field'),
    ],
)
def test_rejects_inconsistent_inputs(kwargs, match):
    args = {
        'source': img((*SHAPE, 4)),
        'target': img(SHAPE),
        'transforms': nt.Affine(),
        'fieldmap': img(SHAPE),
        'pe_info': PE_INFO,
    }
    with pytest.raises(ValueError, match=match):
        resample_image(**(args | kwargs))


@pytest.mark.parametrize('shape', [SHAPE, (*SHAPE, 4)], ids=['3d', '4d'])
def test_pe_info_optional_without_fieldmap(shape):
    out = resample_image(
        source=img(shape), target=img(SHAPE), transforms=nt.Affine(), fieldmap=None, pe_info=None
    )
    assert out.shape == shape
