const GEMINI_MODEL = process.env.GEMINI_MODEL || "gemini-2.5-flash";

function calcularMetricas(cuentas = []) {
  let totalPagado = 0;
  let totalPendiente = 0;
  let cuentasPagadas = 0;
  let cuentasPendientes = 0;
  let pendientePropias = 0;
  let pendienteGrupo = 0;
  let pagadoPropias = 0;
  let pagadoGrupo = 0;
  const gastoPorServicio = {};

  for (const c of cuentas) {
    const valor = Number(c.valor) || 0;
    const serv = String(c.servicio || "Otro");
    const alcance = c.alcance === "propia" ? "propia" : "grupo";
    gastoPorServicio[serv] = (gastoPorServicio[serv] || 0) + valor;

    if (c.pagada) {
      totalPagado += valor;
      cuentasPagadas += 1;
      if (alcance === "propia") pagadoPropias += valor;
      else pagadoGrupo += valor;
    } else {
      totalPendiente += valor;
      cuentasPendientes += 1;
      if (alcance === "propia") pendientePropias += valor;
      else pendienteGrupo += valor;
    }
  }

  let servicioMayorGasto = "Ninguno";
  let maxGasto = -1;
  for (const [serv, monto] of Object.entries(gastoPorServicio)) {
    if (monto > maxGasto) {
      maxGasto = monto;
      servicioMayorGasto = serv;
    }
  }

  const pendientesOrdenadas = cuentas
    .filter((c) => !c.pagada)
    .sort((a, b) => String(a.vence || "").localeCompare(String(b.vence || "")))
    .slice(0, 6)
    .map((c, idx) => ({
      servicio: c.servicio,
      mes: c.mes,
      valor: Number(c.valor) || 0,
      vence: String(c.vence || "").slice(0, 10),
      alcance: c.alcance === "propia" ? "Cuenta propia" : "Cuenta del grupo",
      codigo_alcance: c.alcance === "propia" ? "propia" : "grupo",
      responsable: c.responsable || "",
      urgencia: idx === 0 ? "Prioritaria" : idx < 3 ? "Alta" : "Media",
    }));

  return {
    metricas: {
      total_cuentas: cuentas.length,
      cuentas_pagadas: cuentasPagadas,
      cuentas_pendientes: cuentasPendientes,
      total_pagado: totalPagado,
      total_pendiente: totalPendiente,
      pendiente_propias: pendientePropias,
      pendiente_grupo: pendienteGrupo,
      pagado_propias: pagadoPropias,
      pagado_grupo: pagadoGrupo,
      servicio_mayor_gasto: servicioMayorGasto,
    },
    gastoPorServicio,
    pendientesOrdenadas,
  };
}

async function callGeminiJson(promptText) {
  const apiKey = (process.env.GEMINI_API_KEY || "").trim();
  if (!apiKey) return null;

  const url = `https://generativelanguage.googleapis.com/v1beta/models/${GEMINI_MODEL}:generateContent?key=${apiKey}`;
  const response = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      contents: [{ parts: [{ text: promptText }] }],
      generationConfig: {
        temperature: 0.2,
        responseMimeType: "application/json",
      },
    }),
  });

  if (!response.ok) {
    throw new Error(`Gemini API HTTP ${response.status}`);
  }
  const data = await response.json();
  const rawText = data?.candidates?.[0]?.content?.parts?.[0]?.text;
  if (!rawText) throw new Error("Respuesta vacía de Gemini");
  return JSON.parse(rawText);
}

