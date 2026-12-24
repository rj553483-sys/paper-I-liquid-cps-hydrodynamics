#!/usr/bin/env python3
"""Publication-grade figure generator for Paper I: Liquid Lithium CPS Hydrodynamics."""
import os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# Deterministic SVG output: stable element IDs across runs (matplotlib >= 3.x)
matplotlib.rcParams['svg.hashsalt'] = 'paper-I-liquid-cps-hydrodynamics'
SVG_METADATA = {'Date': None, 'Creator': None}
import numpy as np

plt.rcParams.update({
    'font.family': 'DejaVu Sans', 'font.size': 10, 'axes.titlesize': 11.5, 'axes.titleweight': 'bold',
    'axes.labelsize': 10.5, 'axes.labelweight': 'bold', 'xtick.labelsize': 9.5, 'ytick.labelsize': 9.5,
    'legend.fontsize': 8.3, 'legend.frameon': True, 'legend.framealpha': 0.94, 'legend.edgecolor': '#cbd5e1',
    'axes.grid': True, 'grid.color': '#e2e8f0', 'grid.linestyle': '--', 'grid.linewidth': 0.7,
    'axes.spines.top': False, 'figure.facecolor': 'white', 'axes.facecolor': 'white',
    'savefig.bbox': 'tight', 'savefig.pad_inches': 0.15,
})
NAVY, BLUE, TEAL, CRIMSON, AMBER, SLATE = '#0f172a', '#1d4ed8', '#0f766e', '#b91c1c', '#b45309', '#475569'

from src.utils import (
    R_P0, GAMMA_LV, THETA_DEG, K0, Q_DRYOUT_0, Q_BASELINE, K_Q,
    calc_pore_radius, calc_capillary_pressure, calc_permeability,
    calc_dryout_heat_flux, calc_safety_factor
)

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
FIG_DIR = os.path.join(ROOT, 'figures')
os.makedirs(FIG_DIR, exist_ok=True)

dpa = np.linspace(0.0, 20.0, 500)
r_p = calc_pore_radius(dpa)
p_cap = calc_capillary_pressure(r_p)
K = calc_permeability(dpa)
q_dry = calc_dryout_heat_flux(dpa)
sf = calc_safety_factor(q_dry)
dpa_parity = np.log(Q_DRYOUT_0 / Q_BASELINE) / K_Q

# FIGURE 1
fig, (ax1, ax3) = plt.subplots(1, 2, figsize=(12.4, 4.9), dpi=300)

ax1.axvspan(0, 9.8, color='#ecfdf5', alpha=0.6, zorder=0)
ax1.axvspan(9.8, 13.0, color='#fffbeb', alpha=0.7, zorder=0)
ax1.axvspan(13.0, 20.0, color='#fef2f2', alpha=0.6, zorder=0)

l1, = ax1.plot(dpa, r_p, color=NAVY, lw=2.4, label=r'Pore Radius $r_p$ ($\mu$m)')
ax1.set_xlabel('Fast-Neutron Displacement Damage (dpa)')
ax1.set_ylabel(r'Effective Pore Radius $r_p$ ($\mu$m)', color=NAVY)
ax1.tick_params(axis='y', labelcolor=NAVY)
ax1.set_xlim(0, 20)
ax1.set_ylim(13.5, 27.0)

ax2 = ax1.twinx()
ax2.spines['top'].set_visible(False)
l2, = ax2.plot(dpa, p_cap, color=CRIMSON, lw=2.4, ls='--', label=r'Capillary Head $\Delta P_{\mathrm{cap}}$ (kPa)')
ax2.set_ylabel(r'Young-Laplace Pressure $\Delta P_{\mathrm{cap}}$ (kPa)', color=CRIMSON)
ax2.tick_params(axis='y', labelcolor=CRIMSON)
ax2.set_ylim(24, 50)
ax2.grid(False)

ax1.axvline(9.8, color=AMBER, ls=':', lw=1.6)
ax1.axvline(13.0, color=CRIMSON, ls='-.', lw=1.4)
ax1.annotate('Replacement\n9.8 dpa', xy=(9.8, 17.54), xytext=(4.8, 14.8),
             fontsize=8.5, fontweight='bold', color=AMBER,
             arrowprops=dict(arrowstyle='->', color=AMBER, lw=1.2),
             bbox=dict(boxstyle='round,pad=0.25', fc='white', ec=AMBER, alpha=0.94))
ax1.text(0.4, 25.6, r'Pure Li: $\gamma_{LV}=0.350$ N/m, $\theta=15^\circ$', fontsize=8.3,
         color=SLATE, bbox=dict(boxstyle='round,pad=0.25', fc='white', ec='#cbd5e1', alpha=0.94))
ax1.legend([l1, l2], [l1.get_label(), l2.get_label()], loc='upper right', fontsize=8.2)
ax1.set_title('(a) Pore Compaction & Static Capillary Head')

ax3.plot(dpa, p_cap / p_cap[0], color=CRIMSON, lw=2.4, ls='--',
         label=r'Static Driving Head $\Delta P_{\mathrm{cap}}/\Delta P_{\mathrm{cap},0}$ (+64.4%)')
ax3.plot(dpa, K / K0, color=BLUE, lw=2.4,
         label=r'Carman-Kozeny Permeability $K/K_0$ (-69.6%)')
ax3.plot(dpa, (K / K0) * (p_cap / p_cap[0]), color=TEAL, lw=2.4, ls='-.',
         label=r'Net Darcy Flux Factor $(K\Delta P_{\mathrm{cap}})/(K_0\Delta P_{\mathrm{cap},0})$')
