require("dotenv").config();
const express = require("express");
const cors = require("cors");
const swaggerUi = require("swagger-ui-express");
const openApiSpec = require("./openapi");
const { analizarGastosConIA, interpretarCuentaConIA } = require("./aiService");

const app = express();
const PORT = process.env.PORT || 3001;

app.use(cors());
app.use(express.json({ limit: "2mb" }));

app.get("/api-docs.json", (req, res) => {
  res.json(openApiSpec);
});

app.use(
  "/api-docs",
  swaggerUi.serve,
  swaggerUi.setup(openApiSpec, {
    customSiteTitle: "Swagger UI — Microservicio IA Cuentas de la Casa",
    swaggerOptions: {
      persistAuthorization: true,
      displayRequestDuration: true,
    },
  })
);

app.get("/", (req, res) => {
  res.redirect("/api-docs");
});

app.get("/api/v1/health", (req, res) => {
  const geminiConfigured = Boolean((process.env.GEMINI_API_KEY || "").trim());
  res.json({
    status: "ok",
    service: "cuentas-node-ai-service",
    version: "2.0.0",
    ai_provider: geminiConfigured
      ? "Google Gemini API (gemini-2.5-flash)"
      : "Motor IA Híbrido (Gemini API + Respaldo Inteligente Local)",
    gemini_configured: geminiConfigured,
    swagger_url: "/api-docs",
    timestamp: new Date().toISOString(),
  });
});

app.post("/api/v1/analizar-gastos", async (req, res) => {
  try {
    const { cuentas, usuario, rol } = req.body || {};
    if (!Array.isArray(cuentas)) {
      return res.status(400).json({
        success: false,
        error: "Se requiere el arreglo 'cuentas'.",
      });
    }
    const resultado = await analizarGastosConIA(cuentas, usuario, rol);
    return res.json(resultado);
  } catch (error) {
    return res.status(500).json({
      success: false,
      error: "Error interno procesando el análisis con IA.",
      details: error.message,
    });
  }
});

app.post("/api/v1/interpretar-cuenta", async (req, res) => {
  try {
    const { texto, servicios_disponibles } = req.body || {};
    if (!texto || typeof texto !== "string" || !texto.trim()) {
      return res.status(400).json({
        success: false,
        error: "El campo 'texto' es obligatorio.",
      });
    }
    const resultado = await interpretarCuentaConIA(texto.trim(), servicios_disponibles);
    return res.json(resultado);
  } catch (error) {
    return res.status(500).json({
      success: false,
      error: "Error interno interpretando la cuenta con IA.",
      details: error.message,
    });
  }
});

if (require.main === module) {
  app.listen(PORT, "0.0.0.0", () => {
    console.log(`[Node-AI] Microservicio corriendo en http://0.0.0.0:${PORT}`);
    console.log(`[Node-AI] Swagger/OpenAPI público en http://localhost:${PORT}/api-docs`);
  });
}

module.exports = app;
