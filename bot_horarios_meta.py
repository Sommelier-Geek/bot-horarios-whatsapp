import os
from datetime import date, datetime
from zoneinfo import ZoneInfo
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

# Credenciales de WhatsApp Cloud API (Meta for Developers)
# Configúralas en las variables de entorno de Render (Environment)
WHATSAPP_TOKEN = os.environ.get("WHATSAPP_TOKEN", "TU_ACCESS_TOKEN_DE_META")
PHONE_NUMBER_ID = os.environ.get("PHONE_NUMBER_ID", "TU_PHONE_NUMBER_ID")
VERIFY_TOKEN = os.environ.get("VERIFY_TOKEN", "cheers_horarios_2026")

GRAPH_API_URL = f"https://graph.facebook.com/v21.0/{PHONE_NUMBER_ID}/messages"

# Fecha de inicio de la Semana 1 (lunes 7 de diciembre de 2026)
FECHA_INICIO_SEMANA_1 = date(2026, 12, 7)
ZONA_HORARIA = ZoneInfo("America/Bogota")

DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]

# Vincula teléfonos en formato internacional o E.164 (sin '+' o con '+') -> ID de colaborador
TELEFONOS_EQUIPO = {
    "+573021099825": "ENC-01",
    "573021099825": "ENC-01",
    "+573000000002": "HOS-01",
    "+573000000003": "SAL-01",
    "+573000000004": "SAL-02",
    "+573000000005": "SAL-03",
    "+573000000006": "BAR-01",
    "+573000000007": "BAR-02",
}

