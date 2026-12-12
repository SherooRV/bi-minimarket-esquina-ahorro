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


-- ============================================================================
-- DATOS SEMILLA CONSISTENTES (12 MESES 2026: VENTAS, INVENTARIO, BOLETAS, DESPACHOS)
-- Minimarket "La Esquina del Ahorro S.A.C."
-- ============================================================================
USE bd_minimarket_esquina;
SET FOREIGN_KEY_CHECKS = 0;
TRUNCATE TABLE despachos;
TRUNCATE TABLE ordenes_reposicion;
TRUNCATE TABLE movimientos_inventario;
TRUNCATE TABLE comprobantes;
TRUNCATE TABLE detalle_ventas;
TRUNCATE TABLE ventas;
TRUNCATE TABLE clientes;
TRUNCATE TABLE productos;
TRUNCATE TABLE proveedores;
TRUNCATE TABLE categorias;
SET FOREIGN_KEY_CHECKS = 1;

-- 1. Categorias
INSERT INTO categorias (id_categoria, nombre_categoria) VALUES
(1, 'Abarrotes'),
(2, 'Bebidas'),
(3, 'Lacteos'),
(4, 'Limpieza'),
(5, 'Panaderia y Snacks'),
(6, 'Cuidado Personal');

-- 2. Proveedores
INSERT INTO proveedores (id_proveedor, razon_social, ruc, telefono, correo) VALUES
(1, 'Distribuidora Lima Norte S.A.C.', '20512345678', '987654321', 'ventas@limanorte.pe'),
(2, 'Comercializadora Andina E.I.R.L.', '20601122334', '945112233', 'pedidos@andina.pe'),
(3, 'Insumos del Hogar S.A.', '20498877665', '991223344', 'contacto@insumoshogar.pe'),
(4, 'Alicorp Distribucion Comas S.A.C.', '20554433221', '984556677', 'comas@alicorpdist.pe'),
(5, 'Panificadora y Snacks del Norte S.R.L.', '20608899112', '977334455', 'despachos@pannorte.pe'),
(6, 'Higiene & Bienestar Peru S.A.C.', '20537788990', '966221100', 'comercial@higienebienestar.pe');

-- 3. Productos (24 SKUs en 6 categorias)
INSERT INTO productos (id_producto, sku, nombre_producto, id_categoria, id_proveedor, precio_venta, costo_unitario, stock_minimo, unidad_medida) VALUES
(1, 'SKU-001', 'Arroz Superior Bolsa 5 kg', 1, 1, 21.50, 17.20, 12, 'BOLSA'),
(2, 'SKU-002', 'Aceite Vegetal Botella 900 ml', 1, 1, 8.90, 6.80, 15, 'BOTELLA'),
(3, 'SKU-003', 'Gaseosa Sabor Naranja 1.5 L', 2, 2, 5.50, 3.80, 18, 'BOTELLA'),
(4, 'SKU-004', 'Agua Mineral Sin Gas 625 ml', 2, 2, 2.00, 1.10, 20, 'BOTELLA'),
(5, 'SKU-005', 'Leche Evaporada Tarro 400 g', 3, 1, 4.20, 3.30, 15, 'TARRO'),
(6, 'SKU-006', 'Detergente en Polvo Bolsa 800 g', 4, 3, 9.50, 6.90, 10, 'BOLSA'),
(7, 'SKU-007', 'Azucar Rubia Domestica 1 kg', 1, 4, 4.60, 3.50, 18, 'BOLSA'),
(8, 'SKU-008', 'Fideos Tallarin Grueso 500 g', 1, 4, 3.40, 2.40, 15, 'PAQUETE'),
(9, 'SKU-009', 'Atun Filete en Aceite Lata 170 g', 1, 1, 6.80, 5.10, 14, 'LATA'),
(10, 'SKU-010', 'Menestra Lenteja Calidad Extra 500 g', 1, 4, 5.20, 3.90, 12, 'BOLSA'),
(11, 'SKU-011', 'Gaseosa Cola Negra 2.25 L', 2, 2, 8.50, 6.20, 16, 'BOTELLA'),
(12, 'SKU-012', 'Jugo Nectar Durazno Caja 1 L', 2, 2, 5.20, 3.70, 14, 'CAJA'),
(13, 'SKU-013', 'Bebida Rehidratante Mora 500 ml', 2, 2, 3.50, 2.30, 18, 'BOTELLA'),
(14, 'SKU-014', 'Yogurt Bebible Fresa 1 kg', 3, 1, 7.90, 6.00, 12, 'BOTELLA'),
(15, 'SKU-015', 'Mantequilla con Sal Barra 200 g', 3, 1, 8.20, 6.40, 10, 'BARRA'),
(16, 'SKU-016', 'Queso Fresco Pasteurizado 250 g', 3, 1, 7.50, 5.70, 10, 'PAQUETE'),
(17, 'SKU-017', 'Lejia Desinfectante Botella 1 L', 4, 3, 4.80, 3.20, 15, 'BOTELLA'),
(18, 'SKU-018', 'Lavavajillas Liquido Limon 750 ml', 4, 3, 7.20, 5.10, 12, 'BOTELLA'),
(19, 'SKU-019', 'Pan de Molde Blanco Bolsa 480 g', 5, 5, 7.50, 5.60, 12, 'BOLSA'),
(20, 'SKU-020', 'Galletas Soda Pack x6', 5, 5, 4.50, 3.20, 20, 'PACK'),
(21, 'SKU-021', 'Papas Fritas Clasicas Familiar 140 g', 5, 5, 6.50, 4.60, 14, 'BOLSA'),
(22, 'SKU-022', 'Papel Higienico Doble Hoja x4', 6, 6, 6.90, 5.00, 16, 'PACK'),
(23, 'SKU-023', 'Jabon de Tocador Pack x3', 6, 6, 7.80, 5.70, 12, 'PACK'),
(24, 'SKU-024', 'Shampoo Nutritivo Frasco 400 ml', 6, 6, 14.90, 11.20, 10, 'FRASCO');

-- 4. Clientes
INSERT INTO clientes (id_cliente, tipo_documento, numero_documento, nombre_razon_social, direccion, telefono) VALUES
(1, 'SIN_DOC', '00000000', 'Cliente Varios', 'Mostrador - Av. Universitaria 4520, Comas', ''),
(2, 'DNI', '45891234', 'Maria Elena Quispe Rojas', 'Jr. Los Laureles 214, Urb. El Retablo, Comas', '987112233'),
(3, 'DNI', '72345678', 'Carlos Alberto Mendoza Paredes', 'Av. Tupac Amaru Km 11.5 Mz C Lt 8, Comas', '991234567'),
(4, 'DNI', '41987654', 'Rosa Angelica Huaman Flores', 'Ca. Las Palmeras 142, Urb. San Agustin, Comas', '945678912'),
(5, 'DNI', '75432198', 'Jose Luis Torres Salazar', 'Av. Belaunde Oeste 389, Comas', '976543210'),
(6, 'DNI', '48123987', 'Lucia Fernanda Vargas Chavez', 'Jr. Puno 518, Urb. La Pascana, Comas', '982345678'),
(7, 'RUC', '20604512891', 'Restaurante El Sabor Norteno S.A.C.', 'Av. Universitaria 4610, Comas', '998765432'),
(8, 'RUC', '10432198765', 'Bodega y Jugueria Dona Carmen', 'Av. Mexico 720, Comas', '965432189'),
(9, 'DNI', '70112233', 'Diego Armando Castillo Vega', 'Ca. Los Claveles 305, Urb. San Felipe, Comas', '954321876'),
(10, 'RUC', '20548791234', 'Catering Eventos Norte E.I.R.L.', 'Av. Micaela Bastidas 812, Comas', '993214567');

