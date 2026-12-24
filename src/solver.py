"""Paper I Li-CPS hydrodynamic & Darcy-MHD dryout solver: regenerates
data/raw_simulation_data.csv and data/benchmark_summary.json.

Figure policy: this solver does NOT write figures by default. The committed
figures/*_vector.svg are produced solely by scripts/generate_figures.py (the single
deterministic figure builder). The legacy diagnostic plots kept below can only be
written with the explicit flag '--write-figures', and then only to a scratch
directory (default 'scratch/solver_figures/', git-ignored), never to figures/.
"""
import os
import sys
import argparse
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

plt.switch_backend('Agg')

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from utils import (
    T_OP_K, RHO_LI, MU_LI, GAMMA_LV, SIGMA_E_LI, H_FG_LI,
    R_P0, R_P_20, EPS_0, KOZENY_CARMAN_K, THETA_DEG,
    DELTA_WICK_M, L_WICK_M, B_PERP_T, Q_BASELINE,
    calc_pore_radius, calc_porosity, calc_capillary_pressure,
    calc_mhd_pressure_drop, calc_pore_hartmann, calc_permeability,
    calc_darcy_dryout_heat_flux, calc_dryout_heat_flux,
    calc_safety_factor, find_dpa_for_safety_factor,
)


def _state_dict(dpa_val):
    r_p = float(calc_pore_radius(dpa_val))
    eps = float(calc_porosity(r_p))
    dp_cap = float(calc_capillary_pressure(r_p))
    dp_mhd = float(calc_mhd_pressure_drop(r_p, eps))
    ha_p = float(calc_pore_hartmann(r_p))
    K = float(calc_permeability(dpa_val))
    q_dry = float(calc_dryout_heat_flux(dpa_val))
    sf = float(calc_safety_factor(q_dry))
    return {
        "dpa": round(float(dpa_val), 3),
        "pore_radius_um": round(r_p, 2),
        "porosity": round(eps, 4),
        "capillary_pressure_kPa": round(dp_cap, 2),
        "mhd_pressure_drop_kPa": round(dp_mhd, 2),
        "pore_hartmann_number": round(ha_p, 2),
        "permeability_1e11_m2": round(K * 1.0e11, 3),
        "dryout_heat_flux_MW_m2": round(q_dry, 2),
        "safety_factor": round(sf, 2),
    }


