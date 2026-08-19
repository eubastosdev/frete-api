import re

import httpx
from fastapi import HTTPException


def limpar_cep(cep: str) -> str:
    return re.sub(r"\D", "", cep)


def validar_formato_cep(cep: str) -> str:
    cep_limpo = limpar_cep(cep)

    if len(cep_limpo) != 8:
        raise HTTPException(
            status_code=422,
            detail=f"O CEP {cep} deve possuir 8 números."
        )

    return cep_limpo


async def consultar_cep(cep: str) -> dict:
    cep_limpo = validar_formato_cep(cep)

    url = f"https://viacep.com.br/ws/{cep_limpo}/json/"

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resposta = await client.get(url)
            resposta.raise_for_status()

    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="O serviço de consulta de CEP demorou para responder."
        )

    except httpx.HTTPError:
        raise HTTPException(
            status_code=502,
            detail="Não foi possível consultar o serviço de CEP."
        )

    dados = resposta.json()

    if dados.get("erro"):
        raise HTTPException(
            status_code=422,
            detail=f"O CEP {cep} não foi encontrado."
        )

    return {
        "cep": dados.get("cep"),
        "logradouro": dados.get("logradouro"),
        "bairro": dados.get("bairro"),
        "cidade": dados.get("localidade"),
        "estado": dados.get("uf")
    }