-- 5. Ventas (Enero a Diciembre 2026)
INSERT INTO ventas (id_venta, fecha_venta, turno, metodo_pago, id_cliente, observaciones) VALUES
(1, '2026-01-04 11:42:00', 'Manana', 'Plin', 1, 'Venta registrada en caja POS'),
(2, '2026-01-09 19:42:00', 'Tarde/Noche', 'Tarjeta', 5, 'Venta registrada en caja POS'),
(3, '2026-01-15 09:25:00', 'Manana', 'Yape', 1, 'Venta registrada en caja POS'),
(4, '2026-01-21 20:55:00', 'Tarde/Noche', 'Efectivo', 4, 'Venta registrada en caja POS'),
(5, '2026-01-27 12:34:00', 'Manana', 'Plin', 10, 'Venta registrada en caja POS'),
(6, '2026-02-04 10:25:00', 'Manana', 'Yape', 1, 'Venta registrada en caja POS'),
(7, '2026-02-09 19:50:00', 'Tarde/Noche', 'Efectivo', 5, 'Venta registrada en caja POS'),
(8, '2026-02-15 12:18:00', 'Manana', 'Plin', 1, 'Venta registrada en caja POS'),
(9, '2026-02-21 18:34:00', 'Tarde/Noche', 'Tarjeta', 4, 'Venta registrada en caja POS'),
(10, '2026-02-27 12:05:00', 'Manana', 'Yape', 7, 'Venta registrada en caja POS'),
(11, '2026-03-04 12:25:00', 'Manana', 'Plin', 1, 'Venta registrada en caja POS'),
(12, '2026-03-09 21:34:00', 'Tarde/Noche', 'Tarjeta', 5, 'Venta registrada en caja POS'),
(13, '2026-03-15 10:50:00', 'Manana', 'Yape', 1, 'Venta registrada en caja POS'),
(14, '2026-03-21 21:50:00', 'Tarde/Noche', 'Efectivo', 4, 'Venta registrada en caja POS'),
(15, '2026-03-27 12:42:00', 'Manana', 'Plin', 10, 'Venta registrada en caja POS'),
(16, '2026-04-04 08:05:00', 'Manana', 'Yape', 1, 'Venta registrada en caja POS'),
(17, '2026-04-09 21:25:00', 'Tarde/Noche', 'Efectivo', 5, 'Venta registrada en caja POS'),
(18, '2026-04-15 09:42:00', 'Manana', 'Plin', 1, 'Venta registrada en caja POS'),
(19, '2026-04-21 20:55:00', 'Tarde/Noche', 'Tarjeta', 4, 'Venta registrada en caja POS'),
(20, '2026-04-27 11:25:00', 'Manana', 'Yape', 7, 'Venta registrada en caja POS'),
(21, '2026-05-04 11:55:00', 'Manana', 'Plin', 1, 'Venta registrada en caja POS'),
(22, '2026-05-09 18:18:00', 'Tarde/Noche', 'Tarjeta', 5, 'Venta registrada en caja POS'),
(23, '2026-05-15 08:18:00', 'Manana', 'Yape', 1, 'Venta registrada en caja POS'),
(24, '2026-05-21 18:42:00', 'Tarde/Noche', 'Efectivo', 4, 'Venta registrada en caja POS'),
(25, '2026-05-27 12:42:00', 'Manana', 'Plin', 10, 'Venta registrada en caja POS'),
(26, '2026-06-04 08:18:00', 'Manana', 'Yape', 1, 'Venta registrada en caja POS'),
(27, '2026-06-09 21:05:00', 'Tarde/Noche', 'Efectivo', 5, 'Venta registrada en caja POS'),
(28, '2026-06-15 08:12:00', 'Manana', 'Plin', 1, 'Venta registrada en caja POS'),
(29, '2026-06-21 17:55:00', 'Tarde/Noche', 'Tarjeta', 4, 'Venta registrada en caja POS'),
(30, '2026-06-27 09:25:00', 'Manana', 'Yape', 7, 'Venta registrada en caja POS'),
(31, '2026-07-04 08:55:00', 'Manana', 'Plin', 1, 'Venta registrada en caja POS'),
(32, '2026-07-09 21:25:00', 'Tarde/Noche', 'Tarjeta', 5, 'Venta registrada en caja POS'),
(33, '2026-07-15 10:55:00', 'Manana', 'Yape', 1, 'Venta registrada en caja POS'),
(34, '2026-07-21 17:18:00', 'Tarde/Noche', 'Efectivo', 4, 'Venta registrada en caja POS'),
(35, '2026-07-27 11:50:00', 'Manana', 'Plin', 10, 'Venta registrada en caja POS'),
(36, '2026-08-04 10:50:00', 'Manana', 'Yape', 1, 'Venta registrada en caja POS'),
(37, '2026-08-09 18:55:00', 'Tarde/Noche', 'Efectivo', 5, 'Venta registrada en caja POS'),
(38, '2026-08-15 08:42:00', 'Manana', 'Plin', 1, 'Venta registrada en caja POS'),
(39, '2026-08-21 18:05:00', 'Tarde/Noche', 'Tarjeta', 4, 'Venta registrada en caja POS'),
(40, '2026-08-27 10:42:00', 'Manana', 'Yape', 7, 'Venta registrada en caja POS'),
(41, '2026-09-04 11:05:00', 'Manana', 'Plin', 1, 'Venta registrada en caja POS'),
(42, '2026-09-09 20:25:00', 'Tarde/Noche', 'Tarjeta', 5, 'Venta registrada en caja POS'),
(43, '2026-09-15 09:42:00', 'Manana', 'Yape', 1, 'Venta registrada en caja POS'),
(44, '2026-09-21 21:55:00', 'Tarde/Noche', 'Efectivo', 4, 'Venta registrada en caja POS'),
(45, '2026-09-27 12:18:00', 'Manana', 'Plin', 10, 'Venta registrada en caja POS'),
(46, '2026-10-04 10:34:00', 'Manana', 'Yape', 1, 'Venta registrada en caja POS'),
(47, '2026-10-09 18:55:00', 'Tarde/Noche', 'Efectivo', 5, 'Venta registrada en caja POS'),
(48, '2026-10-15 09:12:00', 'Manana', 'Plin', 1, 'Venta registrada en caja POS'),
(49, '2026-10-21 17:50:00', 'Tarde/Noche', 'Tarjeta', 4, 'Venta registrada en caja POS'),
(50, '2026-10-27 08:42:00', 'Manana', 'Yape', 7, 'Venta registrada en caja POS'),
(51, '2026-11-04 08:42:00', 'Manana', 'Plin', 1, 'Venta registrada en caja POS'),
(52, '2026-11-09 17:05:00', 'Tarde/Noche', 'Tarjeta', 5, 'Venta registrada en caja POS'),
(53, '2026-11-15 09:42:00', 'Manana', 'Yape', 1, 'Venta registrada en caja POS'),
(54, '2026-11-21 20:12:00', 'Tarde/Noche', 'Efectivo', 4, 'Venta registrada en caja POS'),
(55, '2026-11-27 10:05:00', 'Manana', 'Plin', 10, 'Venta registrada en caja POS'),
(56, '2026-12-02 12:55:00', 'Manana', 'Yape', 1, 'Venta registrada en caja POS'),
(57, '2026-12-05 18:25:00', 'Tarde/Noche', 'Efectivo', 5, 'Venta registrada en caja POS'),
(58, '2026-12-07 08:05:00', 'Manana', 'Plin', 1, 'Venta registrada en caja POS'),
(59, '2026-12-09 17:42:00', 'Tarde/Noche', 'Tarjeta', 4, 'Venta registrada en caja POS'),
(60, '2026-12-11 09:50:00', 'Manana', 'Yape', 7, 'Venta registrada en caja POS');

-- 6. Detalle de ventas
INSERT INTO detalle_ventas (id_detalle_venta, id_venta, id_producto, cantidad, precio_unitario, costo_unitario) VALUES
(1, 1, 21, 1, 6.50, 4.60),
(2, 1, 22, 3, 6.90, 5.00),
(3, 2, 2, 3, 8.90, 6.80),
(4, 2, 12, 6, 5.20, 3.70),
(5, 2, 9, 2, 6.80, 5.10),
(6, 3, 20, 4, 4.50, 3.20),
(7, 3, 6, 6, 9.50, 6.90),
(8, 3, 10, 3, 5.20, 3.90),
(9, 3, 16, 4, 7.50, 5.70),
(10, 4, 13, 6, 3.50, 2.30),
(11, 4, 11, 1, 8.50, 6.20),
(12, 5, 8, 3, 3.40, 2.40),
(13, 5, 23, 3, 7.80, 5.70),
(14, 5, 16, 1, 7.50, 5.70),
(15, 6, 8, 5, 3.40, 2.40),
(16, 6, 19, 4, 7.50, 5.60),
(17, 7, 11, 4, 8.50, 6.20),
(18, 7, 14, 2, 7.90, 6.00),
(19, 7, 22, 4, 6.90, 5.00),
(20, 7, 7, 5, 4.60, 3.50),
(21, 8, 21, 3, 6.50, 4.60),
(22, 8, 24, 3, 14.90, 11.20),
(23, 8, 3, 4, 5.50, 3.80),
(24, 8, 9, 6, 6.80, 5.10),
(25, 9, 24, 1, 14.90, 11.20),
(26, 9, 22, 6, 6.90, 5.00),
(27, 10, 17, 6, 4.80, 3.20),
(28, 10, 14, 4, 7.90, 6.00),
(29, 11, 23, 1, 7.80, 5.70),
(30, 11, 11, 2, 8.50, 6.20),
(31, 12, 20, 3, 4.50, 3.20),
(32, 12, 3, 4, 5.50, 3.80),
(33, 13, 12, 3, 5.20, 3.70),
(34, 13, 23, 1, 7.80, 5.70),
(35, 13, 10, 6, 5.20, 3.90),
(36, 13, 22, 1, 6.90, 5.00),
(37, 14, 22, 2, 6.90, 5.00),
(38, 14, 10, 4, 5.20, 3.90),
(39, 14, 13, 5, 3.50, 2.30),
(40, 14, 3, 6, 5.50, 3.80),
(41, 15, 4, 1, 2.00, 1.10),
(42, 15, 7, 2, 4.60, 3.50),
(43, 15, 8, 1, 3.40, 2.40),
(44, 16, 24, 6, 14.90, 11.20),
(45, 16, 11, 1, 8.50, 6.20),
(46, 16, 9, 2, 6.80, 5.10),
(47, 16, 1, 6, 21.50, 17.20),
(48, 17, 19, 2, 7.50, 5.60),
(49, 17, 15, 1, 8.20, 6.40),
(50, 17, 8, 3, 3.40, 2.40),
(51, 18, 4, 6, 2.00, 1.10),
(52, 18, 5, 5, 4.20, 3.30),
(53, 18, 19, 6, 7.50, 5.60),
(54, 18, 20, 6, 4.50, 3.20),
(55, 19, 1, 3, 21.50, 17.20),
(56, 19, 8, 5, 3.40, 2.40),
(57, 19, 19, 6, 7.50, 5.60),
(58, 20, 9, 3, 6.80, 5.10),
(59, 20, 21, 2, 6.50, 4.60),
(60, 20, 12, 6, 5.20, 3.70),
(61, 20, 6, 2, 9.50, 6.90),
(62, 21, 16, 3, 7.50, 5.70),
(63, 21, 24, 6, 14.90, 11.20),
(64, 21, 4, 5, 2.00, 1.10),
(65, 21, 23, 5, 7.80, 5.70),
(66, 22, 21, 6, 6.50, 4.60),
(67, 22, 10, 5, 5.20, 3.90),
(68, 23, 21, 4, 6.50, 4.60),
(69, 23, 15, 4, 8.20, 6.40),
(70, 24, 20, 2, 4.50, 3.20),
(71, 24, 7, 4, 4.60, 3.50),
(72, 24, 3, 6, 5.50, 3.80),
(73, 25, 23, 3, 7.80, 5.70),
(74, 25, 9, 4, 6.80, 5.10),
(75, 26, 7, 5, 4.60, 3.50),
(76, 26, 12, 1, 5.20, 3.70),
(77, 26, 9, 1, 6.80, 5.10),
(78, 26, 11, 5, 8.50, 6.20),
(79, 27, 17, 4, 4.80, 3.20),
(80, 27, 18, 2, 7.20, 5.10),
(81, 28, 5, 4, 4.20, 3.30),
(82, 28, 19, 3, 7.50, 5.60),
(83, 28, 13, 5, 3.50, 2.30),
(84, 28, 2, 4, 8.90, 6.80),
(85, 29, 19, 4, 7.50, 5.60),
(86, 29, 8, 2, 3.40, 2.40),
(87, 29, 4, 3, 2.00, 1.10),
(88, 29, 5, 1, 4.20, 3.30),
(89, 30, 10, 3, 5.20, 3.90),
(90, 30, 5, 6, 4.20, 3.30),
(91, 31, 10, 4, 5.20, 3.90),
(92, 31, 8, 3, 3.40, 2.40),
(93, 31, 11, 5, 8.50, 6.20),
(94, 32, 24, 2, 14.90, 11.20),
(95, 32, 7, 2, 4.60, 3.50),
(96, 32, 10, 5, 5.20, 3.90),
(97, 32, 4, 6, 2.00, 1.10),
(98, 33, 24, 1, 14.90, 11.20),
(99, 33, 6, 6, 9.50, 6.90),
(100, 34, 19, 5, 7.50, 5.60),
(101, 34, 23, 3, 7.80, 5.70),
(102, 35, 12, 6, 5.20, 3.70),
(103, 35, 9, 4, 6.80, 5.10),
(104, 35, 6, 6, 9.50, 6.90),
(105, 36, 7, 2, 4.60, 3.50),
(106, 36, 17, 6, 4.80, 3.20),
(107, 37, 17, 2, 4.80, 3.20),
(108, 37, 2, 1, 8.90, 6.80),
(109, 38, 6, 2, 9.50, 6.90),
(110, 38, 15, 6, 8.20, 6.40),
(111, 38, 2, 1, 8.90, 6.80),
(112, 39, 14, 3, 7.90, 6.00),
(113, 39, 19, 5, 7.50, 5.60),
(114, 39, 3, 2, 5.50, 3.80),
(115, 39, 16, 4, 7.50, 5.70),
(116, 40, 11, 2, 8.50, 6.20),
(117, 40, 14, 2, 7.90, 6.00),
(118, 41, 3, 3, 5.50, 3.80),
(119, 41, 19, 2, 7.50, 5.60),
(120, 41, 21, 1, 6.50, 4.60),
(121, 41, 12, 2, 5.20, 3.70),
(122, 42, 15, 3, 8.20, 6.40),
(123, 42, 11, 3, 8.50, 6.20),
(124, 43, 15, 1, 8.20, 6.40),
(125, 43, 17, 1, 4.80, 3.20),
(126, 43, 3, 2, 5.50, 3.80),
(127, 44, 13, 5, 3.50, 2.30),
(128, 44, 4, 3, 2.00, 1.10),
(129, 45, 6, 2, 9.50, 6.90),
(130, 45, 15, 2, 8.20, 6.40),
(131, 45, 4, 1, 2.00, 1.10),
(132, 46, 21, 3, 6.50, 4.60),
(133, 46, 9, 6, 6.80, 5.10),
(134, 47, 4, 3, 2.00, 1.10),
(135, 47, 6, 6, 9.50, 6.90),
(136, 48, 5, 6, 4.20, 3.30),
(137, 48, 17, 1, 4.80, 3.20),
(138, 49, 14, 6, 7.90, 6.00),
(139, 49, 16, 5, 7.50, 5.70),
(140, 49, 6, 6, 9.50, 6.90),
(141, 50, 14, 2, 7.90, 6.00),
(142, 50, 1, 6, 21.50, 17.20),
(143, 50, 8, 4, 3.40, 2.40),
(144, 51, 10, 6, 5.20, 3.90),
(145, 51, 18, 6, 7.20, 5.10),
(146, 52, 19, 5, 7.50, 5.60),
(147, 52, 8, 1, 3.40, 2.40),
(148, 52, 6, 6, 9.50, 6.90),
(149, 52, 20, 6, 4.50, 3.20),
(150, 53, 17, 5, 4.80, 3.20),
(151, 53, 18, 6, 7.20, 5.10),
(152, 53, 12, 6, 5.20, 3.70),
(153, 54, 23, 4, 7.80, 5.70),
(154, 54, 9, 4, 6.80, 5.10),
(155, 54, 11, 3, 8.50, 6.20),
(156, 55, 15, 1, 8.20, 6.40),
(157, 55, 24, 3, 14.90, 11.20),
(158, 55, 16, 4, 7.50, 5.70),
(159, 56, 20, 2, 4.50, 3.20),
(160, 56, 23, 2, 7.80, 5.70),
(161, 56, 22, 4, 6.90, 5.00),
(162, 57, 19, 3, 7.50, 5.60),
(163, 57, 24, 2, 14.90, 11.20),
(164, 57, 23, 1, 7.80, 5.70),
(165, 57, 1, 4, 21.50, 17.20),
(166, 58, 13, 5, 3.50, 2.30),
(167, 58, 7, 6, 4.60, 3.50),
(168, 59, 11, 1, 8.50, 6.20),
(169, 59, 2, 3, 8.90, 6.80),
(170, 59, 24, 3, 14.90, 11.20),
(171, 59, 19, 3, 7.50, 5.60),
(172, 60, 11, 2, 8.50, 6.20),
(173, 60, 14, 1, 7.90, 6.00),
(174, 60, 8, 6, 3.40, 2.40),
(175, 60, 21, 1, 6.50, 4.60);

