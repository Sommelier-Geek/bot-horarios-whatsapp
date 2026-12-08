from copy import copy
import openpyxl

SRC_FILE = "Cronograma_5_Semanas_Propinas_Interactivas_2026-v2.xlsx"
OUT_FILE = "Cronograma_5_Semanas_Propinas_Interactivas_2026-v2_2.xlsx"

wb = openpyxl.load_workbook(SRC_FILE)

# 1. Actualizar "Catalogo Turnos" con los nuevos turnos y horas nocturnas desde 19:00
ws_cat = wb["Catalogo Turnos"]
ws_cat["A1"] = "CATÁLOGO DE TURNOS OPERATIVOS (CIERRE 23:00 — RECARGO NOCTURNO DESDE 19:00)"

# Columnas en Catalogo Turnos (filas 5 a 13):
# A: Código / Etiqueta | B: Hora Entrada | C: Hora Salida | D: Horas Efectivas | E: Tiempo Break | F: Horas Nocturnas | G: Horas Diurnas | H: Descripción Operativa
nuevo_catalogo = [
    ("T1 (10:30-18:00)", "10:30", "18:00", 7.5, 0.0, 0.0, 7.5, "Apertura de sala/barra y servicio diurno (7.5h efectivas, 0h nocturna)"),
    ("T2 (12:00-19:30)", "12:00", "19:30", 7.5, 0.0, 0.5, 7.0, "Servicio central de almuerzo y tarde con inicio nocturno a las 19:00 (0.5h noct.)"),
    ("T5 (15:30-23:00)", "15:30", "23:00", 7.5, 0.0, 4.0, 3.5, "Tarde y cierre operativo hasta las 23:00: arqueo de caja/POS, cierre y orden (4.0h noct.)"),
    ("TP (11:00-14:30 / 19:00-23:00)", "11:00/19:00", "14:30/23:00", 7.5, 0.0, 4.0, 3.5, "Turno partido: pico de almuerzo (3.5h diurnas) y cierre nocturno (4.0h nocturnas)"),
    ("DESCANSO", "-", "-", 0.0, 0.0, 0.0, 0.0, "Día de descanso obligatorio semanal remunerado"),
]

# Limpiar filas 5 a 13 y escribir el nuevo catálogo (A5:H9)
for r in range(5, 14):
    for c in range(1, 9):
        ws_cat.cell(r, c).value = None

for idx, row_data in enumerate(nuevo_catalogo, start=5):
    for c_idx, val in enumerate(row_data, start=1):
        ws_cat.cell(idx, c_idx).value = val

