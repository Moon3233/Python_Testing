"""Active le jeu de données de test pour toute la couche fonctionnelle."""
import pytest


@pytest.fixture(autouse=True)
def _use_test_data(setup_data):
    """Branchement autouse : chaque parcours fonctionnel part d'un état propre."""
    pass
