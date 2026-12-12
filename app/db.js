const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const { DatabaseSync } = require('node:sqlite');

const DATA_DIR = path.join(__dirname, 'data');
const DB_PATH = path.join(DATA_DIR, 'minimarket.db');
const SEED_PATH = path.join(DATA_DIR, 'seed.json');

let db;

function nowLima() {
  const d = new Date();
  const pad = (n) => String(n).padStart(2, '0');
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`;
}

function initDb(forceReset = false) {
  fs.mkdirSync(DATA_DIR, { recursive: true });
  if (!db) {
    db = new DatabaseSync(DB_PATH);
    db.exec('PRAGMA foreign_keys = ON;');
  }

  db.exec(`
    CREATE TABLE IF NOT EXISTS categorias (
      id_categoria INTEGER PRIMARY KEY AUTOINCREMENT,
      nombre_categoria TEXT NOT NULL UNIQUE
    );

    CREATE TABLE IF NOT EXISTS proveedores (
      id_proveedor INTEGER PRIMARY KEY AUTOINCREMENT,
      razon_social TEXT NOT NULL,
      ruc TEXT NOT NULL UNIQUE,
      telefono TEXT,
      correo TEXT
    );

    CREATE TABLE IF NOT EXISTS productos (
      id_producto INTEGER PRIMARY KEY AUTOINCREMENT,
      sku TEXT NOT NULL UNIQUE,
      nombre_producto TEXT NOT NULL,
      id_categoria INTEGER NOT NULL REFERENCES categorias(id_categoria),
      id_proveedor INTEGER NOT NULL REFERENCES proveedores(id_proveedor),
      precio_venta REAL NOT NULL,
      costo_unitario REAL NOT NULL,
      stock_minimo INTEGER NOT NULL DEFAULT 10,
      unidad_medida TEXT NOT NULL DEFAULT 'UND',
      activo INTEGER NOT NULL DEFAULT 1
    );

    CREATE TABLE IF NOT EXISTS clientes (
      id_cliente INTEGER PRIMARY KEY AUTOINCREMENT,
      tipo_documento TEXT NOT NULL DEFAULT 'DNI',
      numero_documento TEXT NOT NULL UNIQUE,
      nombre_razon_social TEXT NOT NULL,
      direccion TEXT,
      telefono TEXT,
      fecha_registro TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS ventas (
      id_venta INTEGER PRIMARY KEY AUTOINCREMENT,
      fecha_venta TEXT NOT NULL,
      turno TEXT NOT NULL,
      metodo_pago TEXT NOT NULL,
      id_cliente INTEGER REFERENCES clientes(id_cliente),
      observaciones TEXT
    );

    CREATE TABLE IF NOT EXISTS detalle_ventas (
      id_detalle_venta INTEGER PRIMARY KEY AUTOINCREMENT,
      id_venta INTEGER NOT NULL REFERENCES ventas(id_venta) ON DELETE CASCADE,
      id_producto INTEGER NOT NULL REFERENCES productos(id_producto),
      cantidad INTEGER NOT NULL,
      precio_unitario REAL NOT NULL,
      costo_unitario REAL NOT NULL
    );

    CREATE TABLE IF NOT EXISTS comprobantes (
      id_comprobante INTEGER PRIMARY KEY AUTOINCREMENT,
      id_venta INTEGER NOT NULL UNIQUE REFERENCES ventas(id_venta) ON DELETE CASCADE,
      id_cliente INTEGER REFERENCES clientes(id_cliente),
      tipo_comprobante TEXT NOT NULL DEFAULT 'BOLETA',
      serie TEXT NOT NULL,
      correlativo TEXT NOT NULL,
      fecha_emision TEXT NOT NULL,
      subtotal REAL NOT NULL,
      igv REAL NOT NULL,
      total REAL NOT NULL,
      estado TEXT NOT NULL DEFAULT 'EMITIDA',
      codigo_hash TEXT NOT NULL,
      UNIQUE(serie, correlativo)
    );

    CREATE TABLE IF NOT EXISTS movimientos_inventario (
      id_movimiento INTEGER PRIMARY KEY AUTOINCREMENT,
      id_producto INTEGER NOT NULL REFERENCES productos(id_producto),
      fecha_movimiento TEXT NOT NULL,
      tipo_movimiento TEXT NOT NULL,
      cantidad_mov INTEGER NOT NULL,
      stock_actual INTEGER NOT NULL,
      referencia TEXT,
      observacion TEXT
    );

    CREATE TABLE IF NOT EXISTS ordenes_reposicion (
      id_orden INTEGER PRIMARY KEY AUTOINCREMENT,
      codigo_orden TEXT NOT NULL UNIQUE,
      id_producto INTEGER NOT NULL REFERENCES productos(id_producto),
      id_proveedor INTEGER NOT NULL REFERENCES proveedores(id_proveedor),
      cantidad_solicitada INTEGER NOT NULL,
      costo_unitario_est REAL NOT NULL,
      costo_total_est REAL NOT NULL,
      estado TEXT NOT NULL DEFAULT 'PENDIENTE',
      fecha_solicitud TEXT NOT NULL,
      fecha_recepcion TEXT,
      observacion TEXT
    );

    CREATE TABLE IF NOT EXISTS despachos (
      id_despacho INTEGER PRIMARY KEY AUTOINCREMENT,
      codigo_despacho TEXT NOT NULL UNIQUE,
      id_venta INTEGER NOT NULL REFERENCES ventas(id_venta) ON DELETE CASCADE,
      id_comprobante INTEGER REFERENCES comprobantes(id_comprobante),
      modalidad TEXT NOT NULL DEFAULT 'DELIVERY_LOCAL',
      destinatario TEXT NOT NULL,
      telefono_contacto TEXT,
      direccion_entrega TEXT NOT NULL,
      distrito TEXT NOT NULL DEFAULT 'Comas',
      repartidor TEXT,
      estado TEXT NOT NULL DEFAULT 'PENDIENTE',
      fecha_creacion TEXT NOT NULL,
      fecha_programada TEXT,
      fecha_entrega TEXT,
      tiempo_entrega_min INTEGER,
      observaciones TEXT
    );
  `);

  if (forceReset) {
    db.exec(`
      PRAGMA foreign_keys = OFF;
      DELETE FROM despachos;
      DELETE FROM ordenes_reposicion;
      DELETE FROM movimientos_inventario;
      DELETE FROM comprobantes;
      DELETE FROM detalle_ventas;
      DELETE FROM ventas;
      DELETE FROM clientes;
      DELETE FROM productos;
      DELETE FROM proveedores;
      DELETE FROM categorias;
      DELETE FROM sqlite_sequence;
      PRAGMA foreign_keys = ON;
    `);
  }

  const countCat = db.prepare('SELECT COUNT(*) AS c FROM categorias').get().c;
  if (countCat === 0 && fs.existsSync(SEED_PATH)) {
    seedFromJson();
  }
  return db;
}

function seedFromJson() {
  const seed = JSON.parse(fs.readFileSync(SEED_PATH, 'utf-8'));
  db.exec('BEGIN TRANSACTION;');
  try {
    const insCat = db.prepare('INSERT INTO categorias (id_categoria, nombre_categoria) VALUES (?, ?)');
    for (const r of seed.categorias) insCat.run(r.id_categoria, r.nombre_categoria);

    const insProv = db.prepare('INSERT INTO proveedores (id_proveedor, razon_social, ruc, telefono, correo) VALUES (?, ?, ?, ?, ?)');
    for (const r of seed.proveedores) insProv.run(r.id_proveedor, r.razon_social, r.ruc, r.telefono, r.correo);

    const insProd = db.prepare('INSERT INTO productos (id_producto, sku, nombre_producto, id_categoria, id_proveedor, precio_venta, costo_unitario, stock_minimo, unidad_medida, activo) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)');
    for (const r of seed.productos) insProd.run(r.id_producto, r.sku, r.nombre_producto, r.id_categoria, r.id_proveedor, r.precio_venta, r.costo_unitario, r.stock_minimo, r.unidad_medida, r.activo);

    const insCli = db.prepare('INSERT INTO clientes (id_cliente, tipo_documento, numero_documento, nombre_razon_social, direccion, telefono) VALUES (?, ?, ?, ?, ?, ?)');
    for (const r of seed.clientes) insCli.run(r.id_cliente, r.tipo_documento, r.numero_documento, r.nombre_razon_social, r.direccion, r.telefono);

    const insVen = db.prepare('INSERT INTO ventas (id_venta, fecha_venta, turno, metodo_pago, id_cliente, observaciones) VALUES (?, ?, ?, ?, ?, ?)');
    for (const r of seed.ventas) insVen.run(r.id_venta, r.fecha_venta, r.turno, r.metodo_pago, r.id_cliente, r.observaciones);

    const insDet = db.prepare('INSERT INTO detalle_ventas (id_detalle_venta, id_venta, id_producto, cantidad, precio_unitario, costo_unitario) VALUES (?, ?, ?, ?, ?, ?)');
    for (const r of seed.detalle_ventas) insDet.run(r.id_detalle_venta, r.id_venta, r.id_producto, r.cantidad, r.precio_unitario, r.costo_unitario);

    const insComp = db.prepare('INSERT INTO comprobantes (id_comprobante, id_venta, id_cliente, tipo_comprobante, serie, correlativo, fecha_emision, subtotal, igv, total, estado, codigo_hash) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)');
    for (const r of seed.comprobantes) insComp.run(r.id_comprobante, r.id_venta, r.id_cliente, r.tipo_comprobante, r.serie, r.correlativo, r.fecha_emision, r.subtotal, r.igv, r.total, r.estado, r.codigo_hash);

    const insMov = db.prepare('INSERT INTO movimientos_inventario (id_movimiento, id_producto, fecha_movimiento, tipo_movimiento, cantidad_mov, stock_actual, referencia, observacion) VALUES (?, ?, ?, ?, ?, ?, ?, ?)');
    for (const r of seed.movimientos_inventario) insMov.run(r.id_movimiento, r.id_producto, r.fecha_movimiento, r.tipo_movimiento, r.cantidad_mov, r.stock_actual, r.referencia, r.observacion);

    const insDesp = db.prepare('INSERT INTO despachos (id_despacho, codigo_despacho, id_venta, id_comprobante, modalidad, destinatario, telefono_contacto, direccion_entrega, distrito, repartidor, estado, fecha_creacion, fecha_programada, fecha_entrega, tiempo_entrega_min, observaciones) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)');
    for (const r of seed.despachos) insDesp.run(r.id_despacho, r.codigo_despacho, r.id_venta, r.id_comprobante, r.modalidad, r.destinatario, r.telefono_contacto, r.direccion_entrega, r.distrito, r.repartidor, r.estado, r.fecha_creacion, r.fecha_programada, r.fecha_entrega, r.tiempo_entrega_min, r.observaciones);

    const insOrd = db.prepare('INSERT INTO ordenes_reposicion (id_orden, codigo_orden, id_producto, id_proveedor, cantidad_solicitada, costo_unitario_est, costo_total_est, estado, fecha_solicitud, fecha_recepcion, observacion) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)');
    for (const r of seed.ordenes_reposicion) insOrd.run(r.id_orden, r.codigo_orden, r.id_producto, r.id_proveedor, r.cantidad_solicitada, r.costo_unitario_est, r.costo_total_est, r.estado, r.fecha_solicitud, r.fecha_recepcion, r.observacion);

    db.exec('COMMIT;');
  } catch (err) {
    db.exec('ROLLBACK;');
    throw err;
  }
}

function getStockActualProducto(id_producto) {
  const row = db.prepare(`
    SELECT stock_actual FROM movimientos_inventario
    WHERE id_producto = ?
    ORDER BY id_movimiento DESC LIMIT 1
  `).get(id_producto);
  return row ? Number(row.stock_actual) : 0;
}

function getCatalogos() {
  return {
    categorias: db.prepare('SELECT * FROM categorias ORDER BY nombre_categoria').all(),
    proveedores: db.prepare('SELECT * FROM proveedores ORDER BY razon_social').all(),
    clientes: db.prepare('SELECT * FROM clientes ORDER BY id_cliente').all(),
    repartidores: ['Luis Paredes (Moto 01)', 'Kevin Rios (Moto 02)', 'Marco Diaz (A pie - Zona)', 'Recojo en Mostrador'],
  };
}

function getInventario(rol = 'GERENCIA') {
  const rows = db.prepare(`
    SELECT
      p.id_producto, p.sku, p.nombre_producto, p.id_categoria, p.id_proveedor,
      cat.nombre_categoria, prov.razon_social AS proveedor, prov.telefono AS proveedor_telefono,
      p.precio_venta, p.costo_unitario, p.stock_minimo, p.unidad_medida, p.activo,
      COALESCE((
        SELECT m.stock_actual FROM movimientos_inventario m
        WHERE m.id_producto = p.id_producto
        ORDER BY m.id_movimiento DESC LIMIT 1
      ), 0) AS stock_actual,
      COALESCE((
        SELECT SUM(dv.cantidad) FROM detalle_ventas dv
        INNER JOIN ventas v ON v.id_venta = dv.id_venta
        LEFT JOIN comprobantes c ON c.id_venta = v.id_venta
        WHERE dv.id_producto = p.id_producto AND COALESCE(c.estado, 'EMITIDA') = 'EMITIDA'
      ), 0) AS unidades_vendidas
    FROM productos p
    INNER JOIN categorias cat ON cat.id_categoria = p.id_categoria
    INNER JOIN proveedores prov ON prov.id_proveedor = p.id_proveedor
    WHERE p.activo = 1
    ORDER BY p.id_producto
  `).all();

  const ocultarCostos = rol !== 'GERENCIA';
  return rows.map((r) => {
    const stock = Number(r.stock_actual);
    const min = Number(r.stock_minimo);
    let estado_stock = 'Optimo';
    if (stock <= min) estado_stock = 'Critico - Reponer';
    else if (stock <= Math.ceil(min * 1.35)) estado_stock = 'Alerta';

    const cantidad_sugerida = Math.max(0, min * 2 - stock);
    const valor_costo = Number((stock * r.costo_unitario).toFixed(2));
    const margen_unit = Number((r.precio_venta - r.costo_unitario).toFixed(2));
    const margen_pct = r.precio_venta > 0 ? Number(((margen_unit / r.precio_venta) * 100).toFixed(1)) : 0;

    return {
      ...r,
      stock_actual: stock,
      estado_stock,
      cantidad_sugerida,
      costo_unitario: ocultarCostos ? null : r.costo_unitario,
      valor_inventario_costo: ocultarCostos ? null : valor_costo,
      margen_unitario: ocultarCostos ? null : margen_unit,
      margen_pct: ocultarCostos ? null : margen_pct,
    };
  });
}

function getKardex(id_producto = null, limit = 120) {
  if (id_producto) {
    return db.prepare(`
      SELECT m.*, p.sku, p.nombre_producto, cat.nombre_categoria
      FROM movimientos_inventario m
      INNER JOIN productos p ON p.id_producto = m.id_producto
      INNER JOIN categorias cat ON cat.id_categoria = p.id_categoria
      WHERE m.id_producto = ?
      ORDER BY m.id_movimiento DESC LIMIT ?
    `).all(Number(id_producto), Number(limit));
  }
  return db.prepare(`
    SELECT m.*, p.sku, p.nombre_producto, cat.nombre_categoria
    FROM movimientos_inventario m
    INNER JOIN productos p ON p.id_producto = m.id_producto
    INNER JOIN categorias cat ON cat.id_categoria = p.id_categoria
    ORDER BY m.id_movimiento DESC LIMIT ?
  `).all(Number(limit));
}

function crearProducto(payload) {
  const { sku, nombre_producto, id_categoria, id_proveedor, precio_venta, costo_unitario, stock_minimo, unidad_medida, stock_inicial } = payload;
  if (!sku || !nombre_producto) throw new Error('SKU y nombre del producto son obligatorios');
  const pv = Number(precio_venta);
  const cu = Number(costo_unitario);
  const smin = Math.max(0, Number(stock_minimo || 10));
  const sini = Math.max(0, Number(stock_inicial || 0));
  if (!(pv > 0) || cu < 0) throw new Error('Precio de venta y costo deben ser valores validos');

  db.exec('BEGIN TRANSACTION;');
  try {
    const info = db.prepare(`
      INSERT INTO productos (sku, nombre_producto, id_categoria, id_proveedor, precio_venta, costo_unitario, stock_minimo, unidad_medida)
      VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    `).run(sku.trim().toUpperCase(), nombre_producto.trim(), Number(id_categoria), Number(id_proveedor), pv, cu, smin, (unidad_medida || 'UND').toUpperCase());

    const newId = Number(info.lastInsertRowid);
    db.prepare(`
      INSERT INTO movimientos_inventario (id_producto, fecha_movimiento, tipo_movimiento, cantidad_mov, stock_actual, referencia, observacion)
      VALUES (?, ?, 'Compra', ?, ?, ?, 'Alta de nuevo producto en catalogo')
    `).run(newId, nowLima(), sini, sini, `ALTA-${sku.trim().toUpperCase()}`);

    db.exec('COMMIT;');
    return { id_producto: newId, sku: sku.trim().toUpperCase() };
  } catch (err) {
    db.exec('ROLLBACK;');
    throw err;
  }
}

function registrarMovimientoInventario(payload) {
  const { id_producto, tipo_movimiento, cantidad, referencia, observacion } = payload;
  const pid = Number(id_producto);
  const qtyAbs = Math.abs(Number(cantidad));
  if (!pid || !qtyAbs) throw new Error('Producto y cantidad mayor a 0 son obligatorios');

  const tiposEntrada = ['Compra', 'Devolucion', 'Ajuste (+)'];
  const tiposSalida = ['Merma', 'Ajuste (-)', 'Venta'];
  let delta;
  let tipoNorm = tipo_movimiento;
  if (tiposEntrada.includes(tipo_movimiento)) {
    delta = qtyAbs;
    if (tipo_movimiento === 'Ajuste (+)') tipoNorm = 'Ajuste';
  } else if (tiposSalida.includes(tipo_movimiento)) {
    delta = -qtyAbs;
    if (tipo_movimiento === 'Ajuste (-)') tipoNorm = 'Ajuste';
  } else {
    throw new Error('Tipo de movimiento no valido');
  }

  const stockPrevio = getStockActualProducto(pid);
  const nuevoStock = stockPrevio + delta;
  if (nuevoStock < 0) {
    throw new Error(`Stock insuficiente: disponible ${stockPrevio}, intento de salida ${qtyAbs}`);
  }

  const info = db.prepare(`
    INSERT INTO movimientos_inventario (id_producto, fecha_movimiento, tipo_movimiento, cantidad_mov, stock_actual, referencia, observacion)
    VALUES (?, ?, ?, ?, ?, ?, ?)
  `).run(pid, nowLima(), tipoNorm, delta, nuevoStock, referencia || `MOV-${Date.now().toString().slice(-6)}`, observacion || 'Movimiento manual de almacen');

  return { id_movimiento: Number(info.lastInsertRowid), id_producto: pid, stock_anterior: stockPrevio, stock_actual: nuevoStock };
}

function getOrdenesReposicion() {
  return db.prepare(`
    SELECT o.*, p.sku, p.nombre_producto, prov.razon_social AS proveedor, prov.telefono AS proveedor_telefono
    FROM ordenes_reposicion o
    INNER JOIN productos p ON p.id_producto = o.id_producto
    INNER JOIN proveedores prov ON prov.id_proveedor = o.id_proveedor
    ORDER BY o.id_orden DESC
  `).all();
}

function crearOrdenReposicion(payload) {
  const pid = Number(payload.id_producto);
  const prod = db.prepare('SELECT * FROM productos WHERE id_producto = ?').get(pid);
  if (!prod) throw new Error('Producto no encontrado');
  const cantidad = Math.max(1, Number(payload.cantidad_solicitada || prod.stock_minimo * 2));
  const seq = db.prepare('SELECT COALESCE(MAX(id_orden), 0) + 1 AS n FROM ordenes_reposicion').get().n;
  const codigo = `OC-2026-${String(seq + 90).padStart(4, '0')}`;
  const costoTotal = Number((cantidad * prod.costo_unitario).toFixed(2));

  const info = db.prepare(`
    INSERT INTO ordenes_reposicion (codigo_orden, id_producto, id_proveedor, cantidad_solicitada, costo_unitario_est, costo_total_est, estado, fecha_solicitud, observacion)
    VALUES (?, ?, ?, ?, ?, ?, 'PENDIENTE', ?, ?)
  `).run(codigo, pid, prod.id_proveedor, cantidad, prod.costo_unitario, costoTotal, nowLima(), payload.observacion || 'Reposicion generada desde alerta de stock');

  return { id_orden: Number(info.lastInsertRowid), codigo_orden: codigo };
}

function actualizarEstadoOrden(id_orden, nuevoEstado) {
  const ord = db.prepare('SELECT * FROM ordenes_reposicion WHERE id_orden = ?').get(Number(id_orden));
  if (!ord) throw new Error('Orden de reposicion no encontrada');
  if (!['PENDIENTE', 'APROBADA', 'RECIBIDA', 'CANCELADA'].includes(nuevoEstado)) {
    throw new Error('Estado de orden invalido');
  }

  db.exec('BEGIN TRANSACTION;');
  try {
    const fechaRec = nuevoEstado === 'RECIBIDA' ? nowLima() : ord.fecha_recepcion;
    db.prepare('UPDATE ordenes_reposicion SET estado = ?, fecha_recepcion = ? WHERE id_orden = ?')
      .run(nuevoEstado, fechaRec, ord.id_orden);

    if (nuevoEstado === 'RECIBIDA' && ord.estado !== 'RECIBIDA') {
      const stockPrev = getStockActualProducto(ord.id_producto);
      const stockNuevo = stockPrev + Number(ord.cantidad_solicitada);
      db.prepare(`
        INSERT INTO movimientos_inventario (id_producto, fecha_movimiento, tipo_movimiento, cantidad_mov, stock_actual, referencia, observacion)
        VALUES (?, ?, 'Compra', ?, ?, ?, ?)
      `).run(ord.id_producto, nowLima(), ord.cantidad_solicitada, stockNuevo, ord.codigo_orden, `Ingreso automatico por recepcion de ${ord.codigo_orden}`);
    }
    db.exec('COMMIT;');
    return { id_orden: ord.id_orden, estado: nuevoEstado };
  } catch (err) {
    db.exec('ROLLBACK;');
    throw err;
  }
}

function registrarVentaConBoleta(payload) {
  const { items, turno, metodo_pago, tipo_comprobante, cliente, requiere_despacho, despacho } = payload;
  if (!Array.isArray(items) || items.length === 0) {
    throw new Error('Debe agregar al menos un producto al carrito');
  }

  const tipoComp = ['BOLETA', 'FACTURA', 'NOTA_VENTA'].includes(tipo_comprobante) ? tipo_comprobante : 'BOLETA';
  const fechaAhora = nowLima();

  db.exec('BEGIN TRANSACTION;');
  try {
    // 1. Resolver o crear cliente
    let idCliente = 1;
    let clienteFinal = db.prepare('SELECT * FROM clientes WHERE id_cliente = 1').get();
    if (cliente && cliente.id_cliente) {
      const c = db.prepare('SELECT * FROM clientes WHERE id_cliente = ?').get(Number(cliente.id_cliente));
      if (c) {
        idCliente = c.id_cliente;
        clienteFinal = c;
      }
    } else if (cliente && cliente.numero_documento && cliente.nombre_razon_social) {
      const doc = String(cliente.numero_documento).trim();
      const existing = db.prepare('SELECT * FROM clientes WHERE numero_documento = ?').get(doc);
      if (existing) {
        idCliente = existing.id_cliente;
        clienteFinal = existing;
      } else {
        const tipoDoc = cliente.tipo_documento || (doc.length === 11 ? 'RUC' : 'DNI');
        const insC = db.prepare(`
          INSERT INTO clientes (tipo_documento, numero_documento, nombre_razon_social, direccion, telefono)
          VALUES (?, ?, ?, ?, ?)
        `).run(tipoDoc, doc, cliente.nombre_razon_social.trim(), cliente.direccion || 'Comas, Lima', cliente.telefono || '');
        idCliente = Number(insC.lastInsertRowid);
        clienteFinal = db.prepare('SELECT * FROM clientes WHERE id_cliente = ?').get(idCliente);
      }
    }

    if (tipoComp === 'FACTURA' && (!clienteFinal || clienteFinal.tipo_documento !== 'RUC')) {
      throw new Error('Para emitir FACTURA debe seleccionar o ingresar un cliente con RUC (11 digitos)');
    }

    // 2. Validar productos y stock
    const resolvedItems = [];
    let totalVenta = 0;
    for (const it of items) {
      const pid = Number(it.id_producto);
      const qty = Number(it.cantidad);
      if (!pid || !(qty > 0)) throw new Error('Cantidad invalida en el carrito');
      const prod = db.prepare('SELECT * FROM productos WHERE id_producto = ?').get(pid);
      if (!prod) throw new Error(`Producto #${pid} no existe`);
      const stockActual = getStockActualProducto(pid);
      if (stockActual < qty) {
        throw new Error(`Stock insuficiente para ${prod.nombre_producto} (disponible: ${stockActual}, solicitado: ${qty})`);
      }
      totalVenta = Number((totalVenta + qty * prod.precio_venta).toFixed(2));
      resolvedItems.push({ prod, qty, stockActual });
    }

    // 3. Insertar venta
    const turnoVal = turno || (new Date().getHours() < 14 ? 'Manana' : 'Tarde/Noche');
    const metodoVal = metodo_pago || 'Yape';
    const infoVenta = db.prepare(`
      INSERT INTO ventas (fecha_venta, turno, metodo_pago, id_cliente, observaciones)
      VALUES (?, ?, ?, ?, ?)
    `).run(fechaAhora, turnoVal, metodoVal, idCliente, payload.observaciones || 'Venta POS integrada');
    const idVenta = Number(infoVenta.lastInsertRowid);

    // 4. Insertar detalle de ventas
    const insDet = db.prepare(`
      INSERT INTO detalle_ventas (id_venta, id_producto, cantidad, precio_unitario, costo_unitario)
      VALUES (?, ?, ?, ?, ?)
    `);
    for (const item of resolvedItems) {
      insDet.run(idVenta, item.prod.id_producto, item.qty, item.prod.precio_venta, item.prod.costo_unitario);
    }

    // 5. Emitir comprobante (Boleta / Factura / Nota) con serie y correlativo secuencial
    const serie = tipoComp === 'FACTURA' ? 'F001' : tipoComp === 'NOTA_VENTA' ? 'NV01' : 'B001';
    const lastCorr = db.prepare('SELECT MAX(CAST(correlativo AS INTEGER)) AS m FROM comprobantes WHERE serie = ?').get(serie).m || 0;
    const correlativo = String(lastCorr + 1).padStart(6, '0');
    const numeroComprobante = `${serie}-${correlativo}`;
    const subtotal = Number((totalVenta / 1.18).toFixed(2));
    const igv = Number((totalVenta - subtotal).toFixed(2));
    const codigoHash = crypto.createHash('sha256').update(`${numeroComprobante}|${fechaAhora}|${totalVenta}`).digest('hex').slice(0, 32).toUpperCase();

    const infoComp = db.prepare(`
      INSERT INTO comprobantes (id_venta, id_cliente, tipo_comprobante, serie, correlativo, fecha_emision, subtotal, igv, total, estado, codigo_hash)
      VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'EMITIDA', ?)
    `).run(idVenta, idCliente, tipoComp, serie, correlativo, fechaAhora, subtotal, igv, totalVenta, codigoHash);
    const idComprobante = Number(infoComp.lastInsertRowid);

    // 6. Descontar stock automaticamente en Kardex
    const insMov = db.prepare(`
      INSERT INTO movimientos_inventario (id_producto, fecha_movimiento, tipo_movimiento, cantidad_mov, stock_actual, referencia, observacion)
      VALUES (?, ?, 'Venta', ?, ?, ?, ?)
    `);
    for (const item of resolvedItems) {
      const nuevoStock = item.stockActual - item.qty;
      insMov.run(item.prod.id_producto, fechaAhora, -item.qty, nuevoStock, numeroComprobante, `Salida automatica POS - ${numeroComprobante}`);
    }

    // 7. Generar orden de despacho si aplica
    let despachoCreado = null;
    if (requiere_despacho) {
      const nextDesp = (db.prepare('SELECT COALESCE(MAX(id_despacho), 0) AS m FROM despachos').get().m || 0) + 1;
      const codigoDesp = `DSP-2026-${String(nextDesp).padStart(4, '0')}`;
      const modalidad = despacho?.modalidad === 'RECOJO_TIENDA' ? 'RECOJO_TIENDA' : 'DELIVERY_LOCAL';
      const destinatario = (despacho?.destinatario || clienteFinal.nombre_razon_social || 'Cliente').trim();
      const direccion = (despacho?.direccion_entrega || clienteFinal.direccion || 'Mostrador - Av. Universitaria 4520, Comas').trim();
      const telefono = (despacho?.telefono_contacto || clienteFinal.telefono || '').trim();
      const repartidor = despacho?.repartidor || null;
      const prog = new Date(Date.now() + 45 * 60000);
      const pad = (n) => String(n).padStart(2, '0');
      const fechaProg = `${prog.getFullYear()}-${pad(prog.getMonth() + 1)}-${pad(prog.getDate())} ${pad(prog.getHours())}:${pad(prog.getMinutes())}:00`;

      const infoDesp = db.prepare(`
        INSERT INTO despachos (codigo_despacho, id_venta, id_comprobante, modalidad, destinatario, telefono_contacto, direccion_entrega, distrito, repartidor, estado, fecha_creacion, fecha_programada, observaciones)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'PENDIENTE', ?, ?, ?)
      `).run(codigoDesp, idVenta, idComprobante, modalidad, destinatario, telefono, direccion, despacho?.distrito || 'Comas', repartidor, fechaAhora, fechaProg, despacho?.observaciones || `Generado desde POS con ${numeroComprobante}`);

      despachoCreado = { id_despacho: Number(infoDesp.lastInsertRowid), codigo_despacho: codigoDesp, estado: 'PENDIENTE' };
    }

    db.exec('COMMIT;');
    return {
      id_venta: idVenta,
      id_comprobante: idComprobante,
      numero_comprobante: numeroComprobante,
      tipo_comprobante: tipoComp,
      subtotal,
      igv,
      total: totalVenta,
      despacho: despachoCreado,
      comprobante_completo: getComprobanteDetalle(idComprobante),
    };
  } catch (err) {
    db.exec('ROLLBACK;');
    throw err;
  }
}

