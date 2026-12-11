"""Chargement et transformation des données de ventes."""

from pathlib import Path  # pour typer le paramètre "path"

import pandas as pd  # manipulation de tableaux

from coffee_sales.config import RAW_DATA_PATH  # chemin par défaut du CSV


def load_sales(path: Path = RAW_DATA_PATH) -> pd.DataFrame:
    """Charge le CSV brut et renvoie une ligne par produit vendu, nettoyée."""
    df = pd.read_csv(path)  # lit le fichier CSV dans un DataFrame

    # Colle date + heure en un seul texte, puis le convertit en vraie date-heure
    df["datetime"] = pd.to_datetime(
        df["transaction_date"] + " " + df["transaction_time"],
        format="%m/%d/%y %H:%M:%S",  # format exact : mois/jour/année heure:min:sec
    )
    df["date"] = df["datetime"].dt.normalize()  # garde le jour, met l'heure à 00:00:00
    df["hour"] = df["datetime"].dt.hour  # extrait l'heure (6 à 20)
    df["weekday"] = df["datetime"].dt.dayofweek  # jour de semaine : 0 = lundi, 6 = dimanche
    df["revenue"] = df["transaction_qty"] * df["unit_price"]  # CA de la ligne = quantité x prix

    # Supprime les 2 colonnes texte devenues inutiles, et renvoie le résultat
    return df.drop(columns=["transaction_date", "transaction_time"])


def build_tickets(sales: pd.DataFrame) -> pd.DataFrame:
    """Agrège les lignes en tickets : un ticket = même magasin + même seconde."""
    return (
        sales.groupby(["store_location", "datetime"], as_index=False)  # 1 groupe par ticket
        .agg(  # calcule une valeur par groupe
            ticket_revenue=("revenue", "sum"),  # CA du ticket = somme des lignes
            n_items=("transaction_qty", "sum"),  # nb d'articles = somme des quantités
            n_lines=("transaction_id", "count"),  # nb de produits différents = nb de lignes
        )
    )


def build_daily(sales: pd.DataFrame) -> pd.DataFrame:
    """Renvoie le CA par magasin et par jour (1 ligne = 1 magasin x 1 jour)."""
    return (
        sales.groupby(["store_location", "date"], as_index=False)["revenue"]  # groupe magasin x jour
        .sum()  # additionne le CA de chaque groupe
        .sort_values(["store_location", "date"])  # trie par magasin puis par date
        .reset_index(drop=True)  # renumérote les lignes 0, 1, 2…
    )
