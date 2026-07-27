"""Genera el informe final del proyecto en formato Microsoft Word (.docx) profesional."""

from __future__ import annotations

import csv
from pathlib import Path
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

ROOT = Path(__file__).resolve().parents[1]
PANEL_CSV = ROOT / "data" / "processed" / "panel_data.csv"
MODEL_CSV = ROOT / "outputs" / "tables" / "model_results.csv"
OUT_DOCX = ROOT / "outputs" / "reports" / "informe_final.docx"
PUBLIC_DOCX = ROOT / "public" / "informe_final.docx"

# Color Palette: Deep Navy (#1F497D), Accent Blue (#2E75B6), Dark Neutral (#262626), Soft Gray Shading (#F2F2F2)
COLOR_NAVY = RGBColor(0x1F, 0x49, 0x7D)
COLOR_BLUE = RGBColor(0x2E, 0x75, 0xB6)
COLOR_DARK = RGBColor(0x26, 0x26, 0x26)
COLOR_WHITE = RGBColor(0xFF, 0xFF, 0xFF)

def set_cell_background(cell, hex_color: str):
    shading_xml = f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>'
    cell._tc.get_or_add_tcPr().append(parse_xml(shading_xml))

def set_table_borders(table):
    tblPr = table._tbl.tblPr
    borders_xml = f'''
    <w:tblBorders {nsdecls("w")}>
        <w:top w:val="single" w:sz="4" w:space="0" w:color="D3D3D3"/>
        <w:left w:val="none"/>
        <w:bottom w:val="single" w:sz="8" w:space="0" w:color="1F497D"/>
        <w:right w:val="none"/>
        <w:insideH w:val="single" w:sz="4" w:space="0" w:color="E0E0E0"/>
        <w:insideV w:val="none"/>
    </w:tblBorders>
    '''
    tblPr.append(parse_xml(borders_xml))

def add_heading_1(doc, text: str):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(16)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.font.name = 'Calibri'
    run.font.size = Pt(16)
    run.font.bold = True
    run.font.color.rgb = COLOR_NAVY
    return p

def add_heading_2(doc, text: str):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.font.name = 'Calibri'
    run.font.size = Pt(13)
    run.font.bold = True
    run.font.color.rgb = COLOR_BLUE
    return p

def add_body_paragraph(doc, text: str, bold_prefix: str = None):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.15
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        r_pre.font.name = 'Calibri'
        r_pre.font.size = Pt(11)
        r_pre.font.bold = True
        r_pre.font.color.rgb = COLOR_DARK
    run = p.add_run(text)
    run.font.name = 'Calibri'
    run.font.size = Pt(11)
    run.font.color.rgb = COLOR_DARK
    return p

def add_callout(doc, text: str, title: str = "HALLAZGO CLAVE"):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = table.cell(0, 0)
    set_cell_background(cell, "F2F4F7")
    
    # Left border only (thick blue border)
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = parse_xml(f'''
    <w:tcBorders {nsdecls("w")}>
        <w:top w:val="none"/>
        <w:left w:val="single" w:sz="24" w:space="0" w:color="1F497D"/>
        <w:bottom w:val="none"/>
        <w:right w:val="none"/>
    </w:tcBorders>
    ''')
    tcPr.append(tcBorders)
    
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.left_indent = Inches(0.1)
    p.paragraph_format.right_indent = Inches(0.1)
    
    r_title = p.add_run(f"📌 {title}\n")
    r_title.font.name = 'Calibri'
    r_title.font.size = Pt(10.5)
    r_title.font.bold = True
    r_title.font.color.rgb = COLOR_NAVY
    
    r_text = p.add_run(text)
    r_text.font.name = 'Calibri'
    r_text.font.size = Pt(10.5)
    r_text.font.italic = True
    r_text.font.color.rgb = COLOR_DARK
    
    doc.add_paragraph().paragraph_format.space_after = Pt(6)