function getComprobantes(filters = {}) {
  const clauses = ['1=1'];
  const params = [];
  if (filters.tipo && filters.tipo !== 'TODOS') {
    clauses.push('c.tipo_comprobante = ?');
    params.push(filters.tipo);
  }
  if (filters.estado && filters.estado !== 'TODOS') {
    clauses.push('c.estado = ?');
    params.push(filters.estado);
  }
  if (filters.q) {
    clauses.push(`(c.serie || '-' || c.correlativo LIKE ? OR cl.nombre_razon_social LIKE ? OR cl.numero_documento LIKE ?)`);
    const like = `%${filters.q}%`;
    params.push(like, like, like);
  }

  return db.prepare(`
    SELECT
      c.*,
      (c.serie || '-' || c.correlativo) AS numero_comprobante,
      v.turno, v.metodo_pago,
      COALESCE(cl.nombre_razon_social, 'Cliente Varios') AS cliente_nombre,
      COALESCE(cl.tipo_documento, 'SIN_DOC') AS cliente_tipo_doc,
      COALESCE(cl.numero_documento, '00000000') AS cliente_documento,
      COALESCE(cl.direccion, '') AS cliente_direccion,
      d.id_despacho, d.codigo_despacho, d.estado AS estado_despacho
    FROM comprobantes c
    INNER JOIN ventas v ON v.id_venta = c.id_venta
    LEFT JOIN clientes cl ON cl.id_cliente = c.id_cliente
    LEFT JOIN despachos d ON d.id_comprobante = c.id_comprobante
    WHERE ${clauses.join(' AND ')}
    ORDER BY c.id_comprobante DESC
  `).all(...params);
}

