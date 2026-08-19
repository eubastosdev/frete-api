from datetime import date
import pytest
from pydantic import ValidationError
from app.models.cotacao import CotacaoRequest


def test_cotacao_normal_sem_data():
    cotacao = CotacaoRequest(
        cep_origem="30130-010",
        cep_destino="01001-000",
        peso_total_kg=15000,
        valor_declarado=45000,
        quantidade_volumes=500,
        numero_eixos=3,
        urgencia="normal",
        data_limite=None,
    )

    assert cotacao.urgencia == "normal"
    assert cotacao.data_limite is None


def test_cotacao_urgente_com_data():
    cotacao = CotacaoRequest(
        cep_origem="30130-010",
        cep_destino="01001-000",
        peso_total_kg=15000,
        valor_declarado=45000,
        quantidade_volumes=500,
        numero_eixos=3,
        urgencia="urgente",
        data_limite=date(2026, 8, 25),
    )

    assert cotacao.urgencia == "urgente"
    assert cotacao.data_limite == date(2026, 8, 25)


def test_cotacao_urgente_sem_data_deve_falhar():
    with pytest.raises(
        ValidationError,
        match="data_limite é obrigatória",
    ):
        CotacaoRequest(
            cep_origem="30130-010",
            cep_destino="01001-000",
            peso_total_kg=15000,
            valor_declarado=45000,
            quantidade_volumes=500,
            numero_eixos=3,
            urgencia="urgente",
            data_limite=None,
        )


def test_peso_negativo_deve_falhar():
    with pytest.raises(ValidationError):
        CotacaoRequest(
            cep_origem="30130-010",
            cep_destino="01001-000",
            peso_total_kg=-100,
            valor_declarado=45000,
            quantidade_volumes=500,
            numero_eixos=3,
            urgencia="normal",
            data_limite=None,
        )


def test_eixo_nao_cadastrado_deve_falhar():
    with pytest.raises(ValidationError):
        CotacaoRequest(
            cep_origem="30130-010",
            cep_destino="01001-000",
            peso_total_kg=15000,
            valor_declarado=45000,
            quantidade_volumes=500,
            numero_eixos=8,
            urgencia="normal",
            data_limite=None,
        )