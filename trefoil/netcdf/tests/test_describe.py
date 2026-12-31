import numpy
from netCDF4 import Dataset

from trefoil.netcdf.describe import describe


def test_describe_text_variables():
    with Dataset('example.nc', 'w', diskless=True, persist=False) as dataset:
        dataset.createDimension('station', 3)
        dataset.createDimension('width', 2)
        dataset.createVariable('station', 'S1', ('station',))[:] = [b'A', b'B', b'C']
        labels = dataset.createVariable('labels', 'S1', ('station', 'width'))
        labels.long_name = 'Station labels'
        labels[:] = numpy.array([list('AA'), list('BB'), list('CC')], dtype='S1')
        dataset.createVariable('height', 'f4', ('station',))[:] = [2, -4, 9]

        variables = describe(dataset)['variables']
        assert dataset.isopen()

    assert variables['labels']['name'] == 'Station labels'
    for name in ('station', 'labels'):
        assert 'min' not in variables[name]
        assert 'max' not in variables[name]
        assert 'interval' not in variables[name]
    assert variables['height']['min'] == -4
    assert variables['height']['max'] == 9


def test_describe_skips_text_spatial_coordinates():
    with Dataset('grid.nc', 'w', diskless=True, persist=False) as dataset:
        dataset.createDimension('x', 2)
        dataset.createDimension('y', 2)
        dataset.createVariable('x', 'S1', ('x',))[:] = [b'A', b'B']
        dataset.createVariable('y', 'i4', ('y',))[:] = [1, 2]
        dataset.createVariable('height', 'f4', ('y', 'x'))[:] = [[1, 2], [3, 4]]

        variables = describe(dataset)['variables']

    assert 'spatial_grid' not in variables['height']
    assert variables['height']['max'] == 4
    assert variables['y']['interval'] == 1


def test_describe_closes_own_dataset(monkeypatch):
    dataset = Dataset('example.nc', 'w', diskless=True, persist=False)
    monkeypatch.setattr('trefoil.netcdf.describe.Dataset', lambda path: dataset)
    try:
        describe('example.nc')
        assert not dataset.isopen()
    finally:
        if dataset.isopen():
            dataset.close()