-- 7. Comprobantes (Boletas y Facturas con IGV 18%)
INSERT INTO comprobantes (id_comprobante, id_venta, id_cliente, tipo_comprobante, serie, correlativo, fecha_emision, subtotal, igv, total, estado, codigo_hash) VALUES
(1, 1, 1, 'BOLETA', 'B001', '000001', '2026-01-04 11:42:00', 23.05, 4.15, 27.20, 'EMITIDA', '0A9671BE37B9E8B1DC64430704B45008'),
(2, 2, 5, 'BOLETA', 'B001', '000002', '2026-01-09 19:42:00', 60.59, 10.91, 71.50, 'EMITIDA', '23AAD44292FEC2659E9304893C0D3B5E'),
(3, 3, 1, 'BOLETA', 'B001', '000003', '2026-01-15 09:25:00', 102.20, 18.40, 120.60, 'EMITIDA', 'F5FBC560DF0A41761546623952C8D0D0'),
(4, 4, 4, 'BOLETA', 'B001', '000004', '2026-01-21 20:55:00', 25.00, 4.50, 29.50, 'EMITIDA', '6053EBA51F14B13D8629B1B1E9AC8EF0'),
(5, 5, 10, 'FACTURA', 'F001', '000001', '2026-01-27 12:34:00', 34.83, 6.27, 41.10, 'EMITIDA', 'AC685C26E7068155531DD410E692EBD0'),
(6, 6, 1, 'BOLETA', 'B001', '000005', '2026-02-04 10:25:00', 39.83, 7.17, 47.00, 'EMITIDA', 'ACCD322CF0312F8B5F2F2C33BF981AA2'),
(7, 7, 5, 'BOLETA', 'B001', '000006', '2026-02-09 19:50:00', 85.08, 15.32, 100.40, 'EMITIDA', '2BCCC7A42CBCFE6E0E247E30AF344665'),
(8, 8, 1, 'BOLETA', 'B001', '000007', '2026-02-15 12:18:00', 107.63, 19.37, 127.00, 'EMITIDA', '2F029DA4968F8B08D38F52CEA9BCB8DD'),
(9, 9, 4, 'BOLETA', 'B001', '000008', '2026-02-21 18:34:00', 47.71, 8.59, 56.30, 'EMITIDA', '267D40DB180C538ACE24761AF3D070C5'),
(10, 10, 7, 'FACTURA', 'F001', '000002', '2026-02-27 12:05:00', 51.19, 9.21, 60.40, 'EMITIDA', '10E9433527B4384AFA0EFA1FEE5334A7'),
(11, 11, 1, 'BOLETA', 'B001', '000009', '2026-03-04 12:25:00', 21.02, 3.78, 24.80, 'EMITIDA', 'DA0E35C0F90FAF915FA636F705E027FC'),
(12, 12, 5, 'BOLETA', 'B001', '000010', '2026-03-09 21:34:00', 30.08, 5.42, 35.50, 'EMITIDA', 'E19CFB4C834A1F3E98D098303218974A'),
(13, 13, 1, 'BOLETA', 'B001', '000011', '2026-03-15 10:50:00', 52.12, 9.38, 61.50, 'EMITIDA', '78C571A4D57C4485E5AC5905486A05AF'),
(14, 14, 4, 'BOLETA', 'B001', '000012', '2026-03-21 21:50:00', 72.12, 12.98, 85.10, 'EMITIDA', '3EBB8FE7F32DCDB290CDD31D5FC5BB6C'),
(15, 15, 10, 'FACTURA', 'F001', '000003', '2026-03-27 12:42:00', 12.37, 2.23, 14.60, 'EMITIDA', 'AE7BA8CEA72B1C4ADE344C0055E2AE91'),
(16, 16, 1, 'BOLETA', 'B001', '000013', '2026-04-04 08:05:00', 203.81, 36.69, 240.50, 'EMITIDA', 'FBF7DA3B4F6C2F0AE5DAB7F795882B29'),
(17, 17, 5, 'BOLETA', 'B001', '000014', '2026-04-09 21:25:00', 28.31, 5.09, 33.40, 'EMITIDA', '68C2429483DD1C91B74F071A119A633E'),
(18, 18, 1, 'BOLETA', 'B001', '000015', '2026-04-15 09:42:00', 88.98, 16.02, 105.00, 'EMITIDA', '5BEF8A0137578EE2933BBE06B19ABA83'),
(19, 19, 4, 'BOLETA', 'B001', '000016', '2026-04-21 20:55:00', 107.20, 19.30, 126.50, 'EMITIDA', '1E75F6D16B07B6AAA6090595EFCE540C'),
(20, 20, 7, 'FACTURA', 'F001', '000004', '2026-04-27 11:25:00', 70.85, 12.75, 83.60, 'EMITIDA', 'A30AAE7BB9CB82144CF58597182C34FB'),
(21, 21, 1, 'BOLETA', 'B001', '000017', '2026-05-04 11:55:00', 136.36, 24.54, 160.90, 'EMITIDA', '7FAA920A06F8423E37DBF55B3D9AC961'),
(22, 22, 5, 'BOLETA', 'B001', '000018', '2026-05-09 18:18:00', 55.08, 9.92, 65.00, 'EMITIDA', '60BB879BBEB6657FEE1F57416EA2F5F5'),
(23, 23, 1, 'BOLETA', 'B001', '000019', '2026-05-15 08:18:00', 49.83, 8.97, 58.80, 'EMITIDA', 'B2C03A23D274E473AA3DB5186834C352'),
(24, 24, 4, 'BOLETA', 'B001', '000020', '2026-05-21 18:42:00', 51.19, 9.21, 60.40, 'EMITIDA', '483466AC0B8D9344628405C1AFDA173A'),
(25, 25, 10, 'FACTURA', 'F001', '000005', '2026-05-27 12:42:00', 42.88, 7.72, 50.60, 'EMITIDA', '9D05D26A01B48AE3E5E56A1071E50AC7'),
(26, 26, 1, 'BOLETA', 'B001', '000021', '2026-06-04 08:18:00', 65.68, 11.82, 77.50, 'EMITIDA', '509B76F78E6B568F792A0F6C8A2332AA'),
(27, 27, 5, 'BOLETA', 'B001', '000022', '2026-06-09 21:05:00', 28.47, 5.13, 33.60, 'EMITIDA', 'DA1D382D29D8DE85C02D518338A6B6E1'),
(28, 28, 1, 'BOLETA', 'B001', '000023', '2026-06-15 08:12:00', 78.31, 14.09, 92.40, 'EMITIDA', 'D0DA847CD752D2188603E684FBF1C448'),
(29, 29, 4, 'BOLETA', 'B001', '000024', '2026-06-21 17:55:00', 39.83, 7.17, 47.00, 'EMITIDA', '660D52B3615B36D5754CDD3E88C03628'),
(30, 30, 7, 'FACTURA', 'F001', '000006', '2026-06-27 09:25:00', 34.58, 6.22, 40.80, 'EMITIDA', 'EB04CBAA876B5A6032D86158EE035D29'),
(31, 31, 1, 'BOLETA', 'B001', '000025', '2026-07-04 08:55:00', 62.29, 11.21, 73.50, 'EMITIDA', 'CF4A56859ED45033B142100385EE822B'),
(32, 32, 5, 'BOLETA', 'B001', '000026', '2026-07-09 21:25:00', 65.25, 11.75, 77.00, 'EMITIDA', '43C3D7001FF51671AD577DEA216D69D1'),
(33, 33, 1, 'BOLETA', 'B001', '000027', '2026-07-15 10:55:00', 60.93, 10.97, 71.90, 'EMITIDA', '4730D40027693678D92A533149486C1F'),
(34, 34, 4, 'BOLETA', 'B001', '000028', '2026-07-21 17:18:00', 51.61, 9.29, 60.90, 'EMITIDA', '0A06585436EDD9F7B1EE193C31F7A01D'),
(35, 35, 10, 'FACTURA', 'F001', '000007', '2026-07-27 11:50:00', 97.80, 17.60, 115.40, 'EMITIDA', 'C2E2195345D12C4351BECB281BA269C0'),
(36, 36, 1, 'BOLETA', 'B001', '000029', '2026-08-04 10:50:00', 32.20, 5.80, 38.00, 'EMITIDA', 'E1909500D8DF15E16970C00D7B8BDFB9'),
(37, 37, 5, 'BOLETA', 'B001', '000030', '2026-08-09 18:55:00', 15.68, 2.82, 18.50, 'EMITIDA', '30C5E26952B372137B45F29A948754CF'),
(38, 38, 1, 'BOLETA', 'B001', '000031', '2026-08-15 08:42:00', 65.34, 11.76, 77.10, 'EMITIDA', '91EC33B1E9A977154F0CF4008E3C3BA3'),
(39, 39, 4, 'BOLETA', 'B001', '000032', '2026-08-21 18:05:00', 86.61, 15.59, 102.20, 'EMITIDA', '6925497B5184A7018DC37EF0EA885317'),
(40, 40, 7, 'FACTURA', 'F001', '000008', '2026-08-27 10:42:00', 27.80, 5.00, 32.80, 'EMITIDA', '61B2BB66E5DBC6A5DBED261FFE2B6451'),
(41, 41, 1, 'BOLETA', 'B001', '000033', '2026-09-04 11:05:00', 41.02, 7.38, 48.40, 'EMITIDA', '5FDFB07C90585D7AE7012614899F5FFD'),
(42, 42, 5, 'BOLETA', 'B001', '000034', '2026-09-09 20:25:00', 42.46, 7.64, 50.10, 'EMITIDA', '21E732AFAE13583B5076A4C857B69041'),
(43, 43, 1, 'BOLETA', 'B001', '000035', '2026-09-15 09:42:00', 20.34, 3.66, 24.00, 'EMITIDA', '95674E4C9916B85E8A764A1BAFAB7C1C'),
(44, 44, 4, 'BOLETA', 'B001', '000036', '2026-09-21 21:55:00', 19.92, 3.58, 23.50, 'EMITIDA', '6826FFC8E5EB15282D8A8AEBCEE75982'),
(45, 45, 10, 'FACTURA', 'F001', '000009', '2026-09-27 12:18:00', 31.69, 5.71, 37.40, 'EMITIDA', '5428436CC939F054C0C4C362FAF981EC'),
(46, 46, 1, 'BOLETA', 'B001', '000037', '2026-10-04 10:34:00', 51.10, 9.20, 60.30, 'EMITIDA', '08D7B999A1294BBFC5F7A36FECE1322B'),
(47, 47, 5, 'BOLETA', 'B001', '000038', '2026-10-09 18:55:00', 53.39, 9.61, 63.00, 'EMITIDA', '2D6F71FF54C20871DCA31BA4B901456B'),
(48, 48, 1, 'BOLETA', 'B001', '000039', '2026-10-15 09:12:00', 25.42, 4.58, 30.00, 'EMITIDA', '381A9B3FAFCA08AB2A0C73EC8035F17F'),
(49, 49, 4, 'BOLETA', 'B001', '000040', '2026-10-21 17:50:00', 120.25, 21.65, 141.90, 'EMITIDA', 'E5CEA0600CD3006F4B3CB299056287A3'),
(50, 50, 7, 'FACTURA', 'F001', '000010', '2026-10-27 08:42:00', 134.24, 24.16, 158.40, 'EMITIDA', '8052736921F430014D5DECDC5CC8CAD9'),
(51, 51, 1, 'BOLETA', 'B001', '000041', '2026-11-04 08:42:00', 63.05, 11.35, 74.40, 'EMITIDA', 'D0C1D77F27655BE6B1E8AD55EEBC659E'),
(52, 52, 5, 'BOLETA', 'B001', '000042', '2026-11-09 17:05:00', 105.85, 19.05, 124.90, 'EMITIDA', 'F18849E4F3709A0214EB12589691297E'),
(53, 53, 1, 'BOLETA', 'B001', '000043', '2026-11-15 09:42:00', 83.39, 15.01, 98.40, 'EMITIDA', 'BE0C8F51851855510338C6CE789DFCE6'),
(54, 54, 4, 'BOLETA', 'B001', '000044', '2026-11-21 20:12:00', 71.10, 12.80, 83.90, 'EMITIDA', '3BFE11820E42E4C910639558693D7B2F'),
(55, 55, 10, 'FACTURA', 'F001', '000011', '2026-11-27 10:05:00', 70.25, 12.65, 82.90, 'EMITIDA', '932299C4E0AA68FF9666AB3FFD2715BB'),
(56, 56, 1, 'BOLETA', 'B001', '000045', '2026-12-02 12:55:00', 44.24, 7.96, 52.20, 'EMITIDA', '7E64DC19292F4A4DD4179D487FBE058B'),
(57, 57, 5, 'BOLETA', 'B001', '000046', '2026-12-05 18:25:00', 123.81, 22.29, 146.10, 'EMITIDA', 'B2523BB65DE4AA1AF85DFFFB45CF0F13'),
(58, 58, 1, 'BOLETA', 'B001', '000047', '2026-12-07 08:05:00', 38.22, 6.88, 45.10, 'EMITIDA', '5261A06499E182B86DE89200859F72A8'),
(59, 59, 4, 'BOLETA', 'B001', '000048', '2026-12-09 17:42:00', 86.78, 15.62, 102.40, 'EMITIDA', '4A03D284A9B9D143C6AC1BA074CAA31A'),
(60, 60, 7, 'FACTURA', 'F001', '000012', '2026-12-11 09:50:00', 43.90, 7.90, 51.80, 'EMITIDA', 'B0CE9625FFD41AA47586923B5FFA91E2');

