const http = require('http');
const fs = require('fs');
const path = require('path');
const { URL } = require('url');
const store = require('./db');

const PORT = Number(process.env.PORT || 3000);
const PUBLIC_DIR = path.join(__dirname, 'public');

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
};

function sendJson(res, status, data) {
  const body = JSON.stringify(data);
  res.writeHead(status, {
    'Content-Type': 'application/json; charset=utf-8',
    'Cache-Control': 'no-store',
  });
  res.end(body);
}

function readBody(req) {
  return new Promise((resolve, reject) => {
    let data = '';
    req.on('data', (chunk) => {
      data += chunk;
      if (data.length > 2_000_000) reject(new Error('Payload demasiado grande'));
    });
    req.on('end', () => {
      if (!data) return resolve({});
      try {
        resolve(JSON.parse(data));
      } catch {
        reject(new Error('JSON invalido en el cuerpo de la peticion'));
      }
    });
    req.on('error', reject);
  });
}

function serveStatic(res, pathname) {
  const safePath = pathname === '/' ? '/index.html' : pathname;
  const filePath = path.normalize(path.join(PUBLIC_DIR, safePath));
  if (!filePath.startsWith(PUBLIC_DIR) || !fs.existsSync(filePath) || fs.statSync(filePath).isDirectory()) {
    res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' });
    res.end('Archivo no encontrado');
    return;
  }
  const ext = path.extname(filePath);
  res.writeHead(200, { 'Content-Type': MIME[ext] || 'application/octet-stream' });
  fs.createReadStream(filePath).pipe(res);
}

function createServer() {
  store.initDb();

  return http.createServer(async (req, res) => {
    const url = new URL(req.url, `http://${req.headers.host || 'localhost'}`);
    const p = url.pathname;
    const method = req.method;

    try {
      if (p === '/api/health' && method === 'GET') {
        return sendJson(res, 200, { ok: true, sistema: 'Minimarket La Esquina del Ahorro S.A.C.', version: '2.0.0' });
      }

      if (p === '/api/catalogos' && method === 'GET') {
        return sendJson(res, 200, store.getCatalogos());
      }

      if (p === '/api/dashboard' && method === 'GET') {
        const filters = Object.fromEntries(url.searchParams.entries());
        return sendJson(res, 200, store.getDashboardData(filters));
      }

      if (p === '/api/inventario' && method === 'GET') {
        const rol = url.searchParams.get('rol') || 'GERENCIA';
        return sendJson(res, 200, store.getInventario(rol));
      }

      if (p === '/api/productos' && method === 'POST') {
        const body = await readBody(req);
        return sendJson(res, 201, store.crearProducto(body));
      }

      if (p === '/api/inventario/kardex' && method === 'GET') {
        const idProd = url.searchParams.get('id_producto');
        return sendJson(res, 200, store.getKardex(idProd));
      }

      if (p === '/api/inventario/movimientos' && method === 'POST') {
        const body = await readBody(req);
        return sendJson(res, 201, store.registrarMovimientoInventario(body));
      }

      if (p === '/api/inventario/ordenes' && method === 'GET') {
        return sendJson(res, 200, store.getOrdenesReposicion());
      }

      if (p === '/api/inventario/ordenes' && method === 'POST') {
        const body = await readBody(req);
        return sendJson(res, 201, store.crearOrdenReposicion(body));
      }

      const ordMatch = p.match(/^\/api\/inventario\/ordenes\/(\d+)$/);
      if (ordMatch && method === 'PATCH') {
        const body = await readBody(req);
        return sendJson(res, 200, store.actualizarEstadoOrden(ordMatch[1], body.estado));
      }

      if (p === '/api/ventas' && method === 'POST') {
        const body = await readBody(req);
        return sendJson(res, 201, store.registrarVentaConBoleta(body));
      }

      if (p === '/api/comprobantes' && method === 'GET') {
        const filters = Object.fromEntries(url.searchParams.entries());
        return sendJson(res, 200, store.getComprobantes(filters));
      }

      const compMatch = p.match(/^\/api\/comprobantes\/(\d+)$/);
      if (compMatch && method === 'GET') {
        const detail = store.getComprobanteDetalle(compMatch[1]);
        if (!detail) return sendJson(res, 404, { error: 'Comprobante no encontrado' });
        return sendJson(res, 200, detail);
      }

      const compAnular = p.match(/^\/api\/comprobantes\/(\d+)\/anular$/);
      if (compAnular && method === 'POST') {
        const body = await readBody(req);
        return sendJson(res, 200, store.anularComprobante(compAnular[1], body.motivo));
      }

      if (p === '/api/despachos' && method === 'GET') {
        const filters = Object.fromEntries(url.searchParams.entries());
        return sendJson(res, 200, store.getDespachos(filters));
      }

      if (p === '/api/despachos' && method === 'POST') {
        const body = await readBody(req);
        return sendJson(res, 201, store.crearDespachoDesdeComprobante(body));
      }

      const despMatch = p.match(/^\/api\/despachos\/(\d+)$/);
      if (despMatch && method === 'PATCH') {
        const body = await readBody(req);
        return sendJson(res, 200, store.actualizarDespacho(despMatch[1], body));
      }

      const expMatch = p.match(/^\/api\/export\/(ventas|inventario|comprobantes|despachos)$/);
      if (expMatch && method === 'GET') {
        const csv = store.exportarCSV(expMatch[1]);
        res.writeHead(200, {
          'Content-Type': 'text/csv; charset=utf-8',
          'Content-Disposition': `attachment; filename="esquina_ahorro_${expMatch[1]}.csv"`,
        });
        return res.end(csv);
      }

      if (p === '/api/demo/reset' && method === 'POST') {
        store.initDb(true);
        return sendJson(res, 200, { ok: true, mensaje: 'Base de datos restaurada a estado inicial' });
      }

      if (p.startsWith('/api/')) {
        return sendJson(res, 404, { error: 'Endpoint no encontrado' });
      }

      serveStatic(res, p);
    } catch (err) {
      sendJson(res, 400, { error: err.message || 'Error procesando la solicitud' });
    }
  });
}

if (require.main === module) {
  const server = createServer();
  server.listen(PORT, () => {
    console.log(`\n  Minimarket "La Esquina del Ahorro S.A.C." - Sistema Integral BI + Operaciones`);
    console.log(`  Servidor activo en: http://localhost:${PORT}\n`);
  });
}

module.exports = { createServer };
