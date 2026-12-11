"""Modèles de prévision et validation walk-forward."""

import pandas as pd  # manipulation de tableaux
from sklearn.compose import ColumnTransformer  # applique un traitement à certaines colonnes
from sklearn.metrics import mean_absolute_error  # erreur moyenne absolue
from sklearn.pipeline import Pipeline  # enchaîne preprocessing + modèle
from sklearn.preprocessing import OneHotEncoder  # transforme une catégorie en colonnes 0/1

from coffee_sales.features import CATEGORICAL, FEATURES, TARGET  # nos constantes


def make_model(estimator) -> Pipeline:
    """Construit un pipeline : one-hot des catégorielles, puis le modèle donné."""
    preprocess = ColumnTransformer(
        [("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL)],  # encode magasin et jour
        remainder="passthrough",  # les colonnes numériques passent sans transformation
    )
    return Pipeline([("prep", preprocess), ("model", estimator)])  # étape 1 puis étape 2


def walk_forward(daily: pd.DataFrame, models: dict, test_months: list[str]) -> pd.DataFrame:
    """Teste chaque modèle mois par mois, en ne s'entraînant que sur le passé.

    Renvoie un tableau : une ligne par modèle, une colonne par mois testé + la moyenne.
    """
    rows = []  # liste vide qui va recevoir un résultat par (mois, modèle)

    for month in test_months:  # pour chaque mois de test…
        start = pd.Timestamp(f"{month}-01")  # 1er jour du mois
        end = start + pd.offsets.MonthBegin(1)  # 1er jour du mois suivant
        train = daily[daily["date"] < start]  # entraînement : tout ce qui est AVANT
        test = daily[(daily["date"] >= start) & (daily["date"] < end)]  # test : le mois lui-même

        # Baseline : prédire la moyenne des 7 derniers jours (aucun apprentissage)
        rows.append({
            "modele": "Baseline moyenne 7j",
            "mois_test": month,
            "mae": mean_absolute_error(test[TARGET], test["rolling_mean_7"]),
        })

        for name, estimator in models.items():  # pour chaque modèle du dictionnaire…
            pipe = make_model(estimator).fit(train[FEATURES], train[TARGET])  # entraîne
            pred = pipe.predict(test[FEATURES])  # prédit le mois de test
            rows.append({
                "modele": name,
                "mois_test": month,
                "mae": mean_absolute_error(test[TARGET], pred),  # erreur moyenne en $
            })

    results = pd.DataFrame(rows).pivot(index="modele", columns="mois_test", values="mae")  # mise en tableau
    results["moyenne"] = results.mean(axis=1)  # moyenne sur les mois (axis=1 = par ligne)
    return results.sort_values("moyenne").round(0)  # meilleur modèle en premier