function getComprobanteDetalle(id_comprobante) {
  const header = db.prepare(`
    SELECT
      c.*,
      (c.serie || '-' || c.correlativo) AS numero_comprobante,
      v.fecha_venta, v.turno, v.metodo_pago, v.observaciones AS venta_obs,
      COALESCE(cl.nombre_razon_social, 'Cliente Varios') AS cliente_nombre,
      COALESCE(cl.tipo_documento, 'SIN_DOC') AS cliente_tipo_doc,
      COALESCE(cl.numero_documento, '00000000') AS cliente_documento,
      COALESCE(cl.direccion, 'Mostrador - Comas') AS cliente_direccion,
      COALESCE(cl.telefono, '') AS cliente_telefono,
      d.codigo_despacho, d.modalidad AS despacho_modalidad, d.estado AS despacho_estado, d.direccion_entrega
    FROM comprobantes c
    INNER JOIN ventas v ON v.id_venta = c.id_venta
    LEFT JOIN clientes cl ON cl.id_cliente = c.id_cliente
    LEFT JOIN despachos d ON d.id_comprobante = c.id_comprobante
    WHERE c.id_comprobante = ?
  `).get(Number(id_comprobante));

  if (!header) return null;

  const items = db.prepare(`
    SELECT dv.*, p.sku, p.nombre_producto, p.unidad_medida,
      ROUND(dv.cantidad * dv.precio_unitario, 2) AS importe
    FROM detalle_ventas dv
    INNER JOIN productos p ON p.id_producto = dv.id_producto
    WHERE dv.id_venta = ?
  `).all(header.id_venta);

  return {
    empresa: {
      razon_social: 'MINIMARKET LA ESQUINA DEL AHORRO S.A.C.',
      ruc: '20609845123',
      direccion: 'Av. Universitaria 4520, Urb. El Retablo, Comas - Lima',
      telefono: '(01) 536-4821 | WhatsApp: 987-654-321',
    },
    ...header,
    items,
  };
}

