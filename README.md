# Coffee Shop Sales: analysis, forecasting and basket analysis

End-to-end analysis of 6 months of transactions (January to June 2023) from 3 New York coffee shops: Astoria, Hell's Kitchen and Lower Manhattan. The data is the Kaggle [Coffee Shop Sales](https://www.kaggle.com/datasets/srisyra02/coffee-shop-sales-dataset) dataset, with 149,116 sales lines.

## Questions

1. **What drives revenue?** Growth, store differences, peak hours, product mix.
2. **Can we forecast daily revenue per store** better than a simple rule of thumb?
3. **Which products are bought together?**

## Approach

| Step | Notebook / file | What it does |
|---|---|---|
| Load and inspect | `notebooks/01_chargement_inspection.ipynb` | Shape, types, missing values |
| EDA in SQL | `notebooks/02_eda_sql.ipynb` | DuckDB queries on pandas: tickets rebuilt from lines (same store + same second), monthly growth, store KPIs, day × hour heatmap, category mix, cup sizes parsed from product labels, price anomalies |
| Forecasting | `notebooks/03_modelisation.ipynb` | Daily revenue per store; features use only the past (`lag_7`, mean of the 7 previous days, weekday, trend); 3 baselines vs linear regression vs random forest; walk-forward validation over April, May and June |
| Basket analysis | `notebooks/04_panier.ipynb` | Support, confidence and lift computed from scratch at category and product-type level |
| Package | `src/coffee_sales/` | Reusable code: `data.py` (loading, tickets, daily table), `features.py`, `models.py` (pipeline + walk-forward), `basket.py` |
| Dashboard | `app/dashboard.py` | Streamlit + Plotly: store and date filters, KPIs, revenue trend, day × hour heatmap |

## Key results

**EDA**
- Monthly revenue **roughly doubles from January ($82k) to June ($166k)**. The growth comes from more tickets (13.6k to 27.7k a month), not bigger baskets: the average ticket stays flat at about $6.
- The 3 stores bring in almost the same revenue (about $230k–237k each). Lower Manhattan has fewer tickets but a larger basket ($6.45 vs about $5.80).
- Coffee (39%) and tea (28%) make up two thirds of revenue, with a near-identical mix across stores.

**Forecasting (MAE in $ per store-day, walk-forward)**

| Model | April | May | June | Average |
|---|---|---|---|---|
| Baseline: mean of the previous 7 days | 188 | 212 | 237 | **212** |
| Linear regression | 209 | 236 | 224 | 223 |
| Random forest | 360 | 563 | 331 | 418 |

**No model reliably beat the 7-day baseline.** A single train/test split on June made linear regression look slightly better (MAE 224 vs 237). Walk-forward validation showed this did not hold in April or May. With 6 months of history and a strong, smooth trend, the recent average already captures most of the signal. The random forest cannot extrapolate a growing trend, so it does worst. The takeaway: always compare against a simple baseline and test over several periods before trusting a model.

**Basket analysis**
- Syrups are almost always bought with an espresso drink (confidence above 99%, lift about 7).
- Beyond that, the associations are weak (lift close to 1). Most tickets hold one or two items, so the cross-selling potential lies mostly in add-ons.

## Run it

```bash
git clone https://github.com/corentinpalasi/coffee-shop-sales.git
cd coffee-shop-sales
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt        # also installs the local coffee_sales package
```

Download the CSV from [Kaggle](https://www.kaggle.com/datasets/srisyra02/coffee-shop-sales-dataset) and save it as `data/raw/Coffee Shop Sales.csv`. The data is not versioned.

```bash
streamlit run app/dashboard.py
```

Notebook comments and the dashboard labels are in French.

## Stack

Python · pandas · DuckDB (SQL) · scikit-learn · matplotlib · Plotly · Streamlit
