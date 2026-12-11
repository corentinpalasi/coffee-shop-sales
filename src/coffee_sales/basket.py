"""Analyse de panier : quels produits se vendent ensemble ?"""

import pandas as pd  # manipulation de tableaux


def add_ticket_id(sales: pd.DataFrame) -> pd.DataFrame:
    """Ajoute un numéro unique par ticket (même magasin + même seconde)."""
    df = sales.copy()  # ne modifie pas le tableau d'origine
    df["ticket_id"] = df.groupby(["store_location", "datetime"]).ngroup()  # numéro de groupe = numéro de ticket
    return df


def association_rules(sales: pd.DataFrame, column: str, min_support: float = 0.005) -> pd.DataFrame:
    """Calcule support, confiance et lift pour chaque règle « si A alors B ».

    sales doit contenir une colonne ticket_id (voir add_ticket_id).
    column = niveau d'analyse, ex. "product_category" ou "product_type".
    """
    # Matrice tickets x produits : 1 si le produit est dans le ticket, 0 sinon
    basket = pd.crosstab(sales["ticket_id"], sales[column]).clip(upper=1)
    support = basket.mean()  # part des tickets contenant chaque produit
    co_occurrence = basket.T.dot(basket) / len(basket)  # part des tickets contenant A ET B

    rules = []  # liste des règles trouvées
    for a in basket.columns:  # pour chaque produit A…
        for b in basket.columns:  # …et chaque produit B
            if a != b and co_occurrence.loc[a, b] > min_support:  # paire différente et assez fréquente
                confidence = co_occurrence.loc[a, b] / support[a]  # P(B sachant A)
                rules.append({
                    "si": a,
                    "alors": b,
                    "support": co_occurrence.loc[a, b],
                    "confiance": confidence,
                    "lift": confidence / support[b],  # > 1 = vraie association
                })

    return pd.DataFrame(rules).sort_values("lift", ascending=False).reset_index(drop=True).round(3)