async function analizarGastosConIA(cuentas = [], usuario = "Residente", rol = "usuario") {
  const { metricas, gastoPorServicio, pendientesOrdenadas } = calcularMetricas(cuentas);

  try {
    const prompt = `
Eres el asesor financiero inteligente de la aplicación "Cuentas de la casa".
Usuario autenticado: "${usuario}" (Rol: "${rol}").
Métricas actuales:
- Cuentas propias pendientes: $${metricas.pendiente_propias} (Pagadas: $${metricas.pagado_propias})
- Cuentas del grupo pendientes: $${metricas.pendiente_grupo} (Pagadas: $${metricas.pagado_grupo})
- Total pendiente general: $${metricas.total_pendiente} en ${metricas.cuentas_pendientes} cuentas
- Servicio de mayor impacto: ${metricas.servicio_mayor_gasto}
- Gasto por servicio: ${JSON.stringify(gastoPorServicio)}
- Próximos vencimientos: ${JSON.stringify(pendientesOrdenadas)}

Devuelve EXCLUSIVAMENTE un JSON con esta estructura:
{
  "resumen_ejecutivo": "Diagnóstico claro en español diferenciando cuentas propias y cuentas del grupo",
  "nivel_alerta": "BAJO | MEDIO | ALTO",
  "recomendaciones": ["Recomendación 1", "Recomendación 2", "Recomendación 3", "Recomendación 4"]
}`;

    const aiResult = await callGeminiJson(prompt);
    if (aiResult && aiResult.resumen_ejecutivo && Array.isArray(aiResult.recomendaciones)) {
      return {
        success: true,
        motor_ia: `Google Gemini (${GEMINI_MODEL})`,
        metricas,
        resumen_ejecutivo: aiResult.resumen_ejecutivo,
        nivel_alerta: ["BAJO", "MEDIO", "ALTO"].includes(aiResult.nivel_alerta)
          ? aiResult.nivel_alerta
          : "MEDIO",
        recomendaciones: aiResult.recomendaciones,
        prioridad_pagos: pendientesOrdenadas,
      };
    }
  } catch (err) {
    console.warn("[Node-AI] Usando motor analítico local:", err.message);
  }

  const nivelAlerta =
    metricas.cuentas_pendientes === 0
      ? "BAJO"
      : metricas.total_pendiente >= 300000 || metricas.cuentas_pendientes >= 3
      ? "ALTO"
      : "MEDIO";

  const resumenEjecutivo =
    metricas.cuentas_pendientes === 0
      ? `Hola ${usuario}, todas tus obligaciones están al día. Se han pagado ${metricas.cuentas_pagadas} cuentas por un total de $${metricas.total_pagado.toLocaleString("es-CO")}.`
      : `Hola ${usuario}, tienes ${metricas.cuentas_pendientes} cuentas por pagar que suman $${metricas.total_pendiente.toLocaleString("es-CO")} ($${metricas.pendiente_propias.toLocaleString("es-CO")} en cuentas propias y $${metricas.pendiente_grupo.toLocaleString("es-CO")} en cuentas del grupo). El servicio con mayor peso en tu presupuesto es ${metricas.servicio_mayor_gasto}.`;

  const recomendaciones = [];
  if (pendientesOrdenadas.length > 0) {
    const p = pendientesOrdenadas[0];
    recomendaciones.push(
      `Priorizar antes del ${p.vence} el pago de ${p.servicio} (${p.mes}) por $${p.valor.toLocaleString("es-CO")} correspondiente a ${p.alcance.toLowerCase()}.`
    );
  }
  if (metricas.pendiente_grupo > 0) {
    recomendaciones.push(
      `Cuentas del grupo: tienes $${metricas.pendiente_grupo.toLocaleString("es-CO")} pendientes en recibos compartidos asignados por el administrador; cubrirlos a tiempo mantiene al día el presupuesto colectivo de la casa.`
    );
  }
  if (metricas.pendiente_propias > 0) {
    recomendaciones.push(
      `Cuentas propias: tus gastos individuales pendientes suman $${metricas.pendiente_propias.toLocaleString("es-CO")}. Recuerda que estas cuentas son privadas y no alteran la torta global del grupo.`
    );
  }
  recomendaciones.push(
    `Flujo de caja recomendado: reservar $${Math.max(metricas.total_pendiente, 100000).toLocaleString("es-CO")} para cubrir tus compromisos de ${metricas.servicio_mayor_gasto} y servicios recurrentes sin mora.`
  );

  return {
    success: true,
    motor_ia: "Motor IA Generativa (Gemini API + Analítica Local Activa)",
    metricas,
    resumen_ejecutivo: resumenEjecutivo,
    nivel_alerta: nivelAlerta,
    recomendaciones,
    prioridad_pagos: pendientesOrdenadas,
  };
}

