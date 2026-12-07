import csv
import io
import os
import re
import time
from datetime import date, datetime
from zoneinfo import ZoneInfo
import requests
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

WHATSAPP_TOKEN = os.environ.get("WHATSAPP_TOKEN", "")
PHONE_NUMBER_ID = os.environ.get("PHONE_NUMBER_ID", "")
VERIFY_TOKEN = os.environ.get("VERIFY_TOKEN", "cheers_horarios_2026")
SHEET_CSV_URL = os.environ.get("SHEET_CSV_URL", "").strip()
CARGOS_CSV_URL = os.environ.get("CARGOS_CSV_URL", "").strip()
APPS_SCRIPT_URL = os.environ.get("APPS_SCRIPT_URL", "").strip()
GRAPH_API_URL = f"https://graph.facebook.com/v21.0/{PHONE_NUMBER_ID}/messages"

FECHA_INICIO_SEMANA_1 = date(2026, 12, 7)
ZONA_HORARIA = ZoneInfo("America/Bogota")
DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
SEMANAS_VALIDAS = ["Semana 1", "Semana 2", "Semana 3", "Semana 4", "Semana 5"]

PERSONAL_BASE = [
    {
        "id": "ENC-01",
        "cargo": "Encargado de Punto",
        "nombre": "Maximiliano D'Amico",
        "telefono": "+573021099825",
        "alias": ["maximiliano", "maxi", "encargado", "maximiliano d'amico", "enc-01"],
    },
    {
        "id": "HOS-01",
        "cargo": "Host / Cajero",
        "nombre": "Host / Cajero 1",
        "telefono": "573006777089",
        "alias": ["margarita", "maggie", "caja", "host / cajero 1", "hos-01"],
    },
    {
        "id": "SAL-01",
        "cargo": "Mesero / Servicio",
        "nombre": "Mesero 1",
        "telefono": "+573000000003",
        "alias": ["mesero 1", "sal-01"],
    },
    {
        "id": "SAL-02",
        "cargo": "Mesero / Servicio",
        "nombre": "Mesero 2",
        "telefono": "+573000000004",
        "alias": ["mesero 2", "sal-02"],
    },
    {
        "id": "SAL-03",
        "cargo": "Mesero / Servicio",
        "nombre": "Mesero 3",
        "telefono": "+573000000005",
        "alias": ["mesero 3", "sal-03"],
    },
    {
        "id": "BAR-01",
        "cargo": "Bartender",
        "nombre": "Bartender 1",
        "telefono": "+573000000006",
        "alias": ["bartender 1", "bar-01"],
    },
    {
        "id": "BAR-02",
        "cargo": "Bartender",
        "nombre": "Bartender 2",
        "telefono": "+573000000007",
        "alias": ["bartender 2", "bar-02"],
    },
]

_CICLO_1_2 = {
    "ENC-01": ["DESCANSO", "T3 (11:30-19:00)", "T3 (11:30-19:00)", "T4 (12:30-20:00)", "T4 (12:30-20:00)", "T5 (13:00-20:30)", "T5 (13:00-20:30)"],
    "HOS-01": ["T5 (13:00-20:30)", "DESCANSO", "T5 (13:00-20:30)", "T5 (13:00-20:30)", "T5 (13:00-20:30)", "T5 (13:00-20:30)", "T5 (13:00-20:30)"],
    "SAL-01": ["DESCANSO", "T1 (10:30-18:00)", "T1 (10:30-18:00)", "T1 (10:30-18:00)", "T1 (10:30-18:00)", "T1 (10:30-18:00)", "T1 (10:30-18:00)"],
    "SAL-02": ["T1 (10:30-18:00)", "DESCANSO", "T2 (11:00-18:30)", "T2 (11:00-18:30)", "T2 (11:00-18:30)", "T2 (11:00-18:30)", "T4 (12:30-20:00)"],
    "SAL-03": ["T3 (11:30-19:00)", "T5 (13:00-20:30)", "T4 (12:30-20:00)", "T4 (12:30-20:00)", "T4 (12:30-20:30)", "T4 (12:30-20:00)", "DESCANSO"],
    "BAR-01": ["DESCANSO", "T1 (10:30-18:00)", "T1 (10:30-18:00)", "T2 (11:00-18:30)", "T2 (11:00-18:30)", "T1 (10:30-18:00)", "T1 (10:30-18:00)"],
    "BAR-02": ["T5 (13:00-20:30)", "T5 (13:00-20:30)", "DESCANSO", "T5 (13:00-20:30)", "T5 (13:00-20:30)", "T5 (13:00-20:30)", "T5 (13:00-20:30)"],
}

