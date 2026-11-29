import unittest
from gestor_mantenimiento import GestorMantenimiento


class TestGestorMantenimiento(unittest.TestCase):
    def setUp(self):
        self.gestor = GestorMantenimiento()

    def test_crear_ticket_base(self):
        ticket = self.gestor.crear_ticket(
            "Error en login",
            "Fallo de timeout al autenticar",
            "Correctivo",
            "Alta",
        )
        self.assertEqual(ticket["id"], 1)
        self.assertEqual(ticket["estado"], "Abierto")
        self.assertEqual(len(self.gestor.listar_tickets()), 1)


if __name__ == "__main__":
    unittest.main()