CICLO = {
    "Semana 1": {
        "nota": "Descanso domingo: Mesero 3 | Cero descansos Jue–Sáb | 42h/sem",
        "equipo": [
            {"id": "ENC-01", "nombre": "Maximiliano D'Amico", "alias": ["maximiliano", "maxi", "encargado"], "rol": "Encargado de Punto", "turnos": ["DESCANSO", "T3 (11:30-19:00)", "T3 (11:30-19:00)", "T4 (12:30-20:00)", "T4 (12:30-20:00)", "T5 (13:00-20:30)", "T5 (13:00-20:30)"]},
            {"id": "HOS-01", "nombre": "Host / Cajero 1", "alias": ["host", "cajero", "caja"], "rol": "Host / Cajero", "turnos": ["T5 (13:00-20:30)", "DESCANSO", "T5 (13:00-20:30)", "T5 (13:00-20:30)", "T5 (13:00-20:30)", "T5 (13:00-20:30)", "T5 (13:00-20:30)"]},
            {"id": "SAL-01", "nombre": "Mesero 1", "alias": ["mesero 1", "sal-01"], "rol": "Mesero / Servicio", "turnos": ["DESCANSO", "T1 (10:30-18:00)", "T1 (10:30-18:00)", "T1 (10:30-18:00)", "T1 (10:30-18:00)", "T1 (10:30-18:00)", "T1 (10:30-18:00)"]},
            {"id": "SAL-02", "nombre": "Mesero 2", "alias": ["mesero 2", "sal-02"], "rol": "Mesero / Servicio", "turnos": ["T1 (10:30-18:00)", "DESCANSO", "T2 (11:00-18:30)", "T2 (11:00-18:30)", "T2 (11:00-18:30)", "T2 (11:00-18:30)", "T4 (12:30-20:00)"]},
            {"id": "SAL-03", "nombre": "Mesero 3", "alias": ["mesero 3", "sal-03"], "rol": "Mesero / Servicio", "turnos": ["T3 (11:30-19:00)", "T5 (13:00-20:30)", "T4 (12:30-20:00)", "T4 (12:30-20:00)", "T4 (12:30-20:00)", "T4 (12:30-20:00)", "DESCANSO"]},
            {"id": "BAR-01", "nombre": "Bartender 1", "alias": ["bartender 1", "bar-01"], "rol": "Bartender", "turnos": ["DESCANSO", "T1 (10:30-18:00)", "T1 (10:30-18:00)", "T2 (11:00-18:30)", "T2 (11:00-18:30)", "T1 (10:30-18:00)", "T1 (10:30-18:00)"]},
            {"id": "BAR-02", "nombre": "Bartender 2", "alias": ["bartender 2", "bar-02"], "rol": "Bartender", "turnos": ["T5 (13:00-20:30)", "T5 (13:00-20:30)", "DESCANSO", "T5 (13:00-20:30)", "T5 (13:00-20:30)", "T5 (13:00-20:30)", "T5 (13:00-20:30)"]},
        ]
    },
    "Semana 2": {
        "nota": "Descanso domingo: Mesero 2 | Cero descansos Jue–Sáb | 42h/sem",
        "equipo": [
            {"id": "ENC-01", "nombre": "Maximiliano D'Amico", "alias": ["maximiliano", "maxi", "encargado"], "rol": "Encargado de Punto", "turnos": ["DESCANSO", "T3 (11:30-19:00)", "T3 (11:30-19:00)", "T4 (12:30-20:00)", "T4 (12:30-20:00)", "T5 (13:00-20:30)", "T5 (13:00-20:30)"]},
            {"id": "HOS-01", "nombre": "Host / Cajero 1", "alias": ["host", "cajero", "caja"], "rol": "Host / Cajero", "turnos": ["T5 (13:00-20:30)", "DESCANSO", "T5 (13:00-20:30)", "T5 (13:00-20:30)", "T5 (13:00-20:30)", "T5 (13:00-20:30)", "T5 (13:00-20:30)"]},
            {"id": "SAL-01", "nombre": "Mesero 1", "alias": ["mesero 1", "sal-01"], "rol": "Mesero / Servicio", "turnos": ["DESCANSO", "T1 (10:30-18:00)", "T1 (10:30-18:00)", "T1 (10:30-18:00)", "T1 (10:30-18:00)", "T1 (10:30-18:00)", "T1 (10:30-18:00)"]},
            {"id": "SAL-02", "nombre": "Mesero 2", "alias": ["mesero 2", "sal-02"], "rol": "Mesero / Servicio", "turnos": ["T1 (10:30-18:00)", "T2 (11:00-18:30)", "T2 (11:00-18:30)", "T2 (11:00-18:30)", "T2 (11:00-18:30)", "T2 (11:00-18:30)", "DESCANSO"]},
            {"id": "SAL-03", "nombre": "Mesero 3", "alias": ["mesero 3", "sal-03"], "rol": "Mesero / Servicio", "turnos": ["T3 (11:30-19:00)", "T5 (13:00-20:30)", "DESCANSO", "T4 (12:30-20:00)", "T4 (12:30-20:00)", "T4 (12:30-20:00)", "T4 (12:30-20:00)"]},
            {"id": "BAR-01", "nombre": "Bartender 1", "alias": ["bartender 1", "bar-01"], "rol": "Bartender", "turnos": ["DESCANSO", "T1 (10:30-18:00)", "T1 (10:30-18:00)", "T2 (11:00-18:30)", "T2 (11:00-18:30)", "T1 (10:30-18:00)", "T1 (10:30-18:00)"]},
            {"id": "BAR-02", "nombre": "Bartender 2", "alias": ["bartender 2", "bar-02"], "rol": "Bartender", "turnos": ["T5 (13:00-20:30)", "T5 (13:00-20:30)", "DESCANSO", "T5 (13:00-20:30)", "T5 (13:00-20:30)", "T5 (13:00-20:30)", "T5 (13:00-20:30)"]},
        ]
    },
    "Semana 3": {
        "nota": "Descanso domingo: Mesero 1 | Cero descansos Jue–Sáb | 42h/sem",
        "equipo": [
            {"id": "ENC-01", "nombre": "Maximiliano D'Amico", "alias": ["maximiliano", "maxi", "encargado"], "rol": "Encargado de Punto", "turnos": ["DESCANSO", "T3 (11:30-19:00)", "T3 (11:30-19:00)", "T4 (12:30-20:00)", "T4 (12:30-20:00)", "T5 (13:00-20:30)", "T5 (13:00-20:30)"]},
            {"id": "HOS-01", "nombre": "Host / Cajero 1", "alias": ["host", "cajero", "caja"], "rol": "Host / Cajero", "turnos": ["T5 (13:00-20:30)", "DESCANSO", "T5 (13:00-20:30)", "T5 (13:00-20:30)", "T5 (13:00-20:30)", "T5 (13:00-20:30)", "T5 (13:00-20:30)"]},
            {"id": "SAL-01", "nombre": "Mesero 1", "alias": ["mesero 1", "sal-01"], "rol": "Mesero / Servicio", "turnos": ["T1 (10:30-18:00)", "T1 (10:30-18:00)", "T1 (10:30-18:00)", "T1 (10:30-18:00)", "T1 (10:30-18:00)", "T1 (10:30-18:00)", "DESCANSO"]},
            {"id": "SAL-02", "nombre": "Mesero 2", "alias": ["mesero 2", "sal-02"], "rol": "Mesero / Servicio", "turnos": ["T1 (10:30-18:00)", "DESCANSO", "T2 (11:00-18:30)", "T2 (11:00-18:30)", "T2 (11:00-18:30)", "T2 (11:00-18:30)", "T4 (12:30-20:00)"]},
            {"id": "SAL-03", "nombre": "Mesero 3", "alias": ["mesero 3", "sal-03"], "rol": "Mesero / Servicio", "turnos": ["T3 (11:30-19:00)", "T5 (13:00-20:30)", "DESCANSO", "T4 (12:30-20:00)", "T4 (12:30-20:00)", "T4 (12:30-20:00)", "T4 (12:30-20:00)"]},
            {"id": "BAR-01", "nombre": "Bartender 1", "alias": ["bartender 1", "bar-01"], "rol": "Bartender", "turnos": ["DESCANSO", "T1 (10:30-18:00)", "T1 (10:30-18:00)", "T2 (11:00-18:30)", "T2 (11:00-18:30)", "T1 (10:30-18:00)", "T1 (10:30-18:00)"]},
            {"id": "BAR-02", "nombre": "Bartender 2", "alias": ["bartender 2", "bar-02"], "rol": "Bartender", "turnos": ["T5 (13:00-20:30)", "T5 (13:00-20:30)", "DESCANSO", "T5 (13:00-20:30)", "T5 (13:00-20:30)", "T5 (13:00-20:30)", "T5 (13:00-20:30)"]},
        ]
    }
}