function anularComprobante(id_comprobante, motivo = 'Anulacion solicitada en caja') {
  const comp = db.prepare('SELECT * FROM comprobantes WHERE id_comprobante = ?').get(Number(id_comprobante));
  if (!comp) throw new Error('Comprobante no encontrado');
  if (comp.estado === 'ANULADA') throw new Error('El comprobante ya se encuentra anulado');

  const items = db.prepare('SELECT * FROM detalle_ventas WHERE id_venta = ?').all(comp.id_venta);
  const numComp = `${comp.serie}-${comp.correlativo}`;
  const fechaAhora = nowLima();

  db.exec('BEGIN TRANSACTION;');
  try {
    db.prepare("UPDATE comprobantes SET estado = 'ANULADA' WHERE id_comprobante = ?").run(comp.id_comprobante);
    const insMov = db.prepare(`
      INSERT INTO movimientos_inventario (id_producto, fecha_movimiento, tipo_movimiento, cantidad_mov, stock_actual, referencia, observacion)
      VALUES (?, ?, 'Devolucion', ?, ?, ?, ?)
    `);
    for (const it of items) {
      const stockPrev = getStockActualProducto(it.id_producto);
      insMov.run(it.id_producto, fechaAhora, it.cantidad, stockPrev + it.cantidad, numComp, `Reingreso por anulacion de ${numComp}: ${motivo}`);
    }
    db.prepare("UPDATE despachos SET estado = 'CANCELADO', observaciones = ? WHERE id_comprobante = ? AND estado != 'ENTREGADO'")
      .run(`Cancelado por anulacion de ${numComp}`, comp.id_comprobante);
    db.exec('COMMIT;');
    return { id_comprobante: comp.id_comprobante, estado: 'ANULADA' };
  } catch (err) {
    db.exec('ROLLBACK;');
    throw err;
  }
}