_CICLO_3_4 = {
    "ENC-01": ["T3 (11:30-19:00)", "T3 (11:30-19:00)", "DESCANSO", "T4 (12:30-20:00)", "T5 (13:00-20:30)", "T5 (13:00-20:30)", "T4 (12:30-20:00)"],
    "HOS-01": ["T5 (13:00-20:30)", "T5 (13:00-20:30)", "T5 (13:00-20:30)", "DESCANSO", "T5 (13:00-20:30)", "T5 (13:00-20:30)", "T5 (13:00-20:30)"],
    "SAL-01": ["T1 (10:30-18:00)", "T1 (10:30-18:00)", "T1 (10:30-18:00)", "T1 (10:30-18:00)", "DESCANSO", "T1 (10:30-18:00)", "T1 (10:30-18:00)"],
    "SAL-02": ["T2 (11:00-18:30)", "T2 (11:00-18:30)", "T2 (11:00-18:30)", "T2 (11:00-18:30)", "T4 (12:30-20:00)", "DESCANSO", "T1 (10:30-18:00)"],
    "SAL-03": ["T4 (12:30-20:00)", "T4 (12:30-20:00)", "T3 (11:30-19:00)", "T5 (13:00-20:30)", "T4 (12:30-20:00)", "T4 (12:30-20:00)", "DESCANSO"],
    "BAR-01": ["T1 (10:30-18:00)", "T2 (11:00-18:30)", "T2 (11:00-18:30)", "T1 (10:30-18:00)", "T1 (10:30-18:00)", "T2 (11:00-18:30)", "DESCANSO"],
    "BAR-02": ["DESCANSO", "T5 (13:00-20:30)", "T5 (13:00-20:30)", "T5 (13:00-20:30)", "T5 (13:00-20:30)", "T5 (13:00-20:30)", "T5 (13:00-20:30)"],
}

_CICLO_5 = {
    "ENC-01": ["T4 (12:30-20:00)", "T4 (12:30-20:00)", "T5 (13:00-20:30)", "T5 (13:00-20:30)", "DESCANSO", "T3 (11:30-19:00)", "T3 (11:30-19:00)"],
    "HOS-01": ["T5 (13:00-20:30)", "T5 (13:00-20:30)", "T5 (13:00-20:30)", "T5 (13:00-20:30)", "T5 (13:00-20:30)", "DESCANSO", "T5 (13:00-20:30)"],
    "SAL-01": ["T1 (10:30-18:00)", "T1 (10:30-18:00)", "T1 (10:30-18:00)", "T1 (10:30-18:00)", "T1 (10:30-18:00)", "T1 (10:30-18:00)", "DESCANSO"],
    "SAL-02": ["DESCANSO", "T1 (10:30-18:00)", "T2 (11:00-18:30)", "T2 (11:00-18:30)", "T2 (11:00-18:30)", "T4 (12:30-20:00)", "T2 (11:00-18:30)"],
    "SAL-03": ["T3 (11:30-19:00)", "DESCANSO", "T4 (12:30-20:00)", "T4 (12:30-20:00)", "T5 (13:00-20:30)", "T4 (12:30-20:00)", "T4 (12:30-20:00)"],
    "BAR-01": ["T2 (11:00-18:30)", "T1 (10:30-18:00)", "DESCANSO", "T1 (10:30-18:00)", "T2 (11:00-18:30)", "T1 (10:30-18:00)", "T2 (11:00-18:30)"],
    "BAR-02": ["T5 (13:00-20:30)", "T5 (13:00-20:30)", "T5 (13:00-20:30)", "DESCANSO", "T5 (13:00-20:30)", "T5 (13:00-20:30)", "T5 (13:00-20:30)"],
}

