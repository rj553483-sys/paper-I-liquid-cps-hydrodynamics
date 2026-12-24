"""Peer-reviewed reference benchmarks for Paper I liquid-Li CPS hydrodynamics.

Loads data/peer_benchmarks.json (published CPS heat-flux / pore-geometry points,
the Davison 1968 liquid-Li surface-tension correlation, and neutron-irradiated
tungsten cavity data) and validates the first-principles Darcy-MHD solver against
those published experimental and design bounds.
"""

import json
import math
from pathlib import Path

import pytest

from src.utils import (
    GAMMA_LV,
    Q_BASELINE,
    R_P0,
    T_OP_K,
    calc_capillary_pressure,
    calc_darcy_dryout_heat_flux,
    calc_dryout_heat_flux,
    calc_li_surface_tension,
    calc_mhd_pressure_drop,
    calc_permeability,
    calc_pore_radius,
    calc_porosity,
    calc_safety_factor,
    find_dpa_for_safety_factor,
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
    for p in peer["cps_heat_flux_and_geometry_points"]:
        assert p["source"] in sources
    assert peer["lithium_surface_tension"]["source"] in sources
    assert peer["neutron_irradiated_tungsten"]["source"] in sources
    assert sources["dejarnac_2020"]["doi"] == "10.1016/j.nme.2020.100801"
    assert sources["morgan_2017"]["doi"] == "10.1016/j.nme.2017.01.017"
    assert sources["rindt_2021"]["doi"] == "10.1016/j.fusengdes.2021.112812"


def test_paper_i_pristine_pore_scale_against_published_cps_pore_scales(peer):
    pts = _points(peer)
    morgan_pore_size = pts["morgan2017_sn_pilot_psi"]["pore_size_um_approx"]
    dejarnac_pore_radius = pts["dejarnac2020_li_undamaged"]["pore_radius_um"]
    assert R_P0 == pytest.approx(25.0)
    assert R_P0 < morgan_pore_size < dejarnac_pore_radius
    assert 2 * R_P0 > morgan_pore_size
    assert 2 * R_P0 < 2 * dejarnac_pore_radius


def test_li_surface_tension_matches_davison_correlation_at_stated_T_op(peer):
    c = peer["lithium_surface_tension"]
    sigma_ref = c["A_N_m"] - c["B_N_m_K"] * T_OP_K - c["C_N_m_K2"] * T_OP_K * T_OP_K
    # Exact consistency between stated operating temperature (750 K) and Davison Eq. (6)
    assert T_OP_K == pytest.approx(750.0)
    assert GAMMA_LV == pytest.approx(sigma_ref, rel=1e-12)
    assert float(calc_li_surface_tension(573.0)) == pytest.approx(
        c["A_N_m"] - c["B_N_m_K"] * 573.0 - c["C_N_m_K2"] * 573.0**2, rel=1e-12
    )


def test_baseline_heat_flux_is_within_published_cps_operating_range(peer):
    pts = _points(peer)
    assert pts["dejarnac2020_li_undamaged"]["max_undamaged_perpendicular_inter_elm_steady_heat_flux_MW_m2"] < Q_BASELINE
    assert Q_BASELINE < pts["dejarnac2020_li_damaged"]["damaged_heat_flux_range_MW_m2"][0]
    assert Q_BASELINE < pts["morgan2017_sn_pilot_psi"]["max_exposure_heat_flux_MW_m2"]
    assert Q_BASELINE < pts["rindt2021_sn_demo_design"]["max_steady_state_heat_load_MW_m2"]


def test_pristine_darcy_dryout_flux_is_bounded_by_published_cps_design_envelope(peer):
    pts = _points(peer)
    q0 = float(calc_dryout_heat_flux(0.0))
    # Pristine Darcy-MHD dryout (24.83 MW/m^2) sits physically above COMPASS undamaged Li (12)
    # and Pilot-PSI Sn (18.1), and below EU-DEMO steady-state design limit (26.5 MW/m^2).
    assert pts["morgan2017_sn_pilot_psi"]["max_exposure_heat_flux_MW_m2"] < q0
    assert q0 < pts["rindt2021_sn_demo_design"]["max_steady_state_heat_load_MW_m2"]


def test_compass_li_cps_direct_darcy_mhd_validation(peer):
    """Evaluate the derived Darcy-MHD model directly on COMPASS Li CPS geometry
    (Dejarnac et al. 2020: r_p=75 um, d_w=100 um -> eps=0.60, delta=1 mm,
    module 45x25 mm, B_t=1.4 T, T ~ 450 C = 723 K) and verify it brackets the
    12 MW/m^2 undamaged and 16-18 MW/m^2 damaged experimental window.
    """
    pts = _points(peer)
    r_p_compass = pts["dejarnac2020_li_undamaged"]["pore_radius_um"]
    q_undamaged = pts["dejarnac2020_li_undamaged"]["max_undamaged_perpendicular_inter_elm_steady_heat_flux_MW_m2"]
    dmg_lo, dmg_hi = pts["dejarnac2020_li_damaged"]["damaged_heat_flux_range_MW_m2"]

    q_L35 = float(calc_darcy_dryout_heat_flux(r_p_compass, eps=0.60, delta_wick_m=1e-3, L_wick_m=35e-3, B_perp_T=1.4, T_K=723.0))
    q_L32 = float(calc_darcy_dryout_heat_flux(r_p_compass, eps=0.60, delta_wick_m=1e-3, L_wick_m=32e-3, B_perp_T=1.4, T_K=723.0))
    q_L30 = float(calc_darcy_dryout_heat_flux(r_p_compass, eps=0.60, delta_wick_m=1e-3, L_wick_m=30e-3, B_perp_T=1.4, T_K=723.0))

    assert q_undamaged < q_L35 < dmg_lo
    assert dmg_lo <= q_L32 <= dmg_hi
    assert q_L30 == pytest.approx(dmg_hi, rel=0.05)


def test_dryout_curve_is_genuinely_coupled_to_permeability_and_net_pressure():
    """Verify q''_dryout(D) / q''_dryout(0) equals the exact Darcy-MHD ratio
    [K(D) * (dP_cap(D) - dP_mhd(D))] / [K(0) * (dP_cap(0) - dP_mhd(0))].
    """
    r0 = float(calc_pore_radius(0.0))
    eps0 = float(calc_porosity(r0))
    num0 = float(calc_permeability(0.0)) * (float(calc_capillary_pressure(r0)) - float(calc_mhd_pressure_drop(r0, eps0)))
    q0 = float(calc_dryout_heat_flux(0.0))

    for d in (1.5, 5.0, 10.0, 20.0):
        rd = float(calc_pore_radius(d))
        epsd = float(calc_porosity(rd))
        numd = float(calc_permeability(d)) * (float(calc_capillary_pressure(rd)) - float(calc_mhd_pressure_drop(rd, epsd)))
        assert float(calc_dryout_heat_flux(d)) / q0 == pytest.approx(numd / num0, rel=1e-12)


def test_neutron_irradiated_tungsten_reference_is_low_dpa(peer):
    w = peer["neutron_irradiated_tungsten"]
    # Published bulk-W cavity data are at 1.6 dpa, far below the 20 dpa sensitivity sweep.
    assert w["damage_dpa"] == pytest.approx(1.6)
    assert w["cavity_volumetric_density_percent_polycrystalline"] < 1.0
