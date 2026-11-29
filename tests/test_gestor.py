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


if __name__ == "__main__":
    unittest.main()