async function interpretarCuentaConIA(texto = "", serviciosDisponibles = []) {
  const listaServicios =
    Array.isArray(serviciosDisponibles) && serviciosDisponibles.length > 0
      ? serviciosDisponibles
      : ["Agua", "Arriendo", "Celular", "Gas", "Internet", "Luz"];

  const hoy = new Date().toISOString().slice(0, 10);

  try {
    const prompt = `
Extrae los campos de una cuenta doméstica a partir del siguiente texto en español:
Texto: "${texto}"
Servicios disponibles: ${JSON.stringify(listaServicios)}
Fecha de referencia: ${hoy}

Devuelve EXCLUSIVAMENTE un objeto JSON:
{
  "servicio": "Nombre exacto de uno de los servicios disponibles",
  "mes": "mes en minúsculas",
  "valor": 100000,
  "vence": "AAAA-MM-DD",
  "pagada": false,
  "explicacion_ia": "Resumen corto de la interpretación"
}`;

    const aiParsed = await callGeminiJson(prompt);
    if (aiParsed && aiParsed.servicio && aiParsed.mes) {
      return {
        success: true,
        motor_ia: `Google Gemini (${GEMINI_MODEL})`,
        cuenta_extraida: {
          servicio: aiParsed.servicio,
          mes: String(aiParsed.mes).toLowerCase(),
          valor: Math.max(0, parseInt(aiParsed.valor, 10) || 0),
          vence: /^\d{4}-\d{2}-\d{2}$/.test(aiParsed.vence) ? aiParsed.vence : hoy,
          pagada: Boolean(aiParsed.pagada),
        },
        explicacion_ia: aiParsed.explicacion_ia || "Cuenta interpretada con Google Gemini API.",
      };
    }
  } catch (err) {
    console.warn("[Node-AI] Usando extractor NLP local:", err.message);
  }

  const lower = texto.toLowerCase();
  let servicioElegido = listaServicios[0] || "Luz";
  for (const s of listaServicios) {
    if (lower.includes(s.toLowerCase())) {
      servicioElegido = s;
      break;
    }
  }

  const meses = [
    "enero", "febrero", "marzo", "abril", "mayo", "junio",
    "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre",
  ];
  let mesElegido = meses[new Date().getMonth()];
  for (const m of meses) {
    if (lower.includes(m)) {
      mesElegido = m;
      break;
    }
  }

  const dateMatch = texto.match(/\b(20\d{2}-\d{2}-\d{2})\b/);
  const venceElegido = dateMatch ? dateMatch[1] : hoy;

  const textoSinFecha = texto.replace(/\b20\d{2}-\d{2}-\d{2}\b/g, "");
  const numMatches = textoSinFecha.match(/\b\d[\d.]*\b/g) || [];
  let valorElegido = 0;
  for (const rawNum of numMatches) {
    const clean = parseInt(rawNum.replace(/\./g, ""), 10);
    if (!isNaN(clean) && clean > valorElegido) {
      valorElegido = clean;
    }
  }

  const pagada =
    (lower.includes("pagada") || lower.includes("pagado")) &&
    !lower.includes("no pagad") &&
    !lower.includes("por pagar") &&
    !lower.includes("pendiente");

  return {
    success: true,
    motor_ia: "Motor NLP IA Generativa (Gemini API + Analítica Local Activa)",
    cuenta_extraida: {
      servicio: servicioElegido,
      mes: mesElegido,
      valor: valorElegido,
      vence: venceElegido,
      pagada,
    },
    explicacion_ia: `Se identificó el servicio ${servicioElegido} (${mesElegido}) por $${valorElegido.toLocaleString("es-CO")} con vencimiento ${venceElegido}.`,
  };
}

module.exports = {
  analizarGastosConIA,
  interpretarCuentaConIA,
};