-- 8. Movimientos de inventario (Kardex completo)
INSERT INTO movimientos_inventario (id_movimiento, id_producto, fecha_movimiento, tipo_movimiento, cantidad_mov, stock_actual, referencia, observacion) VALUES
(1, 1, '2026-01-02 08:00:00', 'Compra', 48, 48, 'OC-2026-INIT-01', 'Stock inicial de apertura anual'),
(2, 2, '2026-01-02 08:00:00', 'Compra', 52, 52, 'OC-2026-INIT-02', 'Stock inicial de apertura anual'),
(3, 3, '2026-01-02 08:00:00', 'Compra', 60, 60, 'OC-2026-INIT-03', 'Stock inicial de apertura anual'),
(4, 4, '2026-01-02 08:00:00', 'Compra', 69, 69, 'OC-2026-INIT-04', 'Stock inicial de apertura anual'),
(5, 5, '2026-01-02 08:00:00', 'Compra', 54, 54, 'OC-2026-INIT-05', 'Stock inicial de apertura anual'),
(6, 6, '2026-01-02 08:00:00', 'Compra', 46, 46, 'OC-2026-INIT-06', 'Stock inicial de apertura anual'),
(7, 7, '2026-01-02 08:00:00', 'Compra', 65, 65, 'OC-2026-INIT-07', 'Stock inicial de apertura anual'),
(8, 8, '2026-01-02 08:00:00', 'Compra', 60, 60, 'OC-2026-INIT-08', 'Stock inicial de apertura anual'),
(9, 9, '2026-01-02 08:00:00', 'Compra', 53, 53, 'OC-2026-INIT-09', 'Stock inicial de apertura anual'),
(10, 10, '2026-01-02 08:00:00', 'Compra', 43, 43, 'OC-2026-INIT-10', 'Stock inicial de apertura anual'),
(11, 11, '2026-01-02 08:00:00', 'Compra', 66, 66, 'OC-2026-INIT-11', 'Stock inicial de apertura anual'),
(12, 12, '2026-01-02 08:00:00', 'Compra', 57, 57, 'OC-2026-INIT-12', 'Stock inicial de apertura anual'),
(13, 13, '2026-01-02 08:00:00', 'Compra', 62, 62, 'OC-2026-INIT-13', 'Stock inicial de apertura anual'),
(14, 14, '2026-01-02 08:00:00', 'Compra', 47, 47, 'OC-2026-INIT-14', 'Stock inicial de apertura anual'),
(15, 15, '2026-01-02 08:00:00', 'Compra', 44, 44, 'OC-2026-INIT-15', 'Stock inicial de apertura anual'),
(16, 16, '2026-01-02 08:00:00', 'Compra', 47, 47, 'OC-2026-INIT-16', 'Stock inicial de apertura anual'),
(17, 17, '2026-01-02 08:00:00', 'Compra', 53, 53, 'OC-2026-INIT-17', 'Stock inicial de apertura anual'),
(18, 18, '2026-01-02 08:00:00', 'Compra', 48, 48, 'OC-2026-INIT-18', 'Stock inicial de apertura anual'),
(19, 19, '2026-01-02 08:00:00', 'Compra', 44, 44, 'OC-2026-INIT-19', 'Stock inicial de apertura anual'),
(20, 20, '2026-01-02 08:00:00', 'Compra', 76, 76, 'OC-2026-INIT-20', 'Stock inicial de apertura anual'),
(21, 21, '2026-01-02 08:00:00', 'Compra', 58, 58, 'OC-2026-INIT-21', 'Stock inicial de apertura anual'),
(22, 22, '2026-01-02 08:00:00', 'Compra', 58, 58, 'OC-2026-INIT-22', 'Stock inicial de apertura anual'),
(23, 23, '2026-01-02 08:00:00', 'Compra', 52, 52, 'OC-2026-INIT-23', 'Stock inicial de apertura anual'),
(24, 24, '2026-01-02 08:00:00', 'Compra', 37, 37, 'OC-2026-INIT-24', 'Stock inicial de apertura anual'),
(25, 21, '2026-01-04 11:42:00', 'Venta', -1, 57, 'B001-000001', 'Salida automatica por venta #1'),
(26, 22, '2026-01-04 11:42:00', 'Venta', -3, 55, 'B001-000001', 'Salida automatica por venta #1'),
(27, 2, '2026-01-09 19:42:00', 'Venta', -3, 49, 'B001-000002', 'Salida automatica por venta #2'),
(28, 12, '2026-01-09 19:42:00', 'Venta', -6, 51, 'B001-000002', 'Salida automatica por venta #2'),
(29, 9, '2026-01-09 19:42:00', 'Venta', -2, 51, 'B001-000002', 'Salida automatica por venta #2'),
(30, 20, '2026-01-15 09:25:00', 'Venta', -4, 72, 'B001-000003', 'Salida automatica por venta #3'),
(31, 6, '2026-01-15 09:25:00', 'Venta', -6, 40, 'B001-000003', 'Salida automatica por venta #3'),
(32, 10, '2026-01-15 09:25:00', 'Venta', -3, 40, 'B001-000003', 'Salida automatica por venta #3'),
(33, 16, '2026-01-15 09:25:00', 'Venta', -4, 43, 'B001-000003', 'Salida automatica por venta #3'),
(34, 13, '2026-01-21 20:55:00', 'Venta', -6, 56, 'B001-000004', 'Salida automatica por venta #4'),
(35, 11, '2026-01-21 20:55:00', 'Venta', -1, 65, 'B001-000004', 'Salida automatica por venta #4'),
(36, 8, '2026-01-27 12:34:00', 'Venta', -3, 57, 'F001-000001', 'Salida automatica por venta #5'),
(37, 23, '2026-01-27 12:34:00', 'Venta', -3, 49, 'F001-000001', 'Salida automatica por venta #5'),
(38, 16, '2026-01-27 12:34:00', 'Venta', -1, 42, 'F001-000001', 'Salida automatica por venta #5'),
(39, 8, '2026-02-04 10:25:00', 'Venta', -5, 52, 'B001-000005', 'Salida automatica por venta #6'),
(40, 19, '2026-02-04 10:25:00', 'Venta', -4, 40, 'B001-000005', 'Salida automatica por venta #6'),
(41, 11, '2026-02-09 19:50:00', 'Venta', -4, 61, 'B001-000006', 'Salida automatica por venta #7'),
(42, 14, '2026-02-09 19:50:00', 'Venta', -2, 45, 'B001-000006', 'Salida automatica por venta #7'),
(43, 22, '2026-02-09 19:50:00', 'Venta', -4, 51, 'B001-000006', 'Salida automatica por venta #7'),
(44, 7, '2026-02-09 19:50:00', 'Venta', -5, 60, 'B001-000006', 'Salida automatica por venta #7'),
(45, 21, '2026-02-15 12:18:00', 'Venta', -3, 54, 'B001-000007', 'Salida automatica por venta #8'),
(46, 24, '2026-02-15 12:18:00', 'Venta', -3, 34, 'B001-000007', 'Salida automatica por venta #8'),
(47, 3, '2026-02-15 12:18:00', 'Venta', -4, 56, 'B001-000007', 'Salida automatica por venta #8'),
(48, 9, '2026-02-15 12:18:00', 'Venta', -6, 45, 'B001-000007', 'Salida automatica por venta #8'),
(49, 24, '2026-02-21 18:34:00', 'Venta', -1, 33, 'B001-000008', 'Salida automatica por venta #9'),
(50, 22, '2026-02-21 18:34:00', 'Venta', -6, 45, 'B001-000008', 'Salida automatica por venta #9'),
(51, 17, '2026-02-27 12:05:00', 'Venta', -6, 47, 'F001-000002', 'Salida automatica por venta #10'),
(52, 14, '2026-02-27 12:05:00', 'Venta', -4, 41, 'F001-000002', 'Salida automatica por venta #10'),
(53, 23, '2026-03-04 12:25:00', 'Venta', -1, 48, 'B001-000009', 'Salida automatica por venta #11'),
(54, 11, '2026-03-04 12:25:00', 'Venta', -2, 59, 'B001-000009', 'Salida automatica por venta #11'),
(55, 20, '2026-03-09 21:34:00', 'Venta', -3, 69, 'B001-000010', 'Salida automatica por venta #12'),
(56, 3, '2026-03-09 21:34:00', 'Venta', -4, 52, 'B001-000010', 'Salida automatica por venta #12'),
(57, 12, '2026-03-15 10:50:00', 'Venta', -3, 48, 'B001-000011', 'Salida automatica por venta #13'),
(58, 23, '2026-03-15 10:50:00', 'Venta', -1, 47, 'B001-000011', 'Salida automatica por venta #13'),
(59, 10, '2026-03-15 10:50:00', 'Venta', -6, 34, 'B001-000011', 'Salida automatica por venta #13'),
(60, 22, '2026-03-15 10:50:00', 'Venta', -1, 44, 'B001-000011', 'Salida automatica por venta #13'),
(61, 22, '2026-03-21 21:50:00', 'Venta', -2, 42, 'B001-000012', 'Salida automatica por venta #14'),
(62, 10, '2026-03-21 21:50:00', 'Venta', -4, 30, 'B001-000012', 'Salida automatica por venta #14'),
(63, 13, '2026-03-21 21:50:00', 'Venta', -5, 51, 'B001-000012', 'Salida automatica por venta #14'),
(64, 3, '2026-03-21 21:50:00', 'Venta', -6, 46, 'B001-000012', 'Salida automatica por venta #14'),
(65, 4, '2026-03-27 12:42:00', 'Venta', -1, 68, 'F001-000003', 'Salida automatica por venta #15'),
(66, 7, '2026-03-27 12:42:00', 'Venta', -2, 58, 'F001-000003', 'Salida automatica por venta #15'),
(67, 8, '2026-03-27 12:42:00', 'Venta', -1, 51, 'F001-000003', 'Salida automatica por venta #15'),
(68, 24, '2026-04-04 08:05:00', 'Venta', -6, 27, 'B001-000013', 'Salida automatica por venta #16'),
(69, 11, '2026-04-04 08:05:00', 'Venta', -1, 58, 'B001-000013', 'Salida automatica por venta #16'),
(70, 9, '2026-04-04 08:05:00', 'Venta', -2, 43, 'B001-000013', 'Salida automatica por venta #16'),
(71, 1, '2026-04-04 08:05:00', 'Venta', -6, 42, 'B001-000013', 'Salida automatica por venta #16'),
(72, 19, '2026-04-09 21:25:00', 'Venta', -2, 38, 'B001-000014', 'Salida automatica por venta #17'),
(73, 15, '2026-04-09 21:25:00', 'Venta', -1, 43, 'B001-000014', 'Salida automatica por venta #17'),
(74, 8, '2026-04-09 21:25:00', 'Venta', -3, 48, 'B001-000014', 'Salida automatica por venta #17'),
(75, 4, '2026-04-15 09:42:00', 'Venta', -6, 62, 'B001-000015', 'Salida automatica por venta #18'),
(76, 5, '2026-04-15 09:42:00', 'Venta', -5, 49, 'B001-000015', 'Salida automatica por venta #18'),
(77, 19, '2026-04-15 09:42:00', 'Venta', -6, 32, 'B001-000015', 'Salida automatica por venta #18'),
(78, 20, '2026-04-15 09:42:00', 'Venta', -6, 63, 'B001-000015', 'Salida automatica por venta #18'),
(79, 1, '2026-04-21 20:55:00', 'Venta', -3, 39, 'B001-000016', 'Salida automatica por venta #19'),
(80, 8, '2026-04-21 20:55:00', 'Venta', -5, 43, 'B001-000016', 'Salida automatica por venta #19'),
(81, 19, '2026-04-21 20:55:00', 'Venta', -6, 26, 'B001-000016', 'Salida automatica por venta #19'),
(82, 9, '2026-04-27 11:25:00', 'Venta', -3, 40, 'F001-000004', 'Salida automatica por venta #20'),
(83, 21, '2026-04-27 11:25:00', 'Venta', -2, 52, 'F001-000004', 'Salida automatica por venta #20'),
(84, 12, '2026-04-27 11:25:00', 'Venta', -6, 42, 'F001-000004', 'Salida automatica por venta #20'),
(85, 6, '2026-04-27 11:25:00', 'Venta', -2, 38, 'F001-000004', 'Salida automatica por venta #20'),
(86, 16, '2026-05-04 11:55:00', 'Venta', -3, 39, 'B001-000017', 'Salida automatica por venta #21'),
(87, 24, '2026-05-04 11:55:00', 'Venta', -6, 21, 'B001-000017', 'Salida automatica por venta #21'),
(88, 4, '2026-05-04 11:55:00', 'Venta', -5, 57, 'B001-000017', 'Salida automatica por venta #21'),
(89, 23, '2026-05-04 11:55:00', 'Venta', -5, 42, 'B001-000017', 'Salida automatica por venta #21'),
(90, 21, '2026-05-09 18:18:00', 'Venta', -6, 46, 'B001-000018', 'Salida automatica por venta #22'),
(91, 10, '2026-05-09 18:18:00', 'Venta', -5, 25, 'B001-000018', 'Salida automatica por venta #22'),
(92, 21, '2026-05-15 08:18:00', 'Venta', -4, 42, 'B001-000019', 'Salida automatica por venta #23'),
(93, 15, '2026-05-15 08:18:00', 'Venta', -4, 39, 'B001-000019', 'Salida automatica por venta #23'),
(94, 20, '2026-05-21 18:42:00', 'Venta', -2, 61, 'B001-000020', 'Salida automatica por venta #24'),
(95, 7, '2026-05-21 18:42:00', 'Venta', -4, 54, 'B001-000020', 'Salida automatica por venta #24'),
(96, 3, '2026-05-21 18:42:00', 'Venta', -6, 40, 'B001-000020', 'Salida automatica por venta #24'),
(97, 23, '2026-05-27 12:42:00', 'Venta', -3, 39, 'F001-000005', 'Salida automatica por venta #25'),
(98, 9, '2026-05-27 12:42:00', 'Venta', -4, 36, 'F001-000005', 'Salida automatica por venta #25'),
(99, 7, '2026-06-04 08:18:00', 'Venta', -5, 49, 'B001-000021', 'Salida automatica por venta #26'),
(100, 12, '2026-06-04 08:18:00', 'Venta', -1, 41, 'B001-000021', 'Salida automatica por venta #26'),
(101, 9, '2026-06-04 08:18:00', 'Venta', -1, 35, 'B001-000021', 'Salida automatica por venta #26'),
(102, 11, '2026-06-04 08:18:00', 'Venta', -5, 53, 'B001-000021', 'Salida automatica por venta #26'),
(103, 17, '2026-06-09 21:05:00', 'Venta', -4, 43, 'B001-000022', 'Salida automatica por venta #27'),
(104, 18, '2026-06-09 21:05:00', 'Venta', -2, 46, 'B001-000022', 'Salida automatica por venta #27'),
(105, 5, '2026-06-15 08:12:00', 'Venta', -4, 45, 'B001-000023', 'Salida automatica por venta #28'),
(106, 19, '2026-06-15 08:12:00', 'Venta', -3, 23, 'B001-000023', 'Salida automatica por venta #28'),
(107, 13, '2026-06-15 08:12:00', 'Venta', -5, 46, 'B001-000023', 'Salida automatica por venta #28'),
(108, 2, '2026-06-15 08:12:00', 'Venta', -4, 45, 'B001-000023', 'Salida automatica por venta #28'),
(109, 19, '2026-06-21 17:55:00', 'Venta', -4, 19, 'B001-000024', 'Salida automatica por venta #29'),
(110, 8, '2026-06-21 17:55:00', 'Venta', -2, 41, 'B001-000024', 'Salida automatica por venta #29'),
(111, 4, '2026-06-21 17:55:00', 'Venta', -3, 54, 'B001-000024', 'Salida automatica por venta #29'),
(112, 5, '2026-06-21 17:55:00', 'Venta', -1, 44, 'B001-000024', 'Salida automatica por venta #29'),
(113, 10, '2026-06-27 09:25:00', 'Venta', -3, 22, 'F001-000006', 'Salida automatica por venta #30'),
(114, 5, '2026-06-27 09:25:00', 'Venta', -6, 38, 'F001-000006', 'Salida automatica por venta #30'),
(115, 10, '2026-07-04 08:55:00', 'Venta', -4, 18, 'B001-000025', 'Salida automatica por venta #31'),
(116, 8, '2026-07-04 08:55:00', 'Venta', -3, 38, 'B001-000025', 'Salida automatica por venta #31'),
(117, 11, '2026-07-04 08:55:00', 'Venta', -5, 48, 'B001-000025', 'Salida automatica por venta #31'),
(118, 24, '2026-07-09 21:25:00', 'Venta', -2, 19, 'B001-000026', 'Salida automatica por venta #32'),
(119, 7, '2026-07-09 21:25:00', 'Venta', -2, 47, 'B001-000026', 'Salida automatica por venta #32'),
(120, 10, '2026-07-09 21:25:00', 'Venta', -5, 13, 'B001-000026', 'Salida automatica por venta #32'),
(121, 4, '2026-07-09 21:25:00', 'Venta', -6, 48, 'B001-000026', 'Salida automatica por venta #32'),
(122, 24, '2026-07-15 10:55:00', 'Venta', -1, 18, 'B001-000027', 'Salida automatica por venta #33'),
(123, 6, '2026-07-15 10:55:00', 'Venta', -6, 32, 'B001-000027', 'Salida automatica por venta #33'),
(124, 19, '2026-07-21 17:18:00', 'Venta', -5, 14, 'B001-000028', 'Salida automatica por venta #34'),
(125, 23, '2026-07-21 17:18:00', 'Venta', -3, 36, 'B001-000028', 'Salida automatica por venta #34'),
(126, 12, '2026-07-27 11:50:00', 'Venta', -6, 35, 'F001-000007', 'Salida automatica por venta #35'),
(127, 9, '2026-07-27 11:50:00', 'Venta', -4, 31, 'F001-000007', 'Salida automatica por venta #35'),
(128, 6, '2026-07-27 11:50:00', 'Venta', -6, 26, 'F001-000007', 'Salida automatica por venta #35'),
(129, 7, '2026-08-04 10:50:00', 'Venta', -2, 45, 'B001-000029', 'Salida automatica por venta #36'),
(130, 17, '2026-08-04 10:50:00', 'Venta', -6, 37, 'B001-000029', 'Salida automatica por venta #36'),
(131, 17, '2026-08-09 18:55:00', 'Venta', -2, 35, 'B001-000030', 'Salida automatica por venta #37'),
(132, 2, '2026-08-09 18:55:00', 'Venta', -1, 44, 'B001-000030', 'Salida automatica por venta #37'),
(133, 6, '2026-08-15 08:42:00', 'Venta', -2, 24, 'B001-000031', 'Salida automatica por venta #38'),
(134, 15, '2026-08-15 08:42:00', 'Venta', -6, 33, 'B001-000031', 'Salida automatica por venta #38'),
(135, 2, '2026-08-15 08:42:00', 'Venta', -1, 43, 'B001-000031', 'Salida automatica por venta #38'),
(136, 14, '2026-08-21 18:05:00', 'Venta', -3, 38, 'B001-000032', 'Salida automatica por venta #39'),
(137, 19, '2026-08-21 18:05:00', 'Venta', -5, 9, 'B001-000032', 'Salida automatica por venta #39'),
(138, 3, '2026-08-21 18:05:00', 'Venta', -2, 38, 'B001-000032', 'Salida automatica por venta #39'),
(139, 16, '2026-08-21 18:05:00', 'Venta', -4, 35, 'B001-000032', 'Salida automatica por venta #39'),
(140, 11, '2026-08-27 10:42:00', 'Venta', -2, 46, 'F001-000008', 'Salida automatica por venta #40'),
(141, 14, '2026-08-27 10:42:00', 'Venta', -2, 36, 'F001-000008', 'Salida automatica por venta #40'),
(142, 3, '2026-09-04 11:05:00', 'Venta', -3, 35, 'B001-000033', 'Salida automatica por venta #41'),
(143, 19, '2026-09-04 11:05:00', 'Venta', -2, 7, 'B001-000033', 'Salida automatica por venta #41'),
(144, 21, '2026-09-04 11:05:00', 'Venta', -1, 41, 'B001-000033', 'Salida automatica por venta #41'),
(145, 12, '2026-09-04 11:05:00', 'Venta', -2, 33, 'B001-000033', 'Salida automatica por venta #41'),
(146, 15, '2026-09-09 20:25:00', 'Venta', -3, 30, 'B001-000034', 'Salida automatica por venta #42'),
(147, 11, '2026-09-09 20:25:00', 'Venta', -3, 43, 'B001-000034', 'Salida automatica por venta #42'),
(148, 15, '2026-09-15 09:42:00', 'Venta', -1, 29, 'B001-000035', 'Salida automatica por venta #43'),
(149, 17, '2026-09-15 09:42:00', 'Venta', -1, 34, 'B001-000035', 'Salida automatica por venta #43'),
(150, 3, '2026-09-15 09:42:00', 'Venta', -2, 33, 'B001-000035', 'Salida automatica por venta #43'),
(151, 13, '2026-09-21 21:55:00', 'Venta', -5, 41, 'B001-000036', 'Salida automatica por venta #44'),
(152, 4, '2026-09-21 21:55:00', 'Venta', -3, 45, 'B001-000036', 'Salida automatica por venta #44'),
(153, 6, '2026-09-27 12:18:00', 'Venta', -2, 22, 'F001-000009', 'Salida automatica por venta #45'),
(154, 15, '2026-09-27 12:18:00', 'Venta', -2, 27, 'F001-000009', 'Salida automatica por venta #45'),
(155, 4, '2026-09-27 12:18:00', 'Venta', -1, 44, 'F001-000009', 'Salida automatica por venta #45'),
(156, 21, '2026-10-04 10:34:00', 'Venta', -3, 38, 'B001-000037', 'Salida automatica por venta #46'),
(157, 9, '2026-10-04 10:34:00', 'Venta', -6, 25, 'B001-000037', 'Salida automatica por venta #46'),
(158, 4, '2026-10-09 18:55:00', 'Venta', -3, 41, 'B001-000038', 'Salida automatica por venta #47'),
(159, 6, '2026-10-09 18:55:00', 'Venta', -6, 16, 'B001-000038', 'Salida automatica por venta #47'),
(160, 5, '2026-10-15 09:12:00', 'Venta', -6, 32, 'B001-000039', 'Salida automatica por venta #48'),
(161, 17, '2026-10-15 09:12:00', 'Venta', -1, 33, 'B001-000039', 'Salida automatica por venta #48'),
(162, 14, '2026-10-21 17:50:00', 'Venta', -6, 30, 'B001-000040', 'Salida automatica por venta #49'),
(163, 16, '2026-10-21 17:50:00', 'Venta', -5, 30, 'B001-000040', 'Salida automatica por venta #49'),
(164, 6, '2026-10-21 17:50:00', 'Venta', -6, 10, 'B001-000040', 'Salida automatica por venta #49'),
(165, 14, '2026-10-27 08:42:00', 'Venta', -2, 28, 'F001-000010', 'Salida automatica por venta #50'),
(166, 1, '2026-10-27 08:42:00', 'Venta', -6, 33, 'F001-000010', 'Salida automatica por venta #50'),
(167, 8, '2026-10-27 08:42:00', 'Venta', -4, 34, 'F001-000010', 'Salida automatica por venta #50'),
(168, 10, '2026-11-04 08:42:00', 'Venta', -6, 7, 'B001-000041', 'Salida automatica por venta #51'),
(169, 18, '2026-11-04 08:42:00', 'Venta', -6, 40, 'B001-000041', 'Salida automatica por venta #51'),
(170, 19, '2026-11-09 14:05:00', 'Compra', 24, 31, 'OC-2026-1119', 'Reposicion programada de almacen'),
(171, 19, '2026-11-09 17:05:00', 'Venta', -5, 26, 'B001-000042', 'Salida automatica por venta #52'),
(172, 8, '2026-11-09 17:05:00', 'Venta', -1, 33, 'B001-000042', 'Salida automatica por venta #52'),
(173, 6, '2026-11-09 17:05:00', 'Venta', -6, 4, 'B001-000042', 'Salida automatica por venta #52'),
(174, 20, '2026-11-09 17:05:00', 'Venta', -6, 55, 'B001-000042', 'Salida automatica por venta #52'),
(175, 17, '2026-11-15 09:42:00', 'Venta', -5, 28, 'B001-000043', 'Salida automatica por venta #53'),
(176, 18, '2026-11-15 09:42:00', 'Venta', -6, 34, 'B001-000043', 'Salida automatica por venta #53'),
(177, 12, '2026-11-15 09:42:00', 'Venta', -6, 27, 'B001-000043', 'Salida automatica por venta #53'),
(178, 23, '2026-11-21 20:12:00', 'Venta', -4, 32, 'B001-000044', 'Salida automatica por venta #54'),
(179, 9, '2026-11-21 20:12:00', 'Venta', -4, 21, 'B001-000044', 'Salida automatica por venta #54'),
(180, 11, '2026-11-21 20:12:00', 'Venta', -3, 40, 'B001-000044', 'Salida automatica por venta #54'),
(181, 15, '2026-11-27 10:05:00', 'Venta', -1, 26, 'F001-000011', 'Salida automatica por venta #55'),
(182, 24, '2026-11-27 10:05:00', 'Venta', -3, 15, 'F001-000011', 'Salida automatica por venta #55'),
(183, 16, '2026-11-27 10:05:00', 'Venta', -4, 26, 'F001-000011', 'Salida automatica por venta #55'),
(184, 20, '2026-12-02 12:55:00', 'Venta', -2, 53, 'B001-000045', 'Salida automatica por venta #56'),
(185, 23, '2026-12-02 12:55:00', 'Venta', -2, 30, 'B001-000045', 'Salida automatica por venta #56'),
(186, 22, '2026-12-02 12:55:00', 'Venta', -4, 38, 'B001-000045', 'Salida automatica por venta #56'),
(187, 19, '2026-12-05 18:25:00', 'Venta', -3, 23, 'B001-000046', 'Salida automatica por venta #57'),
(188, 24, '2026-12-05 18:25:00', 'Venta', -2, 13, 'B001-000046', 'Salida automatica por venta #57'),
(189, 23, '2026-12-05 18:25:00', 'Venta', -1, 29, 'B001-000046', 'Salida automatica por venta #57'),
(190, 1, '2026-12-05 18:25:00', 'Venta', -4, 29, 'B001-000046', 'Salida automatica por venta #57'),
(191, 13, '2026-12-07 08:05:00', 'Venta', -5, 36, 'B001-000047', 'Salida automatica por venta #58'),
(192, 7, '2026-12-07 08:05:00', 'Venta', -6, 39, 'B001-000047', 'Salida automatica por venta #58'),
(193, 11, '2026-12-09 17:42:00', 'Venta', -1, 39, 'B001-000048', 'Salida automatica por venta #59'),
(194, 2, '2026-12-09 17:42:00', 'Venta', -3, 40, 'B001-000048', 'Salida automatica por venta #59'),
(195, 24, '2026-12-09 17:42:00', 'Venta', -3, 10, 'B001-000048', 'Salida automatica por venta #59'),
(196, 19, '2026-12-09 17:42:00', 'Venta', -3, 20, 'B001-000048', 'Salida automatica por venta #59'),
(197, 11, '2026-12-11 09:50:00', 'Venta', -2, 37, 'F001-000012', 'Salida automatica por venta #60'),
(198, 14, '2026-12-11 09:50:00', 'Venta', -1, 27, 'F001-000012', 'Salida automatica por venta #60'),
(199, 8, '2026-12-11 09:50:00', 'Venta', -6, 27, 'F001-000012', 'Salida automatica por venta #60'),
(200, 21, '2026-12-11 09:50:00', 'Venta', -1, 37, 'F001-000012', 'Salida automatica por venta #60'),
(201, 1, '2026-12-11 10:30:00', 'Ajuste', -22, 7, 'AJU-2026-01', 'Alta rotacion semanal - stock critico'),
(202, 3, '2026-12-11 10:30:00', 'Venta', -27, 6, 'AJU-2026-03', 'Demanda alta por temporada de verano'),
(203, 4, '2026-12-11 10:30:00', 'Venta', -33, 8, 'AJU-2026-04', 'Pedido mayorista en mostrador'),
(204, 6, '2026-12-11 10:30:00', 'Merma', 1, 5, 'AJU-2026-06', 'Bolsas danadas en manipulacion de almacen'),
(205, 11, '2026-12-11 10:30:00', 'Venta', -28, 9, 'AJU-2026-11', 'Alta rotacion fin de semana'),
(206, 19, '2026-12-11 10:30:00', 'Merma', -14, 6, 'AJU-2026-19', 'Retiro de lote proximo a vencer');

