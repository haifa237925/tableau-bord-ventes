import pandas as pd
import sqlite3
import streamlit as st
import plotly.express as px


def analyser_anomalies(df):
    anomalies = {}

    # Valeurs manquantes
    manquantes = df.isnull().sum()
    anomalies["manquantes"] = manquantes[manquantes > 0].to_dict()
    anomalies["taux_manquantes"] = (
        (df.isnull().sum() / len(df) * 100)
        .round(2)
        .to_dict()
    )

    # Doublons
    anomalies["doublons"] = int(df.duplicated().sum())
    anomalies["doublons_lignes"] = df[df.duplicated()].to_dict("records")

    # Valeurs negatives
    colonnes_numeriques = ["Quantite", "Prix_Unitaire", "Chiffre_Affaires", "Marge"]
    anomalies["negatives"] = {}
    for col in colonnes_numeriques:
        if col in df.columns:
            nb = int((pd.to_numeric(df[col], errors="coerce") < 0).sum())
            if nb > 0:
                anomalies["negatives"][col] = nb

    # Valeurs aberrantes (outliers) avec la methode IQR
    anomalies["outliers"] = {}
    for col in colonnes_numeriques:
        if col in df.columns:
            serie = pd.to_numeric(df[col], errors="coerce").dropna()
            Q1 = serie.quantile(0.25)
            Q3 = serie.quantile(0.75)
            IQR = Q3 - Q1
            nb_outliers = int(((serie < Q1 - 1.5 * IQR) | (serie > Q3 + 1.5 * IQR)).sum())
            if nb_outliers > 0:
                anomalies["outliers"][col] = nb_outliers

    return anomalies


def nettoyer_donnees(df, strategie_manquantes="median"):
    df_propre = df.copy()

    # Convertir les types
    if "Date" in df_propre.columns:
        df_propre["Date"] = pd.to_datetime(df_propre["Date"], errors="coerce")

    colonnes_numeriques = ["Quantite", "Prix_Unitaire", "Chiffre_Affaires", "Marge"]
    for col in colonnes_numeriques:
        if col in df_propre.columns:
            df_propre[col] = pd.to_numeric(df_propre[col], errors="coerce")

    # Supprimer les doublons
    nb_avant = len(df_propre)
    df_propre = df_propre.drop_duplicates()
    nb_doublons_supprimes = nb_avant - len(df_propre)

    # Traiter les valeurs manquantes
    for col in df_propre.columns:
        if df_propre[col].isnull().sum() > 0:
            if df_propre[col].dtype == "object":
                df_propre[col] = df_propre[col].fillna("Inconnu")
            else:
                if strategie_manquantes == "median":
                    df_propre[col] = df_propre[col].fillna(df_propre[col].median())
                elif strategie_manquantes == "moyenne":
                    df_propre[col] = df_propre[col].fillna(df_propre[col].mean())
                elif strategie_manquantes == "zero":
                    df_propre[col] = df_propre[col].fillna(0)

    # Corriger les valeurs negatives
    for col in colonnes_numeriques:
        if col in df_propre.columns:
            df_propre[col] = df_propre[col].abs()

    # Supprimer les lignes avec Date invalide
    if "Date" in df_propre.columns:
        df_propre = df_propre.dropna(subset=["Date"])

    return df_propre, nb_doublons_supprimes


def sauvegarder_donnees_propres(df_propre):
    try:
        connexion = sqlite3.connect("data/ventes.db")
        df_propre.to_sql("ventes_propres", connexion, if_exists="replace", index=False)
        connexion.close()
        return True, None
    except Exception as e:
        return False, str(e)


def afficher_rapport(df_original, df_propre, anomalies, nb_doublons_supprimes):
    st.subheader("Rapport de validation et nettoyage")

    # Metriques avant / apres
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Lignes avant", df_original.shape[0])
    with col2:
        st.metric("Lignes apres", df_propre.shape[0])
    with col3:
        st.metric("Lignes supprimees", df_original.shape[0] - df_propre.shape[0])
    with col4:
        taux = round((1 - df_propre.shape[0] / df_original.shape[0]) * 100, 1)
        st.metric("Taux de nettoyage", f"{taux}%")

    st.markdown("---")

    # Anomalies detectees
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Anomalies detectees")

        if anomalies["manquantes"]:
            st.warning(f"Valeurs manquantes : {sum(anomalies['manquantes'].values())} au total")
            df_manquantes = pd.DataFrame({
                "Colonne": list(anomalies["manquantes"].keys()),
                "Nb manquantes": list(anomalies["manquantes"].values()),
                "Taux (%)": [anomalies["taux_manquantes"].get(col, 0) for col in anomalies["manquantes"].keys()]
            })
            st.dataframe(df_manquantes, use_container_width=True)
        else:
            st.success("Aucune valeur manquante !")

        if anomalies["doublons"] > 0:
            st.warning(f"Doublons : {anomalies['doublons']} ligne(s) en double")
        else:
            st.success("Aucun doublon !")

        if anomalies["negatives"]:
            st.warning("Valeurs negatives :")
            for col, nb in anomalies["negatives"].items():
                st.write(f"- **{col}** : {nb} valeur(s)")
        else:
            st.success("Aucune valeur negative !")

        if anomalies["outliers"]:
            st.warning("Valeurs aberrantes (outliers) :")
            for col, nb in anomalies["outliers"].items():
                st.write(f"- **{col}** : {nb} outlier(s)")
        else:
            st.success("Aucun outlier detecte !")

    with col2:
        st.subheader("Visualisation des anomalies")
        if anomalies["manquantes"]:
            fig = px.bar(
                x=list(anomalies["manquantes"].keys()),
                y=list(anomalies["manquantes"].values()),
                title="Valeurs manquantes par colonne",
                labels={"x": "Colonne", "y": "Nombre"},
                color_discrete_sequence=["#EF553B"]
            )
            st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")

    # Comparaison avant / apres
    st.subheader("Comparaison avant et apres nettoyage")
    col1, col2 = st.columns(2)
    with col1:
        st.write("Statistiques AVANT nettoyage")
        colonnes_num = ["Quantite", "Prix_Unitaire", "Chiffre_Affaires", "Marge"]
        cols_presentes = [c for c in colonnes_num if c in df_original.columns]
        st.dataframe(df_original[cols_presentes].describe().round(2), use_container_width=True)
    with col2:
        st.write("Statistiques APRES nettoyage")
        st.dataframe(df_propre[cols_presentes].describe().round(2), use_container_width=True)

    st.markdown("---")

    # Apercu des donnees propres
    st.subheader("Apercu des donnees nettoyees")
    st.dataframe(df_propre.head(10), use_container_width=True)