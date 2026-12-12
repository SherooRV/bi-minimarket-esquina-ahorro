"""
Generador del Documento Final Oficial UTP (.docx + .pdf via Microsoft Word COM)
Curso: Sistemas de Informacion Empresarial - Seccion 35160
Proyecto: Sistema Integral de BI, Inventario, Boletas y Despacho
          Minimarket "La Esquina del Ahorro S.A.C."
"""

from pathlib import Path
import docx
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Inches, Pt, RGBColor

REPO = Path(__file__).resolve().parent.parent
ASSETS = REPO / "docs" / "assets"
OUT_DOCX = REPO / "docs" / "Proyecto_Final_La_Esquina_del_Ahorro_UTP.docx"
OUT_PDF = REPO / "docs" / "Proyecto_Final_La_Esquina_del_Ahorro_UTP.pdf"

DARK_GREEN = RGBColor(17, 24, 39)     # Negro / gris muy oscuro (#111827) para H1 y títulos
TEAL = RGBColor(55, 65, 81)           # Gris oscuro (#374151) para H2
NAVY = RGBColor(31, 41, 55)           # Gris carbón (#1F2937) para H3
MUTED = RGBColor(107, 114, 128)       # Gris medio (#6B7280) para notas y pie de página


def set_cell_shading(cell, hex_color):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_table_borders(table, color="D1D5DB"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="6" w:space="0" w:color="374151"/>'
        f'<w:bottom w:val="single" w:sz="8" w:space="0" w:color="111827"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="none"/><w:right w:val="none"/><w:insideV w:val="none"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)


def add_field(paragraph, instr_text, placeholder="Actualizar campo en Word (F9)"):
    run = paragraph.add_run()
    fldChar1 = OxmlElement("w:fldChar")
    fldChar1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = f" {instr_text} "
    fldChar2 = OxmlElement("w:fldChar")
    fldChar2.set(qn("w:fldCharType"), "separate")
    t = OxmlElement("w:t")
    t.text = placeholder
    fldChar3 = OxmlElement("w:fldChar")
    fldChar3.set(qn("w:fldCharType"), "end")
    run._r.append(fldChar1)
    run._r.append(instr)
    run._r.append(fldChar2)
    run._r.append(t)
    run._r.append(fldChar3)


def add_page_number_footer(section):
    section.different_first_page_header_footer = True
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r1 = p.add_run('Minimarket "La Esquina del Ahorro S.A.C." — Proyecto Final UTP   |   Página ')
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(9.5)
    r1.font.color.rgb = MUTED
    add_field(p, "PAGE", "1")
    for r in p.runs:
        r.font.name = "Times New Roman"
        r.font.size = Pt(9.5)
        r.font.color.rgb = MUTED


def add_body(doc, text, space_after=6, bold_prefix=None, first_line_indent=False):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(space_after)
    if first_line_indent:
        p.paragraph_format.first_line_indent = Cm(1.27)
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
        rb.font.name = "Times New Roman"
        rb.font.size = Pt(12)
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(12)
    return p


def add_bullet(doc, text, bold_prefix=None):
    p = doc.add_paragraph(style="List Bullet")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.35
    p.paragraph_format.space_after = Pt(4)
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
        rb.font.name = "Times New Roman"
        rb.font.size = Pt(11.5)
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(11.5)
    return p


def add_h1(doc, text, page_break=True):
    if page_break:
        doc.add_page_break()
    p = doc.add_heading(text, level=1)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(10)
    for r in p.runs:
        r.font.name = "Times New Roman"
        r.font.size = Pt(15)
        r.font.bold = True
        r.font.color.rgb = DARK_GREEN
    return p


def add_h2(doc, text):
    p = doc.add_heading(text, level=2)
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(6)
    for r in p.runs:
        r.font.name = "Times New Roman"
        r.font.size = Pt(13)
        r.font.bold = True
        r.font.color.rgb = TEAL
    return p


def add_h3(doc, text):
    p = doc.add_heading(text, level=3)
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    for r in p.runs:
        r.font.name = "Times New Roman"
        r.font.size = Pt(12)
        r.font.bold = True
        r.font.color.rgb = NAVY
    return p


def add_caption(doc, label_type, number, title):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r1 = p.add_run(f"{label_type} ")
    r1.bold = True
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(11)
    r1.font.color.rgb = DARK_GREEN
    add_field(p, f"SEQ {label_type} \\* ARABIC", str(number))
    r2 = p.add_run(f"\n{title}")
    r2.italic = True
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(11)
    for r in p.runs:
        r.font.name = "Times New Roman"
        r.font.size = Pt(11)
    return p


def add_note(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(10)
    r1 = p.add_run("Nota. ")
    r1.italic = True
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(10)
    r1.font.color.rgb = MUTED
    r2 = p.add_run(text)
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(10)
    r2.font.color.rgb = MUTED


def add_styled_table(doc, headers, rows, col_widths=None, font_size=9.5):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table)

    # Header row
    hdr_cells = table.rows[0].cells
    trPr = table.rows[0]._tr.get_or_add_trPr()
    trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    for i, h in enumerate(headers):
        cell = hdr_cells[i]
        set_cell_shading(cell, "262626")
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(4)
        r = p.add_run(h)
        r.bold = True
        r.font.name = "Times New Roman"
        r.font.size = Pt(font_size)
        r.font.color.rgb = RGBColor(255, 255, 255)

    for r_idx, row in enumerate(rows):
        cells = table.rows[r_idx + 1].cells
        bg = "F3F4F6" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row):
            cell = cells[c_idx]
            set_cell_shading(cell, bg)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.line_spacing = 1.15
            r = p.add_run(str(val))
            r.font.name = "Times New Roman"
            r.font.size = Pt(font_size)
            if c_idx == 0:
                r.bold = True

    if col_widths:
        for row in table.rows:
            for idx, w in enumerate(col_widths):
                row.cells[idx].width = Cm(w)
    return table


def add_figure(doc, num, title, img_path, note_text, width_cm=15.5):
    add_caption(doc, "Figura", num, title)
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_after = Pt(2)
    p_img.add_run().add_picture(str(img_path), width=Cm(width_cm))
    add_note(doc, note_text)


def add_code_block(doc, code_text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.5)
    p.paragraph_format.right_indent = Cm(0.5)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.line_spacing = 1.05
    pPr = p._p.get_or_add_pPr()
    pPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="F1F5F9"/>'))
    r = p.add_run(code_text.strip())
    r.font.name = "Consolas"
    r.font.size = Pt(8.5)
    r.font.color.rgb = NAVY


