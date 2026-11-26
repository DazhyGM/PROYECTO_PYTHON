const openApiSpec = {
  openapi: "3.0.3",
  info: {
    title: "Cuentas de la Casa — Microservicio Node.js & IA Generativa",
    version: "2.0.0",
    description:
      "API RESTful pública del microservicio Node.js para el **Gestor de Cuentas y Recibos del Hogar** (`PROYECTO_PYTHON`). Se integra con la aplicación web Django (`cuentas_django_app`) para analizar **cuentas propias** y **cuentas del grupo**, generar recomendaciones financieras mediante **IA Generativa (Google Gemini API)** e interpretar recibos escritos en lenguaje natural.",
    contact: {
      name: "UNINPAHU — Ingeniería de Software (Kevin Sabogal, Brayan Sepulveda, Diana Ramirez)",
    },
  },
  servers: [
    {
      url: "/",
      description: "Servidor Activo (AWS Cloud / Docker Compose / Local :3001)",
    },
  ],
  tags: [
    {
      name: "Salud del Microservicio",
      description: "Monitoreo operativo del contenedor Node.js y estado del proveedor de IA",
    },
    {
      name: "IA Generativa — Cuentas Propias y del Grupo",
      description: "Endpoints consumidos por Django para diagnóstico financiero y registro en lenguaje natural",
    },
  ],
  paths: {
    "/api/v1/health": {
      get: {
        tags: ["Salud del Microservicio"],
        summary: "Verifica el estado del microservicio Node.js y el motor de IA Generativa",
        operationId: "getHealth",
        responses: {
          "200": {
            description: "Microservicio operativo",
            content: {
              "application/json": {
                schema: { $ref: "#/components/schemas/HealthResponse" },
              },
            },
          },
        },
      },
    },
    "/api/v1/analizar-gastos": {
      post: {
        tags: ["IA Generativa — Cuentas Propias y del Grupo"],
        summary: "Analiza las cuentas propias y del grupo con IA Generativa",
        description:
          "Recibe desde Django el perfil del usuario autenticado (`administrador` o `usuario`) junto con sus cuentas visibles (`propia` y `grupo`), y retorna un diagnóstico ejecutivo con IA, balance por alcance, nivel de alerta y recomendaciones personalizadas.",
        operationId: "analizarGastos",
        requestBody: {
          required: true,
          content: {
            "application/json": {
              schema: { $ref: "#/components/schemas/AnalizarGastosRequest" },
              example: {
                usuario: "Cata",
                rol: "usuario",
                cuentas: [
                  {
                    id: 1,
                    servicio: "Celular",
                    mes: "noviembre",
                    valor: 100000,
                    vence: "2026-11-25",
                    pagada: false,
                    alcance: "grupo",
                    responsable: "Cata",
                  },
                  {
                    id: 2,
                    servicio: "Internet",
                    mes: "noviembre",
                    valor: 90000,
                    vence: "2026-11-18",
                    pagada: true,
                    alcance: "propia",
                    responsable: "Cata",
                  },
                ],
              },
            },
          },
        },
        responses: {
          "200": {
            description: "Análisis financiero generado correctamente",
            content: {
              "application/json": {
                schema: { $ref: "#/components/schemas/AnalizarGastosResponse" },
              },
            },
          },
          "400": {
            description: "Solicitud inválida: se requiere el arreglo 'cuentas'",
          },
        },
      },
    },
    "/api/v1/interpretar-cuenta": {
      post: {
        tags: ["IA Generativa — Cuentas Propias y del Grupo"],
        summary: "Extrae los campos de una cuenta desde texto en lenguaje natural usando IA",
        description:
          "Recibe una descripción en lenguaje natural (ej. *'Llegó el recibo de Luz de diciembre por 95000 que vence el 2026-12-18'*) y devuelve el JSON estructurado con servicio, mes, valor, fecha AAAA-MM-DD y estado.",
        operationId: "interpretarCuenta",
        requestBody: {
          required: true,
          content: {
            "application/json": {
              schema: { $ref: "#/components/schemas/InterpretarCuentaRequest" },
              example: {
                texto: "Recibo de Celular de diciembre por 100000 que vence el 2026-12-25 pendiente por pagar",
                servicios_disponibles: ["Agua", "Arriendo", "Celular", "Gas", "Internet", "Luz"],
              },
            },
          },
        },
        responses: {
          "200": {
            description: "Campos extraídos por la IA",
            content: {
              "application/json": {
                schema: { $ref: "#/components/schemas/InterpretarCuentaResponse" },
              },
            },
          },
          "400": {
            description: "El campo 'texto' es obligatorio",
          },
        },
      },
    },
  },
  components: {
    schemas: {
      HealthResponse: {
        type: "object",
        properties: {
          status: { type: "string", example: "ok" },
          service: { type: "string", example: "cuentas-node-ai-service" },
          version: { type: "string", example: "2.0.0" },
          ai_provider: { type: "string", example: "Google Gemini (gemini-2.5-flash)" },
          gemini_configured: { type: "boolean", example: true },
          swagger_url: { type: "string", example: "/api-docs" },
          timestamp: { type: "string", format: "date-time" },
        },
      },
      CuentaItem: {
        type: "object",
        required: ["servicio", "mes", "valor"],
        properties: {
          id: { type: "integer", example: 1 },
          servicio: { type: "string", example: "Celular" },
          mes: { type: "string", example: "noviembre" },
          valor: { type: "integer", example: 100000 },
          vence: { type: "string", example: "2026-11-25" },
          pagada: { type: "boolean", example: false },
          alcance: { type: "string", enum: ["propia", "grupo"], example: "grupo" },
          responsable: { type: "string", example: "Cata" },
        },
      },
      AnalizarGastosRequest: {
        type: "object",
        required: ["cuentas"],
        properties: {
          usuario: { type: "string", example: "Cata" },
          rol: { type: "string", enum: ["administrador", "usuario"], example: "usuario" },
          cuentas: {
            type: "array",
            items: { $ref: "#/components/schemas/CuentaItem" },
          },
        },
      },
      AnalizarGastosResponse: {
        type: "object",
        properties: {
          success: { type: "boolean", example: true },
          motor_ia: { type: "string", example: "Google Gemini (gemini-2.5-flash)" },
          metricas: {
            type: "object",
            properties: {
              total_cuentas: { type: "integer", example: 3 },
              cuentas_pagadas: { type: "integer", example: 1 },
              cuentas_pendientes: { type: "integer", example: 2 },
              total_pagado: { type: "integer", example: 90000 },
              total_pendiente: { type: "integer", example: 200000 },
              pendiente_propias: { type: "integer", example: 100000 },
              pendiente_grupo: { type: "integer", example: 100000 },
              servicio_mayor_gasto: { type: "string", example: "Celular" },
            },
          },
          resumen_ejecutivo: { type: "string" },
          nivel_alerta: { type: "string", enum: ["BAJO", "MEDIO", "ALTO"] },
          recomendaciones: {
            type: "array",
            items: { type: "string" },
          },
          prioridad_pagos: {
            type: "array",
            items: {
              type: "object",
              properties: {
                servicio: { type: "string" },
                mes: { type: "string" },
                valor: { type: "integer" },
                vence: { type: "string" },
                alcance: { type: "string" },
                responsable: { type: "string" },
                urgencia: { type: "string" },
              },
            },
          },
        },
      },
      InterpretarCuentaRequest: {
        type: "object",
        required: ["texto"],
        properties: {
          texto: { type: "string", example: "Recibo de Luz de diciembre por 92000 vence el 2026-12-20" },
          servicios_disponibles: {
            type: "array",
            items: { type: "string" },
          },
        },
      },
      InterpretarCuentaResponse: {
        type: "object",
        properties: {
          success: { type: "boolean", example: true },
          motor_ia: { type: "string" },
          cuenta_extraida: {
            type: "object",
            properties: {
              servicio: { type: "string" },
              mes: { type: "string" },
              valor: { type: "integer" },
              vence: { type: "string" },
              pagada: { type: "boolean" },
            },
          },
          explicacion_ia: { type: "string" },
        },
      },
    },
  },
};

module.exports = openApiSpec;
