from app.models.cotacao import CotacaoRequest
from app.services.calculo_frete_service import calcular_frete
from app.services.cep_service import consultar_cep
from app.services.rota_service import calcular_rota


def montar_endereco(endereco: dict) -> str:
    partes = [
        endereco.get("logradouro"),
        endereco.get("bairro"),
        endereco.get("cidade"),
        endereco.get("estado"),
        endereco.get("cep"),
        "Brasil",
    ]

    return ", ".join(
        str(parte)
        for parte in partes
        if parte
    )


async def calcular_cotacao(dados: CotacaoRequest):
    endereco_origem = await consultar_cep(dados.cep_origem)
    endereco_destino = await consultar_cep(dados.cep_destino)

    origem_google = montar_endereco(endereco_origem)
    destino_google = montar_endereco(endereco_destino)

    rota = await calcular_rota(
        origem=origem_google,
        destino=destino_google,
    )

    calculo = calcular_frete(
        quilometragem=rota["distancia_km"],
        numero_eixos=dados.numero_eixos,
    )

    valor_frete = calculo["valor_total_frete"]

    valor_pedagio = (
        rota
        .get("pedagios", {})
        .get("valor_estimado", 0)
    )

    valor_total_cotacao = round(
        valor_frete + valor_pedagio,
        2,
    )

    return {
        "origem": endereco_origem,
        "destino": endereco_destino,

        "carga": {
            "peso_total_kg": dados.peso_total_kg,
            "valor_declarado": dados.valor_declarado,
            "quantidade_volumes": dados.quantidade_volumes,
            "numero_eixos": dados.numero_eixos,
        },

        "rota": rota,

        "calculo_frete": calculo,

        "resumo_cotacao": {
            "frete_base": valor_frete,
            "pedagio_estimado": valor_pedagio,
            "valor_total_cotacao": valor_total_cotacao,
            "moeda": "BRL",
        },

        "prazo": {
            "urgencia": dados.urgencia,
            "data_limite": dados.data_limite,
        },

        "status": "Cotação calculada com sucesso",
    }