def obtener_semana_activa(hoy: date) -> str:
    dias_transcurridos = (hoy - FECHA_INICIO_SEMANA_1).days
    semanas_transcurridas = max(0, dias_transcurridos // 7)
    indice_ciclo = (semanas_transcurridas % 3) + 1
    return f"Semana {indice_ciclo}"


def formato_personal(semana: str, persona: dict) -> str:
    lineas = [
        f"👋 Hola *{persona['nombre']}*, tu horario de *{semana}* ({persona['rol']}):",
        ""
    ]
    for i, dia in enumerate(DIAS):
        turno = persona["turnos"][i]
        icono = "🛑" if turno == "DESCANSO" else "•"
        lineas.append(f"{icono} *{dia}:* {turno}")
    lineas.append("")
    lineas.append("⏱️ _42.0h/sem (6 días x 7.0h, break 30 min no remunerado)._")
    return "\n".join(lineas)


def formato_dia(semana: str, dia_idx: int) -> str:
    w = CICLO[semana]
    dia_nombre = DIAS[dia_idx]
    lineas = [f"📌 *EQUIPO DEL DÍA — {dia_nombre.upper()} ({semana.upper()})*", ""]
    activos = 0
    for p in w["equipo"]:
        t = p["turnos"][dia_idx]
        if t == "DESCANSO":
            lineas.append(f"🛑 *{p['nombre']}* ({p['rol']}): DESCANSO")
        else:
            activos += 1
            lineas.append(f"✅ *{p['nombre']}* ({p['rol']}): {t}")
    lineas.append("")
    lineas.append(f"👥 *Activos:* {activos}/{len(w['equipo'])}")
    return "\n".join(lineas)


def formato_resumen(semana: str) -> str:
    w = CICLO[semana]
    lineas = [f"📅 *RESUMEN — {semana.upper()}*", f"_{w['nota']}_", ""]
    for p in w["equipo"]:
        desc = ", ".join([DIAS[i][:3] for i, t in enumerate(p["turnos"]) if t == "DESCANSO"])
        lineas.append(f"• *{p['nombre']}*: Descansa *{desc}* | 42h")
    lineas.append("")
    lineas.append("💬 _Escribe *mi horario*, un *día* (ej. Domingo) o *Semana 1/2/3*._")
    return "\n".join(lineas)


def buscar_persona_por_telefono(telefono: str, equipo: list) -> dict | None:
    limpio = telefono.strip().replace("+", "")
    emp_id = TELEFONOS_EQUIPO.get(telefono.strip()) or TELEFONOS_EQUIPO.get(f"+{limpio}") or TELEFONOS_EQUIPO.get(limpio)
    if not emp_id:
        return None
    return next((p for p in equipo if p["id"] == emp_id), None)


def procesar_mensaje(texto: str, telefono: str) -> str:
    ahora = datetime.now(ZONA_HORARIA)
    hoy = ahora.date()
    msg = texto.strip().lower()

    semana = obtener_semana_activa(hoy)
    for s in ["semana 1", "semana 2", "semana 3"]:
        if s in msg:
            semana = s.title()
            break

    equipo = CICLO[semana]["equipo"]

    if "hoy" in msg:
        return formato_dia(semana, hoy.weekday())
    if "mañana" in msg or "manana" in msg:
        manana = hoy.fromordinal(hoy.toordinal() + 1)
        return formato_dia(obtener_semana_activa(manana), manana.weekday())

    dias_norm = ["lunes", "martes", "miercoles", "jueves", "viernes", "sabado", "domingo"]
    msg_sin_tilde = msg.replace("é", "e").replace("á", "a")
    for idx, d_norm in enumerate(dias_norm):
        if d_norm in msg_sin_tilde:
            return formato_dia(semana, idx)

    if "mi horario" in msg or "mis turnos" in msg:
        persona = buscar_persona_por_telefono(telefono, equipo)
        if persona:
            return formato_personal(semana, persona)
        return "⚠️ Tu número aún no está vinculado a un perfil. Escribe tu cargo (ej. *Mesero 1*, *Bartender 2*, *Maximiliano*)."

    for persona in equipo:
        if any(alias in msg for alias in persona["alias"]):
            return formato_personal(semana, persona)

    if "semana" in msg or "todos" in msg or "equipo" in msg:
        return formato_resumen(semana)

    return (
        f"🤖 *Bot de Turnos ({semana} activa)*\n\n"
        "Escribe una de estas opciones:\n"
        "• *Mi horario* (o tu nombre/cargo, ej. _Mesero 1_)\n"
        "• *Hoy* / *Mañana* / *Domingo* (equipo de ese día)\n"
        "• *Semana 1*, *Semana 2* o *Semana 3* (resumen completo)"
    )


def enviar_mensaje_whatsapp(to_phone: str, texto: str) -> None:
    destinatario = to_phone.strip().lstrip("+")
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json",
    }
    payload = {
        "messaging_product": "whatsapp",
        "recipient_type": "individual",
        "to": destinatario,
        "type": "text",
        "text": {
            "preview_url": False,
            "body": texto,
        },
    }
    try:
        resp = requests.post(GRAPH_API_URL, headers=headers, json=payload, timeout=15)
        if resp.status_code >= 400:
            print(f"Error enviando mensaje WhatsApp ({resp.status_code}): {resp.text}")
    except Exception as exc:
        print(f"Excepción enviando mensaje WhatsApp: {exc}")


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
                    if remitente and cuerpo:
                        respuesta = procesar_mensaje(cuerpo, remitente)
                        enviar_mensaje_whatsapp(remitente, respuesta)

    return jsonify({"status": "EVENT_RECEIVED"}), 200


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
