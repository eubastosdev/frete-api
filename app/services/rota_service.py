import logging

import httpx
from fastapi import HTTPException

from app.config import GOOGLE_MAPS_API_KEY


logger = logging.getLogger(__name__)


GOOGLE_ROUTES_URL = (
    "https://routes.googleapis.com/directions/v2:computeRoutes"
)


def converter_money_para_float(valor: dict) -> float:
    units = int(valor.get("units", 0))
    nanos = int(valor.get("nanos", 0))

    return round(
        units + (nanos / 1_000_000_000),
        2,
    )


async def calcular_rota(
    origem: str,
    destino: str,
) -> dict:

    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": GOOGLE_MAPS_API_KEY,
        "X-Goog-FieldMask": (
            "routes.distanceMeters,"
            "routes.duration,"
            "routes.travelAdvisory.tollInfo"
        ),
    }

    payload = {
        "origin": {
            "address": origem
        },
        "destination": {
            "address": destino
        },
        "travelMode": "DRIVE",
        "routingPreference": "TRAFFIC_UNAWARE",
        "languageCode": "pt-BR",
        "units": "METRIC",

        "extraComputations": [
            "TOLLS"
        ],

        "routeModifiers": {
            "vehicleInfo": {
                "emissionType": "DIESEL"
            }
        },
    }

    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resposta = await client.post(
                GOOGLE_ROUTES_URL,
                headers=headers,
                json=payload,
            )

            resposta.raise_for_status()

    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="O serviço de rotas demorou para responder.",
        )

    except httpx.HTTPStatusError as erro:
        # O corpo do erro pode trazer dados do projeto no Google Cloud:
        # fica no log do servidor e não vai para quem chamou a API.
        logger.error(
            "Google Routes respondeu %s: %s",
            erro.response.status_code,
            erro.response.text,
        )
        raise HTTPException(
            status_code=502,
            detail="O serviço de rotas recusou a consulta.",
        )

    except httpx.HTTPError:
        raise HTTPException(
            status_code=502,
            detail="Não foi possível consultar o serviço de rotas.",
        )

    dados = resposta.json()

    rotas = dados.get("routes", [])

    if not rotas:
        raise HTTPException(
            status_code=422,
            detail="Não foi possível encontrar uma rota.",
        )

    rota = rotas[0]

    distancia_metros = rota["distanceMeters"]

    duracao_segundos = int(
        rota["duration"].replace("s", "")
    )

    toll_info = (
        rota
        .get("travelAdvisory", {})
        .get("tollInfo", {})
    )

    precos_pedagio = toll_info.get(
        "estimatedPrice",
        []
    )

    valor_pedagio = 0.0
    moeda_pedagio = None

    if precos_pedagio:
        preco = precos_pedagio[0]

        valor_pedagio = converter_money_para_float(
            preco
        )

        moeda_pedagio = preco.get(
            "currencyCode"
        )

    return {
        "distancia_km": round(
            distancia_metros / 1000,
            2,
        ),

        "duracao_minutos": round(
            duracao_segundos / 60
        ),

        "pedagios": {
            "valor_estimado": valor_pedagio,
            "moeda": moeda_pedagio,
            "fonte": "Google Routes",
        },
    }
