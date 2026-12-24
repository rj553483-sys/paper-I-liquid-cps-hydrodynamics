"""Unit tests for Paper I liquid lithium CPS hydrodynamics utilities."""

import pytest
from src.utils import (
    GAMMA_LV,
    calc_pore_radius,
    calc_capillary_pressure,
    calc_permeability,
    calc_dryout_heat_flux,
    calc_safety_factor,
)


def test_pore_radius_and_permeability_monotonic():
    dpas = [0.0, 5.0, 9.8, 13.0, 20.0]
    radii = [calc_pore_radius(d) for d in dpas]
    perms = [calc_permeability(d) for d in dpas]
    assert all(a > b for a, b in zip(radii, radii[1:]))
    assert all(a > b for a, b in zip(perms, perms[1:]))
    assert radii[0] == pytest.approx(25.0)
    assert radii[-1] == pytest.approx(15.2)


def test_dryout_thresholds():
    assert calc_safety_factor(calc_dryout_heat_flux(0.0)) == pytest.approx(2.7667, rel=1e-2)
    assert calc_safety_factor(calc_dryout_heat_flux(9.8)) == pytest.approx(1.50, rel=0.02)
    assert calc_safety_factor(calc_dryout_heat_flux(13.0)) == pytest.approx(1.2261, rel=1e-3)
    assert calc_safety_factor(calc_dryout_heat_flux(16.26)) == pytest.approx(1.00, rel=0.01)
    assert GAMMA_LV == pytest.approx(0.350)
