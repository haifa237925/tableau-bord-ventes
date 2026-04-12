import pandas as pd


def calculer_kpi(df):
    kpi = {}

    # Chiffre d'affaires total
    kpi["ca_total"] = round(df["Chiffre_Affaires"].sum(), 2)

    # Marge totale
    kpi["marge_totale"] = round(df["Marge"].sum(), 2)

    # Taux de marge moyen
    kpi["taux_marge"] = round((kpi["marge_totale"] / kpi["ca_total"]) * 100, 2)

    # Nombre total de ventes
    kpi["nb_ventes"] = int(df.shape[0])

    # Quantité totale vendue
    kpi["quantite_totale"] = int(df["Quantite"].sum())

    # Panier moyen
    kpi["panier_moyen"] = round(kpi["ca_total"] / kpi["nb_ventes"], 2)

    return kpi


def top_produits(df, n=5):
    return (
        df.groupby("Produit")["Chiffre_Affaires"]
        .sum()
        .sort_values(ascending=False)
        .head(n)
        .reset_index()
        .rename(columns={"Chiffre_Affaires": "CA Total"})
    )


def ventes_par_region(df):
    return (
        df.groupby("Region")["Chiffre_Affaires"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
        .rename(columns={"Chiffre_Affaires": "CA Total"})
    )


def ventes_par_categorie(df):
    return (
        df.groupby("Categorie")["Chiffre_Affaires"]
        .sum()
        .sort_values(ascending=False)
        .reset_index()
        .rename(columns={"Chiffre_Affaires": "CA Total"})
    )


def ventes_par_mois(df):
    df = df.copy()
    df["Date"] = pd.to_datetime(df["Date"])
    df["Mois"] = df["Date"].dt.to_period("M").astype(str)
    return (
        df.groupby("Mois")["Chiffre_Affaires"]
        .sum()
        .reset_index()
        .rename(columns={"Chiffre_Affaires": "CA Total"})
        .sort_values("Mois")
    )


def calculer_croissance(df):
    df = df.copy()
    df["Date"] = pd.to_datetime(df["Date"])
    df["Mois"] = df["Date"].dt.to_period("M").astype(str)
    ventes_mois = df.groupby("Mois")["Chiffre_Affaires"].sum().sort_index()

    if len(ventes_mois) >= 2:
        dernier = ventes_mois.iloc[-1]
        avant_dernier = ventes_mois.iloc[-2]
        croissance = round(((dernier - avant_dernier) / avant_dernier) * 100, 2)
    else:
        croissance = 0

    return croissance 