-- 9. Despachos y entregas
INSERT INTO despachos (id_despacho, codigo_despacho, id_venta, id_comprobante, modalidad, destinatario, telefono_contacto, direccion_entrega, distrito, repartidor, estado, fecha_creacion, fecha_programada, fecha_entrega, tiempo_entrega_min, observaciones) VALUES
(1, 'DSP-2026-0001', 2, 2, 'DELIVERY_LOCAL', 'Jose Luis Torres Salazar', '976543210', 'Av. Belaunde Oeste 389, Comas', 'Comas', 'Kevin Rios (Moto 02)', 'ENTREGADO', '2026-01-09 19:42:00', '2026-01-09 20:27:00', '2026-01-09 20:26:00', 44, 'Pedido empaquetado con boleta adjunta'),
(2, 'DSP-2026-0002', 5, 5, 'DELIVERY_LOCAL', 'Catering Eventos Norte E.I.R.L.', '993214567', 'Av. Micaela Bastidas 812, Comas', 'Comas', 'Marco Diaz (A pie - Zona)', 'ENTREGADO', '2026-01-27 12:34:00', '2026-01-27 13:19:00', '2026-01-27 13:05:00', 31, 'Pedido empaquetado con boleta adjunta'),
(3, 'DSP-2026-0003', 7, 7, 'DELIVERY_LOCAL', 'Jose Luis Torres Salazar', '976543210', 'Av. Belaunde Oeste 389, Comas', 'Comas', 'Luis Paredes (Moto 01)', 'ENTREGADO', '2026-02-09 19:50:00', '2026-02-09 20:35:00', '2026-02-09 20:14:00', 24, 'Pedido empaquetado con boleta adjunta'),
(4, 'DSP-2026-0004', 10, 10, 'DELIVERY_LOCAL', 'Restaurante El Sabor Norteno S.A.C.', '998765432', 'Av. Universitaria 4610, Comas', 'Comas', 'Kevin Rios (Moto 02)', 'ENTREGADO', '2026-02-27 12:05:00', '2026-02-27 12:50:00', '2026-02-27 12:46:00', 41, 'Pedido empaquetado con boleta adjunta'),
(5, 'DSP-2026-0005', 12, 12, 'DELIVERY_LOCAL', 'Jose Luis Torres Salazar', '976543210', 'Av. Belaunde Oeste 389, Comas', 'Comas', 'Marco Diaz (A pie - Zona)', 'ENTREGADO', '2026-03-09 21:34:00', '2026-03-09 22:19:00', '2026-03-09 22:04:00', 30, 'Pedido empaquetado con boleta adjunta'),
(6, 'DSP-2026-0006', 15, 15, 'DELIVERY_LOCAL', 'Catering Eventos Norte E.I.R.L.', '993214567', 'Av. Micaela Bastidas 812, Comas', 'Comas', 'Luis Paredes (Moto 01)', 'ENTREGADO', '2026-03-27 12:42:00', '2026-03-27 13:27:00', '2026-03-27 13:27:00', 45, 'Pedido empaquetado con boleta adjunta'),
(7, 'DSP-2026-0007', 17, 17, 'DELIVERY_LOCAL', 'Jose Luis Torres Salazar', '976543210', 'Av. Belaunde Oeste 389, Comas', 'Comas', 'Kevin Rios (Moto 02)', 'ENTREGADO', '2026-04-09 21:25:00', '2026-04-09 22:10:00', '2026-04-09 22:13:00', 48, 'Pedido empaquetado con boleta adjunta'),
(8, 'DSP-2026-0008', 20, 20, 'DELIVERY_LOCAL', 'Restaurante El Sabor Norteno S.A.C.', '998765432', 'Av. Universitaria 4610, Comas', 'Comas', 'Marco Diaz (A pie - Zona)', 'ENTREGADO', '2026-04-27 11:25:00', '2026-04-27 12:10:00', '2026-04-27 12:03:00', 38, 'Pedido empaquetado con boleta adjunta'),
(9, 'DSP-2026-0009', 22, 22, 'DELIVERY_LOCAL', 'Jose Luis Torres Salazar', '976543210', 'Av. Belaunde Oeste 389, Comas', 'Comas', 'Luis Paredes (Moto 01)', 'ENTREGADO', '2026-05-09 18:18:00', '2026-05-09 19:03:00', '2026-05-09 18:56:00', 38, 'Pedido empaquetado con boleta adjunta'),
(10, 'DSP-2026-0010', 25, 25, 'DELIVERY_LOCAL', 'Catering Eventos Norte E.I.R.L.', '993214567', 'Av. Micaela Bastidas 812, Comas', 'Comas', 'Kevin Rios (Moto 02)', 'ENTREGADO', '2026-05-27 12:42:00', '2026-05-27 13:27:00', '2026-05-27 13:05:00', 23, 'Pedido empaquetado con boleta adjunta'),
(11, 'DSP-2026-0011', 27, 27, 'DELIVERY_LOCAL', 'Jose Luis Torres Salazar', '976543210', 'Av. Belaunde Oeste 389, Comas', 'Comas', 'Marco Diaz (A pie - Zona)', 'ENTREGADO', '2026-06-09 21:05:00', '2026-06-09 21:50:00', '2026-06-09 21:37:00', 32, 'Pedido empaquetado con boleta adjunta'),
(12, 'DSP-2026-0012', 30, 30, 'DELIVERY_LOCAL', 'Restaurante El Sabor Norteno S.A.C.', '998765432', 'Av. Universitaria 4610, Comas', 'Comas', 'Luis Paredes (Moto 01)', 'ENTREGADO', '2026-06-27 09:25:00', '2026-06-27 10:10:00', '2026-06-27 10:02:00', 37, 'Pedido empaquetado con boleta adjunta'),
(13, 'DSP-2026-0013', 32, 32, 'DELIVERY_LOCAL', 'Jose Luis Torres Salazar', '976543210', 'Av. Belaunde Oeste 389, Comas', 'Comas', 'Kevin Rios (Moto 02)', 'ENTREGADO', '2026-07-09 21:25:00', '2026-07-09 22:10:00', '2026-07-09 22:13:00', 48, 'Pedido empaquetado con boleta adjunta'),
(14, 'DSP-2026-0014', 35, 35, 'DELIVERY_LOCAL', 'Catering Eventos Norte E.I.R.L.', '993214567', 'Av. Micaela Bastidas 812, Comas', 'Comas', 'Marco Diaz (A pie - Zona)', 'ENTREGADO', '2026-07-27 11:50:00', '2026-07-27 12:35:00', '2026-07-27 12:20:00', 30, 'Pedido empaquetado con boleta adjunta'),
(15, 'DSP-2026-0015', 37, 37, 'DELIVERY_LOCAL', 'Jose Luis Torres Salazar', '976543210', 'Av. Belaunde Oeste 389, Comas', 'Comas', 'Luis Paredes (Moto 01)', 'ENTREGADO', '2026-08-09 18:55:00', '2026-08-09 19:40:00', '2026-08-09 19:36:00', 41, 'Pedido empaquetado con boleta adjunta'),
(16, 'DSP-2026-0016', 40, 40, 'DELIVERY_LOCAL', 'Restaurante El Sabor Norteno S.A.C.', '998765432', 'Av. Universitaria 4610, Comas', 'Comas', 'Kevin Rios (Moto 02)', 'ENTREGADO', '2026-08-27 10:42:00', '2026-08-27 11:27:00', '2026-08-27 11:04:00', 22, 'Pedido empaquetado con boleta adjunta'),
(17, 'DSP-2026-0017', 42, 42, 'DELIVERY_LOCAL', 'Jose Luis Torres Salazar', '976543210', 'Av. Belaunde Oeste 389, Comas', 'Comas', 'Marco Diaz (A pie - Zona)', 'ENTREGADO', '2026-09-09 20:25:00', '2026-09-09 21:10:00', '2026-09-09 21:03:00', 38, 'Pedido empaquetado con boleta adjunta'),
(18, 'DSP-2026-0018', 45, 45, 'DELIVERY_LOCAL', 'Catering Eventos Norte E.I.R.L.', '993214567', 'Av. Micaela Bastidas 812, Comas', 'Comas', 'Luis Paredes (Moto 01)', 'ENTREGADO', '2026-09-27 12:18:00', '2026-09-27 13:03:00', '2026-09-27 12:42:00', 24, 'Pedido empaquetado con boleta adjunta'),
(19, 'DSP-2026-0019', 47, 47, 'DELIVERY_LOCAL', 'Jose Luis Torres Salazar', '976543210', 'Av. Belaunde Oeste 389, Comas', 'Comas', 'Kevin Rios (Moto 02)', 'ENTREGADO', '2026-10-09 18:55:00', '2026-10-09 19:40:00', '2026-10-09 19:24:00', 29, 'Pedido empaquetado con boleta adjunta'),
(20, 'DSP-2026-0020', 50, 50, 'DELIVERY_LOCAL', 'Restaurante El Sabor Norteno S.A.C.', '998765432', 'Av. Universitaria 4610, Comas', 'Comas', 'Marco Diaz (A pie - Zona)', 'ENTREGADO', '2026-10-27 08:42:00', '2026-10-27 09:27:00', '2026-10-27 09:26:00', 44, 'Pedido empaquetado con boleta adjunta'),
(21, 'DSP-2026-0021', 52, 52, 'DELIVERY_LOCAL', 'Jose Luis Torres Salazar', '976543210', 'Av. Belaunde Oeste 389, Comas', 'Comas', 'Luis Paredes (Moto 01)', 'ENTREGADO', '2026-11-09 17:05:00', '2026-11-09 17:50:00', '2026-11-09 17:50:00', 45, 'Pedido empaquetado con boleta adjunta'),
(22, 'DSP-2026-0022', 55, 55, 'DELIVERY_LOCAL', 'Catering Eventos Norte E.I.R.L.', '993214567', 'Av. Micaela Bastidas 812, Comas', 'Comas', 'Kevin Rios (Moto 02)', 'ENTREGADO', '2026-11-27 10:05:00', '2026-11-27 10:50:00', '2026-11-27 10:39:00', 34, 'Pedido empaquetado con boleta adjunta'),
(23, 'DSP-2026-0023', 57, 57, 'DELIVERY_LOCAL', 'Jose Luis Torres Salazar', '976543210', 'Av. Belaunde Oeste 389, Comas', 'Comas', 'Marco Diaz (A pie - Zona)', 'ENTREGADO', '2026-12-05 18:25:00', '2026-12-05 19:10:00', '2026-12-05 19:05:00', 40, 'Pedido empaquetado con boleta adjunta'),
(24, 'DSP-2026-0024', 58, 58, 'RECOJO_TIENDA', 'Cliente Varios', '987000111', 'Mostrador - Av. Universitaria 4520, Comas', 'Comas', 'Luis Paredes (Moto 01)', 'EN_CAMINO', '2026-12-07 08:05:00', '2026-12-07 08:50:00', NULL, NULL, 'Pedido empaquetado con boleta adjunta'),
(25, 'DSP-2026-0025', 59, 59, 'DELIVERY_LOCAL', 'Rosa Angelica Huaman Flores', '945678912', 'Ca. Las Palmeras 142, Urb. San Agustin, Comas', 'Comas', 'Kevin Rios (Moto 02)', 'EN_PREPARACION', '2026-12-09 17:42:00', '2026-12-09 18:27:00', NULL, NULL, 'Pedido empaquetado con boleta adjunta'),
(26, 'DSP-2026-0026', 60, 60, 'DELIVERY_LOCAL', 'Restaurante El Sabor Norteno S.A.C.', '998765432', 'Av. Universitaria 4610, Comas', 'Comas', NULL, 'PENDIENTE', '2026-12-11 09:50:00', '2026-12-11 10:35:00', NULL, NULL, 'Pendiente de armado en almacen');