function getDespachos(filters = {}) {
  const clauses = ['1=1'];
  const params = [];
  if (filters.estado && filters.estado !== 'TODOS') {
    clauses.push('d.estado = ?');
    params.push(filters.estado);
  }
  if (filters.modalidad && filters.modalidad !== 'TODOS') {
    clauses.push('d.modalidad = ?');
    params.push(filters.modalidad);
  }
  return db.prepare(`
    SELECT
      d.*,
      (c.serie || '-' || c.correlativo) AS numero_comprobante,
      c.tipo_comprobante, c.total AS monto_pedido, c.estado AS estado_comprobante,
      v.metodo_pago, v.turno,
      (SELECT COUNT(*) FROM detalle_ventas dv WHERE dv.id_venta = d.id_venta) AS total_skus,
      (SELECT COALESCE(SUM(dv.cantidad), 0) FROM detalle_ventas dv WHERE dv.id_venta = d.id_venta) AS total_unidades
    FROM despachos d
    LEFT JOIN comprobantes c ON c.id_comprobante = d.id_comprobante
    INNER JOIN ventas v ON v.id_venta = d.id_venta
    WHERE ${clauses.join(' AND ')}
    ORDER BY d.id_despacho DESC
  `).all(...params);
}

function crearDespachoDesdeComprobante(payload) {
  const idComp = Number(payload.id_comprobante);
  const comp = db.prepare(`
    SELECT c.*, cl.nombre_razon_social, cl.direccion, cl.telefono
    FROM comprobantes c
    LEFT JOIN clientes cl ON cl.id_cliente = c.id_cliente
    WHERE c.id_comprobante = ?
  `).get(idComp);
  if (!comp) throw new Error('Comprobante no encontrado');
  if (comp.estado !== 'EMITIDA') throw new Error('No se puede despachar un comprobante anulado');

  const existe = db.prepare('SELECT id_despacho FROM despachos WHERE id_comprobante = ?').get(idComp);
  if (existe) throw new Error('Este comprobante ya tiene una orden de despacho registrada');

  const nextDesp = (db.prepare('SELECT COALESCE(MAX(id_despacho), 0) AS m FROM despachos').get().m || 0) + 1;
  const codigo = `DSP-2026-${String(nextDesp).padStart(4, '0')}`;
  const ahora = nowLima();
  const prog = new Date(Date.now() + 45 * 60000);
  const pad = (n) => String(n).padStart(2, '0');
  const fechaProg = `${prog.getFullYear()}-${pad(prog.getMonth() + 1)}-${pad(prog.getDate())} ${pad(prog.getHours())}:${pad(prog.getMinutes())}:00`;

  const info = db.prepare(`
    INSERT INTO despachos (codigo_despacho, id_venta, id_comprobante, modalidad, destinatario, telefono_contacto, direccion_entrega, distrito, repartidor, estado, fecha_creacion, fecha_programada, observaciones)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'PENDIENTE', ?, ?, ?)
  `).run(
    codigo,
    comp.id_venta,
    comp.id_comprobante,
    payload.modalidad || 'DELIVERY_LOCAL',
    payload.destinatario || comp.nombre_razon_social || 'Cliente',
    payload.telefono_contacto || comp.telefono || '',
    payload.direccion_entrega || comp.direccion || 'Comas, Lima',
    payload.distrito || 'Comas',
    payload.repartidor || null,
    ahora,
    fechaProg,
    payload.observaciones || `Despacho vinculado a ${comp.serie}-${comp.correlativo}`
  );
  return { id_despacho: Number(info.lastInsertRowid), codigo_despacho: codigo };
}

