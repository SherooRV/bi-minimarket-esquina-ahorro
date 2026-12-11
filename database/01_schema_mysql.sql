-- ============================================================================
-- SISTEMA INTEGRAL DE GESTIÓN COMERCIAL, INVENTARIO, BOLETAS, DESPACHO Y BI
-- Empresa: Minimarket "La Esquina del Ahorro S.A.C." (Comas, Lima)
-- Motor: MySQL 8.0+
-- ============================================================================

CREATE DATABASE IF NOT EXISTS bd_minimarket_esquina
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE bd_minimarket_esquina;

-- ----------------------------------------------------------------------------
-- 1. TABLAS MAESTRAS (Compatibles 100% con el modelo Power BI existente)
-- ----------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS categorias (
  id_categoria INT AUTO_INCREMENT PRIMARY KEY,
  nombre_categoria VARCHAR(80) NOT NULL UNIQUE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS proveedores (
  id_proveedor INT AUTO_INCREMENT PRIMARY KEY,
  razon_social VARCHAR(120) NOT NULL,
  ruc CHAR(11) NOT NULL UNIQUE,
  telefono VARCHAR(20),
  correo VARCHAR(100) NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS productos (
  id_producto INT AUTO_INCREMENT PRIMARY KEY,
  sku VARCHAR(20) NOT NULL UNIQUE,
  nombre_producto VARCHAR(120) NOT NULL,
  id_categoria INT NOT NULL,
  id_proveedor INT NOT NULL,
  precio_venta DECIMAL(10,2) NOT NULL,
  costo_unitario DECIMAL(10,2) NOT NULL,
  stock_minimo INT NOT NULL DEFAULT 10,
  unidad_medida VARCHAR(20) NOT NULL DEFAULT 'UND',
  activo TINYINT(1) NOT NULL DEFAULT 1,
  CONSTRAINT fk_prod_categoria FOREIGN KEY (id_categoria) REFERENCES categorias(id_categoria),
  CONSTRAINT fk_prod_proveedor FOREIGN KEY (id_proveedor) REFERENCES proveedores(id_proveedor),
  CONSTRAINT chk_precio_positivo CHECK (precio_venta > 0 AND costo_unitario >= 0),
  CONSTRAINT chk_stock_min CHECK (stock_minimo >= 0)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS clientes (
  id_cliente INT AUTO_INCREMENT PRIMARY KEY,
  tipo_documento ENUM('DNI','RUC','CE','SIN_DOC') NOT NULL DEFAULT 'DNI',
  numero_documento VARCHAR(15) NOT NULL UNIQUE,
  nombre_razon_social VARCHAR(140) NOT NULL,
  direccion VARCHAR(200) NULL,
  telefono VARCHAR(20) NULL,
  fecha_registro DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 2. TABLAS TRANSACCIONALES DE VENTAS Y COMPROBANTES (BOLETAS / FACTURAS)
-- ----------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS ventas (
  id_venta INT AUTO_INCREMENT PRIMARY KEY,
  fecha_venta DATETIME NOT NULL,
  turno VARCHAR(20) NOT NULL,
  metodo_pago VARCHAR(25) NOT NULL,
  id_cliente INT NULL,
  observaciones VARCHAR(255) NULL,
  CONSTRAINT fk_venta_cliente FOREIGN KEY (id_cliente) REFERENCES clientes(id_cliente)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS detalle_ventas (
  id_detalle_venta INT AUTO_INCREMENT PRIMARY KEY,
  id_venta INT NOT NULL,
  id_producto INT NOT NULL,
  cantidad INT NOT NULL,
  precio_unitario DECIMAL(10,2) NOT NULL,
  costo_unitario DECIMAL(10,2) NOT NULL,
  CONSTRAINT fk_det_venta FOREIGN KEY (id_venta) REFERENCES ventas(id_venta) ON DELETE CASCADE,
  CONSTRAINT fk_det_producto FOREIGN KEY (id_producto) REFERENCES productos(id_producto),
  CONSTRAINT chk_det_cantidad CHECK (cantidad > 0)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS comprobantes (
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
  CONSTRAINT fk_comp_venta FOREIGN KEY (id_venta) REFERENCES ventas(id_venta) ON DELETE CASCADE,
  CONSTRAINT fk_comp_cliente FOREIGN KEY (id_cliente) REFERENCES clientes(id_cliente)
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 3. GESTIÓN DE INVENTARIO (KARDEX) Y ÓRDENES DE REPOSICIÓN
-- ----------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS movimientos_inventario (
  id_movimiento INT AUTO_INCREMENT PRIMARY KEY,
  id_producto INT NOT NULL,
  fecha_movimiento DATETIME NOT NULL,
  tipo_movimiento VARCHAR(25) NOT NULL, -- Compra, Venta, Ajuste, Merma, Devolucion
  cantidad_mov INT NOT NULL,
  stock_actual INT NOT NULL,
  referencia VARCHAR(60) NULL,          -- Ej: B001-000012 o OC-2026-004
  observacion VARCHAR(200) NULL,
  CONSTRAINT fk_mov_producto FOREIGN KEY (id_producto) REFERENCES productos(id_producto)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS ordenes_reposicion (
  id_orden INT AUTO_INCREMENT PRIMARY KEY,
  codigo_orden VARCHAR(20) NOT NULL UNIQUE,
  id_producto INT NOT NULL,
  id_proveedor INT NOT NULL,
  cantidad_solicitada INT NOT NULL,
  costo_unitario_est DECIMAL(10,2) NOT NULL,
  costo_total_est DECIMAL(10,2) NOT NULL,
  estado ENUM('PENDIENTE','APROBADA','RECIBIDA','CANCELADA') NOT NULL DEFAULT 'PENDIENTE',
  fecha_solicitud DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  fecha_recepcion DATETIME NULL,
  observacion VARCHAR(200) NULL,
  CONSTRAINT fk_ord_prod FOREIGN KEY (id_producto) REFERENCES productos(id_producto),
  CONSTRAINT fk_ord_prov FOREIGN KEY (id_proveedor) REFERENCES proveedores(id_proveedor)
) ENGINE=InnoDB;

-- ----------------------------------------------------------------------------
-- 4. MÓDULO DE DESPACHO Y ENTREGAS (RECOJO EN TIENDA / DELIVERY LOCAL)
-- ----------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS despachos (
  id_despacho INT AUTO_INCREMENT PRIMARY KEY,
  codigo_despacho VARCHAR(20) NOT NULL UNIQUE,
  id_venta INT NOT NULL,
  id_comprobante INT NULL,
  modalidad ENUM('RECOJO_TIENDA','DELIVERY_LOCAL') NOT NULL DEFAULT 'DELIVERY_LOCAL',
  destinatario VARCHAR(140) NOT NULL,
  telefono_contacto VARCHAR(20) NULL,
  direccion_entrega VARCHAR(220) NOT NULL,
  distrito VARCHAR(60) NOT NULL DEFAULT 'Comas',
  repartidor VARCHAR(80) NULL,
  estado ENUM('PENDIENTE','EN_PREPARACION','EN_CAMINO','ENTREGADO','CANCELADO') NOT NULL DEFAULT 'PENDIENTE',
  fecha_creacion DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  fecha_programada DATETIME NULL,
  fecha_entrega DATETIME NULL,
  tiempo_entrega_min INT NULL,
  observaciones VARCHAR(255) NULL,
  CONSTRAINT fk_desp_venta FOREIGN KEY (id_venta) REFERENCES ventas(id_venta) ON DELETE CASCADE,
  CONSTRAINT fk_desp_comp FOREIGN KEY (id_comprobante) REFERENCES comprobantes(id_comprobante)
) ENGINE=InnoDB;

-- Índices para rendimiento analítico (RNF-01 < 3 segundos en Power BI)
CREATE INDEX idx_ventas_fecha ON ventas(fecha_venta);
CREATE INDEX idx_mov_prod_fecha ON movimientos_inventario(id_producto, fecha_movimiento);
CREATE INDEX idx_despachos_estado ON despachos(estado, fecha_creacion);
CREATE INDEX idx_comprobantes_fecha ON comprobantes(fecha_emision, tipo_comprobante);
