import pandas as pd
import sqlite3
import streamlit as st


def detecter_anomalies(df):
    rapport = {}

    # Valeurs manquantes
    manquantes = df.isnull().sum()
    rapport["valeurs_manquantes"] = manquantes[manquantes > 0].to_dict()
    rapport["total_manquantes"] = int(df.isnull().sum().sum())

    # Doublons
    rapport["total_doublons"] = int(df.duplicated().sum())

    # Quantités négatives
    if "Quantite" in df.columns:
        rapport["quantites_negatives"] = int((df["Quantite"] < 0).sum())
    else:
        rapport["quantites_negatives"] = 0

    return rapport


def nettoyer_donnees(df):
    df_propre = df.copy()

    # 1. Supprimer les doublons
    df_propre = df_propre.drop_duplicates()

    # 2. Traiter les valeurs manquantes
    for col in df_propre.columns:
        if df_propre[col].dtype == "object":
            df_propre[col] = df_propre[col].fillna("Inconnu")
        else:
            df_propre[col] = df_propre[col].fillna(df_propre[col].median())

    # 3. Corriger les quantités négatives
    if "Quantite" in df_propre.columns:
        df_propre["Quantite"] = df_propre["Quantite"].abs()

    return df_propre


def sauvegarder_donnees_propres(df_propre, nom_table="ventes_propres"):
    try:
        connexion = sqlite3.connect("data/ventes.db")
        df_propre.to_sql(nom_table, connexion, if_exists="replace", index=False)
        connexion.close()
        return True, None
    except Exception as e:
        return False, str(e)


def afficher_rapport(df_brut, df_propre, rapport):
    st.subheader("📋 Rapport de validation")

    # Métriques avant/après
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Valeurs manquantes", rapport["total_manquantes"], delta=-rapport["total_manquantes"], delta_color="inverse")
    with col2:
        st.metric("Doublons détectés", rapport["total_doublons"], delta=-rapport["total_doublons"], delta_color="inverse")
    with col3:
        st.metric("Quantités négatives", rapport["quantites_negatives"], delta=-rapport["quantites_negatives"], delta_color="inverse")

    # Détail des valeurs manquantes par colonne
    if rapport["valeurs_manquantes"]:
        st.subheader("🔍 Valeurs manquantes par colonne")
        df_manquantes = pd.DataFrame(
            rapport["valeurs_manquantes"].items(),
            columns=["Colonne", "Nombre de valeurs manquantes"]
        )
        st.dataframe(df_manquantes)

    # Comparaison avant / après
    st.subheader("📊 Comparaison avant / après nettoyage")
    col1, col2 = st.columns(2)
    with col1:
        st.write("**Avant nettoyage**")
        st.metric("Lignes", df_brut.shape[0])
        st.metric("Valeurs manquantes", int(df_brut.isnull().sum().sum()))
    with col2:
        st.write("**Après nettoyage**")
        st.metric("Lignes", df_propre.shape[0])
        st.metric("Valeurs manquantes", int(df_propre.isnull().sum().sum()))

    # Aperçu données propres
    st.subheader("✅ Aperçu des données nettoyées")
    st.dataframe(df_propre.head(10))