TURNOS_BASE = {
    "Semana 1": _CICLO_1_2,
    "Semana 2": _CICLO_1_2,
    "Semana 3": _CICLO_3_4,
    "Semana 4": _CICLO_3_4,
    "Semana 5": _CICLO_5,
}

_CACHE_PERSONAL_TIEMPO = 0.0
_CACHE_PERSONAL = None
_CACHE_TURNOS_TIEMPO = 0.0
_CACHE_TURNOS = None


def normalizar_telefono(valor: str) -> str:
    return re.sub(r"\D+", "", valor or "")


def cargar_personal() -> list:
    global _CACHE_PERSONAL_TIEMPO, _CACHE_PERSONAL
    if not CARGOS_CSV_URL:
        return PERSONAL_BASE

    ahora = time.time()
    if _CACHE_PERSONAL is not None and (ahora - _CACHE_PERSONAL_TIEMPO) < 60:
        return _CACHE_PERSONAL

    try:
        resp = requests.get(CARGOS_CSV_URL, timeout=10)
        resp.raise_for_status()
        filas_raw = list(csv.reader(io.StringIO(resp.text)))
        if len(filas_raw) < 2:
            return _CACHE_PERSONAL or PERSONAL_BASE

        encabezados = [h.strip().lower() for h in filas_raw[0]]
        idx_id = encabezados.index("id") if "id" in encabezados else 0
        idx_cargo = encabezados.index("cargo") if "cargo" in encabezados else (encabezados.index("rol") if "rol" in encabezados else 1)
        idx_nombre = encabezados.index("nombre") if "nombre" in encabezados else 2
        idx_tel = next((i for i, h in enumerate(encabezados) if h in ("telefono", "teléfono")), 3)
        idx_alias = encabezados.index("alias") if "alias" in encabezados else 4

        cargados = []
        for row in filas_raw[1:]:
            if not any(c.strip() for c in row):
                continue
            emp_id = (row[idx_id] if len(row) > idx_id else "").strip().upper()
            cargo = (row[idx_cargo] if len(row) > idx_cargo else "").strip()
            nombre = (row[idx_nombre] if len(row) > idx_nombre else "").strip()
            telefono = (row[idx_tel] if len(row) > idx_tel else "").strip()

            partes_alias = []
            if len(row) > idx_alias:
                partes_alias.append(row[idx_alias])
                if len(row) > idx_alias + 1:
                    partes_alias.extend(row[idx_alias + 1:])

            aliases = []
            for bloque in partes_alias:
                for token in str(bloque).split(","):
                    limpio = token.strip().lower()
                    if limpio and limpio not in aliases:
                        aliases.append(limpio)

            for extra in [nombre.lower(), emp_id.lower()]:
                if extra and extra not in aliases:
                    aliases.append(extra)

            if emp_id and nombre:
                cargados.append({
                    "id": emp_id,
                    "cargo": cargo,
                    "nombre": nombre,
                    "telefono": telefono,
                    "alias": aliases,
                })

        if cargados:
            _CACHE_PERSONAL = cargados
            _CACHE_PERSONAL_TIEMPO = ahora
            return _CACHE_PERSONAL
    except Exception as exc:
        print(f"Aviso leyendo cargos CSV: {exc}")

    return _CACHE_PERSONAL or PERSONAL_BASE


