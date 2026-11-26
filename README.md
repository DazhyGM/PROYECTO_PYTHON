# Cuentas de la casa — Gestor de Cuentas y Recibos del Hogar (Django + Microservicio Node.js + IA Generativa + Docker Compose)

Para no olvidar la luz, el agua, el arriendo y el resto.
- `mysite` es la configuración de Django.
- `cuentas` es la aplicación web principal con gestión de roles (`Administrador` y `Usuario normal`), separación de `Cuentas propias` y `Cuentas del grupo`, y tableros visuales.
- `node-ai-service` es el microservicio en **Node.js + Express** (`:3001`) con documentación **Swagger / OpenAPI 3.0 pública** (`/api-docs`) e integración con **IA Generativa (Google Gemini API)** consumido por Django en `/cuentas/ia/`.

---

## 1. Cómo correrla con Docker Compose (Recomendado)

Levanta simultáneamente el contenedor **Django (`cuentas_django_app` en `:8000`)** y el **Microservicio Node.js + IA (`cuentas_node_ai` en `:3001`)**:

```bat
docker compose up -d --build
```

- **Aplicación Web Django:** http://127.0.0.1:8000/cuentas/
- **Asesor Financiero IA (Django → Node.js):** http://127.0.0.1:8000/cuentas/ia/
- **Swagger / OpenAPI 3.0 Público (Node.js):** http://127.0.0.1:3001/api-docs

---

## 2. Cómo correrla en entorno local (sin Docker)

```bat
1. Iniciar microservicio Node.js:
   cd node-ai-service && npm install && npm start
2. Crear y activar entorno virtual Python:
   py -m venv venv && venv\Scripts\activate
3. Instalar dependencias y migrar:
   pip install -r requirements.txt && python manage.py migrate
4. Ejecutar servidor Django:
   python manage.py runserver
```

---

## 3. Rutas y Endpoints del Sistema

| Dirección | Qué muestra |
| --- | --- |
| `/` | Redirige a `/cuentas/` |
| `/cuentas/` | Tablero de Inicio (`Cuentas propias`, `Cuentas del grupo` y tabla de `Pendientes`) |
| `/cuentas/ia/` | **Asesor IA (Integración Django → Node.js):** diagnóstico financiero IA y creación en lenguaje natural |
| `/cuentas/ia/crear-natural/` | Recibe la descripción en lenguaje natural, consulta Node.js + IA y registra la cuenta |
| `/cuentas/servicios/` | Catálogo de servicios del hogar |
| `/cuentas/lista/` | Cuentas del usuario con acciones para ver, marcar pagada, editar y borrar |
| `/cuentas/nueva/` | Formulario para crear una cuenta propia |
| `/cuentas/pagadas/` | Historial de cuentas pagadas y su total |
| `/cuentas/usuarios/` | Panel exclusivo del Administrador (dashboard del grupo y asignación de cuentas) |
| `http://127.0.0.1:3001/api-docs` | **Swagger UI Público (OpenAPI 3.0.3)** del microservicio Node.js |
| `http://127.0.0.1:3001/api/v1/health` | Estado de salud del microservicio Node.js y motor de IA |
| `http://127.0.0.1:3001/api/v1/analizar-gastos` | Endpoint REST que analiza cuentas propias y del grupo con IA Generativa |
| `http://127.0.0.1:3001/api/v1/interpretar-cuenta` | Endpoint REST que estructura una cuenta desde texto en lenguaje natural |