def run_simulation(num_points=500, figure_dir=None):
    """Run the first-principles Darcy-MHD solver and write CSV/JSON data."""
    dpa = np.linspace(0.0, 20.0, num_points)

    r_p = calc_pore_radius(dpa)
    eps = calc_porosity(r_p)
    delta_P_cap = calc_capillary_pressure(r_p)
    delta_P_mhd = calc_mhd_pressure_drop(r_p, eps)
    Ha_p = calc_pore_hartmann(r_p)
    K = calc_permeability(dpa)
    q_dryout = calc_dryout_heat_flux(dpa)
    SF = calc_safety_factor(q_dryout)

    root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    data_dir = os.path.join(root_dir, 'data')
    fig_dir = os.path.join(root_dir, 'figures')

    os.makedirs(data_dir, exist_ok=True)
    os.makedirs(fig_dir, exist_ok=True)

    # Save Raw Data CSV
    df = pd.DataFrame({
        'dpa': dpa,
        'pore_radius_um': r_p,
        'porosity': eps,
        'capillary_pressure_kPa': delta_P_cap,
        'mhd_pressure_drop_kPa': delta_P_mhd,
        'pore_hartmann_number': Ha_p,
        'permeability_1e11_m2': K * 1.0e11,
        'dryout_heat_flux_MW_m2': q_dryout,
        'safety_factor': SF,
    })
    df.to_csv(os.path.join(data_dir, 'raw_simulation_data.csv'), index=False)

    # Exact root-found thresholds (no hard-coded dpa labels)
    dpa_sf_150 = find_dpa_for_safety_factor(1.50)
    dpa_sf_100 = find_dpa_for_safety_factor(1.00)

    # Direct validation against COMPASS Li CPS (Dejarnac et al. 2020, doi:10.1016/j.nme.2020.100801)
    # Mo wire d_w=100 um, r_p=75 um -> hydraulic porosity eps=0.60, mesh thickness 1 mm,
    # module 45x25 mm, B_t=1.4 T, T_surf ~ 450 C (723 K).
    compass_checks = {}
    for L_mm in (30.0, 32.0, 35.0):
        q_c = float(
            calc_darcy_dryout_heat_flux(
                r_p_um=75.0,
                eps=0.60,
                delta_wick_m=1.0e-3,
                L_wick_m=L_mm * 1.0e-3,
                B_perp_T=1.4,
                T_K=723.0,
            )
        )
        compass_checks[f"L_wick_{int(L_mm)}mm_MW_m2"] = round(q_c, 2)

    summary = {
        "model_basis": "First-principles Darcy capillary-replenishment + MHD Lorentz drag + latent-heat vaporization balance using Davison (1968) NASA TN D-4650 Li properties and Kozeny-Carman permeability; r_p(D) is an explicit parametric sensitivity hypothesis.",
        "operating_conditions": {
            "T_op_K": T_OP_K,
            "rho_Li_kg_m3": round(RHO_LI, 2),
            "mu_Li_mPa_s": round(MU_LI * 1.0e3, 4),
            "gamma_LV_N_m": round(GAMMA_LV, 5),
            "sigma_e_Li_MS_m": round(SIGMA_E_LI / 1.0e6, 3),
            "h_fg_Li_MJ_kg": round(H_FG_LI / 1.0e6, 3),
            "r_p0_um": R_P0,
            "r_p_20_hypothesis_um": R_P_20,
            "eps_0": EPS_0,
            "kozeny_carman_k": KOZENY_CARMAN_K,
            "theta_deg_assumed": THETA_DEG,
            "delta_wick_mm": round(DELTA_WICK_M * 1.0e3, 2),
            "L_wick_mm": round(L_WICK_M * 1.0e3, 2),
            "B_perp_T": B_PERP_T,
            "q_baseline_MW_m2": Q_BASELINE,
        },
        "pristine_0_dpa": _state_dict(0.0),
        "replacement_limit_sf_1_50": _state_dict(dpa_sf_150),
        "dryout_parity_limit_sf_1_00": _state_dict(dpa_sf_100),
        "extreme_damage_20_0_dpa": _state_dict(20.0),
        "compass_li_cps_validation": {
            "source": "Dejarnac et al. (2020), Nucl. Mater. Energy 25, 100801, doi:10.1016/j.nme.2020.100801",
            "geometry": "r_p=75 um, d_w=100 um (eps=0.60), delta_wick=1.0 mm, module 45x25 mm, B_t=1.4 T, T=723 K",
            "experimental_undamaged_MW_m2": 12.0,
            "experimental_damaged_range_MW_m2": [16.0, 18.0],
            "darcy_mhd_predictions": compass_checks,
        },
    }

    with open(os.path.join(data_dir, 'benchmark_summary.json'), 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=4)

    if figure_dir is not None:
        write_diagnostic_figures(figure_dir, dpa, r_p, delta_P_cap, K, q_dryout, dpa_sf_150, dpa_sf_100)

    print("Simulation run completed.")