def cargar_turnos() -> dict:
    global _CACHE_TURNOS_TIEMPO, _CACHE_TURNOS
    if not SHEET_CSV_URL:
        return TURNOS_BASE

    ahora = time.time()
    if _CACHE_TURNOS is not None and (ahora - _CACHE_TURNOS_TIEMPO) < 60:
        return _CACHE_TURNOS

    try:
        resp = requests.get(SHEET_CSV_URL, timeout=10)
        resp.raise_for_status()
        reader = csv.DictReader(io.StringIO(resp.text))
        nuevo = {s: {} for s in SEMANAS_VALIDAS}
        for fila in reader:
            semana = (fila.get("Semana") or "").strip().title()
            emp_id = (fila.get("ID") or "").strip().upper()
            if semana in nuevo and emp_id:
                nuevo[semana][emp_id] = [(fila.get(d) or "DESCANSO").strip() for d in DIAS]
        if any(nuevo[s] for s in nuevo):
            for s in SEMANAS_VALIDAS:
                if not nuevo[s]:
                    nuevo[s] = TURNOS_BASE[s]
            _CACHE_TURNOS = nuevo
            _CACHE_TURNOS_TIEMPO = ahora
            return _CACHE_TURNOS
    except Exception as exc:
        print(f"Aviso leyendo turnos CSV: {exc}")

    return _CACHE_TURNOS or TURNOS_BASE


def buscar_por_telefono(telefono: str, personal: list) -> dict | None:
    tel_limpio = normalizar_telefono(telefono)
    if len(tel_limpio) < 7:
        return None
    for p in personal:
        p_limpio = normalizar_telefono(p.get("telefono", ""))
        if p_limpio and (tel_limpio == p_limpio or tel_limpio.endswith(p_limpio[-10:]) or p_limpio.endswith(tel_limpio[-10:])):
            return p
    return None


def buscar_por_nombre_o_alias(texto: str, personal: list) -> dict | None:
    limpio = (texto or "").strip().lower()
    if not limpio:
        return None
    for p in personal:
        if limpio == p["nombre"].lower() or limpio == p["id"].lower() or limpio in p["alias"]:
            return p
    for p in personal:
        if any(re.search(rf"\b{re.escape(a)}\b", limpio) for a in p["alias"]):
            return p
    return None


def autenticar_usuario(nombre_o_alias: str = "", telefono: str = "", mensaje: str = "", personal: list = None) -> tuple[dict | None, str | None]:
    personal = personal or cargar_personal()
    persona_tel = buscar_por_telefono(telefono, personal)
    persona_nom = buscar_por_nombre_o_alias(nombre_o_alias, personal)
    persona_msg = buscar_por_nombre_o_alias(mensaje, personal)
    tel_en_msg = buscar_por_telefono(mensaje, personal)

    if persona_tel and persona_nom and persona_tel["id"] != persona_nom["id"]:
        return None, "⚠️ El nombre y el número de teléfono no coinciden con el mismo colaborador."

    if persona_tel and persona_msg and persona_tel["id"] != persona_msg["id"]:
        return None, "⚠️ Solo puedes consultar la información asociada a tu propio nombre y número de teléfono."

    if persona_nom and persona_msg and persona_nom["id"] != persona_msg["id"]:
        return None, "⚠️ Solo puedes consultar la información asociada a tu propio nombre y número de teléfono."

    if persona_tel:
        return persona_tel, None
    if persona_nom:
        return persona_nom, None
    if tel_en_msg:
        return tel_en_msg, None
    if persona_msg:
        return persona_msg, None

    return None, None


def obtener_semana_activa(hoy: date) -> str:
    """Calcula la semana activa (1 a 5) con cambio de ciclo cada 2 semanas."""
    dias_transcurridos = max(0, (hoy - FECHA_INICIO_SEMANA_1).days)
    semana_absoluta = dias_transcurridos // 7
    return SEMANAS_VALIDAS[semana_absoluta % len(SEMANAS_VALIDAS)]


def obtener_ciclo_de_semana(semana: str) -> str:
    if semana in ("Semana 1", "Semana 2"):
        return "Ciclo 1 (Semanas 1-2)"
    if semana in ("Semana 3", "Semana 4"):
        return "Ciclo 2 (Semanas 3-4)"
    return "Ciclo 3 (Semana 5)"


def obtener_turno_persona(turnos_map: dict, semana: str, emp_id: str, dia_idx: int) -> str:
    fila_turnos = turnos_map.get(semana, {}).get(emp_id) or TURNOS_BASE.get(semana, {}).get(emp_id) or ["DESCANSO"] * 7
    return fila_turnos[dia_idx]


