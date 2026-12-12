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
