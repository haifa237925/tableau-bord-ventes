import pandas as pd
import streamlit as st
import sqlite3
from fpdf import FPDF
import io
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter


def charger_donnees_export():
    try:
        connexion = sqlite3.connect("data/ventes.db")
        df = pd.read_sql("SELECT * FROM ventes_propres", connexion)
        connexion.close()
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
        return df, None
    except Exception as e:
        return None, str(e)


def generer_pdf(df, kpi):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)

    # En-tete
    pdf.set_font("Arial", "B", 20)
    pdf.set_fill_color(31, 92, 153)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 15, "Rapport Analytique des Ventes", ln=True, fill=True, align="C")
    pdf.ln(5)

    # Sous-titre
    pdf.set_font("Arial", "I", 11)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 8, f"Periode : {df['Date'].min().date()} au {df['Date'].max().date()}", ln=True, align="C")
    pdf.cell(0, 8, "Genere automatiquement par Tableau de Bord Predictif des Ventes", ln=True, align="C")
    pdf.ln(8)

    # Section KPI
    pdf.set_font("Arial", "B", 14)
    pdf.set_text_color(31, 92, 153)
    pdf.cell(0, 10, "1. Indicateurs Cles de Performance", ln=True)
    pdf.set_draw_color(31, 92, 153)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(4)

    # Tableau KPI
    kpi_data = [
        ("Chiffre d Affaires Total", f"{kpi['ca_total']:,.2f} DT"),
        ("Marge Totale", f"{kpi['marge_totale']:,.2f} DT"),
        ("Taux de Marge Moyen", f"{kpi['taux_marge_moyen']} %"),
        ("CA Moyen par Transaction", f"{kpi['ca_moyen']:,.2f} DT"),
        ("Nombre de Transactions", str(kpi["nb_transactions"])),
        ("Quantite Totale Vendue", str(kpi["quantite_totale"])),
        ("Taux de Croissance", f"{kpi['taux_croissance']} %"),
    ]

    pdf.set_font("Arial", "", 11)
    pdf.set_text_color(0, 0, 0)
    for i, (label, valeur) in enumerate(kpi_data):
        fill = i % 2 == 0
        if fill:
            pdf.set_fill_color(235, 243, 251)
        else:
            pdf.set_fill_color(255, 255, 255)
        pdf.cell(100, 9, label, border=1, fill=True)
        pdf.cell(90, 9, valeur, border=1, fill=True, ln=True)
    pdf.ln(8)

    # Section Top Produits
    pdf.set_font("Arial", "B", 14)
    pdf.set_text_color(31, 92, 153)
    pdf.cell(0, 10, "2. Top 5 Produits par CA", ln=True)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(4)

    pdf.set_font("Arial", "B", 11)
    pdf.set_fill_color(31, 92, 153)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(120, 9, "Produit", border=1, fill=True)
    pdf.cell(70, 9, "CA (DT)", border=1, fill=True, ln=True)

    pdf.set_font("Arial", "", 11)
    pdf.set_text_color(0, 0, 0)
    for i, row in kpi["top_produits"].iterrows():
        fill = i % 2 == 0
        pdf.set_fill_color(235, 243, 251 if fill else 255)
        pdf.cell(120, 9, str(row["Produit"]), border=1, fill=fill)
        pdf.cell(70, 9, f"{row['Chiffre_Affaires']:,.2f}", border=1, fill=fill, ln=True)
    pdf.ln(8)

    # Section Top Regions
    pdf.set_font("Arial", "B", 14)
    pdf.set_text_color(31, 92, 153)
    pdf.cell(0, 10, "3. Performance par Region", ln=True)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(4)

    pdf.set_font("Arial", "B", 11)
    pdf.set_fill_color(31, 92, 153)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(120, 9, "Region", border=1, fill=True)
    pdf.cell(70, 9, "CA (DT)", border=1, fill=True, ln=True)

    pdf.set_font("Arial", "", 11)
    pdf.set_text_color(0, 0, 0)
    for i, row in kpi["top_regions"].iterrows():
        fill = i % 2 == 0
        pdf.set_fill_color(235, 243, 251 if fill else 255)
        pdf.cell(120, 9, str(row["Region"]), border=1, fill=fill)
        pdf.cell(70, 9, f"{row['Chiffre_Affaires']:,.2f}", border=1, fill=fill, ln=True)
    pdf.ln(8)

    # Section Evolution mensuelle
    pdf.set_font("Arial", "B", 14)
    pdf.set_text_color(31, 92, 153)
    pdf.cell(0, 10, "4. Evolution Mensuelle du CA", ln=True)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(4)

    pdf.set_font("Arial", "B", 11)
    pdf.set_fill_color(31, 92, 153)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(120, 9, "Mois", border=1, fill=True)
    pdf.cell(70, 9, "CA (DT)", border=1, fill=True, ln=True)

    pdf.set_font("Arial", "", 11)
    pdf.set_text_color(0, 0, 0)
    for i, row in kpi["ca_par_mois"].iterrows():
        fill = i % 2 == 0
        pdf.set_fill_color(235, 243, 251 if fill else 255)
        pdf.cell(120, 9, str(row["Mois"]), border=1, fill=fill)
        pdf.cell(70, 9, f"{row['Chiffre_Affaires']:,.2f}", border=1, fill=fill, ln=True)

    # Pied de page
    pdf.ln(10)
    pdf.set_font("Arial", "I", 9)
    pdf.set_text_color(150, 150, 150)
    pdf.cell(0, 8, "Rapport genere par : Haifa Helaoui, Khalil Abdelli, Fatma Jlassi", ln=True, align="C")
    pdf.cell(0, 8, "Encadrant : Aymen Louati - Projet Academique 2024/2025", ln=True, align="C")

    # Return INSIDE the function
    output = pdf.output(dest="S")
    if isinstance(output, str):
        return output.encode("latin-1", errors="replace")
    return bytes(output)


