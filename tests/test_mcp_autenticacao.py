import pytest
from fastapi.testclient import TestClient

from app.config import FRETE_API_KEY
from app.main import app


LISTAR_FERRAMENTAS = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/list",
    "params": {},
}


# O gerenciador de sessões do MCP só pode ser iniciado uma vez por processo.
@pytest.fixture(scope="module")
def client():
    with TestClient(app, base_url="http://localhost:8000") as cliente:
        yield cliente


def listar_ferramentas(client, headers=None):
    return client.post(
        "/mcp/",
        json=LISTAR_FERRAMENTAS,
        headers={
            "Accept": "application/json, text/event-stream",
            **(headers or {}),
        },
    )


@pytest.mark.parametrize(
    "headers",
    [
        {},
        {"X-API-Key": ""},
        {"Authorization": "Bearer "},
        {"Authorization": f"Basic {FRETE_API_KEY}"},
    ],
)
def test_mcp_sem_chave(client, headers):
    resposta = listar_ferramentas(client, headers)

    assert resposta.status_code == 401
    assert resposta.json()["detail"] == "API Key não informada."


@pytest.mark.parametrize(
    "headers",
    [
        {"X-API-Key": "chave-incorreta"},
        {"Authorization": "Bearer chave-incorreta"},
    ],
)
def test_mcp_com_chave_invalida(client, headers):
    resposta = listar_ferramentas(client, headers)

    assert resposta.status_code == 403
    assert resposta.json()["detail"] == "API Key inválida."


@pytest.mark.parametrize(
    "headers",
    [
        {"X-API-Key": FRETE_API_KEY},
        {"Authorization": f"Bearer {FRETE_API_KEY}"},
    ],
)
def test_mcp_com_chave_valida(client, headers):
    resposta = listar_ferramentas(client, headers)

    assert resposta.status_code == 200

    ferramentas = resposta.json()["result"]["tools"]
    assert [f["name"] for f in ferramentas] == ["calcular_cotacao_frete"]
