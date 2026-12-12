# Sistema Integral BI, Inventario, Boletas y Despacho — Minimarket "La Esquina del Ahorro S.A.C."

Proyecto Final del curso **Sistemas de Información Empresarial** (UTP — 9° ciclo).  
Evoluciona el prototipo inicial de reporte de ventas en Power BI hacia un **Sistema de Información Empresarial Integral** que conecta la operación diaria con la analítica gerencial.

---

## Módulos Implementados

1. **Dashboard BI Gerencial (Web en vivo + Power BI Desktop)**
   - Indicadores de Ventas Totales, Margen Bruto (S/ y %), Ticket Promedio, Alertas de Stock Crítico, IGV Recaudado y Cumplimiento de Despachos (OTIF).
   - Filtros dinámicos por mes, categoría, turno y método de pago.
   - **Seguridad por Rol (RLS — RNF-03):** Los perfiles de *Caja* y *Almacén* no pueden visualizar costos unitarios, márgenes ni valorización de inventario.
   - Exportación en 1 clic a CSV (`ventas`, `inventario`, `comprobantes`, `despachos`) para refrescar `Power BI.pbix`.

2. **Caja POS y Emisión de Comprobantes Electrónicos (Boletas y Facturas)**
   - Carrito de compras con validación de stock en tiempo real.
   - Emisión correlativa de **Boletas (`B001-XXXXXX`)**, **Facturas (`F001-XXXXXX`, requiere RUC)** y **Notas de Venta (`NV01-XXXXXX`)**.
   - Desglose automático de Operación Gravada, **IGV (18%)** e Importe Total, con vista imprimible (formato SUNAT + hash/QR).
   - Anulación controlada de comprobantes con **reingreso automático al Kardex**.

3. **Gestión de Inventario, Kardex y Órdenes de Reposición**
   - Catálogo maestro de **24 SKUs en 6 categorías** con semáforo de stock (`Crítico`, `Alerta`, `Óptimo`).
   - **Kardex automático:** cada venta, compra, ajuste, merma o anulación registra su movimiento y saldo exacto.
   - **Órdenes de Reposición a Proveedores:** generación en 1 clic desde alertas críticas; al marcar como `RECIBIDA`, el stock ingresa automáticamente al almacén.

4. **Control de Despachos y Entregas (Delivery Local / Recojo en Tienda)**
   - Vinculación directa con la venta y la boleta emitida.
   - Tablero Kanban operativo (`Pendiente → En Preparación → En Camino → Entregado`).
   - Asignación de repartidor, registro de tiempo de entrega (min), KPI de cumplimiento OTIF y **Guía de Despacho imprimible**.

---

## Estructura del Repositorio

```text
bi-minimarket-esquina-ahorro/
├── app/                              # Sistema Web Operativo + BI (Node.js 22+, sin dependencias externas)
│   ├── server.js                     # Servidor HTTP + API REST
│   ├── db.js                         # Capa de datos transaccional (SQLite) y reglas de negocio
│   ├── test_smoke.js                 # Suite de pruebas automatizadas E2E (9/9 casos)
│   ├── data/seed.json                # Datos semilla de 12 meses (2026)
│   └── public/                       # Interfaz web (HTML, CSS, JS)
├── database/
│   ├── 01_schema_mysql.sql           # DDL completo MySQL 8.0 (10 tablas + índices)
│   ├── 02_seed_mysql.sql             # Datos semilla consistentes (12 meses 2026)
│   ├── 03_vistas_bi.sql              # 4 vistas SQL optimizadas para Power BI
│   └── generar_datos_semilla.py      # Script reproducible para regenerar SQL y JSON
├── dax/
│   └── medidas_dax_completas.txt     # 24 medidas DAX (Ventas, Inventario, Boletas, Despachos)
├── data_powerbi/                     # Datasets CSV listos para refrescar Power BI sin MySQL
│   ├── esquina_ahorro_ventas.csv
│   ├── esquina_ahorro_inventario.csv
│   ├── esquina_ahorro_comprobantes.csv
│   └── esquina_ahorro_despachos.csv
├── docs/
│   ├── Proyecto_Final_La_Esquina_del_Ahorro_UTP.docx  # Documento oficial UTP (editable)
│   ├── Proyecto_Final_La_Esquina_del_Ahorro_UTP.pdf   # Versión PDF (35 págs., índices actualizados)
│   ├── assets/                       # 5 diagramas técnicos PNG + 5 capturas reales de la app
│   ├── generar_diagramas.py          # Script reproducible de diagramas PNG
│   ├── generar_documento_utp.py      # Script reproducible DOCX + PDF (Word COM)
│   ├── AUDITORIA_ESTRUCTURA_UTP.md   # Revisión completa contra UTP+class.html
│   ├── DIAGRAMAS_SISTEMA.md          # Diagramas Mermaid de respaldo
│   └── ACTUALIZACION_CANVA.md        # Guion diapositiva por diapositiva para Canva (15–20 min)
├── bd_minimarket_esquina.sql         # Script MySQL todo-en-uno (DDL + Seed + Vistas)
├── Power BI.pbix                     # Archivo de Power BI Desktop
├── todo en (detalle_venta) DAX.txt   # Medidas DAX rápidas
└── package.json
```

---

## Ejecución Rápida (Demo Local)

Requiere **Node.js 22+** (no necesita `npm install` ni servidor MySQL externo para la demo local):

```bash
npm start
```

Abrir en el navegador: **http://localhost:3000**

### Ejecutar pruebas automatizadas (E2E)
```bash
npm test
```

### Despliegue en MySQL Workbench (para Power BI Desktop)
1. Abrir `bd_minimarket_esquina.sql` en MySQL Workbench y ejecutar todo el script.
2. Conectar Power BI Desktop al esquema `bd_minimarket_esquina` (tablas base o vistas `vw_fact_ventas`, `vw_estado_inventario`, `vw_kpis_comprobantes`, `vw_kpis_despachos`).
3. Copiar las medidas de `dax/medidas_dax_completas.txt`.
