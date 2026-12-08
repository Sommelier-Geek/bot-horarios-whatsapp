from __future__ import annotations

import html
import os
import re
from typing import Dict, List, Optional, Tuple

import requests
from flask import Flask, jsonify, request

app = Flask(__name__)

VERIFY_TOKEN = os.getenv("WHATSAPP_VERIFY_TOKEN", "cheers_horarios_token")
WHATSAPP_TOKEN = os.getenv("WHATSAPP_ACCESS_TOKEN", "")
PHONE_NUMBER_ID = os.getenv("WHATSAPP_PHONE_NUMBER_ID", "")

DAYS: List[str] = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]

STAFF: List[Dict[str, str]] = [
    {"id": "ENC-01", "nombre": "Maximiliano D'Amico", "rol": "Encargado de Punto"},
    {"id": "HOS-01", "nombre": "Host / Cajero 1", "rol": "Host / Cajero"},
    {"id": "SAL-01", "nombre": "Mesero 1 (Apertura/Almuerzo)", "rol": "Mesero / Servicio"},
    {"id": "SAL-02", "nombre": "Mesero 2 (Almuerzo/Tarde)", "rol": "Mesero / Servicio"},
    {"id": "SAL-03", "nombre": "Mesero 3 (Tarde/Cierre)", "rol": "Mesero / Servicio"},
    {"id": "BAR-01", "nombre": "Bartender 1 (Apertura/Tarde)", "rol": "Bartender"},
    {"id": "BAR-02", "nombre": "Bartender 2 (Tarde/Cierre)", "rol": "Bartender"},
]

# Catálogo de turnos (Cierre 23:00 | Recargo nocturno desde 19:00 | 7.5h efectivas por jornada)
SHIFTS: Dict[str, Dict[str, object]] = {
    "T1": {"horario": "10:30-18:00", "horas": 7.5, "nocturnas": 0.0, "cierre_23": False, "partido": False},
    "T2": {"horario": "12:00-19:30", "horas": 7.5, "nocturnas": 0.5, "cierre_23": False, "partido": False},
    "T5": {"horario": "15:30-23:00", "horas": 7.5, "nocturnas": 4.0, "cierre_23": True, "partido": False},
    "TP": {"horario": "11:00-14:30 / 19:00-23:00", "horas": 7.5, "nocturnas": 4.0, "cierre_23": True, "partido": True},
    "DESCANSO": {"horario": "DESCANSO", "horas": 0.0, "nocturnas": 0.0, "cierre_23": False, "partido": False},
}

SCHEDULE_5W: Dict[str, Dict[str, List[str]]] = {
    "Semana 1": {
        "ENC-01": ["T2", "T5", "T2", "T5", "T5", "T5", "DESCANSO"],
        "HOS-01": ["T5", "T5", "T5", "T5", "T5", "T5", "DESCANSO"],
        "SAL-01": ["TP", "T1", "DESCANSO", "T5", "T5", "TP", "T1"],
        "SAL-02": ["T5", "T5", "T5", "TP", "T1", "DESCANSO", "TP"],
        "SAL-03": ["T1", "T5", "T5", "DESCANSO", "TP", "T5", "T5"],
        "BAR-01": ["T5", "T1", "T5", "T1", "T5", "DESCANSO", "T5"],
        "BAR-02": ["T1", "T5", "T1", "T5", "DESCANSO", "T5", "T1"],
    },
    "Semana 2": {
        "ENC-01": ["T5", "T2", "T5", "DESCANSO", "T5", "T5", "T2"],
        "HOS-01": ["DESCANSO", "T5", "T5", "T5", "T5", "T5", "T5"],
        "SAL-01": ["T5", "TP", "T5", "T5", "DESCANSO", "T5", "T5"],
        "SAL-02": ["T5", "T5", "TP", "T1", "TP", "DESCANSO", "T1"],
        "SAL-03": ["T1", "T1", "DESCANSO", "TP", "T5", "T5", "T5"],
        "BAR-01": ["T5", "T5", "T5", "T1", "T5", "T1", "DESCANSO"],
        "BAR-02": ["T1", "DESCANSO", "T1", "T5", "T1", "T5", "T5"],
    },
    "Semana 3": {
        "ENC-01": ["T5", "T5", "DESCANSO", "T2", "T5", "T2", "T5"],
        "HOS-01": ["T5", "T5", "T5", "T5", "T5", "DESCANSO", "T5"],
        "SAL-01": ["TP", "DESCANSO", "T5", "TP", "T1", "T5", "T5"],
        "SAL-02": ["T5", "TP", "T1", "T5", "TP", "T1", "DESCANSO"],
        "SAL-03": ["T1", "T5", "TP", "DESCANSO", "T5", "T5", "T5"],
        "BAR-01": ["T5", "T1", "T5", "DESCANSO", "T5", "T1", "T5"],
        "BAR-02": ["T1", "T5", "T1", "T5", "T1", "T5", "DESCANSO"],
    },
    "Semana 4": {
        "ENC-01": ["T2", "T5", "T5", "T5", "DESCANSO", "T5", "T2"],
        "HOS-01": ["T5", "T5", "T5", "T5", "T5", "T5", "DESCANSO"],
        "SAL-01": ["T5", "TP", "T5", "T5", "T5", "DESCANSO", "TP"],
        "SAL-02": ["T5", "T5", "DESCANSO", "TP", "T5", "T5", "T1"],
        "SAL-03": ["T1", "T1", "TP", "T1", "T1", "T5", "DESCANSO"],
        "BAR-01": ["T5", "T1", "T5", "T1", "DESCANSO", "T5", "T5"],
        "BAR-02": ["T1", "T5", "T1", "T5", "T5", "DESCANSO", "T1"],
    },
    "Semana 5": {
        "ENC-01": ["T5", "DESCANSO", "T2", "T5", "T5", "T5", "T2"],
        "HOS-01": ["T5", "T5", "DESCANSO", "T5", "T5", "T5", "T5"],
        "SAL-01": ["T5", "T5", "TP", "T1", "T1", "TP", "DESCANSO"],
        "SAL-02": ["DESCANSO", "T5", "T5", "T5", "TP", "T5", "T5"],
        "SAL-03": ["T5", "T1", "T1", "T5", "T5", "DESCANSO", "T5"],
        "BAR-01": ["T5", "T1", "T5", "T1", "DESCANSO", "T1", "T5"],
        "BAR-02": ["T1", "T5", "T1", "T5", "T5", "T5", "DESCANSO"],
    },
}


