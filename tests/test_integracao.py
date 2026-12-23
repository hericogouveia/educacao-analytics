import unittest

from fastapi.testclient import TestClient
from api.main import app


class TestIntegracaoAPI(unittest.TestCase):

    def setUp(self):
        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    def consultar(self, endpoint):
        response = self.client.get(endpoint)
        self.assertEqual(response.status_code, 200)
        return response.json()

    def validar_totais(self, dados):
        self.assertEqual(
            sum(d["respostas_validas"] for d in dados),
            545
        )
        self.assertEqual(
            sum(d["respostas_positivas"] for d in dados),
            448
        )

    def test_health(self):
        dados = self.consultar("/health")
        self.assertEqual(dados["status"], "ok")

    def test_indicadores(self):
        dados = self.consultar("/api/indicadores")

        self.assertEqual(dados["total_avaliacoes"], 600)
        self.assertEqual(dados["respostas_validas"], 545)
        self.assertEqual(dados["respostas_positivas"], 448)
        self.assertAlmostEqual(dados["csat"], 82.20, places=2)

    def test_professores(self):
        dados = self.consultar("/api/professores")
        self.assertEqual(len(dados), 6)
        self.validar_totais(dados)

    def test_turmas(self):
        dados = self.consultar("/api/turmas")
        self.assertEqual(len(dados), 4)
        self.validar_totais(dados)

    def test_evolucao(self):
        dados = self.consultar("/api/evolucao")
        self.assertEqual(len(dados), 2)
        self.validar_totais(dados)

    def test_distribuicao(self):
        dados = self.consultar("/api/distribuicao")

        self.assertEqual(len(dados), 5)

        total = sum(d["quantidade"] for d in dados)

        positivas = sum(
            d["quantidade"]
            for d in dados
            if d["nota"] >= 4
        )

        self.assertEqual(total, 545)
        self.assertEqual(positivas, 448)

    def test_frontend(self):
        for recurso in [
            "/dashboard/",
            "/dashboard/app.js",
            "/dashboard/styles.css"
        ]:
            with self.subTest(recurso=recurso):
                response = self.client.get(recurso)
                self.assertEqual(response.status_code, 200)


if __name__ == "__main__":
    unittest.main()