const state = {
  view: 'dashboard',
  rol: 'GERENCIA',
  catalogos: { categorias: [], proveedores: [], clientes: [], repartidores: [] },
  inventario: [],
  cart: [],
};

const PEN = (v) => (v === null || v === undefined ? '🔒 Restringido' : `S/ ${Number(v).toFixed(2)}`);

async function api(url, opts = {}) {
  const res = await fetch(url, {
    headers: { 'Content-Type': 'application/json' },
    ...opts,
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || 'Error de servidor');
  return data;
}

function showToast(msg, isError = false) {
  const el = document.getElementById('toast');
  el.textContent = msg;
  el.classList.toggle('error', isError);
  el.classList.remove('hidden');
  clearTimeout(showToast._t);
  showToast._t = setTimeout(() => el.classList.add('hidden'), 3400);
}

function openModal(id) { document.getElementById(id).classList.remove('hidden'); }
function closeModal(id) { document.getElementById(id).classList.add('hidden'); }

const VIEW_META = {
  dashboard: ['Dashboard BI Gerencial', 'Inteligencia de negocios conectada en tiempo real a ventas, inventario, boletas y despachos'],
  pos: ['Caja POS y Emisión de Boletas', 'Registro de ventas, emisión electrónica con IGV 18%, descuento automático de stock y despacho'],
  inventario: ['Gestión de Inventario y Kardex', 'Control de stock mínimo, trazabilidad de entradas/salidas/mermas y órdenes de reposición'],
  comprobantes: ['Boletas y Facturas Electrónicas', 'Historial tributario, vista imprimible SUNAT, vinculación a despachos y anulaciones'],
  despachos: ['Control de Despachos y Entregas', 'Seguimiento en tiempo real de pedidos Delivery Local y Recojo en Tienda'],
};

function switchView(view) {
  state.view = view;
  document.querySelectorAll('.nav-item').forEach((b) => b.classList.toggle('active', b.dataset.view === view));
  document.querySelectorAll('.view').forEach((s) => s.classList.toggle('active', s.id === `view-${view}`));
  document.getElementById('pageTitle').textContent = VIEW_META[view][0];
  document.getElementById('pageSubtitle').textContent = VIEW_META[view][1];
  loadCurrentView();
}

async function init() {
  state.catalogos = await api('/api/catalogos');
  populateCatalogSelects();

  document.querySelectorAll('.nav-item').forEach((btn) => {
    btn.addEventListener('click', () => switchView(btn.dataset.view));
  });

  document.getElementById('rolSelect').addEventListener('change', (e) => {
    state.rol = e.target.value;
    loadCurrentView();
    showToast(`Perfil cambiado a: ${e.target.options[e.target.selectedIndex].text}`);
  });

  document.getElementById('btnRefresh').addEventListener('click', () => {
    loadCurrentView();
    showToast('Datos actualizados en tiempo real');
  });

  // Dashboard filters
  ['fMes', 'fCategoria', 'fTurno', 'fMetodo'].forEach((id) => {
    document.getElementById(id).addEventListener('change', loadDashboard);
  });
  document.getElementById('btnLimpiarFiltros').addEventListener('click', () => {
    document.getElementById('fMes').value = 'TODOS';
    document.getElementById('fCategoria').value = 'TODAS';
    document.getElementById('fTurno').value = 'TODOS';
    document.getElementById('fMetodo').value = 'TODOS';
    loadDashboard();
  });

  // POS events
  document.getElementById('posBuscar').addEventListener('input', renderPosGrid);
  document.getElementById('btnVaciarCarrito').addEventListener('click', () => { state.cart = []; renderCart(); });
  document.getElementById('posReqDespacho').addEventListener('change', (e) => {
    document.getElementById('posDespachoFields').classList.toggle('hidden', !e.target.checked);
  });
  document.getElementById('posCliente').addEventListener('change', (e) => {
    const cli = state.catalogos.clientes.find((c) => String(c.id_cliente) === e.target.value);
    if (cli && cli.direccion) document.getElementById('posDespDir').value = cli.direccion;
    if (cli && cli.tipo_documento === 'RUC') document.getElementById('posTipoComp').value = 'FACTURA';
  });
  document.getElementById('btnEmitirVenta').addEventListener('click', emitirVenta);

  // Inventario tabs & forms
  document.querySelectorAll('.tab').forEach((t) => {
    t.addEventListener('click', () => {
      document.querySelectorAll('.tab').forEach((x) => x.classList.remove('active'));
      document.querySelectorAll('.invtab').forEach((x) => x.classList.remove('active'));
      t.classList.add('active');
      document.getElementById(`invtab-${t.dataset.invtab}`).classList.add('active');
      if (t.dataset.invtab === 'kardex') loadKardex();
      if (t.dataset.invtab === 'ordenes') loadOrdenes();
    });
  });
  document.getElementById('invBuscar').addEventListener('input', renderInventarioTable);
  document.getElementById('invFiltroEstado').addEventListener('change', renderInventarioTable);
  document.getElementById('kardexFiltroProd').addEventListener('change', loadKardex);
  document.getElementById('btnAbrirMovModal').addEventListener('click', () => openModal('modalMovimiento'));
  document.getElementById('formMovimiento').addEventListener('submit', submitMovimiento);
  document.getElementById('formNuevoProd').addEventListener('submit', submitNuevoProducto);

  // Comprobantes filters
  ['compBuscar', 'compTipo', 'compEstado'].forEach((id) => {
    document.getElementById(id).addEventListener(id === 'compBuscar' ? 'input' : 'change', loadComprobantes);
  });

  // Despachos filter
  document.getElementById('despFiltroMod').addEventListener('change', loadDespachos);

  // Deep-link via URL params (?view=inventario&rol=ALMACEN&boleta=60)
  const qp = new URLSearchParams(window.location.search);
  const qRol = qp.get('rol');
  if (qRol && ['GERENCIA', 'CAJA', 'ALMACEN'].includes(qRol)) {
    state.rol = qRol;
    document.getElementById('rolSelect').value = qRol;
  }
  const qView = qp.get('view');
  if (qView && VIEW_META[qView]) {
    await switchView(qView);
  } else {
    await loadDashboard();
  }
  const qBoleta = qp.get('boleta');
  if (qBoleta) {
    await verComprobante(Number(qBoleta));
  }
}

function populateCatalogSelects() {
  const { categorias, proveedores, clientes, repartidores } = state.catalogos;
  const fCat = document.getElementById('fCategoria');
  fCat.innerHTML = '<option value="TODAS">Todas</option>' + categorias.map((c) => `<option value="${c.nombre_categoria}">${c.nombre_categoria}</option>`).join('');

  document.getElementById('npCat').innerHTML = categorias.map((c) => `<option value="${c.id_categoria}">${c.nombre_categoria}</option>`).join('');
  document.getElementById('npProv').innerHTML = proveedores.map((p) => `<option value="${p.id_proveedor}">${p.razon_social}</option>`).join('');

  const posCli = document.getElementById('posCliente');
  posCli.innerHTML = clientes.map((c) => `<option value="${c.id_cliente}">${c.nombre_razon_social} (${c.tipo_documento}: ${c.numero_documento})</option>`).join('');

  document.getElementById('posDespRep').innerHTML = '<option value="">Sin asignar aún</option>' + repartidores.map((r) => `<option value="${r}">${r}</option>`).join('');
}

async function loadCurrentView() {
  if (state.view === 'dashboard') await loadDashboard();
  if (state.view === 'pos') await loadPos();
  if (state.view === 'inventario') await loadInventario();
  if (state.view === 'comprobantes') await loadComprobantes();
  if (state.view === 'despachos') await loadDespachos();
}

/* ==================== DASHBOARD BI ==================== */
async function loadDashboard() {
  const qs = new URLSearchParams({
    rol: state.rol,
    mes: document.getElementById('fMes').value,
    categoria: document.getElementById('fCategoria').value,
    turno: document.getElementById('fTurno').value,
    metodo_pago: document.getElementById('fMetodo').value,
  });
  const d = await api(`/api/dashboard?${qs}`);

  // Update month options once
  const fMes = document.getElementById('fMes');
  if (fMes.options.length <= 1) {
    d.meses_disponibles.forEach((m) => {
      const opt = document.createElement('option');
      opt.value = m; opt.textContent = m;
      fMes.appendChild(opt);
    });
  }

  document.getElementById('rlsBanner').classList.toggle('hidden', !d.ocultar_costos);
  document.getElementById('navCriticos').textContent = d.inventario.criticos;
  const activosDesp = (d.despachos.pendientes || 0) + (d.despachos.en_preparacion || 0) + (d.despachos.en_camino || 0);
  document.getElementById('navDespachos').textContent = activosDesp;

  document.getElementById('dashboardKpis').innerHTML = `
    <div class="kpi-card green">
      <div class="kpi-label">Ventas Totales (Emitidas)</div>
      <div class="kpi-value">${PEN(d.kpis.ventas_totales)}</div>
      <div class="kpi-sub">${d.kpis.total_transacciones} ventas · ${d.kpis.unidades_vendidas} uds</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">Margen Bruto (S/ y %)</div>
      <div class="kpi-value">${d.ocultar_costos ? '🔒 Restringido' : PEN(d.kpis.margen_bruto)}</div>
      <div class="kpi-sub">${d.ocultar_costos ? 'Visible solo para Gerencia' : `Rentabilidad: ${d.kpis.margen_pct}% · Costo: ${PEN(d.kpis.costo_total)}`}</div>
    </div>
    <div class="kpi-card blue">
      <div class="kpi-label">Ticket Promedio</div>
      <div class="kpi-value">${PEN(d.kpis.ticket_promedio)}</div>
      <div class="kpi-sub">${d.comprobantes.boletas} Boletas · ${d.comprobantes.facturas} Facturas</div>
    </div>
    <div class="kpi-card danger">
      <div class="kpi-label">Alertas Stock Crítico</div>
      <div class="kpi-value">${d.inventario.criticos} SKUs</div>
      <div class="kpi-sub">${d.inventario.alerta} en alerta · ${d.inventario.optimo} óptimos</div>
    </div>
    <div class="kpi-card warn">
      <div class="kpi-label">Cumplimiento Despachos</div>
      <div class="kpi-value">${d.despachos.cumplimiento_pct}%</div>
      <div class="kpi-sub">${d.despachos.entregados} entregados · ${activosDesp} activos · ${d.despachos.tiempo_promedio_min} min prom.</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">IGV Recaudado (18%)</div>
      <div class="kpi-value">${PEN(d.comprobantes.igv_total)}</div>
      <div class="kpi-sub">Total facturado: ${PEN(d.comprobantes.total_facturado)}</div>
    </div>
  `;

  renderChartMensual(d.graficos.serie_mensual, d.ocultar_costos);
  renderChartCategorias(d.graficos.por_categoria);
  renderChartMetodos(d.graficos.por_metodo);

  // Critical stock table
  document.getElementById('tblDashCriticos').innerHTML = `
    <thead><tr><th>SKU</th><th>Producto</th><th class="text-right">Stock</th><th class="text-right">Mín.</th><th>Acción</th></tr></thead>
    <tbody>
      ${d.inventario.lista_criticos.length === 0
        ? '<tr><td colspan="5" class="empty-state">Sin alertas críticas de inventario</td></tr>'
        : d.inventario.lista_criticos.map((p) => `
          <tr>
            <td><strong>${p.sku}</strong></td>
            <td>${p.nombre_producto}</td>
            <td class="text-right"><span class="badge badge-danger">${p.stock_actual}</span></td>
            <td class="text-right">${p.stock_minimo}</td>
            <td><button class="btn btn-sm btn-primary" onclick="crearOrdenRapida(${p.id_producto}, ${p.cantidad_sugerida})">Reponer (${p.cantidad_sugerida})</button></td>
          </tr>
        `).join('')}
    </tbody>
  `;

  document.getElementById('tblTopProductos').innerHTML = `
    <thead><tr><th>SKU</th><th>Producto</th><th class="text-right">Uds</th><th class="text-right">Ventas</th><th class="text-right">Margen</th></tr></thead>
    <tbody>
      ${d.graficos.top_productos.map((p) => `
        <tr>
          <td><strong>${p.sku}</strong></td>
          <td>${p.nombre_producto}</td>
          <td class="text-right">${p.unidades}</td>
          <td class="text-right"><strong>${PEN(p.ventas)}</strong></td>
          <td class="text-right">${p.margen === null ? '🔒' : PEN(p.margen)}</td>
        </tr>
      `).join('')}
    </tbody>
  `;
}

function renderChartMensual(rows, ocultarMargen) {
  const el = document.getElementById('chartMensual');
  if (!rows.length) { el.innerHTML = '<div class="empty-state">Sin datos para los filtros seleccionados</div>'; return; }
  const maxVal = Math.max(...rows.map((r) => r.ventas), 1);
  const w = Math.max(580, rows.length * 64);
  const h = 230;
  const padL = 52, padB = 34, padT = 22, chartH = h - padB - padT;
  const barW = Math.min(34, (w - padL - 20) / rows.length - 16);

  const bars = rows.map((r, i) => {
    const x = padL + i * ((w - padL - 20) / rows.length) + 10;
    const bh = (r.ventas / maxVal) * chartH;
    const y = padT + chartH - bh;
    const mh = (!ocultarMargen && r.margen) ? (r.margen / maxVal) * chartH : 0;
    const my = padT + chartH - mh;
    return `
      <rect x="${x}" y="${y}" width="${barW}" height="${bh}" rx="5" fill="#0f766e" opacity="0.88">
        <title>${r.mes}: Ventas S/ ${r.ventas.toFixed(2)}</title>
      </rect>
      ${!ocultarMargen ? `<rect x="${x + barW * 0.22}" y="${my}" width="${barW * 0.56}" height="${mh}" rx="3" fill="#10b981"><title>Margen S/ ${Number(r.margen).toFixed(2)}</title></rect>` : ''}
      <text x="${x + barW / 2}" y="${y - 5}" text-anchor="middle" font-size="10" fill="#334155" font-weight="600">${r.ventas.toFixed(0)}</text>
      <text x="${x + barW / 2}" y="${h - 12}" text-anchor="middle" font-size="10" fill="#64748b">${r.mes.slice(2)}</text>
    `;
  }).join('');

  el.innerHTML = `
    <svg viewBox="0 0 ${w} ${h}" width="100%" height="${h}">
      <line x1="${padL}" y1="${padT + chartH}" x2="${w - 10}" y2="${padT + chartH}" stroke="#cbd5e1" />
      <text x="6" y="${padT + 8}" font-size="10" fill="#64748b">S/ ${maxVal.toFixed(0)}</text>
      <text x="6" y="${padT + chartH}" font-size="10" fill="#64748b">S/ 0</text>
      ${bars}
    </svg>
    <div style="display:flex;gap:14px;font-size:11px;color:#64748b;margin-top:4px;">
      <span><b style="color:#0f766e;">■</b> Ventas Totales (S/)</span>
      ${!ocultarMargen ? '<span><b style="color:#10b981;">■</b> Margen Bruto (S/)</span>' : ''}
    </div>
  `;
}

function renderChartCategorias(rows) {
  const el = document.getElementById('chartCategorias');
  if (!rows.length) { el.innerHTML = '<div class="empty-state">Sin datos</div>'; return; }
  const max = Math.max(...rows.map((r) => r.ventas), 1);
  el.innerHTML = rows.map((r) => `
    <div style="margin-bottom:10px;">
      <div style="display:flex;justify-content:space-between;font-size:12px;margin-bottom:3px;">
        <strong>${r.categoria}</strong>
        <span>${PEN(r.ventas)} (${r.unidades} uds)</span>
      </div>
      <div style="height:10px;background:#e2e8f0;border-radius:99px;overflow:hidden;">
        <div style="height:100%;width:${(r.ventas / max) * 100}%;background:linear-gradient(90deg,#0f766e,#14b8a6);border-radius:99px;"></div>
      </div>
    </div>
  `).join('');
}

function renderChartMetodos(rows) {
  const el = document.getElementById('chartMetodos');
  if (!rows.length) { el.innerHTML = '<div class="empty-state">Sin datos</div>'; return; }
  const total = rows.reduce((a, b) => a + b.ventas, 0) || 1;
  const colors = ['#0f766e', '#2563eb', '#7c3aed', '#d97706'];
  el.innerHTML = rows.map((r, i) => {
    const pct = ((r.ventas / total) * 100).toFixed(1);
    return `
      <div style="display:flex;align-items:center;justify-content:space-between;padding:8px 10px;border:1px solid #e2e8f0;border-radius:8px;margin-bottom:8px;">
        <div style="display:flex;align-items:center;gap:8px;">
          <span style="width:12px;height:12px;border-radius:3px;background:${colors[i % colors.length]};display:inline-block;"></span>
          <strong>${r.metodo_pago}</strong>
          <span style="font-size:11px;color:#64748b;">(${r.transacciones} ops)</span>
        </div>
        <div><strong>${PEN(r.ventas)}</strong> <span class="badge badge-gray">${pct}%</span></div>
      </div>
    `;
  }).join('');
}

/* ==================== CAJA POS Y BOLETAS ==================== */
async function loadPos() {
  state.inventario = await api(`/api/inventario?rol=${state.rol}`);
  state.catalogos = await api('/api/catalogos');
  populateCatalogSelects();
  renderPosGrid();
  renderCart();
}

function renderPosGrid() {
  const q = document.getElementById('posBuscar').value.trim().toLowerCase();
  const list = state.inventario.filter((p) => !q || p.nombre_producto.toLowerCase().includes(q) || p.sku.toLowerCase().includes(q));
  document.getElementById('posGrid').innerHTML = list.map((p) => {
    const badgeCls = p.estado_stock === 'Optimo' ? 'badge-success' : p.estado_stock === 'Alerta' ? 'badge-warn' : 'badge-danger';
    return `
      <div class="prod-tile ${p.stock_actual <= 0 ? 'out' : ''}" onclick="addToCart(${p.id_producto})">
        <div>
          <div class="prod-sku">${p.sku} · ${p.nombre_categoria}</div>
          <div class="prod-name">${p.nombre_producto}</div>
        </div>
        <div class="prod-foot">
          <span class="prod-price">S/ ${Number(p.precio_venta).toFixed(2)}</span>
          <span class="badge ${badgeCls}">Stock: ${p.stock_actual}</span>
        </div>
      </div>
    `;
  }).join('');
}

function addToCart(id_producto) {
  const prod = state.inventario.find((p) => p.id_producto === id_producto);
  if (!prod || prod.stock_actual <= 0) return;
  const item = state.cart.find((c) => c.id_producto === id_producto);
  if (item) {
    if (item.cantidad >= prod.stock_actual) return showToast(`Stock máximo disponible: ${prod.stock_actual}`, true);
    item.cantidad += 1;
  } else {
    state.cart.push({ id_producto, sku: prod.sku, nombre: prod.nombre_producto, precio: prod.precio_venta, max: prod.stock_actual, cantidad: 1 });
  }
  renderCart();
}

function changeCartQty(id_producto, delta) {
  const idx = state.cart.findIndex((c) => c.id_producto === id_producto);
  if (idx === -1) return;
  const item = state.cart[idx];
  const next = item.cantidad + delta;
  if (next <= 0) state.cart.splice(idx, 1);
  else if (next <= item.max) item.cantidad = next;
  else showToast(`Stock disponible: ${item.max}`, true);
  renderCart();
}

function renderCart() {
  const el = document.getElementById('cartList');
  if (!state.cart.length) {
    el.innerHTML = '<div class="empty-state">Agrega productos haciendo clic en el catálogo</div>';
  } else {
    el.innerHTML = state.cart.map((c) => `
      <div class="cart-item">
        <div>
          <strong>${c.nombre}</strong>
          <div style="font-size:11px;color:#64748b;">${c.sku} · S/ ${c.precio.toFixed(2)} c/u</div>
        </div>
        <div class="cart-qty">
          <button class="qty-btn" onclick="changeCartQty(${c.id_producto}, -1)">-</button>
          <strong>${c.cantidad}</strong>
          <button class="qty-btn" onclick="changeCartQty(${c.id_producto}, 1)">+</button>
          <strong style="min-width:64px;text-align:right;">S/ ${(c.cantidad * c.precio).toFixed(2)}</strong>
        </div>
      </div>
    `).join('');
  }
  const total = state.cart.reduce((a, b) => a + b.cantidad * b.precio, 0);
  const subtotal = total / 1.18;
  const igv = total - subtotal;
  document.getElementById('posSubtotal').textContent = `S/ ${subtotal.toFixed(2)}`;
  document.getElementById('posIgv').textContent = `S/ ${igv.toFixed(2)}`;
  document.getElementById('posTotal').textContent = `S/ ${total.toFixed(2)}`;
}

async function emitirVenta() {
  if (!state.cart.length) return showToast('Agrega al menos un producto al carrito', true);
  const newDoc = document.getElementById('newCliDoc').value.trim();
  const newNom = document.getElementById('newCliNombre').value.trim();
  const clientePayload = newDoc && newNom
    ? {
        numero_documento: newDoc,
        nombre_razon_social: newNom,
        direccion: document.getElementById('newCliDir').value.trim(),
        telefono: document.getElementById('newCliTel').value.trim(),
      }
    : { id_cliente: Number(document.getElementById('posCliente').value) };

  const reqDesp = document.getElementById('posReqDespacho').checked;
  const payload = {
    items: state.cart.map((c) => ({ id_producto: c.id_producto, cantidad: c.cantidad })),
    turno: document.getElementById('posTurno').value,
    metodo_pago: document.getElementById('posMetodo').value,
    tipo_comprobante: document.getElementById('posTipoComp').value,
    cliente: clientePayload,
    requiere_despacho: reqDesp,
    despacho: reqDesp ? {
      modalidad: document.getElementById('posDespMod').value,
      repartidor: document.getElementById('posDespRep').value || null,
      direccion_entrega: document.getElementById('posDespDir').value.trim(),
      observaciones: document.getElementById('posDespObs').value.trim(),
    } : null,
  };

  try {
    const res = await api('/api/ventas', { method: 'POST', body: JSON.stringify(payload) });
    state.cart = [];
    document.getElementById('newCliDoc').value = '';
    document.getElementById('newCliNombre').value = '';
    document.getElementById('posReqDespacho').checked = false;
    document.getElementById('posDespachoFields').classList.add('hidden');
    showToast(`Comprobante ${res.numero_comprobante} emitido${res.despacho ? ` + Despacho ${res.despacho.codigo_despacho}` : ''}`);
    renderVoucherModal(res.comprobante_completo);
    await loadPos();
    await loadDashboard();
  } catch (err) {
    showToast(err.message, true);
  }
}

/* ==================== GESTIÓN DE INVENTARIO ==================== */
async function loadInventario() {
  state.inventario = await api(`/api/inventario?rol=${state.rol}`);
  const criticos = state.inventario.filter((p) => p.estado_stock === 'Critico - Reponer').length;
  const alerta = state.inventario.filter((p) => p.estado_stock === 'Alerta').length;
  const optimo = state.inventario.filter((p) => p.estado_stock === 'Optimo').length;
  const valor = state.rol === 'GERENCIA' ? state.inventario.reduce((a, b) => a + (b.valor_inventario_costo || 0), 0) : null;

  document.getElementById('navCriticos').textContent = criticos;
  document.getElementById('invKpis').innerHTML = `
    <div class="kpi-card"><div class="kpi-label">Catálogo Activo</div><div class="kpi-value">${state.inventario.length} SKUs</div><div class="kpi-sub">6 categorías estandarizadas</div></div>
    <div class="kpi-card danger"><div class="kpi-label">Stock Crítico</div><div class="kpi-value">${criticos}</div><div class="kpi-sub">Requieren reposición inmediata</div></div>
    <div class="kpi-card warn"><div class="kpi-label">Stock en Alerta</div><div class="kpi-value">${alerta}</div><div class="kpi-sub">Próximos al stock mínimo</div></div>
    <div class="kpi-card green"><div class="kpi-label">Stock Óptimo</div><div class="kpi-value">${optimo}</div><div class="kpi-sub">Niveles saludables</div></div>
    <div class="kpi-card blue"><div class="kpi-label">Valorización de Almacén</div><div class="kpi-value">${PEN(valor)}</div><div class="kpi-sub">${valor === null ? 'Restringido a Gerencia' : 'Costo total inmovilizado'}</div></div>
  `;

  // Populate product dropdowns
  const prodOpts = state.inventario.map((p) => `<option value="${p.id_producto}">${p.sku} - ${p.nombre_producto} (Stock: ${p.stock_actual})</option>`).join('');
  document.getElementById('movProd').innerHTML = prodOpts;
  document.getElementById('kardexFiltroProd').innerHTML = '<option value="">Todos los productos</option>' + prodOpts;

  renderInventarioTable();
  loadKardex();
  loadOrdenes();
}

function renderInventarioTable() {
  const q = document.getElementById('invBuscar').value.trim().toLowerCase();
  const est = document.getElementById('invFiltroEstado').value;
  const rows = state.inventario.filter((p) => {
    const okQ = !q || p.nombre_producto.toLowerCase().includes(q) || p.sku.toLowerCase().includes(q);
    const okE = est === 'TODOS' || p.estado_stock === est;
    return okQ && okE;
  });

  document.getElementById('tblInventario').innerHTML = `
    <thead>
      <tr>
        <th>SKU</th><th>Producto</th><th>Categoría</th><th>Proveedor</th>
        <th class="text-right">P. Venta</th><th class="text-right">Costo</th>
        <th class="text-right">Stock</th><th class="text-right">Mín.</th><th>Estado</th><th>Acciones</th>
      </tr>
    </thead>
    <tbody>
      ${rows.map((p) => {
        const cls = p.estado_stock === 'Optimo' ? 'badge-success' : p.estado_stock === 'Alerta' ? 'badge-warn' : 'badge-danger';
        return `
          <tr>
            <td><strong>${p.sku}</strong></td>
            <td>${p.nombre_producto}</td>
            <td>${p.nombre_categoria}</td>
            <td style="font-size:12px;">${p.proveedor}</td>
            <td class="text-right">${PEN(p.precio_venta)}</td>
            <td class="text-right">${PEN(p.costo_unitario)}</td>
            <td class="text-right"><strong>${p.stock_actual}</strong></td>
            <td class="text-right">${p.stock_minimo}</td>
            <td><span class="badge ${cls}">${p.estado_stock}</span></td>
            <td style="white-space:nowrap;">
              <button class="btn btn-sm btn-ghost" onclick="abrirMovPara(${p.id_producto})">± Mov</button>
              <button class="btn btn-sm btn-primary" onclick="crearOrdenRapida(${p.id_producto}, ${Math.max(p.cantidad_sugerida, p.stock_minimo)})">Reponer</button>
            </td>
          </tr>
        `;
      }).join('')}
    </tbody>
  `;
}

function abrirMovPara(id_producto) {
  document.getElementById('movProd').value = id_producto;
  openModal('modalMovimiento');
}

async function submitMovimiento(e) {
  e.preventDefault();
  try {
    await api('/api/inventario/movimientos', {
      method: 'POST',
      body: JSON.stringify({
        id_producto: Number(document.getElementById('movProd').value),
        tipo_movimiento: document.getElementById('movTipo').value,
        cantidad: Number(document.getElementById('movCant').value),
        referencia: document.getElementById('movRef').value.trim(),
        observacion: document.getElementById('movObs').value.trim(),
      }),
    });
    closeModal('modalMovimiento');
    document.getElementById('formMovimiento').reset();
    showToast('Movimiento registrado en Kardex y stock actualizado');
    await loadInventario();
  } catch (err) {
    showToast(err.message, true);
  }
}

async function loadKardex() {
  const pid = document.getElementById('kardexFiltroProd').value;
  const rows = await api(`/api/inventario/kardex${pid ? `?id_producto=${pid}` : ''}`);
  document.getElementById('tblKardex').innerHTML = `
    <thead><tr><th>ID</th><th>Fecha</th><th>SKU</th><th>Producto</th><th>Tipo</th><th class="text-right">Cant.</th><th class="text-right">Saldo</th><th>Referencia</th><th>Observación</th></tr></thead>
    <tbody>
      ${rows.map((m) => `
        <tr>
          <td>#${m.id_movimiento}</td>
          <td style="white-space:nowrap;font-size:12px;">${m.fecha_movimiento}</td>
          <td><strong>${m.sku}</strong></td>
          <td>${m.nombre_producto}</td>
          <td><span class="badge ${m.cantidad_mov > 0 ? 'badge-success' : 'badge-danger'}">${m.tipo_movimiento}</span></td>
          <td class="text-right" style="font-weight:700;color:${m.cantidad_mov > 0 ? '#15803d' : '#b91c1c'};">${m.cantidad_mov > 0 ? '+' : ''}${m.cantidad_mov}</td>
          <td class="text-right"><strong>${m.stock_actual}</strong></td>
          <td><code>${m.referencia || '-'}</code></td>
          <td style="font-size:12px;color:#475569;">${m.observacion || ''}</td>
        </tr>
      `).join('')}
    </tbody>
  `;
}

async function loadOrdenes() {
  const rows = await api('/api/inventario/ordenes');
  document.getElementById('tblOrdenes').innerHTML = `
    <thead><tr><th>Código OC</th><th>Producto</th><th>Proveedor</th><th class="text-right">Cant.</th><th class="text-right">Costo Est.</th><th>Estado</th><th>Solicitud</th><th>Acciones</th></tr></thead>
    <tbody>
      ${rows.map((o) => {
        const cls = o.estado === 'RECIBIDA' ? 'badge-success' : o.estado === 'APROBADA' ? 'badge-blue' : o.estado === 'CANCELADA' ? 'badge-gray' : 'badge-warn';
        return `
          <tr>
            <td><strong>${o.codigo_orden}</strong></td>
            <td>${o.sku} · ${o.nombre_producto}</td>
            <td style="font-size:12px;">${o.proveedor}</td>
            <td class="text-right"><strong>${o.cantidad_solicitada}</strong></td>
            <td class="text-right">${state.rol === 'GERENCIA' ? PEN(o.costo_total_est) : '🔒'}</td>
            <td><span class="badge ${cls}">${o.estado}</span></td>
            <td style="font-size:12px;">${o.fecha_solicitud}</td>
            <td style="white-space:nowrap;">
              ${o.estado === 'PENDIENTE' ? `<button class="btn btn-sm btn-secondary" onclick="cambiarEstadoOrden(${o.id_orden}, 'APROBADA')">Aprobar</button>` : ''}
              ${o.estado === 'PENDIENTE' || o.estado === 'APROBADA' ? `<button class="btn btn-sm btn-primary" onclick="cambiarEstadoOrden(${o.id_orden}, 'RECIBIDA')">✓ Recibir en Almacén</button>` : ''}
            </td>
          </tr>
        `;
      }).join('')}
    </tbody>
  `;
}

async function crearOrdenRapida(id_producto, cantidad) {
  try {
    const res = await api('/api/inventario/ordenes', {
      method: 'POST',
      body: JSON.stringify({ id_producto, cantidad_solicitada: cantidad }),
    });
    showToast(`Orden de reposición ${res.codigo_orden} creada (${cantidad} uds)`);
    if (state.view === 'inventario') await loadOrdenes();
  } catch (err) {
    showToast(err.message, true);
  }
}

async function cambiarEstadoOrden(id_orden, estado) {
  try {
    await api(`/api/inventario/ordenes/${id_orden}`, { method: 'PATCH', body: JSON.stringify({ estado }) });
    showToast(estado === 'RECIBIDA' ? 'Mercadería recibida: stock incrementado en Kardex' : `Orden actualizada a ${estado}`);
    await loadInventario();
  } catch (err) {
    showToast(err.message, true);
  }
}

async function submitNuevoProducto(e) {
  e.preventDefault();
  const fd = new FormData(e.target);
  try {
    const res = await api('/api/productos', { method: 'POST', body: JSON.stringify(Object.fromEntries(fd.entries())) });
    e.target.reset();
    showToast(`Producto ${res.sku} creado en el catálogo maestro`);
    await loadInventario();
  } catch (err) {
    showToast(err.message, true);
  }
}

/* ==================== COMPROBANTES (BOLETAS Y FACTURAS) ==================== */
async function loadComprobantes() {
  const qs = new URLSearchParams({
    q: document.getElementById('compBuscar').value.trim(),
    tipo: document.getElementById('compTipo').value,
    estado: document.getElementById('compEstado').value,
  });
  const rows = await api(`/api/comprobantes?${qs}`);
  const emitidas = rows.filter((r) => r.estado === 'EMITIDA');
  const tot = emitidas.reduce((a, b) => a + b.total, 0);
  const igv = emitidas.reduce((a, b) => a + b.igv, 0);
  const bol = emitidas.filter((r) => r.tipo_comprobante === 'BOLETA').length;
  const fac = emitidas.filter((r) => r.tipo_comprobante === 'FACTURA').length;

  document.getElementById('compKpis').innerHTML = `
    <div class="kpi-card green"><div class="kpi-label">Comprobantes Emitidos</div><div class="kpi-value">${emitidas.length}</div><div class="kpi-sub">${bol} Boletas · ${fac} Facturas</div></div>
    <div class="kpi-card blue"><div class="kpi-label">Total Facturado</div><div class="kpi-value">${PEN(tot)}</div><div class="kpi-sub">Con cuadratura exacta S/ 0.00</div></div>
    <div class="kpi-card"><div class="kpi-label">Op. Gravada (Subtotal)</div><div class="kpi-value">${PEN(tot - igv)}</div><div class="kpi-sub">Base imponible</div></div>
    <div class="kpi-card warn"><div class="kpi-label">IGV (18%)</div><div class="kpi-value">${PEN(igv)}</div><div class="kpi-sub">Impuesto General a las Ventas</div></div>
  `;

  document.getElementById('tblComprobantes').innerHTML = `
    <thead><tr><th>N° Comprobante</th><th>Tipo</th><th>Fecha Emisión</th><th>Cliente</th><th>Pago</th><th class="text-right">Total</th><th>Estado</th><th>Despacho</th><th>Acciones</th></tr></thead>
    <tbody>
      ${rows.map((c) => `
        <tr>
          <td><strong>${c.numero_comprobante}</strong></td>
          <td><span class="badge ${c.tipo_comprobante === 'FACTURA' ? 'badge-blue' : 'badge-gray'}">${c.tipo_comprobante}</span></td>
          <td style="font-size:12px;">${c.fecha_emision}</td>
          <td><div>${c.cliente_nombre}</div><div style="font-size:11px;color:#64748b;">${c.cliente_tipo_doc}: ${c.cliente_documento}</div></td>
          <td>${c.metodo_pago}</td>
          <td class="text-right"><strong>${PEN(c.total)}</strong></td>
          <td><span class="badge ${c.estado === 'EMITIDA' ? 'badge-success' : 'badge-danger'}">${c.estado}</span></td>
          <td>${c.codigo_despacho ? `<span class="badge badge-blue">${c.codigo_despacho} (${c.estado_despacho})</span>` : '<span style="color:#94a3b8;font-size:12px;">Mostrador</span>'}</td>
          <td style="white-space:nowrap;">
            <button class="btn btn-sm btn-primary" onclick="verComprobante(${c.id_comprobante})">🧾 Ver</button>
            ${!c.codigo_despacho && c.estado === 'EMITIDA' ? `<button class="btn btn-sm btn-secondary" onclick="despacharComprobante(${c.id_comprobante})">🚚 Despachar</button>` : ''}
            ${c.estado === 'EMITIDA' ? `<button class="btn btn-sm btn-danger" onclick="anularComp(${c.id_comprobante}, '${c.numero_comprobante}')">Anular</button>` : ''}
          </td>
        </tr>
      `).join('')}
    </tbody>
  `;
}

async function verComprobante(id) {
  const det = await api(`/api/comprobantes/${id}`);
  renderVoucherModal(det);
}

function renderVoucherModal(det) {
  document.getElementById('voucherContent').innerHTML = `
    <div class="voucher-header">
      <div>
        <h2 style="font-size:16px;margin-bottom:4px;">${det.empresa.razon_social}</h2>
        <div style="font-size:12px;color:#475569;">${det.empresa.direccion}</div>
        <div style="font-size:12px;color:#475569;">${det.empresa.telefono}</div>
      </div>
      <div class="voucher-box">
        <div style="font-size:12px;font-weight:700;">R.U.C. ${det.empresa.ruc}</div>
        <div class="v-type">${det.tipo_comprobante === 'FACTURA' ? 'FACTURA ELECTRÓNICA' : det.tipo_comprobante === 'NOTA_VENTA' ? 'NOTA DE VENTA' : 'BOLETA DE VENTA ELECTRÓNICA'}</div>
        <div class="v-num">${det.numero_comprobante}</div>
      </div>
    </div>

    <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:12px;font-size:12px;background:#f8fafc;padding:10px;border-radius:8px;">
      <div><strong>Cliente:</strong> ${det.cliente_nombre}</div>
      <div><strong>Fecha emisión:</strong> ${det.fecha_emision}</div>
      <div><strong>${det.cliente_tipo_doc}:</strong> ${det.cliente_documento}</div>
      <div><strong>Medio de pago:</strong> ${det.metodo_pago} (${det.turno})</div>
      <div><strong>Dirección:</strong> ${det.cliente_direccion || '-'}</div>
      <div><strong>Estado:</strong> <span class="badge ${det.estado === 'EMITIDA' ? 'badge-success' : 'badge-danger'}">${det.estado}</span></div>
      ${det.codigo_despacho ? `<div style="grid-column:span 2;"><strong>🚚 Orden de Despacho vinculada:</strong> ${det.codigo_despacho} (${det.despacho_modalidad} — ${det.despacho_estado})</div>` : ''}
    </div>

    <table class="table" style="margin-bottom:12px;">
      <thead><tr><th>SKU</th><th>Descripción</th><th class="text-right">Cant.</th><th class="text-right">P. Unit.</th><th class="text-right">Importe</th></tr></thead>
      <tbody>
        ${det.items.map((i) => `
          <tr>
            <td>${i.sku}</td>
            <td>${i.nombre_producto}</td>
            <td class="text-right">${i.cantidad} ${i.unidad_medida}</td>
            <td class="text-right">S/ ${Number(i.precio_unitario).toFixed(2)}</td>
            <td class="text-right"><strong>S/ ${Number(i.importe).toFixed(2)}</strong></td>
          </tr>
        `).join('')}
      </tbody>
    </table>

    <div style="max-width:260px;margin-left:auto;font-size:13px;">
      <div class="tot-row"><span>OP. GRAVADA:</span><span>S/ ${Number(det.subtotal).toFixed(2)}</span></div>
      <div class="tot-row"><span>I.G.V. (18%):</span><span>S/ ${Number(det.igv).toFixed(2)}</span></div>
      <div class="tot-row total-main"><span>IMPORTE TOTAL:</span><strong>S/ ${Number(det.total).toFixed(2)}</strong></div>
    </div>

    <div class="voucher-footer">
      <div class="qr-fake" title="Código QR de verificación electrónica"></div>
      <div style="font-size:11px;color:#475569;">
        <div><strong>Representación impresa del Comprobante Electrónico (Modo Simulado UTP)</strong></div>
        <div>Resumen Hash: <code>${det.codigo_hash}</code></div>
        <div>Gracias por su compra en Minimarket "La Esquina del Ahorro S.A.C."</div>
      </div>
    </div>
  `;
  openModal('modalComprobante');
}

async function despacharComprobante(id_comprobante) {
  try {
    const res = await api('/api/despachos', { method: 'POST', body: JSON.stringify({ id_comprobante }) });
    showToast(`Orden de despacho ${res.codigo_despacho} generada`);
    await loadComprobantes();
    await loadDashboard();
  } catch (err) {
    showToast(err.message, true);
  }
}

async function anularComp(id, num) {
  if (!confirm(`¿Seguro que deseas anular el comprobante ${num}? El stock será devuelto automáticamente al Kardex.`)) return;
  try {
    await api(`/api/comprobantes/${id}/anular`, { method: 'POST', body: JSON.stringify({ motivo: 'Anulación desde panel de comprobantes' }) });
    showToast(`Comprobante ${num} anulado y stock reingresado al almacén`);
    await loadComprobantes();
  } catch (err) {
    showToast(err.message, true);
  }
}

/* ==================== DESPACHOS Y ENTREGAS ==================== */
async function loadDespachos() {
  const mod = document.getElementById('despFiltroMod').value;
  const rows = await api(`/api/despachos?modalidad=${mod}`);

  const cols = [
    { key: 'PENDIENTE', label: '🟡 Pendiente', next: 'EN_PREPARACION', nextLabel: 'Preparar →' },
    { key: 'EN_PREPARACION', label: '🔵 En Preparación', next: 'EN_CAMINO', nextLabel: 'Despachar →' },
    { key: 'EN_CAMINO', label: '🟣 En Camino', next: 'ENTREGADO', nextLabel: '✓ Entregado' },
    { key: 'ENTREGADO', label: '🟢 Entregado', next: null, nextLabel: null },
  ];

  const entregados = rows.filter((d) => d.estado === 'ENTREGADO');
  const validos = rows.filter((d) => d.estado !== 'CANCELADO');
  const cumplimiento = validos.length ? ((entregados.length / validos.length) * 100).toFixed(1) : '0.0';
  const promMin = entregados.length ? (entregados.reduce((a, b) => a + (b.tiempo_entrega_min || 30), 0) / entregados.length).toFixed(1) : '0.0';
  const activos = rows.filter((d) => ['PENDIENTE', 'EN_PREPARACION', 'EN_CAMINO'].includes(d.estado)).length;
  document.getElementById('navDespachos').textContent = activos;

  document.getElementById('despKpis').innerHTML = `
    <div class="kpi-card warn"><div class="kpi-label">En Curso (Activos)</div><div class="kpi-value">${activos}</div><div class="kpi-sub">Pendientes, armado o en ruta</div></div>
    <div class="kpi-card green"><div class="kpi-label">Entregados</div><div class="kpi-value">${entregados.length}</div><div class="kpi-sub">De ${validos.length} despachos válidos</div></div>
    <div class="kpi-card blue"><div class="kpi-label">Cumplimiento OTIF</div><div class="kpi-value">${cumplimiento}%</div><div class="kpi-sub">Nivel de servicio al cliente</div></div>
    <div class="kpi-card"><div class="kpi-label">Tiempo Prom. Entrega</div><div class="kpi-value">${promMin} min</div><div class="kpi-sub">Cobertura Comas y zonas aledañas</div></div>
  `;

  document.getElementById('kanbanDespachos').innerHTML = cols.map((col) => {
    const items = rows.filter((r) => r.estado === col.key);
    return `
      <div class="kanban-col">
        <div class="kanban-col-head">
          <span>${col.label}</span>
          <span class="badge badge-gray">${items.length}</span>
        </div>
        ${items.length === 0 ? '<div class="empty-state">Sin pedidos</div>' : items.slice(0, 12).map((d) => `
          <div class="desp-card ${d.estado}">
            <div class="desp-top">
              <span>${d.codigo_despacho}</span>
              <span class="badge ${d.modalidad === 'DELIVERY_LOCAL' ? 'badge-blue' : 'badge-gray'}">${d.modalidad === 'DELIVERY_LOCAL' ? 'Delivery' : 'Recojo'}</span>
            </div>
            <div><strong>${d.destinatario}</strong></div>
            <div class="desp-meta">📍 ${d.direccion_entrega}</div>
            <div class="desp-meta">🧾 ${d.numero_comprobante || 'S/C'} · <strong>${PEN(d.monto_pedido)}</strong> (${d.total_unidades} uds)</div>
            <div class="desp-meta">🛵 ${d.repartidor || 'Sin repartidor'} ${d.tiempo_entrega_min ? `· ⏱ ${d.tiempo_entrega_min} min` : ''}</div>
            <div class="desp-actions">
              ${col.next ? `<button class="btn btn-sm btn-primary" onclick="avanzarDespacho(${d.id_despacho}, '${col.next}', '${d.repartidor || ''}')">${col.nextLabel}</button>` : ''}
              <button class="btn btn-sm btn-ghost" onclick="verGuiaDespacho(${d.id_despacho}, ${d.id_comprobante})">📄 Guía</button>
              ${d.estado !== 'ENTREGADO' ? `<button class="btn btn-sm btn-danger" onclick="avanzarDespacho(${d.id_despacho}, 'CANCELADO', '${d.repartidor || ''}')">✕</button>` : ''}
            </div>
          </div>
        `).join('')}
      </div>
    `;
  }).join('');
}

async function avanzarDespacho(id_despacho, estado, repActual) {
  const patch = { estado };
  if (estado === 'EN_CAMINO' && !repActual) {
    patch.repartidor = state.catalogos.repartidores[0];
  }
  try {
    await api(`/api/despachos/${id_despacho}`, { method: 'PATCH', body: JSON.stringify(patch) });
    showToast(`Despacho #${id_despacho} actualizado a ${estado}`);
    await loadDespachos();
  } catch (err) {
    showToast(err.message, true);
  }
}

async function verGuiaDespacho(id_despacho, id_comprobante) {
  const [desps, comp] = await Promise.all([api('/api/despachos'), api(`/api/comprobantes/${id_comprobante}`)]);
  const d = desps.find((x) => x.id_despacho === id_despacho);
  if (!d) return;
  document.getElementById('guiaContent').innerHTML = `
    <div class="voucher-header">
      <div>
        <h2 style="font-size:16px;">${comp.empresa.razon_social}</h2>
        <div style="font-size:12px;color:#475569;">${comp.empresa.direccion}</div>
      </div>
      <div class="voucher-box">
        <div class="v-type">GUÍA DE DESPACHO INTERNA</div>
        <div class="v-num">${d.codigo_despacho}</div>
      </div>
    </div>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:14px;font-size:12px;background:#f8fafc;padding:10px;border-radius:8px;">
      <div><strong>Destinatario:</strong> ${d.destinatario}</div>
      <div><strong>Comprobante vinculado:</strong> ${d.numero_comprobante}</div>
      <div><strong>Dirección de entrega:</strong> ${d.direccion_entrega}</div>
      <div><strong>Teléfono:</strong> ${d.telefono_contacto || '-'}</div>
      <div><strong>Modalidad:</strong> ${d.modalidad}</div>
      <div><strong>Repartidor:</strong> ${d.repartidor || 'Por asignar'}</div>
      <div><strong>Estado actual:</strong> <strong>${d.estado}</strong></div>
      <div><strong>Programado:</strong> ${d.fecha_programada || '-'}</div>
    </div>
    <table class="table" style="margin-bottom:16px;">
      <thead><tr><th>SKU</th><th>Producto a Empaquetar</th><th class="text-right">Cantidad</th><th class="text-right">Verificado</th></tr></thead>
      <tbody>
        ${comp.items.map((i) => `
          <tr><td>${i.sku}</td><td>${i.nombre_producto}</td><td class="text-right"><strong>${i.cantidad} ${i.unidad_medida}</strong></td><td class="text-right">☐</td></tr>
        `).join('')}
      </tbody>
    </table>
    <div style="display:flex;justify-content:space-between;margin-top:30px;font-size:12px;">
      <div style="border-top:1px solid #334155;padding-top:6px;width:42%;text-align:center;">Firma Auxiliar de Almacén / Despacho</div>
      <div style="border-top:1px solid #334155;padding-top:6px;width:42%;text-align:center;">Firma y DNI de Conformidad del Cliente</div>
    </div>
  `;
  openModal('modalGuia');
}

window.addEventListener('DOMContentLoaded', init);
