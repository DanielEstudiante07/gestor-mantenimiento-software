"""
Sistema de Gestión de Solicitudes de Mantenimiento de Software (CLI)
Autor: Daniel Sandoval Cisneros
Curso: Mantenimiento de Software - Corporación Universitaria Iberoamericana
"""

import json
import os
from datetime import datetime

CATEGORIAS_VALIDAS = ("Correctivo", "Adaptativo", "Perfectivo", "Preventivo")
PRIORIDADES_VALIDAS = ("Alta", "Media", "Baja")
ESTADOS_VALIDOS = ("Abierto", "En Progreso", "Cerrado")

class GestorMantenimiento:
    def __init__(self, archivo_datos="tickets.json"):
        self.archivo_datos = archivo_datos
        self.tickets = self._cargar_datos()
        self.contador_id = max([t["id"] for t in self.tickets], default=0) + 1

    def _cargar_datos(self):
        if os.path.exists(self.archivo_datos):
            with open(self.archivo_datos, "r", encoding="utf-8") as f:
                return json.load(f)
        return []

    def _guardar_datos(self):
        with open(self.archivo_datos, "w", encoding="utf-8") as f:
            json.dump(self.tickets, f, indent=4, ensure_ascii=False)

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
        
        ticket = {
            "id": self.contador_id,
            "titulo": titulo.strip(),
            "descripcion": descripcion.strip(),
            "categoria": cat_norm,
            "prioridad": prio_norm,
            "estado": "Abierto",
            "fecha_creacion": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "fecha_actualizacion": None,
        }
        self.tickets.append(ticket)
        self.contador_id += 1
        self._guardar_datos()
        return ticket

    def listar_tickets(self):
        return self.tickets

    def filtrar_por_categoria(self, categoria):
        return [
            t for t in self.tickets if t["categoria"].lower() == categoria.strip().lower()
        ]

    def actualizar_estado(self, ticket_id, nuevo_estado):
        estado_norm = nuevo_estado.strip().title()
        if estado_norm not in ESTADOS_VALIDOS:
            raise ValueError(f"Estado inválido. Use: {', '.join(ESTADOS_VALIDOS)}")
        for t in self.tickets:
            if t["id"] == ticket_id:
                t["estado"] = estado_norm
                t["fecha_actualizacion"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                self._guardar_datos()
                return t
        raise LookupError(f"No existe un ticket con ID #{ticket_id}.")

    def generar_metricas(self):
        total = len(self.tickets)
        por_categoria = {cat: 0 for cat in CATEGORIAS_VALIDAS}
        por_estado = {est: 0 for est in ESTADOS_VALIDOS}
        for t in self.tickets:
            por_categoria[t["categoria"]] = por_categoria.get(t["categoria"], 0) + 1
            por_estado[t["estado"]] = por_estado.get(t["estado"], 0) + 1
        return {
            "total": total,
            "por_categoria": por_categoria,
            "por_estado": por_estado,
        }
        
def mostrar_menu():
    print("\n=== GESTOR DE MANTENIMIENTO DE SOFTWARE (v1.1.0) ===")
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
            titulo = input("Título del ticket: ").strip()
            descripcion = input("Descripción del cambio/fallo: ").strip()
            categoria = input(
                "Categoría (Correctivo / Adaptativo / Perfectivo / Preventivo): "
            ).strip()
            prioridad = input("Prioridad (Alta / Media / Baja): ").strip()
            nuevo = gestor.crear_ticket(titulo, descripcion, categoria, prioridad)
            print(f"[OK] Ticket #{nuevo['id']} registrado y guardado en JSON.")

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
                print(f"[OK] Ticket #{tid} actualizado a '{actualizado['estado']}'.")
            except (ValueError, LookupError) as e:
                print(f"[ERROR] {e}")

        elif opcion == "5":
            metricas = gestor.generar_metricas()
            total = metricas["total"]
            print(f"\n--- MÉTRICAS DE MANTENIMIENTO (Total: {total}) ---")
            for cat, cant in metricas["por_categoria"].items():
                pct = (cant / total * 100) if total > 0 else 0
                print(f"  * {cat}: {cant} ({pct:.1f}%)")
            print("Estados:", metricas["por_estado"])

        elif opcion == "0":
            print("Saliendo del sistema...")
            break
        else:
            print("Opción no válida.")


if __name__ == "__main__":
    main()