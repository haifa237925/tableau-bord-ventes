import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from kpi import charger_donnees_propres, calculer_kpi


def afficher_kpi(kpi):
    st.subheader("Indicateurs Cles de Performance")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("CA Total", f"{kpi['ca_total']:,.2f} DT")
    with col2:
        st.metric("Marge Totale", f"{kpi['marge_totale']:,.2f} DT")
    with col3:
        st.metric("Taux de Marge", f"{kpi['taux_marge_moyen']}%")
    with col4:
        st.metric(
            "Croissance",
            f"{kpi['taux_croissance']}%",
            delta=f"{kpi['taux_croissance']}%"
        )

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Nb Transactions", kpi["nb_transactions"])
    with col2:
        st.metric("Quantite Totale", kpi["quantite_totale"])
    with col3:
        st.metric("CA Moyen / vente", f"{kpi['ca_moyen']:,.2f} DT")
    with col4:
        st.metric("CA Max / vente", f"{kpi['ca_max']:,.2f} DT")


def afficher_graphiques(df, kpi):
    st.markdown("---")
    st.subheader("Analyse des ventes")

    # Graphique 1 - CA par mois
    st.markdown("#### Evolution du CA mensuel")
    fig_mois = px.line(
        kpi["ca_par_mois"],
        x="Mois",
        y="Chiffre_Affaires",
        title="Chiffre d'Affaires par mois",
        markers=True,
        color_discrete_sequence=["#636EFA"]
    )
    fig_mois.update_layout(xaxis_tickangle=-45)
    st.plotly_chart(fig_mois, use_container_width=True)

    st.markdown("---")

    # Graphique 2 - Top produits et Top regions
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### Top 5 Produits par CA")
        fig_produits = px.bar(
            kpi["top_produits"],
            x="Chiffre_Affaires",
            y="Produit",
            orientation="h",
            title="Top 5 Produits",
            color="Chiffre_Affaires",
            color_continuous_scale="Blues"
        )
        st.plotly_chart(fig_produits, use_container_width=True)

    with col2:
        st.markdown("#### CA par Region")
        fig_regions = px.pie(
            kpi["top_regions"],
            values="Chiffre_Affaires",
            names="Region",
            title="Repartition du CA par Region",
            hole=0.4
        )
        st.plotly_chart(fig_regions, use_container_width=True)

    st.markdown("---")

    # Graphique 3 - CA par categorie
    st.markdown("#### CA par Categorie")
    fig_cat = px.bar(
        kpi["ca_par_categorie"],
        x="Categorie",
        y="Chiffre_Affaires",
        title="Chiffre d'Affaires par Categorie",
        color="Categorie",
        color_discrete_sequence=px.colors.qualitative.Set2
    )
    st.plotly_chart(fig_cat, use_container_width=True)

    st.markdown("---")

    # Graphique 4 - Heatmap correlations
    st.markdown("#### Matrice de Correlation")
    colonnes_num = ["Quantite", "Prix_Unitaire", "Chiffre_Affaires", "Marge"]
    cols = [c for c in colonnes_num if c in df.columns]
    corr = df[cols].corr().round(2)
    fig_heatmap = px.imshow(
        corr,
        title="Correlation entre variables numeriques",
        color_continuous_scale="RdBu",
        text_auto=True
    )
    st.plotly_chart(fig_heatmap, use_container_width=True)

    st.markdown("---")

    # Graphique 5 - Boxplot distribution
    st.markdown("#### Distribution des Prix et Marges")
    col1, col2 = st.columns(2)
    with col1:
        fig_box1 = px.box(
            df, y="Prix_Unitaire",
            title="Distribution des Prix Unitaires",
            color_discrete_sequence=["#00CC96"]
        )
        st.plotly_chart(fig_box1, use_container_width=True)
    with col2:
        fig_box2 = px.box(
            df, y="Marge",
            title="Distribution des Marges",
            color_discrete_sequence=["#AB63FA"]
        )
        st.plotly_chart(fig_box2, use_container_width=True)

    st.markdown("---")

    # Graphique 6 - Top vendeurs
    st.markdown("#### Top 5 Vendeurs")
    fig_vendeurs = px.bar(
        kpi["top_vendeurs"],
        x="Vendeur",
        y="Chiffre_Affaires",
        title="Top 5 Vendeurs par CA",
        color="Chiffre_Affaires",
        color_continuous_scale="Oranges"
    )
    st.plotly_chart(fig_vendeurs, use_container_width=True)

    st.markdown("---")

    # Graphique 7 - Scatter CA vs Marge
    st.markdown("#### Relation CA et Marge par Produit")
    fig_scatter = px.scatter(
        df,
        x="Chiffre_Affaires",
        y="Marge",
        color="Categorie",
        size="Quantite",
        hover_data=["Produit", "Region"],
        title="Relation entre CA et Marge"
    )
    st.plotly_chart(fig_scatter, use_container_width=True)