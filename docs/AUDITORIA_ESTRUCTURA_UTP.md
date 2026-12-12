# Auditoría del Documento Actual vs. Estructura Oficial UTP (`UTP+class.html`)

**Curso:** Sistemas de Información Empresarial — Sección 35160  
**Fecha límite oficial:** Viernes, 11 de diciembre de 2026 a las 23:59 p.m.  
**Entregable:** Word convertido a PDF + Exposición en PPT o Canva (15–20 min).

---

## 1. Confirmación de Estructura (Checklist UTP)

| Sección requerida en `UTP+class.html` | ¿Presente en el PDF actual? | Estado y observaciones |
|---|---|---|
| **PORTADA** (Universidad, Facultad, Curso, Título, Integrantes, Docente, Ciclo, Fecha) | ✅ Sí (Pág. 1) | ⚠️ **Corregir:** Solo *Raymundo Vallejos, Sheroo Jesus* tiene apellidos; *Junior, Leonardo, Bruno y Sebastian* solo tienen primer nombre. |
| **ÍNDICE** (Capítulos, secciones y numeración de páginas) | ⚠️ Parcial (Págs. 2–5) | ⚠️ **Corregir:** Al índice de contenido le faltan los números de página a la derecha; el índice de tablas (Pág. 5) muestra **todas las tablas en página `1`**. Actualizar tabla automática en Word (`Clic derecho → Actualizar campos`). |
| **RESUMEN EJECUTIVO** (Problema, objetivo, solución, tecnologías, beneficios; ~1 pág.) | ✅ Sí (Pág. 7) | ✅ Cumple extensión y contenido. Actualizar para mencionar los nuevos módulos de **Inventario/Kardex, Boletas/Facturas y Despacho**. |
| **CAPÍTULO I: INTRODUCCIÓN** (1.1 a 1.5) | ✅ Sí (Págs. 7–11) | ✅ Cumple todos los subpuntos. En **1.5.1 Alcances** y **1.5.2 Limitaciones**, actualizar para incluir la emisión simulada de boletas/facturas electrónicas y el módulo de despachos. |
| **CAPÍTULO II: MARCO TEÓRICO** (2.1 a 2.7) | ✅ Sí (Págs. 12–16) | ✅ Cumple todos los subpuntos (SIE, Transformación Digital, Relacional/NoSQL, BI, Cloud, Seguridad, Tecnologías). Agregar breve mención a **Node.js / API REST** en 2.7 si presentan el sistema web operativo. |
| **CAPÍTULO III: ANÁLISIS DE LA EMPRESA** (3.1 a 3.4) | ⚠️ Incompleto (Págs. 17–22) | ❌ **Faltan los 3 diagramas obligatorios** de la sección 3.4: **3.4.1 Mapa de macroprocesos**, **3.4.2 BPMN (TO-BE)** y **3.4.3 Diagrama de casos de uso** (actualmente solo hay texto). Ver `docs/DIAGRAMAS_SISTEMA.md`. |
| **CAPÍTULO IV: DISEÑO DE LA SOLUCIÓN** (4.1 a 4.5) | ⚠️ Incompleto (Págs. 23–27) | ❌ **Faltan imágenes/diagramas** en **4.1 Arquitectura**, **4.2.1 Modelo ER y Estrella** y **4.3 Diseño de interfaces (mockups/prototipos)**. Actualizar **4.2.2 Diccionario de datos** con las tablas `clientes`, `comprobantes`, `despachos` y `ordenes_reposicion`. |
| **CAPÍTULO V: IMPLEMENTACIÓN Y DESARROLLO** (5.1 a 5.4) | ❌ Con errores críticos (Págs. 28–33) | ❌ Ver lista de correcciones urgentes abajo (nota amarilla sin borrar, imagen duplicada, numeración 5.3.x repetida bajo 5.4). |
| **CAPÍTULO VI: ANÁLISIS DE RESULTADOS** (6.1 a 6.3) | ✅ Sí (Págs. 34–36) | ✅ Buena estructura y tabla comparativa antes/después. Agregar métricas de despacho (cumplimiento OTIF y tiempo promedio de entrega) y facturación. |
| **CONCLUSIONES** (3 a 5 conclusiones) | ✅ Sí (Pág. 37) | ✅ Tiene 4 conclusiones sólidas. |
| **RECOMENDACIONES** | ✅ Sí (Pág. 38) | ✅ Cumple (3 recomendaciones). |
| **REFERENCIAS BIBLIOGRÁFICAS** (APA 7ma ed.) | ✅ Sí (Págs. 39–41) | ✅ Formato APA 7ma edición correcto y ordenado alfabéticamente. |
| **ANEXOS** (Diagramas, código fuente, manual, etc.) | ❌ Con errores críticos (Págs. 42–44) | ❌ **Borrar urgentemente** los textos resaltados en amarillo y los comentarios de chat de IA dejados en las páginas 42, 43 y 44. |

---

## 2. Correcciones Urgentes ANTES de Convertir a PDF