def format_shift(code: str) -> str:
    if code == "DESCANSO":
        return "DESCANSO"
    return f"{code} ({SHIFTS[code]['horario']})"


def format_person_week(person: Dict[str, str], week: str) -> str:
    codes = SCHEDULE_5W[week][person["id"]]
    lines = [f"*{person['nombre']}* ({person['id']} — {person['rol']}) | *{week}*"]
    for day, code in zip(DAYS, codes):
        lines.append(f"• {day}: {format_shift(code)}")
    work_days = sum(1 for c in codes if c != "DESCANSO")
    total_hours = sum(float(SHIFTS[c]["horas"]) for c in codes)
    noct_hours = sum(float(SHIFTS[c]["nocturnas"]) for c in codes)
    closes = sum(1 for c in codes if bool(SHIFTS[c]["cierre_23"]))
    splits = sum(1 for c in codes if bool(SHIFTS[c]["partido"]))
    lines.append(
        f"Total: {work_days} días ({total_hours:.1f} h) | Nocturnas: {noct_hours:.1f} h | "
        f"Cierres 23:00: {closes} | TP: {splits}"
    )
    return "\n".join(lines)


def build_schedule_reply(text: str) -> str:
    cleaned = text.strip()
    lower = cleaned.lower()

    if lower in {"hola", "menu", "menú", "ayuda", "inicio"}:
        return (
            "Consulta de horarios (5 semanas — cierre 23:00):\n"
            "• Por código: *ENC-01*, *HOS-01*, *SAL-01*, *SAL-02*, *SAL-03*, *BAR-01*, *BAR-02*\n"
            "• Por cargo: *encargado*, *host*, *cajera*, *meseros*, *bartenders*\n"
            "• Agrega la semana (ej. *meseros semana 2* o *BAR-01 semana 3*). Por defecto: *Semana 1*."
        )

    week_match = re.search(r"semana\s*([1-5])", lower)
    week = f"Semana {week_match.group(1)}" if week_match else "Semana 1"

    for person in STAFF:
        if person["id"].lower() in lower:
            return format_person_week(person, week)

    matched_group: Optional[Tuple[str, List[Dict[str, str]]]] = None
    if "encargado" in lower or "maximiliano" in lower or "maxi" in lower:
        matched_group = ("Encargado de Punto", [p for p in STAFF if p["id"] == "ENC-01"])
    elif "host" in lower or "cajera" in lower or "cajero" in lower:
        matched_group = ("Host / Cajero", [p for p in STAFF if p["id"] == "HOS-01"])
    elif "mesero" in lower or "salon" in lower or "salón" in lower:
        matched_group = ("Meseros", [p for p in STAFF if "Mesero" in p["rol"]])
    elif "bartender" in lower or "barra" in lower or "bar" in lower:
        matched_group = ("Bartenders", [p for p in STAFF if "Bartender" in p["rol"]])

    if matched_group:
        _, members = matched_group
        return "\n\n".join(format_person_week(m, week) for m in members)

    return (
        f"No reconocí el cargo o código en *{cleaned}*. "
        "Envía *ENC-01*, *HOS-01*, *meseros*, *bartenders* o *menú*."
    )


def send_whatsapp_text(to_wa_id: str, body: str) -> None:
    if not WHATSAPP_TOKEN or not PHONE_NUMBER_ID:
        return
    url = f"https://graph.facebook.com/v21.0/{PHONE_NUMBER_ID}/messages"
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json",
    }
    payload = {
        "messaging_product": "whatsapp",
        "to": to_wa_id,
        "type": "text",
        "text": {"body": body[:4000]},
    }
    requests.post(url, headers=headers, json=payload, timeout=10)