def generer_excel(df, kpi):
    output = io.BytesIO()
    wb = openpyxl.Workbook()

    header_font = Font(bold=True, color="FFFFFF", size=12)
    header_fill = PatternFill(start_color="1F5C99", end_color="1F5C99", fill_type="solid")
    alt_fill = PatternFill(start_color="EBF3FB", end_color="EBF3FB", fill_type="solid")
    center = Alignment(horizontal="center", vertical="center")
    title_font = Font(bold=True, size=14, color="1F5C99")

    # Feuille 1 : Donnees
    ws1 = wb.active
    ws1.title = "Donnees"
    ws1["A1"] = "Donnees de Ventes Nettoyees"
    ws1["A1"].font = title_font
    ws1.merge_cells("A1:I1")
    ws1["A1"].alignment = center
    ws1.row_dimensions[1].height = 30

    headers = list(df.columns)
    for j, h in enumerate(headers, 1):
        cell = ws1.cell(row=2, column=j, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = center

    for i, row in enumerate(df.values, 3):
        for j, val in enumerate(row, 1):
            cell = ws1.cell(row=i, column=j, value=str(val) if not pd.isna(val) else "")
            if i % 2 == 1:
                cell.fill = alt_fill

    for col in ws1.columns:
        max_len = max(len(str(cell.value or "")) for cell in col)
        ws1.column_dimensions[get_column_letter(col[0].column)].width = min(max_len + 4, 30)

    # Feuille 2 : KPI
    ws2 = wb.create_sheet("KPI")
    ws2["A1"] = "Indicateurs Cles de Performance"
    ws2["A1"].font = title_font
    ws2.merge_cells("A1:B1")
    ws2["A1"].alignment = center
    ws2.row_dimensions[1].height = 30

    for j, h in enumerate(["Indicateur", "Valeur"], 1):
        cell = ws2.cell(row=2, column=j, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = center

    kpi_rows = [
        ("CA Total (DT)", kpi["ca_total"]),
        ("Marge Totale (DT)", kpi["marge_totale"]),
        ("Taux de Marge (%)", kpi["taux_marge_moyen"]),
        ("CA Moyen / Transaction (DT)", kpi["ca_moyen"]),
        ("Nb Transactions", kpi["nb_transactions"]),
        ("Quantite Totale", kpi["quantite_totale"]),
        ("Taux de Croissance (%)", kpi["taux_croissance"]),
    ]

    for i, (label, valeur) in enumerate(kpi_rows, 3):
        ws2.cell(row=i, column=1, value=label)
        ws2.cell(row=i, column=2, value=valeur)
        if i % 2 == 1:
            ws2.cell(row=i, column=1).fill = alt_fill
            ws2.cell(row=i, column=2).fill = alt_fill

    ws2.column_dimensions["A"].width = 35
    ws2.column_dimensions["B"].width = 20

    # Feuille 3 : Top Produits
    ws3 = wb.create_sheet("Top Produits")
    ws3["A1"] = "Top Produits par CA"
    ws3["A1"].font = title_font
    ws3.merge_cells("A1:B1")
    ws3["A1"].alignment = center

    for j, h in enumerate(["Produit", "CA (DT)"], 1):
        cell = ws3.cell(row=2, column=j, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = center

    for i, row in enumerate(kpi["top_produits"].values, 3):
        ws3.cell(row=i, column=1, value=row[0])
        ws3.cell(row=i, column=2, value=row[1])
        if i % 2 == 1:
            ws3.cell(row=i, column=1).fill = alt_fill
            ws3.cell(row=i, column=2).fill = alt_fill

    ws3.column_dimensions["A"].width = 30
    ws3.column_dimensions["B"].width = 20

    # Feuille 4 : Evolution Mensuelle
    ws4 = wb.create_sheet("Evolution Mensuelle")
    ws4["A1"] = "Evolution du CA par Mois"
    ws4["A1"].font = title_font
    ws4.merge_cells("A1:B1")
    ws4["A1"].alignment = center

    for j, h in enumerate(["Mois", "CA (DT)"], 1):
        cell = ws4.cell(row=2, column=j, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = center

    for i, row in enumerate(kpi["ca_par_mois"].values, 3):
        ws4.cell(row=i, column=1, value=str(row[0]))
        ws4.cell(row=i, column=2, value=row[1])
        if i % 2 == 1:
            ws4.cell(row=i, column=1).fill = alt_fill
            ws4.cell(row=i, column=2).fill = alt_fill

    ws4.column_dimensions["A"].width = 20
    ws4.column_dimensions["B"].width = 20

    wb.save(output)
    return output.getvalue()