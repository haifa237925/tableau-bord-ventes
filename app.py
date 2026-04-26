import streamlit as st
from import_csv import charger_csv, sauvegarder_sqlite, afficher_apercu

st.set_page_config(
    page_title="Tableau de Bord Prédictif des Ventes",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Tableau de Bord Prédictif des Ventes")
st.subheader("Analyse et prévision des performances commerciales")

st.sidebar.title("📁 Navigation")
page = st.sidebar.radio(
    "Choisissez une section :",
    ["Importation des données",
     "Nettoyage",
     "Analyse & KPI",
     "Prévision",
     "Export"]
)

if page == "Importation des données":
    st.header("📁 Importation des données")
    st.write("Chargez votre fichier CSV pour commencer l'analyse.")

    fichier = st.file_uploader(
        "Choisissez un fichier CSV",
        type=["csv"],
        help="Le fichier doit contenir les colonnes : Date, Produit, Region, Quantite, Prix_Unitaire, Chiffre_Affaires, Marge"
    )

    if fichier is not None:
        df, erreur = charger_csv(fichier)

        if erreur:
            st.error(f"❌ Erreur lors du chargement : {erreur}")
        else:
            afficher_apercu(df)

            if st.button("💾 Sauvegarder dans la base de données"):
                succes, erreur = sauvegarder_sqlite(df)
                if succes:
                    st.success("✅ Données sauvegardées dans SQLite avec succès !")
                    st.session_state["df"] = df
                else:
                    st.error(f"❌ Erreur SQLite : {erreur}")

elif page == "Nettoyage":
    st.header("Nettoyage des donnees")

    if "df" not in st.session_state:
        st.warning("Veuillez d'abord importer un fichier CSV.")
    else:
        df = st.session_state["df"]

        from nettoyage import (analyser_anomalies, nettoyer_donnees,
                               sauvegarder_donnees_propres, afficher_rapport)

        st.subheader("Choisissez une strategie de nettoyage")
        strategie = st.selectbox(
            "Comment remplir les valeurs manquantes numeriques ?",
            ["median", "moyenne", "zero"],
            help="Median = valeur du milieu, Moyenne = valeur moyenne, Zero = remplacer par 0"
        )

        col1, col2 = st.columns(2)
        with col1:
            if st.button("Analyser les anomalies"):
                anomalies = analyser_anomalies(df)
                st.session_state["anomalies"] = anomalies
                st.success("Analyse terminee !")

        with col2:
            if st.button("Nettoyer les donnees"):
                anomalies = analyser_anomalies(df)
                df_propre, nb_doublons = nettoyer_donnees(df, strategie)
                st.session_state["df_propre"] = df_propre
                st.session_state["anomalies"] = anomalies
                st.session_state["nb_doublons"] = nb_doublons
                succes, erreur = sauvegarder_donnees_propres(df_propre)
                if succes:
                    st.success("Donnees nettoyees et sauvegardees !")
                else:
                    st.error(f"Erreur : {erreur}")

        if "df_propre" in st.session_state:
            afficher_rapport(
                df,
                st.session_state["df_propre"],
                st.session_state["anomalies"],
                st.session_state.get("nb_doublons", 0)
            )


elif page == "Analyse & KPI":
    st.header("Analyse Descriptive et KPI")

    df_source = None
    if "df_propre" in st.session_state:
        df_source = st.session_state["df_propre"]
        st.success("Utilisation des donnees nettoyees.")
    elif "df" in st.session_state:
        df_source = st.session_state["df"]
        st.warning("Donnees brutes utilisees. Effectuez le nettoyage d'abord.")
    else:
        df_temp, erreur = __import__("kpi").charger_donnees_propres()
        if df_temp is not None:
            df_source = df_temp
            st.info("Donnees chargees depuis la base SQLite.")

    if df_source is None:
        st.warning("Veuillez importer un fichier CSV d'abord.")
    else:
        from kpi import calculer_kpi
        from pages.analyse import afficher_kpi, afficher_graphiques

        kpi = calculer_kpi(df_source)
        afficher_kpi(kpi)
        afficher_graphiques(df_source, kpi)


elif page == "Prévision":
    st.header("Prevision et Dashboard Interactif")

    df_source = None
    if "df_propre" in st.session_state:
        df_source = st.session_state["df_propre"]
    elif "df" in st.session_state:
        df_source = st.session_state["df"]

    from pages.dashboard import afficher_dashboard, afficher_previsions

    onglet1, onglet2 = st.tabs(["Dashboard Interactif", "Prevision des Ventes"])

    with onglet1:
        if df_source is None:
            st.warning("Veuillez importer un fichier CSV d'abord.")
        else:
            afficher_dashboard(df_source)

    with onglet2:
        afficher_previsions()

elif page == "Export":
    st.header("Export des Resultats")

    df_source = None
    if "df_propre" in st.session_state:
        df_source = st.session_state["df_propre"]
    elif "df" in st.session_state:
        df_source = st.session_state["df"]

    if df_source is None:
        st.warning("Veuillez importer un fichier CSV d'abord.")
    else:
        from kpi import calculer_kpi
        from pages.export import charger_donnees_export, generer_pdf, generer_excel

        kpi = calculer_kpi(df_source)

        st.subheader("Choisissez le format d'export")
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### Export PDF")
            st.write("Rapport complet avec KPI, top produits, regions et evolution mensuelle.")
            if st.button("Generer le rapport PDF"):
                with st.spinner("Generation du PDF en cours..."):
                    pdf_bytes = generer_pdf(df_source, kpi)
                st.download_button(
                    label="Telecharger le PDF",
                    data=pdf_bytes,
                    file_name="rapport_ventes.pdf",
                    mime="application/pdf"
                )

        with col2:
            st.markdown("### Export Excel")
            st.write("Fichier Excel avec 4 feuilles : Donnees, KPI, Top Produits, Evolution.")
            if st.button("Generer le fichier Excel"):
                with st.spinner("Generation Excel en cours..."):
                    excel_bytes = generer_excel(df_source, kpi)
                st.download_button(
                    label="Telecharger Excel",
                    data=excel_bytes,
                    file_name="rapport_ventes.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )