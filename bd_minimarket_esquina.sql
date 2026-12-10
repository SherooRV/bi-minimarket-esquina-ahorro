USE bd_minimarket_esquina;

-- 1. Categorías
INSERT INTO categorias (nombre_categoria) VALUES
('Abarrotes'),
('Bebidas'),
('Lacteos'),
('Limpieza');

-- 2. Proveedores
INSERT INTO proveedores (razon_social, ruc, telefono) VALUES
('Distribuidora Lima Norte S.A.C.', '20512345678', '987654321'),
('Comercializadora Andina E.I.R.L.', '20601122334', '945112233'),
('Insumos del Hogar S.A.', '20498877665', '991223344');

-- 3. Productos
INSERT INTO productos (sku, nombre_producto, id_categoria, id_proveedor, precio_venta, costo_unitario, stock_minimo) VALUES
('SKU-001', 'Arroz Superior Bolsa 5 kg', 1, 1, 21.50, 17.20, 12),
('SKU-002', 'Aceite Vegetal Botella 900 ml', 1, 1, 8.90, 6.80, 15),
('SKU-003', 'Gaseosa Sabor Naranja 1.5 L', 2, 2, 5.50, 3.80, 18),
('SKU-004', 'Agua Mineral Sin Gas 625 ml', 2, 2, 2.00, 1.10, 20),
('SKU-005', 'Leche Evaporada Tarro 400 g', 3, 1, 4.20, 3.30, 15),
('SKU-006', 'Detergente en Polvo Bolsa 800 g', 4, 3, 9.50, 6.90, 10);

-- 4. Ventas (julio a diciembre 2026)
INSERT INTO ventas (id_venta, fecha_venta, turno, metodo_pago) VALUES
(1,  '2026-10-05 09:20:00', 'Manana',      'Yape'),
(2,  '2026-10-05 18:45:00', 'Tarde/Noche', 'Efectivo'),
(3,  '2026-11-12 10:15:00', 'Manana',      'Plin'),
(4,  '2026-11-12 19:30:00', 'Tarde/Noche', 'Efectivo'),
(5,  '2026-12-03 11:05:00', 'Manana',      'Yape'),
(6,  '2026-12-03 20:10:00', 'Tarde/Noche', 'Tarjeta'),
(7,  '2026-07-08 09:40:00', 'Manana',      'Yape'),
(8,  '2026-07-08 19:15:00', 'Tarde/Noche', 'Efectivo'),
(9,  '2026-07-22 11:25:00', 'Manana',      'Plin'),
(10, '2026-07-22 20:05:00', 'Tarde/Noche', 'Yape'),
(11, '2026-08-06 08:50:00', 'Manana',      'Efectivo'),
(12, '2026-08-06 18:30:00', 'Tarde/Noche', 'Tarjeta'),
(13, '2026-08-19 10:45:00', 'Manana',      'Yape'),
(14, '2026-08-19 19:50:00', 'Tarde/Noche', 'Efectivo'),
(15, '2026-09-09 09:15:00', 'Manana',      'Plin'),
(16, '2026-09-09 18:55:00', 'Tarde/Noche', 'Yape'),
(17, '2026-09-24 11:30:00', 'Manana',      'Efectivo'),
(18, '2026-09-24 20:20:00', 'Tarde/Noche', 'Tarjeta'),
(19, '2026-10-18 10:05:00', 'Manana',      'Yape'),
(20, '2026-10-18 19:40:00', 'Tarde/Noche', 'Efectivo'),
(21, '2026-11-25 09:35:00', 'Manana',      'Plin'),
(22, '2026-11-25 20:15:00', 'Tarde/Noche', 'Yape'),
(23, '2026-12-06 10:50:00', 'Manana',      'Tarjeta'),
(24, '2026-12-06 19:25:00', 'Tarde/Noche', 'Efectivo');

-- 5. Detalle de ventas
INSERT INTO detalle_ventas (id_venta, id_producto, cantidad, precio_unitario, costo_unitario) VALUES
(1,  1, 2,  21.50, 17.20),
(1,  5, 6,   4.20,  3.30),
(2,  2, 4,   8.90,  6.80),
(2,  3, 5,   5.50,  3.80),
(3,  4, 10,  2.00,  1.10),
(3,  6, 2,   9.50,  6.90),
(4,  1, 3,  21.50, 17.20),
(4,  3, 6,   5.50,  3.80),
(5,  5, 8,   4.20,  3.30),
(5,  2, 3,   8.90,  6.80),
(6,  6, 4,   9.50,  6.90),
(6,  4, 12,  2.00,  1.10),
(7,  1, 3,  21.50, 17.20),
(7,  4, 8,   2.00,  1.10),
(8,  2, 5,   8.90,  6.80),
(8,  3, 6,   5.50,  3.80),
(9,  5, 10,  4.20,  3.30),
(9,  6, 2,   9.50,  6.90),
(10, 1, 2,  21.50, 17.20),
(10, 3, 7,   5.50,  3.80),
(11, 4, 15,  2.00,  1.10),
(11, 5, 7,   4.20,  3.30),
(12, 2, 6,   8.90,  6.80),
(12, 6, 3,   9.50,  6.90),
(13, 1, 4,  21.50, 17.20),
(13, 3, 8,   5.50,  3.80),
(14, 5, 9,   4.20,  3.30),
(14, 4, 10,  2.00,  1.10),
(15, 2, 5,   8.90,  6.80),
(15, 6, 4,   9.50,  6.90),
(16, 1, 3,  21.50, 17.20),
(16, 4, 14,  2.00,  1.10),
(17, 3, 9,   5.50,  3.80),
(17, 5, 8,   4.20,  3.30),
(18, 2, 4,   8.90,  6.80),
(18, 6, 3,   9.50,  6.90),
(19, 1, 3,  21.50, 17.20),
(19, 5, 7,   4.20,  3.30),
(20, 3, 6,   5.50,  3.80),
(20, 4, 12,  2.00,  1.10),
(21, 2, 5,   8.90,  6.80),
(21, 6, 2,   9.50,  6.90),
(22, 1, 4,  21.50, 17.20),
(22, 3, 8,   5.50,  3.80),
(23, 5, 10,  4.20,  3.30),
(23, 4, 16,  2.00,  1.10),
(24, 2, 6,   8.90,  6.80),
(24, 6, 3,   9.50,  6.90);

-- 6. Movimientos de inventario
INSERT INTO movimientos_inventario (id_producto, fecha_movimiento, tipo_movimiento, cantidad_mov, stock_actual) VALUES
(1, '2026-10-01', 'Compra', 30, 30),
(1, '2026-12-03', 'Venta',  -5, 25),
(2, '2026-10-01', 'Compra', 20, 20),
(2, '2026-12-03', 'Venta',  -7, 13),
(3, '2026-10-01', 'Compra', 25, 25),
(3, '2026-12-03', 'Venta', -11, 14),
(4, '2026-10-01', 'Compra', 40, 40),
(4, '2026-12-03', 'Venta', -22, 18),
(5, '2026-10-01', 'Compra', 25, 25),
(5, '2026-12-03', 'Venta', -14, 11),
(6, '2026-10-01', 'Compra', 15, 15),
(6, '2026-12-03', 'Venta',  -6,  9),
(1, '2026-12-06', 'Venta',  -7, 18),
(2, '2026-12-06', 'Compra', 10, 23),
(3, '2026-12-06', 'Venta',  -8,  6),
(4, '2026-12-06', 'Venta', -12,  6),
(5, '2026-12-06', 'Compra', 15, 26),
(6, '2026-12-06', 'Venta',  -3,  6);


SELECT COUNT(*) AS total_productos FROM productos;
SELECT COUNT(*) AS total_ventas FROM ventas;
SELECT SUM(cantidad * precio_unitario) AS ventas_totales_soles FROM detalle_ventas;