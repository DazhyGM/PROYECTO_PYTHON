# -*- coding: utf-8 -*-
"""Genera el Entregable actualizado en Word (SRS + Microservicio Node.js + Swagger + IA + Docker Compose)."""

from pathlib import Path
import math

from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parent
FIG = ROOT / "figuras"
FIG.mkdir(exist_ok=True)

VERDE = (29, 107, 79)
VERDE_OSCURO = (15, 48, 40)
VERDE_CLARO = (231, 243, 236)
VERDE_MEDIO = (60, 179, 113)
AMBAR = (224, 177, 90)
AMBAR_CLARO = (251, 243, 228)
ROJO = (157, 52, 31)
ROJO_CLARO = (253, 236, 234)
TINTA = (30, 36, 48)
SUAVE = (92, 101, 112)
LINEA = (212, 204, 190)
BLANCO = (255, 253, 248)
PAPEL = (244, 241, 234)
AZUL = (36, 84, 130)
AZUL_CLARO = (232, 240, 248)
MORADO = (92, 62, 122)
MORADO_CLARO = (243, 236, 248)


def fuente(size, bold=False):
    nombre = "segoeuib.ttf" if bold else "segoeui.ttf"
    return ImageFont.truetype(rf"C:\Windows\Fonts\{nombre}", size)


def medida(draw, text, font):
    caja = draw.textbbox((0, 0), text, font=font)
    return caja[2] - caja[0], caja[3] - caja[1]


def envolver(draw, text, font, ancho):
    lineas = []
    actual = ""
    for palabra in text.split():
        prueba = palabra if not actual else actual + " " + palabra
        if medida(draw, prueba, font)[0] <= ancho:
            actual = prueba
        else:
            if actual:
                lineas.append(actual)
            actual = palabra
    if actual:
        lineas.append(actual)
    return lineas or [""]


def texto(draw, x, y, text, font, fill, anchor="lt"):
    draw.text((x, y), text, font=font, fill=fill, anchor=anchor)


def texto_centro(draw, cx, cy, lineas, font, fill, inter=4):
    alturas = [medida(draw, linea, font)[1] for linea in lineas]
    total = sum(alturas) + inter * (len(lineas) - 1)
    y = cy - total / 2
    for linea_t, alto in zip(lineas, alturas):
        texto(draw, cx, y + alto / 2, linea_t, font, fill, "mm")
        y += alto + inter


def encabezado(draw, w, titulo_txt, subtitulo):
    draw.rectangle([0, 0, w, 78], fill=VERDE_OSCURO)
    draw.rectangle([0, 78, w, 84], fill=VERDE_MEDIO)
    texto(draw, 28, 18, titulo_txt, fuente(25, True), BLANCO)
    texto(draw, 28, 50, subtitulo, fuente(14), (214, 228, 220))


def redondeado(draw, caja_coords, radio, fill, outline, ancho=2):
    draw.rounded_rectangle(caja_coords, radius=radio, fill=fill, outline=outline, width=ancho)


def actor(draw, x, y, nombre, color):
    draw.ellipse([x - 16, y - 58, x + 16, y - 26], outline=color, width=3)
    draw.line([x, y - 26, x, y + 18], fill=color, width=3)
    draw.line([x - 24, y - 8, x + 24, y - 8], fill=color, width=3)
    draw.line([x, y + 18, x - 20, y + 52], fill=color, width=3)
    draw.line([x, y + 18, x + 20, y + 52], fill=color, width=3)
    lineas = envolver(draw, nombre, fuente(15, True), 150)
    texto_centro(draw, x, y + 78, lineas, fuente(15, True), color, 2)


def ovalo(draw, cx, cy, w, h, texto_caso, fill, outline):
    draw.ellipse([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], fill=fill, outline=outline, width=2)
    lineas = envolver(draw, texto_caso, fuente(13, True), w - 34)
    texto_centro(draw, cx, cy, lineas, fuente(13, True), TINTA, 2)


def linea(draw, a, b, fill, ancho=2):
    draw.line([a, b], fill=fill, width=ancho)


def flecha(draw, a, b, fill, ancho=2):
    draw.line([a, b], fill=fill, width=ancho)
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    largo = 12
    p1 = (b[0] - largo * math.cos(ang - 0.4), b[1] - largo * math.sin(ang - 0.4))
    p2 = (b[0] - largo * math.cos(ang + 0.4), b[1] - largo * math.sin(ang + 0.4))
    draw.polygon([b, p1, p2], fill=fill)


def diagrama_casos():
    w, h = 2000, 1420
    im = Image.new("RGB", (w, h), PAPEL)
    d = ImageDraw.Draw(im)
    encabezado(
        d,
        w,
        "DIAGRAMA DE CASOS DE USO — CUENTAS DE LA CASA + MICROSERVICIO IA",
        "Usuario normal, Administrador, Microservicio Node.js (Swagger/OpenAPI) e IA Generativa",
    )
    redondeado(d, [250, 110, 1750, 1285], 24, BLANCO, VERDE_OSCURO, 3)
    texto(d, 1000, 134, "«system» Plataforma Cuentas de la casa (Django 5.2 + Microservicio Node.js / IA)", fuente(16, True), VERDE_OSCURO, "mt")

    propios = [
        (500, 210, "CU-01  Registrarse como usuario normal"),
        (500, 305, "CU-02  Iniciar sesión"),
        (500, 400, "CU-03  Consultar inicio (tortas propias y grupo)"),
        (500, 495, "CU-04  Consultar servicios y cuentas asignadas"),
        (500, 590, "CU-05  Crear cuenta propia"),
        (500, 685, "CU-06  Marcar una cuenta como pagada"),
        (500, 780, "CU-07  Editar o eliminar sus cuentas"),
        (500, 875, "CU-08  Consultar cuentas ya pagadas"),
        (500, 985, "CU-15  Solicitar diagnóstico financiero con IA (/cuentas/ia/)"),
        (500, 1095, "CU-16  Registrar cuenta en lenguaje natural con IA"),
    ]
    admin = [
        (1500, 240, "CU-09  Ver el dashboard agregado del grupo"),
        (1500, 355, "CU-10  Crear una cuenta del grupo"),
        (1500, 470, "CU-11  Asignar la cuenta a un usuario normal"),
        (1500, 585, "CU-12  Crear usuario normal"),
        (1500, 700, "CU-13  Consultar las cuentas de cada usuario"),
        (1500, 820, "CU-17  Explorar y probar API en Swagger público (:3001/api-docs)"),
    ]
    ia_casos = [
        (1500, 985, "CU-18  Analizar gastos en Microservicio Node.js + Gemini IA"),
        (1500, 1095, "CU-19  Extraer campos NLP de factura en Node.js + Gemini IA"),
    ]

    for cx, cy, texto_caso in propios:
        es_ia = "CU-15" in texto_caso or "CU-16" in texto_caso
        ovalo(d, cx, cy, 360, 80, texto_caso, AZUL_CLARO if es_ia else VERDE_CLARO, AZUL if es_ia else VERDE)
        linea(d, (150, 620), (cx - 180, cy), AZUL if es_ia else VERDE)

    for cx, cy, texto_caso in admin:
        es_sw = "CU-17" in texto_caso
        ovalo(d, cx, cy, 370, 92, texto_caso, AZUL_CLARO if es_sw else MORADO_CLARO, AZUL if es_sw else MORADO)
        linea(d, (1850, 490), (cx + 185, cy), AZUL if es_sw else MORADO)

    for cx, cy, texto_caso in ia_casos:
        ovalo(d, cx, cy, 370, 84, texto_caso, ROJO_CLARO, ROJO)
        linea(d, (1850, 1040), (cx + 185, cy), ROJO)

    ovalo(d, 1000, 1185, 360, 82, "CU-14  Validar servicio, valor y fecha", AMBAR_CLARO, (138, 90, 18))
    flecha(d, (680, 590), (840, 1150), (138, 90, 18))
    flecha(d, (1315, 355), (1160, 1150), (138, 90, 18))
    texto(d, 760, 830, "«include»", fuente(12, True), (138, 90, 18))
    texto(d, 1210, 740, "«include»", fuente(12, True), (138, 90, 18))

    # Flechas Django -> Node.js IA
    flecha(d, (680, 985), (1315, 985), ROJO, 2)
    texto(d, 1000, 966, "«include REST POST /api/v1/analizar-gastos»", fuente(12, True), ROJO, "mm")
    flecha(d, (680, 1095), (1315, 1095), ROJO, 2)
    texto(d, 1000, 1076, "«include REST POST /api/v1/interpretar-cuenta»", fuente(12, True), ROJO, "mm")

    actor(d, 130, 620, "Usuario normal", VERDE)
    actor(d, 1870, 490, "Administrador", MORADO)
    actor(d, 1870, 1040, "Google Gemini IA", ROJO)

    redondeado(d, [350, 1305, 1650, 1392], 12, BLANCO, LINEA)
    texto(d, 375, 1318, "Verde: usuario normal.  Morado: administrador.  Azul/Rojo: integración Django -> Microservicio Node.js (Swagger + IA Generativa).", fuente(14, True), TINTA)
    texto(d, 375, 1346, "CU-15 y CU-16 consumen el microservicio Node.js en el puerto 3001; Swagger/OpenAPI está disponible públicamente en /api-docs.", fuente(14), SUAVE)
    im.save(FIG / "casos_uso.png", quality=95)
    return FIG / "casos_uso.png"


def caja(draw, x, y, w, h, titulo_txt, lineas, fill, outline, estereotipo="«component»"):
    redondeado(draw, [x, y, x + w, y + h], 12, fill, outline, 2)
    draw.rectangle([x, y, x + w, y + 36], fill=outline)
    texto(draw, x + 12, y + 8, titulo_txt, fuente(15, True), BLANCO)
    texto(draw, x + w - 12, y + 46, estereotipo, fuente(11), outline, "ra")
    yy = y + 62
    for linea_txt in lineas:
        for envuelta in envolver(draw, linea_txt, fuente(13), w - 24):
            texto(draw, x + 12, yy, envuelta, fuente(13), TINTA)
            yy += 18


