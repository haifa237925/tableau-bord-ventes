import streamlit as st
import plotly.express as px
import pandas as pd
from kpi import (
    calculer_kpi,
    top_produits,
    ventes_par_region,
    ventes_par_categorie,
    ventes_par_mois,
    calculer_croissance
)


def afficher_kpi(kpi, croissance):
    st.subheader("📊 Indicateurs Clés de Performance")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("💰 Chiffre d'Affaires Total", f"{kpi['ca_total']:,} DT")
        st.metric("🛒 Nombre de Ventes", kpi["nb_ventes"])
    with col2:
        st.metric("📈 Marge Totale", f"{kpi['marge_totale']:,} DT")
        st.metric("🛍️ Panier Moyen", f"{kpi['panier_moyen']:,} DT")
    with col3:
        st.metric("📉 Taux de Marge", f"{kpi['taux_marge']} %")
        st.metric("🚀 Croissance (dernier mois)", f"{croissance} %",
                  delta=f"{croissance} %",
                  delta_color="normal")


def afficher_graphiques(df):

    # Graphique 1 — Évolution du CA par mois
    st.subheader("📅 Évolution du Chiffre d'Affaires par Mois")
    df_mois = ventes_par_mois(df)
    fig1 = px.line(
        df_mois,
        x="Mois",
        y="CA Total",
        markers=True,
        title="CA mensuel",
        color_discrete_sequence=["#636EFA"]
    )
    fig1.update_layout(xaxis_tickangle=-45)
    st.plotly_chart(fig1, use_container_width=True, key="fig_mois")

    # Graphique 2 — Top 5 produits
    st.subheader("🏆 Top 5 Produits par Chiffre d'Affaires")
    df_top = top_produits(df, n=5)
    fig2 = px.bar(
        df_top,
        x="CA Total",
        y="Produit",
        orientation="h",
        title="Top 5 Produits",
        color="CA Total",
        color_continuous_scale="Blues"
    )
    st.plotly_chart(fig2, use_container_width=True, key="fig_top_produits")

    # Graphique 3 — Ventes par région
    st.subheader("🗺️ Chiffre d'Affaires par Région")
    df_region = ventes_par_region(df)
    fig3 = px.pie(
        df_region,
        names="Region",
        values="CA Total",
        title="Répartition du CA par Région",
        color_discrete_sequence=px.colors.sequential.RdBu
    )
    st.plotly_chart(fig3, use_container_width=True, key="fig_region")

    # Graphique 4 — Ventes par catégorie
    st.subheader("📦 Chiffre d'Affaires par Catégorie")
    df_cat = ventes_par_categorie(df)
    fig4 = px.bar(
        df_cat,
        x="Categorie",
        y="CA Total",
        title="CA par Catégorie",
        color="Categorie",
        color_discrete_sequence=px.colors.qualitative.Set2
    )
    st.plotly_chart(fig4, use_container_width=True, key="fig_categorie")