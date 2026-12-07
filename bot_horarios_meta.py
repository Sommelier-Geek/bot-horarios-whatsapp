       import os
from datetime import date, datetime
from zoneinfo import ZoneInfo
import requests
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

# Credenciales opcionales si en el futuro deseas reactivar Meta WhatsApp Cloud API
WHATSAPP_TOKEN = os.environ.get("WHATSAPP_TOKEN", "")
PHONE_NUMBER_ID = os.environ.get("PHONE_NUMBER_ID", "")
VERIFY_TOKEN = os.environ.get("VERIFY_TOKEN", "cheers_horarios_2026")
GRAPH_API_URL = f"https://graph.facebook.com/v21.0/{PHONE_NUMBER_ID}/messages"

FECHA_INICIO_SEMANA_1 = date(2026, 12, 7)
ZONA_HORARIA = ZoneInfo("America/Bogota")
DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]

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

CHAT_HTML = """
<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <title>Turnos Bot • Chat</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }
    body { background: #111b21; display: flex; justify-content: center; height: 100dvh; }
    .app { width: 100%; max-width: 480px; height: 100dvh; display: flex; flex-direction: column; background: #efeae2; position: relative; box-shadow: 0 0 25px rgba(0,0,0,0.45); }
    .header { background: #075e54; color: #fff; padding: 10px 14px; display: flex; align-items: center; justify-content: space-between; gap: 8px; z-index: 10; }
    .header-left { display: flex; align-items: center; gap: 10px; }
    .avatar { width: 38px; height: 38px; border-radius: 50%; background: #25d366; color: #075e54; font-weight: 700; display: flex; align-items: center; justify-content: center; font-size: 16px; }
    .title-box h1 { font-size: 15px; font-weight: 600; }
    .title-box span { font-size: 11px; color: #cde7e3; display: block; }
    select.user-select { background: #054d44; color: #fff; border: 1px solid rgba(255,255,255,0.25); border-radius: 8px; padding: 6px 8px; font-size: 12px; outline: none; max-width: 155px; }
    .messages { flex: 1; padding: 14px 12px; overflow-y: auto; display: flex; flex-direction: column; gap: 8px; background-image: radial-gradient(#d6cfc2 1px, transparent 1px); background-size: 18px 18px; }
    .msg { max-width: 84%; padding: 8px 11px 6px; border-radius: 10px; font-size: 14px; line-height: 1.4; word-wrap: break-word; position: relative; box-shadow: 0 1px 1px rgba(0,0,0,0.12); }
    .msg.bot { align-self: flex-start; background: #ffffff; color: #111b21; border-top-left-radius: 2px; }
    .msg.user { align-self: flex-end; background: #d9fdd3; color: #111b21; border-top-right-radius: 2px; }
    .meta { font-size: 10px; color: #667781; text-align: right; margin-top: 4px; }
    .user .meta::after { content: " ✓✓"; color: #53bdeb; font-weight: bold; }
    .quick-bar { display: flex; gap: 6px; padding: 7px 10px; overflow-x: auto; background: #f0f2f5; border-top: 1px solid #ddd; scrollbar-width: none; }
    .quick-bar::-webkit-scrollbar { display: none; }
    .chip { background: #fff; border: 1px solid #d1d7db; color: #075e54; border-radius: 16px; padding: 6px 12px; font-size: 12.5px; font-weight: 500; white-space: nowrap; cursor: pointer; }
    .chip:active { background: #d9fdd3; }
    .input-bar { background: #f0f2f5; padding: 8px 10px; display: flex; gap: 8px; align-items: center; }
    .input-bar input { flex: 1; border: none; border-radius: 22px; padding: 11px 15px; font-size: 14.5px; outline: none; background: #fff; }
    .send-btn { width: 42px; height: 42px; border-radius: 50%; border: none; background: #00a884; color: #fff; font-size: 18px; cursor: pointer; display: flex; align-items: center; justify-content: center; }
    .send-btn:active { background: #008f70; }
  </style>
</head>
<body>
  <div class="app">
    <div class="header">
      <div class="header-left">
        <div class="avatar">TB</div>
        <div class="title-box">
          <h1>Control de Turnos</h1>
          <span>en línea • ciclo 3 semanas</span>
        </div>
      </div>
      <select id="userSelect" class="user-select" title="Selecciona tu perfil">
        <option value="ENC-01">Maximiliano (ENC-01)</option>
        <option value="HOS-01">Host / Cajero 1</option>
        <option value="SAL-01">Mesero 1</option>
        <option value="SAL-02">Mesero 2</option>
        <option value="SAL-03">Mesero 3</option>
        <option value="BAR-01">Bartender 1</option>
        <option value="BAR-02">Bartender 2</option>
      </select>
    </div>

    <div id="messages" class="messages"></div>

    <div class="quick-bar">
      <button class="chip" onclick="sendQuick('Mi horario')">Mi horario</button>
      <button class="chip" onclick="sendQuick('Hoy')">Hoy</button>
      <button class="chip" onclick="sendQuick('Mañana')">Mañana</button>
      <button class="chip" onclick="sendQuick('Domingo')">Domingo</button>
      <button class="chip" onclick="sendQuick('Semana 1')">Semana 1</button>
      <button class="chip" onclick="sendQuick('Semana 2')">Semana 2</button>
      <button class="chip" onclick="sendQuick('Semana 3')">Semana 3</button>
    </div>

    <form class="input-bar" onsubmit="handleSend(event)">
      <input id="msgInput" type="text" placeholder="Escribe un mensaje..." autocomplete="off" />
      <button type="submit" class="send-btn">➤</button>
    </form>
  </div>

  <script>
    const messagesEl = document.getElementById("messages");
    const inputEl = document.getElementById("msgInput");
    const userSelect = document.getElementById("userSelect");

    const params = new URLSearchParams(window.location.search);
    const urlUser = params.get("user");
    if (urlUser) {
      userSelect.value = urlUser.toUpperCase();
    }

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

    function addBubble(text, sender) {
      const div = document.createElement("div");
      div.className = "msg " + sender;
      div.innerHTML = formatWhatsAppText(text) + '<div class="meta">' + horaActual() + '</div>';
      messagesEl.appendChild(div);
      messagesEl.scrollTop = messagesEl.scrollHeight;
    }

    async function sendMessage(text) {
      if (!text.trim()) return;
      addBubble(text, "user");
      inputEl.value = "";
      try {
        const res = await fetch("/api/chat", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ message: text, user_id: userSelect.value })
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

    addBubble("👋 ¡Hola! Selecciona tu perfil arriba y toca *Mi horario*, *Hoy* o escribe cualquier consulta.", "bot");
  </script>
</body>
</html>
"""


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


