"""Independent, non-actuating reference calculations for SW_Station.

These functions are calculation primitives only. They do not select crop recipes,
validate chemical compatibility, calibrate hardware, or authorize pump operation.
All concentration and mass units are explicit in function names and arguments.
"""

from __future__ import annotations

import math
from collections.abc import Mapping


def _finite_number(name: str, value: float) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a finite number")
    result = float(value)
    if not math.isfinite(result):
        raise ValueError(f"{name} must be a finite number")
    return result


def _validate_element_percent(element_percent: float) -> float:
    percent = _finite_number("element_percent", element_percent)
    if not 0.0 < percent <= 100.0:
        raise ValueError("element_percent must be in (0, 100]")
    return percent


def element_concentration_mg_l(
    fertilizer_dose_g_l: float,
    element_percent: float,
) -> float:
    """Return elemental concentration from fertilizer dose.

    Assumptions:
    - fertilizer_dose_g_l is grams of product per litre of final solution;
    - element_percent is the product label's mass percent for the element;
    - product purity, hydrate form, and label-basis corrections are handled
      before calling this function.

    Equation: mg/L = (g/L) * 1000 mg/g * (percent / 100)
             = (g/L) * percent * 10.
    """
    dose = _finite_number("fertilizer_dose_g_l", fertilizer_dose_g_l)
    percent = _validate_element_percent(element_percent)
    if dose < 0.0:
        raise ValueError("fertilizer_dose_g_l must be >= 0")
    return dose * percent * 10.0


def fertilizer_dose_g_l_for_element_increment(
    target_increment_mg_l: float,
    element_percent: float,
) -> float:
    """Return product dose in g/L for an elemental concentration increment.

    The target is an increment above the current solution concentration, not
    an absolute target that ignores source water or existing nutrients.
    """
    target = _finite_number("target_increment_mg_l", target_increment_mg_l)
    percent = _validate_element_percent(element_percent)
    if target < 0.0:
        raise ValueError("target_increment_mg_l must be >= 0")
    return target / (percent * 10.0)


def fertilizer_mass_g_for_element_increment(
    target_increment_mg_l: float,
    solution_volume_l: float,
    element_percent: float,
) -> float:
    """Return total fertilizer product mass in grams for a solution volume.

    This is total mass in grams, not g/L. It is the dose-g/L result multiplied
    by solution_volume_l.
    """
    volume = _finite_number("solution_volume_l", solution_volume_l)
    if volume <= 0.0:
        raise ValueError("solution_volume_l must be > 0")
    dose_g_l = fertilizer_dose_g_l_for_element_increment(
        target_increment_mg_l,
        element_percent,
    )
    return dose_g_l * volume


def conductivity_mS_cm_dilute(
    ion_molarity_mol_l: Mapping[str, float],
    limiting_molar_conductivity_s_cm2_mol: Mapping[str, float],
) -> float:
    """Estimate ideal dilute-solution conductivity in mS/cm.

    Equation under the declared units:
        kappa_mS_cm ~= sum(lambda_i * c_i)

    lambda_i is in S*cm^2/mol and c_i is in mol/L. This is a limiting/dilute
    approximation. It ignores finite-concentration ion interactions, activity,
    ion pairing, temperature dependence of lambda, and electrode-cell effects.
    It is not a substitute for the calibrated SEN0244 measurement and must not
    be used directly as an actuator-control value.
    """
    if not isinstance(ion_molarity_mol_l, Mapping):
        raise ValueError("ion_molarity_mol_l must be a mapping")
    if not isinstance(limiting_molar_conductivity_s_cm2_mol, Mapping):
        raise ValueError("limiting_molar_conductivity_s_cm2_mol must be a mapping")

    total = 0.0
    for ion, concentration in ion_molarity_mol_l.items():
        c = _finite_number(f"ion_molarity_mol_l[{ion}]", concentration)
        if c < 0.0:
            raise ValueError(f"ion molarity for {ion} must be >= 0")
        if ion not in limiting_molar_conductivity_s_cm2_mol:
            raise ValueError(f"missing molar conductivity for ion {ion}")
        lam = _finite_number(
            f"limiting_molar_conductivity_s_cm2_mol[{ion}]",
            limiting_molar_conductivity_s_cm2_mol[ion],
        )
        if lam < 0.0:
            raise ValueError(f"molar conductivity for {ion} must be >= 0")
        total += lam * c

    return total


def ionic_charge_balance_meq_l(
    ion_molarity_mol_l: Mapping[str, float],
    ion_charges: Mapping[str, int],
) -> dict[str, float | None]:
    """Return cation/anion charge totals and imbalance percentage.

    The function checks only formal charge balance for the supplied species.
    It does not prove that the species list is complete or that a recipe is
    chemically stable. Missing charge metadata is rejected rather than ignored.
    """
    if not isinstance(ion_molarity_mol_l, Mapping):
        raise ValueError("ion_molarity_mol_l must be a mapping")
    if not isinstance(ion_charges, Mapping):
        raise ValueError("ion_charges must be a mapping")

    cations = 0.0
    anions = 0.0

    for ion, concentration in ion_molarity_mol_l.items():
        c = _finite_number(f"ion_molarity_mol_l[{ion}]", concentration)
        if c < 0.0:
            raise ValueError(f"ion molarity for {ion} must be >= 0")
        if ion not in ion_charges:
            raise ValueError(f"missing charge for ion {ion}")

        charge = ion_charges[ion]
        if isinstance(charge, bool) or not isinstance(charge, int) or charge == 0:
            raise ValueError(f"charge for {ion} must be a non-zero integer")

        meq_l = c * abs(charge) * 1000.0
        if charge > 0:
            cations += meq_l
        else:
            anions += meq_l

    total = (cations + anions) / 2.0
    imbalance = abs(cations - anions) / total * 100.0 if total > 0.0 else None

    return {
        "cations_meq_l": cations,
        "anions_meq_l": anions,
        "difference_meq_l": abs(cations - anions),
        "imbalance_percent": imbalance,
    }
