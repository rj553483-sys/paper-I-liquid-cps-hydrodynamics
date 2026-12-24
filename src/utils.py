"""First-principles liquid-lithium CPS hydrodynamic and Darcy-MHD dryout model.

Thermophysical properties of pure liquid lithium are computed directly from
Davison (1968), NASA TN D-4650 ("Compilation of thermophysical properties of
liquid lithium", NTRS 19680018893), valid over 460-1300 K (density, electrical
resistivity, surface tension, vapor pressure, and dynamic viscosity). The
latent heat of vaporization is obtained from the Clausius-Clapeyron slope of
Davison Eq. (9).

Porous-media permeability uses the Carman-Kozeny relation K(r_p, eps) =
eps * r_p^2 / (4 * k_K) with Carman constant k_K = 5.0. Capillary replenishment
couples Young-Laplace driving pressure, Darcy viscous drag, transverse MHD
Lorentz drag in conducting liquid lithium, and evaporative latent heat removal
over a lateral capillary feed path of half-length L_wick and wick thickness
delta_wick.

Irradiation-driven pore compaction r_p(D) is explicitly labeled as a parametric
sensitivity hypothesis (not calibrated to irradiated-CPS measurements; published
bulk tungsten neutron-cavity data such as Klimenkov et al. 2016 are at 1.6 dpa).
"""

import numpy as np

# Universal constants for Clausius-Clapeyron latent heat from Davison Eq. (9)
R_UNIVERSAL = 8.314462618      # J/(mol*K), CODATA exact
MOLAR_MASS_LI = 6.941e-3       # kg/mol, standard atomic weight of Li

# Reference operating temperature for liquid-Li divertor CPS (K)
# Consistent with README/manuscript (~750 K) and within Davison (1968) 460-1300 K range.
T_OP_K = 750.0


def calc_li_density(T_K=T_OP_K):
    """Liquid lithium density [kg/m^3], Davison (1968) NASA TN D-4650 Eq. (1).

    rho(T) = 562 - 0.100 * T  (std. dev. +/-0.7%, 453.7-1608 K).
    """
    return 562.0 - 0.100 * np.asarray(T_K, dtype=float)


def calc_li_electrical_resistivity(T_K=T_OP_K):
    """Liquid lithium electrical resistivity [Ohm*m], Davison (1968) Eq. (2).

    R_uohm_cm(T) = 2.256 + 0.06665*T - 4.255e-5*T^2 + 1.398e-8*T^3  (+/-1.7%).
    """
    T = np.asarray(T_K, dtype=float)
    r_uohm_cm = 2.256 + 0.06665 * T - 4.255e-5 * T**2 + 1.398e-8 * T**3
    return r_uohm_cm * 1.0e-8


def calc_li_electrical_conductivity(T_K=T_OP_K):
    """Liquid lithium electrical conductivity [S/m] from Davison (1968) Eq. (2)."""
    return 1.0 / calc_li_electrical_resistivity(T_K)


def calc_li_surface_tension(T_K=T_OP_K):
    """Liquid lithium surface tension [N/m], Davison (1968) NASA TN D-4650 Eq. (6).

    sigma(T) = 0.447 - 1.07e-4*T - 1.35e-8*T^2  (std. dev. +/-1.9%, 460-1300 K).
    """
    T = np.asarray(T_K, dtype=float)
    return 0.447 - 1.07e-4 * T - 1.35e-8 * T**2


def calc_li_vapor_pressure(T_K=T_OP_K):
    """Liquid lithium vapor pressure [Pa], Davison (1968) Eq. (9).

    log10(P [N/m^2]) = 10.015 - 8064.5 / T.
    """
    T = np.asarray(T_K, dtype=float)
    return 10.0 ** (10.015 - 8064.5 / T)


def calc_li_latent_heat_vaporization():
    """Specific latent heat of vaporization h_fg [J/kg] via Clausius-Clapeyron
    from Davison (1968) Eq. (9): d(ln P)/d(1/T) = -ln(10) * 8064.5 K.
    """
    return float(np.log(10.0) * 8064.5 * R_UNIVERSAL / MOLAR_MASS_LI)


def calc_li_viscosity(T_K=T_OP_K):
    """Liquid lithium dynamic viscosity [Pa*s], Davison (1968) Eq. (10).

    log10(mu [N*s/m^2]) = -3.080 + 57.63/T - 5.172e-4*T.
    """
    T = np.asarray(T_K, dtype=float)
    return 10.0 ** (-3.080 + 57.63 / T - 5.172e-4 * T)


