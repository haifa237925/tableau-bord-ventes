import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from prediction import (charger_donnees_prediction, preparer_donnees,
                        entrainer_modele, predire_ventes)


def afficher_dashboard(df):
    st.subheader("Tableau de Bord Interactif")

    # Filtres dynamiques
    st.sidebar.markdown("---")
    st.sidebar.subheader("Filtres")

    # Filtre Region
    regions = ["Toutes"] + sorted(df["Region"].unique().tolist())
    region_choisie = st.sidebar.selectbox("Region", regions)

    # Filtre Categorie
    categories = ["Toutes"] + sorted(df["Categorie"].unique().tolist())
    categorie_choisie = st.sidebar.selectbox("Categorie", categories)

    # Filtre Produit
    produits = ["Tous"] + sorted(df["Produit"].unique().tolist())
    produit_choisi = st.sidebar.selectbox("Produit", produits)

    # Filtre Periode
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    date_min = df["Date"].min().date()
    date_max = df["Date"].max().date()
    date_debut, date_fin = st.sidebar.date_input(
        "Periode",
        value=[date_min, date_max],
        min_value=date_min,
        max_value=date_max
    )

    # Appliquer les filtres
    df_filtre = df.copy()
    if region_choisie != "Toutes":
        df_filtre = df_filtre[df_filtre["Region"] == region_choisie]
    if categorie_choisie != "Toutes":
        df_filtre = df_filtre[df_filtre["Categorie"] == categorie_choisie]
    if produit_choisi != "Tous":
        df_filtre = df_filtre[df_filtre["Produit"] == produit_choisi]
    df_filtre = df_filtre[
        (df_filtre["Date"].dt.date >= date_debut) &
        (df_filtre["Date"].dt.date <= date_fin)
    ]

    # Afficher le nb de resultats
    st.info(f"Resultats filtres : {len(df_filtre)} transactions")

    if len(df_filtre) == 0:
        st.warning("Aucune donnee pour ces filtres.")
        return

    # KPI filtres
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("CA Filtre", f"{df_filtre['Chiffre_Affaires'].sum():,.2f} DT")
    with col2:
        st.metric("Marge Filtree", f"{df_filtre['Marge'].sum():,.2f} DT")
    with col3:
        st.metric("Quantite", int(df_filtre["Quantite"].sum()))
    with col4:
        st.metric("Transactions", len(df_filtre))

    st.markdown("---")

    # Graphique filtré
    df_filtre["Mois"] = df_filtre["Date"].dt.to_period("M").astype(str)
    ca_mois = df_filtre.groupby("Mois")["Chiffre_Affaires"].sum().reset_index()

    fig = px.line(
        ca_mois,
        x="Mois", y="Chiffre_Affaires",
        title="Evolution du CA (donnees filtrees)",
        markers=True,
        color_discrete_sequence=["#636EFA"]
    )
    fig.update_layout(xaxis_tickangle=-45)
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")


def afficher_previsions():
    st.subheader("Prevision des Ventes")

    df, erreur = charger_donnees_prediction()
    if erreur or df is None:
        st.error("Impossible de charger les donnees.")
        return

    df_mois = preparer_donnees(df)

    col1, col2 = st.columns(2)
    with col1:
        modele_choisi = st.selectbox(
            "Choisissez le modele",
            ["Linear Regression", "Random Forest"],
            help="Linear Regression = simple et rapide. Random Forest = plus precis."
        )
    with col2:
        nb_mois = st.slider(
            "Nombre de mois a predire",
            min_value=1, max_value=12, value=3
        )

    if st.button("Lancer la prevision"):
        with st.spinner("Entrainement du modele en cours..."):
            modele, metriques, X_train, X_test, y_train, y_test = entrainer_modele(
                df_mois, modele_choisi
            )
            df_previsions = predire_ventes(modele, df_mois, nb_mois)

        # Metriques du modele
        st.subheader("Performance du modele")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("MAE", f"{metriques['MAE']:,.2f} DT",
                      help="Erreur absolue moyenne")
        with col2:
            st.metric("RMSE", f"{metriques['RMSE']:,.2f} DT",
                      help="Racine de l'erreur quadratique moyenne")
        with col3:
            st.metric("R²", metriques["R2"],
                      help="1.0 = parfait, 0 = mauvais")

        st.markdown("---")

        # Graphique historique + previsions
        df_historique = pd.DataFrame({
            "Mois": df_mois["Mois_str"],
            "CA_Prevu": df_mois["Chiffre_Affaires"],
            "Type": "Historique"
        })

        df_complet = pd.concat([df_historique, df_previsions], ignore_index=True)

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df_historique["Mois"],
            y=df_historique["CA_Prevu"],
            mode="lines+markers",
            name="Historique",
            line=dict(color="#636EFA", width=2)
        ))
        fig.add_trace(go.Scatter(
            x=df_previsions["Mois"],
            y=df_previsions["CA_Prevu"],
            mode="lines+markers",
            name="Prevision",
            line=dict(color="#EF553B", width=2, dash="dash")
        ))
        fig.update_layout(
            title="Historique des ventes et previsions futures",
            xaxis_title="Mois",
            yaxis_title="Chiffre d'Affaires (DT)",
            xaxis_tickangle=-45
        )
        st.plotly_chart(fig, use_container_width=True)

        # Tableau des previsions
        st.subheader("Detail des previsions")
        st.dataframe(df_previsions.rename(columns={
            "Mois": "Mois",
            "CA_Prevu": "CA Prevu (DT)",
            "Type": "Type"
        }), use_container_width=True)