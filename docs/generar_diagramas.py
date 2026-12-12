"""
Generador de diagramas tecnicos de alta resolucion (PNG) para Capitulos III y IV
Minimarket "La Esquina del Ahorro S.A.C." - Proyecto Final UTP
"""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = Path(__file__).resolve().parent / "assets"
OUT_DIR.mkdir(parents=True, exist_ok=True)

FONT_REG = r"C:\Windows\Fonts\segoeui.ttf"
FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"

def fnt(size, bold=False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)

def rr(draw, box, r=16, fill="#ffffff", outline="#cbd5e1", width=2):
    draw.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)

def wrap_text(draw, text, font, max_w):
    words = text.split()
    lines, cur = [], []
    for w in words:
        test = " ".join(cur + [w])
        bbox = draw.textbbox((0, 0), test, font=font)
        if bbox[2] - bbox[0] <= max_w or not cur:
            cur.append(w)
        else:
            lines.append(" ".join(cur))
            cur = [w]
    if cur:
        lines.append(" ".join(cur))
    return lines

def draw_centered_text(draw, box, text, font, fill="#0f172a", line_gap=6):
    x1, y1, x2, y2 = box
    lines = wrap_text(draw, text, font, x2 - x1 - 24)
    heights = [draw.textbbox((0, 0), l, font=font)[3] - draw.textbbox((0, 0), l, font=font)[1] for l in lines]
    total_h = sum(heights) + line_gap * (len(lines) - 1)
    y = y1 + (y2 - y1 - total_h) / 2
    for l, h in zip(lines, heights):
        w = draw.textbbox((0, 0), l, font=font)[2] - draw.textbbox((0, 0), l, font=font)[0]
        draw.text((x1 + (x2 - x1 - w) / 2, y), l, font=font, fill=fill)
        y += h + line_gap

def arrow(draw, p1, p2, color="#0f766e", width=4, head=14):
    import math
    draw.line([p1, p2], fill=color, width=width)
    ang = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
    a1 = (p2[0] - head * math.cos(ang - 0.45), p2[1] - head * math.sin(ang - 0.45))
    a2 = (p2[0] - head * math.cos(ang + 0.45), p2[1] - head * math.sin(ang + 0.45))
    draw.polygon([p2, a1, a2], fill=color)

def header_banner(draw, W, title, subtitle):
    draw.rectangle([0, 0, W, 118], fill="#0f291e")
    draw.rectangle([0, 118, W, 124], fill="#d97706")
    draw.text((54, 24), title, font=fnt(34, True), fill="#ffffff")
    draw.text((54, 72), subtitle, font=fnt(20, False), fill="#a7f3d0")