def formato_personal_semana(semana: str, persona: dict, turnos_map: dict) -> str:
    fila_turnos = turnos_map.get(semana, {}).get(persona["id"]) or TURNOS_BASE.get(semana, {}).get(persona["id"]) or ["DESCANSO"] * 7
    ciclo_txt = obtener_ciclo_de_semana(semana)
    lineas = [
        f"👋 Hola *{persona['nombre']}* ({persona['cargo']}), tu programación de *{semana}* — _{ciclo_txt}_:",
        ""
    ]
    for i, dia in enumerate(DIAS):
        turno = fila_turnos[i]
        icono = "🛑" if turno == "DESCANSO" else "•"
        lineas.append(f"{icono} *{dia}:* {turno}")
    lineas.append("")
    lineas.append("⏱️ _42.0h/sem (6 días x 7.0h, break 30 min no remunerado)._")
    return "\n".join(lineas)


def formato_turno_dia(semana: str, dia_idx: int, persona: dict, turnos_map: dict) -> str:
    turno = obtener_turno_persona(turnos_map, semana, persona["id"], dia_idx)
    dia_nombre = DIAS[dia_idx]
    estado = "🛑 *DESCANSO*" if turno == "DESCANSO" else f"✅ *{turno}*"
    return (
        f"📌 *TU TURNO — {dia_nombre.upper()} ({semana.upper()})*\n\n"
        f"• *Colaborador:* {persona['nombre']} ({persona['cargo']})\n"
        f"• *Programación:* {estado}"
    )


def procesar_mensaje(texto: str, telefono: str = "", nombre_o_alias: str = "") -> str:
    personal = cargar_personal()
    turnos_map = cargar_turnos()
    ahora = datetime.now(ZONA_HORARIA)
    hoy = ahora.date()
    msg = (texto or "").strip().lower()

    persona, error = autenticar_usuario(
        nombre_o_alias=nombre_o_alias,
        telefono=telefono,
        mensaje=msg,
        personal=personal,
    )
    if error:
        return error

    if not persona:
        return (
            "🔒 *Identificación requerida*\n\n"
            "Solo respondo con la información de tu propio cargo. "
            "Ingresa tu *nombre* (o alias) y tu *número de teléfono*."
        )

    semana = obtener_semana_activa(hoy)
    for s in SEMANAS_VALIDAS:
        if s.lower() in msg:
            semana = s
            break

    if "hoy" in msg:
        return formato_turno_dia(semana, hoy.weekday(), persona, turnos_map)

    if "mañana" in msg or "manana" in msg:
        manana = hoy.fromordinal(hoy.toordinal() + 1)
        return formato_turno_dia(obtener_semana_activa(manana), manana.weekday(), persona, turnos_map)

    dias_norm = ["lunes", "martes", "miercoles", "jueves", "viernes", "sabado", "domingo"]
    msg_sin_tilde = msg.replace("é", "e").replace("á", "a")
    for idx, d_norm in enumerate(dias_norm):
        if re.search(rf"\b{d_norm}\b", msg_sin_tilde):
            return formato_turno_dia(semana, idx, persona, turnos_map)

    return formato_personal_semana(semana, persona, turnos_map)