1. **Página 1 (Portada):** Completar nombres y apellidos de los 5 integrantes (Bruno, Junior, Leonardo, Sebastian + Sheroo).
2. **Páginas 2–5 (Índices):** Actualizar el índice general (que muestre número de página) y el índice de tablas (que deje de mostrar `1` en todas).
3. **Página 30 (Sección 5.2.2):** Hay **dos capturas idénticas** de Power Query pegadas una debajo de la otra. Reemplazar la segunda por la vista de modelo estrella o por una captura del nuevo módulo de Inventario/Kardex.
4. **Página 31 (Sección 5.2.3):** Eliminar el texto resaltado en amarillo:
   > *(Nota para tu documento Word: Aquí pegas las tres capturas de las vistas de tu tablero en Power BI Desktop...)*
   
   Y pegar ahí las capturas reales del Dashboard BI + POS/Boletas + Inventario + Tablero Kanban de Despachos.
5. **Páginas 31–32 (Sección 5.4):** Corregir la numeración de subsecciones: dice `5.3.1`, `5.3.2`, `5.3.3`, `5.3.4` debajo de `5.4 Pruebas del sistema` (deben ser `5.4.1`, `5.4.2`, `5.4.3`). Además, `5.3.1` y `5.3.2` repiten casi exactamente el mismo texto; fusionarlas en una sola `5.4.1 Pruebas funcionales y de integridad de datos`.
6. **Páginas 42–44 (Anexos):** Eliminar los textos borrador/IA:
   - Pág. 42: Eliminar la lista amarilla *"Puede incluir: Diagramas, Código fuente..."* y el texto *"¡Genial! Ya tienes la base en MySQL cargada y funcionando (toma ahí tu captura...)"*.
   - Pág. 43: Eliminar *"No hagas clic en Cargar todavía: haz clic en Transformar datos..."*.
   - Pág. 44: Eliminar *"(Tip: Toma aquí tu captura de la vista Modelo...)"*.
7. **Coherencia cuantitativa:** Alinear la descripción del dataset con la nueva base ampliada (`bd_minimarket_esquina.sql`): **6 categorías, 6 proveedores, 24 SKUs representativos del catálogo activo de 180 productos y 12 meses de operaciones (enero–diciembre 2026)** con 60 comprobantes y 26 despachos trazables.

---

## 3. Nuevos Requerimientos y Casos de Prueba (Listos para Pegar en el Word)

### Requerimientos Funcionales Adicionales (Tabla 1 — Sección 3.3.1)

| Código | Nombre del requerimiento | Descripción funcional | Prioridad |
|---|---|---|---|
| **RF-07** | Gestión operativa de inventario, Kardex y reposición | Registrar entradas por compra, salidas por venta, ajustes y mermas en Kardex con saldo en tiempo real, y generar/recibir órdenes de reposición a proveedores desde alertas de stock crítico. | Alta |
| **RF-08** | Emisión de comprobantes electrónicos (Boletas y Facturas) | Emitir boletas (`B001`) y facturas (`F001`) con cálculo automático de operación gravada e IGV (18%), vista imprimible con hash/QR y anulación con reingreso automático de stock. | Alta |
| **RF-09** | Control de despachos y entregas (Delivery / Recojo) | Vincular ventas y comprobantes a órdenes de despacho (`DSP-2026-XXXX`), asignar repartidor, gestionar estados (`Pendiente → En Preparación → En Camino → Entregado`), emitir guía de despacho y medir cumplimiento OTIF y tiempo promedio de entrega. | Alta |

### Nuevos Casos de Prueba (Tabla 4 — Sección 5.4)

| Código | Caso de prueba | Escenario evaluado | Resultado esperado | Resultado obtenido | Estado |
|---|---|---|---|---|---|
| **CP-06** | Emisión de boleta y descuento automático de stock | Registro de venta en POS con 2 ítems y emisión de boleta `B001`. | Desglose exacto `Subtotal + IGV (18%) = Total` y descuento automático en `movimientos_inventario`. | Cuadratura S/ 0.00 y saldo de Kardex actualizado al instante. | Aprobado |
| **CP-07** | Flujo completo de despacho vinculado a comprobante | Creación de orden de despacho desde POS y avance por estados hasta `ENTREGADO`. | Trazabilidad por código `DSP-2026`, guía imprimible y cálculo automático de tiempo de entrega. | Estados actualizados y KPI OTIF reflejado en tiempo real. | Aprobado |
| **CP-08** | Orden de reposición y anulación de comprobante | Recepción de orden de compra (`RECIBIDA`) y anulación de una boleta emitida. | Incremento automático de stock en recepción y devolución automática al Kardex al anular. | Verificado mediante pruebas automatizadas (`npm test`, 9/9 aprobadas). | Aprobado |

---

## 4. Criterios de Evaluación UTP (Para Maximizar Nota)

| Criterio | Peso | Cómo ganan el puntaje máximo con esta mejora |
|---|---|---|
| Análisis del problema | 20% | Problema claro + flujo integral caja–almacén–despacho documentado. |
| Diseño de la solución | 20% | Pegar los diagramas de `docs/DIAGRAMAS_SISTEMA.md` (Arquitectura, BPMN, ER 10 tablas, Casos de Uso). |
| Implementación técnica | 25% | Demostrar en vivo el sistema web (`npm start`) + MySQL + Power BI (`Power BI.pbix`) + pruebas `npm test`. |
| Innovación | 10% | Integración en tiempo real POS → Boleta electrónica IGV 18% → Kardex automático → Kanban de Despachos → BI con RLS por rol. |
| Presentación y sustentación | 15% | Usar el guion de 15–20 min en `docs/ACTUALIZACION_CANVA.md` con demo en vivo de 4 minutos. |
| Documentación | 10% | Corregir las 6 observaciones urgentes de la sección 2 antes de exportar a PDF. |