# ---------------------------------------------------------------------------
# FIGURA 1: MAPA DE MACROPROCESOS (3.4.1)
# ---------------------------------------------------------------------------
def gen_macroprocesos():
    W, H = 1800, 1020
    img = Image.new("RGB", (W, H), "#f8fafc")
    d = ImageDraw.Draw(img)
    header_banner(d, W, "MAPA DE MACROPROCESOS — MINIMARKET LA ESQUINA DEL AHORRO S.A.C.",
                  "Arquitectura de procesos estratégicos, misionales (cadena de valor) y de soporte")

    # Nivel Estrategico
    rr(d, [60, 165, 1740, 385], 20, fill="#ecfdf5", outline="#059669", width=3)
    d.text((90, 184), "PROCESOS ESTRATÉGICOS (DIRECCIÓN Y ANALÍTICA)", font=fnt(22, True), fill="#065f46")
    est = [
        ("Planificación Comercial", "Metas de ventas, política de precios y margen por categoría"),
        ("Inteligencia de Negocios (BI)", "Tablero gerencial Power BI, DAX y análisis de rotación"),
        ("Gestión de Abastecimiento", "Aprobación de órdenes de reposición y evaluación de proveedores"),
    ]
    for i, (t, s) in enumerate(est):
        x1 = 95 + i * 545
        rr(d, [x1, 232, x1 + 510, 355], 14, fill="#ffffff", outline="#10b981", width=2)
        d.text((x1 + 22, 248), t, font=fnt(22, True), fill="#0f172a")
        draw_centered_text(d, [x1 + 10, 282, x1 + 500, 348], s, fnt(17), "#475569")

    # Nivel Misional
    rr(d, [60, 430, 1740, 710], 20, fill="#ffffff", outline="#0f766e", width=4)
    d.text((90, 450), "PROCESOS MISIONALES — CADENA DE VALOR OPERATIVA", font=fnt(22, True), fill="#0f766e")
    mis = [
        ("1. Abastecimiento y Recepción", "Órdenes de reposición (OC) e ingreso verificado de proveedores"),
        ("2. Inventario y Kardex", "Control de stock mínimo, reposición en góndola y mermas"),
        ("3. Caja POS y Boletas", "Venta multicanal, emisión B001/F001 (IGV 18%) y descarga automática"),
        ("4. Despacho y Entregas", "Armado Kanban, guía de despacho, delivery local y recojo"),
    ]
    for i, (t, s) in enumerate(mis):
        x1 = 92 + i * 412
        rr(d, [x1, 505, x1 + 365, 675], 16, fill="#0f766e", outline="#0f291e", width=2)
        draw_centered_text(d, [x1 + 10, 515, x1 + 355, 575], t, fnt(21, True), "#ffffff")
        draw_centered_text(d, [x1 + 14, 578, x1 + 351, 665], s, fnt(16), "#d1fae5")
        if i < 3:
            arrow(d, (x1 + 368, 590), (x1 + 408, 590), color="#d97706", width=5, head=15)

    # Nivel Soporte
    rr(d, [60, 755, 1740, 975], 20, fill="#fffbeb", outline="#d97706", width=3)
    d.text((90, 774), "PROCESOS DE SOPORTE Y GOBIERNO DE DATOS", font=fnt(22, True), fill="#92400e")
    sop = [
        ("Control Financiero y Tributario", "Cuadratura diaria de caja, subtotal gravado e IGV 18%"),
        ("Infraestructura TI y Seguridad (RLS)", "BD MySQL 10 tablas, API REST, copias de respaldo y roles"),
        ("Calidad de Datos y ETL", "Depuración automática Power Query (M) y validación referencial"),
    ]
    for i, (t, s) in enumerate(sop):
        x1 = 95 + i * 545
        rr(d, [x1, 822, x1 + 510, 945], 14, fill="#ffffff", outline="#f59e0b", width=2)
        d.text((x1 + 22, 838), t, font=fnt(22, True), fill="#0f172a")
        draw_centered_text(d, [x1 + 10, 872, x1 + 500, 938], s, fnt(17), "#475569")

    # Flechas entre niveles
    arrow(d, (900, 388), (900, 427), color="#059669", width=5)
    arrow(d, (900, 752), (900, 713), color="#d97706", width=5)

    img.save(OUT_DIR / "fig01_macroprocesos.png")


