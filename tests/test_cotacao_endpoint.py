from fastapi.testclient import TestClient
from app.config import FRETE_API_KEY
from app.main import app


client = TestClient(app)


PAYLOAD_VALIDO = {
    "cep_origem": "30130-010",
    "cep_destino": "01001-000",
    "peso_total_kg": 15000,
    "valor_declarado": 45000,
    "quantidade_volumes": 500,
    "numero_eixos": 3,
    "urgencia": "normal",
    "data_limite": None,
}


def test_cotacao_sem_api_key():
    resposta = client.post(
        "/cotacao",
        json=PAYLOAD_VALIDO,
    )

    assert resposta.status_code == 401
    assert resposta.json()["detail"] == "API Key não informada."


def test_cotacao_com_api_key_invalida():
    resposta = client.post(
        "/cotacao",
        json=PAYLOAD_VALIDO,
        headers={
            "X-API-Key": "chave-incorreta",
        },
    )

    assert resposta.status_code == 403
    assert resposta.json()["detail"] == "API Key inválida."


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

    resposta = client.post(
        "/cotacao",
        json=PAYLOAD_VALIDO,
        headers={
            "X-API-Key": FRETE_API_KEY,
        },
    )

    assert resposta.status_code == 200

    dados = resposta.json()

    assert dados["rota"]["distancia_km"] == 583.22
    assert dados["rota"]["pedagios"]["valor_estimado"] == 25.60
    assert dados["calculo_frete"]["valor_total_frete"] == 3514.94
    assert dados["resumo_cotacao"]["valor_total_cotacao"] == 3540.54