def main():
    doc = Document()
    
    # Set Margins (1 inch)
    for section in doc.sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)
        
    # --- PORTADA / TITULO ---
    p_inst = doc.add_paragraph()
    p_inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_inst.paragraph_format.space_before = Pt(12)
    p_inst.paragraph_format.space_after = Pt(2)
    r_inst = p_inst.add_run("UNIVERSIDAD TÉCNICA DE COTOPAXI")
    r_inst.font.name = 'Calibri'
    r_inst.font.size = Pt(14)
    r_inst.font.bold = True
    r_inst.font.color.rgb = COLOR_NAVY
    
    p_prog = doc.add_paragraph()
    p_prog.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_prog.paragraph_format.space_after = Pt(24)
    r_prog = p_prog.add_run("CARRERA DE ECONOMÍA — OCTAVO SEMESTRE\nAsignatura: Análisis del Contexto Nacional y Global")
    r_prog.font.name = 'Calibri'
    r_prog.font.size = Pt(11)
    r_prog.font.color.rgb = COLOR_BLUE

    # Title Box
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(18)
    p_title.paragraph_format.space_after = Pt(12)
    r_title = p_title.add_run("INFORME INTEGRADOR DE INVESTIGACIÓN\nANÁLISIS DE LA DEUDA PÚBLICA Y EL RIESGO PAÍS EN ECUADOR Y ECONOMÍAS DE COMPARACIÓN (2015–2025)")
    r_title.font.name = 'Calibri'
    r_title.font.size = Pt(18)
    r_title.font.bold = True
    r_title.font.color.rgb = COLOR_NAVY
    
    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(36)
    r_sub = p_sub.add_run("Evaluación Macrofiscal Comparativa: Ecuador, Colombia, Perú y Chile")
    r_sub.font.name = 'Calibri'
    r_sub.font.size = Pt(12)
    r_sub.font.italic = True
    r_sub.font.color.rgb = COLOR_DARK
    
    # Metadata Block
    p_meta = doc.add_paragraph()
    p_meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_meta.paragraph_format.space_after = Pt(36)
    r_meta = p_meta.add_run("Fecha de Emisión: 27 de Julio de 2026\nRepositorio Oficial: github.com/gabrielatoalombo/deuda")
    r_meta.font.name = 'Calibri'
    r_meta.font.size = Pt(10)
    r_meta.font.color.rgb = COLOR_DARK
    
    doc.add_page_break()

    # --- SECCIÓN 1: RESUMEN EJECUTIVO ---
    add_heading_1(doc, "1. Resumen Ejecutivo")
    add_body_paragraph(
        doc,
        "El presente informe ofrece un análisis exhaustivo y cuantificable sobre la evolución de la deuda pública y su relación con la prima de riesgo soberano (medida mediante el índice EMBIG) para Ecuador, Colombia, Perú y Chile durante el decenio 2015–2025. Utilizando bases de datos armonizadas del Fondo Monetario Internacional (FMI WEO) y del Banco Central de Reserva del Perú (BCRPData), el estudio examina la capacidad de resistencia macrofiscal de cada economía ante choques globales como la caída de precios de materias primas y la crisis del COVID-19."
    )
    add_body_paragraph(
        doc,
        "Los datos revelan que la deuda pública de Ecuador escaló desde el 36.44% del PIB en 2015 hasta un pico del 63.55% en 2020, estabilizándose en torno al 54.42% hacia 2025. A pesar de contar con una razón de deuda moderada en comparación regional, la prima de riesgo país de Ecuador promedió 1,146.46 puntos básicos (pbs), contrastando drásticamente con Colombia (272.63 pbs), Perú (168.08 pbs) y Chile (147.01 pbs). Se concluye que en régimen de dolarización oficial la ausencia de flexibilidad monetaria intensifica el castigo de los mercados frente a la incertidumbre fiscal."
    )
    
    add_callout(
        doc,
        "Aunque la ratio Deuda/PIB de Ecuador (54.4% en 2025) es inferior a la de Colombia (59.9%), su riesgo país (953 pbs) triplica al colombiano (311 pbs). Esto demuestra que en dolarización, la prima de riesgo penaliza severamente la rigidez de liquidez y la percepción de solvencia soberana.",
        "CONCLUSIÓN EJECUTIVA PRINCIPAL"
    )

    # --- SECCIÓN 2: PLANTEAMIENTO DEL PROBLEMA Y OBJETIVOS ---
    add_heading_1(doc, "2. Planteamiento del Problema y Objetivos")
    add_heading_2(doc, "2.1 Problema Económico")
    add_body_paragraph(
        doc,
        "La sostenibilidad de la deuda pública y el costo del financiamiento soberano representan determinantes vitales para la estabilidad económica y el espacio fiscal. En Ecuador, la adopción de la dolarización en el año 2000 eliminó la posibilidad de financiar el déficit mediante emisión monetaria o depreciación cambiaria, haciendo que la solvencia del Estado dependa estrictamente de la disciplina fiscal, el endeudamiento externo y el comportamiento de la balanza de pagos."
    )
    add_body_paragraph(
        doc,
        "¿Cómo se relacionó la evolución de la deuda pública con el riesgo país en Ecuador, Colombia, Perú y Chile entre 2015 y 2025, y qué diferencias se observan entre estas economías?",
        "Pregunta Central de Investigación: "
    )

    add_heading_2(doc, "2.2 Objetivos del Estudio")
    add_body_paragraph(doc, "Analizar comparativamente la relación entre la deuda pública y el riesgo país en Ecuador, Colombia, Perú y Chile entre 2015 y 2025.", "Objetivo General: ")
    add_body_paragraph(doc, "Describir la evolución anual de la deuda pública bruta (% del PIB) y del riesgo país (EMBIG) para las cuatro economías seleccionadas.", "Objetivo Específico 1: ")
    add_body_paragraph(doc, "Evaluar el impacto de variables macroeconómicas de contexto (balance fiscal, crecimiento del PIB e inflación) en la dinamica fiscal subregional.", "Objetivo Específico 2: ")
    add_body_paragraph(doc, "Estimador la asociación empírica exploratoria mediante regresión econométrica de panel entre la deuda pública y la prima de riesgo soberano.", "Objetivo Específico 3: ")

    # --- SECCIÓN 3: METODOLOGÍA Y FUENTES ---
    add_heading_1(doc, "3. Metodología y Fuentes de Datos")
    add_body_paragraph(
        doc,
        "La investigación aplica un enfoque cuantitativo, descriptivo y comparativo sustentado en un panel de datos anuales (país-año) con 44 observaciones para variables macrofiscales (2015–2025) y 42 observaciones comparables para el riesgo país EMBIG (2017–2025 para Chile por disponibilidad)."
    )
    
    # Tabla de Fuentes
    table_src = doc.add_table(rows=5, cols=4)
    table_src.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table_src)
    
    headers_src = ["Indicador", "Unidad", "Fuente Oficial", "Periodo"]
    for i, h in enumerate(headers_src):
        cell = table_src.cell(0, i)
        set_cell_background(cell, "1F497D")
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        r.font.name = 'Calibri'
        r.font.bold = True
        r.font.color.rgb = COLOR_WHITE
        
    src_data = [
        ["Deuda pública bruta del gobierno", "% del PIB", "FMI World Economic Outlook (Abril 2026)", "2015–2025"],
        ["Riesgo país (EMBIG)", "Puntos básicos", "BCRPData (Promedio anual de series diarias/mensuales)", "2015–2025 (Chile 2017–25)"],
        ["Balance fiscal del gobierno general", "% del PIB", "FMI World Economic Outlook (Abril 2026)", "2015–2025"],
        ["Crecimiento real del PIB / Inflación", "% anual", "FMI World Economic Outlook (Abril 2026)", "2015–2025"],
    ]
    for row_idx, data_row in enumerate(src_data, start=1):
        bg = "F9FAFC" if row_idx % 2 == 1 else "FFFFFF"
        for col_idx, text in enumerate(data_row):
            cell = table_src.cell(row_idx, col_idx)
            set_cell_background(cell, bg)
            p = cell.paragraphs[0]
            r = p.add_run(text)
            r.font.name = 'Calibri'
            r.font.size = Pt(9.5)
            r.font.color.rgb = COLOR_DARK
            
    doc.add_paragraph().paragraph_format.space_after = Pt(6)

    # --- SECCIÓN 4: ANÁLISIS DE RESULTADOS ---
    add_heading_1(doc, "4. Análisis Económico Comparativo")
    
    add_heading_2(doc, "4.1 Ecuador: Dolarización, Vulnerabilidad Fiscal y Riesgo Elevado")
    add_body_paragraph(
        doc,
        "La trayectoria de la deuda pública en Ecuador estuvo marcada por un fuerte crecimiento entre 2015 (36.44% del PIB) y 2020 (63.55% del PIB), provocado por la persistencia de déficits fiscales y el impacto del COVID-19. Tras la reestructuración de los bonos Global en 2020 y acuerdos con organismos multilaterales, la ratio deuda/PIB se redujo gradualmente al 54.42% en 2025. No obstante, el EMBIG promedió 1,146.46 pbs en el periodo, alcanzando picos de 2,371.91 pbs en 2020 y 1,774.72 pbs en 2023 debido a la constante incertidumbre política y a la imposibilidad de amortiguar liquidez externamente."
    )

    add_heading_2(doc, "4.2 Colombia: Flexibilidad Cambiaria y Ajuste Progresivo")
    add_body_paragraph(
        doc,
        "La deuda colombiana transitó del 50.38% del PIB en 2015 al 65.27% en 2020, convergiendo al 59.87% en 2025. El riesgo país se mantuvo relativamente moderado (promedio de 272.63 pbs), respaldado por la regla fiscal y el marco de metas de inflación del Banco de la República, aunque registró presiones en 2022 (394.58 pbs) debido a la inflación global y la volatilidad del crudo."
    )

    add_heading_2(doc, "4.3 Perú: Fortalecimiento Macrofiscal y Bajo Riesgo")
    add_body_paragraph(
        doc,
        "Perú ostenta el mejor perfil fiscal de la región, con una deuda pública promedio de solo 29.15% del PIB (30.23% en 2025) y un riesgo país promedio de 168.08 pbs. El sólido nivel de reservas internacionales y un fondo de estabilización fiscal le permitieron amortiguar choques sin comprometer su credibilidad crediticia."
    )

    add_heading_2(doc, "4.4 Chile: Crecimiento Controlado de Deuda con Máxima Solvencia")
    add_body_paragraph(
        doc,
        "Aunque la deuda pública de Chile se duplicó desde el 17.38% en 2015 hasta el 41.77% del PIB en 2025, el país mantiene la menor prima de riesgo del grupo (147.01 pbs promedio; 112.95 pbs en 2025), apoyado en mercados profundos de capitales locales y la solidez institucional de sus fondos soberanos."
    )

    # Tabla Completa de Panel
    add_heading_2(doc, "4.5 Resumen Estadístico de Panel (2015–2025)")
    
    if PANEL_CSV.exists():
        panel_rows = []
        with PANEL_CSV.open(encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            for r in reader:
                panel_rows.append(r)
                
        # Aggregate by country
        summary_dict = {}
        for r in panel_rows:
            c = r["country"]
            if c not in summary_dict:
                summary_dict[c] = {"deuda": [], "riesgo": [], "growth": [], "inf": []}
            if r["deuda_pib"]: summary_dict[c]["deuda"].append(float(r["deuda_pib"]))
            if r["riesgo_pais"]: summary_dict[c]["riesgo"].append(float(r["riesgo_pais"]))
            if r["crecimiento_pib"]: summary_dict[c]["growth"].append(float(r["crecimiento_pib"]))
            if r["inflacion"]: summary_dict[c]["inf"].append(float(r["inflacion"]))
            
        table_stat = doc.add_table(rows=5, cols=6)
        table_stat.alignment = WD_TABLE_ALIGNMENT.CENTER
        set_table_borders(table_stat)
        
        headers_stat = ["País", "Deuda Prom. (% PIB)", "Deuda Máx. 2020", "EMBIG Prom. (pbs)", "PIB Prom. (%)", "Inflación Prom. (%)"]
        for i, h in enumerate(headers_stat):
            cell = table_stat.cell(0, i)
            set_cell_background(cell, "1F497D")
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(h)
            r.font.name = 'Calibri'
            r.font.bold = True
            r.font.color.rgb = COLOR_WHITE
            
        for row_idx, (c_name, stats) in enumerate(sorted(summary_dict.items()), start=1):
            bg = "F9FAFC" if row_idx % 2 == 1 else "FFFFFF"
            d_avg = f"{sum(stats['deuda'])/len(stats['deuda']):.2f}%" if stats['deuda'] else "N/A"
            d_max = f"{max(stats['deuda']):.2f}%" if stats['deuda'] else "N/A"
            r_avg = f"{sum(stats['riesgo'])/len(stats['riesgo']):.2f}" if stats['riesgo'] else "N/A"
            g_avg = f"{sum(stats['growth'])/len(stats['growth']):.2f}%" if stats['growth'] else "N/A"
            i_avg = f"{sum(stats['inf'])/len(stats['inf']):.2f}%" if stats['inf'] else "N/A"
            
            row_data = [c_name, d_avg, d_max, r_avg, g_avg, i_avg]
            for col_idx, text in enumerate(row_data):
                cell = table_stat.cell(row_idx, col_idx)
                set_cell_background(cell, bg)
                p = cell.paragraphs[0]
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER if col_idx > 0 else WD_ALIGN_PARAGRAPH.LEFT
                r = p.add_run(text)
                r.font.name = 'Calibri'
                r.font.size = Pt(9.5)
                r.font.color.rgb = COLOR_DARK

    doc.add_paragraph().paragraph_format.space_after = Pt(6)

    # --- SECCIÓN 5: ANÁLISIS ECONOMÉTRICO ---
    add_heading_1(doc, "5. Estimación Econométrica Exploratoria")
    add_body_paragraph(
        doc,
        "Con el objetivo de cuantificar la asociación empírica entre el nivel de endeudamiento público y el riesgo país, se estimó un modelo de regresión lineal OLS sobre la base de datos de panel (42 observaciones válidas):"
    )
    
    add_callout(
        doc,
        "Riesgo País (EMBIG) = -364.26 + 18.54 × Deuda Pública (% PIB)\n[Estadístico t = 3.63,  R² = 0.2479,  N = 42]",
        "RESULTADO DE ESTIMACIÓN OLS"
    )
    
    add_body_paragraph(
        doc,
        "La estimación indica que, en promedio para el conjunto de economías andinas evaluadas, un incremento de 1 punto porcentual en la razón Deuda/PIB se encuentra asociado con un aumento de 18.54 puntos básicos en la prima de riesgo EMBIG. Este resultado confirma que los mercados internacionales monitorean la acumulación de obligaciones brutas como un determinante primordial de solvencia soberana."
    )

    # --- SECCIÓN 6: CONCLUSIONES Y RECOMENDACIONES ---
    add_heading_1(doc, "6. Conclusiones y Recomendaciones de Política Fiscal")
    add_body_paragraph(doc, "La dolarización en Ecuador brinda estabilidad de precios (inflación promedio de 1.25%), pero elimina grados de libertad monetarios. La solvencia fiscal se convierte en la única garantía frente a los mercados internacionales.", "1. Centralidad de la Solvencia en Dolarización: ")
    add_body_paragraph(doc, "El castigo del riesgo país en Ecuador obedece no solo al saldo de la deuda, sino a la falta de liquidez del Tesoro y la inestabilidad institucional. Países con mayor deuda pero mejor arquitectura institucional logran financiamiento significativamente más económico.", "2. Brecha Institucional de Riesgo: ")
    add_body_paragraph(doc, "Es imperativo institucionalizar reglas fiscales de responsabilidad fiscal que limiten el crecimiento del gasto corriente y establezcan un fondo de estabilización de ingresos petroleros.", "3. Consolidación Fiscal Gradual: ")
    add_body_paragraph(doc, "Promover el desarrollo de instrumentos de deuda interna y fortalecer las reservas internacionales del Banco Central para mitigar la dependencia de choques externos.", "4. Profundización Financiera Local: ")

    # Save
    OUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    PUBLIC_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT_DOCX)
    doc.save(PUBLIC_DOCX)
    print(f"Informe Word generado con éxito en:\n - {OUT_DOCX}\n - {PUBLIC_DOCX}")

if __name__ == "__main__":
    main()