@app.get("/")
def index():
    return jsonify({"status": "ok", "service": "bot-horarios-whatsapp", "preview": "/preview"}), 200


@app.get("/preview")
@app.get("/cargo/<rol>")
def por_cargo(rol: str):
    semana_param = request.args.get("semana", "").strip()
    semana_suffix = f" semana {semana_param}" if semana_param in {"1", "2", "3", "4", "5"} else ""
    consulta = f"{rol}{semana_suffix}"
    reply = build_schedule_reply(consulta)
    return (
        f"<!doctype html><html lang='es'><head><meta charset='utf-8'/>"
        f"<title>Horario - {html.escape(rol)}</title></head>"
        f"<body style='font-family:system-ui,-apple-system,sans-serif;max-width:720px;margin:24px auto;padding:0 16px;background:#f9fafb;color:#111827;'>"
        f"<h2>Horario por cargo: {html.escape(rol)}</h2>"
        f"<p style='color:#4b5563;'>Semanas: "
        f"<a href='/cargo/{html.escape(rol)}?semana=1'>S1</a> · "
        f"<a href='/cargo/{html.escape(rol)}?semana=2'>S2</a> · "
        f"<a href='/cargo/{html.escape(rol)}?semana=3'>S3</a> · "
        f"<a href='/cargo/{html.escape(rol)}?semana=4'>S4</a> · "
        f"<a href='/cargo/{html.escape(rol)}?semana=5'>S5</a></p>"
        f"<div style='background:#dcfce7;border:1px solid #86efac;border-radius:10px;padding:16px;white-space:pre-wrap;line-height:1.5;font-size:14px;'>"
        f"{html.escape(reply)}</div></body></html>",
        200,
        {"Content-Type": "text/html; charset=utf-8"},
    )
def preview():
    query = request.args.get("q", "encargado semana 1")
    reply = build_schedule_reply(query)
    quick_queries = [
        ("Encargado (S1)", "encargado semana 1"),
        ("Host / Cajero (S1)", "host semana 1"),
        ("Meseros (S1)", "meseros semana 1"),
        ("Bartenders (S1)", "bartenders semana 1"),
        ("Meseros (S2)", "meseros semana 2"),
        ("Bartenders (S3)", "bartenders semana 3"),
    ]
    buttons = " ".join(
        f'<a href="/preview?q={html.escape(q)}" style="display:inline-block;margin:4px;padding:8px 12px;'
        f'background:#1f2937;color:#fff;text-decoration:none;border-radius:6px;font-size:13px;">{html.escape(label)}</a>'
        for label, q in quick_queries
    )
    page = f"""<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Pruebas Bot Horarios (23:00)</title>
</head>
<body style="font-family:system-ui,-apple-system,sans-serif;max-width:720px;margin:24px auto;padding:0 16px;background:#f9fafb;color:#111827;">
  <h2 style="margin-bottom:8px;">Simulador WhatsApp — Horarios (Cierre 23:00)</h2>
  <p style="color:#4b5563;margin-top:0;">Consulta por cargo, código (<code>ENC-01</code>, <code>HOS-01</code>, <code>SAL-01..03</code>, <code>BAR-01..02</code>) y semana (1 a 5).</p>
  <div style="margin-bottom:16px;">{buttons}</div>
  <form method="get" action="/preview" style="display:flex;gap:8px;margin-bottom:16px;">
    <input type="text" name="q" value="{html.escape(query)}" placeholder="Ej: meseros semana 4"
           style="flex:1;padding:10px;border:1px solid #d1d5db;border-radius:6px;font-size:15px;" />
    <button type="submit" style="padding:10px 16px;background:#059669;color:#fff;border:none;border-radius:6px;font-weight:600;cursor:pointer;">Consultar</button>
  </form>
  <div style="background:#dcfce7;border:1px solid #86efac;border-radius:10px;padding:16px;white-space:pre-wrap;line-height:1.5;font-size:14px;">{html.escape(reply)}</div>
</body>
</html>"""
    return page, 200, {"Content-Type": "text/html; charset=utf-8"}


@app.get("/webhook")
def verify_webhook():
    mode = request.args.get("hub.mode")
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")
    if mode == "subscribe" and token == VERIFY_TOKEN and challenge:
        return challenge, 200
    return "Forbidden", 403


@app.post("/webhook")
def webhook():
    data = request.get_json(silent=True) or {}
    for entry in data.get("entry", []):
        for change in entry.get("changes", []):
            value = change.get("value", {})
            for msg in value.get("messages", []):
                if msg.get("type") == "text":
                    sender = msg.get("from", "")
                    text = msg.get("text", {}).get("body", "")
                    reply = build_schedule_reply(text)
                    send_whatsapp_text(sender, reply)
    return jsonify({"status": "ok"}), 200


@app.post("/test")
def test_endpoint():
    payload = request.get_json(silent=True) or {}
    query = payload.get("mensaje", "menú")
    return jsonify({"consulta": query, "respuesta": build_schedule_reply(query)}), 200


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=port)
