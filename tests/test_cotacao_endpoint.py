from fastapi.testclient import TestClient
from app.main import app


client = TestClient(app)


def test_cotacao_completa(monkeypatch):
    async def mock_consultar_cep(cep: str):
        if cep == "30130-010":
            return {
                "cep": "30130-010",
                "logradouro": "Praça Sete de Setembro",
                "bairro": "Centro",
                "cidade": "Belo Horizonte",
                "estado": "MG",
            }

        return {
            "cep": "01001-000",
            "logradouro": "Praça da Sé",
            "bairro": "Sé",
            "cidade": "São Paulo",
            "estado": "SP",
        }

    async def mock_calcular_rota(origem: str, destino: str):
        return {
            "distancia_km": 583.22,
            "duracao_minutos": 461,
            "pedagios": {
                "valor_estimado": 25.60,
                "moeda": "BRL",
                "fonte": "Google Routes",
            },
        }

    monkeypatch.setattr(
        "app.services.cotacao_service.consultar_cep",
        mock_consultar_cep,
    )

    monkeypatch.setattr(
        "app.services.cotacao_service.calcular_rota",
        mock_calcular_rota,
    )

    payload = {
        "cep_origem": "30130-010",
        "cep_destino": "01001-000",
        "peso_total_kg": 15000,
        "valor_declarado": 45000,
        "quantidade_volumes": 500,
        "numero_eixos": 3,
        "urgencia": "normal",
        "data_limite": None,
    }

    resposta = client.post(
        "/cotacao",
        json=payload,
    )

    assert resposta.status_code == 200

    dados = resposta.json()

    assert dados["rota"]["distancia_km"] == 583.22
    assert dados["rota"]["pedagios"]["valor_estimado"] == 25.60

    assert (
        dados["calculo_frete"]["valor_total_frete"]
        == 3514.94
    )

    assert (
        dados["resumo_cotacao"]["valor_total_cotacao"]
        == 3540.54
    )