-- 10. Ordenes de reposicion
INSERT INTO ordenes_reposicion (id_orden, codigo_orden, id_producto, id_proveedor, cantidad_solicitada, costo_unitario_est, costo_total_est, estado, fecha_solicitud, fecha_recepcion, observacion) VALUES
(1, 'OC-2026-0091', 1, 1, 25, 17.20, 430.00, 'PENDIENTE', '2026-12-11 11:00:00', NULL, 'Reposicion urgente por stock critico de Arroz 5kg'),
(2, 'OC-2026-0092', 3, 2, 30, 3.80, 114.00, 'APROBADA', '2026-12-11 11:15:00', NULL, 'Aprobada por gerencia para entrega manana'),
(3, 'OC-2026-0093', 6, 3, 20, 6.90, 138.00, 'PENDIENTE', '2026-12-11 11:30:00', NULL, 'Reemplazo por merma de detergente'),
(4, 'OC-2026-0088', 5, 1, 30, 3.30, 99.00, 'RECIBIDA', '2026-12-04 09:00:00', '2026-12-05 15:20:00', 'Ingresado conforme en almacen');

-- Consultas de verificacion
SELECT COUNT(*) AS total_productos FROM productos;
SELECT COUNT(*) AS total_ventas FROM ventas;
SELECT COUNT(*) AS total_comprobantes FROM comprobantes;
SELECT COUNT(*) AS total_despachos FROM despachos;
SELECT ROUND(SUM(cantidad * precio_unitario), 2) AS ventas_totales_soles FROM detalle_ventas;


