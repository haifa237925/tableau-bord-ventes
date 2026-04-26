import pandas as pd
import sqlite3


def charger_donnees_propres():
    try:
        connexion = sqlite3.connect("data/ventes.db")
        df = pd.read_sql("SELECT * FROM ventes_propres", connexion)
        connexion.close()
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
        return df, None
    except Exception as e:
        return None, str(e)


def calculer_kpi(df):
    kpi = {}

    # Chiffre d'affaires
    kpi["ca_total"] = round(df["Chiffre_Affaires"].sum(), 2)
    kpi["ca_moyen"] = round(df["Chiffre_Affaires"].mean(), 2)
    kpi["ca_max"] = round(df["Chiffre_Affaires"].max(), 2)
    kpi["ca_min"] = round(df["Chiffre_Affaires"].min(), 2)

    # Marges
    kpi["marge_totale"] = round(df["Marge"].sum(), 2)
    kpi["taux_marge_moyen"] = round((df["Marge"].sum() / df["Chiffre_Affaires"].sum()) * 100, 2)

    # Quantites
    kpi["quantite_totale"] = int(df["Quantite"].sum())
    kpi["quantite_moyenne"] = round(df["Quantite"].mean(), 2)

    # Nombre de transactions
    kpi["nb_transactions"] = len(df)

    # Top 5 produits par CA
    kpi["top_produits"] = (
        df.groupby("Produit")["Chiffre_Affaires"]
        .sum()
        .round(2)
        .sort_values(ascending=False)
        .head(5)
        .reset_index()
    )

    # Top 5 regions par CA
    kpi["top_regions"] = (
        df.groupby("Region")["Chiffre_Affaires"]
        .sum()
        .round(2)
        .sort_values(ascending=False)
        .reset_index()
    )

    # Top 5 vendeurs par CA
    kpi["top_vendeurs"] = (
        df.groupby("Vendeur")["Chiffre_Affaires"]
        .sum()
        .round(2)
        .sort_values(ascending=False)
        .head(5)
        .reset_index()
    )

    # CA par mois
    df["Mois"] = df["Date"].dt.to_period("M").astype(str)
    kpi["ca_par_mois"] = (
        df.groupby("Mois")["Chiffre_Affaires"]
        .sum()
        .round(2)
        .reset_index()
        .sort_values("Mois")
    )

    # Taux de croissance mensuel
    ca_mois = kpi["ca_par_mois"]["Chiffre_Affaires"].values
    if len(ca_mois) >= 2:
        croissance = ((ca_mois[-1] - ca_mois[0]) / ca_mois[0]) * 100
        kpi["taux_croissance"] = round(croissance, 2)
    else:
        kpi["taux_croissance"] = 0

    # CA par categorie
    kpi["ca_par_categorie"] = (
        df.groupby("Categorie")["Chiffre_Affaires"]
        .sum()
        .round(2)
        .reset_index()
        .sort_values("Chiffre_Affaires", ascending=False)
    )

    return kpi