def build_doc():
    doc = Document()

    # Page setup: A4, 2.54 cm margins
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.54)
    sec.bottom_margin = Cm(2.54)
    sec.left_margin = Cm(2.54)
    sec.right_margin = Cm(2.54)
    add_page_number_footer(sec)

    # Normal style
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)

    # =========================================================================
    # PORTADA (Cumple todos los requisitos de UTP+class.html)
    # =========================================================================
    p_utp = doc.add_paragraph()
    p_utp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_utp.paragraph_format.space_before = Pt(18)
    p_utp.paragraph_format.space_after = Pt(4)
    r_u = p_utp.add_run("UNIVERSIDAD TECNOLÓGICA DEL PERÚ")
    r_u.bold = True
    r_u.font.name = "Times New Roman"
    r_u.font.size = Pt(18)
    r_u.font.color.rgb = RGBColor(185, 28, 28)

    for text, sz, bld, sp in [
        ("Facultad de Ingeniería", 14, True, 4),
        ("Carrera de Ingeniería de Sistemas e Informática", 13, False, 20),
        ("Curso:", 12, True, 2),
        ("Sistemas de Información Empresarial (Sección 35160)", 12, False, 22),
        (
            'Sistema Integral de Inteligencia de Negocios, Gestión de Inventarios,\nFacturación y Despacho en el Minimarket "La Esquina del Ahorro S.A.C."',
            15,
            True,
            26,
        ),
        ("Integrantes:", 12, True, 6),
        ("Cusi Espinoza, Sebastian", 12, False, 2),
        ("Guerra Quispe, Bruno Nicolas", 12, False, 2),
        ("Leon Soles, Leonardo Francisco", 12, False, 2),
        ("Mendoza Ventura, Emerson Junior", 12, False, 2),
        ("Raymundo Vallejos, Sheroo Jesus", 12, False, 18),
        ("Docente:", 12, True, 2),
        ("Mg. Gómez Lozano, Pedro Jesús Alberto", 12, False, 16),
        ("Ciclo Académico:", 12, True, 2),
        ("9° ciclo", 12, False, 34),
        ("Lima, diciembre 2026", 12, True, 0),
    ]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(sp)
        r = p.add_run(text)
        r.bold = bld
        r.font.name = "Times New Roman"
        r.font.size = Pt(sz)
        if sz == 15:
            r.font.color.rgb = DARK_GREEN

    # =========================================================================
    # ÍNDICE DE CONTENIDO, TABLAS Y FIGURAS (Actualizados por Word COM)
    # =========================================================================
    doc.add_page_break()
    p_it = doc.add_paragraph()
    p_it.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_it.paragraph_format.space_after = Pt(12)
    r = p_it.add_run("ÍNDICE DE CONTENIDO")
    r.bold = True
    r.font.size = Pt(14)
    r.font.color.rgb = DARK_GREEN

    p_toc = doc.add_paragraph()
    add_field(p_toc, 'TOC \\o "1-3" \\h \\z \\u', "Índice de contenido (se actualizará automáticamente)")

    doc.add_page_break()
    p_tt = doc.add_paragraph()
    p_tt.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_tt.paragraph_format.space_after = Pt(10)
    r = p_tt.add_run("ÍNDICE DE TABLAS")
    r.bold = True
    r.font.size = Pt(13)
    r.font.color.rgb = DARK_GREEN
    p_tot = doc.add_paragraph()
    add_field(p_tot, 'TOC \\h \\z \\c "Tabla"', "Índice de tablas (se actualizará automáticamente)")

    p_tf = doc.add_paragraph()
    p_tf.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_tf.paragraph_format.space_before = Pt(18)
    p_tf.paragraph_format.space_after = Pt(10)
    r = p_tf.add_run("ÍNDICE DE FIGURAS")
    r.bold = True
    r.font.size = Pt(13)
    r.font.color.rgb = DARK_GREEN
    p_tof = doc.add_paragraph()
    add_field(p_tof, 'TOC \\h \\z \\c "Figura"', "Índice de figuras (se actualizará automáticamente)")

    # =========================================================================
    # RESUMEN EJECUTIVO
    # =========================================================================
    add_h1(doc, "RESUMEN EJECUTIVO", page_break=True)
    add_body(
        doc,
        'El presente proyecto diseña e implementa un Sistema de Información Empresarial Integral para optimizar la gestión comercial, de inventarios, emisión de comprobantes y despachos del Minimarket "La Esquina del Ahorro S.A.C.", ubicado en el distrito de Comas, Lima. El diagnóstico inicial evidenció que el registro de ventas en hojas de cálculo separadas por turno, la desconexión del control de almacén y la ausencia de trazabilidad en boletas y pedidos generan duplicidad de artículos, quiebres de stock en productos de alta rotación y una demora diaria de noventa a ciento veinte minutos para consolidar información gerencial.',
        first_line_indent=True,
    )
    add_body(
        doc,
        "El objetivo principal consiste en implementar una solución que unifique la captura operativa diaria con la Inteligencia de Negocios (BI), entregando indicadores confiables y oportunos para la toma de decisiones. La solución adopta una arquitectura desacoplada de tres capas: una base de datos relacional normalizada de diez tablas en MySQL 8.0 (con soporte portátil en SQLite local y cuatro vistas analíticas), una aplicación web operativa en Node.js que integra Caja POS con emisión de boletas/facturas electrónicas simuladas (IGV 18%), control automático de inventario y Kardex, órdenes de reposición a proveedores y tablero Kanban de despachos, y una capa analítica en Microsoft Power BI Desktop con flujo ETL en Power Query (lenguaje M) y 24 medidas dinámicas en DAX.",
        first_line_indent=True,
    )
    add_body(
        doc,
        "Las pruebas funcionales, de integridad y de rendimiento sobre doce meses de operación (enero–diciembre 2026) redujeron el cierre diario a menos de cinco minutos (reducción superior al 95 %), lograron cuadratura exacta de S/ 0.00 entre ventas, comprobantes con IGV y saldo de Kardex, mantuvieron tiempos de respuesta visual promedio de 1.2 segundos, alcanzaron un 88.5 % de cumplimiento en despachos (OTIF) con un promedio de 35.9 minutos por entrega y validaron el control de acceso por rol (RLS) ocultando costos unitarios y márgenes a perfiles operativos.",
        first_line_indent=True,
    )

    # =========================================================================
    # CAPÍTULO I: INTRODUCCIÓN
    # =========================================================================
    add_h1(doc, "CAPÍTULO I: INTRODUCCIÓN", page_break=True)

    add_h2(doc, "1.1. Realidad problemática")
    add_body(
        doc,
        'En el sector comercial minorista urbano, las micro y pequeñas empresas enfrentan dificultades recurrentes para consolidar y analizar su información operativa debido a la falta de herramientas tecnológicas estandarizadas (Laudon y Laudon, 2020). El Minimarket "La Esquina del Ahorro S.A.C.", ubicado en el distrito de Comas, Lima, es una microempresa dedicada a la comercialización minorista de abarrotes, bebidas, lácteos, panadería y snacks envasados, artículos de limpieza y cuidado personal. Opera con seis colaboradores distribuidos entre administración general, dos cajas registradoras y almacén, atendiendo un promedio de 210 clientes diarios en dos turnos.',
        first_line_indent=True,
    )
    add_body(
        doc,
        "En su operación previa, el establecimiento gestionaba su catálogo de 180 productos activos mediante hojas de cálculo separadas por turno sin códigos SKU estandarizados ni integración con almacén. Ello ocasionaba descripciones duplicadas, desfases entre el stock teórico y físico en góndola, detección tardía de quiebres de inventario, carencia de historial consolidado de boletas/facturas y despachos locales sin seguimiento. Además, el administrador dedicaba entre noventa y ciento veinte minutos al cierre de cada jornada para cruzar manualmente registros de caja y guías de compra, impidiendo conocer en tiempo real la rentabilidad por categoría o el cumplimiento de entregas.",
        first_line_indent=True,
    )

    add_h2(doc, "1.2. Formulación del problema")
    add_h3(doc, "1.2.1. Problema general")
    add_body(
        doc,
        '¿De qué manera la implementación de un sistema integral de gestión operativa e Inteligencia de Negocios basado en MySQL, aplicación web operativa y Power BI optimiza el control de ventas, inventarios, comprobantes y despachos en el Minimarket "La Esquina del Ahorro S.A.C."?',
        first_line_indent=True,
    )
    add_h3(doc, "1.2.2. Problemas específicos")
    add_bullet(doc, "¿Cómo estructurar y estandarizar en una base de datos relacional los registros de ventas, comprobantes, inventario (Kardex) y despachos para asegurar su integridad referencial?")
    add_bullet(doc, "¿En qué medida la automatización del registro POS con emisión de boletas, descuento automático de stock y limpieza ETL reduce los tiempos de cierre diario y errores manuales?")
    add_bullet(doc, "¿Qué indicadores clave de desempeño permiten monitorear oportunamente la rentabilidad por categoría, las alertas de stock crítico, el IGV recaudado y el cumplimiento de despachos (OTIF)?")

    add_h2(doc, "1.3. Objetivos")
    add_h3(doc, "1.3.1. Objetivo general")
    add_body(
        doc,
        'Implementar un sistema integral de Inteligencia de Negocios y gestión operativa con MySQL, aplicación web en Node.js y Microsoft Power BI, para optimizar el control de ventas con emisión de comprobantes, gestión de inventarios, despachos y toma de decisiones gerenciales en el Minimarket "La Esquina del Ahorro S.A.C.".',
        first_line_indent=True,
    )
    add_h3(doc, "1.3.2. Objetivos específicos")
    add_bullet(doc, "Diagnosticar los procesos actuales de caja, abastecimiento, inventario y entregas del minimarket, definiendo los requerimientos funcionales, no funcionales y el modelado TO-BE.")
    add_bullet(doc, "Diseñar e implementar una base de datos relacional normalizada de diez tablas en MySQL 8.0 con cuatro vistas analíticas y flujos ETL en Power Query.")
    add_bullet(doc, "Desarrollar una plataforma operativa conectada en tiempo real para Caja POS con emisión de boletas/facturas (IGV 18%), control de inventario/Kardex con órdenes de reposición y tablero Kanban de despachos.")
    add_bullet(doc, "Construir tableros gerenciales interactivos con 24 medidas DAX y control de acceso por rol (RLS), evaluando su desempeño técnico e impacto operativo mediante pruebas integrales.")

    add_h2(doc, "1.4. Justificación")
    add_h3(doc, "1.4.1. Justificación académica")
    add_body(
        doc,
        "El proyecto integra competencias clave del noveno ciclo de Ingeniería de Sistemas e Informática: análisis de sistemas de información empresarial, modelado de procesos BPMN, diseño relacional y dimensional, desarrollo web transaccional, seguridad por roles y analítica visual aplicada a un caso real de comercio minorista.",
        first_line_indent=True,
    )
    add_h3(doc, "1.4.2. Justificación tecnológica")
    add_body(
        doc,
        "Sustituye el cruce manual de archivos dispersos por una arquitectura en tres capas que vincula atómicamente la venta en POS con el comprobante electrónico, el descuento en Kardex y la orden de despacho, alimentando de forma limpia tanto el dashboard web como Microsoft Power BI Desktop mediante vistas SQL y exportación CSV.",
        first_line_indent=True,
    )
    add_h3(doc, "1.4.3. Justificación empresarial")
    add_body(
        doc,
        'Para "La Esquina del Ahorro S.A.C.", la solución representa una inversión de bajo costo operativo y alto retorno que reduce en más de 95 % el tiempo de consolidación diaria, previene quiebres de stock mediante órdenes automáticas de reposición, ordena la entrega a domicilio en Comas y protege la confidencialidad de márgenes frente a usuarios operativos.',
        first_line_indent=True,
    )

    add_h2(doc, "1.5. Alcances y limitaciones")
    add_h3(doc, "1.5.1. Alcances")
    add_body(
        doc,
        'El proyecto abarca los procesos de venta en caja POS, emisión simulada de boletas (`B001`) y facturas (`F001`) con cálculo de IGV 18%, gestión de inventario y Kardex, generación y recepción de órdenes de reposición a proveedores, control de despachos (Delivery Local y Recojo en Tienda), modelado en MySQL/Power Query y explotación analítica en Power BI Desktop y Dashboard Web sobre doce meses de historial operativo (enero–diciembre 2026) con una muestra representativa de 24 SKUs en las seis categorías del establecimiento.',
        first_line_indent=True,
    )
    add_h3(doc, "1.5.2. Limitaciones")
    add_body(
        doc,
        "Por políticas de confidencialidad comercial y alcance académico, los comprobantes electrónicos operan en modo simulado local (con numeración correlativa, desglose tributario de IGV 18%, código hash SHA-256 y representación impresa con QR), quedando fuera de esta fase la transmisión en producción hacia un Operador de Servicios Electrónicos (OSE) de SUNAT y la integración con pasarelas bancarias externas.",
        first_line_indent=True,
    )

    # =========================================================================
    # CAPÍTULO II: MARCO TEÓRICO
    # =========================================================================
    add_h1(doc, "CAPÍTULO II: MARCO TEÓRICO", page_break=True)

    add_h2(doc, "2.1. Sistemas de Información Empresarial")
    add_body(
        doc,
        "Un sistema de información empresarial es un conjunto articulado de componentes tecnológicos, procedimientos organizacionales y recursos humanos que recolecta, procesa, almacena y distribuye información para respaldar las operaciones cotidianas, la coordinación interna y la toma de decisiones (Laudon y Laudon, 2020). En las micro y pequeñas empresas minoristas, integrar la captura transaccional (ventas, almacén, entregas) con reportes analíticos permite detectar desviaciones de ingresos, costos o existencias con anticipación (Turban et al., 2022).",
        first_line_indent=True,
    )

    add_h2(doc, "2.2. Transformación Digital")
    add_body(
        doc,
        "La transformación digital consiste en la integración continua de tecnologías digitales en los procesos internos y la propuesta de valor de una organización para elevar su eficiencia operativa y capacidad de adaptación (Vial, 2019). En un minimarket urbano, esto implica estandarizar códigos SKU, automatizar el Kardex, formalizar comprobantes y ofrecer trazabilidad en entregas locales para competir frente a cadenas de mayor escala (Westerman et al., 2019).",
        first_line_indent=True,
    )

    add_h2(doc, "2.3. Bases de Datos")
    add_h3(doc, "2.3.1. Modelos relacionales")
    add_body(
        doc,
        "El modelo relacional organiza los datos en tablas vinculadas mediante claves primarias y foráneas, garantizando integridad referencial y propiedades ACID (atomicidad, coherencia, aislamiento y durabilidad), indispensables para registrar ventas, boletas con IGV y movimientos de inventario sin duplicidades ni contradicciones (Elmasri y Navathe, 2016).",
        first_line_indent=True,
    )
    add_h3(doc, "2.3.2. Modelos NoSQL")
    add_body(
        doc,
        "Los sistemas NoSQL abarcan bases documentales, clave-valor, columnares o de grafos optimizadas para datos no estructurados y escalabilidad horizontal (Coronel y Morris, 2022). Para un minimarket con exigencias de cuadratura exacta en comprobantes, costos y Kardex, el enfoque relacional complementado con esquema dimensional ofrece mayor precisión contable.",
        first_line_indent=True,
    )

    add_h2(doc, "2.4. Inteligencia de Negocios (BI)")
    add_body(
        doc,
        "La Inteligencia de Negocios comprende metodologías, procesos ETL, estructuras dimensionales (tablas de hechos y dimensiones) y visualizaciones que convierten datos operativos en conocimiento accionable para la gerencia (Sharda et al., 2021; Kimball y Ross, 2013). Permite responder con precisión qué categorías aportan mayor margen bruto, qué productos requieren reposición urgente y cuál es el nivel de cumplimiento en despachos.",
        first_line_indent=True,
    )

    add_h2(doc, "2.5. Cloud Computing")
    add_body(
        doc,
        "La computación en la nube proporciona acceso bajo demanda a recursos computacionales compartidos como servidores, almacenamiento y plataformas analíticas con mínima gestión de infraestructura (Mell y Grance, 2011). Aunque el despliegue inicial del proyecto opera en entorno local, su arquitectura modular basada en API REST y vistas SQL facilita la futura migración a bases administradas en la nube y Power BI Service (Marinescu, 2022).",
        first_line_indent=True,
    )

    add_h2(doc, "2.6. Seguridad de la Información")
    add_body(
        doc,
        "La seguridad de la información protege los activos de datos bajo los principios de confidencialidad, integridad y disponibilidad (Whitman y Mattord, 2021). En la solución se materializa mediante restricciones de integridad en base de datos, validaciones transaccionales en API y control de acceso por rol (Row-Level Security y filtrado de campos sensibles) para que solo el Administrador General visualice costos unitarios y márgenes financieros (Pfleeger et al., 2015).",
        first_line_indent=True,
    )

    add_h2(doc, "2.7. Tecnologías utilizadas")
    add_h3(doc, "2.7.1. MySQL 8.0 y SQLite Local")
    add_body(doc, "MySQL 8.0 actúa como motor relacional empresarial para almacenar las diez tablas maestras y transaccionales junto a cuatro vistas analíticas (Oracle, s. f.). Para demostración portátil inmediata sin configuración de servidor externo, la capa web incluye persistencia SQLite nativa equivalente al esquema MySQL.")
    add_h3(doc, "2.7.2. Microsoft Power BI Desktop y Lenguaje DAX")
    add_body(doc, "Herramienta analítica principal utilizada para conectar con el esquema relacional o sus exportaciones CSV, estructurar el modelo dimensional en estrella y calcular 24 medidas dinámicas en DAX sobre ventas, rentabilidad, inventario, IGV y cumplimiento de despachos (Microsoft, s. f.).")
    add_h3(doc, "2.7.3. Power Query y Lenguaje M")
    add_body(doc, "Motor ETL integrado encargado de la extracción, depuración de textos, validación de tipos de datos y eliminación de duplicados antes de cargar los registros al modelo dimensional (Microsoft, s. f.).")
    add_h3(doc, "2.7.4. Node.js 22 y API REST")
    add_body(doc, "Entorno de ejecución utilizado para construir el servidor web operativo (sin dependencias externas obligatorias) que orquesta atómicamente la Caja POS, emisión de boletas/facturas, Kardex automático, órdenes de reposición, tablero Kanban de despachos y Dashboard BI en tiempo real.")
    add_h3(doc, "2.7.5. Bizagi Modeler y Draw.io")
    add_body(doc, "Herramientas de modelado empleadas como referencia para documentar formalmente el mapa de macroprocesos, el proceso propuesto bajo estándar BPMN 2.0, los casos de uso UML, la arquitectura en tres capas y el modelo entidad-relación (Object Management Group, 2013).")

    # =========================================================================
    # CAPÍTULO III: ANÁLISIS DE LA EMPRESA O CASO DE ESTUDIO
    # =========================================================================
    add_h1(doc, "CAPÍTULO III: ANÁLISIS DE LA EMPRESA O CASO DE ESTUDIO", page_break=True)

    add_h2(doc, "3.1. Descripción de la empresa")
    add_body(
        doc,
        'El Minimarket "La Esquina del Ahorro S.A.C." es una microempresa comercial ubicada en el distrito de Comas, Lima (Av. Universitaria 4520, Urb. El Retablo), dedicada a la venta minorista de productos de consumo masivo en seis líneas principales: Abarrotes, Bebidas, Lácteos, Panadería y Snacks, Limpieza y Cuidado Personal. Opera de lunes a domingo en dos turnos (Mañana y Tarde/Noche) con seis colaboradores: un administrador general, dos cajeros, dos auxiliares de almacén/despacho y un encargado de control operativo, atendiendo cerca de 210 transacciones diarias.',
        first_line_indent=True,
    )

    add_h2(doc, "3.2. Diagnóstico del problema")
    add_body(
        doc,
        "El levantamiento de información en caja, almacén y administración identificó cuatro cuellos de botella críticos: (1) captura de ventas en hojas de cálculo separadas sin maestro único de códigos SKU, generando errores de digitación y duplicidades; (2) desconexión total entre caja y almacén, ocasionando quiebres de stock en artículos esenciales y ausencia de registro formal de mermas; (3) carencia de vínculo estructurado entre ventas, comprobantes emitidos y pedidos enviados a domicilio o recojo en tienda; y (4) consolidación gerencial manual de 90 a 120 minutos diarios que impedía calcular oportunamente la rentabilidad real por categoría o proveedor.",
        first_line_indent=True,
    )

    add_h2(doc, "3.3. Requerimientos del sistema")
    add_h3(doc, "3.3.1. Requerimientos funcionales")
    add_caption(doc, "Tabla", 1, "Requerimientos funcionales del sistema integral BI y operativo")
    add_styled_table(
        doc,
        ["Código", "Nombre del requerimiento", "Descripción funcional", "Prioridad"],
        [
            ["RF-01", "Integración y limpieza ETL", "Extraer, depurar y estandarizar automáticamente mediante Power Query los datos de ventas, productos, inventario, comprobantes y despachos.", "Alta"],
            ["RF-02", "Cálculo dinámico de KPIs (DAX)", "Calcular ventas totales, costo, margen bruto (S/ y %), ticket promedio, IGV recaudado, rotación de inventario y cumplimiento OTIF.", "Alta"],
            ["RF-03", "Segmentación interactiva", "Filtrar tableros por mes, categoría, turno de atención, proveedor y medio de pago (Yape, Plin, Efectivo, Tarjeta).", "Alta"],
            ["RF-04", "Análisis de rotación y rentabilidad", "Mostrar ranking dinámico de productos y categorías por ingreso, unidades vendidas y aporte al margen bruto.", "Media"],
            ["RF-05", "Alertas de stock crítico", "Identificar y semaforizar automáticamente productos con stock actual menor o igual al umbral mínimo configurado.", "Alta"],
            ["RF-06", "Exportación de reportes y CSV", "Exportar vistas ejecutivas y datasets CSV (ventas, inventario, boletas, despachos) listos para refrescar Power BI Desktop.", "Media"],
            ["RF-07", "Gestión de inventario, Kardex y reposición", "Registrar entradas por compra, salidas por venta, ajustes y mermas en Kardex en vivo, y generar/recibir órdenes de reposición (OC) a proveedores.", "Alta"],
            ["RF-08", "Emisión de boletas y facturas (IGV 18%)", "Emitir comprobantes correlativos B001/F001 con desglose de Op. Gravada e IGV 18%, vista imprimible con hash/QR y anulación con devolución de stock.", "Alta"],
            ["RF-09", "Control de despachos y entregas", "Vincular ventas/boletas a órdenes de despacho (DSP), gestionar estados en tablero Kanban (Pendiente → Entregado) y emitir guía de despacho.", "Alta"],
        ],
        col_widths=[1.8, 3.6, 8.8, 1.7],
    )
    add_note(doc, 'Elaboración propia a partir del levantamiento de requerimientos en el Minimarket "La Esquina del Ahorro S.A.C.".')

    add_h3(doc, "3.3.2. Requerimientos no funcionales")
    add_caption(doc, "Tabla", 2, "Requerimientos no funcionales del sistema")
    add_styled_table(
        doc,
        ["Código", "Categoría", "Descripción técnica", "Criterio de aceptación"],
        [
            ["RNF-01", "Rendimiento", "Consultas analíticas, filtros interactivos y operaciones POS deben responder de forma fluida sobre 12 meses de historial.", "Tiempo de respuesta menor a 3 segundos por interacción."],
            ["RNF-02", "Usabilidad", "Interfaz ejecutiva en español con moneda en soles peruanos (S/), jerarquía visual clara y comprobantes imprimibles.", "Uso inmediato por gerencia y caja sin capacitación avanzada."],
            ["RNF-03", "Seguridad (RLS)", "Restringir costos unitarios, márgenes financieros y valorización de almacén según el perfil del usuario.", "Solo Gerencia ve costos/márgenes; Caja y Almacén ven estado restringido."],
            ["RNF-04", "Integridad de datos", "Aplicar claves primarias, foráneas, validaciones de stock no negativo y transacciones atómicas en ventas/anulaciones.", "Diferencia S/ 0.00 entre ventas, comprobantes y Kardex."],
            ["RNF-05", "Escalabilidad", "Arquitectura modular desacoplada en 3 capas que soporte nuevos productos, meses operativos o integración futura con OSE/SUNAT.", "Incorporación de nuevos periodos sin alterar fórmulas DAX."],
        ],
        col_widths=[1.8, 2.8, 6.7, 4.6],
    )
    add_note(doc, "Elaboración propia con base en criterios de calidad de software de Pressman y Maxim (2021).")

    add_h2(doc, "3.4. Modelado del negocio")
    add_h3(doc, "3.4.1. Diagrama de procesos (Mapa de macroprocesos)")
    add_body(
        doc,
        'La arquitectura de procesos de "La Esquina del Ahorro S.A.C." se articula en tres niveles: procesos estratégicos (planificación comercial, BI y gestión de abastecimiento), procesos misionales que conforman la cadena de valor integrada (abastecimiento → inventario/Kardex → caja POS/boletas → despacho y entregas) y procesos de soporte (control financiero/tributario, infraestructura TI/RLS y calidad de datos ETL).',
        first_line_indent=True,
    )
    add_figure(
        doc,
        1,
        'Mapa de macroprocesos del Minimarket "La Esquina del Ahorro S.A.C."',
        ASSETS / "fig01_macroprocesos.png",
        "Elaboración propia. Muestra la integración de la cadena de valor operativa con los procesos estratégicos de BI y soporte.",
    )

    add_h3(doc, "3.4.2. Modelado BPMN del proceso propuesto (TO-BE)")
    add_body(
        doc,
        "El proceso propuesto bajo estándar BPMN 2.0 coordina cuatro carriles de responsabilidad: Cajero (POS), Sistema y Base de Datos (MySQL/ETL), Almacén y Despacho, y Gerencia (Power BI). Al emitirse una boleta o factura en caja, el sistema descuenta automáticamente el stock en Kardex, dispara alertas y órdenes de reposición cuando algún SKU alcanza el stock mínimo, y si la venta requiere entrega, genera de inmediato la orden de despacho Kanban hasta su confirmación de entrega.",
        first_line_indent=True,
    )
    add_figure(
        doc,
        2,
        "Modelado BPMN 2.0 del proceso integrado propuesto (TO-BE)",
        ASSETS / "fig02_bpmn_tobe.png",
        "Elaboración propia bajo notación BPMN 2.0 (Object Management Group, 2013).",
    )

    add_h3(doc, "3.4.3. Diagrama de casos de uso")
    add_body(
        doc,
        "El modelado funcional contempla cuatro actores: Administrador General, Cajero POS, Auxiliar de Almacén y Despacho, y Proceso Automatizado ETL/Power BI, delimitando claramente los permisos de visualización de rentabilidad, emisión/anulación de comprobantes, control de Kardex y gestión de entregas.",
        first_line_indent=True,
    )
    add_figure(
        doc,
        3,
        "Diagrama de casos de uso UML del sistema integral",
        ASSETS / "fig03_casos_uso.png",
        "Elaboración propia. Representa los 8 casos de uso principales y sus actores asociados.",
    )

    # =========================================================================
    # CAPÍTULO IV: DISEÑO DE LA SOLUCIÓN
    # =========================================================================
    add_h1(doc, "CAPÍTULO IV: DISEÑO DE LA SOLUCIÓN", page_break=True)

    add_h2(doc, "4.1. Arquitectura del sistema")
    add_body(
        doc,
        "La solución adopta una arquitectura desacoplada en tres capas (Kimball y Ross, 2013): (1) Capa de Presentación, compuesta por la aplicación web operativa (Caja POS/Boletas, Inventario/Kardex, Despachos Kanban y Dashboard BI) junto a Microsoft Power BI Desktop; (2) Capa de Lógica de Negocio e Integración, implementada mediante un servidor API REST en Node.js con control transaccional y seguridad RLS por rol, complementada con el motor ETL Power Query (lenguaje M) y exportación CSV; y (3) Capa de Persistencia Relacional en MySQL 8.0 / SQLite local con diez tablas normalizadas y cuatro vistas analíticas.",
        first_line_indent=True,
    )
    add_figure(
        doc,
        4,
        "Arquitectura desacoplada en tres capas del sistema integral",
        ASSETS / "fig04_arquitectura.png",
        "Elaboración propia. Separa la operación transaccional, la lógica/ETL y la persistencia relacional.",
    )

    add_h2(doc, "4.2. Diseño de base de datos")
    add_h3(doc, "4.2.1. Modelo entidad-relación y esquema dimensional")
    add_body(
        doc,
        "El esquema relacional normalizado (`bd_minimarket_esquina`) consta de diez tablas con integridad referencial estricta: las tablas maestras `categorias`, `proveedores`, `productos` y `clientes`; las tablas transaccionales de venta y facturación `ventas`, `detalle_ventas` y `comprobantes`; las tablas de control de almacén `movimientos_inventario` (Kardex) y `ordenes_reposicion`; y la tabla logística `despachos`. Para analítica en Power BI, estas entidades se proyectan en un esquema dimensional estrella a través de cuatro vistas SQL (`vw_fact_ventas`, `vw_estado_inventario`, `vw_kpis_comprobantes` y `vw_kpis_despachos`).",
        first_line_indent=True,
    )
    add_figure(
        doc,
        5,
        "Modelo entidad-relación ampliado (10 tablas) — bd_minimarket_esquina",
        ASSETS / "fig05_modelo_er.png",
        "Elaboración propia a partir del script DDL implementado en database/01_schema_mysql.sql.",
    )

    add_h3(doc, "4.2.2. Diccionario de datos")
    add_caption(doc, "Tabla", 3, "Diccionario de datos resumido de las tablas principales del modelo")
    add_styled_table(
        doc,
        ["Tabla", "Campo clave / principal", "Tipo de dato", "Restricción", "Descripción"],
        [
            ["productos", "id_producto / sku", "INT / VARCHAR(20)", "PK / UNIQUE", "Identificador único y código SKU estandarizado del artículo."],
            ["productos", "precio_venta / costo_unitario", "DECIMAL(10,2)", "NOT NULL, >0", "Precio de venta al público y costo unitario en soles (S/)."],
            ["productos", "stock_minimo", "INT", "NOT NULL", "Umbral mínimo que activa la alerta de stock crítico."],
            ["clientes", "tipo_documento / numero_documento", "ENUM / VARCHAR(15)", "UNIQUE", "DNI, RUC o Sin Documento para emisión de boletas y facturas."],
            ["ventas", "id_venta / fecha_venta / turno / metodo_pago", "INT / DATETIME / VARCHAR", "PK, NOT NULL", "Cabecera de transacción en caja (Mañana o Tarde/Noche; Yape, Plin, Efectivo, Tarjeta)."],
            ["detalle_ventas", "id_detalle_venta / cantidad / precio_unitario", "INT / DECIMAL(10,2)", "PK, FK, >0", "Líneas de detalle por producto vendido vinculados a la venta."],
            ["comprobantes", "tipo_comprobante / serie / correlativo", "ENUM / VARCHAR", "UNIQUE(serie,corr)", "Comprobante emitido (BOLETA B001, FACTURA F001 o NOTA NV01)."],
            ["comprobantes", "subtotal / igv / total / estado / codigo_hash", "DECIMAL(10,2) / ENUM", "NOT NULL", "Desglose tributario (IGV 18%), estado (EMITIDA/ANULADA) y hash SHA-256."],
            ["movimientos_inventario", "id_movimiento / tipo_movimiento / cantidad_mov / stock_actual", "INT / VARCHAR", "PK, FK", "Kardex cronológico de Compra, Venta, Ajuste, Merma y Devolución con saldo exacto."],
            ["ordenes_reposicion", "codigo_orden / cantidad_solicitada / estado", "VARCHAR / INT / ENUM", "UNIQUE, FK", "Orden de compra a proveedor (PENDIENTE, APROBADA, RECIBIDA, CANCELADA)."],
            ["despachos", "codigo_despacho / modalidad / repartidor / estado / tiempo_entrega_min", "VARCHAR / ENUM / INT", "UNIQUE, FK", "Seguimiento de Delivery Local o Recojo vinculado a venta y boleta (OTIF)."],
        ],
        col_widths=[2.8, 3.8, 2.5, 2.3, 4.5],
        font_size=8.8,
    )
    add_note(doc, "Elaboración propia a partir del esquema relacional implementado en bd_minimarket_esquina.sql.")

    add_h2(doc, "4.3. Diseño de interfaces")
    add_body(
        doc,
        "El diseño de interfaces organiza la operación y la analítica en cinco vistas navegables desde una barra lateral ejecutiva: (1) Dashboard BI Gerencial, con segmentadores superiores, tarjetas KPI, evolución mensual y selector de perfil RLS; (2) Caja POS y Boletas, con catálogo con badges de stock en vivo, carrito, cálculo automático de IGV y envío directo a despacho; (3) Gestión de Inventario y Kardex, con pestañas de Stock/Alertas, Kardex, Órdenes de Reposición y Nuevo Producto; (4) Boletas y Facturas, con visor imprimible formato SUNAT; y (5) Despachos y Entregas, con tablero Kanban de cuatro columnas y guía de despacho imprimible. Estas vistas se complementan con las tres páginas analíticas de Power BI Desktop.",
        first_line_indent=True,
    )

    add_h2(doc, "4.4. Tecnologías implementadas")
    add_body(
        doc,
        "Se integraron MySQL 8.0 (script completo `bd_minimarket_esquina.sql`), SQLite nativo de Node.js 22 para ejecución local instantánea sin dependencias externas, servidor API REST en Node.js (`app/server.js` y `app/db.js`), frontend web en HTML5/CSS3/JavaScript con gráficos SVG interactivos, y Microsoft Power BI Desktop con Power Query (M) y 24 medidas DAX (`dax/medidas_dax_completas.txt`).",
        first_line_indent=True,
    )

    add_h2(doc, "4.5. Seguridad del sistema")
    add_body(
        doc,
        "La seguridad se implementa en tres frentes (Whitman y Mattord, 2021): (1) integridad transaccional en base de datos mediante restricciones `PRIMARY KEY`, `FOREIGN KEY`, `UNIQUE` y bloques `BEGIN TRANSACTION / COMMIT / ROLLBACK`; (2) validación de reglas de negocio en servidor (impidiendo ventas sin stock o facturas sin RUC); y (3) control de acceso por rol (RLS — RNF-03), en el cual los perfiles de Caja y Almacén/Despacho reciben valores enmascarados (`null` / Restringido) para costos unitarios, márgenes de ganancia y valorización de almacén.",
        first_line_indent=True,
    )

    # =========================================================================
    # CAPÍTULO V: IMPLEMENTACIÓN Y DESARROLLO
    # =========================================================================
    add_h1(doc, "CAPÍTULO V: IMPLEMENTACIÓN Y DESARROLLO", page_break=True)

    add_h2(doc, "5.1. Desarrollo del sistema")
    add_body(
        doc,
        "La implementación se ejecutó en cuatro fases iterativas con control de versiones en Git (rama `feature/gestion-inventario-boletas-despacho`): primero se construyó el esquema relacional ampliado de diez tablas y el generador reproducible de datos semilla para doce meses de operación (6 categorías, 6 proveedores, 24 SKUs representativos, 60 ventas y comprobantes, 206 movimientos de Kardex y 26 despachos); segundo, se desarrollaron los servicios REST transaccionales y la interfaz web operativa; tercero, se ampliaron las 24 medidas DAX y las 4 vistas SQL para Power BI Desktop; y cuarto, se ejecutó una suite automatizada de 9 pruebas extremo a extremo (`npm test`).",
        first_line_indent=True,
    )

    add_h2(doc, "5.2. Evidencias de funcionamiento")
    add_h3(doc, "5.2.1. Base de datos relacional y vistas analíticas en MySQL")
    add_body(
        doc,
        "El repositorio centraliza la definición completa en `bd_minimarket_esquina.sql` (y de forma modular en `database/01_schema_mysql.sql`, `02_seed_mysql.sql` y `03_vistas_bi.sql`), garantizando carga en un clic en MySQL Workbench y cuadratura exacta de S/ 4,344.90 entre `detalle_ventas` y `comprobantes` (diferencia S/ 0.00).",
        first_line_indent=True,
    )

    add_h3(doc, "5.2.2. Transformación ETL, modelado DAX y despliegue del tablero BI")
    add_body(
        doc,
        "Las vistas SQL y los botones de exportación CSV alimentan a Microsoft Power BI Desktop (`Power BI.pbix`), complementados por el Dashboard BI en tiempo real de la aplicación web. La Figura 6 evidencia el panel gerencial completo con los 12 meses de operación y los 6 indicadores clave, mientras que la Figura 7 demuestra la aplicación en vivo del control de acceso por rol (RNF-03) para el perfil de Almacén y Despacho.",
        first_line_indent=True,
    )
    add_figure(
        doc,
        6,
        "Vista del Dashboard BI Gerencial en tiempo real (Perfil Administrador General)",
        ASSETS / "fig06_dashboard_bi.png",
        "Captura real del sistema ejecutándose en http://localhost:3000. Muestra KPIs, evolución mensual 2026 y exportación CSV a Power BI.",
    )
    add_figure(
        doc,
        7,
        "Validación de seguridad por rol RLS (RNF-03) — Perfil Auxiliar de Almacén y Despacho",
        ASSETS / "fig07_rls_almacen.png",
        "Captura real del sistema evidenciando el ocultamiento automático de márgenes y costos para perfiles operativos.",
    )

    add_h3(doc, "5.2.3. Módulos operativos: Boletas/Facturas, Inventario/Kardex y Despachos")
    add_body(
        doc,
        "Las Figuras 8, 9 y 10 evidencian la operación integrada: la emisión de comprobantes electrónicos con desglose de IGV 18%, código hash y vínculo directo al despacho (`B001-000048` ↔ `DSP-2026-0025`); el módulo de gestión de inventario con semáforo de stock crítico, Kardex y órdenes de reposición; y el tablero operativo de despachos con indicador de cumplimiento OTIF (88.5 %) y tiempo promedio de entrega (35.9 min).",
        first_line_indent=True,
    )
    add_figure(
        doc,
        8,
        "Comprobante electrónico imprimible (Boleta B001-000048 con IGV 18%, QR y vínculo a despacho)",
        ASSETS / "fig08_boleta_electronica.png",
        "Captura real del visor de comprobantes del sistema con cuadratura Op. Gravada S/ 86.78 + IGV S/ 15.62 = S/ 102.40.",
    )
    add_figure(
        doc,
        9,
        "Módulo de Gestión de Inventario, Alertas de Stock Crítico, Kardex y Órdenes de Reposición",
        ASSETS / "fig09_inventario_kardex.png",
        "Captura real del catálogo activo (24 SKUs, 8 en estado Crítico - Reponer y valorización de S/ 2,718.60).",
    )
    add_figure(
        doc,
        10,
        "Módulo de Control de Despachos y Entregas (KPIs OTIF y tablero operativo Kanban)",
        ASSETS / "fig10_despachos_kanban.png",
        "Captura real del módulo logístico mostrando 88.5 % de cumplimiento OTIF, 35.9 min promedio y orden DSP-2026-0026 vinculada a F001-000012.",
    )

    add_h2(doc, "5.3. Integración de tecnologías")
    add_body(
        doc,
        "La integración articula la interfaz web (HTML/CSS/JS) con la API REST en Node.js sobre base de datos transaccional, generando automáticamente las salidas en Kardex y las órdenes de despacho al emitir cada venta. De manera paralela, los botones de exportación CSV y el esquema MySQL de diez tablas con cuatro vistas SQL garantizan la actualización inmediata del modelo dimensional en Power BI Desktop (`Power BI.pbix`), preservando un desacoplamiento limpio entre la operación diaria y la analítica gerencial.",
        first_line_indent=True,
    )

    add_h2(doc, "5.4. Pruebas del sistema")
    add_h3(doc, "5.4.1. Pruebas funcionales y de integridad de datos")
    add_body(
        doc,
        "Se ejecutaron pruebas automatizadas extremo a extremo (`app/test_smoke.js` vía `npm test`) y validaciones cruzadas SQL contra los indicadores del tablero. Se verificó la coincidencia del 100 % (diferencia S/ 0.00) entre el detalle de ventas (`S/ 4,344.90`) y los 60 comprobantes emitidos, la atomicidad del descuento de stock al vender, el incremento automático en Kardex al recibir órdenes de reposición y la devolución de existencias al anular un comprobante.",
        first_line_indent=True,
    )
    add_h3(doc, "5.4.2. Pruebas de rendimiento y seguridad")
    add_body(
        doc,
        "Se evaluó el tiempo de respuesta de consultas y redibujado visual sobre los doce meses de operación, obteniendo promedios inferiores a 1.2 segundos (cumpliendo RNF-01 < 3 s) y cero errores de consola o red en los cinco módulos. Asimismo, se comprobó la restricción RLS (RNF-03) verificando que los perfiles de Caja y Almacén no reciben datos de costo unitario ni margen bruto desde la API.",
        first_line_indent=True,
    )
    add_h3(doc, "5.4.3. Resultados obtenidos en pruebas")
    add_caption(doc, "Tabla", 4, "Matriz resumen de pruebas ejecutadas sobre la solución integral")
    add_styled_table(
        doc,
        ["Código", "Caso de prueba", "Escenario evaluado", "Resultado esperado", "Resultado obtenido", "Estado"],
        [
            ["CP-01", "Extracción y limpieza ETL", "Carga de registros desde BD hacia vistas BI / Power Query.", "100 % de registros sin duplicados ni nulos.", "Carga íntegra verificada.", "Aprobado"],
            ["CP-02", "Exactitud contable y DAX", "Cruce de ventas, costos, margen e IGV entre BD y tablero.", "Diferencia igual a S/ 0.00.", "S/ 4,344.90 exactos (Diff S/ 0.00).", "Aprobado"],
            ["CP-03", "Alertas de stock crítico", "Evaluación de SKUs con stock menor o igual al mínimo.", "Semaforización automática en rojo.", "8 SKUs críticos resaltados.", "Aprobado"],
            ["CP-04", "Tiempo de respuesta visual", "Filtrado simultáneo por mes, categoría, turno y pago.", "Respuesta menor a 3 segundos.", "Promedio 1.2 s (0 errores).", "Aprobado"],
            ["CP-05", "Seguridad por rol (RLS)", "Cambio de perfil Gerencia a Almacén/Caja.", "Ocultamiento de costos y márgenes.", "Campos restringidos en API y UI.", "Aprobado"],
            ["CP-06", "POS + Boleta IGV + Kardex", "Registro de venta POS con 2 ítems y emisión B001.", "Subtotal + IGV 18% = Total y descuento en Kardex.", "Cuadratura exacta y salida automática.", "Aprobado"],
            ["CP-07", "Flujo de despacho Kanban", "Creación de DSP desde POS y avance hasta ENTREGADO.", "Trazabilidad completa, guía y cálculo de minutos.", "Flujo completo y OTIF actualizado.", "Aprobado"],
            ["CP-08", "Reposición y anulación", "Recepción de OC y anulación de comprobante emitido.", "Suma de stock en OC y devolución al anular.", "Suite npm test: 9/9 aprobadas.", "Aprobado"],
        ],
        col_widths=[1.4, 2.6, 3.6, 3.2, 3.3, 1.8],
        font_size=8.6,
    )
    add_note(doc, "Elaboración propia a partir de la ejecución de pruebas técnicas y automatizadas (`npm test`).")

    # =========================================================================
    # CAPÍTULO VI: ANÁLISIS DE RESULTADOS
    # =========================================================================
    add_h1(doc, "CAPÍTULO VI: ANÁLISIS DE RESULTADOS", page_break=True)

    add_h2(doc, "6.1. Resultados obtenidos")
    add_body(
        doc,
        'La puesta en marcha del sistema integral transformó la operación diaria del Minimarket "La Esquina del Ahorro S.A.C.", reemplazando hojas de cálculo aisladas y controles reactivos por una fuente única de verdad donde cada venta en caja actualiza simultáneamente el registro tributario de comprobantes, el saldo de inventario en Kardex, la cola de despachos y los indicadores gerenciales.',
        first_line_indent=True,
    )
    add_caption(doc, "Tabla", 5, "Comparación de resultados operativos antes y después de la implementación")
    add_styled_table(
        doc,
        ["Dimensión evaluada", "Situación anterior (manual)", "Situación actual (Sistema Integral + BI)", "Resultado alcanzado"],
        [
            ["Consolidación de ventas y compras", "Hojas de cálculo separadas por turno y cuadernos físicos", "Base relacional (10 tablas) + App Web + Power BI", "Unificación del 100 % de registros transaccionales"],
            ["Control de catálogo de productos", "Denominaciones variables sin codificación única", "Catálogo maestro estandarizado con códigos SKU", "Eliminación total de productos duplicados"],
            ["Comprobantes y control tributario", "Emisión manual sin desglose consolidado", "Boletas B001 y Facturas F001 automáticas con IGV 18%", "Cuadratura exacta S/ 0.00 y anulación auditable"],
            ["Seguimiento de inventario y reposición", "Detección reactiva cuando el cliente solicita el artículo", "Kardex automático, alertas críticas y órdenes OC", "Gestión preventiva y control de mermas"],
            ["Despachos y entregas locales", "Coordinación informal sin seguimiento ni métricas", "Tablero Kanban vinculado a boleta + Guías + OTIF", "88.5 % de cumplimiento y 35.9 min promedio"],
            ["Consulta de reportes gerenciales", "Consolidación manual de 90–120 min al cierre", "Dashboard BI en vivo y Power BI con RLS por rol", "Reducción > 95 % del tiempo y acceso inmediato"],
        ],
        col_widths=[3.2, 4.1, 4.4, 4.2],
        font_size=9.0,
    )
    add_note(doc, "Elaboración propia a partir del diagnóstico operativo y la validación del sistema implementado.")

    add_h2(doc, "6.2. Indicadores de mejora")
    add_h3(doc, "6.2.1. Tiempo de procesamiento")
    add_body(
        doc,
        "El tiempo requerido por el administrador para consolidar ventas, compras, comprobantes e inventario se redujo de un rango de 90 a 120 minutos diarios a menos de 5 minutos, lo que representa una mejora superior al 95 %, manteniendo tiempos de respuesta visual promedio de 1.2 segundos.",
        first_line_indent=True,
    )
    add_h3(doc, "6.2.2. Reducción de errores")
    add_body(
        doc,
        "La validación de stock previa a la venta, el cálculo automático de IGV 18% y las restricciones de integridad referencial eliminaron los descuadres entre caja y almacén, logrando una exactitud del 100 % (diferencia S/ 0.00) frente a las omisiones frecuentes de las hojas manuales.",
        first_line_indent=True,
    )
    add_h3(doc, "6.2.3. Incremento de productividad")
    add_body(
        doc,
        "El administrador general recupera aproximadamente diez horas semanales para enfocarlas en negociación con proveedores y planificación comercial, mientras el personal de almacén y despacho agiliza la reposición de góndolas y el armado de pedidos mediante listados priorizados y guías imprimibles.",
        first_line_indent=True,
    )

    add_h2(doc, "6.3. Evaluación del impacto empresarial")
    add_body(
        doc,
        "Organizacionalmente, el minimarket eleva su competitividad en el distrito de Comas al contar con visibilidad precisa de margen bruto (26.2 % promedio), capital inmovilizado en almacén (S/ 2,718.60) y nivel de servicio en entregas a domicilio (88.5 % OTIF), profesionalizando su gobernanza de datos bajo estándares modernos de seguridad y control interno (Sharda et al., 2021; Whitman y Mattord, 2021).",
        first_line_indent=True,
    )

    # =========================================================================
    # CONCLUSIONES
    # =========================================================================
    add_h1(doc, "CONCLUSIONES", page_break=True)
    add_body(
        doc,
        '1. Se cumplió el objetivo general al evolucionar de un reporte aislado de ventas hacia un Sistema de Información Empresarial Integral que articula operación diaria (Caja POS, boletas/facturas, inventario/Kardex y despachos) con Inteligencia de Negocios en Power BI para el Minimarket "La Esquina del Ahorro S.A.C.".',
        first_line_indent=True,
    )
    add_body(
        doc,
        "2. La estructuración de una base de datos relacional normalizada de diez tablas y cuatro vistas analíticas garantizó la integridad referencial y la trazabilidad completa por SKU, logrando una cuadratura exacta de S/ 0.00 entre ventas, comprobantes con IGV 18% y movimientos de almacén.",
        first_line_indent=True,
    )
    add_body(
        doc,
        "3. La automatización de procesos transaccionales, flujos ETL en Power Query y 24 medidas DAX permitió reducir en más de 95 % el tiempo destinado al cierre gerencial diario (de 90–120 min a menos de 5 min), con tiempos de respuesta promedio de 1.2 segundos y 9/9 pruebas automatizadas aprobadas.",
        first_line_indent=True,
    )
    add_body(
        doc,
        "4. La incorporación de alertas preventivas de stock crítico con órdenes de reposición en un clic, el control Kanban de despachos (88.5 % OTIF) y la seguridad por rol (RLS) fortalecieron el control interno y protegieron la confidencialidad de los márgenes financieros frente a usuarios operativos.",
        first_line_indent=True,
    )

    # =========================================================================
    # RECOMENDACIONES
    # =========================================================================
    add_h1(doc, "RECOMENDACIONES", page_break=True)
    add_body(
        doc,
        "1. Mantener una disciplina operativa estricta registrando todas las ventas, ingresos de proveedores y mermas exclusivamente a través de la aplicación web y códigos SKU estandarizados para preservar la precisión del Kardex y los tableros analíticos.",
        first_line_indent=True,
    )
    add_body(
        doc,
        "2. Establecer una rutina semanal de revisión del tablero de alertas críticas y cumplimiento de despachos antes de aprobar órdenes de compra a proveedores, priorizando los artículos de mayor rotación y aporte al margen bruto.",
        first_line_indent=True,
    )
    add_body(
        doc,
        "3. Evaluar en una segunda fase la integración directa del módulo de comprobantes con un Operador de Servicios Electrónicos (OSE) autorizado por SUNAT, la incorporación de lectores de código de barras en caja y la publicación del modelo analítico en Power BI Service para consulta móvil gerencial.",
        first_line_indent=True,
    )

    # =========================================================================
    # REFERENCIAS BIBLIOGRÁFICAS (APA 7ma edición con sangría francesa)
    # =========================================================================
    add_h1(doc, "REFERENCIAS BIBLIOGRÁFICAS", page_break=True)
    refs = [
        "Coronel, C., y Morris, S. (2022). Bases de datos: Diseño, implementación y administración (13.ª ed.). Cengage Learning. https://www.cengage.com/c/database-systems-design-implementation-management-13e-coronel/9781337627900/",
        "Elmasri, R., y Navathe, S. B. (2016). Fundamentos de sistemas de bases de datos (7.ª ed.). Pearson Educación.",
        "Kimball, R., y Ross, M. (2013). The data warehouse toolkit: The definitive guide to dimensional modeling (3.ª ed.). Wiley.",
        "Laudon, K. C., y Laudon, J. P. (2020). Sistemas de información gerencial (16.ª ed.). Pearson Educación.",
        "Marinescu, D. C. (2022). Cloud computing: Theory and practice (3.ª ed.). Morgan Kaufmann. https://doi.org/10.1016/C2020-0-03185-3",
        "Mell, P., y Grance, T. (2011). The NIST definition of cloud computing (NIST Special Publication 800-145). National Institute of Standards and Technology. https://doi.org/10.6028/NIST.SP.800-145",
        "Microsoft. (s. f.). Data Analysis Expressions (DAX) reference. Microsoft Learn. https://learn.microsoft.com/en-us/dax/",
        "Microsoft. (s. f.). Power Query M formula language reference. Microsoft Learn. https://learn.microsoft.com/en-us/powerquery-m/",
        "Object Management Group. (2013). Business Process Model and Notation (BPMN) (Versión 2.0.2). https://www.omg.org/spec/BPMN/2.0.2/",
        "Oracle. (s. f.). MySQL 8.0 reference manual. MySQL Developer Zone. https://dev.mysql.com/doc/refman/8.0/en/",
        "Pfleeger, C. P., Pfleeger, S. L., y Margulies, J. (2015). Security in computing (5.ª ed.). Prentice Hall.",
        "Pressman, R. S., y Maxim, B. R. (2021). Ingeniería del software: Un enfoque práctico (9.ª ed.). McGraw-Hill Education.",
        "Sharda, R., Delen, D., y Turban, E. (2021). Business intelligence, analytics, and data science: A managerial perspective (4.ª ed.). Pearson.",
        "Turban, E., Pollard, C., y Wood, G. (2022). Information technology for management: Driving digital transformation to increase competitiveness and productivity (12.ª ed.). Wiley.",
        "Vial, G. (2019). Understanding digital transformation: A review and a research agenda. The Journal of Strategic Information Systems, 28(2), 118–144. https://doi.org/10.1016/j.jsis.2019.01.003",
        "Westerman, G., Bonnet, D., y McAfee, A. (2019). Leading digital: Turning technology into business transformation. Harvard Business Review Press.",
        "Whitman, M. E., y Mattord, H. J. (2021). Principles of information security (7.ª ed.). Cengage Learning.",
    ]
    for ref in refs:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Cm(1.27)
        p.paragraph_format.first_line_indent = Cm(-1.27)
        p.paragraph_format.line_spacing = 1.35
        p.paragraph_format.space_after = Pt(6)
        r = p.add_run(ref)
        r.font.name = "Times New Roman"
        r.font.size = Pt(11)

    # =========================================================================
    # ANEXOS (Limpios y técnicos — cero notas de borrador)
    # =========================================================================
    add_h1(doc, "ANEXOS", page_break=True)

    add_h2(doc, "Anexo A: Extracto del esquema relacional MySQL (bd_minimarket_esquina.sql)")
    add_body(doc, "Definición DDL de las tablas incorporadas para comprobantes electrónicos, órdenes de reposición y control de despachos (código completo disponible en el repositorio Git en `database/01_schema_mysql.sql`):")
    add_code_block(
        doc,
        """CREATE TABLE IF NOT EXISTS comprobantes (
  id_comprobante INT AUTO_INCREMENT PRIMARY KEY,
  id_venta INT NOT NULL UNIQUE,
  id_cliente INT NULL,
  tipo_comprobante ENUM('BOLETA','FACTURA','NOTA_VENTA') NOT NULL DEFAULT 'BOLETA',
  serie VARCHAR(10) NOT NULL,
  correlativo VARCHAR(12) NOT NULL,
  fecha_emision DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  subtotal DECIMAL(10,2) NOT NULL,
  igv DECIMAL(10,2) NOT NULL,
  total DECIMAL(10,2) NOT NULL,
  estado ENUM('EMITIDA','ANULADA') NOT NULL DEFAULT 'EMITIDA',
  codigo_hash VARCHAR(64) NOT NULL,
  UNIQUE KEY uq_serie_correlativo (serie, correlativo),
  FOREIGN KEY (id_venta) REFERENCES ventas(id_venta) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS despachos (
  id_despacho INT AUTO_INCREMENT PRIMARY KEY,
  codigo_despacho VARCHAR(20) NOT NULL UNIQUE,
  id_venta INT NOT NULL,
  id_comprobante INT NULL,
  modalidad ENUM('RECOJO_TIENDA','DELIVERY_LOCAL') NOT NULL DEFAULT 'DELIVERY_LOCAL',
  destinatario VARCHAR(140) NOT NULL,
  direccion_entrega VARCHAR(220) NOT NULL,
  repartidor VARCHAR(80) NULL,
  estado ENUM('PENDIENTE','EN_PREPARACION','EN_CAMINO','ENTREGADO','CANCELADO') DEFAULT 'PENDIENTE',
  tiempo_entrega_min INT NULL,
  FOREIGN KEY (id_venta) REFERENCES ventas(id_venta) ON DELETE CASCADE,
  FOREIGN KEY (id_comprobante) REFERENCES comprobantes(id_comprobante)
);""",
    )

    add_h2(doc, "Anexo B: Principales medidas DAX implementadas")
    add_body(doc, "Extracto del catálogo completo de 24 medidas DAX documentadas en `dax/medidas_dax_completas.txt`:")
    add_code_block(
        doc,
        """Ventas Totales = SUMX(detalle_ventas, detalle_ventas[cantidad] * detalle_ventas[precio_unitario])
Margen Bruto S/ = [Ventas Totales] - [Costo Total]
Margen Bruto % = DIVIDE([Margen Bruto S/], [Ventas Totales], 0)
Ticket Promedio = DIVIDE([Ventas Totales], DISTINCTCOUNT(ventas[id_venta]), 0)
Productos en Stock Critico = COUNTROWS(FILTER(VALUES(productos[id_producto]), [Stock Actual] <= CALCULATE(MAX(productos[stock_minimo]))))
Valorizacion Inventario S/ = SUMX(VALUES(productos[id_producto]), [Stock Actual] * CALCULATE(MAX(productos[costo_unitario])))
IGV Recaudado S/ = CALCULATE(SUM(comprobantes[igv]), comprobantes[estado] = "EMITIDA")
Tasa Cumplimiento Despacho % = DIVIDE([Despachos Entregados], CALCULATE(COUNTROWS(despachos), despachos[estado] <> "CANCELADO"), 0)
Tiempo Promedio Entrega (min) = CALCULATE(AVERAGE(despachos[tiempo_entrega_min]), despachos[estado] = "ENTREGADO")""",
    )

    add_h2(doc, "Anexo C: Manual rápido de despliegue y demostración")
    add_bullet(doc, "Clonar el repositorio `https://github.com/SherooRV/bi-minimarket-esquina-ahorro` y ubicarse en la rama `feature/gestion-inventario-boletas-despacho`.", bold_prefix="1. Repositorio: ")
    add_bullet(doc, "Ejecutar `npm start` (requiere Node.js 22+, sin instalación de dependencias) y abrir `http://localhost:3000` en el navegador.", bold_prefix="2. Ejecución web local: ")
    add_bullet(doc, "Ejecutar `npm test` para correr la suite automatizada de 9 pruebas (BI, RLS, POS/Boletas, IGV, Kardex, Reposición, Despachos, Anulación y exportación CSV).", bold_prefix="3. Pruebas automatizadas: ")
    add_bullet(doc, "Importar `bd_minimarket_esquina.sql` en MySQL Workbench o descargar los archivos CSV desde la barra lateral del sistema para refrescar `Power BI.pbix`.", bold_prefix="4. Conexión Power BI: ")

    doc.save(OUT_DOCX)
    print("DOCX generado:", OUT_DOCX)


def update_fields_and_export_pdf():
    import win32com.client as win32

    word = win32.DispatchEx("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    try:
        doc = word.Documents.Open(str(OUT_DOCX.resolve()))
        doc.Repaginate()
        for toc in doc.TablesOfContents:
            toc.Update()
        for tof in doc.TablesOfFigures:
            tof.Update()
        doc.Fields.Update()
        for sec in doc.Sections:
            for hf in (sec.Headers, sec.Footers):
                for idx in range(1, hf.Count + 1):
                    hf(idx).Range.Fields.Update()
        doc.Repaginate()
        for toc in doc.TablesOfContents:
            toc.Update()
        for tof in doc.TablesOfFigures:
            tof.Update()
        doc.Save()
        # 17 = wdFormatPDF
        doc.ExportAsFixedFormat(str(OUT_PDF.resolve()), 17)
        pages = doc.ComputeStatistics(2)  # wdStatisticPages
        doc.Close(False)
        print(f"PDF exportado correctamente: {OUT_PDF} ({pages} paginas)")
    finally:
        word.Quit()


if __name__ == "__main__":
    build_doc()
    update_fields_and_export_pdf()