function actualizarDespacho(id_despacho, patch) {
  const desp = db.prepare('SELECT * FROM despachos WHERE id_despacho = ?').get(Number(id_despacho));
  if (!desp) throw new Error('Despacho no encontrado');

  const estadosValidos = ['PENDIENTE', 'EN_PREPARACION', 'EN_CAMINO', 'ENTREGADO', 'CANCELADO'];
  const nuevoEstado = patch.estado || desp.estado;
  if (!estadosValidos.includes(nuevoEstado)) throw new Error('Estado de despacho no valido');

  const repartidor = patch.repartidor !== undefined ? patch.repartidor : desp.repartidor;
  const observaciones = patch.observaciones !== undefined ? patch.observaciones : desp.observaciones;
  let fechaEntrega = desp.fecha_entrega;
  let tiempoMin = desp.tiempo_entrega_min;

  if (nuevoEstado === 'ENTREGADO' && desp.estado !== 'ENTREGADO') {
    fechaEntrega = nowLima();
    const diffMs = Math.max(60000, new Date(fechaEntrega.replace(' ', 'T')) - new Date(desp.fecha_creacion.replace(' ', 'T')));
    tiempoMin = Math.min(180, Math.max(12, Math.round(diffMs / 60000)));
  }

  db.prepare(`
    UPDATE despachos
    SET estado = ?, repartidor = ?, fecha_entrega = ?, tiempo_entrega_min = ?, observaciones = ?
    WHERE id_despacho = ?
  `).run(nuevoEstado, repartidor, fechaEntrega, tiempoMin, observaciones, desp.id_despacho);

  return db.prepare('SELECT * FROM despachos WHERE id_despacho = ?').get(desp.id_despacho);
}

