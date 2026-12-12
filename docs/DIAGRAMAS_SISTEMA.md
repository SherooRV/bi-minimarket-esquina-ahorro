# Diagramas del Sistema (Listos para Capítulos III y IV)

Puedes copiar cualquiera de estos diagramas en [mermaid.live](https://mermaid.live) o Draw.io para exportarlos en PNG/SVG de alta resolución e insertarlos directamente en el documento Word (secciones **3.4.1, 3.4.2, 3.4.3, 4.1 y 4.2.1**).

---

## 1. Mapa de Macroprocesos (Sección 3.4.1)

```mermaid
flowchart TB
    subgraph EST["NIVEL ESTRATÉGICO"]
        E1["Dirección General y Planificación Comercial"]
        E2["Inteligencia de Negocios (BI) y Rentabilidad"]
        E3["Política de Precios, Compras y Nivel de Servicio"]
    end

    subgraph MIS["NIVEL MISIONAL (CADENA DE VALOR)"]
        direction LR
        M1["Abastecimiento y Órdenes de Reposición"] --> M2["Gestión de Inventario y Kardex"]
        M2 --> M3["Venta en Caja POS y Emisión de Boletas/Facturas"]
        M3 --> M4["Preparación y Despacho (Delivery / Recojo)"]
    end

    subgraph SOP["NIVEL DE SOPORTE"]
        S1["Administración Financiera y Control Tributario (IGV)"]
        S2["Infraestructura TI, BD Relacional y Seguridad (RLS)"]
        S3["Control de Calidad de Datos (ETL / Power Query)"]
    end

    EST --> MIS
    SOP --> MIS
```

---

## 2. Modelado BPMN del Proceso Propuesto TO-BE (Sección 3.4.2)

```mermaid
flowchart LR
    subgraph CAJA["Cajero (POS)"]
        C1(["Inicio: Cliente solicita productos"]) --> C2["Registrar ítems en Caja POS"]
        C2 --> C3["Seleccionar cliente y tipo de comprobante (Boleta/Factura)"]
        C3 --> C4["Emitir comprobante con IGV 18%"]
    end

    subgraph SIS["Sistema Integral + BD (MySQL / SQLite)"]
        S1["Validar stock disponible"] --> S2["Descontar stock automáticamente en Kardex"]
        S2 --> S3{"¿Stock <= Mínimo?"}
        S3 -- Sí --> S4["Disparar alerta crítica y sugerir Orden de Reposición"]
        S3 -- No --> S5["Actualizar vistas analíticas"]
    end

    subgraph DESP["Almacén y Despacho"]
        D1{"¿Requiere despacho?"} -- Sí --> D2["Crear orden DSP (Pendiente → Preparación → En Camino)"]
        D2 --> D3["Emitir Guía de Despacho y entregar al cliente"]
        D3 --> D4["Registrar estado ENTREGADO y tiempo real"]
        D1 -- No --> D5(["Entrega inmediata en mostrador"])
    end

    subgraph GER["Administrador General (BI)"]
        G1["Consultar Dashboard BI y Power BI Desktop"] --> G2["Evaluar márgenes, alertas críticas y cumplimiento OTIF"]
        G2 --> G3["Aprobar órdenes de reposición a proveedores"]
    end

    C2 --> S1
    C4 --> S2
    C4 --> D1
    S4 --> G3
    S5 --> G1
    D4 --> G1
```

---

## 3. Diagrama de Casos de Uso (Sección 3.4.3)

```mermaid
flowchart LR
    ADM(["Administrador General"])
    CAJ(["Cajero POS"])
    ALM(["Auxiliar de Almacén y Despacho"])
    ETL(["Proceso ETL / Power BI"])

    subgraph SYS["Sistema Integral BI & Operaciones - La Esquina del Ahorro S.A.C."]
        UC1("Consultar Dashboard BI y Rentabilidad")
        UC2("Aprobar Órdenes de Reposición")
        UC3("Registrar Venta y Emitir Boleta/Factura")
        UC4("Anular Comprobante con Reingreso de Stock")
        UC5("Gestionar Inventario, Mermas y Kardex")
        UC6("Recibir Mercadería de Proveedores")
        UC7("Gestionar Despachos y Emitir Guías")
        UC8("Exportar / Extraer Datos ETL a Power BI")
    end

    ADM --> UC1
    ADM --> UC2
    ADM --> UC4
    CAJ --> UC3
    CAJ --> UC4
    ALM --> UC5
    ALM --> UC6
    ALM --> UC7
    ETL --> UC8
```

---

## 4. Arquitectura del Sistema (Sección 4.1)

```mermaid
flowchart TB
    subgraph CAPA1["CAPA DE PRESENTACIÓN (Web Operativa + BI)"]
        UI1["Módulo Caja POS y Boletas"]
        UI2["Módulo Inventario, Kardex y Reposición"]
        UI3["Módulo Despachos (Kanban + Guías)"]
        UI4["Dashboard BI Web + Power BI Desktop (.pbix)"]
    end

    subgraph CAPA2["CAPA DE APLICACIÓN Y SERVICIOS"]
        API["API REST Node.js (Control Transaccional + RLS por Rol)"]
        ETL["ETL Power Query (Lenguaje M) + Exportador CSV"]
    end

    subgraph CAPA3["CAPA DE DATOS (Persistencia Relacional)"]
        DB[("Base de Datos Relacional\nMySQL 8.0 / SQLite Local\n(10 Tablas + 4 Vistas BI)")]
    end

    UI1 & UI2 & UI3 --> API
    UI4 --> API
    UI4 --> ETL
    API --> DB
    ETL --> DB
```

---

## 5. Modelo Entidad-Relación Ampliado — 10 Tablas (Sección 4.2.1)

```mermaid
erDiagram
    CATEGORIAS ||--o{ PRODUCTOS : clasifica
    PROVEEDORES ||--o{ PRODUCTOS : abastece
    PROVEEDORES ||--o{ ORDENES_REPOSICION : atiende
    PRODUCTOS ||--o{ DETALLE_VENTAS : incluido_en
    PRODUCTOS ||--o{ MOVIMIENTOS_INVENTARIO : registra_kardex
    PRODUCTOS ||--o{ ORDENES_REPOSICION : requiere
    CLIENTES ||--o{ VENTAS : realiza
    CLIENTES ||--o{ COMPROBANTES : titular_de
    VENTAS ||--|{ DETALLE_VENTAS : contiene
    VENTAS ||--|| COMPROBANTES : genera
    VENTAS ||--o| DESPACHOS : origina
    COMPROBANTES ||--o| DESPACHOS : respalda

    CATEGORIAS {
        int id_categoria PK
        varchar nombre_categoria
    }
    PROVEEDORES {
        int id_proveedor PK
        varchar razon_social
        char ruc
        varchar telefono
    }
    PRODUCTOS {
        int id_producto PK
        varchar sku UK
        varchar nombre_producto
        decimal precio_venta
        decimal costo_unitario
        int stock_minimo
    }
    CLIENTES {
        int id_cliente PK
        enum tipo_documento
        varchar numero_documento UK
        varchar nombre_razon_social
        varchar direccion
    }
    VENTAS {
        int id_venta PK
        datetime fecha_venta
        varchar turno
        varchar metodo_pago
        int id_cliente FK
    }
    DETALLE_VENTAS {
        int id_detalle_venta PK
        int id_venta FK
        int id_producto FK
        int cantidad
        decimal precio_unitario
        decimal costo_unitario
    }
    COMPROBANTES {
        int id_comprobante PK
        int id_venta FK
        enum tipo_comprobante
        varchar serie
        varchar correlativo
        decimal subtotal
        decimal igv
        decimal total
        enum estado
    }
    MOVIMIENTOS_INVENTARIO {
        int id_movimiento PK
        int id_producto FK
        datetime fecha_movimiento
        varchar tipo_movimiento
        int cantidad_mov
        int stock_actual
        varchar referencia
    }
    ORDENES_REPOSICION {
        int id_orden PK
        varchar codigo_orden UK
        int id_producto FK
        int id_proveedor FK
        int cantidad_solicitada
        enum estado
    }
    DESPACHOS {
        int id_despacho PK
        varchar codigo_despacho UK
        int id_venta FK
        int id_comprobante FK
        enum modalidad
        varchar direccion_entrega
        varchar repartidor
        enum estado
        int tiempo_entrega_min
    }
```
