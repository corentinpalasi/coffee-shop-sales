"""Création des variables explicatives (features) pour la prévision du CA."""

import pandas as pd  # manipulation de tableaux

TARGET = "revenue"  # la variable qu'on cherche à prédire : le CA du jour
CATEGORICAL = ["store_location", "weekday"]  # variables catégorielles (à encoder en 0/1)
FEATURES = ["store_location", "weekday", "day_index", "lag_7", "rolling_mean_7"]  # entrées du modèle


def add_time_features(daily: pd.DataFrame) -> pd.DataFrame:
    """Ajoute les features temporelles à un tableau magasin x jour.

    Toutes les features n'utilisent QUE le passé -> pas de fuite de données.
    """
    df = daily.copy()  # copie : on ne modifie jamais le tableau reçu en paramètre
    df["weekday"] = df["date"].dt.dayofweek  # jour de semaine : 0 = lundi
    df["day_index"] = (df["date"] - df["date"].min()).dt.days  # nb de jours depuis le début = tendance

    by_store = df.groupby("store_location")["revenue"]  # regroupe par magasin (calculs séparés)
    df["lag_7"] = by_store.shift(7)  # CA du même magasin 7 jours avant
    # moyenne des 7 jours PRÉCÉDENTS : shift(1) exclut le jour même (sinon fuite de données)
    df["rolling_mean_7"] = by_store.transform(lambda s: s.shift(1).rolling(7).mean())

    return df.dropna().reset_index(drop=True)  # retire les 7 premiers jours (pas d'historique)
