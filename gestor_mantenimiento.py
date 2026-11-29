"""
Sistema de Gestión de Solicitudes de Mantenimiento de Software (CLI)
Autor: Daniel Sandoval Cisneros
Curso: Mantenimiento de Software - Corporación Universitaria Iberoamericana
"""

from datetime import datetime


class GestorMantenimiento:
    def __init__(self):
        self.tickets = []
        self.contador_id = 1

    def crear_ticket(self, titulo, descripcion, categoria, prioridad):
        ticket = {
            "id": self.contador_id,
            "titulo": titulo,
            "descripcion": descripcion,
            "categoria": categoria,
            "prioridad": prioridad,
            "estado": "Abierto",
            "fecha_creacion": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "fecha_actualizacion": None,
        }
        self.tickets.append(ticket)
        self.contador_id += 1
        return ticket

    def listar_tickets(self):
        return self.tickets


def mostrar_menu():
    print("\n=== GESTOR DE MANTENIMIENTO DE SOFTWARE (v1.0.0) ===")
    print("1. Registrar nueva solicitud de mantenimiento")
    print("2. Listar todas las solicitudes")
    print("0. Salir")


def main():
    gestor = GestorMantenimiento()
    while True:
        mostrar_menu()
        opcion = input("Seleccione una opción: ").strip()

        if opcion == "1":
            titulo = input("Título del ticket: ").strip()
            descripcion = input("Descripción del cambio/fallo: ").strip()
            categoria = input(
                "Categoría (Correctivo / Adaptativo / Perfectivo / Preventivo): "
            ).strip()
            prioridad = input("Prioridad (Alta / Media / Baja): ").strip()
            nuevo = gestor.crear_ticket(titulo, descripcion, categoria, prioridad)
            print(f"[OK] Ticket #{nuevo['id']} registrado correctamente.")

        elif opcion == "2":
            tickets = gestor.listar_tickets()
            if not tickets:
                print("No hay solicitudes registradas.")
            else:
                for t in tickets:
                    print(
                        f"#{t['id']} | [{t['categoria']}] {t['titulo']} "
                        f"| Prioridad: {t['prioridad']} | Estado: {t['estado']}"
                    )

        elif opcion == "0":
            print("Saliendo del sistema...")
            break
        else:
            print("Opción no válida.")


if __name__ == "__main__":
    main()