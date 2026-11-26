const test = require("node:test");
const assert = require("node:assert/strict");
const http = require("node:http");
const app = require("../src/index");

function request(server, method, path, body = null) {
  return new Promise((resolve, reject) => {
    const addr = server.address();
    const payload = body ? JSON.stringify(body) : null;
    const req = http.request(
      {
        hostname: "127.0.0.1",
        port: addr.port,
        path,
        method,
        headers: payload
          ? {
              "Content-Type": "application/json",
              "Content-Length": Buffer.byteLength(payload),
            }
          : {},
      },
      (res) => {
        let data = "";
        res.on("data", (chunk) => (data += chunk));
        res.on("end", () => {
          let json = null;
          try {
            json = JSON.parse(data);
          } catch (_) {}
          resolve({ status: res.statusCode, body: data, json });
        });
      }
    );
    req.on("error", reject);
    if (payload) req.write(payload);
    req.end();
  });
}

test("PROYECTO_PYTHON Microservicio Node.js — Health, Swagger y Endpoints IA", async (t) => {
  const server = app.listen(0);
  t.after(() => server.close());

  await t.test("GET /api/v1/health responde ok", async () => {
    const res = await request(server, "GET", "/api/v1/health");
    assert.equal(res.status, 200);
    assert.equal(res.json.status, "ok");
  });

  await t.test("GET /api-docs sirve Swagger UI públicamente", async () => {
    const res = await request(server, "GET", "/api-docs/");
    assert.equal(res.status, 200);
    assert.match(res.body, /Swagger UI/);
  });

  await t.test("POST /api/v1/analizar-gastos diferencia cuentas propias y del grupo", async () => {
    const res = await request(server, "POST", "/api/v1/analizar-gastos", {
      usuario: "Cata",
      rol: "usuario",
      cuentas: [
        { id: 1, servicio: "Celular", mes: "noviembre", valor: 100000, vence: "2026-11-25", pagada: false, alcance: "grupo" },
        { id: 2, servicio: "Luz", mes: "noviembre", valor: 90000, vence: "2026-11-20", pagada: false, alcance: "propia" },
      ],
    });
    assert.equal(res.status, 200);
    assert.equal(res.json.metricas.pendiente_grupo, 100000);
    assert.equal(res.json.metricas.pendiente_propias, 90000);
  });

  await t.test("POST /api/v1/interpretar-cuenta extrae campos desde lenguaje natural", async () => {
    const res = await request(server, "POST", "/api/v1/interpretar-cuenta", {
      texto: "Factura de Celular de diciembre por 100000 que vence el 2026-12-25",
      servicios_disponibles: ["Agua", "Celular", "Luz"],
    });
    assert.equal(res.status, 200);
    assert.equal(res.json.cuenta_extraida.servicio, "Celular");
    assert.equal(res.json.cuenta_extraida.valor, 100000);
  });
});
