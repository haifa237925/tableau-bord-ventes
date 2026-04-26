import pandas as pd
import sqlite3
import streamlit as st


COLONNES_OBLIGATOIRES = [
    "Date", "Produit", "Categorie", "Region",
    "Vendeur", "Quantite", "Prix_Unitaire",
    "Chiffre_Affaires", "Marge"
]


def valider_colonnes(df):
    colonnes_manquantes = [
        col for col in COLONNES_OBLIGATOIRES if col not in df.columns
    ]
    return colonnes_manquantes


def convertir_types(df):
    df = df.copy()
    if "Date" in df.columns:
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    colonnes_numeriques = [
        "Quantite", "Prix_Unitaire", "Chiffre_Affaires", "Marge"
    ]
    for col in colonnes_numeriques:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


def charger_csv(fichier):
    try:
        df = pd.read_csv(fichier, encoding="utf-8")
        return df, None
    except Exception as e:
        return None, str(e)


def sauvegarder_sqlite(df, nom_table="ventes"):
    try:
        connexion = sqlite3.connect("data/ventes.db")
        df.to_sql(nom_table, connexion, if_exists="replace", index=False)
        connexion.close()
        return True, None
    except Exception as e:
        return False, str(e)


def statistiques_descriptives(df):
    stats = {}
    stats["nb_lignes"] = df.shape[0]
    stats["nb_colonnes"] = df.shape[1]
    stats["valeurs_manquantes"] = int(df.isnull().sum().sum())
    stats["doublons"] = int(df.duplicated().sum())
    if "Date" in df.columns:
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
        stats["date_min"] = str(df["Date"].min().date())
        stats["date_max"] = str(df["Date"].max().date())
    if "Chiffre_Affaires" in df.columns:
        stats["ca_total"] = round(df["Chiffre_Affaires"].sum(), 2)
        stats["ca_moyen"] = round(df["Chiffre_Affaires"].mean(), 2)
    if "Region" in df.columns:
        stats["nb_regions"] = df["Region"].nunique()
    if "Produit" in df.columns:
        stats["nb_produits"] = df["Produit"].nunique()
    if "Vendeur" in df.columns:
        stats["nb_vendeurs"] = df["Vendeur"].nunique()
    return stats


def afficher_apercu(df):
    st.success(f"Fichier charge avec succes ! {df.shape[0]} lignes, {df.shape[1]} colonnes.")

    # Validation des colonnes
    colonnes_manquantes = valider_colonnes(df)
    if colonnes_manquantes:
        st.error(f"Colonnes manquantes : {', '.join(colonnes_manquantes)}")
        return

    st.success("Toutes les colonnes obligatoires sont presentes !")

    # Convertir les types
    df = convertir_types(df)

    # Statistiques descriptives
    stats = statistiques_descriptives(df)

    st.markdown("---")
    st.subheader("Vue d'ensemble des donnees")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Nombre de lignes", stats["nb_lignes"])
    with col2:
        st.metric("Valeurs manquantes", stats["valeurs_manquantes"])
    with col3:
        st.metric("Doublons", stats["doublons"])
    with col4:
        st.metric("Periode", f"{stats.get('date_min', 'N/A')} au {stats.get('date_max', 'N/A')}")

    st.markdown("---")
    st.subheader("Statistiques commerciales")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("CA Total", f"{stats.get('ca_total', 0):,.2f} DT")
    with col2:
        st.metric("CA Moyen / vente", f"{stats.get('ca_moyen', 0):,.2f} DT")
    with col3:
        st.metric("Nb Produits", stats.get("nb_produits", 0))
    with col4:
        st.metric("Nb Regions", stats.get("nb_regions", 0))

    st.markdown("---")
    st.subheader("Apercu des 10 premieres lignes")
    st.dataframe(df.head(10), use_container_width=True)

    st.markdown("---")
    st.subheader("Informations sur les colonnes")
    info = pd.DataFrame({
        "Colonne": df.columns,
        "Type": df.dtypes.values,
        "Valeurs manquantes": df.isnull().sum().values,
        "Valeurs uniques": df.nunique().values,
        "Exemple": [str(df[col].dropna().iloc[0]) if len(df[col].dropna()) > 0 else "N/A" for col in df.columns]
    })
    st.dataframe(info, use_container_width=True)

    st.markdown("---")
    st.subheader("Statistiques numeriques")
    st.dataframe(df.describe().round(2), use_container_width=True)