import sys; sys.path.insert(0,"src")
from pathlib import Path
import pytest
from orbital_renew.tle import load_fixture, parse_tle
from orbital_renew.propagate import Sample, propagate, verification
from orbital_renew.viz import orbit_figure
tle,_=load_fixture(Path("data"))
def test_propagation_samples():
    s=propagate(tle,0,180,2); assert len(s)==91
    assert all(x.error==0 and x.position_km for x in s)
    assert 300 < s[0].altitude_km < 400 and 7 < s[0].speed_km_s < 8.5
def test_invalid_interval():
    with pytest.raises(ValueError): propagate(tle,0,0,1)
    with pytest.raises(ValueError): propagate(tle,0,999999,1)
def test_failure_preserved_as_gap(monkeypatch):
    import orbital_renew.propagate as p
    orig=p.Satrec.twoline2rv
    class Fake:
        jdsatepoch=2454729.5; jdsatepochF=0.51782528
        def sgp4(self,jd,fr): return (6,(0,0,0),(0,0,0))
    monkeypatch.setattr(p.Satrec,"twoline2rv",staticmethod(lambda a,b: Fake()))
    s=p.propagate(tle,0,4,2); assert len(s)==3 and all(x.error==6 and x.position_km is None for x in s)
def test_verification():
    v = verification(tle)
    assert v["period_check"].startswith("Arithmetic consistency only")
    assert v["period_reference_min"] == pytest.approx(1440 / tle.mean_motion_rev_day)
    assert v["period_diff_min"] < 1e-6
    assert v["altitude_in_expected_band"]
    assert v["gmat_validation"] == "not performed"


def test_vanguard_reference_states():
    """Vallado et al., Revisiting Spacetrack Report #3 (AIAA 2006-6753).

    Vanguard 00005 from sgp4 2.27, SGP4-VER.TLE lines 3–4 (first 69
    columns) and tcppver.out lines 2–3. Times are minutes from UTC epoch.
    TEME position and velocity use absolute component tolerances of
    0.001 km and 0.000001 km/s. This checks software against reference
    outputs, without measuring trajectory accuracy against observations.
    """
    vanguard = parse_tle(
        "1 00005U 58002B   00179.78495062  .00000023  00000-0  28098-4 0  4753\n"
        "2 00005  34.2682 348.7242 1859667 331.7664  19.3264 10.82419157413667"
    )
    assert vanguard.epoch.isoformat() == "2000-06-27T18:50:19.733568+00:00"
    expected = [
        (0, (7022.46529266, -1400.08296755, 0.03995155),
         (1.893841015, 6.405893759, 4.534807250)),
        (360, (-7154.03120202, -3783.17682504, -3536.19412294),
         (4.741887409, -4.151817765, -2.093935425)),
    ]
    samples = propagate(vanguard, duration_min=360, step_min=360)
    for sample, (minutes, position, velocity) in zip(samples, expected, strict=True):
        assert sample.error == 0
        assert sample.minutes_from_epoch == minutes
        assert sample.position_km == pytest.approx(position, abs=0.001, rel=0)
        assert sample.velocity_km_s == pytest.approx(velocity, abs=0.000001, rel=0)


def test_figure_builds():
    fig=orbit_figure(propagate(tle,0,60,5)); assert len(fig.data)>=2


def test_figure_preserves_failures_and_identifies_first_valid_sample():
    samples = propagate(tle, 0, 6, 2)
    for idx in (0, 2):
        samples[idx] = Sample(samples[idx].minutes_from_epoch, 6, None, None)
    _, path, marker = orbit_figure(samples).data
    assert not path.connectgaps
    assert list(path.customdata) == [0, 2, 4, 6]
    for i, axis in enumerate(("x", "y", "z")):
        assert list(path[axis]) == [None, samples[1].position_km[i], None, samples[3].position_km[i]]
        assert marker[axis][0] == samples[1].position_km[i]
    assert not any(trace.mode == "markers" for trace in orbit_figure([samples[0]]).data
                   if trace.type == "scatter3d")
