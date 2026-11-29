import os
import unittest
from gestor_mantenimiento import GestorMantenimiento


class TestGestorMantenimiento(unittest.TestCase):
    def setUp(self):
        self.archivo_test = "test_tickets_temp.json"
        if os.path.exists(self.archivo_test):
            os.remove(self.archivo_test)
        self.gestor = GestorMantenimiento(archivo_datos=self.archivo_test)

    def tearDown(self):
        if os.path.exists(self.archivo_test):
            os.remove(self.archivo_test)

    def test_crear_y_persistir_ticket(self):
        ticket = self.gestor.crear_ticket(
            "Error en login",
            "Fallo de timeout al autenticar",
            "Correctivo",
            "Alta",
        )
        self.assertEqual(ticket["id"], 1)
        # Verificar recarga desde archivo JSON
        nuevo_gestor = GestorMantenimiento(archivo_datos=self.archivo_test)
        self.assertEqual(len(nuevo_gestor.listar_tickets()), 1)

    def test_filtrar_por_categoria(self):
        self.gestor.crear_ticket("Bug API", "Error 500", "Correctivo", "Alta")
        self.gestor.crear_ticket("Nuevo reporte", "Exportar CSV", "Perfectivo", "Media")
        correctivos = self.gestor.filtrar_por_categoria("correctivo")
        self.assertEqual(len(correctivos), 1)
        self.assertEqual(correctivos[0]["titulo"], "Bug API")

    def test_validacion_entradas_invalidas(self):
        with self.assertRaises(ValueError):
            self.gestor.crear_ticket("", "Sin titulo", "Correctivo", "Alta")
        with self.assertRaises(ValueError):
            self.gestor.crear_ticket("Titulo", "Desc", "Inventada", "Alta")

    def test_actualizar_estado_ticket(self):
        t = self.gestor.crear_ticket("Migrar BD", "PostgreSQL 16", "Adaptativo", "Alta")
        actualizado = self.gestor.actualizar_estado(t["id"], "Cerrado")
        self.assertEqual(actualizado["estado"], "Cerrado")
        self.assertIsNotNone(actualizado["fecha_actualizacion"])

    def test_generar_metricas(self):
        self.gestor.crear_ticket("Fix 1", "Desc", "Correctivo", "Alta")
        self.gestor.crear_ticket("Mejora 1", "Desc", "Perfectivo", "Baja")
        metricas = self.gestor.generar_metricas()
        self.assertEqual(metricas["total"], 2)
        self.assertEqual(metricas["por_categoria"]["Correctivo"], 1)
        self.assertEqual(metricas["por_categoria"]["Perfectivo"], 1)
            
if __name__ == "__main__":
    unittest.main()