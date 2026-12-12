const assert = require('assert');
const { createServer } = require('./server');

async function run() {
  const server = createServer();
  await new Promise((resolve) => server.listen(0, resolve));
  const { port } = server.address();
  const base = `http://127.0.0.1:${port}`;

  const req = async (path, opts = {}) => {
    const res = await fetch(`${base}${path}`, {
      headers: { 'Content-Type': 'application/json' },
      ...opts,
    });
    const text = await res.text();
    let json = null;
    try { json = JSON.parse(text); } catch {}
    return { status: res.status, json, text };
  };

  try {
    // 1. Health & clean reset
    let r = await req('/api/demo/reset', { method: 'POST' });
    assert.strictEqual(r.status, 200);

    // 2. Dashboard BI + RLS (Gerencia vs Almacen)
    const dashGer = await req('/api/dashboard?rol=GERENCIA');
    assert.strictEqual(dashGer.status, 200);
    assert.ok(dashGer.json.kpis.ventas_totales > 4000, 'Ventas totales semilla esperadas > 4000');
    assert.ok(dashGer.json.kpis.margen_bruto > 0, 'Gerencia debe ver margen bruto');

    const dashAlm = await req('/api/dashboard?rol=ALMACEN');
    assert.strictEqual(dashAlm.status, 200);
    assert.strictEqual(dashAlm.json.kpis.margen_bruto, null, 'Almacen NO debe ver margen bruto (RNF-03)');
    assert.strictEqual(dashAlm.json.kpis.costo_total, null, 'Almacen NO debe ver costo total (RNF-03)');

    // 3. Consultar stock inicial de SKU-002 (id=2)
    const invBefore = await req('/api/inventario?rol=GERENCIA');
    const prod2Before = invBefore.json.find((p) => p.id_producto === 2);
    assert.ok(prod2Before && prod2Before.stock_actual >= 2);

    // 4. Registrar Venta POS + Boleta + Despacho Delivery
    const ventaRes = await req('/api/ventas', {
      method: 'POST',
      body: JSON.stringify({
        items: [{ id_producto: 2, cantidad: 2 }],
        turno: 'Tarde/Noche',
        metodo_pago: 'Yape',
        tipo_comprobante: 'BOLETA',
        cliente: { id_cliente: 2 },
        requiere_despacho: true,
        despacho: {
          modalidad: 'DELIVERY_LOCAL',
          direccion_entrega: 'Av. Universitaria 4700, Comas',
          repartidor: 'Luis Paredes (Moto 01)',
        },
      }),
    });
    assert.strictEqual(ventaRes.status, 201, `Error al crear venta: ${ventaRes.text}`);
    assert.ok(ventaRes.json.numero_comprobante.startsWith('B001-'));
    assert.strictEqual(
      Number((ventaRes.json.subtotal + ventaRes.json.igv).toFixed(2)),
      ventaRes.json.total,
      'Cuadratura exacta subtotal + IGV = total'
    );
    assert.ok(ventaRes.json.despacho && ventaRes.json.despacho.codigo_despacho.startsWith('DSP-2026-'));

    // 5. Verificar descuento automatico en inventario
    const invAfter = await req('/api/inventario?rol=GERENCIA');
    const prod2After = invAfter.json.find((p) => p.id_producto === 2);
    assert.strictEqual(prod2After.stock_actual, prod2Before.stock_actual - 2, 'Stock debe descontarse automaticamente');

    // 6. Avanzar flujo de Despacho hasta ENTREGADO
    const despId = ventaRes.json.despacho.id_despacho;
    for (const est of ['EN_PREPARACION', 'EN_CAMINO', 'ENTREGADO']) {
      const u = await req(`/api/despachos/${despId}`, { method: 'PATCH', body: JSON.stringify({ estado: est }) });
      assert.strictEqual(u.status, 200);
      assert.strictEqual(u.json.estado, est);
    }

    // 7. Orden de reposicion y recepcion automatica en Kardex
    const prod1Before = invAfter.json.find((p) => p.id_producto === 1);
    const ord = await req('/api/inventario/ordenes', {
      method: 'POST',
      body: JSON.stringify({ id_producto: 1, cantidad_solicitada: 15 }),
    });
    assert.strictEqual(ord.status, 201);
    const rec = await req(`/api/inventario/ordenes/${ord.json.id_orden}`, {
      method: 'PATCH',
      body: JSON.stringify({ estado: 'RECIBIDA' }),
    });
    assert.strictEqual(rec.status, 200);
    const invRec = await req('/api/inventario?rol=GERENCIA');
    const prod1After = invRec.json.find((p) => p.id_producto === 1);
    assert.strictEqual(prod1After.stock_actual, prod1Before.stock_actual + 15, 'Recepcion debe sumar stock al Kardex');

    // 8. Anular comprobante y verificar devolucion de stock
    const an = await req(`/api/comprobantes/${ventaRes.json.id_comprobante}/anular`, {
      method: 'POST',
      body: JSON.stringify({ motivo: 'Prueba automatizada' }),
    });
    assert.strictEqual(an.status, 200);
    const invFinal = await req('/api/inventario?rol=GERENCIA');
    const prod2Final = invFinal.json.find((p) => p.id_producto === 2);
    assert.strictEqual(prod2Final.stock_actual, prod2Before.stock_actual, 'Anulacion debe devolver stock al Kardex');

    // 9. Exportaciones CSV para Power BI
    for (const ds of ['ventas', 'inventario', 'comprobantes', 'despachos']) {
      const exp = await req(`/api/export/${ds}`);
      assert.strictEqual(exp.status, 200);
      assert.ok(exp.text.split('\n').length > 5, `CSV ${ds} debe tener filas`);
    }

    // 10. Restaurar estado limpio de demostracion
    await req('/api/demo/reset', { method: 'POST' });

    console.log('ALL SMOKE TESTS PASSED (9/9): BI, RLS, POS/Boletas, IGV, Kardex, Reposicion, Despachos, Anulacion y Exportacion CSV.');
  } finally {
    server.close();
  }
}

run().catch((err) => {
  console.error('TEST FAILED:', err);
  process.exit(1);
});