-- ============================================================================
-- VISTAS ANALÍTICAS PARA MICROSOFT POWER BI DESKTOP
-- Minimarket "La Esquina del Ahorro S.A.C."
-- ============================================================================

USE bd_minimarket_esquina;

-- 1. Vista consolidada de hechos de ventas + comprobante
CREATE OR REPLACE VIEW vw_fact_ventas AS
SELECT
  dv.id_detalle_venta,
  v.id_venta,
  v.fecha_venta,
  DATE(v.fecha_venta) AS fecha_dia,
  YEAR(v.fecha_venta) AS anio,
  MONTH(v.fecha_venta) AS mes,
  v.turno,
  v.metodo_pago,
  COALESCE(c.tipo_comprobante, 'SIN_COMPROBANTE') AS tipo_comprobante,
  CONCAT(COALESCE(c.serie, ''), '-', COALESCE(c.correlativo, '')) AS numero_comprobante,
  p.id_producto,
  p.sku,
  p.nombre_producto,
  cat.nombre_categoria,
  prov.razon_social AS proveedor,
  dv.cantidad,
  dv.precio_unitario,
  dv.costo_unitario,
  ROUND(dv.cantidad * dv.precio_unitario, 2) AS ingreso_linea,
  ROUND(dv.cantidad * dv.costo_unitario, 2) AS costo_linea,
  ROUND((dv.cantidad * dv.precio_unitario) - (dv.cantidad * dv.costo_unitario), 2) AS margen_bruto_linea
