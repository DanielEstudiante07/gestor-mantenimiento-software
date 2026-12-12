"""
Sistema de Gestión de Solicitudes de Mantenimiento de Software (CLI - v3.0.0 SQLite)
Autor: Daniel Sandoval Cisneros
Curso: Mantenimiento de Software - Corporación Universitaria Iberoamericana
"""

import sqlite3
from contextlib import contextmanager
from datetime import datetime

CATEGORIAS_VALIDAS = ("Correctivo", "Adaptativo", "Perfectivo", "Preventivo")
PRIORIDADES_VALIDAS = ("Alta", "Media", "Baja")
ESTADOS_VALIDOS = ("Abierto", "En Progreso", "Cerrado")


class GestorMantenimiento:
    def __init__(self, db_path="mantenimiento.db"):
        self.db_path = db_path
        self._inicializar_esquema()

    @contextmanager
    def _conectar(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _inicializar_esquema(self):
        with self._conectar() as conn:
            conn.execute("""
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

    def crear_ticket(self, titulo, descripcion, categoria, prioridad):
        if not titulo or not titulo.strip():
            raise ValueError("El título del ticket no puede estar vacío.")
        if not descripcion or not descripcion.strip():
            raise ValueError("La descripción del ticket no puede estar vacía.")
        cat_norm = categoria.strip().capitalize()
        prio_norm = prioridad.strip().capitalize()
        if cat_norm not in CATEGORIAS_VALIDAS:
            raise ValueError(f"Categoría inválida. Use: {', '.join(CATEGORIAS_VALIDAS)}")
        if prio_norm not in PRIORIDADES_VALIDAS:
            raise ValueError(f"Prioridad inválida. Use: {', '.join(PRIORIDADES_VALIDAS)}")

        fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self._conectar() as conn:
            cursor = conn.execute(
                """
                INSERT INTO tickets (titulo, descripcion, categoria, prioridad, estado, fecha_creacion, fecha_actualizacion)
                VALUES (?, ?, ?, ?, 'Abierto', ?, NULL)
                """,
                (titulo.strip(), descripcion.strip(), cat_norm, prio_norm, fecha_actual),
            )
            ticket_id = cursor.lastrowid
            fila = conn.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
            return dict(fila)

    def listar_tickets(self):
        with self._conectar() as conn:
            filas = conn.execute("SELECT * FROM tickets ORDER BY id ASC").fetchall()
            return [dict(f) for f in filas]

    def filtrar_por_categoria(self, categoria):
        with self._conectar() as conn:
            filas = conn.execute(
                "SELECT * FROM tickets WHERE LOWER(categoria) = LOWER(?) ORDER BY id ASC",
                (categoria.strip(),),
            ).fetchall()
            return [dict(f) for f in filas]

    def actualizar_estado(self, ticket_id, nuevo_estado):
        estado_norm = nuevo_estado.strip().title()
        if estado_norm not in ESTADOS_VALIDOS:
            raise ValueError(f"Estado inválido. Use: {', '.join(ESTADOS_VALIDOS)}")
        fecha_act = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self._conectar() as conn:
            cursor = conn.execute(
                "UPDATE tickets SET estado = ?, fecha_actualizacion = ? WHERE id = ?",
                (estado_norm, fecha_act, ticket_id),
            )
            if cursor.rowcount == 0:
                raise LookupError(f"No existe un ticket con ID #{ticket_id}.")
            fila = conn.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
            return dict(fila)

    def generar_metricas(self):
        tickets = self.listar_tickets()
        total = len(tickets)
        por_categoria = {cat: 0 for cat in CATEGORIAS_VALIDAS}
        por_estado = {est: 0 for est in ESTADOS_VALIDOS}
        for t in tickets:
            por_categoria[t["categoria"]] = por_categoria.get(t["categoria"], 0) + 1
            por_estado[t["estado"]] = por_estado.get(t["estado"], 0) + 1
        return {
            "total": total,
            "por_categoria": por_categoria,
            "por_estado": por_estado,
        }


def mostrar_menu():
    print("\n=== GESTOR DE MANTENIMIENTO DE SOFTWARE (v3.0.0 - SQLite) ===")
    print("1. Registrar nueva solicitud de mantenimiento")
    print("2. Listar todas las solicitudes")
    print("3. Filtrar solicitudes por categoría")
    print("4. Actualizar estado de una solicitud")
    print("5. Generar reporte de métricas de mantenimiento")
    print("0. Salir")


def main():
    gestor = GestorMantenimiento()
    while True:
        mostrar_menu()
        opcion = input("Seleccione una opción: ").strip()

        if opcion == "1":
            try:
                titulo = input("Título del ticket: ").strip()
                descripcion = input("Descripción del cambio/fallo: ").strip()
                categoria = input("Categoría (Correctivo / Adaptativo / Perfectivo / Preventivo): ").strip()
                prioridad = input("Prioridad (Alta / Media / Baja): ").strip()
                nuevo = gestor.crear_ticket(titulo, descripcion, categoria, prioridad)
                print(f"[OK] Ticket #{nuevo['id']} almacenado en SQLite.")
            except ValueError as e:
                print(f"[ERROR] {e}")

        elif opcion == "2":
            tickets = gestor.listar_tickets()
            if not tickets:
                print("No hay solicitudes registradas en la base de datos.")
            else:
                for t in tickets:
                    print(
                        f"#{t['id']} | [{t['categoria']}] {t['titulo']} "
                        f"| Prioridad: {t['prioridad']} | Estado: {t['estado']}"
                    )

        elif opcion == "3":
            cat = input("Ingrese categoría a filtrar: ").strip()
            filtrados = gestor.filtrar_por_categoria(cat)
            if not filtrados:
                print(f"No se encontraron tickets en la categoría '{cat}'.")
            else:
                for t in filtrados:
                    print(f"#{t['id']} | {t['titulo']} | Prioridad: {t['prioridad']} | Estado: {t['estado']}")

        elif opcion == "4":
            try:
                tid = int(input("ID del ticket a actualizar: ").strip())
                nuevo_est = input("Nuevo estado (Abierto / En Progreso / Cerrado): ").strip()
                actualizado = gestor.actualizar_estado(tid, nuevo_est)
                print(f"[OK] Ticket #{tid} actualizado a '{actualizado['estado']}' en SQLite.")
            except (ValueError, LookupError) as e:
                print(f"[ERROR] {e}")

        elif opcion == "5":
            metricas = gestor.generar_metricas()
            total = metricas["total"]
            print(f"\n--- MÉTRICAS DE MANTENIMIENTO SQLITE (Total: {total}) ---")
            for cat, cant in metricas["por_categoria"].items():
                pct = (cant / total * 100) if total > 0 else 0
                print(f"  * {cat}: {cant} ({pct:.1f}%)")
            print("Estados:", metricas["por_estado"])

        elif opcion == "0":
            print("Cerrando conexión SQLite y saliendo...")
            break
        else:
            print("Opción no válida.")


if __name__ == "__main__":
    main()