# ---------------------------------------------------------------------------
# FIGURA 2: BPMN TO-BE (3.4.2)
# ---------------------------------------------------------------------------
def gen_bpmn():
    W, H = 1900, 1120
    img = Image.new("RGB", (W, H), "#f8fafc")
    d = ImageDraw.Draw(img)
    header_banner(d, W, "MODELADO BPMN 2.0 — PROCESO PROPUESTO (TO-BE)",
                  "Flujo integrado de Caja POS, Boletas Electrónicas, Kardex Automático, Despacho Kanban y BI Gerencial")

    lanes = [
        ("CAJERO\n(POS)", "#ecfdf5", "#059669"),
        ("SISTEMA + BD\n(MySQL / ETL)", "#eff6ff", "#2563eb"),
        ("ALMACÉN Y\nDESPACHO", "#fffbeb", "#d97706"),
        ("GERENCIA\n(POWER BI)", "#f5f3ff", "#7c3aed"),
    ]
    top0 = 155
    lane_h = 225
    for idx, (label, bg, col) in enumerate(lanes):
        y1 = top0 + idx * lane_h
        y2 = y1 + lane_h - 12
        d.rectangle([50, y1, 1850, y2], fill=bg, outline=col, width=2)
        d.rectangle([50, y1, 225, y2], fill=col)
        draw_centered_text(d, [55, y1, 220, y2], label, fnt(22, True), "#ffffff")

    def task(x, lane_idx, w, text, fill="#ffffff", border="#0f172a"):
        y_mid = top0 + lane_idx * lane_h + (lane_h - 12) // 2
        box = [x, y_mid - 58, x + w, y_mid + 58]
        rr(d, box, 14, fill=fill, outline=border, width=3)
        draw_centered_text(d, box, text, fnt(18, True), "#0f172a")
        return (x, y_mid, x + w, y_mid)

    def circle_ev(cx, lane_idx, fill, outline, r=28):
        cy = top0 + lane_idx * lane_h + (lane_h - 12) // 2
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill, outline=outline, width=4)
        return (cx, cy)

    def diamond(cx, lane_idx, label):
        cy = top0 + lane_idx * lane_h + (lane_h - 12) // 2
        r = 58
        pts = [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)]
        d.polygon(pts, fill="#fef3c7", outline="#b45309", width=3)
        draw_centered_text(d, [cx - 46, cy - 30, cx + 46, cy + 30], label, fnt(14, True), "#78350f")
        return (cx, cy)

    # Lane 0: Cajero
    s_ev = circle_ev(285, 0, "#dcfce7", "#15803d")
    t1 = task(355, 0, 250, "Registrar venta en Caja POS (SKU, pago)", border="#059669")
    t2 = task(670, 0, 260, "Emitir Boleta B001 o Factura F001 (IGV 18%)", border="#059669")
    arrow(d, (s_ev[0] + 28, s_ev[1]), (t1[0] - 2, t1[1]), "#059669", 4)
    arrow(d, (t1[2] + 2, t1[1]), (t2[0] - 2, t2[1]), "#059669", 4)

    # Lane 1: Sistema + BD
    t3 = task(670, 1, 260, "Validar y descontar stock en Kardex (MySQL)", border="#2563eb")
    g1 = diamond(1045, 1, "¿Stock\n<= Mín?")
    t4 = task(1165, 1, 255, "Generar alerta crítica y sugerir Orden OC", border="#dc2626")
    t5 = task(1495, 1, 285, "Ejecutar ETL Power Query (M) y vistas BI", border="#2563eb")
    arrow(d, (800, t2[1] + 58), (800, t3[1] - 58), "#2563eb", 4)
    arrow(d, (t3[2] + 2, t3[1]), (g1[0] - 58, g1[1]), "#2563eb", 4)
    arrow(d, (g1[0] + 58, g1[1]), (t4[0] - 2, t4[1]), "#dc2626", 4)
    d.text((1112, g1[1] - 26), "Sí", font=fnt(16, True), fill="#dc2626")
    arrow(d, (t4[2] + 2, t4[1]), (t5[0] - 2, t5[1]), "#2563eb", 4)

    # Lane 2: Almacen y Despacho
    g2 = diamond(470, 2, "¿Requiere\ndespacho?")
    t6 = task(610, 2, 265, "Crear Orden DSP Kanban (Pend. → En Camino)", border="#d97706")
    t7 = task(940, 2, 255, "Emitir Guía de Despacho y entregar pedido", border="#d97706")
    e_ev = circle_ev(1305, 2, "#fee2e2", "#b91c1c", r=26)
    d.ellipse([1305 - 18, e_ev[1] - 18, 1305 + 18, e_ev[1] + 18], outline="#b91c1c", width=3)
    d.text((1342, e_ev[1] - 14), "Entregado", font=fnt(16, True), fill="#7f1d1d")

    # Orthogonal connector from t3 to g2
    d.line([(720, t3[1] + 58), (720, t3[1] + 92), (470, t3[1] + 92)], fill="#d97706", width=4)
    arrow(d, (470, t3[1] + 92), (470, g2[1] - 58), "#d97706", 4)
    arrow(d, (g2[0] + 58, g2[1]), (t6[0] - 2, t6[1]), "#d97706", 4)
    d.text((545, g2[1] - 26), "Sí", font=fnt(16, True), fill="#b45309")
    arrow(d, (t6[2] + 2, t6[1]), (t7[0] - 2, t7[1]), "#d97706", 4)
    arrow(d, (t7[2] + 2, t7[1]), (e_ev[0] - 26, e_ev[1]), "#d97706", 4)

    # Lane 3: Gerencia
    t8 = task(1060, 3, 290, "Aprobar órdenes de reposición a proveedor", border="#7c3aed")
    t9 = task(1495, 3, 290, "Analizar KPIs DAX (Ventas, Margen, OTIF, RLS)", border="#7c3aed")
    arrow(d, (1640, t5[1] + 58), (1640, t9[1] - 58), "#7c3aed", 4)
    # Clean routed connector from t4 -> t8 passing right of Entregado
    d.line([(1420, t4[1] + 58), (1460, t4[1] + 58), (1460, t8[1] - 90), (1205, t8[1] - 90)], fill="#7c3aed", width=3)
    arrow(d, (1205, t8[1] - 90), (1205, t8[1] - 58), "#7c3aed", 3)
    arrow(d, (t9[0] - 2, t9[1]), (t8[2] + 2, t8[1]), "#7c3aed", 4)

    img.save(OUT_DIR / "fig02_bpmn_tobe.png")