function getDashboardData(filters = {}) {
  const rol = filters.rol || 'GERENCIA';
  const ocultarCostos = rol !== 'GERENCIA';

  const clauses = ["COALESCE(c.estado, 'EMITIDA') = 'EMITIDA'"];
  const params = [];

  if (filters.mes && filters.mes !== 'TODOS') {
    clauses.push("substr(v.fecha_venta, 1, 7) = ?");
    params.push(filters.mes);
  }
  if (filters.categoria && filters.categoria !== 'TODAS') {
    clauses.push('cat.nombre_categoria = ?');
    params.push(filters.categoria);
  }
  if (filters.turno && filters.turno !== 'TODOS') {
    clauses.push('v.turno = ?');
    params.push(filters.turno);
  }
  if (filters.metodo_pago && filters.metodo_pago !== 'TODOS') {
    clauses.push('v.metodo_pago = ?');
    params.push(filters.metodo_pago);
  }

  const where = clauses.join(' AND ');

  const kpiVentas = db.prepare(`
    SELECT
      ROUND(COALESCE(SUM(dv.cantidad * dv.precio_unitario), 0), 2) AS ventas_totales,
      ROUND(COALESCE(SUM(dv.cantidad * dv.costo_unitario), 0), 2) AS costo_total,
      COALESCE(SUM(dv.cantidad), 0) AS unidades_vendidas,
      COUNT(DISTINCT v.id_venta) AS total_transacciones
    FROM detalle_ventas dv
    INNER JOIN ventas v ON v.id_venta = dv.id_venta
    INNER JOIN productos p ON p.id_producto = dv.id_producto
    INNER JOIN categorias cat ON cat.id_categoria = p.id_categoria
    LEFT JOIN comprobantes c ON c.id_venta = v.id_venta
    WHERE ${where}
  `).get(...params);

  const margenBruto = Number((kpiVentas.ventas_totales - kpiVentas.costo_total).toFixed(2));
  const margenPct = kpiVentas.ventas_totales > 0 ? Number(((margenBruto / kpiVentas.ventas_totales) * 100).toFixed(1)) : 0;
  const ticketPromedio = kpiVentas.total_transacciones > 0 ? Number((kpiVentas.ventas_totales / kpiVentas.total_transacciones).toFixed(2)) : 0;

  const serieMensual = db.prepare(`
    SELECT
      substr(v.fecha_venta, 1, 7) AS mes,
      ROUND(SUM(dv.cantidad * dv.precio_unitario), 2) AS ventas,
      ROUND(SUM(dv.cantidad * (dv.precio_unitario - dv.costo_unitario)), 2) AS margen,
      COUNT(DISTINCT v.id_venta) AS transacciones
    FROM detalle_ventas dv
    INNER JOIN ventas v ON v.id_venta = dv.id_venta
    INNER JOIN productos p ON p.id_producto = dv.id_producto
    INNER JOIN categorias cat ON cat.id_categoria = p.id_categoria
    LEFT JOIN comprobantes c ON c.id_venta = v.id_venta
    WHERE ${where}
    GROUP BY substr(v.fecha_venta, 1, 7)
    ORDER BY mes
  `).all(...params).map((r) => ({ ...r, margen: ocultarCostos ? null : r.margen }));

  const porCategoria = db.prepare(`
    SELECT
      cat.nombre_categoria AS categoria,
      ROUND(SUM(dv.cantidad * dv.precio_unitario), 2) AS ventas,
      ROUND(SUM(dv.cantidad * (dv.precio_unitario - dv.costo_unitario)), 2) AS margen,
      SUM(dv.cantidad) AS unidades
    FROM detalle_ventas dv
    INNER JOIN ventas v ON v.id_venta = dv.id_venta
    INNER JOIN productos p ON p.id_producto = dv.id_producto
    INNER JOIN categorias cat ON cat.id_categoria = p.id_categoria
    LEFT JOIN comprobantes c ON c.id_venta = v.id_venta
    WHERE ${where}
    GROUP BY cat.nombre_categoria
    ORDER BY ventas DESC
  `).all(...params).map((r) => ({ ...r, margen: ocultarCostos ? null : r.margen }));

  const porMetodo = db.prepare(`
    SELECT
      v.metodo_pago,
      ROUND(SUM(dv.cantidad * dv.precio_unitario), 2) AS ventas,
      COUNT(DISTINCT v.id_venta) AS transacciones
    FROM detalle_ventas dv
    INNER JOIN ventas v ON v.id_venta = dv.id_venta
    INNER JOIN productos p ON p.id_producto = dv.id_producto
    INNER JOIN categorias cat ON cat.id_categoria = p.id_categoria
    LEFT JOIN comprobantes c ON c.id_venta = v.id_venta
    WHERE ${where}
    GROUP BY v.metodo_pago
    ORDER BY ventas DESC
  `).all(...params);

  const topProductos = db.prepare(`
    SELECT
      p.sku, p.nombre_producto, cat.nombre_categoria,
      SUM(dv.cantidad) AS unidades,
      ROUND(SUM(dv.cantidad * dv.precio_unitario), 2) AS ventas,
      ROUND(SUM(dv.cantidad * (dv.precio_unitario - dv.costo_unitario)), 2) AS margen
    FROM detalle_ventas dv
    INNER JOIN ventas v ON v.id_venta = dv.id_venta
    INNER JOIN productos p ON p.id_producto = dv.id_producto
    INNER JOIN categorias cat ON cat.id_categoria = p.id_categoria
    LEFT JOIN comprobantes c ON c.id_venta = v.id_venta
    WHERE ${where}
    GROUP BY p.id_producto
    ORDER BY ventas DESC LIMIT 8
  `).all(...params).map((r) => ({ ...r, margen: ocultarCostos ? null : r.margen }));

  const inv = getInventario(rol);
  const invResumen = {
    total_skus: inv.length,
    criticos: inv.filter((i) => i.estado_stock === 'Critico - Reponer').length,
    alerta: inv.filter((i) => i.estado_stock === 'Alerta').length,
    optimo: inv.filter((i) => i.estado_stock === 'Optimo').length,
    valorizacion_costo: ocultarCostos ? null : Number(inv.reduce((a, b) => a + (b.valor_inventario_costo || 0), 0).toFixed(2)),
    lista_criticos: inv.filter((i) => i.estado_stock === 'Critico - Reponer').slice(0, 8),
  };

  const compResumen = db.prepare(`
    SELECT
      COUNT(*) AS total_emitidos,
      SUM(CASE WHEN tipo_comprobante = 'BOLETA' THEN 1 ELSE 0 END) AS boletas,
      SUM(CASE WHEN tipo_comprobante = 'FACTURA' THEN 1 ELSE 0 END) AS facturas,
      ROUND(COALESCE(SUM(subtotal), 0), 2) AS subtotal_total,
      ROUND(COALESCE(SUM(igv), 0), 2) AS igv_total,
      ROUND(COALESCE(SUM(total), 0), 2) AS total_facturado
    FROM comprobantes
    WHERE estado = 'EMITIDA'
  `).get();

  const despResumen = db.prepare(`
    SELECT
      COUNT(*) AS total,
      SUM(CASE WHEN estado = 'PENDIENTE' THEN 1 ELSE 0 END) AS pendientes,
      SUM(CASE WHEN estado = 'EN_PREPARACION' THEN 1 ELSE 0 END) AS en_preparacion,
      SUM(CASE WHEN estado = 'EN_CAMINO' THEN 1 ELSE 0 END) AS en_camino,
      SUM(CASE WHEN estado = 'ENTREGADO' THEN 1 ELSE 0 END) AS entregados,
      SUM(CASE WHEN estado = 'CANCELADO' THEN 1 ELSE 0 END) AS cancelados,
      ROUND(COALESCE(AVG(CASE WHEN estado = 'ENTREGADO' THEN tiempo_entrega_min END), 0), 1) AS tiempo_promedio_min
    FROM despachos
  `).get();
  const activosOEntregados = (despResumen.total || 0) - (despResumen.cancelados || 0);
  despResumen.cumplimiento_pct = activosOEntregados > 0
    ? Number((((despResumen.entregados || 0) / activosOEntregados) * 100).toFixed(1))
    : 0;

  const mesesDisponibles = db.prepare(`
    SELECT DISTINCT substr(fecha_venta, 1, 7) AS mes FROM ventas ORDER BY mes DESC
  `).all().map((r) => r.mes);

  return {
    rol,
    ocultar_costos: ocultarCostos,
    meses_disponibles: mesesDisponibles,
    kpis: {
      ventas_totales: kpiVentas.ventas_totales,
      costo_total: ocultarCostos ? null : kpiVentas.costo_total,
      margen_bruto: ocultarCostos ? null : margenBruto,
      margen_pct: ocultarCostos ? null : margenPct,
      unidades_vendidas: kpiVentas.unidades_vendidas,
      total_transacciones: kpiVentas.total_transacciones,
      ticket_promedio: ticketPromedio,
    },
    inventario: invResumen,
    comprobantes: compResumen,
    despachos: despResumen,
    graficos: {
      serie_mensual: serieMensual,
      por_categoria: porCategoria,
      por_metodo: porMetodo,
      top_productos: topProductos,
    },
  };
}

