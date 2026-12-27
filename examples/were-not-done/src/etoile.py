"""Assembly of the Étoile landmark at three viewing distances."""

from etoile_attic import crown
from etoile_vault import vault
from etoile_arch import terrace, memorial
from etoile_stone import pedestal, inscription
from etoile_banner import suspension


def monument(s, level=0):
    """0 high relief, 1 city view, 2 overhead. All levels share the masses."""
    pedestal(s, level)
    inscription(s, level)
    vault(s, level)
    crown(s, level)
    terrace(s, level)
    memorial(s, level)
    suspension(s, level)
