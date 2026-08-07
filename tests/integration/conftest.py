"""Active le jeu de données de test pour toute la couche intégration."""
import pytest


@pytest.fixture(autouse=True)
def _use_test_data(setup_data):
    """Branchement autouse : chaque test d'intégration part d'un état propre."""
    pass