def diagrama_componentes():
    w, h = 2000, 1140
    im = Image.new("RGB", (w, h), PAPEL)
    d = ImageDraw.Draw(im)
    encabezado(
        d,
        w,
        "DIAGRAMA DE COMPONENTES — ARQUITECTURA MTV + MICROSERVICIO NODE.JS & IA",
        "Cliente web, Django (mysite + cuentas), Microservicio Node.js (Express + Swagger OpenAPI) y Google Gemini IA",
    )
    caja(
        d,
        40,
        120,
        350,
        430,
        "Cliente web (:8000)",
        [
            "Navegador del usuario",
            "Formularios HTML5 y CSS3",
            "Inicio (tortas propias y grupo),",
            "servicios, lista, panel de usuarios,",
            "perfil y vista Asesor IA (/cuentas/ia/)",
            "Cookie de sesión y token CSRF",
        ],
        AZUL_CLARO,
        AZUL,
    )
    caja(
        d,
        40,
        610,
        350,
        370,
        "Cliente Swagger (:3001)",
        [
            "Explorador público OpenAPI 3.0",
            "Ruta: http://localhost:3001/api-docs",
            "Esquema JSON: /api-docs.json",
            "Pruebas interactivas Try it out",
            "sobre endpoints REST de IA",
        ],
        AZUL_CLARO,
        AZUL,
    )
    caja(
        d,
        450,
        120,
        410,
        430,
        "Proyecto mysite (Django)",
        [
            "mysite/urls.py incluye /cuentas/",
            "settings.py: Django 5.2, idioma es,",
            "zona America/Bogota",
            "NODE_AI_SERVICE_URL (:3001)",
            "Middleware de sesión, CSRF",
            "y autenticación django.contrib.auth",
        ],
        (236, 236, 236),
        (70, 78, 88),
    )
    caja(
        d,
        920,
        120,
        620,
        520,
        "Aplicación cuentas (Django)",
        [
            "Enrutador cuentas/urls.py (incluye /ia/ y /ia/crear-natural/)",
            "Vistas: inicio, servicios, lista, crear, editar, borrar, marcar,",
            "entrar, registro, perfil, panel, asesor_ia, crear_con_ia",
            "Cliente HTTP REST JSON hacia Microservicio Node.js",
            "Plantillas DTL en templates/cuentas (incluye ia.html)",
            "Modelos: Rol, Usuario (administrador | usuario),",
            "Servicio y Cuenta (alcance propia | grupo)",
        ],
        VERDE_CLARO,
        VERDE,
    )
    caja(
        d,
        450,
        680,
        1090,
        330,
        "Microservicio Node.js — node-ai-service (Express :3001)",
        [
            "src/index.js: Servidor Express con CORS y rutas REST (/api/v1/health, /api/v1/analizar-gastos, /api/v1/interpretar-cuenta)",
            "src/openapi.js: Especificación pública Swagger / OpenAPI 3.0.3 expuesta en /api-docs y /api-docs.json",
            "src/aiService.js: Cálculo de métricas separadas (cuentas propias vs cuentas del grupo),",
            "integración con Google Gemini API (gemini-2.5-flash) y motor heurístico/NLP local de respaldo",
        ],
        MORADO_CLARO,
        MORADO,
        "«microservice»",
    )
    caja(
        d,
        1600,
        120,
        360,
        360,
        "Persistencia SQLite",
        [
            "Django ORM",
            "SQLite db.sqlite3 (Volumen Docker)",
            "Tablas: roles, cuentas_usuario,",
            "cuentas_servicio, cuentas_cuenta,",
            "auth_user y django_session",
        ],
        AMBAR_CLARO,
        (166, 92, 24),
        "«database»",
    )
    caja(
        d,
        1600,
        560,
        360,
        450,
        "IA Generativa & Docker",
        [
            "Google Gemini API (HTTPS REST)",
            "Modelo: gemini-2.5-flash",
            "Salida estructurada JSON",
            "--------------------",
            "Orquestación Docker Compose:",
            "• cuentas_django_app (:8000)",
            "• cuentas_node_ai (:3001)",
        ],
        ROJO_CLARO,
        ROJO,
        "«external / infra»",
    )

    flecha(d, (390, 300), (450, 300), AZUL, 3)
    texto(d, 420, 274, "HTTP", fuente(12, True), AZUL, "mm")
    flecha(d, (860, 330), (920, 330), VERDE, 3)
    texto(d, 890, 304, "dispatch", fuente(12, True), VERDE, "mm")
    flecha(d, (1540, 280), (1600, 280), (166, 92, 24), 3)
    texto(d, 1570, 254, "ORM", fuente(12, True), (166, 92, 24), "mm")

    # Swagger client -> Node.js microservice
    flecha(d, (390, 810), (450, 810), AZUL, 3)
    texto(d, 420, 782, "OpenAPI", fuente(11, True), AZUL, "mm")

    # Django cuentas -> Node.js microservice
    flecha(d, (1230, 640), (1230, 680), MORADO, 3)
    texto(d, 1365, 658, "REST JSON (:3001)", fuente(12, True), MORADO, "mm")

    # Node.js microservice -> Google Gemini IA
    flecha(d, (1540, 820), (1600, 820), ROJO, 3)
    texto(d, 1570, 792, "HTTPS", fuente(11, True), ROJO, "mm")

    texto(
        d,
        40,
        1075,
        "Arquitectura híbrida: Django gestiona autenticación, roles y persistencia SQLite, y delega el análisis de IA al microservicio Node.js documentado en Swagger.",
        fuente(15),
        SUAVE,
    )
    im.save(FIG / "componentes.png", quality=95)
    return FIG / "componentes.png"


def nodo(draw, x, y, w, h, titulo_txt, fill, outline):
    prof = 18
    draw.polygon([(x + prof, y), (x + w + prof, y), (x + w, y + prof), (x, y + prof)], fill=outline)
    draw.polygon([(x + w, y + prof), (x + w + prof, y), (x + w + prof, y + h), (x + w, y + h + prof)], fill=outline)
    redondeado(draw, [x, y + prof, x + w, y + h + prof], 8, fill, outline, 3)
    texto(draw, x + 16, y + prof + 12, titulo_txt, fuente(16, True), outline)


