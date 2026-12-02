import pytest

CANONICAL_17_LGUS = {
    "Caloocan", "Las Piñas", "Makati", "Malabon", "Mandaluyong",
    "Manila", "Marikina", "Muntinlupa", "Navotas", "Parañaque",
    "Pasay", "Pasig", "Quezon City", "San Juan", "Taguig",
    "Valenzuela", "Pateros",
}


@pytest.mark.skip(reason="Waiting for Member 2's src/step2_lgu.py")
def test_step2_row_count_and_lgu_parity():
    """Verify Batangas outliers removed (728 rows) and all lgu values match the 17 NCR LGUs."""
    pass


@pytest.mark.skip(reason="Waiting for Member 2's src/step2_lgu.py")
def test_step2_imputation_method_provenance():
    """Verify lgu_method tracks original, addr_full, spatial, or nearest with zero nulls."""
    pass