CHAT_HTML = """
<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <title>Turnos Bot • Acceso por Identidad</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }
    body { background: #111b21; display: flex; justify-content: center; height: 100dvh; }
    .app { width: 100%; max-width: 480px; height: 100dvh; display: flex; flex-direction: column; background: #efeae2; position: relative; box-shadow: 0 0 25px rgba(0,0,0,0.45); }
    .header { background: #075e54; color: #fff; padding: 10px 14px; display: flex; align-items: center; justify-content: space-between; gap: 8px; }
    .header-left { display: flex; align-items: center; gap: 10px; }
    .avatar { width: 38px; height: 38px; border-radius: 50%; background: #25d366; color: #075e54; font-weight: 700; display: flex; align-items: center; justify-content: center; font-size: 16px; }
    .title-box h1 { font-size: 15px; font-weight: 600; }
    .title-box span { font-size: 11px; color: #cde7e3; display: block; }
    .auth-bar { background: #054d44; padding: 8px 12px; display: flex; gap: 8px; }
    .auth-bar input { flex: 1; padding: 7px 10px; border-radius: 8px; border: 1px solid rgba(255,255,255,0.22); background: rgba(255,255,255,0.12); color: #fff; font-size: 12.5px; outline: none; }
    .auth-bar input::placeholder { color: rgba(255,255,255,0.7); }
    .messages { flex: 1; padding: 14px 12px; overflow-y: auto; display: flex; flex-direction: column; gap: 8px; background-image: radial-gradient(#d6cfc2 1px, transparent 1px); background-size: 18px 18px; }
    .msg { max-width: 84%; padding: 8px 11px 6px; border-radius: 10px; font-size: 14px; line-height: 1.4; word-wrap: break-word; position: relative; box-shadow: 0 1px 1px rgba(0,0,0,0.12); }
    .msg.bot { align-self: flex-start; background: #ffffff; color: #111b21; border-top-left-radius: 2px; }
    .msg.user { align-self: flex-end; background: #d9fdd3; color: #111b21; border-top-right-radius: 2px; }
    .msg img.preview { max-width: 100%; border-radius: 8px; margin-bottom: 5px; display: block; }
    .meta { font-size: 10px; color: #667781; text-align: right; margin-top: 4px; }
    .user .meta::after { content: " ✓✓"; color: #53bdeb; font-weight: bold; }
    .quick-bar { display: flex; gap: 6px; padding: 7px 10px; overflow-x: auto; background: #f0f2f5; border-top: 1px solid #ddd; scrollbar-width: none; }
    .quick-bar::-webkit-scrollbar { display: none; }
    .chip { background: #fff; border: 1px solid #d1d7db; color: #075e54; border-radius: 16px; padding: 6px 12px; font-size: 12.5px; font-weight: 500; white-space: nowrap; cursor: pointer; }
    .chip.checkin { background: #e7fce3; border-color: #25d366; font-weight: 600; }
    .input-bar { background: #f0f2f5; padding: 8px 10px; display: flex; gap: 7px; align-items: center; }
    .input-bar input[type="text"] { flex: 1; border: none; border-radius: 22px; padding: 11px 15px; font-size: 14.5px; outline: none; background: #fff; }
    .cam-btn, .send-btn { width: 42px; height: 42px; border-radius: 50%; border: none; font-size: 18px; cursor: pointer; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
    .cam-btn { background: #ffffff; color: #54656f; border: 1px solid #d1d7db; }
    .send-btn { background: #00a884; color: #fff; }
  </style>
</head>
<body>
  <div class="app">
    <div class="header">
      <div class="header-left">
        <div class="avatar">TB</div>
        <div class="title-box">
          <h1>Control de Turnos</h1>
          <span>ciclos de 5 semanas • acceso por identidad</span>
        </div>
      </div>
    </div>

    <div class="auth-bar">
      <input id="nameInput" type="text" placeholder="Tu nombre o alias (ej. Margarita)" />
      <input id="phoneInput" type="tel" placeholder="Tu teléfono (ej. 57300...)" />
    </div>

    <div id="messages" class="messages"></div>

    <div class="quick-bar">
      <button class="chip checkin" onclick="abrirCamara()">📷 Registrar ingreso</button>
      <button class="chip" onclick="sendQuick('Mi horario')">Mi horario</button>
      <button class="chip" onclick="sendQuick('Hoy')">Hoy</button>
      <button class="chip" onclick="sendQuick('Mañana')">Mañana</button>
      <button class="chip" onclick="sendQuick('Semana 1')">Semana 1</button>
      <button class="chip" onclick="sendQuick('Semana 2')">Semana 2</button>
      <button class="chip" onclick="sendQuick('Semana 3')">Semana 3</button>
      <button class="chip" onclick="sendQuick('Semana 4')">Semana 4</button>
      <button class="chip" onclick="sendQuick('Semana 5')">Semana 5</button>
    </div>

    <form class="input-bar" onsubmit="handleSend(event)">
      <input id="photoInput" type="file" accept="image/*" capture="user" style="display:none" onchange="handlePhotoSelected(event)" />
      <button type="button" class="cam-btn" title="Tomar o subir foto de ingreso" onclick="abrirCamara()">📷</button>
      <input id="msgInput" type="text" placeholder="Escribe tu consulta..." autocomplete="off" />
      <button type="submit" class="send-btn">➤</button>
    </form>
  </div>

  <script>
    const messagesEl = document.getElementById("messages");
    const inputEl = document.getElementById("msgInput");
    const nameInput = document.getElementById("nameInput");
    const phoneInput = document.getElementById("phoneInput");
    const photoInput = document.getElementById("photoInput");

    const params = new URLSearchParams(window.location.search);
    if (params.get("name")) nameInput.value = params.get("name");
    if (params.get("phone")) phoneInput.value = params.get("phone");

    function formatWhatsAppText(text) {
      return text
        .replace(/&/g, "&").replace(/</g, "<").replace(/>/g, ">")
        .replace(/\\*(.*?)\\*/g, "<strong>$1</strong>")
        .replace(/_(.*?)_/g, "<em>$1</em>")
        .replace(/\\n/g, "<br>");
    }

    function horaActual() {
      return new Date().toLocaleTimeString("es-CO", { hour: "2-digit", minute: "2-digit" });
    }

    function addBubble(text, sender, imageDataUrl = null) {
      const div = document.createElement("div");
      div.className = "msg " + sender;
      const imgHtml = imageDataUrl ? '<img class="preview" src="' + imageDataUrl + '" alt="Foto ingreso" />' : '';
      div.innerHTML = imgHtml + formatWhatsAppText(text) + '<div class="meta">' + horaActual() + '</div>';
      messagesEl.appendChild(div);
      messagesEl.scrollTop = messagesEl.scrollHeight;
    }

    function abrirCamara() {
      photoInput.click();
    }

    function comprimirImagen(file) {
      return new Promise((resolve) => {
        const reader = new FileReader();
        reader.onload = (ev) => {
          const img = new Image();
          img.onload = () => {
            const canvas = document.createElement("canvas");
            const maxW = 900;
            const scale = Math.min(1, maxW / img.width);
            canvas.width = img.width * scale;
            canvas.height = img.height * scale;
            const ctx = canvas.getContext("2d");
            ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
            resolve(canvas.toDataURL("image/jpeg", 0.78));
          };
          img.src = ev.target.result;
        };
        reader.readAsDataURL(file);
      });
    }

    async function handlePhotoSelected(e) {
      const file = e.target.files[0];
      if (!file) return;
      const dataUrl = await comprimirImagen(file);
      addBubble("📸 Registro de ingreso a turno", "user", dataUrl);
      photoInput.value = "";

      try {
        const res = await fetch("/api/checkin", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            name: nameInput.value,
            phone: phoneInput.value,
            image_data_url: dataUrl
          })
        });
        const data = await res.json();
        addBubble(data.reply, "bot");
      } catch (err) {
        addBubble("⚠️ Error subiendo el registro de ingreso.", "bot");
      }
    }

    async function sendMessage(text) {
      if (!text.trim()) return;
      addBubble(text, "user");
      inputEl.value = "";
      try {
        const res = await fetch("/api/chat", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            message: text,
            name: nameInput.value,
            phone: phoneInput.value
          })
        });
        const data = await res.json();
        addBubble(data.reply, "bot");
      } catch (e) {
        addBubble("⚠️ Error de conexión con el servidor.", "bot");
      }
    }

    function handleSend(e) {
      e.preventDefault();
      sendMessage(inputEl.value);
    }

    function sendQuick(text) {
      sendMessage(text);
    }

    addBubble("👋 Ingresa tu *nombre* (o alias) y *teléfono* arriba para consultar tu turno o marcar *📷 Registrar ingreso*.", "bot");
  </script>
</body>
</html>
"""