# Evaluated reference liquid-Li properties at T_OP_K = 750.0 K (Davison 1968)
RHO_LI = float(calc_li_density(T_OP_K))                     # 487.00 kg/m^3
MU_LI = float(calc_li_viscosity(T_OP_K))                    # 4.064e-4 Pa*s
GAMMA_LV = float(calc_li_surface_tension(T_OP_K))           # 0.35916 N/m at 750.0 K
SIGMA_E_LI = float(calc_li_electrical_conductivity(T_OP_K)) # 2.923e6 S/m
H_FG_LI = calc_li_latent_heat_vaporization()                # 22.244e6 J/kg

# Porous tungsten CPS reference geometry & assumed wetting / compaction parameters
R_P0 = 25.0                # Pristine effective pore radius (um); diameter 50 um (<50 um Rindt guideline)
R_P_20 = 15.2              # Parametric sensitivity hypothesis: pore radius at 20 dpa (um)
BETA_R = 0.12              # Parametric sensitivity hypothesis: compaction saturation rate (dpa^-1)
EPS_0 = 0.40               # Pristine sintered W-CPS open porosity (dimensionless)
KOZENY_CARMAN_K = 5.0      # Classic Carman constant k_K for fibrous/granular porous media
THETA_DEG = 15.0           # Assumed Li-on-W wetting contact angle at 750 K (degrees)
THETA_RAD = float(np.radians(THETA_DEG))

DELTA_WICK_M = 2.0e-3      # Porous W-CPS wick thickness (m); comparable to Rindt (2021) 1.9 mm armor
L_WICK_M = 15.0e-3         # Lateral capillary feed half-length from supply channel (m); 30 mm tile width
B_PERP_T = 5.0             # Transverse divertor magnetic field (T)
Q_BASELINE = 15.00         # Divertor operational steady-state baseline heat flux (MW/m^2)

# Pristine Kozeny-Carman permeability K0 = EPS_0 * R_P0^2 / (4 * k_K) = 1.25e-11 m^2
K0 = float(EPS_0 * (R_P0 * 1.0e-6) ** 2 / (4.0 * KOZENY_CARMAN_K))


def calc_pore_radius(dpa, beta_r=BETA_R, r_p0=R_P0, r_p_20=R_P_20):
    """Parametric pore-compaction sensitivity hypothesis r_p(D) [um].

    NOTE: This saturating exponential is an explicit sensitivity hypothesis,
    not an empirical fit to irradiated-CPS pore measurements.
    """
    d = np.asarray(dpa, dtype=float)
    return r_p0 - (r_p0 - r_p_20) * (1.0 - np.exp(-beta_r * d)) / (1.0 - np.exp(-beta_r * 20.0))


def calc_porosity(r_p_um, r_p0_um=R_P0, eps_0=EPS_0):
    """Fixed-pitch pore-closure porosity eps(r_p) = eps_0 * (r_p / r_p0)^2."""
    r = np.asarray(r_p_um, dtype=float)
    return eps_0 * (r / r_p0_um) ** 2


def calc_permeability_kozeny_carman(r_p_um, eps, k_K=KOZENY_CARMAN_K):
    """Kozeny-Carman permeability K(r_p, eps) = eps * r_p^2 / (4 * k_K) [m^2].

    Uses hydraulic radius r_h = r_p / 2 for cylindrical capillaries, giving
    K = eps * r_h^2 / k_K = eps * r_p^2 / (4 * k_K).
    """
    r_m = np.asarray(r_p_um, dtype=float) * 1.0e-6
    return np.asarray(eps, dtype=float) * (r_m ** 2) / (4.0 * k_K)


def calc_permeability(dpa, beta_r=BETA_R):
    """Kozeny-Carman permeability K(D) [m^2] coupled to parametric r_p(D) and eps(D)."""
    r_p = calc_pore_radius(dpa, beta_r=beta_r)
    eps = calc_porosity(r_p)
    return calc_permeability_kozeny_carman(r_p, eps)


def calc_capillary_pressure(r_p_um, T_K=T_OP_K, theta_deg=THETA_DEG):
    """Young-Laplace capillary retention pressure Delta_P_cap [kPa]."""
    gamma = calc_li_surface_tension(T_K)
    theta_rad = np.radians(theta_deg)
    return (2.0 * gamma * np.cos(theta_rad)) / (np.asarray(r_p_um, dtype=float) * 1.0e-6) / 1000.0


def calc_pore_hartmann(r_p_um, B_perp_T=B_PERP_T, T_K=T_OP_K):
    """Pore-scale Hartmann number Ha_p = B_perp * r_p * sqrt(sigma_e / mu)."""
    r_m = np.asarray(r_p_um, dtype=float) * 1.0e-6
    sig_e = calc_li_electrical_conductivity(T_K)
    mu = calc_li_viscosity(T_K)
    return B_perp_T * r_m * np.sqrt(sig_e / mu)