def diagrama_despliegue():
    w, h = 2000, 1180
    im = Image.new("RGB", (w, h), PAPEL)
    d = ImageDraw.Draw(im)
    encabezado(
        d,
        w,
        "DIAGRAMA DE DESPLIEGUE — DOCKER COMPOSE MULTICONTENEDOR & IA",
        "Contenedores cuentas_django_app (:8000) y cuentas_node_ai (:3001 + Swagger) orquestados con Docker Compose",
    )
    nodo(d, 40, 150, 430, 840, "«device» Equipo del usuario", AZUL_CLARO, AZUL)
    redondeado(d, [70, 235, 440, 445], 10, BLANCO, AZUL, 2)
    texto_centro(d, 255, 295, ["Navegador Web (Django :8000)", "Chrome, Edge o Firefox"], fuente(15, True), TINTA)
    texto_centro(d, 255, 365, ["Inicio, servicios, cuentas,", "panel admin y vista Asesor IA"], fuente(14), SUAVE)

    redondeado(d, [70, 480, 440, 690], 10, BLANCO, AZUL, 2)
    texto_centro(d, 255, 540, ["Swagger UI Público (:3001)", "http://localhost:3001/api-docs"], fuente(15, True), TINTA)
    texto_centro(d, 255, 610, ["Documentación interactiva", "OpenAPI 3.0.3 del microservicio"], fuente(14), SUAVE)

    redondeado(d, [70, 725, 440, 920], 10, BLANCO, AZUL, 2)
    texto_centro(d, 255, 785, ["Sesión y CSRF"], fuente(15, True), TINTA)
    texto_centro(d, 255, 845, ["La cookie identifica al usuario", "y su rol (administrador | usuario)"], fuente(14), SUAVE)

    nodo(d, 660, 130, 1280, 940, "«device» Equipo anfitrión  ·  Docker Compose", (232, 246, 239), VERDE)

    # Contenedor 1: Django
    redondeado(d, [710, 215, 1890, 520], 14, BLANCO, VERDE, 3)
    texto(d, 734, 232, "«executionEnvironment» Contenedor cuentas_django_app (Python 3.14-slim · Puerto :8000)", fuente(16, True), VERDE)
    bloques_dj = [
        (735, 285, "Aplicación Django 5.2", "mysite + cuentas\nRoles y alcances"),
        (1115, 285, "Integración Node.js", "Cliente HTTP REST hacia\nhttp://node-ai-service:3001"),
        (1495, 285, "Arranque y Puerto", "migrate + runserver\n0.0.0.0:8000"),
    ]
    for x, y, tit, cuerpo in bloques_dj:
        redondeado(d, [x, y, x + 355, y + 115], 10, VERDE_CLARO, VERDE, 2)
        texto(d, x + 177, y + 24, tit, fuente(15, True), VERDE, "mt")
        texto_centro(d, x + 177, y + 72, cuerpo.split("\n"), fuente(14), TINTA)
    texto(d, 735, 435, "Depende de node-ai-service (depends_on) y monta el volumen persistente ./db.sqlite3:/app/db.sqlite3.", fuente(14), SUAVE)

    # Contenedor 2: Node.js + IA + Swagger
    redondeado(d, [710, 575, 1890, 860], 14, BLANCO, MORADO, 3)
    texto(d, 734, 592, "«executionEnvironment» Contenedor cuentas_node_ai (Node.js 22-alpine · Express · Puerto :3001)", fuente(16, True), MORADO)
    bloques_nd = [
        (735, 645, "API REST Express", "/api/v1/health\n/analizar-gastos\n/interpretar-cuenta"),
        (1115, 645, "Swagger / OpenAPI 3.0", "Disponible públicamente\nen /api-docs y /api-docs.json"),
        (1495, 645, "Motor IA Generativa", "Google Gemini API\n(gemini-2.5-flash)\n+ Fallback analítico local"),
    ]
    for x, y, tit, cuerpo in bloques_nd:
        redondeado(d, [x, y, x + 355, y + 130], 10, MORADO_CLARO, MORADO, 2)
        texto(d, x + 177, y + 24, tit, fuente(15, True), MORADO, "mt")
        texto_centro(d, x + 177, y + 80, cuerpo.split("\n"), fuente(13), TINTA)

    # Volumen SQLite
    redondeado(d, [710, 900, 1890, 1035], 14, AMBAR_CLARO, (166, 92, 24), 3)
    texto(d, 734, 920, "«artifact» db.sqlite3 (Volumen persistente montado en el anfitrión)", fuente(16, True), (166, 92, 24))
    texto(d, 734, 960, "Almacena usuarios, roles (administrador | usuario normal), servicios y cuentas (propias y del grupo).", fuente(15), TINTA)

    # Flechas de red
    flecha(d, (470, 340), (710, 340), VERDE_OSCURO, 3)
    redondeado(d, [495, 290, 640, 330], 8, BLANCO, VERDE_OSCURO, 2)
    texto(d, 567, 310, "HTTP :8000", fuente(13, True), VERDE_OSCURO, "mm")

    flecha(d, (470, 610), (710, 680), MORADO, 3)
    redondeado(d, [485, 575, 650, 615], 8, BLANCO, MORADO, 2)
    texto(d, 567, 595, "HTTP :3001/api-docs", fuente(12, True), MORADO, "mm")

    flecha(d, (1290, 520), (1290, 575), MORADO, 3)
    texto(d, 1435, 548, "REST JSON interno (Docker DNS)", fuente(13, True), MORADO, "mm")

    texto(d, 40, 1120, "Con 'docker compose up -d --build' se levantan y conectan automáticamente ambos contenedores.", fuente(16), SUAVE)
    im.save(FIG / "despliegue.png", quality=95)
    return FIG / "despliegue.png"


def diagrama_secuencia(nombre, titulo_txt, subtitulo, actores, mensajes, altura):
    w = 1900
    im = Image.new("RGB", (w, altura), PAPEL)
    d = ImageDraw.Draw(im)
    encabezado(d, w, titulo_txt, subtitulo)
    n = len(actores)
    margen = 120
    paso = (w - margen * 2) / (n - 1)
    xs = [margen + i * paso for i in range(n)]
    y0 = 130
    for x, nombre_actor in zip(xs, actores):
        ancho = max(170, medida(d, nombre_actor, fuente(15, True))[0] + 28)
        redondeado(d, [x - ancho / 2, y0, x + ancho / 2, y0 + 46], 8, VERDE_OSCURO, VERDE_OSCURO)
        texto(d, x, y0 + 23, nombre_actor, fuente(15, True), BLANCO, "mm")
        d.line([(x, y0 + 46), (x, altura - 40)], fill=(190, 184, 172), width=2)
    y = 220
    for tipo, *resto in mensajes:
        if tipo == "msg":
            origen, destino, etiqueta = resto
            x1, x2 = xs[origen], xs[destino]
            d.line([(x1, y), (x2, y)], fill=VERDE_OSCURO, width=2)
            punta = x2 - 10 if x2 > x1 else x2 + 10
            flecha(d, (x1, y), (punta, y), VERDE_OSCURO, 2)
            texto(d, (x1 + x2) / 2, y - 16, etiqueta, fuente(13), TINTA, "mm")
            y += 52
        elif tipo == "ret":
            origen, destino, etiqueta = resto
            x1, x2 = xs[origen], xs[destino]
            d.line([(x1, y), (x2, y)], fill=SUAVE, width=2)
            texto(d, (x1 + x2) / 2, y - 16, etiqueta, fuente(13), SUAVE, "mm")
            y += 48
        elif tipo == "alt":
            texto_alt = resto[0]
            redondeado(d, [70, y, w - 70, y + 36], 6, AMBAR_CLARO, (166, 92, 24), 2)
            texto(d, 88, y + 18, texto_alt, fuente(14, True), (120, 72, 12), "lm")
            y += 66
    im.save(FIG / nombre, quality=95)
    return FIG / nombre


