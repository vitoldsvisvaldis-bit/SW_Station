"""Unit tests for the independent SW_Station reference calculations."""

import unittest

from tools.cea_reference_math import (
    conductivity_mS_cm_dilute,
    element_concentration_mg_l,
    fertilizer_dose_g_l_for_element_increment,
    fertilizer_mass_g_for_element_increment,
    ionic_charge_balance_meq_l,
)


class TestElementMassBalance(unittest.TestCase):
    def test_forward_element_concentration(self):
        # 0.8 g/L product at 13.7 wt% N -> 109.6 mg/L N.
        self.assertAlmostEqual(
            element_concentration_mg_l(0.8, 13.7),
            109.6,
            places=8,
        )

    def test_reverse_dose_is_g_per_l(self):
        dose_g_l = fertilizer_dose_g_l_for_element_increment(150.0, 13.7)
        self.assertAlmostEqual(dose_g_l, 150.0 / 137.0, places=10)
        self.assertAlmostEqual(
            element_concentration_mg_l(dose_g_l, 13.7),
            150.0,
            places=8,
        )

    def test_total_mass_scales_with_solution_volume(self):
        mass_g = fertilizer_mass_g_for_element_increment(150.0, 10.0, 13.7)
        self.assertAlmostEqual(mass_g, 10.0 * 150.0 / 137.0, places=9)
        self.assertAlmostEqual(
            mass_g / 10.0,
            fertilizer_dose_g_l_for_element_increment(150.0, 13.7),
            places=10,
        )

    def test_invalid_mass_inputs_are_rejected(self):
        with self.assertRaises(ValueError):
            element_concentration_mg_l(-0.1, 13.7)
        with self.assertRaises(ValueError):
            fertilizer_dose_g_l_for_element_increment(100.0, 0.0)
        with self.assertRaises(ValueError):
            fertilizer_mass_g_for_element_increment(100.0, 0.0, 13.7)


class TestIonicCalculations(unittest.TestCase):
    def test_dilute_kno3_conductivity_reference_vector(self):
        # Illustrative limiting-conductivity calculation, not measured EC.
        lambdas = {"K+": 73.5, "NO3-": 71.4}
        molarity = {"K+": 0.00988, "NO3-": 0.00988}
        result = conductivity_mS_cm_dilute(molarity, lambdas)
        self.assertAlmostEqual(result, 1.431612, places=6)

    def test_charge_balance(self):
        result = ionic_charge_balance_meq_l(
            {"K+": 0.010, "Ca2+": 0.005, "NO3-": 0.020},
            {"K+": 1, "Ca2+": 2, "NO3-": -1},
        )
        self.assertAlmostEqual(result["cations_meq_l"], 20.0, places=8)
        self.assertAlmostEqual(result["anions_meq_l"], 20.0, places=8)
        self.assertAlmostEqual(result["imbalance_percent"], 0.0, places=8)

    def test_missing_ion_metadata_is_rejected(self):
        with self.assertRaises(ValueError):
            conductivity_mS_cm_dilute({"K+": 0.01}, {})
        with self.assertRaises(ValueError):
            ionic_charge_balance_meq_l({"K+": 0.01}, {})


if __name__ == "__main__":
    unittest.main()