FROM detalle_ventas dv
INNER JOIN ventas v ON dv.id_venta = v.id_venta
INNER JOIN productos p ON dv.id_producto = p.id_producto
INNER JOIN categorias cat ON p.id_categoria = cat.id_categoria
INNER JOIN proveedores prov ON p.id_proveedor = prov.id_proveedor
LEFT JOIN comprobantes c ON c.id_venta = v.id_venta;

-- 2. Vista de estado actual de inventario y semáforo de reposición
CREATE OR REPLACE VIEW vw_estado_inventario AS
SELECT
  p.id_producto,
  p.sku,
  p.nombre_producto,
  cat.nombre_categoria,
  prov.razon_social AS proveedor,
  p.precio_venta,
  p.costo_unitario,
  p.stock_minimo,
  COALESCE(ult.stock_actual, 0) AS stock_actual,
  ROUND(COALESCE(ult.stock_actual, 0) * p.costo_unitario, 2) AS valor_inventario_costo,
  CASE
    WHEN COALESCE(ult.stock_actual, 0) <= p.stock_minimo THEN 'Critico - Reponer'
    WHEN COALESCE(ult.stock_actual, 0) <= CEIL(p.stock_minimo * 1.35) THEN 'Alerta - Proximo a minimo'
    ELSE 'Optimo'
  END AS estado_stock,
  GREATEST(0, (p.stock_minimo * 2) - COALESCE(ult.stock_actual, 0)) AS cantidad_sugerida_compra
FROM productos p
INNER JOIN categorias cat ON p.id_categoria = cat.id_categoria
INNER JOIN proveedores prov ON p.id_proveedor = prov.id_proveedor
LEFT JOIN (
  SELECT m1.id_producto, m1.stock_actual
  FROM movimientos_inventario m1
  INNER JOIN (
    SELECT id_producto, MAX(id_movimiento) AS max_id
    FROM movimientos_inventario
    GROUP BY id_producto
  ) m2 ON m1.id_producto = m2.id_producto AND m1.id_movimiento = m2.max_id
) ult ON ult.id_producto = p.id_producto;

-- 3. Vista de comprobantes emitidos (Boletas / Facturas)
CREATE OR REPLACE VIEW vw_kpis_comprobantes AS
SELECT
  c.id_comprobante,
  c.tipo_comprobante,
  CONCAT(c.serie, '-', c.correlativo) AS numero_comprobante,
  c.fecha_emision,
  DATE(c.fecha_emision) AS fecha_dia,
  v.metodo_pago,
  v.turno,
  COALESCE(cl.nombre_razon_social, 'Cliente Varios') AS cliente,
  COALESCE(cl.numero_documento, '00000000') AS documento_cliente,
  c.subtotal,
  c.igv,
  c.total,
  c.estado
FROM comprobantes c
INNER JOIN ventas v ON c.id_venta = v.id_venta
LEFT JOIN clientes cl ON c.id_cliente = cl.id_cliente;

-- 4. Vista operativa de despachos y cumplimiento OTIF
CREATE OR REPLACE VIEW vw_kpis_despachos AS
SELECT
  d.id_despacho,
  d.codigo_despacho,
  d.id_venta,
  CONCAT(c.serie, '-', c.correlativo) AS numero_comprobante,
  d.modalidad,
  d.destinatario,
  d.direccion_entrega,
  d.distrito,
  COALESCE(d.repartidor, 'Sin asignar') AS repartidor,
  d.estado,
  d.fecha_creacion,
  d.fecha_programada,
  d.fecha_entrega,
  d.tiempo_entrega_min,
  c.total AS monto_pedido,
  CASE
    WHEN d.estado = 'ENTREGADO' AND (d.fecha_programada IS NULL OR d.fecha_entrega <= d.fecha_programada) THEN 1
    ELSE 0
  END AS entregado_a_tiempo
FROM despachos d
LEFT JOIN comprobantes c ON c.id_comprobante = d.id_comprobante;