def secuencias():
    a = diagrama_secuencia(
        "secuencia_acceso.png",
        "ANEXO A.1  SECUENCIA — REGISTRO E INICIO DE SESIÓN",
        "El alta crea un usuario normal. El inicio de sesión abre el tablero que corresponde al rol.",
        ["Persona", "Vista", "Auth Django", "Perfil Usuario"],
        [
            ("msg", 0, 1, "POST /cuentas/registro/  usuario y contraseña"),
            ("msg", 1, 2, "create_user y validate_password"),
            ("msg", 2, 3, "crear perfil con rol Usuario normal"),
            ("ret", 3, 1, "perfil listo"),
            ("msg", 1, 2, "login y abrir sesión"),
            ("ret", 2, 0, "redirige a Inicio"),
            ("alt", "Si el usuario ya existe, las contraseñas no coinciden o no cumplen las reglas"),
            ("ret", 1, 0, "vuelve al formulario con el mensaje de error"),
            ("alt", "Inicio de sesión en /cuentas/entrar/"),
            ("msg", 0, 1, "POST usuario y contraseña"),
            ("msg", 1, 2, "authenticate"),
            ("alt", "Credenciales válidas"),
            ("msg", 2, 0, "sesión iniciada y redirección a Inicio"),
            ("alt", "Credenciales inválidas"),
            ("ret", 1, 0, "Usuario o contraseña incorrectos"),
        ],
        1180,
    )
    b = diagrama_secuencia(
        "secuencia_usuario.png",
        "ANEXO A.2  SECUENCIA — USUARIO NORMAL",
        "Solo ve sus cuentas, marca como pagadas las suyas y crea cuentas propias.",
        ["Usuario normal", "Vista", "Consulta", "Cuenta"],
        [
            ("msg", 0, 1, "GET /cuentas/"),
            ("msg", 1, 2, "propias del usuario y cuentas del grupo asignadas a él"),
            ("ret", 2, 0, "dos tortas y tabla de pendientes, sin cuentas ajenas"),
            ("msg", 0, 1, "POST /cuentas/nueva/  servicio, mes, valor y fecha"),
            ("msg", 1, 3, "crear con alcance propia y usuario actual"),
            ("ret", 3, 0, "la cuenta no entra en los totales del grupo"),
            ("msg", 0, 1, "POST /cuentas/cuenta/<id>/pagar/"),
            ("msg", 1, 3, "buscar la cuenta del mismo usuario"),
            ("alt", "La cuenta es de ese usuario"),
            ("msg", 3, 0, "pagada = verdadero y vuelve a la lista"),
            ("alt", "La cuenta es de otra persona"),
            ("ret", 1, 0, "404. No se modifica."),
        ],
        1120,
    )
    c = diagrama_secuencia(
        "secuencia_admin.png",
        "ANEXO A.3  SECUENCIA — ADMINISTRADOR",
        "El panel agrega las cuentas del grupo, crea la cuenta y la asigna a un usuario normal.",
        ["Administrador", "Panel", "Perfil", "Cuenta"],
        [
            ("msg", 0, 1, "GET /cuentas/usuarios/"),
            ("msg", 1, 2, "¿el rol es administrador?"),
            ("alt", "No es administrador"),
            ("ret", 1, 0, "403 Sin permiso"),
            ("alt", "Sí es administrador"),
            ("msg", 1, 3, "resumen de todas las cuentas con alcance grupo"),
            ("ret", 3, 0, "torta: pagadas y por pagar, cantidad y valor"),
            ("msg", 0, 1, "POST destino, servicio, mes, valor y fecha"),
            ("msg", 1, 2, "el destino debe ser un usuario normal"),
            ("msg", 1, 3, "crear cuenta con alcance grupo y ese usuario"),
            ("ret", 3, 0, "la cuenta queda asignada y entra al dashboard del grupo"),
            ("alt", "El destino no es un usuario normal o faltan datos"),
            ("ret", 1, 0, "Elige un usuario del grupo y revisa el formulario"),
        ],
        1180,
    )
    d = diagrama_secuencia(
        "secuencia_ia.png",
        "ANEXO A.4  SECUENCIA — INTEGRACIÓN DJANGO -> MICROSERVICIO NODE.JS -> IA",
        "Django envía las cuentas visibles al microservicio Node.js (:3001) y procesa con IA Generativa.",
        ["Usuario", "Vista Django", "Microservicio Node.js", "Gemini IA / Motor"],
        [
            ("msg", 0, 1, "GET /cuentas/ia/"),
            ("msg", 1, 2, "GET /api/v1/health y POST /api/v1/analizar-gastos (JSON cuentas)"),
            ("msg", 2, 3, "Calcula métricas propias/grupo y solicita diagnóstico a Gemini IA"),
            ("ret", 3, 2, "JSON: resumen_ejecutivo, nivel_alerta, recomendaciones"),
            ("ret", 2, 1, "HTTP 200 JSON con análisis y priorización de pagos"),
            ("ret", 1, 0, "Renderiza tableros de diagnóstico IA y tabla de prioridad"),
            ("alt", "Registro de cuenta en lenguaje natural"),
            ("msg", 0, 1, "POST /cuentas/ia/crear-natural/ (texto libre del recibo)"),
            ("msg", 1, 2, "POST /api/v1/interpretar-cuenta (texto + servicios disponibles)"),
            ("msg", 2, 3, "Extrae {servicio, mes, valor, vence, pagada}"),
            ("ret", 3, 1, "JSON estructurado de la cuenta interpretada"),
            ("ret", 1, 0, "Crea Cuenta en SQLite y redirige al detalle"),
        ],
        1180,
    )
    return a, b, c, d


