import pandas as pd
import sqlite3
import streamlit as st

def charger_csv(fichier):
    """
    Charge un fichier CSV et retourne un DataFrame Pandas.
    """
    try:
        df = pd.read_csv(fichier, encoding="utf-8")
        return df, None
    except Exception as e:
        return None, str(e)

def sauvegarder_sqlite(df, nom_table="ventes"):
    """
    Sauvegarde le DataFrame dans une base SQLite.
    """
    try:
        connexion = sqlite3.connect("data/ventes.db")
        df.to_sql(nom_table, connexion, if_exists="replace", index=False)
        connexion.close()
        return True, None
    except Exception as e:
        return False, str(e)

def afficher_apercu(df):
    """
    Affiche un aperçu des données dans Streamlit.
    """
    st.success(f"✅ Fichier chargé avec succès ! {df.shape[0]} lignes et {df.shape[1]} colonnes.")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Nombre de lignes", df.shape[0])
    with col2:
        st.metric("Nombre de colonnes", df.shape[1])
    with col3:
        st.metric("Valeurs manquantes", df.isnull().sum().sum())

    st.subheader("Aperçu des données")
    st.dataframe(df.head(10))

    st.subheader("Informations sur les colonnes")
    info = pd.DataFrame({
        "Colonne": df.columns,
        "Type": df.dtypes.values,
        "Valeurs manquantes": df.isnull().sum().values,
        "Valeurs uniques": df.nunique().values
    })
    st.dataframe(info)
