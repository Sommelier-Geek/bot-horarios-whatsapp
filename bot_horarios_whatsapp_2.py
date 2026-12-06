import os
from datetime import date, datetime
from zoneinfo import ZoneInfo
from flask import Flask, request, Response
from twilio.twiml.messaging_response import MessagingResponse

app = Flask(__name__)

# Fecha de inicio de la Semana 1 (lunes siguiente a la fecha actual)
FECHA_INICIO_SEMANA_1 = date(2026, 12, 7)
ZONA_HORARIA = ZoneInfo("America/Bogota")

DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]

# Teléfonos WhatsApp -> ID de colaborador (formato +573001234567)
TELEFONOS_EQUIPO = {
    "+573021099825": "ENC-01",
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
        emp_id = TELEFONOS_EQUIPO.get(telefono)
        if emp_id:
            persona = next((p for p in equipo if p["id"] == emp_id), None)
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


@app.route("/whatsapp", methods=["POST"])
def whatsapp_webhook():
    incoming_msg = request.values.get("Body", "")
    sender_phone = request.values.get("From", "").replace("whatsapp:", "")

    respuesta_texto = procesar_mensaje(incoming_msg, sender_phone)

    resp = MessagingResponse()
    resp.message(respuesta_texto)
    return Response(str(resp), mimetype="application/xml")


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
