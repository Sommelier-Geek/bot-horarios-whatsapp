from __future__ import annotations

import csv
from pathlib import Path
from typing import Dict, List

DAYS: List[str] = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]

STAFF: List[Dict[str, str]] = [
    {"id": "ENC-01", "nombre": "Maximiliano D'Amico", "rol": "Encargado de Punto"},
    {"id": "HOS-01", "nombre": "Cajera / Host", "rol": "Cajera / Host"},
    {"id": "SAL-01", "nombre": "Mesero 1", "rol": "Mesero"},
    {"id": "SAL-02", "nombre": "Mesero 2", "rol": "Mesero"},
    {"id": "SAL-03", "nombre": "Mesero 3", "rol": "Mesero"},
    {"id": "BAR-01", "nombre": "Bartender 1", "rol": "Bartender"},
    {"id": "BAR-02", "nombre": "Bartender 2", "rol": "Bartender"},
]

SHIFTS: Dict[str, Dict[str, object]] = {
    "T1": {"horario": "10:30-18:00", "horas": 7.5, "cierre_23": False, "partido": False},
    "T2": {"horario": "12:00-19:30", "horas": 7.5, "cierre_23": False, "partido": False},
    "T5": {"horario": "15:30-23:00", "horas": 7.5, "cierre_23": True, "partido": False},
    "TP": {"horario": "11:00-14:30 / 19:00-23:00", "horas": 7.5, "cierre_23": True, "partido": True},
    "DESCANSO": {"horario": "DESCANSO", "horas": 0.0, "cierre_23": False, "partido": False},
}

SCHEDULE_5W: Dict[str, Dict[str, List[str]]] = {
    "Semana 1": {
        "ENC-01": ["T2", "T5", "T2", "T5", "T5", "T5", "DESCANSO"],
        "HOS-01": ["T5", "T5", "T5", "T5", "T5", "T5", "DESCANSO"],
        "SAL-01": ["T5", "T5", "DESCANSO", "TP", "T5", "T5", "T1"],
        "SAL-02": ["T5", "T1", "T5", "T5", "T1", "DESCANSO", "T5"],
        "SAL-03": ["T1", "TP", "TP", "DESCANSO", "TP", "T5", "T5"],
        "BAR-01": ["T5", "T1", "T5", "T1", "T5", "DESCANSO", "T5"],
        "BAR-02": ["T1", "T5", "T1", "T5", "DESCANSO", "T5", "T1"],
    },
    "Semana 2": {
        "ENC-01": ["T5", "T2", "T5", "DESCANSO", "T5", "T5", "T2"],
        "HOS-01": ["DESCANSO", "T5", "T5", "T5", "T5", "T5", "T5"],
        "SAL-01": ["T1", "T5", "T5", "T5", "DESCANSO", "T5", "T1"],
        "SAL-02": ["TP", "T1", "TP", "T5", "T5", "DESCANSO", "T5"],
        "SAL-03": ["T5", "TP", "DESCANSO", "T1", "T5", "T5", "TP"],
        "BAR-01": ["T1", "T5", "T1", "T5", "T5", "T1", "DESCANSO"],
        "BAR-02": ["T5", "DESCANSO", "T5", "T1", "T1", "T5", "T5"],
    },
    "Semana 3": {
        "ENC-01": ["T5", "T5", "DESCANSO", "T2", "T5", "T2", "T5"],
        "HOS-01": ["T5", "T5", "T5", "T5", "T5", "DESCANSO", "T5"],
        "SAL-01": ["T5", "DESCANSO", "TP", "T5", "T5", "T1", "T5"],
        "SAL-02": ["T1", "T5", "T5", "TP", "T1", "T5", "DESCANSO"],
        "SAL-03": ["TP", "TP", "T1", "DESCANSO", "TP", "T1", "T5"],
        "BAR-01": ["T5", "T1", "T5", "DESCANSO", "T5", "T1", "T5"],
        "BAR-02": ["T1", "T5", "T1", "T5", "T1", "T5", "DESCANSO"],
    },
    "Semana 4": {
        "ENC-01": ["T2", "T5", "T5", "T5", "DESCANSO", "T5", "T2"],
        "HOS-01": ["T5", "T5", "T5", "T5", "T5", "T5", "DESCANSO"],
        "SAL-01": ["T1", "T5", "T1", "TP", "T5", "DESCANSO", "T5"],
        "SAL-02": ["T5", "TP", "DESCANSO", "T5", "T1", "T5", "T1"],
        "SAL-03": ["TP", "T1", "T5", "T1", "TP", "T5", "DESCANSO"],
        "BAR-01": ["T1", "T5", "T1", "T5", "DESCANSO", "T5", "T1"],
        "BAR-02": ["T5", "T1", "T5", "T1", "T5", "DESCANSO", "T5"],
    },
    "Semana 5": {
        "ENC-01": ["T5", "DESCANSO", "T2", "T5", "T5", "T5", "T2"],
        "HOS-01": ["T5", "T5", "DESCANSO", "T5", "T5", "T5", "T5"],
        "SAL-01": ["T5", "T1", "T5", "T1", "T5", "T1", "DESCANSO"],
        "SAL-02": ["DESCANSO", "TP", "T1", "T5", "TP", "T5", "T1"],
        "SAL-03": ["T1", "T5", "TP", "T5", "T1", "DESCANSO", "T5"],
        "BAR-01": ["T5", "T1", "T5", "T1", "DESCANSO", "T5", "T1"],
        "BAR-02": ["T1", "T5", "T1", "T5", "T5", "T1", "DESCANSO"],
    },
}


def format_shift(person_id: str, code: str) -> str:
    if code == "DESCANSO":
        return "DESCANSO (Respaldo caja)" if person_id == "HOS-01" else "DESCANSO"
    return f"{code} ({SHIFTS[code]['horario']})"


def export_csv(output_path: Path) -> None:
    headers = [
        "Semana",
        "ID",
        "Nombre",
        "Rol",
        *DAYS,
        "Días Trabajados",
        "Horas Semanales",
        "Cierres 23:00 (T5/TP)",
        "Turnos Partidos (TP)",
    ]

    with output_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)

        for week, week_map in SCHEDULE_5W.items():
            for person in STAFF:
                pid = person["id"]
                codes = week_map[pid]
                formatted = [format_shift(pid, c) for c in codes]
                work_days = sum(1 for c in codes if c != "DESCANSO")
                hours = work_days * 7.5
                closes = sum(1 for c in codes if bool(SHIFTS[c]["cierre_23"]))
                splits = sum(1 for c in codes if bool(SHIFTS[c]["partido"]))

                writer.writerow(
                    [week, pid, person["nombre"], person["rol"], *formatted, work_days, hours, closes, splits]
                )


if __name__ == "__main__":
    out_file = Path("horarios_5_semanas_cierre_2300.csv")
    export_csv(out_file)
    print(f"CSV generado en: {out_file.resolve()}")
