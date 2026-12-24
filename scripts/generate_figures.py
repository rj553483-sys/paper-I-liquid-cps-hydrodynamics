#!/usr/bin/env python3
"""Publication-grade deterministic figure generator for Paper I: Liquid Lithium CPS Hydrodynamics."""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

# Deterministic SVG output: stable element IDs across runs (matplotlib >= 3.x)
matplotlib.rcParams['svg.hashsalt'] = 'paper-I-liquid-cps-hydrodynamics'
SVG_METADATA = {'Date': None, 'Creator': None}

plt.rcParams.update({
    'font.family': 'DejaVu Sans', 'font.size': 10, 'axes.titlesize': 11.5, 'axes.titleweight': 'bold',
    'axes.labelsize': 10.5, 'axes.labelweight': 'bold', 'xtick.labelsize': 9.5, 'ytick.labelsize': 9.5,
    'legend.fontsize': 8.2, 'legend.frameon': True, 'legend.framealpha': 0.94, 'legend.edgecolor': '#cbd5e1',
    'axes.grid': True, 'grid.color': '#e2e8f0', 'grid.linestyle': '--', 'grid.linewidth': 0.7,
    'axes.spines.top': False, 'figure.facecolor': 'white', 'axes.facecolor': 'white',
    'savefig.bbox': 'tight', 'savefig.pad_inches': 0.15,
})
NAVY, BLUE, TEAL, CRIMSON, AMBER, SLATE = '#0f172a', '#1d4ed8', '#0f766e', '#b91c1c', '#b45309', '#475569'

from src.utils import (
    T_OP_K, GAMMA_LV, THETA_DEG, K0, Q_BASELINE, B_PERP_T, DELTA_WICK_M, L_WICK_M,
    calc_pore_radius, calc_porosity, calc_capillary_pressure, calc_mhd_pressure_drop,
    calc_permeability, calc_darcy_dryout_heat_flux, calc_dryout_heat_flux,
    calc_safety_factor, find_dpa_for_safety_factor,
)

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
FIG_DIR = os.path.join(ROOT, 'figures')
os.makedirs(FIG_DIR, exist_ok=True)

dpa = np.linspace(0.0, 20.0, 500)
r_p = calc_pore_radius(dpa)
eps = calc_porosity(r_p)
p_cap = calc_capillary_pressure(r_p)
p_mhd = calc_mhd_pressure_drop(r_p, eps)
K = calc_permeability(dpa)
q_dry = calc_dryout_heat_flux(dpa)
sf = calc_safety_factor(q_dry)
dpa_sf15 = find_dpa_for_safety_factor(1.50)
dpa_parity = find_dpa_for_safety_factor(1.00)

# ==============================================================================
# FIGURE 1: Pore Compaction, Capillary vs. MHD Pressure, and Normalized Scaling
# ==============================================================================
fig, (ax1, ax3) = plt.subplots(1, 2, figsize=(12.6, 4.9), dpi=300)

ax1.axvspan(0, dpa_sf15, color='#ecfdf5', alpha=0.65, zorder=0)
ax1.axvspan(dpa_sf15, dpa_parity, color='#fffbeb', alpha=0.70, zorder=0)
ax1.axvspan(dpa_parity, 20.0, color='#fef2f2', alpha=0.60, zorder=0)

l1, = ax1.plot(dpa, r_p, color=NAVY, lw=2.4, label=r'Pore Radius $r_p$ ($\mu$m, hypothesis)')
ax1.set_xlabel('Fast-Neutron Displacement Damage (dpa)')
ax1.set_ylabel(r'Effective Pore Radius $r_p$ ($\mu$m)', color=NAVY)
ax1.tick_params(axis='y', labelcolor=NAVY)
ax1.set_xlim(0, 20)
ax1.set_ylim(13.5, 27.0)

ax2 = ax1.twinx()
ax2.spines['top'].set_visible(False)
l2, = ax2.plot(dpa, p_cap, color=CRIMSON, lw=2.3, ls='--', label=r'Capillary Head $\Delta P_{\mathrm{cap}}$ (kPa)')
l3, = ax2.plot(dpa, p_mhd, color=AMBER, lw=2.0, ls=':', label=r'MHD Drag $\Delta P_{\mathrm{mhd}}$ (kPa, 5 T)')
ax2.set_ylabel(r'Pressure Scale $\Delta P$ (kPa)', color=CRIMSON)
ax2.tick_params(axis='y', labelcolor=CRIMSON)
ax2.set_ylim(18, 52)
ax2.grid(False)

