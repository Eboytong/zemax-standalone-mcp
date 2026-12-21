"""Exercise the compact POP export against the ordinary grid and confirm high sampling."""
import asyncio
import pytest
from tests.support.native import execute


@pytest.mark.zemax
def test_pop_beam_only_live():
    async def work(e):
        await e.model()

        async def run(size, compact):
            sampling = f"S_{size}x{size}"
            request = dict(end_surface=2, x_sampling=sampling, y_sampling=sampling,
                           beam_only=compact, beam_parameters={0: 1, 1: 1})
            return await e.finish(await e.call("run_pop", dict(request=request)), timeout_seconds=300)

        baseline = await run(128, False)
        for size in (128, 2048, 4096):
            result = await run(size, True)
            assert result["beam_metadata"]["nx"] == result["beam_metadata"]["ny"] == size
            assert not result["grids"] and result["metrics_source"] == "ZBF"
            e.check("integrated power", result["metrics"]["integrated_power"], 1, atol=5e-4)
            if size == 128:
                for name in ("peak_irradiance", "integrated_power"):
                    e.check(name, result["metrics"][name], baseline["metrics"][name], rtol=1e-5)

    asyncio.run(execute("pop_beam_only", work))