# 2. Nuevos cronogramas de 5 semanas (Lunes a Domingo)
SCHEDULE_5W = {
    "Semana 1": {
        "ENC-01": ["T2 (12:00-19:30)", "T5 (15:30-23:00)", "T2 (12:00-19:30)", "T5 (15:30-23:00)", "T5 (15:30-23:00)", "T5 (15:30-23:00)", "DESCANSO"],
        "HOS-01": ["T5 (15:30-23:00)", "T5 (15:30-23:00)", "T5 (15:30-23:00)", "T5 (15:30-23:00)", "T5 (15:30-23:00)", "T5 (15:30-23:00)", "DESCANSO"],
        "SAL-01": ["TP (11:00-14:30 / 19:00-23:00)", "T1 (10:30-18:00)", "DESCANSO", "T5 (15:30-23:00)", "T5 (15:30-23:00)", "TP (11:00-14:30 / 19:00-23:00)", "T1 (10:30-18:00)"],
        "SAL-02": ["T5 (15:30-23:00)", "T5 (15:30-23:00)", "T5 (15:30-23:00)", "TP (11:00-14:30 / 19:00-23:00)", "T1 (10:30-18:00)", "DESCANSO", "TP (11:00-14:30 / 19:00-23:00)"],
        "SAL-03": ["T1 (10:30-18:00)", "T5 (15:30-23:00)", "T5 (15:30-23:00)", "DESCANSO", "TP (11:00-14:30 / 19:00-23:00)", "T5 (15:30-23:00)", "T5 (15:30-23:00)"],
        "BAR-01": ["T5 (15:30-23:00)", "T1 (10:30-18:00)", "T5 (15:30-23:00)", "T1 (10:30-18:00)", "T5 (15:30-23:00)", "DESCANSO", "T5 (15:30-23:00)"],
        "BAR-02": ["T1 (10:30-18:00)", "T5 (15:30-23:00)", "T1 (10:30-18:00)", "T5 (15:30-23:00)", "DESCANSO", "T5 (15:30-23:00)", "T1 (10:30-18:00)"],
    },
    "Semana 2": {
        "ENC-01": ["T5 (15:30-23:00)", "T2 (12:00-19:30)", "T5 (15:30-23:00)", "DESCANSO", "T5 (15:30-23:00)", "T5 (15:30-23:00)", "T2 (12:00-19:30)"],
        "HOS-01": ["DESCANSO", "T5 (15:30-23:00)", "T5 (15:30-23:00)", "T5 (15:30-23:00)", "T5 (15:30-23:00)", "T5 (15:30-23:00)", "T5 (15:30-23:00)"],
        "SAL-01": ["T5 (15:30-23:00)", "TP (11:00-14:30 / 19:00-23:00)", "T5 (15:30-23:00)", "T5 (15:30-23:00)", "DESCANSO", "T5 (15:30-23:00)", "T5 (15:30-23:00)"],
        "SAL-02": ["T5 (15:30-23:00)", "T5 (15:30-23:00)", "TP (11:00-14:30 / 19:00-23:00)", "T1 (10:30-18:00)", "TP (11:00-14:30 / 19:00-23:00)", "DESCANSO", "T1 (10:30-18:00)"],
        "SAL-03": ["T1 (10:30-18:00)", "T1 (10:30-18:00)", "DESCANSO", "TP (11:00-14:30 / 19:00-23:00)", "T5 (15:30-23:00)", "T5 (15:30-23:00)", "T5 (15:30-23:00)"],
        "BAR-01": ["T5 (15:30-23:00)", "T5 (15:30-23:00)", "T5 (15:30-23:00)", "T1 (10:30-18:00)", "T5 (15:30-23:00)", "T1 (10:30-18:00)", "DESCANSO"],
        "BAR-02": ["T1 (10:30-18:00)", "DESCANSO", "T1 (10:30-18:00)", "T5 (15:30-23:00)", "T1 (10:30-18:00)", "T5 (15:30-23:00)", "T5 (15:30-23:00)"],
    },
    "Semana 3": {
        "ENC-01": ["T5 (15:30-23:00)", "T5 (15:30-23:00)", "DESCANSO", "T2 (12:00-19:30)", "T5 (15:30-23:00)", "T2 (12:00-19:30)", "T5 (15:30-23:00)"],
        "HOS-01": ["T5 (15:30-23:00)", "T5 (15:30-23:00)", "T5 (15:30-23:00)", "T5 (15:30-23:00)", "T5 (15:30-23:00)", "DESCANSO", "T5 (15:30-23:00)"],
        "SAL-01": ["TP (11:00-14:30 / 19:00-23:00)", "DESCANSO", "T5 (15:30-23:00)", "TP (11:00-14:30 / 19:00-23:00)", "T1 (10:30-18:00)", "T5 (15:30-23:00)", "T5 (15:30-23:00)"],
        "SAL-02": ["T5 (15:30-23:00)", "TP (11:00-14:30 / 19:00-23:00)", "T1 (10:30-18:00)", "T5 (15:30-23:00)", "TP (11:00-14:30 / 19:00-23:00)", "T1 (10:30-18:00)", "DESCANSO"],
        "SAL-03": ["T1 (10:30-18:00)", "T5 (15:30-23:00)", "TP (11:00-14:30 / 19:00-23:00)", "DESCANSO", "T5 (15:30-23:00)", "T5 (15:30-23:00)", "T5 (15:30-23:00)"],
        "BAR-01": ["T5 (15:30-23:00)", "T1 (10:30-18:00)", "T5 (15:30-23:00)", "DESCANSO", "T5 (15:30-23:00)", "T1 (10:30-18:00)", "T5 (15:30-23:00)"],
        "BAR-02": ["T1 (10:30-18:00)", "T5 (15:30-23:00)", "T1 (10:30-18:00)", "T5 (15:30-23:00)", "T1 (10:30-18:00)", "T5 (15:30-23:00)", "DESCANSO"],
    },
    "Semana 4": {
        "ENC-01": ["T2 (12:00-19:30)", "T5 (15:30-23:00)", "T5 (15:30-23:00)", "T5 (15:30-23:00)", "DESCANSO", "T5 (15:30-23:00)", "T2 (12:00-19:30)"],
        "HOS-01": ["T5 (15:30-23:00)", "T5 (15:30-23:00)", "T5 (15:30-23:00)", "T5 (15:30-23:00)", "T5 (15:30-23:00)", "T5 (15:30-23:00)", "DESCANSO"],
        "SAL-01": ["T5 (15:30-23:00)", "TP (11:00-14:30 / 19:00-23:00)", "T5 (15:30-23:00)", "T5 (15:30-23:00)", "T5 (15:30-23:00)", "DESCANSO", "TP (11:00-14:30 / 19:00-23:00)"],
        "SAL-02": ["T5 (15:30-23:00)", "T5 (15:30-23:00)", "DESCANSO", "TP (11:00-14:30 / 19:00-23:00)", "T5 (15:30-23:00)", "T5 (15:30-23:00)", "T1 (10:30-18:00)"],
        "SAL-03": ["T1 (10:30-18:00)", "T1 (10:30-18:00)", "TP (11:00-14:30 / 19:00-23:00)", "T1 (10:30-18:00)", "T1 (10:30-18:00)", "T5 (15:30-23:00)", "DESCANSO"],
        "BAR-01": ["T5 (15:30-23:00)", "T1 (10:30-18:00)", "T5 (15:30-23:00)", "T1 (10:30-18:00)", "DESCANSO", "T5 (15:30-23:00)", "T5 (15:30-23:00)"],
        "BAR-02": ["T1 (10:30-18:00)", "T5 (15:30-23:00)", "T1 (10:30-18:00)", "T5 (15:30-23:00)", "T5 (15:30-23:00)", "DESCANSO", "T1 (10:30-18:00)"],
    },
    "Semana 5": {
        "ENC-01": ["T5 (15:30-23:00)", "DESCANSO", "T2 (12:00-19:30)", "T5 (15:30-23:00)", "T5 (15:30-23:00)", "T5 (15:30-23:00)", "T2 (12:00-19:30)"],
        "HOS-01": ["T5 (15:30-23:00)", "T5 (15:30-23:00)", "DESCANSO", "T5 (15:30-23:00)", "T5 (15:30-23:00)", "T5 (15:30-23:00)", "T5 (15:30-23:00)"],
        "SAL-01": ["T5 (15:30-23:00)", "T5 (15:30-23:00)", "TP (11:00-14:30 / 19:00-23:00)", "T1 (10:30-18:00)", "T1 (10:30-18:00)", "TP (11:00-14:30 / 19:00-23:00)", "DESCANSO"],
        "SAL-02": ["DESCANSO", "T5 (15:30-23:00)", "T5 (15:30-23:00)", "T5 (15:30-23:00)", "TP (11:00-14:30 / 19:00-23:00)", "T5 (15:30-23:00)", "T5 (15:30-23:00)"],
        "SAL-03": ["T5 (15:30-23:00)", "T1 (10:30-18:00)", "T1 (10:30-18:00)", "T5 (15:30-23:00)", "T5 (15:30-23:00)", "DESCANSO", "T5 (15:30-23:00)"],
        "BAR-01": ["T5 (15:30-23:00)", "T1 (10:30-18:00)", "T5 (15:30-23:00)", "T1 (10:30-18:00)", "DESCANSO", "T1 (10:30-18:00)", "T5 (15:30-23:00)"],
        "BAR-02": ["T1 (10:30-18:00)", "T5 (15:30-23:00)", "T1 (10:30-18:00)", "T5 (15:30-23:00)", "T5 (15:30-23:00)", "T5 (15:30-23:00)", "DESCANSO"],
    },
}

ws_cron = wb["Cronograma 5 Semanas"]
ws_cron["A2"] = "Operación con cierre 23:00 (incluye turnos T1, T2, T5 y turno partido TP) | Recargo nocturno desde 19:00 (7:00 p.m.)"

week_blocks = [
    ("Semana 1", 6),
    ("Semana 2", 17),
    ("Semana 3", 28),
    ("Semana 4", 39),
    ("Semana 5", 50),
]

for wk_name, start_row in week_blocks:
    wk_data = SCHEDULE_5W[wk_name]
    for offset in range(7):
        r = start_row + offset
        pid = ws_cron.cell(r, 1).value
        if pid in wk_data:
            for d_idx, shift_label in enumerate(wk_data[pid]):
                ws_cron.cell(r, 4 + d_idx).value = shift_label
        # Apuntar SUMPRODUCT al rango actualizado 'Catalogo Turnos'!$A$5:$A$9
        ws_cron.cell(r, 14).value = f"=SUMPRODUCT(SUMIF('Catalogo Turnos'!$A$5:$A$9, D{r}:J{r}, 'Catalogo Turnos'!$D$5:$D$9))"
        ws_cron.cell(r, 16).value = f"=SUMPRODUCT(SUMIF('Catalogo Turnos'!$A$5:$A$9, D{r}:J{r}, 'Catalogo Turnos'!$F$5:$F$9))"