# ---------------------------------------------------------------------------
# FIGURA 3: DIAGRAMA DE CASOS DE USO (3.4.3)
# ---------------------------------------------------------------------------
def gen_casos_uso():
    W, H = 1800, 1020
    img = Image.new("RGB", (W, H), "#f8fafc")
    d = ImageDraw.Draw(img)
    header_banner(d, W, "DIAGRAMA DE CASOS DE USO — SISTEMA INTEGRAL BI Y OPERACIONES",
                  "Actores operativos, gerenciales y proceso automatizado ETL en Minimarket La Esquina del Ahorro S.A.C.")

    # System boundary
    rr(d, [410, 155, 1390, 980], 24, fill="#ffffff", outline="#0f766e", width=4)
    d.text((445, 174), "Sistema Integral BI, Inventario, Boletas y Despacho", font=fnt(24, True), fill="#0f766e")

    def actor(cx, cy, name, color="#0f172a"):
        d.ellipse([cx - 22, cy - 60, cx + 22, cy - 16], outline=color, width=4, fill="#ffffff")
        d.line([(cx, cy - 16), (cx, cy + 32)], fill=color, width=4)
        d.line([(cx - 32, cy + 2), (cx + 32, cy + 2)], fill=color, width=4)
        d.line([(cx, cy + 32), (cx - 24, cy + 68)], fill=color, width=4)
        d.line([(cx, cy + 32), (cx + 24, cy + 68)], fill=color, width=4)
        draw_centered_text(d, [cx - 140, cy + 74, cx + 140, cy + 128], name, fnt(19, True), color)

    a_adm = (180, 310)
    a_caj = (180, 740)
    a_alm = (1620, 340)
    a_etl = (1620, 760)
    actor(*a_adm, "Administrador\nGeneral", "#0f766e")
    actor(*a_caj, "Cajero POS", "#2563eb")
    actor(*a_alm, "Auxiliar Almacén\ny Despacho", "#d97706")
    actor(*a_etl, "Proceso ETL /\nPower BI", "#7c3aed")

    ucs = [
        ("UC-01: Consultar Dashboard BI y Rentabilidad (RLS)", 650, 260, "#ecfdf5", "#059669"),
        ("UC-02: Aprobar Órdenes de Reposición (OC)", 650, 420, "#ecfdf5", "#059669"),
        ("UC-03: Registrar Venta y Emitir Boleta/Factura (IGV)", 650, 610, "#eff6ff", "#2563eb"),
        ("UC-04: Anular Comprobante con Reingreso a Kardex", 650, 800, "#eff6ff", "#2563eb"),
        ("UC-05: Gestionar Inventario, Mermas y Kardex", 1140, 270, "#fffbeb", "#d97706"),
        ("UC-06: Recibir Mercadería de Proveedores", 1140, 445, "#fffbeb", "#d97706"),
        ("UC-07: Gestionar Despachos Kanban y Guías", 1140, 620, "#fffbeb", "#d97706"),
        ("UC-08: Extraer Datos ETL y Exportar CSV/Power BI", 1140, 820, "#f5f3ff", "#7c3aed"),
    ]
    uc_pos = {}
    for label, cx, cy, bg, col in ucs:
        box = [cx - 210, cy - 52, cx + 210, cy + 52]
        d.ellipse(box, fill=bg, outline=col, width=3)
        draw_centered_text(d, [cx - 170, cy - 36, cx + 170, cy + 36], label, fnt(16, True), "#0f172a")
        uc_pos[label[:5]] = (cx, cy)

    # Connections
    for k in ("UC-01", "UC-02", "UC-04"):
        d.line([(a_adm[0] + 35, a_adm[1]), (uc_pos[k][0] - 210, uc_pos[k][1])], fill="#0f766e", width=3)
    for k in ("UC-03", "UC-04"):
        d.line([(a_caj[0] + 35, a_caj[1]), (uc_pos[k][0] - 210, uc_pos[k][1])], fill="#2563eb", width=3)
    for k in ("UC-05", "UC-06", "UC-07"):
        d.line([(a_alm[0] - 35, a_alm[1]), (uc_pos[k][0] + 210, uc_pos[k][1])], fill="#d97706", width=3)
    d.line([(a_etl[0] - 35, a_etl[1]), (uc_pos["UC-08"][0] + 210, uc_pos["UC-08"][1])], fill="#7c3aed", width=3)

    img.save(OUT_DIR / "fig03_casos_uso.png")