ax3.axhline(1.0, color=SLATE, lw=1.0, ls=':')
ax3.axvline(9.8, color=AMBER, lw=1.5, ls=':')
ax3.set_xlabel('Fast-Neutron Displacement Damage (dpa)')
ax3.set_ylabel('Normalized Ratio (Dimensionless)')
ax3.set_xlim(0, 20)
ax3.set_ylim(0.15, 1.82)
ax3.annotate('Viscous choking\ndominates over\nstatic capillary rise', xy=(14.5, 0.56), xytext=(10.8, 1.18),
             fontsize=8.4, color=TEAL, fontweight='bold',
             arrowprops=dict(arrowstyle='->', color=TEAL, lw=1.2),
             bbox=dict(boxstyle='round,pad=0.3', fc='white', ec=TEAL, alpha=0.94))
ax3.legend(loc='lower left', fontsize=8.0)
ax3.set_title('(b) Competing Hydrodynamic Transport Mechanisms')

fig.suptitle('Paper I: Fast-Neutron Pore Compaction & Permeability Collapse in Liquid Li CPS',
             fontsize=12.5, fontweight='bold', y=1.02)
plt.tight_layout()
fig.savefig(os.path.join(FIG_DIR, 'figure1_300dpi.png'), dpi=300)
fig.savefig(os.path.join(FIG_DIR, 'figure1_vector.svg'), metadata=SVG_METADATA)
plt.close(fig)

# FIGURE 2
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.4, 4.9), dpi=300)
ax1.plot(dpa, q_dry, color=NAVY, lw=2.6, label=r'Critical Dryout Flux $q^{\prime\prime}_{\mathrm{dryout}}(\mathrm{dpa})$')
ax1.axhline(Q_BASELINE, color=CRIMSON, lw=1.8, ls='--', label=r'Divertor Baseline Load ($15.0$ MW/m$^2$)')
ax1.axhline(22.5, color=AMBER, lw=1.4, ls=':', label=r'Replacement Floor ($22.5$ MW/m$^2$, SF$=1.50$)')
ax1.fill_between(dpa, q_dry, Q_BASELINE, where=(q_dry >= Q_BASELINE), color='#dbeafe', alpha=0.45, label='Thermal Margin')
ax1.fill_between(dpa, q_dry, Q_BASELINE, where=(q_dry < Q_BASELINE), color='#fee2e2', alpha=0.65, label='Dryout Regime (SF < 1)')

pts = [
    (0.0, calc_dryout_heat_flux(0.0), '0 dpa: 41.50 MW/m$^2$\n(SF = 2.77)', (1.5, 39.0)),
    (9.8, calc_dryout_heat_flux(9.8), '9.8 dpa: 22.44 MW/m$^2$\n(SF = 1.50)', (5.2, 29.0)),
    (dpa_parity, 15.0, f'{dpa_parity:.2f} dpa: Parity\n(SF = 1.00)', (11.8, 7.2))
]
for x, y, txt, xy_t in pts:
    ax1.scatter([x], [y], color=CRIMSON if x > 10 else BLUE, s=48, zorder=5)
    ax1.annotate(txt, xy=(x, y), xytext=xy_t, fontsize=8.2, fontweight='bold',
                 arrowprops=dict(arrowstyle='->', color=SLATE, lw=1.1),
                 bbox=dict(boxstyle='round,pad=0.25', fc='white', ec='#cbd5e1', alpha=0.94))

ax1.set_xlabel('Fast-Neutron Displacement Damage (dpa)')
ax1.set_ylabel(r'Heat Flux $q^{\prime\prime}$ (MW/m$^2$)')
ax1.set_xlim(0, 20)
ax1.set_ylim(4, 46)
ax1.legend(loc='upper right', fontsize=7.9)
ax1.set_title('(a) Critical Thermal Dryout Envelope')

l1, = ax2.plot(dpa, sf, color=BLUE, lw=2.5, label='Thermal Safety Factor SF')
l3 = ax2.axhline(1.50, color=AMBER, lw=1.5, ls=':', label='Engineering Replacement Limit (SF = 1.50)')
l4 = ax2.axhline(1.00, color=CRIMSON, lw=1.5, ls='--', label='Dryout Parity Limit (SF = 1.00)')
ax2.set_xlabel('Fast-Neutron Displacement Damage (dpa)')
ax2.set_ylabel(r'Safety Factor ($\mathrm{SF} = q^{\prime\prime}_{\mathrm{dryout}} / q^{\prime\prime}_{\mathrm{base}}$)', color=BLUE)
ax2.tick_params(axis='y', labelcolor=BLUE)
ax2.set_xlim(0, 20)
ax2.set_ylim(0.5, 3.05)

ax2b = ax2.twinx()
ax2b.spines['top'].set_visible(False)
l2, = ax2b.plot(dpa, K * 1e11, color=TEAL, lw=2.2, ls='-.', label=r'Permeability $K$ ($10^{-11}$ m$^2$)')
ax2b.set_ylabel(r'Permeability $K$ ($10^{-11}$ m$^2$)', color=TEAL)
ax2b.tick_params(axis='y', labelcolor=TEAL)
ax2b.set_ylim(0.2, 1.48)
ax2b.grid(False)

lines = [l1, l2, l3, l4]
ax2.legend(lines, [ln.get_label() for ln in lines], loc='upper right', fontsize=8.0)
ax2.set_title('(b) Operational Safety Margin & Hydraulic Permeability')

fig.suptitle('Paper I: Divertor Dryout Thresholds & Lifetime Replacement Window (Pure Li CPS)',
             fontsize=12.5, fontweight='bold', y=1.02)
plt.tight_layout()
fig.savefig(os.path.join(FIG_DIR, 'figure2_300dpi.png'), dpi=300)
fig.savefig(os.path.join(FIG_DIR, 'figure2_vector.svg'), metadata=SVG_METADATA)
plt.close(fig)
print("Paper I OK")
