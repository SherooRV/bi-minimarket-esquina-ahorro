"""
Generador reproducible de datos semilla (12 meses 2026) para:
- MySQL (database/02_seed_mysql.sql y bd_minimarket_esquina.sql)
- Aplicacion Web Operativa + BI (app/data/seed.json)

Garantiza cuadratura exacta S/ 0.00 entre detalle_ventas, comprobantes (IGV 18%)
y saldo acumulado del Kardex (movimientos_inventario).
"""

import hashlib
import json
import random
from datetime import datetime, timedelta
from pathlib import Path


def main():
    random.seed(20261211)
    repo = Path(__file__).resolve().parent.parent
    (repo / "app" / "data").mkdir(parents=True, exist_ok=True)

    categorias = [
        (1, "Abarrotes"),
        (2, "Bebidas"),
        (3, "Lacteos"),
        (4, "Limpieza"),
        (5, "Panaderia y Snacks"),
        (6, "Cuidado Personal"),
    ]

    proveedores = [
        (1, "Distribuidora Lima Norte S.A.C.", "20512345678", "987654321", "ventas@limanorte.pe"),
        (2, "Comercializadora Andina E.I.R.L.", "20601122334", "945112233", "pedidos@andina.pe"),
        (3, "Insumos del Hogar S.A.", "20498877665", "991223344", "contacto@insumoshogar.pe"),
        (4, "Alicorp Distribucion Comas S.A.C.", "20554433221", "984556677", "comas@alicorpdist.pe"),
        (5, "Panificadora y Snacks del Norte S.R.L.", "20608899112", "977334455", "despachos@pannorte.pe"),
        (6, "Higiene & Bienestar Peru S.A.C.", "20537788990", "966221100", "comercial@higienebienestar.pe"),
    ]

    # Preserva SKU-001..SKU-006 originales y amplía a 24 productos en las 6 categorías
    productos = [
        (1,  "SKU-001", "Arroz Superior Bolsa 5 kg",            1, 1, 21.50, 17.20, 12, "BOLSA"),
        (2,  "SKU-002", "Aceite Vegetal Botella 900 ml",        1, 1,  8.90,  6.80, 15, "BOTELLA"),
        (3,  "SKU-003", "Gaseosa Sabor Naranja 1.5 L",          2, 2,  5.50,  3.80, 18, "BOTELLA"),
        (4,  "SKU-004", "Agua Mineral Sin Gas 625 ml",          2, 2,  2.00,  1.10, 20, "BOTELLA"),
        (5,  "SKU-005", "Leche Evaporada Tarro 400 g",          3, 1,  4.20,  3.30, 15, "TARRO"),
        (6,  "SKU-006", "Detergente en Polvo Bolsa 800 g",      4, 3,  9.50,  6.90, 10, "BOLSA"),
        (7,  "SKU-007", "Azucar Rubia Domestica 1 kg",          1, 4,  4.60,  3.50, 18, "BOLSA"),
        (8,  "SKU-008", "Fideos Tallarin Grueso 500 g",         1, 4,  3.40,  2.40, 15, "PAQUETE"),
        (9,  "SKU-009", "Atun Filete en Aceite Lata 170 g",     1, 1,  6.80,  5.10, 14, "LATA"),
        (10, "SKU-010", "Menestra Lenteja Calidad Extra 500 g", 1, 4,  5.20,  3.90, 12, "BOLSA"),
        (11, "SKU-011", "Gaseosa Cola Negra 2.25 L",            2, 2,  8.50,  6.20, 16, "BOTELLA"),
        (12, "SKU-012", "Jugo Nectar Durazno Caja 1 L",         2, 2,  5.20,  3.70, 14, "CAJA"),
        (13, "SKU-013", "Bebida Rehidratante Mora 500 ml",      2, 2,  3.50,  2.30, 18, "BOTELLA"),
        (14, "SKU-014", "Yogurt Bebible Fresa 1 kg",            3, 1,  7.90,  6.00, 12, "BOTELLA"),
        (15, "SKU-015", "Mantequilla con Sal Barra 200 g",      3, 1,  8.20,  6.40, 10, "BARRA"),
        (16, "SKU-016", "Queso Fresco Pasteurizado 250 g",      3, 1,  7.50,  5.70, 10, "PAQUETE"),
        (17, "SKU-017", "Lejia Desinfectante Botella 1 L",      4, 3,  4.80,  3.20, 15, "BOTELLA"),
        (18, "SKU-018", "Lavavajillas Liquido Limon 750 ml",    4, 3,  7.20,  5.10, 12, "BOTELLA"),
        (19, "SKU-019", "Pan de Molde Blanco Bolsa 480 g",      5, 5,  7.50,  5.60, 12, "BOLSA"),
        (20, "SKU-020", "Galletas Soda Pack x6",                5, 5,  4.50,  3.20, 20, "PACK"),
        (21, "SKU-021", "Papas Fritas Clasicas Familiar 140 g", 5, 5,  6.50,  4.60, 14, "BOLSA"),
        (22, "SKU-022", "Papel Higienico Doble Hoja x4",        6, 6,  6.90,  5.00, 16, "PACK"),
        (23, "SKU-023", "Jabon de Tocador Pack x3",             6, 6,  7.80,  5.70, 12, "PACK"),
        (24, "SKU-024", "Shampoo Nutritivo Frasco 400 ml",      6, 6, 14.90, 11.20, 10, "FRASCO"),
    ]

    clientes = [
        (1,  "SIN_DOC", "00000000",    "Cliente Varios",                     "Mostrador - Av. Universitaria 4520, Comas", ""),
        (2,  "DNI",     "45891234",    "Maria Elena Quispe Rojas",           "Jr. Los Laureles 214, Urb. El Retablo, Comas", "987112233"),
        (3,  "DNI",     "72345678",    "Carlos Alberto Mendoza Paredes",     "Av. Tupac Amaru Km 11.5 Mz C Lt 8, Comas", "991234567"),
        (4,  "DNI",     "41987654",    "Rosa Angelica Huaman Flores",        "Ca. Las Palmeras 142, Urb. San Agustin, Comas", "945678912"),
        (5,  "DNI",     "75432198",    "Jose Luis Torres Salazar",           "Av. Belaunde Oeste 389, Comas", "976543210"),
        (6,  "DNI",     "48123987",    "Lucia Fernanda Vargas Chavez",       "Jr. Puno 518, Urb. La Pascana, Comas", "982345678"),
        (7,  "RUC",     "20604512891", "Restaurante El Sabor Norteno S.A.C.","Av. Universitaria 4610, Comas", "998765432"),
        (8,  "RUC",     "10432198765", "Bodega y Jugueria Dona Carmen",      "Av. Mexico 720, Comas", "965432189"),
        (9,  "DNI",     "70112233",    "Diego Armando Castillo Vega",        "Ca. Los Claveles 305, Urb. San Felipe, Comas", "954321876"),
        (10, "RUC",     "20548791234", "Catering Eventos Norte E.I.R.L.",    "Av. Micaela Bastidas 812, Comas", "993214567"),
    ]

    movimientos = []
    stock = {}
    mov_id = 1
    for p in productos:
        pid, sku, nom, cid, prid, pv, cu, smin, um = p
        init_qty = smin * 3 + random.randint(5, 18)
        stock[pid] = init_qty
        movimientos.append({
            "id_movimiento": mov_id,
            "id_producto": pid,
            "fecha_movimiento": "2026-01-02 08:00:00",
            "tipo_movimiento": "Compra",
            "cantidad_mov": init_qty,
            "stock_actual": init_qty,
            "referencia": f"OC-2026-INIT-{pid:02d}",
            "observacion": "Stock inicial de apertura anual",
        })
        mov_id += 1

    metodos = ["Yape", "Efectivo", "Plin", "Tarjeta"]
    repartidores = ["Luis Paredes (Moto 01)", "Kevin Rios (Moto 02)", "Marco Diaz (A pie - Zona)"]

    ventas = []
    detalle_ventas = []
    comprobantes = []
    despachos = []
    det_id = 1
    bol_seq = 1
    fac_seq = 1
    desp_id = 1
    sale_id = 1

    for month in range(1, 13):
        days = [4, 9, 15, 21, 27] if month < 12 else [2, 5, 7, 9, 11]
        for idx, day in enumerate(days):
            turno = "Manana" if idx % 2 == 0 else "Tarde/Noche"
            hour = random.randint(8, 12) if turno == "Manana" else random.randint(17, 21)
            minute = random.choice([5, 12, 18, 25, 34, 42, 50, 55])
            fecha_dt = datetime(2026, month, day, hour, minute, 0)
            fecha_str = fecha_dt.strftime("%Y-%m-%d %H:%M:%S")
            metodo = metodos[(sale_id + month) % len(metodos)]

            if idx == 4:
                cl = clientes[6 if month % 2 == 0 else 9]
            elif idx in (1, 3):
                cl = clientes[1 + ((sale_id + idx) % 5)]
            else:
                cl = clientes[0]

            ventas.append({
                "id_venta": sale_id,
                "fecha_venta": fecha_str,
                "turno": turno,
                "metodo_pago": metodo,
                "id_cliente": cl[0],
                "observaciones": "Venta registrada en caja POS",
            })

            chosen = random.sample(productos, k=random.randint(2, 4))
            total_venta = 0.0
            sale_lines = []
            for prod in chosen:
                pid, sku, nom, cid, prid, pv, cu, smin, um = prod
                qty = random.randint(1, 6)
                if stock[pid] - qty < 3 and not (month == 12 and pid in (1, 3, 4, 6, 11, 19)):
                    add_q = smin * 2
                    stock[pid] += add_q
                    movimientos.append({
                        "id_movimiento": mov_id,
                        "id_producto": pid,
                        "fecha_movimiento": (fecha_dt - timedelta(hours=3)).strftime("%Y-%m-%d %H:%M:%S"),
                        "tipo_movimiento": "Compra",
                        "cantidad_mov": add_q,
                        "stock_actual": stock[pid],
                        "referencia": f"OC-2026-{month:02d}{pid:02d}",
                        "observacion": "Reposicion programada de almacen",
                    })
                    mov_id += 1
                if stock[pid] < qty:
                    add_q = smin
                    stock[pid] += add_q
                    movimientos.append({
                        "id_movimiento": mov_id,
                        "id_producto": pid,
                        "fecha_movimiento": (fecha_dt - timedelta(hours=2)).strftime("%Y-%m-%d %H:%M:%S"),
                        "tipo_movimiento": "Compra",
                        "cantidad_mov": add_q,
                        "stock_actual": stock[pid],
                        "referencia": f"OC-2026-URG-{mov_id:03d}",
                        "observacion": "Ingreso rapido por stock bajo",
                    })
                    mov_id += 1

                detalle_ventas.append({
                    "id_detalle_venta": det_id,
                    "id_venta": sale_id,
                    "id_producto": pid,
                    "cantidad": qty,
                    "precio_unitario": pv,
                    "costo_unitario": cu,
                })
                det_id += 1
                total_venta = round(total_venta + qty * pv, 2)
                sale_lines.append((pid, qty))

            if cl[1] == "RUC":
                tipo_comp = "FACTURA"
                serie = "F001"
                corr = f"{fac_seq:06d}"
                fac_seq += 1
            else:
                tipo_comp = "BOLETA"
                serie = "B001"
                corr = f"{bol_seq:06d}"
                bol_seq += 1

            subtotal = round(total_venta / 1.18, 2)
            igv = round(total_venta - subtotal, 2)
            num_comp = f"{serie}-{corr}"
            chash = hashlib.sha256(f"{num_comp}|{fecha_str}|{total_venta}".encode()).hexdigest()[:32].upper()

            comprobantes.append({
                "id_comprobante": sale_id,
                "id_venta": sale_id,
                "id_cliente": cl[0],
                "tipo_comprobante": tipo_comp,
                "serie": serie,
                "correlativo": corr,
                "fecha_emision": fecha_str,
                "subtotal": subtotal,
                "igv": igv,
                "total": total_venta,
                "estado": "EMITIDA",
                "codigo_hash": chash,
            })

            for pid, qty in sale_lines:
                stock[pid] -= qty
                movimientos.append({
                    "id_movimiento": mov_id,
                    "id_producto": pid,
                    "fecha_movimiento": fecha_str,
                    "tipo_movimiento": "Venta",
                    "cantidad_mov": -qty,
                    "stock_actual": stock[pid],
                    "referencia": num_comp,
                    "observacion": f"Salida automatica por venta #{sale_id}",
                })
                mov_id += 1

            if idx in (1, 4) or (month == 12 and idx in (2, 3)):
                modalidad = "DELIVERY_LOCAL" if cl[0] != 1 else "RECOJO_TIENDA"
                prog_dt = fecha_dt + timedelta(minutes=45)
                if month < 12:
                    estado_d = "ENTREGADO"
                    dur = random.randint(22, 48)
                    ent_dt = (fecha_dt + timedelta(minutes=dur)).strftime("%Y-%m-%d %H:%M:%S")
                    rep = repartidores[desp_id % len(repartidores)]
                else:
                    dec_states = ["ENTREGADO", "ENTREGADO", "EN_CAMINO", "EN_PREPARACION", "PENDIENTE"]
                    estado_d = dec_states[idx % len(dec_states)]
                    if estado_d == "ENTREGADO":
                        dur = random.randint(20, 40)
                        ent_dt = (fecha_dt + timedelta(minutes=dur)).strftime("%Y-%m-%d %H:%M:%S")
                        rep = repartidores[desp_id % len(repartidores)]
                    elif estado_d == "EN_CAMINO":
                        dur, ent_dt, rep = None, None, repartidores[0]
                    elif estado_d == "EN_PREPARACION":
                        dur, ent_dt, rep = None, None, repartidores[1]
                    else:
                        dur, ent_dt, rep = None, None, None

                despachos.append({
                    "id_despacho": desp_id,
                    "codigo_despacho": f"DSP-2026-{desp_id:04d}",
                    "id_venta": sale_id,
                    "id_comprobante": sale_id,
                    "modalidad": modalidad,
                    "destinatario": cl[3],
                    "telefono_contacto": cl[5] or "987000111",
                    "direccion_entrega": cl[4],
                    "distrito": "Comas",
                    "repartidor": rep,
                    "estado": estado_d,
                    "fecha_creacion": fecha_str,
                    "fecha_programada": prog_dt.strftime("%Y-%m-%d %H:%M:%S"),
                    "fecha_entrega": ent_dt,
                    "tiempo_entrega_min": dur,
                    "observaciones": "Pedido empaquetado con boleta adjunta" if estado_d != "PENDIENTE" else "Pendiente de armado en almacen",
                })
                desp_id += 1

            sale_id += 1

    # Escenarios realistas de stock critico al cierre del 11/12/2026
    critical_targets = [
        (1,  7,  "Ajuste", "Alta rotacion semanal - stock critico"),
        (3,  6,  "Venta",  "Demanda alta por temporada de verano"),
        (4,  8,  "Venta",  "Pedido mayorista en mostrador"),
        (6,  5,  "Merma",  "Bolsas danadas en manipulacion de almacen"),
        (11, 9,  "Venta",  "Alta rotacion fin de semana"),
        (19, 6,  "Merma",  "Retiro de lote proximo a vencer"),
    ]
    for pid, target_stock, tipo, obs in critical_targets:
        diff = target_stock - stock[pid]
        if diff != 0:
            stock[pid] = target_stock
            movimientos.append({
                "id_movimiento": mov_id,
                "id_producto": pid,
                "fecha_movimiento": "2026-12-11 10:30:00",
                "tipo_movimiento": tipo,
                "cantidad_mov": diff,
                "stock_actual": stock[pid],
                "referencia": f"AJU-2026-{pid:02d}",
                "observacion": obs,
            })
            mov_id += 1

    ordenes_reposicion = [
        (1, "OC-2026-0091", 1, 1, 25, 17.20, round(25 * 17.20, 2), "PENDIENTE", "2026-12-11 11:00:00", None, "Reposicion urgente por stock critico de Arroz 5kg"),
        (2, "OC-2026-0092", 3, 2, 30,  3.80, round(30 * 3.80,  2), "APROBADA",  "2026-12-11 11:15:00", None, "Aprobada por gerencia para entrega manana"),
        (3, "OC-2026-0093", 6, 3, 20,  6.90, round(20 * 6.90,  2), "PENDIENTE", "2026-12-11 11:30:00", None, "Reemplazo por merma de detergente"),
        (4, "OC-2026-0088", 5, 1, 30,  3.30, round(30 * 3.30,  2), "RECIBIDA",  "2026-12-04 09:00:00", "2026-12-05 15:20:00", "Ingresado conforme en almacen"),
    ]

    seed_obj = {
        "categorias": [{"id_categoria": c[0], "nombre_categoria": c[1]} for c in categorias],
        "proveedores": [{"id_proveedor": p[0], "razon_social": p[1], "ruc": p[2], "telefono": p[3], "correo": p[4]} for p in proveedores],
        "productos": [{"id_producto": p[0], "sku": p[1], "nombre_producto": p[2], "id_categoria": p[3], "id_proveedor": p[4], "precio_venta": p[5], "costo_unitario": p[6], "stock_minimo": p[7], "unidad_medida": p[8], "activo": 1} for p in productos],
        "clientes": [{"id_cliente": c[0], "tipo_documento": c[1], "numero_documento": c[2], "nombre_razon_social": c[3], "direccion": c[4], "telefono": c[5]} for c in clientes],
        "ventas": ventas,
        "detalle_ventas": detalle_ventas,
        "comprobantes": comprobantes,
        "movimientos_inventario": movimientos,
        "despachos": despachos,
        "ordenes_reposicion": [{"id_orden": o[0], "codigo_orden": o[1], "id_producto": o[2], "id_proveedor": o[3], "cantidad_solicitada": o[4], "costo_unitario_est": o[5], "costo_total_est": o[6], "estado": o[7], "fecha_solicitud": o[8], "fecha_recepcion": o[9], "observacion": o[10]} for o in ordenes_reposicion],
    }
    (repo / "app" / "data" / "seed.json").write_text(json.dumps(seed_obj, indent=2, ensure_ascii=False), encoding="utf-8")

    def q(v):
        if v is None:
            return "NULL"
        if isinstance(v, (int, float)):
            return str(v)
        return "'" + str(v).replace("'", "''") + "'"

    lines = [
        "-- ============================================================================",
        "-- DATOS SEMILLA CONSISTENTES (12 MESES 2026: VENTAS, INVENTARIO, BOLETAS, DESPACHOS)",
        '-- Minimarket "La Esquina del Ahorro S.A.C."',
        "-- ============================================================================",
        "USE bd_minimarket_esquina;",
        "SET FOREIGN_KEY_CHECKS = 0;",
        "TRUNCATE TABLE despachos;",
        "TRUNCATE TABLE ordenes_reposicion;",
        "TRUNCATE TABLE movimientos_inventario;",
        "TRUNCATE TABLE comprobantes;",
        "TRUNCATE TABLE detalle_ventas;",
        "TRUNCATE TABLE ventas;",
        "TRUNCATE TABLE clientes;",
        "TRUNCATE TABLE productos;",
        "TRUNCATE TABLE proveedores;",
        "TRUNCATE TABLE categorias;",
        "SET FOREIGN_KEY_CHECKS = 1;",
        "",
        "-- 1. Categorias",
        "INSERT INTO categorias (id_categoria, nombre_categoria) VALUES",
        ",\n".join(f"({c[0]}, {q(c[1])})" for c in categorias) + ";",
        "",
        "-- 2. Proveedores",
        "INSERT INTO proveedores (id_proveedor, razon_social, ruc, telefono, correo) VALUES",
        ",\n".join(f"({p[0]}, {q(p[1])}, {q(p[2])}, {q(p[3])}, {q(p[4])})" for p in proveedores) + ";",
        "",
        "-- 3. Productos (24 SKUs en 6 categorias)",
        "INSERT INTO productos (id_producto, sku, nombre_producto, id_categoria, id_proveedor, precio_venta, costo_unitario, stock_minimo, unidad_medida) VALUES",
        ",\n".join(f"({p[0]}, {q(p[1])}, {q(p[2])}, {p[3]}, {p[4]}, {p[5]:.2f}, {p[6]:.2f}, {p[7]}, {q(p[8])})" for p in productos) + ";",
        "",
        "-- 4. Clientes",
        "INSERT INTO clientes (id_cliente, tipo_documento, numero_documento, nombre_razon_social, direccion, telefono) VALUES",
        ",\n".join(f"({c[0]}, {q(c[1])}, {q(c[2])}, {q(c[3])}, {q(c[4])}, {q(c[5])})" for c in clientes) + ";",
        "",
        "-- 5. Ventas (Enero a Diciembre 2026)",
        "INSERT INTO ventas (id_venta, fecha_venta, turno, metodo_pago, id_cliente, observaciones) VALUES",
        ",\n".join(f"({v['id_venta']}, {q(v['fecha_venta'])}, {q(v['turno'])}, {q(v['metodo_pago'])}, {v['id_cliente']}, {q(v['observaciones'])})" for v in ventas) + ";",
        "",
        "-- 6. Detalle de ventas",
        "INSERT INTO detalle_ventas (id_detalle_venta, id_venta, id_producto, cantidad, precio_unitario, costo_unitario) VALUES",
        ",\n".join(f"({d['id_detalle_venta']}, {d['id_venta']}, {d['id_producto']}, {d['cantidad']}, {d['precio_unitario']:.2f}, {d['costo_unitario']:.2f})" for d in detalle_ventas) + ";",
        "",
        "-- 7. Comprobantes (Boletas y Facturas con IGV 18%)",
        "INSERT INTO comprobantes (id_comprobante, id_venta, id_cliente, tipo_comprobante, serie, correlativo, fecha_emision, subtotal, igv, total, estado, codigo_hash) VALUES",
        ",\n".join(f"({c['id_comprobante']}, {c['id_venta']}, {c['id_cliente']}, {q(c['tipo_comprobante'])}, {q(c['serie'])}, {q(c['correlativo'])}, {q(c['fecha_emision'])}, {c['subtotal']:.2f}, {c['igv']:.2f}, {c['total']:.2f}, {q(c['estado'])}, {q(c['codigo_hash'])})" for c in comprobantes) + ";",
        "",
        "-- 8. Movimientos de inventario (Kardex completo)",
        "INSERT INTO movimientos_inventario (id_movimiento, id_producto, fecha_movimiento, tipo_movimiento, cantidad_mov, stock_actual, referencia, observacion) VALUES",
        ",\n".join(f"({m['id_movimiento']}, {m['id_producto']}, {q(m['fecha_movimiento'])}, {q(m['tipo_movimiento'])}, {m['cantidad_mov']}, {m['stock_actual']}, {q(m['referencia'])}, {q(m['observacion'])})" for m in movimientos) + ";",
        "",
        "-- 9. Despachos y entregas",
        "INSERT INTO despachos (id_despacho, codigo_despacho, id_venta, id_comprobante, modalidad, destinatario, telefono_contacto, direccion_entrega, distrito, repartidor, estado, fecha_creacion, fecha_programada, fecha_entrega, tiempo_entrega_min, observaciones) VALUES",
        ",\n".join(f"({d['id_despacho']}, {q(d['codigo_despacho'])}, {d['id_venta']}, {d['id_comprobante']}, {q(d['modalidad'])}, {q(d['destinatario'])}, {q(d['telefono_contacto'])}, {q(d['direccion_entrega'])}, {q(d['distrito'])}, {q(d['repartidor'])}, {q(d['estado'])}, {q(d['fecha_creacion'])}, {q(d['fecha_programada'])}, {q(d['fecha_entrega'])}, {q(d['tiempo_entrega_min'])}, {q(d['observaciones'])})" for d in despachos) + ";",
        "",
        "-- 10. Ordenes de reposicion",
        "INSERT INTO ordenes_reposicion (id_orden, codigo_orden, id_producto, id_proveedor, cantidad_solicitada, costo_unitario_est, costo_total_est, estado, fecha_solicitud, fecha_recepcion, observacion) VALUES",
        ",\n".join(f"({o[0]}, {q(o[1])}, {o[2]}, {o[3]}, {o[4]}, {o[5]:.2f}, {o[6]:.2f}, {q(o[7])}, {q(o[8])}, {q(o[9])}, {q(o[10])})" for o in ordenes_reposicion) + ";",
        "",
        "-- Consultas de verificacion",
        "SELECT COUNT(*) AS total_productos FROM productos;",
        "SELECT COUNT(*) AS total_ventas FROM ventas;",
        "SELECT COUNT(*) AS total_comprobantes FROM comprobantes;",
        "SELECT COUNT(*) AS total_despachos FROM despachos;",
        "SELECT ROUND(SUM(cantidad * precio_unitario), 2) AS ventas_totales_soles FROM detalle_ventas;",
    ]

    seed_sql = "\n".join(lines) + "\n"
    (repo / "database" / "02_seed_mysql.sql").write_text(seed_sql, encoding="utf-8")

    schema_sql = (repo / "database" / "01_schema_mysql.sql").read_text(encoding="utf-8")
    views_sql = (repo / "database" / "03_vistas_bi.sql").read_text(encoding="utf-8")
    (repo / "bd_minimarket_esquina.sql").write_text(schema_sql + "\n\n" + seed_sql + "\n\n" + views_sql, encoding="utf-8")

    tot_ventas = round(sum(d["cantidad"] * d["precio_unitario"] for d in detalle_ventas), 2)
    tot_comp = round(sum(c["total"] for c in comprobantes), 2)
    criticos = [p[1] for p in productos if stock[p[0]] <= p[7]]
    print(f"OK! Productos: {len(productos)}, Ventas: {len(ventas)}, Detalles: {len(detalle_ventas)}, Comprobantes: {len(comprobantes)}, Despachos: {len(despachos)}, Movimientos: {len(movimientos)}")
    print(f"Cuadratura exacta: Detalle=S/ {tot_ventas:.2f} vs Comprobantes=S/ {tot_comp:.2f} (Diff=S/ {round(tot_ventas - tot_comp, 2):.2f})")
    print(f"SKUs criticos ({len(criticos)}): {criticos}")


if __name__ == "__main__":
    main()