function exportarCSV(dataset) {
  let rows = [];
  if (dataset === 'ventas') {
    rows = db.prepare(`
      SELECT dv.id_detalle_venta, v.id_venta, v.fecha_venta, v.turno, v.metodo_pago,
        c.tipo_comprobante, (c.serie || '-' || c.correlativo) AS numero_comprobante, c.estado AS estado_comprobante,
        p.sku, p.nombre_producto, cat.nombre_categoria, prov.razon_social AS proveedor,
        dv.cantidad, dv.precio_unitario, dv.costo_unitario,
        ROUND(dv.cantidad * dv.precio_unitario, 2) AS ingreso_linea,
        ROUND(dv.cantidad * dv.costo_unitario, 2) AS costo_linea
      FROM detalle_ventas dv
      INNER JOIN ventas v ON v.id_venta = dv.id_venta
      INNER JOIN productos p ON p.id_producto = dv.id_producto
      INNER JOIN categorias cat ON cat.id_categoria = p.id_categoria
      INNER JOIN proveedores prov ON prov.id_proveedor = p.id_proveedor
      LEFT JOIN comprobantes c ON c.id_venta = v.id_venta
      ORDER BY v.fecha_venta DESC
    `).all();
  } else if (dataset === 'inventario') {
    rows = getInventario('GERENCIA');
  } else if (dataset === 'comprobantes') {
    rows = getComprobantes({});
  } else if (dataset === 'despachos') {
    rows = getDespachos({});
  } else {
    throw new Error('Dataset no soportado');
  }

  if (rows.length === 0) return '';
  const headers = Object.keys(rows[0]);
  const esc = (v) => {
    const s = v === null || v === undefined ? '' : String(v);
    return /[",\n\r]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
  };
  return '\uFEFF' + [headers.join(','), ...rows.map((r) => headers.map((h) => esc(r[h])).join(','))].join('\r\n');
}

module.exports = {
  initDb,
  getCatalogos,
  getDashboardData,
  getInventario,
  getKardex,
  crearProducto,
  registrarMovimientoInventario,
  getOrdenesReposicion,
  crearOrdenReposicion,
  actualizarEstadoOrden,
  registrarVentaConBoleta,
  getComprobantes,
  getComprobanteDetalle,
  anularComprobante,
  getDespachos,
  crearDespachoDesdeComprobante,
  actualizarDespacho,
  exportarCSV,
};
