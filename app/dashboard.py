"""Dashboard web des ventes : lancer avec  streamlit run app/dashboard.py"""

import pandas as pd  # manipulation de tableaux
import plotly.express as px  # graphiques interactifs (survol, zoom)
import streamlit as st  # transforme ce script en page web

from coffee_sales.config import STORE_COLORS  # nos couleurs par magasin
from coffee_sales.data import build_tickets, load_sales  # nos fonctions du package

DAYS_FR = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"]

st.set_page_config(page_title="Coffee Shop Sales", layout="wide")  # titre de l'onglet + pleine largeur


@st.cache_data  # garde le résultat en mémoire : le CSV n'est lu qu'une fois
def get_data() -> pd.DataFrame:
    """Charge les ventes une seule fois pour toute la session web."""
    return load_sales()


sales = get_data()  # DataFrame complet (149 116 lignes)

# ---------- Barre latérale : les filtres ----------
st.sidebar.header("Filtres")  # titre de la barre latérale
stores = st.sidebar.multiselect(  # liste à choix multiples
    "Magasins",  # libellé affiché
    options=list(STORE_COLORS),  # choix possibles : les 3 magasins
    default=list(STORE_COLORS),  # tous cochés au départ
)
period = st.sidebar.date_input(  # sélecteur de période
    "Période",
    value=(sales["date"].min().date(), sales["date"].max().date()),  # par défaut : toute la période
)

# Garde-fous : si l'utilisateur n'a rien coché ou n'a choisi qu'une date, on s'arrête proprement
if not stores or len(period) != 2:  # liste vide OU période incomplète ?
    st.info("Choisis au moins un magasin et une date de début ET de fin.")  # message à l'écran
    st.stop()  # arrête l'exécution du script ici (pas de graphiques vides)
start, end = period  # "dépaquette" le tuple en 2 variables

# Garde uniquement les lignes des magasins choisis ET dans la période choisie
mask = (
    sales["store_location"].isin(stores)  # magasin dans la liste cochée ?
    & (sales["date"] >= pd.Timestamp(start))  # après la date de début ?
    & (sales["date"] <= pd.Timestamp(end))  # avant la date de fin ?
)
filtered = sales[mask]  # applique le filtre
tickets = build_tickets(filtered)  # reconstruit les tickets sur les données filtrées

# ---------- En-tête et KPIs ----------
st.title("☕ Coffee Shop Sales — Dashboard")  # grand titre de la page
col1, col2, col3, col4 = st.columns(4)  # 4 colonnes côte à côte
col1.metric("Chiffre d'affaires", f"{filtered['revenue'].sum():,.0f} $")  # CA total formaté
col2.metric("Tickets", f"{len(tickets):,}")  # nombre de tickets
col3.metric("Panier moyen", f"{tickets['ticket_revenue'].mean():.2f} $")  # CA moyen par ticket
col4.metric("Articles / ticket", f"{tickets['n_items'].mean():.2f}")  # articles moyens par ticket

# ---------- Graphique 1 : évolution du CA ----------
daily = (
    filtered.groupby(["date", "store_location"], as_index=False)["revenue"].sum()  # CA par jour et magasin
)
# Moyenne mobile 7 jours calculée séparément pour chaque magasin
daily["ca_7j"] = daily.groupby("store_location")["revenue"].transform(lambda s: s.rolling(7).mean())
fig_trend = px.line(  # graphique en lignes interactif
    daily,
    x="date",  # axe horizontal : le temps
    y="ca_7j",  # axe vertical : CA lissé
    color="store_location",  # une ligne par magasin
    color_discrete_map=STORE_COLORS,  # nos couleurs fixes
    labels={"ca_7j": "CA (moyenne 7 jours, $)", "date": "", "store_location": "Magasin"},
    title="Évolution du CA quotidien",
)
st.plotly_chart(fig_trend, width="stretch")  # affiche le graphique sur toute la largeur

# ---------- Graphique 2 : heatmap jour x heure ----------
tickets["weekday"] = tickets["datetime"].dt.dayofweek  # jour de semaine du ticket
tickets["hour"] = tickets["datetime"].dt.hour  # heure du ticket
heat = tickets.pivot_table(  # tableau croisé : lignes = jours, colonnes = heures
    index="weekday", columns="hour", values="ticket_revenue", aggfunc="count"
)
heat.index = [DAYS_FR[d] for d in heat.index]  # remplace 0..6 par Lundi..Dimanche
fig_heat = px.imshow(  # heatmap interactive
    heat,
    color_continuous_scale="Blues",  # une seule teinte : clair = peu, foncé = beaucoup
    labels={"x": "Heure", "y": "", "color": "Tickets"},
    title="Quand les clients viennent-ils ?",
    aspect="auto",  # étire la heatmap sur toute la largeur
)
st.plotly_chart(fig_heat, width="stretch")
