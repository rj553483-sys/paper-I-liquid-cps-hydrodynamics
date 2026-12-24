"""Peer-reviewed reference fixtures for Paper I liquid-Li CPS hydrodynamics.

Loads data/peer_benchmarks.json (published CPS heat-flux / pore-geometry points,
the Davison 1968 liquid-Li surface-tension correlation, and neutron-irradiated
tungsten cavity data) and places the Paper I screening solver against those
published bounds.

These are comparison/context checks, not experimental validation: none of the
cited sources measured the dpa-dependent pore, permeability or dryout curves
used by this repository.
"""

import json
import math
from pathlib import Path

import pytest

from src.utils import (
    GAMMA_LV,
    Q_BASELINE,
    R_P0,
    THETA_RAD,
    calc_dryout_heat_flux,
    calc_safety_factor,
)

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "data" / "peer_benchmarks.json"


@pytest.fixture(scope="module")
def peer():
    with FIXTURE.open() as fh:
        return json.load(fh)


def _points(peer):
    return {p["id"]: p for p in peer["cps_heat_flux_and_geometry_points"]}


def test_peer_fixture_sources_have_citations_and_dois(peer):
    sources = peer["sources"]
    assert len(sources) >= 5
    for key, src in sources.items():
        assert src["citation"].strip(), key
        assert src["url"].startswith("http"), key
    # Every referenced source key resolves.
    for p in peer["cps_heat_flux_and_geometry_points"]:
        assert p["source"] in sources
    assert peer["lithium_surface_tension"]["source"] in sources
    assert peer["neutron_irradiated_tungsten"]["source"] in sources
    # Spot-check the DOIs transcribed from DOI registration metadata.
    assert sources["dejarnac_2020"]["doi"] == "10.1016/j.nme.2020.100801"
    assert sources["morgan_2017"]["doi"] == "10.1016/j.nme.2017.01.017"
    assert sources["rindt_2021"]["doi"] == "10.1016/j.fusengdes.2021.112812"


def test_paper_i_pristine_pore_scale_against_published_cps_pore_scales(peer):
    pts = _points(peer)
    morgan_pore_size = pts["morgan2017_sn_pilot_psi"]["pore_size_um_approx"]
    dejarnac_pore_radius = pts["dejarnac2020_li_undamaged"]["pore_radius_um"]
    # As published: Morgan ~40 um "pore size" (radius/diameter not specified in the abstract),
    # Dejarnac pore radius 75 um. Paper I pristine radius is 25 um; its diameter is 50 um.
    assert R_P0 == pytest.approx(25.0)
    assert R_P0 < morgan_pore_size < dejarnac_pore_radius
    assert 2 * R_P0 > morgan_pore_size  # diameter 50 um exceeds the ~40 um Morgan pore size
    assert 2 * R_P0 < 2 * dejarnac_pore_radius


def test_li_surface_tension_matches_davison_correlation_near_800K(peer):
    c = peer["lithium_surface_tension"]
    sigma = lambda T: c["A_N_m"] - c["B_N_m_K"] * T - c["C_N_m_K2"] * T * T
    # gamma_LV = 0.350 N/m corresponds to ~821 K on the Davison correlation.
    assert sigma(821.4) == pytest.approx(GAMMA_LV, abs=5e-4)
    # It is lower than the correlation at 750 K and at 573 K (documented label discrepancy).
    assert GAMMA_LV < sigma(750.0)
    assert GAMMA_LV < sigma(573.0)
    # Conservative (lower-bound) choice: within 3% of the 750 K value.
    assert abs(GAMMA_LV - sigma(750.0)) / sigma(750.0) < 0.03


def test_baseline_heat_flux_is_within_published_cps_operating_range(peer):
    pts = _points(peer)
    li_ok = pts["dejarnac2020_li_undamaged"]["max_undamaged_perpendicular_inter_elm_steady_heat_flux_MW_m2"]
    li_dmg_lo = pts["dejarnac2020_li_damaged"]["damaged_heat_flux_range_MW_m2"][0]
    # 15 MW/m2 baseline is above the COMPASS Li CPS undamaged level (12) and below its damage range (>=16).
    assert li_ok < Q_BASELINE < li_dmg_lo
    # It is below the Sn-CPS Pilot-PSI exposure (18.1) and the Rindt DEMO design steady-state maximum (26.5).
    assert Q_BASELINE < pts["morgan2017_sn_pilot_psi"]["max_exposure_heat_flux_MW_m2"]
    assert Q_BASELINE < pts["rindt2021_sn_demo_design"]["max_steady_state_heat_load_MW_m2"]


def test_pristine_dryout_flux_exceeds_all_published_cps_heat_flux_points(peer):
    pts = _points(peer)
    published_max = max(
        pts["dejarnac2020_li_damaged"]["damaged_heat_flux_range_MW_m2"][1],
        pts["morgan2017_sn_pilot_psi"]["max_exposure_heat_flux_MW_m2"],
        pts["rindt2021_sn_demo_design"]["max_steady_state_heat_load_MW_m2"],
    )
    q0 = calc_dryout_heat_flux(0.0)
    # Documents that the pristine model dryout limit (41.50 MW/m2) is not bounded by any published CPS point.
    assert q0 > published_max


def test_replacement_threshold_relative_to_published_li_cps_damage_range(peer):
    pts = _points(peer)
    dmg_lo, dmg_hi = pts["dejarnac2020_li_damaged"]["damaged_heat_flux_range_MW_m2"]
    q_replace = calc_dryout_heat_flux(9.8)  # SF = 1.50 replacement point
    assert calc_safety_factor(q_replace) == pytest.approx(1.5, rel=0.02)
    # At 9.8 dpa the model dryout flux (22.44 MW/m2) still exceeds the COMPASS Li CPS damage range.
    assert q_replace > dmg_hi > dmg_lo


def test_dryout_curve_is_not_derived_from_permeability_and_capillary_pressure():
    """The implemented q_dryout(D) is an independent exponential in dpa.

    Guards against silently re-labelling it as a Darcy/Young-Laplace coupling:
    the ratio q(D)/q(0) must equal exp(-k_q D) exactly.
    """
    from src.utils import K_Q

    for d in (5.0, 9.8, 16.25, 20.0):
        assert calc_dryout_heat_flux(d) / calc_dryout_heat_flux(0.0) == pytest.approx(math.exp(-K_Q * d), rel=1e-12)


def test_neutron_irradiated_tungsten_reference_is_low_dpa(peer):
    w = peer["neutron_irradiated_tungsten"]
    # Published bulk-W cavity data are at 1.6 dpa, far below the 20 dpa sweep used by Paper I.
    assert w["damage_dpa"] == pytest.approx(1.6)
    assert w["cavity_volumetric_density_percent_polycrystalline"] < 1.0
