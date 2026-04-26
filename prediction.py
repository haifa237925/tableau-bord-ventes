import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import sqlite3


def charger_donnees_prediction():
    try:
        connexion = sqlite3.connect("data/ventes.db")
        df = pd.read_sql("SELECT * FROM ventes_propres", connexion)
        connexion.close()
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
        return df, None
    except Exception as e:
        return None, str(e)


def preparer_donnees(df):
    df = df.copy()

    # Agregation mensuelle
    df["Mois"] = df["Date"].dt.to_period("M")
    df_mois = (
        df.groupby("Mois")
        .agg({"Chiffre_Affaires": "sum", "Quantite": "sum", "Marge": "sum"})
        .reset_index()
        .sort_values("Mois")
    )

    # Variable numerique pour le mois
    df_mois["Mois_num"] = range(len(df_mois))
    df_mois["Mois_str"] = df_mois["Mois"].astype(str)

    return df_mois


def entrainer_modele(df_mois, modele_choisi="Linear Regression"):
    X = df_mois[["Mois_num"]]
    y = df_mois["Chiffre_Affaires"]

    # Division train/test
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, shuffle=False
    )

    # Choix du modele
    if modele_choisi == "Linear Regression":
        modele = LinearRegression()
    else:
        modele = RandomForestRegressor(n_estimators=100, random_state=42)

    modele.fit(X_train, y_train)

    # Evaluation
    y_pred_test = modele.predict(X_test)
    metriques = {
        "MAE": round(mean_absolute_error(y_test, y_pred_test), 2),
        "RMSE": round(np.sqrt(mean_squared_error(y_test, y_pred_test)), 2),
        "R2": round(r2_score(y_test, y_pred_test), 4),
    }

    return modele, metriques, X_train, X_test, y_train, y_test


def predire_ventes(modele, df_mois, nb_mois_futur):
    dernier_mois_num = df_mois["Mois_num"].max()

    # Generer les mois futurs
    mois_futurs_num = np.array(
        range(dernier_mois_num + 1, dernier_mois_num + nb_mois_futur + 1)
    ).reshape(-1, 1)

    previsions = modele.predict(mois_futurs_num)
    previsions = np.maximum(previsions, 0)

    # Generer les labels des mois futurs
    dernier_mois = df_mois["Mois"].max()
    mois_labels = []
    for i in range(1, nb_mois_futur + 1):
        mois_labels.append(str(dernier_mois + i))

    df_previsions = pd.DataFrame({
        "Mois": mois_labels,
        "CA_Prevu": previsions.round(2),
        "Type": "Prevision"
    })

    return df_previsions