def calc_mhd_pressure_drop(
    r_p_um,
    eps,
    B_perp_T=B_PERP_T,
    T_K=T_OP_K,
    theta_deg=THETA_DEG,
    k_K=KOZENY_CARMAN_K,
):
    """Self-consistent transverse MHD pressure drop Delta_P_mhd [kPa] in Darcy-MHD balance.

    From (mu/K)*u + (sigma_e*B_perp^2/eps)*u = Delta_P_cap / L_eff:
        Ha_K^2 = K * sigma_e * B_perp^2 / (mu * eps)
        Delta_P_mhd = Delta_P_cap * Ha_K^2 / (1 + Ha_K^2)
    """
    K = calc_permeability_kozeny_carman(r_p_um, eps, k_K=k_K)
    dp_cap_kPa = calc_capillary_pressure(r_p_um, T_K=T_K, theta_deg=theta_deg)
    sig_e = calc_li_electrical_conductivity(T_K)
    mu = calc_li_viscosity(T_K)
    ha_k_sq = K * sig_e * (B_perp_T ** 2) / (mu * np.asarray(eps, dtype=float))
    return dp_cap_kPa * (ha_k_sq / (1.0 + ha_k_sq))


def calc_darcy_dryout_heat_flux(
    r_p_um,
    eps,
    delta_wick_m=DELTA_WICK_M,
    L_wick_m=L_WICK_M,
    B_perp_T=B_PERP_T,
    T_K=T_OP_K,
    theta_deg=THETA_DEG,
    k_K=KOZENY_CARMAN_K,
):
    """First-principles Darcy capillary-replenishment + MHD + latent-heat dryout flux [MW/m^2].

    For lateral wicking through a porous CPS of thickness delta_wick_m feeding
    uniform surface evaporation over half-length L_wick_m (effective flow path
    L_eff = L_wick_m / 2, flow-to-heated area ratio delta_wick_m / L_wick_m):

        q''_dryout = (delta_wick / L_wick) * rho_Li * h_fg * (K / mu_Li)
                     * (Delta_P_cap - Delta_P_mhd) / (L_wick / 2)
    """
    rho = calc_li_density(T_K)
    mu = calc_li_viscosity(T_K)
    h_fg = calc_li_latent_heat_vaporization()
    K = calc_permeability_kozeny_carman(r_p_um, eps, k_K=k_K)
    dp_cap_Pa = calc_capillary_pressure(r_p_um, T_K=T_K, theta_deg=theta_deg) * 1000.0
    dp_mhd_Pa = calc_mhd_pressure_drop(
        r_p_um, eps, B_perp_T=B_perp_T, T_K=T_K, theta_deg=theta_deg, k_K=k_K
    ) * 1000.0
    L_eff = 0.5 * L_wick_m
    u_darcy = (K / mu) * (dp_cap_Pa - dp_mhd_Pa) / L_eff
    q_W_m2 = (delta_wick_m / L_wick_m) * rho * h_fg * u_darcy
    return q_W_m2 / 1.0e6


def calc_dryout_heat_flux(
    dpa,
    delta_wick_m=DELTA_WICK_M,
    L_wick_m=L_WICK_M,
    B_perp_T=B_PERP_T,
    T_K=T_OP_K,
    theta_deg=THETA_DEG,
    beta_r=BETA_R,
):
    """Critical dryout heat flux q''_dryout(D) [MW/m^2] from coupled Darcy-MHD-vaporization balance."""
    r_p = calc_pore_radius(dpa, beta_r=beta_r)
    eps = calc_porosity(r_p)
    return calc_darcy_dryout_heat_flux(
        r_p,
        eps,
        delta_wick_m=delta_wick_m,
        L_wick_m=L_wick_m,
        B_perp_T=B_perp_T,
        T_K=T_K,
        theta_deg=theta_deg,
    )


def calc_safety_factor(q_dryout, q_baseline=Q_BASELINE):
    """Operational dryout safety factor SF = q''_dryout / q''_baseline."""
    return np.asarray(q_dryout, dtype=float) / q_baseline


def find_dpa_for_safety_factor(target_sf, dpa_min=0.0, dpa_max=20.0, tol=1e-10, **kwargs):
    """Exact bisection root-finder for the dpa where SF(dpa) == target_sf."""
    f = lambda d: float(calc_safety_factor(calc_dryout_heat_flux(d, **kwargs))) - target_sf
    flo, fhi = f(dpa_min), f(dpa_max)
    if flo * fhi > 0.0:
        return None
    lo, hi = float(dpa_min), float(dpa_max)
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        fmid = f(mid)
        if abs(fmid) < tol or (hi - lo) < tol:
            return mid
        if flo * fmid <= 0.0:
            hi, fhi = mid, fmid
        else:
            lo, flo = mid, fmid
    return 0.5 * (lo + hi)
