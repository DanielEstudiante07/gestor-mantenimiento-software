"""
Script de Migración de Datos Legados: JSON -> SQLite3
Actividad 6 - Mantenimiento de Software (SWEBOK V3.0 Sec. 4.4 Migration)
Autor: Daniel Sandoval Cisneros
"""

import json
import os
import shutil
import sqlite3
from datetime import datetime


def migrar_datos(archivo_json="tickets.json", archivo_db="mantenimiento.db", archivar=True):
    if not os.path.exists(archivo_json):
        raise FileNotFoundError(f"No se encontró el origen legado: {archivo_json}")

    # 1. Extracción (Extract) desde formato plano JSON
    with open(archivo_json, "r", encoding="utf-8") as f:
        tickets_legados = json.load(f)

    # 2. Creación de esquema destino en SQLite y carga transaccional (Load)
    conn = sqlite3.connect(archivo_db)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo TEXT NOT NULL,
            descripcion TEXT NOT NULL,
            categoria TEXT NOT NULL CHECK(categoria IN ('Correctivo', 'Adaptativo', 'Perfectivo', 'Preventivo')),
            prioridad TEXT NOT NULL CHECK(prioridad IN ('Alta', 'Media', 'Baja')),
            estado TEXT NOT NULL CHECK(estado IN ('Abierto', 'En Progreso', 'Cerrado')),
            fecha_creacion TEXT NOT NULL,
            fecha_actualizacion TEXT
        )
    """)

    registros_migrados = 0
    for t in tickets_legados:
        cursor.execute(
            """
            INSERT OR REPLACE INTO tickets
            (id, titulo, descripcion, categoria, prioridad, estado, fecha_creacion, fecha_actualizacion)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                t["id"],
                t["titulo"],
                t["descripcion"],
                t["categoria"],
                t["prioridad"],
                t["estado"],
                t["fecha_creacion"],
                t.get("fecha_actualizacion"),
            ),
        )
        registros_migrados += 1

    conn.commit()

    # 3. Verificación de integridad (conteo origen vs destino)
    cursor.execute("SELECT COUNT(*) FROM tickets")
    total_destino = cursor.fetchone()[0]
    conn.close()

    # 4. Archivado de datos legados (Data Archival - SWEBOK Sec. 4.4)
    ruta_archivo = None
    if archivar:
        os.makedirs("archive", exist_ok=True)
        marca = datetime.now().strftime("%Y%m%d_%H%M%S")
        ruta_archivo = os.path.join("archive", f"tickets_legado_{marca}.json")
        shutil.copy2(archivo_json, ruta_archivo)

    return {
        "origen": len(tickets_legados),
        "migrados": registros_migrados,
        "total_db": total_destino,
        "respaldo": ruta_archivo,
    }


if __name__ == "__main__":
    resultado = migrar_datos()
    print("=== REPORTE DE MIGRACIÓN JSON -> SQLITE ===")
    print(f"Registros leídos en JSON : {resultado['origen']}")
    print(f"Registros insertados SQL : {resultado['migrados']}")
    print(f"Total verificado en DB   : {resultado['total_db']}")
    print(f"Respaldo legado generado : {resultado['respaldo']}")