ax1.axvline(dpa_sf15, color=AMBER, ls=':', lw=1.5)
ax1.axvline(dpa_parity, color=CRIMSON, ls='-.', lw=1.4)
ax1.annotate(f'SF = 1.00 Parity\n{dpa_parity:.2f} dpa', xy=(dpa_parity, float(calc_pore_radius(dpa_parity))),
             xytext=(11.8, 22.8), fontsize=8.3, fontweight='bold', color=CRIMSON,
             arrowprops=dict(arrowstyle='->', color=CRIMSON, lw=1.2),
             bbox=dict(boxstyle='round,pad=0.25', fc='white', ec=CRIMSON, alpha=0.94))
ax1.text(0.4, 14.1,
         rf'Li @ {T_OP_K:.0f} K (Davison 1968): $\gamma_{{LV}}$={GAMMA_LV:.4f} N/m, $\theta$={THETA_DEG:.0f}$^\circ$',
         fontsize=8.0, color=SLATE,
         bbox=dict(boxstyle='round,pad=0.25', fc='white', ec='#cbd5e1', alpha=0.94))
ax1.legend([l1, l2, l3], [l1.get_label(), l2.get_label(), l3.get_label()], loc='upper right', fontsize=7.9)
ax1.set_title('(a) Parametric Pore Compaction & Pressure Balance')

ax3.plot(dpa, p_cap / p_cap[0], color=CRIMSON, lw=2.3, ls='--',
         label=rf'Static Capillary Head $\Delta P_{{\mathrm{{cap}}}}/\Delta P_{{\mathrm{{cap}},0}}$ (+{(p_cap[-1]/p_cap[0]-1)*100:.1f}%)')
ax3.plot(dpa, K / K0, color=BLUE, lw=2.3,
         label=rf'Kozeny-Carman Permeability $K/K_0$ ({(K[-1]/K0-1)*100:.1f}%)')
ax3.plot(dpa, q_dry / q_dry[0], color=TEAL, lw=2.5, ls='-.',
         label=rf"Darcy-MHD Dryout Ratio $q''/q''_0$ ({(q_dry[-1]/q_dry[0]-1)*100:.1f}%)")
ax3.axhline(1.0, color=SLATE, lw=1.0, ls=':')
ax3.axvline(dpa_sf15, color=AMBER, lw=1.5, ls=':')
ax3.axvline(dpa_parity, color=CRIMSON, lw=1.4, ls='-.')
ax3.set_xlabel('Fast-Neutron Displacement Damage (dpa)')
ax3.set_ylabel('Normalized Ratio Relative to Pristine (0 dpa)')
ax3.set_xlim(0, 20)
ax3.set_ylim(0.0, 1.80)
ax3.legend(loc='upper left', fontsize=8.0)
ax3.set_title('(b) Permeability Collapse vs. Capillary Gain')

fig.tight_layout(w_pad=2.4)
fig.savefig(os.path.join(FIG_DIR, 'figure1_vector.svg'), metadata=SVG_METADATA)
plt.close(fig)

# ==============================================================================
# FIGURE 2: Darcy-MHD Dryout Margin & Direct COMPASS Li CPS Validation
# ==============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.6, 4.9), dpi=300)

ax1.axvspan(0, dpa_sf15, color='#ecfdf5', alpha=0.65, zorder=0)
ax1.axvspan(dpa_sf15, dpa_parity, color='#fffbeb', alpha=0.70, zorder=0)
ax1.axvspan(dpa_parity, 20.0, color='#fef2f2', alpha=0.60, zorder=0)

ax1.plot(dpa, q_dry, color=NAVY, lw=2.6,
         label=rf'Darcy-MHD Li W-CPS ($\delta$={DELTA_WICK_M*1e3:.0f} mm, $L$={L_WICK_M*1e3:.0f} mm, $B$={B_PERP_T:.0f} T)')
