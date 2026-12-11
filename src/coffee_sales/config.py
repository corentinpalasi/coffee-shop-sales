"""Constantes du projet : chemins et couleurs."""

from pathlib import Path  # Path = objet "chemin de fichier" (plus sûr que du texte)

# __file__ = chemin de CE fichier (config.py)
# .resolve() = le transforme en chemin absolu (depuis la racine du disque)
# .parents[2] = remonte de 3 niveaux : config.py -> coffee_sales/ -> src/ -> racine du projet

PROJECT_ROOT = Path(__file__).resolve().parents[2]

# L'opérateur / colle des morceaux de chemin : racine/data/raw/fichier.csv
RAW_DATA_PATH = PROJECT_ROOT / "data" / "raw" / "Coffee Shop Sales.csv"

# Un magasin = une couleur, partout (notebook, dashboard, slides)
STORE_COLORS = {
    "Astoria": "#2a78d6",
    "Hell's Kitchen": "#eb6834",
    "Lower Manhattan": "#1baf7a",
}
