import json
import os
import unittest
from gestor_mantenimiento import GestorMantenimiento
from migrar_json_a_sqlite import migrar_datos


class TestMigracionYSQlite(unittest.TestCase):
    def setUp(self):
        self.db_test = "test_mantenimiento.db"
        self.json_test = "test_legado.json"
        for f in (self.db_test, self.json_test):
            if os.path.exists(f):
                os.remove(f)
        self.gestor = GestorMantenimiento(db_path=self.db_test)

    def tearDown(self):
        for f in (self.db_test, self.json_test):
            if os.path.exists(f):
                os.remove(f)

    def test_01_migracion_etl_json_a_sqlite(self):
        datos_legados = [
            {
                "id": 10,
                "titulo": "Ticket historico",
                "descripcion": "Registro proveniente de JSON v2.0.0",
                "categoria": "Correctivo",
                "prioridad": "Alta",
                "estado": "Cerrado",
                "fecha_creacion": "2026-11-28 10:00:00",
                "fecha_actualizacion": "2026-11-28 12:00:00",
            }
        ]
        with open(self.json_test, "w", encoding="utf-8") as f:
            json.dump(datos_legados, f)

        reporte = migrar_datos(archivo_json=self.json_test, archivo_db=self.db_test, archivar=False)
        self.assertEqual(reporte["origen"], 1)
        self.assertEqual(reporte["total_db"], 1)

        tickets = self.gestor.listar_tickets()
        self.assertEqual(tickets[0]["id"], 10)
        self.assertEqual(tickets[0]["titulo"], "Ticket historico")

    def test_02_crear_y_persistir_en_sqlite(self):
        t = self.gestor.crear_ticket("Error API", "Timeout en consulta", "Correctivo", "Alta")
        self.assertEqual(t["id"], 1)
        nuevo_gestor = GestorMantenimiento(db_path=self.db_test)
        self.assertEqual(len(nuevo_gestor.listar_tickets()), 1)

    def test_03_filtrar_por_categoria(self):
        self.gestor.crear_ticket("Bug 1", "Desc", "Correctivo", "Alta")
        self.gestor.crear_ticket("Mejora 1", "Desc", "Perfectivo", "Media")
        self.assertEqual(len(self.gestor.filtrar_por_categoria("correctivo")), 1)

    def test_04_validacion_integridad_entradas(self):
        with self.assertRaises(ValueError):
            self.gestor.crear_ticket("", "Sin titulo", "Correctivo", "Alta")
        with self.assertRaises(ValueError):
            self.gestor.crear_ticket("Titulo", "Desc", "Invalida", "Alta")

    def test_05_actualizar_estado_y_metricas(self):
        t = self.gestor.crear_ticket("Adaptacion BD", "SQLite 3", "Adaptativo", "Alta")
        act = self.gestor.actualizar_estado(t["id"], "Cerrado")
        self.assertEqual(act["estado"], "Cerrado")
        metricas = self.gestor.generar_metricas()
        self.assertEqual(metricas["total"], 1)
        self.assertEqual(metricas["por_estado"]["Cerrado"], 1)


if __name__ == "__main__":
    unittest.main()