# ---------------------------------------------------------------------------
# FIGURA 4: ARQUITECTURA EN 3 CAPAS (4.1)
# ---------------------------------------------------------------------------
def gen_arquitectura():
    W, H = 1800, 1020
    img = Image.new("RGB", (W, H), "#f8fafc")
    d = ImageDraw.Draw(img)
    header_banner(d, W, "ARQUITECTURA DEL SISTEMA — DISEÑO DESACOPLADO EN 3 CAPAS",
                  "Integración de operación transaccional (POS, Boletas, Inventario, Despacho) con analítica Power BI")

    # Capa 1: Presentacion
    rr(d, [60, 160, 1740, 390], 20, fill="#ecfdf5", outline="#059669", width=3)
    d.text((90, 178), "CAPA 1: PRESENTACIÓN Y EXPLOTACIÓN GERENCIAL", font=fnt(22, True), fill="#065f46")
    c1 = [
        ("Caja POS y Boletas", "Emisión B001/F001 (IGV 18%)\nVista imprimible + QR"),
        ("Inventario y Kardex", "Semáforo stock crítico\nÓrdenes de reposición OC"),
        ("Despachos Kanban", "Pendiente → Entregado\nGuías y métrica OTIF"),
        ("Power BI Desktop + BI Web", "24 medidas DAX, 3+ vistas\nSeguridad por rol (RLS)"),
    ]
    for i, (t, s) in enumerate(c1):
        x1 = 92 + i * 410
        rr(d, [x1, 228, x1 + 382, 362], 14, fill="#ffffff", outline="#10b981", width=2)
        draw_centered_text(d, [x1 + 10, 236, x1 + 372, 282], t, fnt(20, True), "#0f172a")
        draw_centered_text(d, [x1 + 10, 284, x1 + 372, 354], s, fnt(16), "#475569")

    # Capa 2: Aplicacion e Integracion
    rr(d, [60, 445, 1740, 675], 20, fill="#eff6ff", outline="#2563eb", width=3)
    d.text((90, 463), "CAPA 2: LÓGICA DE NEGOCIO, API REST Y MOTOR ETL", font=fnt(22, True), fill="#1d4ed8")
    rr(d, [92, 515, 1080, 645], 14, fill="#ffffff", outline="#3b82f6", width=2)
    d.text((120, 530), "Servidor API REST (Node.js 22)", font=fnt(22, True), fill="#1e3a8a")
    d.text((120, 568), "• Transacciones atómicas: venta → boleta IGV → descarga Kardex → orden despacho", font=fnt(17), fill="#334155")
    d.text((120, 600), "• Control de acceso por rol (RLS: Gerencia / Caja / Almacén) + exportación CSV", font=fnt(17), fill="#334155")

    rr(d, [1120, 515, 1708, 645], 14, fill="#ffffff", outline="#f59e0b", width=2)
    d.text((1148, 530), "Motor ETL Power Query (Lenguaje M)", font=fnt(22, True), fill="#92400e")
    d.text((1148, 568), "• Extracción, tipificación y limpieza", font=fnt(17), fill="#334155")
    d.text((1148, 600), "• Carga al esquema estrella Power BI", font=fnt(17), fill="#334155")

    # Capa 3: Datos
    rr(d, [60, 730, 1740, 965], 20, fill="#0f291e", outline="#0f766e", width=4)
    d.text((90, 748), "CAPA 3: PERSISTENCIA RELACIONAL Y VISTAS ANALÍTICAS", font=fnt(22, True), fill="#fbbf24")
    rr(d, [92, 800, 1140, 935], 14, fill="#134e4a", outline="#2dd4bf", width=2)
    d.text((120, 814), "Base de Datos Relacional: MySQL 8.0 / SQLite Local (bd_minimarket_esquina)", font=fnt(21, True), fill="#ffffff")
    d.text((120, 852), "10 Tablas normalizadas: categorias, proveedores, productos, clientes, ventas, detalle_ventas,", font=fnt(17), fill="#ccfbf1")
    d.text((120, 882), "comprobantes, movimientos_inventario, ordenes_reposicion y despachos (PK / FK / CHECK).", font=fnt(17), fill="#ccfbf1")

    rr(d, [1175, 800, 1708, 935], 14, fill="#1e293b", outline="#94a3b8", width=2)
    d.text((1202, 814), "4 Vistas SQL para Power BI", font=fnt(21, True), fill="#fde68a")
    d.text((1202, 852), "• vw_fact_ventas  • vw_estado_inventario", font=fnt(17), fill="#e2e8f0")
    d.text((1202, 882), "• vw_kpis_comprobantes • vw_kpis_despachos", font=fnt(17), fill="#e2e8f0")

    # Flechas verticales
    for x in (300, 710, 1120, 1490):
        arrow(d, (x, 392), (x, 442), "#0f766e", 4)
    for x in (580, 1410):
        arrow(d, (x, 677), (x, 727), "#2563eb", 4)

    img.save(OUT_DIR / "fig04_arquitectura.png")


