import struct

import pytest
from pydantic import ValidationError

from zemax_mcp.beam_files import beam_power_metrics
from zemax_mcp.errors import ZemaxError
from zemax_mcp.pop_models import Pop, PopConvergence


@pytest.mark.parametrize("size", ["S_2048x2048", "S_4096x4096"])
def test_large_sampling_guard(size):
    assert Pop(beam_only=True, x_sampling=size, y_sampling=size).x_sampling == size
    with pytest.raises(ValidationError):
        Pop(y_sampling=size)
    with pytest.raises(ValidationError):
        Pop(beam_only=True, save_output_beam=False)
    options = dict(sampling_pairs=[("S_64x64", size), (size, size)], widths=[[8, 8]],
                   metric="integrated_power", absolute_tolerance=0, relative_tolerance=.01)
    with pytest.raises(ValidationError):
        PopConvergence(settings={}, **options)
    assert PopConvergence(settings={"beam_only": True}, **options).settings.beam_only


def field(path, n, polarized, last=(3.,4.)):
    header = struct.pack("<9i20d", 1, n, 1, polarized, 0, 0, 0, 0, 0, .25, .5, *([0.]*18))
    with path.open("wb") as f:
        f.write(header)
        f.write(struct.pack("<dd", 1., 0.)*(n-1))
        f.write(struct.pack("<dd", *last))
        if polarized:
            f.write(struct.pack("<dd", 0., 2.)*n)


@pytest.mark.parametrize("pol", [0, 1])
def test_block_boundary_and_vector_power(tmp_path, pol):
    path = tmp_path / "field.zbf"
    n = 65539
    field(path, n, pol)
    assert beam_power_metrics(path) == dict(peak_irradiance=(25+4*pol)*8,
                                            integrated_power=(n-1+25+4*n*pol))
    path.write_bytes(path.read_bytes()[:-1])
    with pytest.raises(ZemaxError):
        beam_power_metrics(path)


def test_invalid_power(tmp_path):
    path = tmp_path / "invalid.zbf"
    field(path, 2, 0, (float("nan"), 0.))
    with pytest.raises(ZemaxError):
        beam_power_metrics(path)


def test_beam_only_collector(tmp_path, monkeypatch):
    from types import SimpleNamespace as Obj
    import zemax_mcp.physical_optics as pop

    def selector():
        obj = Obj()
        obj.SetFieldNumber = obj.SetWavelengthNumber = obj.SetSurfaceNumber = lambda n: setattr(obj, "n", n)
        obj.GetFieldNumber = obj.GetWavelengthNumber = obj.GetSurfaceNumber = lambda: obj.n
        return obj

    settings = Obj(Field=selector(), Wavelength=selector(), StartSurface=selector(), EndSurface=selector())
    tool = Obj(GetSettings=lambda: settings, GetResults=lambda: Obj(IsValid=True, NumberOfMessages=0))
    backend = pop.PhysicalOpticsMixin()
    backend.directory = tmp_path / "out"
    backend.directory.mkdir()
    backend.system = Obj(LDE=Obj(NumberOfSurfaces=3), SystemFile=str(tmp_path / "sample.zmx"),
                         SystemData=Obj(Fields=Obj(NumberOfFields=1), Wavelengths=Obj(NumberOfWavelengths=1)),
                         Analyses=Obj(New_Analysis=lambda _: tool))
    backend.native = Obj(application=Obj(POPDir=str(tmp_path)),
                         api=Obj(Analysis=Obj(AnalysisIDM=Obj(PhysicalOpticsPropagation=1))))
    backend._require_work = backend._require_sequential = lambda: None
    backend._row = lambda n: None
    backend._close_task_native = lambda task: True
    monkeypatch.setattr(pop, "checked_setting", lambda _, s, k, v: setattr(s, k, v))
    monkeypatch.setattr(pop, "parameter_names", lambda *args: ([], None))
    monkeypatch.setattr(pop, "scalar_settings", lambda s: {})

    def start(kind, native, actual, analysis, collector):
        assert actual["beam_only"] and settings.XSampling == "S_4096x4096"
        field(tmp_path / settings.OutputBeamFile, 3, 0)
        return collector({"native": native})

    backend._start_task = start
    result = backend.run_pop(Pop(beam_only=True, x_sampling="S_4096x4096", beam_parameters={}))
    assert result["grids"] == [] and result["beam_metadata"]["nx"] == 3
    assert result["metrics"]["integrated_power"] == 27
    assert result["artifacts"][0]["kind"] == "beam"