def write_diagnostic_figures(figure_dir, dpa, r_p, delta_P_cap, K, q_dryout, dpa_sf_150, dpa_sf_100):
    """Legacy solver-side diagnostic plots (NOT the committed publication figures)."""
    os.makedirs(figure_dir, exist_ok=True)
    fig_dir = figure_dir

    # Figure 1
    fig, ax1 = plt.subplots(figsize=(8, 4.5), dpi=300)
    color_navy = '#0f172a'
    color_red = '#dc2626'

    ax1.set_xlabel('Displacement Damage (dpa)', fontsize=11, fontweight='bold')
    ax1.set_ylabel('Pore Radius r_p (um)', color=color_navy, fontsize=11, fontweight='bold')
    ax1.plot(dpa, r_p, color=color_navy, linewidth=2.5, label='Pore Radius')
    ax1.tick_params(axis='y', labelcolor=color_navy)
    ax1.set_ylim(14, 26)

    ax2 = ax1.twinx()
    ax2.set_ylabel('Capillary Retention Pressure (kPa)', color=color_red, fontsize=11, fontweight='bold')
    ax2.plot(dpa, delta_P_cap, color=color_red, linewidth=2.5, linestyle='--', label='Capillary Pressure')
    ax2.tick_params(axis='y', labelcolor=color_red)
    ax2.set_ylim(24, 50)

    plt.title('Porous Tungsten CPS Parametric Compaction vs Fast-Neutron Fluence', fontsize=12, fontweight='bold', pad=12)
    ax1.grid(True, linestyle=':', alpha=0.6)
    fig.tight_layout()

    plt.savefig(os.path.join(fig_dir, 'figure1_300dpi.png'), bbox_inches='tight')
    plt.savefig(os.path.join(fig_dir, 'figure1_vector.svg'), bbox_inches='tight')
    plt.close()

    # Figure 2
    fig, ax3 = plt.subplots(figsize=(8, 4.5), dpi=300)
    color_teal = '#0d9488'
    color_purple = '#7e22ce'

    ax3.set_xlabel('Displacement Damage (dpa)', fontsize=11, fontweight='bold')
    ax3.set_ylabel('Permeability K (10^-11 m^2)', color=color_teal, fontsize=11, fontweight='bold')
    ax3.plot(dpa, K * 1.0e11, color=color_teal, linewidth=2.5, label='Kozeny-Carman Permeability')
    ax3.tick_params(axis='y', labelcolor=color_teal)
    ax3.set_ylim(0.0, 1.4)

    ax4 = ax3.twinx()
    ax4.set_ylabel('Critical Dryout Heat Flux q" (MW/m^2)', color=color_purple, fontsize=11, fontweight='bold')
    ax4.plot(dpa, q_dryout, color=color_purple, linewidth=2.5, linestyle='-.', label='Darcy-MHD Dryout Heat Flux')
    ax4.tick_params(axis='y', labelcolor=color_purple)
    ax4.set_ylim(5, 30)

    ax4.axhline(22.5, color='#d97706', linestyle='--', linewidth=1.5)
    ax4.axhline(15.0, color='#b91c1c', linestyle=':', linewidth=1.5)
    if dpa_sf_150 is not None:
        ax3.axvline(dpa_sf_150, color='#d97706', linestyle='--', alpha=0.7)
        ax4.text(dpa_sf_150 + 0.3, 23.0, f'{dpa_sf_150:.2f} dpa (SF = 1.50 Replacement)', color='#b45309', fontsize=8.5, fontweight='bold')
    if dpa_sf_100 is not None:
        ax3.axvline(dpa_sf_100, color='#b91c1c', linestyle=':', alpha=0.7)
        ax4.text(dpa_sf_100 + 0.3, 15.6, f'{dpa_sf_100:.2f} dpa (SF = 1.00 Parity)', color='#991b1b', fontsize=8.5, fontweight='bold')

    plt.title('Kozeny-Carman Permeability & Darcy-MHD Dryout Heat Flux', fontsize=12, fontweight='bold', pad=12)
    ax3.grid(True, linestyle=':', alpha=0.6)
    fig.tight_layout()

    plt.savefig(os.path.join(fig_dir, 'figure2_300dpi.png'), bbox_inches='tight')
    plt.savefig(os.path.join(fig_dir, 'figure2_vector.svg'), bbox_inches='tight')
    plt.close()


def _parse_args(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--write-figures",
        action="store_true",
        help="Also write legacy diagnostic figures to --figure-dir (never figures/).",
    )
    p.add_argument(
        "--figure-dir",
        default="scratch/solver_figures",
        help="Output directory for --write-figures (default: scratch/solver_figures; refuses figures/).",
    )
    return p.parse_args(argv)


if __name__ == "__main__":
    args = _parse_args()
    fig_dir = None
    if args.write_figures:
        root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
        committed_fig_dir = os.path.realpath(os.path.join(root_dir, 'figures'))
        target = os.path.realpath(
            args.figure_dir if os.path.isabs(args.figure_dir) else os.path.join(root_dir, args.figure_dir)
        )
        if target == committed_fig_dir or target.startswith(committed_fig_dir + os.sep):
            sys.exit(
                "Error: refusing to write into committed figures/. "
                "Run scripts/generate_figures.py to rebuild publication figures."
            )
        fig_dir = target
    run_simulation(figure_dir=fig_dir)