def sombrear_celda(celda, color):
    tc = celda._tc
    pr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), color)
    shd.set(qn("w:val"), "clear")
    pr.append(shd)


def poner_bordes(tabla_obj):
    tbl = tabla_obj._tbl
    pr = tbl.tblPr if tbl.tblPr is not None else OxmlElement("w:tblPr")
    borders = OxmlElement("w:tblBorders")
    for borde in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{borde}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "4")
        el.set(qn("w:color"), "E4DCCF")
        borders.append(el)
    pr.append(borders)


def parrafo(doc, texto_plano, estilo=None, bold=False, size=11, color=None, espacio=8, centro=False):
    p = doc.add_paragraph()
    if estilo:
        p.style = estilo
    if centro:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_after = Pt(espacio)
    pf.space_before = Pt(0)
    pf.line_spacing = 1.12
    run = p.add_run(texto_plano)
    run.bold = bold
    run.font.name = "Calibri"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor(*(color or (30, 36, 48)))
    return p


def viñeta(doc, texto_plano):
    p = doc.add_paragraph(style="List Bullet")
    p.clear()
    p.paragraph_format.space_after = Pt(3)
    run = p.add_run(texto_plano)
    run.font.name = "Calibri"
    run.font.size = Pt(11)
    run.font.color.rgb = RGBColor(30, 36, 48)
    return p


def titulo(doc, texto_plano, nivel):
    p = doc.add_heading(texto_plano, level=nivel)
    for run in p.runs:
        run.font.color.rgb = RGBColor(15, 48, 40)
        run.font.name = "Calibri"
    return p


def tabla(doc, encabezados, filas, anchos):
    t = doc.add_table(rows=1, cols=len(encabezados))
    t.autofit = False
    poner_bordes(t)
    for i, texto_h in enumerate(encabezados):
        celda = t.rows[0].cells[i]
        celda.text = ""
        p = celda.paragraphs[0]
        run = p.add_run(texto_h)
        run.bold = True
        run.font.name = "Calibri"
        run.font.size = Pt(10)
        run.font.color.rgb = RGBColor(255, 253, 248)
        sombrear_celda(celda, "0F3028")
        celda.width = Cm(anchos[i])
    for fila in filas:
        celdas = t.add_row().cells
        for i, valor in enumerate(fila):
            celdas[i].text = ""
            p = celdas[i].paragraphs[0]
            run = p.add_run(valor)
            run.font.name = "Calibri"
            run.font.size = Pt(10)
            run.font.color.rgb = RGBColor(30, 36, 48)
            celdas[i].width = Cm(anchos[i])
    doc.add_paragraph()
    return t


def imagen(doc, ruta, ancho=6.4):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(10)
    run = p.add_run()
    run.add_picture(str(ruta), width=Inches(ancho))


def pie_y_encabezado(doc):
    seccion = doc.sections[0]
    seccion.top_margin = Cm(2.2)
    seccion.bottom_margin = Cm(2)
    seccion.left_margin = Cm(2.2)
    seccion.right_margin = Cm(2.2)
    seccion.header_distance = Cm(0.6)
    seccion.footer_distance = Cm(0.6)
    encabezado_doc = seccion.header
    encabezado_doc.is_linked_to_previous = False
    p = encabezado_doc.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = p.add_run("Gestor de Cuentas y Recibos del Hogar  ·  Microservicios Node.js, Swagger, IA y Docker Compose")
    run.font.name = "Calibri"
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor(29, 107, 79)
    pie = seccion.footer
    pie.is_linked_to_previous = False
    p = pie.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("UNINPAHU  ·  Ingeniería de Software  ·  Bogotá D.C.  ·  2026  ·  ")
    run.font.name = "Calibri"
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor(92, 101, 112)
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run2 = p.add_run()
    run2._r.append(fld_begin)
    run3 = p.add_run()
    run3._r.append(instr)
    run3.font.size = Pt(9)
    run4 = p.add_run()
    run4._r.append(fld_end)