@app.route("/", methods=["GET"])
def home_chat():
    return render_template_string(CHAT_HTML)


@app.route("/api/chat", methods=["POST"])
def api_chat():
    data = request.get_json(silent=True) or {}
    mensaje = data.get("message", "")
    nombre = data.get("name", "")
    telefono = data.get("phone", "")
    respuesta = procesar_mensaje(mensaje, telefono=telefono, nombre_o_alias=nombre)
    return jsonify({"reply": respuesta})


@app.route("/api/checkin", methods=["POST"])
def api_checkin():
    data = request.get_json(silent=True) or {}
    personal = cargar_personal()
    turnos_map = cargar_turnos()

    persona, error = autenticar_usuario(
        nombre_o_alias=data.get("name", ""),
        telefono=data.get("phone", ""),
        personal=personal,
    )
    if error or not persona:
        return jsonify({"reply": error or "⚠️ Ingresa tu nombre y teléfono registrados para marcar ingreso."}), 400

    ahora = datetime.now(ZONA_HORARIA)
    hoy = ahora.date()
    semana = obtener_semana_activa(hoy)
    turno_hoy = obtener_turno_persona(turnos_map, semana, persona["id"], hoy.weekday())
    fecha_str = ahora.strftime("%Y-%m-%d")
    hora_str = ahora.strftime("%H:%M:%S")
    image_data_url = data.get("image_data_url") or ""

    if not APPS_SCRIPT_URL:
        return jsonify({
            "reply": (
                f"⚠️ Foto recibida de *{persona['nombre']}* ({hora_str}), pero falta configurar "
                "`APPS_SCRIPT_URL` en Render para guardarla en Google Sheets."
            )
        })

    image_base64 = ""
    mime_type = "image/jpeg"
    if "," in image_data_url:
        header, image_base64 = image_data_url.split(",", 1)
        if ":" in header and ";" in header:
            mime_type = header.split(":", 1)[1].split(";", 1)[0]

    payload = {
        "fecha": fecha_str,
        "hora": hora_str,
        "user_id": persona["id"],
        "nombre": persona["nombre"],
        "rol": persona["cargo"],
        "turno_programado": turno_hoy,
        "image_base64": image_base64,
        "mime_type": mime_type,
    }

    try:
        resp = requests.post(APPS_SCRIPT_URL, json=payload, timeout=20)
        res_json = resp.json()
        if res_json.get("ok"):
            return jsonify({
                "reply": (
                    f"✅ *Ingreso registrado en Google Sheets*\n"
                    f"• *Colaborador:* {persona['nombre']} ({persona['cargo']})\n"
                    f"• *Fecha y hora:* {fecha_str} — {hora_str}\n"
                    f"• *Turno hoy:* {turno_hoy}\n"
                    f"• *Evidencia:* Foto guardada en Drive"
                )
            })
        return jsonify({"reply": f"⚠️ Google Sheets devolvió un error: {res_json.get('error', 'desconocido')}"})
    except Exception as exc:
        return jsonify({"reply": f"⚠️ No se pudo conectar con Google Apps Script: {exc}"})


@app.route("/webhook", methods=["GET"])
def verificar_webhook():
    mode = request.args.get("hub.mode")
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")
    if mode == "subscribe" and token == VERIFY_TOKEN:
        return challenge, 200
    return "Token de verificación inválido", 403


@app.route("/webhook", methods=["POST"])
def recibir_webhook():
    data = request.get_json(silent=True) or {}
    for entry in data.get("entry", []):
        for change in entry.get("changes", []):
            value = change.get("value", {})
            for msg in value.get("messages", []):
                if msg.get("type") == "text":
                    remitente = msg.get("from", "")
                    cuerpo = msg.get("text", {}).get("body", "")
                    if remitente and cuerpo and WHATSAPP_TOKEN and PHONE_NUMBER_ID:
                        respuesta = procesar_mensaje(cuerpo, telefono=remitente)
                        requests.post(
                            GRAPH_API_URL,
                            headers={"Authorization": f"Bearer {WHATSAPP_TOKEN}", "Content-Type": "application/json"},
                            json={"messaging_product": "whatsapp", "to": remitente.lstrip("+"), "type": "text", "text": {"body": respuesta}},
                            timeout=15,
                        )
    return jsonify({"status": "EVENT_RECEIVED"}), 200


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