def buscar_persona(telefono: str, user_id: str, equipo: list) -> dict | None:
    if user_id:
        encontrado = next((p for p in equipo if p["id"] == user_id.upper()), None)
        if encontrado:
            return encontrado
    if telefono:
        limpio = telefono.strip().replace("+", "")
        emp_id = TELEFONOS_EQUIPO.get(telefono.strip()) or TELEFONOS_EQUIPO.get(f"+{limpio}") or TELEFONOS_EQUIPO.get(limpio)
        if emp_id:
            return next((p for p in equipo if p["id"] == emp_id), None)
    return None


def procesar_mensaje(texto: str, telefono: str = "", user_id: str = "") -> str:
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
        persona = buscar_persona(telefono, user_id, equipo)
        if persona:
            return formato_personal(semana, persona)
        return "⚠️ Selecciona tu perfil arriba o escribe tu cargo (ej. *Mesero 1*, *Bartender 2*, *Maximiliano*)."

    for persona in equipo:
        if any(alias in msg for alias in persona["alias"]):
            return formato_personal(semana, persona)

    if "semana" in msg or "todos" in msg or "equipo" in msg:
        return formato_resumen(semana)

    return (
        f"🤖 *Bot de Turnos ({semana} activa)*\n\n"
        "Escribe o toca una opción:\n"
        "• *Mi horario* (o tu cargo, ej. _Mesero 1_)\n"
        "• *Hoy* / *Mañana* / *Domingo*\n"
        "• *Semana 1*, *Semana 2* o *Semana 3*"
    )


@app.route("/", methods=["GET"])
def home_chat():
    return render_template_string(CHAT_HTML)


@app.route("/api/chat", methods=["POST"])
def api_chat():
    data = request.get_json(silent=True) or {}
    mensaje = data.get("message", "")
    user_id = data.get("user_id", "")
    respuesta = procesar_mensaje(mensaje, user_id=user_id)
    return jsonify({"reply": respuesta})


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