# ---------------------------------------------------------------------------
# FIGURA 5: MODELO ENTIDAD-RELACION AMPLIADO (10 TABLAS) (4.2.1)
# ---------------------------------------------------------------------------
def gen_modelo_er():
    W, H = 1920, 1180
    img = Image.new("RGB", (W, H), "#f8fafc")
    d = ImageDraw.Draw(img)
    header_banner(d, W, "MODELO ENTIDAD-RELACIÓN AMPLIADO (10 TABLAS) — bd_minimarket_esquina",
                  "Esquema relacional normalizado en MySQL 8.0 que sustenta POS, Boletas, Inventario/Kardex, Despachos y Power BI")

    def table_box(x, y, w, title, fields, head_col="#0f766e"):
        row_h = 28
        h = 44 + len(fields) * row_h + 10
        rr(d, [x, y, x + w, y + h], 12, fill="#ffffff", outline=head_col, width=3)
        d.rounded_rectangle([x, y, x + w, y + 40], radius=12, fill=head_col)
        d.rectangle([x, y + 26, x + w, y + 40], fill=head_col)
        d.text((x + 14, y + 9), title, font=fnt(19, True), fill="#ffffff")
        fy = y + 48
        for f in fields:
            col = "#0f766e" if f.startswith("PK ") else "#2563eb" if f.startswith("FK ") else "#334155"
            d.text((x + 14, fy), f, font=fnt(15, f.startswith(("PK ", "FK "))), fill=col)
            fy += row_h
        return (x, y, x + w, y + h)

    # Row 1: Maestras
    b_cat = table_box(55, 165, 310, "categorias", ["PK id_categoria", "UK nombre_categoria"], "#0f766e")
    b_pro = table_box(470, 155, 360, "productos", [
        "PK id_producto", "UK sku", "nombre_producto", "FK id_categoria", "FK id_proveedor",
        "precio_venta / costo_unitario", "stock_minimo / unidad_medida"
    ], "#0f766e")
    b_prv = table_box(950, 165, 340, "proveedores", ["PK id_proveedor", "razon_social", "UK ruc", "telefono / correo"], "#0f766e")
    b_ord = table_box(1410, 155, 450, "ordenes_reposicion", [
        "PK id_orden", "UK codigo_orden", "FK id_producto", "FK id_proveedor",
        "cantidad_solicitada / costo_total", "estado (PEND/APROB/RECIB)"
    ], "#d97706")

    # Row 2: Transaccionales
    b_cli = table_box(55, 510, 340, "clientes", [
        "PK id_cliente", "tipo_documento (DNI/RUC)", "UK numero_documento", "nombre_razon_social", "direccion / telefono"
    ], "#2563eb")
    b_ven = table_box(490, 510, 340, "ventas", [
        "PK id_venta", "fecha_venta", "turno / metodo_pago", "FK id_cliente", "observaciones"
    ], "#2563eb")
    b_det = table_box(930, 510, 355, "detalle_ventas", [
        "PK id_detalle_venta", "FK id_venta", "FK id_producto", "cantidad", "precio_unitario / costo_unitario"
    ], "#2563eb")
    b_mov = table_box(1410, 495, 450, "movimientos_inventario", [
        "PK id_movimiento", "FK id_producto", "fecha_movimiento", "tipo_movimiento (Compra/Venta/Merma)",
        "cantidad_mov / stock_actual", "referencia / observacion"
    ], "#d97706")

    # Row 3: Comprobantes y Despachos
    b_cmp = table_box(420, 825, 470, "comprobantes", [
        "PK id_comprobante", "FK id_venta (1:1) / FK id_cliente", "tipo_comprobante (BOLETA/FACTURA)",
        "UK serie - correlativo (B001/F001)", "subtotal / igv (18%) / total", "estado (EMITIDA/ANULADA) / hash"
    ], "#7c3aed")
    b_dsp = table_box(1040, 825, 520, "despachos", [
        "PK id_despacho", "UK codigo_despacho (DSP-2026)", "FK id_venta / FK id_comprobante",
        "modalidad (DELIVERY / RECOJO)", "destinatario / direccion / repartidor", "estado (PEND → ENTREGADO) / min"
    ], "#b45309")

    # Connectors (clean orthogonal/direct lines)
    def mid_r(b): return (b[2], (b[1] + b[3]) // 2)
    def mid_l(b): return (b[0], (b[1] + b[3]) // 2)
    def mid_b(b): return ((b[0] + b[2]) // 2, b[3])
    def mid_t(b): return ((b[0] + b[2]) // 2, b[1])

    arrow(d, mid_r(b_cat), mid_l(b_pro), "#0f766e", 3)
    arrow(d, mid_l(b_prv), mid_r(b_pro), "#0f766e", 3)
    arrow(d, mid_r(b_prv), mid_l(b_ord), "#d97706", 3)
    arrow(d, (b_pro[2], b_pro[3] - 35), (b_det[0] + 50, b_det[1]), "#2563eb", 3)
    arrow(d, (b_pro[2], b_pro[3] - 10), (b_mov[0], b_mov[1] + 50), "#d97706", 3)
    arrow(d, mid_r(b_cli), mid_l(b_ven), "#2563eb", 3)
    arrow(d, mid_r(b_ven), mid_l(b_det), "#2563eb", 3)
    arrow(d, mid_b(b_ven), mid_t(b_cmp), "#7c3aed", 4)
    arrow(d, mid_r(b_cmp), mid_l(b_dsp), "#b45309", 4)
    arrow(d, (b_ven[2] - 20, b_ven[3]), (b_dsp[0] + 60, b_dsp[1]), "#b45309", 3)

    # Legend
    rr(d, [55, 860, 340, 1085], 12, fill="#ffffff", outline="#cbd5e1", width=2)
    d.text((75, 878), "Leyenda de Módulos", font=fnt(18, True), fill="#0f172a")
    for idx, (col, lbl) in enumerate([
        ("#0f766e", "Tablas Maestras (Catálogo)"),
        ("#2563eb", "Ventas y Clientes (POS)"),
        ("#d97706", "Inventario, Kardex y OC"),
        ("#7c3aed", "Boletas y Facturas (IGV)"),
        ("#b45309", "Despachos y Entregas"),
    ]):
        y = 918 + idx * 31
        d.rectangle([75, y, 97, y + 18], fill=col)
        d.text((108, y - 2), lbl, font=fnt(15), fill="#334155")

    img.save(OUT_DIR / "fig05_modelo_er.png")


if __name__ == "__main__":
    gen_macroprocesos()
    gen_bpmn()
    gen_casos_uso()
    gen_arquitectura()
    gen_modelo_er()
    print("5 diagramas PNG generados correctamente en:", OUT_DIR)