def construir():
    casos = diagrama_casos()
    componentes = diagrama_componentes()
    despliegue = diagrama_despliegue()
    seq1, seq2, seq3, seq4 = secuencias()

    doc = Document()
    pie_y_encabezado(doc)
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.font.color.rgb = RGBColor(30, 36, 48)

    parrafo(doc, "ENTREGABLE DE ARQUITECTURA, MICROSERVICIOS E IA", bold=True, size=12, color=(29, 107, 79), centro=True, espacio=4)
    parrafo(doc, "Gestor de Cuentas y Recibos del Hogar", bold=True, size=26, color=(15, 48, 40), centro=True, espacio=4)
    parrafo(doc, "SRS Actualizado: Microservicio Node.js, Swagger/OpenAPI Público, IA Generativa y Docker Compose", size=13, color=(92, 101, 112), centro=True, espacio=16)
    for nombre in ("Kevin Sabogal", "Brayan Sepulveda", "Diana Ramirez"):
        parrafo(doc, nombre, bold=True, size=13, centro=True, espacio=2)
    parrafo(doc, "", espacio=8)
    for linea_txt in (
        "Fundación Universitaria para el Desarrollo Humano",
        "UNINPAHU",
        "Ingeniería de Software",
        "Bogotá D.C.",
        "2026",
    ):
        parrafo(doc, linea_txt, size=12, centro=True, espacio=1, color=(92, 101, 112))

    titulo(doc, "1. Definición de la solución", 1)
    parrafo(
        doc,
        "Este documento actualiza la definición del Gestor de Cuentas y Recibos del Hogar (Cuentas de la casa) incorporando "
        "la arquitectura de microservicios con Node.js (Express), documentación pública interactiva con Swagger / OpenAPI 3.0, "
        "integración operativa Django -> Node.js con Inteligencia Artificial Generativa (Google Gemini API) y orquestación multicontenedor con Docker Compose.",
    )

    titulo(doc, "1.1 Problema a resolver", 2)
    parrafo(
        doc,
        "En la mayoría de los hogares, el seguimiento de la luz, el agua, el gas, el internet, el arriendo y otras cuentas mensuales se hace de memoria o en papeles que se pierden. "
        "Eso produce olvidos, recargos por mora y la falta de un lugar único para ver qué está pendiente y qué ya se pagó.",
    )
    parrafo(
        doc,
        "Además, en la misma casa conviven dos clases de cuentas: las cuentas del grupo (que el administrador asigna) y las cuentas propias de cada residente. "
        "Finalmente, los usuarios requieren asistencia inteligente para diagnosticar su salud financiera doméstica, priorizar vencimientos críticos y registrar recibos rápidamente usando lenguaje natural.",
    )

    titulo(doc, "1.2 Justificación", 2)
    parrafo(
        doc,
        "Centralizar el registro mediante una aplicación web en Django con separación de roles (Administrador y Usuario normal) evita mezclar gastos personales con obligaciones colectivas. "
        "Acoplar un microservicio en Node.js dedicado al procesamiento de Inteligencia Artificial Generativa permite desacoplar la carga analítica del monolito principal, "
        "exponer contratos claros mediante Swagger / OpenAPI 3.0 público y desplegar todo el ecosistema de manera reproducible en cualquier equipo mediante Docker Compose.",
    )

    titulo(doc, "1.3 Objetivos", 2)
    parrafo(
        doc,
        "Objetivo general. Desarrollar y desplegar una plataforma web distribuida en la que los miembros del hogar gestionen sus cuentas propias y del grupo en Django, "
        "integrando un microservicio en Node.js documentado con Swagger/OpenAPI público y conectado con IA Generativa bajo Docker Compose.",
    )
    parrafo(doc, "Objetivos específicos.", bold=True, espacio=4)
    for item in (
        "Implementar el registro, el inicio de sesión, el perfil y el control de acceso por roles (Administrador y Usuario normal) en Django 5.2.",
        "Diferenciar cuentas propias y cuentas del grupo mediante tableros gráficos de torta y tablas de pendientes.",
        "Desarrollar y desplegar un microservicio REST en Node.js y Express (puerto 3001) encargado de la analítica financiera con IA.",
        "Publicar la documentación interactiva de la API del microservicio mediante Swagger / OpenAPI 3.0 en la ruta pública /api-docs.",
        "Conectar operativamente Django con el microservicio Node.js (/cuentas/ia/) para ofrecer diagnóstico financiero inteligente y creación de cuentas en lenguaje natural con Google Gemini IA.",
        "Orquestar ambos servicios (cuentas_django_app y cuentas_node_ai) mediante Docker Compose.",
    ):
        viñeta(doc, item)

    titulo(doc, "1.4 Alcance", 2)
    parrafo(doc, "El sistema cubre el ciclo completo de gestión de cuentas domésticas, microservicios e IA:")
    for item in (
        "Autenticación, gestión de perfil y separación estricta entre los roles Administrador y Usuario normal.",
        "Tableros de inicio con gráficas de torta para cuentas propias y cuentas del grupo.",
        "Microservicio Node.js (node-ai-service) funcional y desplegado en el puerto 3001.",
        "Swagger / OpenAPI 3.0.3 disponible públicamente en http://localhost:3001/api-docs y esquema JSON en /api-docs.json.",
        "Integración operativa Django -> Node.js en /cuentas/ia/ y /cuentas/ia/crear-natural/.",
        "Integración con IA Generativa (Google Gemini 2.5 Flash con motor analítico local de respaldo) para diagnóstico de gastos y extracción NLP de facturas.",
        "Orquestación Docker Compose con los contenedores cuentas_django_app (:8000) y cuentas_node_ai (:3001) y persistencia en db.sqlite3.",
    ):
        viñeta(doc, item)

    titulo(doc, "1.5 Tecnologías seleccionadas", 2)
    tabla(
        doc,
        ["Capa", "Tecnología", "Uso en el proyecto"],
        [
            ["Backend Principal", "Python 3.14 y Django 5.2", "Vistas, autenticación, roles, modelos y cliente HTTP hacia Node.js"],
            ["Microservicio IA", "Node.js 22 y Express 4.21", "API REST en puerto 3001 para análisis financiero e interpretación NLP"],
            ["Documentación API", "Swagger UI / OpenAPI 3.0.3", "Documentación interactiva pública en http://localhost:3001/api-docs"],
            ["IA Generativa", "Google Gemini API (gemini-2.5-flash)", "Diagnóstico presupuestal y extracción JSON desde lenguaje natural"],
            ["Base de datos", "SQLite 3", "Archivo db.sqlite3 montado en volumen persistente"],
            ["Frontend", "HTML5 y CSS3", "Diseño responsivo con gráficas de torta CSS, tarjetas y tablas"],
            ["Despliegue", "Docker y Docker Compose", "Orquestación de cuentas_django_app (:8000) y cuentas_node_ai (:3001)"],
        ],
        [3.8, 5.2, 7.5],
    )

    titulo(doc, "1.6 Arquitectura del Microservicio Node.js, Swagger e IA", 2)
    parrafo(
        doc,
        "El microservicio ubicado en la carpeta node-ai-service/ expone tres endpoints REST principales documentados bajo el estándar OpenAPI 3.0.3:",
    )
    tabla(
        doc,
        ["Método y Ruta", "Consumidor", "Descripción Funcional"],
        [
            ["GET /api-docs", "Público / Navegador", "Interfaz interactiva Swagger UI para explorar y probar los endpoints del microservicio."],
            ["GET /api/v1/health", "Django / Monitoreo", "Verifica el estado operativo del contenedor Node.js y del proveedor de IA."],
            ["POST /api/v1/analizar-gastos", "Django (/cuentas/ia/)", "Recibe las cuentas visibles del usuario (propias y del grupo) y retorna resumen ejecutivo, nivel de alerta, recomendaciones de ahorro y tabla priorizada de pagos generados con IA."],
            ["POST /api/v1/interpretar-cuenta", "Django (/cuentas/ia/crear-natural/)", "Recibe un texto en lenguaje natural (ej. 'Recibo de Celular de diciembre por 100000 vence 2026-12-25') y devuelve el JSON estructurado para crear la cuenta en SQLite."],
        ],
        [4.8, 3.7, 8.0],
    )

    titulo(doc, "2. Diagramas UML Actualizados", 1)
    parrafo(
        doc,
        "Se actualizan los diagramas de casos de uso, componentes, despliegue y secuencia para reflejar la integración del microservicio Node.js, Swagger/OpenAPI público, Google Gemini IA y Docker Compose.",
    )

    titulo(doc, "2.1 Diagrama de casos de uso", 2)
    imagen(doc, casos, 6.5)
    parrafo(doc, "Figura 1. Casos de uso incluyendo diagnóstico financiero con IA, registro en lenguaje natural y Swagger público.", size=10, color=(92, 101, 112), centro=True, espacio=12)

    titulo(doc, "2.2 Diagrama de componentes", 2)
    imagen(doc, componentes, 6.5)
    parrafo(doc, "Figura 2. Componentes de Django, Microservicio Node.js, Swagger OpenAPI 3.0 y Google Gemini IA.", size=10, color=(92, 101, 112), centro=True, espacio=12)

    titulo(doc, "2.3 Diagrama de despliegue", 2)
    imagen(doc, despliegue, 6.5)
    parrafo(doc, "Figura 3. Despliegue multicontenedor con Docker Compose (cuentas_django_app y cuentas_node_ai).", size=10, color=(92, 101, 112), centro=True, espacio=12)

    titulo(doc, "3. Backlog Actualizado", 1)
    tabla(
        doc,
        ["ID", "Historia de Usuario", "Prioridad", "Estado"],
        [
            ["US-01", "Como persona, quiero registrarme e iniciar sesión, para proteger las cuentas del hogar.", "Alta", "Implementado"],
            ["US-02", "Como usuario normal, quiero crear una cuenta propia, para llevar un gasto que no entra en el grupo.", "Alta", "Implementado"],
            ["US-03", "Como usuario normal, quiero ver en el inicio mis pendientes, para saber qué me toca pagar.", "Alta", "Implementado"],
            ["US-04", "Como usuario normal, quiero marcar una cuenta como pagada desde la lista, para no entrar a editarla.", "Alta", "Implementado"],
            ["US-05", "Como usuario normal, quiero consultar los servicios y las cuentas que me asignaron.", "Alta", "Implementado"],
            ["US-06", "Como usuario, quiero editar o eliminar una cuenta mía, para corregir un dato.", "Media", "Implementado"],
            ["US-07", "Como hogar, quiero dos roles, administrador y usuario normal, para separar quién organiza el grupo.", "Alta", "Implementado"],
            ["US-08", "Como administrador, quiero crear una cuenta y asignarla a un usuario normal.", "Alta", "Implementado"],
            ["US-09", "Como administrador, quiero un dashboard con los indicadores agregados del grupo.", "Alta", "Implementado"],
            ["US-10", "Como administrador, quiero que el alta deje usuarios normales y verlos en mi panel.", "Alta", "Implementado"],
            ["US-11", "Como equipo, quiero ejecutar el sistema con Docker, para no depender de la instalación manual.", "Alta", "Implementado"],
            ["US-12", "Como usuario, quiero consultar un diagnóstico financiero generado por IA a través del microservicio Node.js.", "Alta", "Implementado"],
            ["US-13", "Como usuario, quiero registrar cuentas escribiendo en lenguaje natural para que la IA extraiga sus datos.", "Alta", "Implementado"],
            ["US-14", "Como desarrollador o evaluador, quiero acceder públicamente a Swagger/OpenAPI en :3001/api-docs.", "Alta", "Implementado"],
            ["US-15", "Como equipo DevOps, quiero orquestar Django y el microservicio Node.js juntos en Docker Compose.", "Alta", "Implementado"],
        ],
        [2, 9.2, 2.6, 2.8],
    )

    titulo(doc, "4. Repositorio y Ejecución con Docker Compose", 1)
    parrafo(doc, "https://github.com/DazhyGM/PROYECTO_PYTHON.git", bold=True)
    parrafo(
        doc,
        "Para levantar toda la arquitectura con Docker Compose: docker compose up -d --build. "
        "La aplicación Django queda disponible en http://127.0.0.1:8000/cuentas/, el módulo de IA en http://127.0.0.1:8000/cuentas/ia/ "
        "y la documentación pública Swagger/OpenAPI del microservicio Node.js en http://127.0.0.1:3001/api-docs.",
    )

    titulo(doc, "Anexo A. Diagramas de secuencia", 1)
    titulo(doc, "A.1 Registro e inicio de sesión", 2)
    imagen(doc, seq1, 6.5)
    titulo(doc, "A.2 Usuario normal", 2)
    imagen(doc, seq2, 6.5)
    titulo(doc, "A.3 Administrador", 2)
    imagen(doc, seq3, 6.5)
    titulo(doc, "A.4 Integración Django -> Microservicio Node.js -> IA Generativa", 2)
    imagen(doc, seq4, 6.5)

    destino2 = ROOT / "Entregable 2 - Microservicios e IA - Gestor de Cuentas y Recibos.docx"
    doc.core_properties.title = "Entregable 2 - Microservicios e IA - Gestor de Cuentas y Recibos del Hogar"
    doc.core_properties.subject = "Microservicios Node.js, Swagger/OpenAPI público, IA Generativa y Docker Compose"
    doc.core_properties.author = "Kevin Sabogal, Brayan Sepulveda, Diana Ramirez"
    doc.core_properties.category = "UNINPAHU"
    doc.save(destino2)

    destino1 = ROOT / "Entregable 1 - Gestor de Cuentas y Recibos.docx"
    try:
        doc.save(destino1)
    except PermissionError:
        pass
    return destino2


if __name__ == "__main__":
    print(construir())