# 3. Corregir referencias de filas en "Consolidado 5 Semanas" (filas 5 a 11)
# Filas de personas en Cronograma 5 Semanas por semana:
# S1: 6..12 | S2: 17..23 | S3: 28..34 | S4: 39..45 | S5: 50..56
ws_cons = wb["Consolidado 5 Semanas"]
person_rows = {
    5: (6, 17, 28, 39, 50),
    6: (7, 18, 29, 40, 51),
    7: (8, 19, 30, 41, 52),
    8: (9, 20, 31, 42, 53),
    9: (10, 21, 32, 43, 54),
    10: (11, 22, 33, 44, 55),
    11: (12, 23, 34, 45, 56),
}

for r_cons, (r1, r2, r3, r4, r5) in person_rows.items():
    ws_cons.cell(r_cons, 4).value = (
        f"='Cronograma 5 Semanas'!N{r1}+'Cronograma 5 Semanas'!N{r2}+"
        f"'Cronograma 5 Semanas'!N{r3}+'Cronograma 5 Semanas'!N{r4}+'Cronograma 5 Semanas'!N{r5}"
    )
    ws_cons.cell(r_cons, 6).value = (
        f"='Cronograma 5 Semanas'!P{r1}+'Cronograma 5 Semanas'!P{r2}+"
        f"'Cronograma 5 Semanas'!P{r3}+'Cronograma 5 Semanas'!P{r4}+'Cronograma 5 Semanas'!P{r5}"
    )
    ws_cons.cell(r_cons, 7).value = (
        f"=IF('Cronograma 5 Semanas'!J{r1}<>\"DESCANSO\",1,0)+"
        f"IF('Cronograma 5 Semanas'!J{r2}<>\"DESCANSO\",1,0)+"
        f"IF('Cronograma 5 Semanas'!J{r3}<>\"DESCANSO\",1,0)+"
        f"IF('Cronograma 5 Semanas'!J{r4}<>\"DESCANSO\",1,0)+"
        f"IF('Cronograma 5 Semanas'!J{r5}<>\"DESCANSO\",1,0)"
    )
    ws_cons.cell(r_cons, 8).value = (
        f"=IF('Cronograma 5 Semanas'!J{r1}=\"DESCANSO\",1,0)+"
        f"IF('Cronograma 5 Semanas'!J{r2}=\"DESCANSO\",1,0)+"
        f"IF('Cronograma 5 Semanas'!J{r3}=\"DESCANSO\",1,0)+"
        f"IF('Cronograma 5 Semanas'!J{r4}=\"DESCANSO\",1,0)+"
        f"IF('Cronograma 5 Semanas'!J{r5}=\"DESCANSO\",1,0)"
    )

wb.save(OUT_FILE)
print("Generado:", OUT_FILE)