ax1.axhline(Q_BASELINE, color=CRIMSON, lw=1.6, ls='--', label=f'Baseline Load ({Q_BASELINE:.1f} MW/m$^2$, SF = 1.0)')
ax1.axhline(1.5 * Q_BASELINE, color=AMBER, lw=1.5, ls=':', label='Replacement Floor (22.5 MW/m$^2$, SF = 1.5)')
ax1.axhline(26.5, color=TEAL, lw=1.2, ls='-.', alpha=0.85, label='EU-DEMO Sn Design Limit (26.5 MW/m$^2$, Rindt 2021)')
ax1.axhspan(16.0, 18.0, color='#f97316', alpha=0.14, label='COMPASS Li Damaged Band (16-18 MW/m$^2$, Dejarnac 2020)')

ax1.scatter([0.0, dpa_sf15, dpa_parity, 20.0],
            [q_dry[0], 1.5 * Q_BASELINE, Q_BASELINE, q_dry[-1]],
            color=[TEAL, AMBER, CRIMSON, NAVY], s=42, zorder=5)
ax1.annotate(f'Pristine: {q_dry[0]:.2f} MW/m$^2$', xy=(0.0, q_dry[0]), xytext=(2.8, 24.4),
             fontsize=8.1, fontweight='bold', color=TEAL,
             arrowprops=dict(arrowstyle='->', color=TEAL, lw=1.1))
ax1.annotate(f'Parity (SF=1.0): {dpa_parity:.2f} dpa', xy=(dpa_parity, Q_BASELINE), xytext=(11.5, 11.0),
             fontsize=8.1, fontweight='bold', color=CRIMSON,
             arrowprops=dict(arrowstyle='->', color=CRIMSON, lw=1.1),
             bbox=dict(boxstyle='round,pad=0.25', fc='white', ec=CRIMSON, alpha=0.94))

ax1.set_xlabel('Fast-Neutron Displacement Damage (dpa)')
ax1.set_ylabel(r"Critical Dryout Heat Flux $q''_{\mathrm{dryout}}$ (MW/m$^2$)")
ax1.set_xlim(0, 20)
ax1.set_ylim(8, 30)
ax1.legend(loc='upper right', fontsize=7.5)
ax1.set_title('(a) W-CPS Darcy-MHD Dryout Limit vs. Peer Bounds')

# Panel (b): Direct validation against COMPASS Li CPS (Dejarnac 2020)
L_mm = np.linspace(22.5, 45.0, 200)
q_compass = calc_darcy_dryout_heat_flux(
    r_p_um=75.0, eps=0.60, delta_wick_m=1.0e-3, L_wick_m=L_mm * 1.0e-3, B_perp_T=1.4, T_K=723.0
)
ax2.plot(L_mm, q_compass, color=BLUE, lw=2.5,
         label=r'Darcy-MHD Model ($r_p=75\ \mu$m, $\varepsilon=0.60$, $\delta=1$ mm, $B_t=1.4$ T)')
ax2.axhspan(16.0, 18.0, color='#f97316', alpha=0.22, label='COMPASS Li Damaged (16-18 MW/m$^2$, Dejarnac 2020)')
ax2.axhline(12.0, color=TEAL, lw=1.6, ls='--', label='COMPASS Li Undamaged (12 MW/m$^2$, Dejarnac 2020)')
ax2.axvline(32.0, color=SLATE, lw=1.2, ls=':')
ax2.annotate('30-35 mm feed path\nbrackets 13.6-18.4 MW/m$^2$', xy=(32.0, 16.21), xytext=(33.5, 23.0),
             fontsize=8.2, fontweight='bold', color=NAVY,
             arrowprops=dict(arrowstyle='->', color=NAVY, lw=1.1),
             bbox=dict(boxstyle='round,pad=0.25', fc='white', ec='#cbd5e1', alpha=0.94))
ax2.set_xlabel(r'Lateral Capillary Feed Length $L_{\mathrm{wick}}$ on 45 mm Module (mm)')
ax2.set_ylabel(r"Predicted Dryout Heat Flux $q''_{\mathrm{dryout}}$ (MW/m$^2$)")
ax2.set_xlim(22.5, 45.0)
ax2.set_ylim(6, 35)
ax2.legend(loc='upper right', fontsize=7.6)
ax2.set_title('(b) Direct Validation vs. COMPASS Li CPS (Dejarnac 2020)')

fig.tight_layout(w_pad=2.4)
fig.savefig(os.path.join(FIG_DIR, 'figure2_vector.svg'), metadata=SVG_METADATA)
plt.close(fig)
print("Generated deterministic vector figures successfully.")
