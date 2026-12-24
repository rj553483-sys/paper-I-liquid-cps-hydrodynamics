"""Unit tests for Paper I first-principles liquid lithium CPS hydrodynamics utilities."""

import math
import pytest
from src.utils import (
    B_PERP_T,
    DELTA_WICK_M,
    EPS_0,
    GAMMA_LV,
    H_FG_LI,
    K0,
    KOZENY_CARMAN_K,
    L_WICK_M,
    MU_LI,
    Q_BASELINE,
    R_P0,
    R_P_20,
    RHO_LI,
    SIGMA_E_LI,
    T_OP_K,
    calc_capillary_pressure,
    calc_darcy_dryout_heat_flux,
    calc_dryout_heat_flux,
    calc_li_density,
    calc_li_electrical_conductivity,
    calc_li_surface_tension,
    calc_li_vapor_pressure,
    calc_li_viscosity,
    calc_mhd_pressure_drop,
    calc_permeability,
    calc_permeability_kozeny_carman,
    calc_pore_hartmann,
    calc_pore_radius,
    calc_porosity,
    calc_safety_factor,
    find_dpa_for_safety_factor,
)


def test_davison_1968_li_thermophysical_properties():
    # Davison (1968) NASA TN D-4650 Table I checks at melting (453.7 K) and boiling (1608 K)
    assert float(calc_li_density(453.7)) == pytest.approx(516.63, rel=1e-3)
    assert float(calc_li_density(1608.0)) == pytest.approx(401.20, rel=1e-3)
    assert float(calc_li_surface_tension(453.7)) == pytest.approx(0.3957, abs=5e-4)
    assert float(calc_li_surface_tension(1608.0)) == pytest.approx(0.2400, abs=5e-4)
    assert float(calc_li_viscosity(453.7)) == pytest.approx(0.649e-3, rel=0.02)
    assert float(calc_li_vapor_pressure(1608.6)) == pytest.approx(1.013e5, rel=0.02)
    # Reference operating point T_OP_K = 750.0 K
    assert T_OP_K == pytest.approx(750.0)
    assert GAMMA_LV == pytest.approx(float(calc_li_surface_tension(750.0)), rel=1e-12)
    assert GAMMA_LV == pytest.approx(0.35915625, rel=1e-6)
    assert RHO_LI == pytest.approx(487.0, rel=1e-6)
    assert H_FG_LI == pytest.approx(22.244e6, rel=1e-3)


def test_pore_radius_porosity_permeability_and_dryout_monotonic():
    dpas = [0.0, 1.5, 5.0, 10.0, 15.0, 20.0]
    radii = [float(calc_pore_radius(d)) for d in dpas]
    porosities = [float(calc_porosity(r)) for r in radii]
    perms = [float(calc_permeability(d)) for d in dpas]
    q_dry = [float(calc_dryout_heat_flux(d)) for d in dpas]
    assert all(a > b for a, b in zip(radii, radii[1:]))
    assert all(a > b for a, b in zip(porosities, porosities[1:]))
    assert all(a > b for a, b in zip(perms, perms[1:]))
    assert all(a > b for a, b in zip(q_dry, q_dry[1:]))
    assert radii[0] == pytest.approx(R_P0)
    assert radii[-1] == pytest.approx(R_P_20)
    assert perms[0] == pytest.approx(K0, rel=1e-12)
    assert K0 == pytest.approx(EPS_0 * (R_P0 * 1e-6) ** 2 / (4.0 * KOZENY_CARMAN_K), rel=1e-12)


def test_first_principles_darcy_mhd_identity_and_thresholds():
    for d in (0.0, 5.0, 10.0, 20.0):
        r_p = float(calc_pore_radius(d))
        eps = float(calc_porosity(r_p))
        K = float(calc_permeability_kozeny_carman(r_p, eps))
        dp_cap_Pa = float(calc_capillary_pressure(r_p)) * 1000.0
        dp_mhd_Pa = float(calc_mhd_pressure_drop(r_p, eps)) * 1000.0
        assert 0.0 < dp_mhd_Pa < dp_cap_Pa
        # Verify exact Darcy-MHD-latent-heat balance identity
        u_expected = (K / MU_LI) * (dp_cap_Pa - dp_mhd_Pa) / (0.5 * L_WICK_M)
        q_expected_MW = (DELTA_WICK_M / L_WICK_M) * RHO_LI * H_FG_LI * u_expected / 1e6
        assert float(calc_dryout_heat_flux(d)) == pytest.approx(q_expected_MW, rel=1e-12)
        # Pore Hartmann number is O(6-11) at B=5 T, not < 1
        assert float(calc_pore_hartmann(r_p)) > 5.0

    # Root-found operational safety-factor thresholds
    dpa_sf15 = find_dpa_for_safety_factor(1.50)
    dpa_sf10 = find_dpa_for_safety_factor(1.00)
    assert dpa_sf15 is not None and 0.0 < dpa_sf15 < dpa_sf10 < 20.0
    assert float(calc_safety_factor(calc_dryout_heat_flux(dpa_sf15))) == pytest.approx(1.50, abs=1e-8)
    assert float(calc_safety_factor(calc_dryout_heat_flux(dpa_sf10))) == pytest.approx(1.00, abs=1e-8)
    assert float(calc_dryout_heat_flux(dpa_sf10)) == pytest.approx(Q_BASELINE, abs=1e-6)
