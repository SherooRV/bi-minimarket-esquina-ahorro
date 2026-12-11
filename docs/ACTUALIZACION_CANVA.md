# Guion de Actualización para Presentación Canva (`https://canva.link/5hfun55inp9xah6`)

Alineado 100% con la **Estructura Sugerida de Presentación Final de UTP (15–20 minutos)**:
1. Problema identificado
2. Objetivos
3. Solución propuesta (ahora integral: BI + Inventario/Kardex + Boletas/Facturas + Despachos)
4. Arquitectura del sistema
5. Demostración en vivo
6. Resultados
7. Conclusiones

---

## Diapositiva 1 — Portada
- **Título:** Sistema Integral de Inteligencia de Negocios, Inventario, Facturación y Despacho
- **Subtítulo:** Caso de Estudio: Minimarket *"La Esquina del Ahorro S.A.C."* (Comas, Lima)
- **Curso:** Sistemas de Información Empresarial — UTP (9° ciclo)
- **Docente:** Mg. Pedro Jesús Alberto Gómez Lozano
- **Integrantes:** *(Completar nombres y apellidos de los 5 integrantes)*

## Diapositiva 2 — Realidad Problemática (2 min)
- **Antes:**
  - Registro de ventas en hojas de cálculo separadas por turno, sin catálogo SKU único.
  - Almacén desconectado de caja → quiebres de stock en productos de alta rotación y mermas sin trazabilidad.
  - Emisión de comprobantes y entrega de pedidos (delivery/recojo) sin seguimiento formal ni indicadores.
  - Cierre gerencial manual de **90 a 120 minutos diarios**.

## Diapositiva 3 — Objetivos del Proyecto (1.5 min)
- **Objetivo General:** Implementar un Sistema de Información Empresarial que integre la operación diaria (ventas con boletas, inventario/Kardex y despachos) con Inteligencia de Negocios en Power BI para la toma de decisiones gerenciales.
- **Objetivos Específicos:**
  1. Estandarizar el catálogo maestro, ventas, comprobantes, inventario y despachos en una base de datos relacional (10 tablas).
  2. Automatizar la emisión de boletas/facturas (IGV 18%), el descuento en Kardex y el seguimiento de despachos.
  3. Desplegar tableros gerenciales en vivo y en Power BI Desktop con medidas DAX y seguridad por rol (RLS).
  4. Validar el impacto operativo y técnico mediante pruebas funcionales y comparación antes/después.

## Diapositiva 4 — Solución Propuesta (Evolución Integral) (2.5 min)
- **4 Módulos Conectados en Tiempo Real:**
  1. **Caja POS y Boletas/Facturas Electrónicas:** Series `B001`/`F001`, desglose automático de Op. Gravada + IGV 18%, comprobante imprimible con hash/QR y anulación segura.
  2. **Gestión de Inventario y Kardex:** Descuento automático por venta, registro de compras/mermas, alertas de stock crítico y **Órdenes de Reposición** a proveedores con recepción en 1 clic.
  3. **Módulo de Despachos y Entregas:** Tablero Kanban (`Pendiente → En Preparación → En Camino → Entregado`), modalidad Delivery Local / Recojo en Tienda, asignación de repartidor y Guía de Despacho imprimible.
  4. **Dashboard BI y Power BI Desktop:** Ventas, margen bruto (S/ y %), rotación, IGV recaudado, cumplimiento OTIF y **control de acceso por rol (RLS)** que oculta costos a Caja y Almacén.

## Diapositiva 5 — Arquitectura y Modelo de Datos (2 min)
- **Insertar:** Diagrama de Arquitectura (3 capas) + Modelo ER de 10 tablas (`docs/DIAGRAMAS_SISTEMA.md`).
- **Stack Tecnológico:**
  - Base de datos: **MySQL 8.0** (y SQLite local para demo portátil) + 4 Vistas BI.
  - Capa operativa: **Web App Node.js + API REST** (sin dependencias externas, exportación CSV a Power BI).
  - Analítica: **Microsoft Power BI Desktop**, Power Query (M) y **24 medidas DAX**.

## Diapositiva 6 — Demostración en Vivo (5–6 min)
Guion paso a paso durante la sustentación (`npm start` → `http://localhost:3000`):
1. **Dashboard BI:** Mostrar KPIs de 12 meses, filtrar por categoría/turno y cambiar el selector de **Perfil RLS** de *Gerencia* a *Almacén* para evidenciar el ocultamiento de costos y márgenes.
2. **Caja POS + Boleta + Despacho:** Agregar 2 productos, emitir Boleta `B001`, marcar **"Enviar a Despacho (Delivery)"** y mostrar el comprobante imprimible con IGV 18%.
3. **Inventario y Kardex:** Mostrar el descuento inmediato en el Kardex con la referencia de la boleta, y recibir una **Orden de Reposición** para sacar un producto de estado crítico.
4. **Tablero de Despachos:** Avanzar el pedido recién creado por el Kanban hasta `ENTREGADO` y abrir la **Guía de Despacho**.
5. **Power BI Desktop:** Mostrar el archivo `Power BI.pbix` y los botones de exportación CSV / vistas SQL.

## Diapositiva 7 — Resultados e Indicadores de Mejora (2 min)
- **Tiempo de consolidación diaria:** De 90–120 min → **< 5 min** (**-95%**).
- **Exactitud contable y tributaria:** **100%** (diferencia S/ 0.00 entre ventas, boletas con IGV y Kardex).
- **Control preventivo de quiebres:** Semáforo automático sobre 24 SKUs en 6 categorías + órdenes de reposición.
- **Trazabilidad logística:** Control completo de despachos con métricas de **Cumplimiento OTIF** y **tiempo promedio de entrega (min)**.
- **Validación técnica:** 9/9 pruebas automatizadas aprobadas (`npm test`).

## Diapositiva 8 — Conclusiones y Recomendaciones (2 min)
- **Conclusiones:**
  - Se evolucionó de un reporte aislado de ventas a un **sistema empresarial integral** (Operación + BI).
  - La integración transaccional elimina errores manuales entre caja, almacén, facturación y despacho.
  - El control de acceso por rol (RLS) protege información financiera sensible.
- **Siguientes pasos:** Conexión con OSE/SUNAT en producción, publicación en Power BI Service y lector de código de barras en caja.
