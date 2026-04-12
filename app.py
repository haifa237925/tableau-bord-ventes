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
    st.header("🧹 Nettoyage des données")

    if "df" not in st.session_state:
        st.warning("⚠️ Veuillez d'abord importer un fichier CSV dans la section 'Importation des données'.")
    else:
        from nettoyage import detecter_anomalies, nettoyer_donnees, sauvegarder_donnees_propres, afficher_rapport

        df = st.session_state["df"]

        rapport = detecter_anomalies(df)

        st.subheader("🔍 Anomalies détectées")
        st.write(f"- Valeurs manquantes : **{rapport['total_manquantes']}**")
        st.write(f"- Doublons : **{rapport['total_doublons']}**")
        st.write(f"- Quantités négatives : **{rapport['quantites_negatives']}**")

        if st.button("🧹 Lancer le nettoyage"):
            df_propre = nettoyer_donnees(df)
            succes, erreur = sauvegarder_donnees_propres(df_propre)

            if succes:
                st.session_state["df_propre"] = df_propre
                st.success("✅ Données nettoyées et sauvegardées dans SQLite !")
                afficher_rapport(df, df_propre, rapport)
            else:
                st.error(f"Erreur SQLite : {erreur}")

elif page == "Analyse & KPI":
    st.header("📈 Analyse & KPI")

    if "df_propre" not in st.session_state:
        st.warning("⚠️ Veuillez d'abord importer et nettoyer vos données.")
    else:
        from kpi import calculer_kpi, calculer_croissance
        from pages.analyse import afficher_kpi, afficher_graphiques

        df = st.session_state["df_propre"]
        kpi = calculer_kpi(df)
        croissance = calculer_croissance(df)

        afficher_kpi(kpi, croissance)
        st.divider()
        afficher_graphiques(df)

elif page == "Prévision":
    st.header("🔮 Prévision des ventes")
    st.info("Cette section sera développée au Sprint 3.")

elif page == "Export":
    st.header("📤 Export des résultats")
    st.info("Cette section sera développée au Sprint 4.")