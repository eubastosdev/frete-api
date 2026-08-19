import json
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

from fastapi import HTTPException


CAMINHO_TABELA = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "tabela_frete.json"
)


def carregar_tabela_frete() -> dict:
    try:
        with CAMINHO_TABELA.open(
            mode="r",
            encoding="utf-8",
        ) as arquivo:
            return json.load(arquivo)

    except FileNotFoundError:
        raise HTTPException(
            status_code=500,
            detail="O arquivo da tabela de frete não foi encontrado.",
        )

    except json.JSONDecodeError:
        raise HTTPException(
            status_code=500,
            detail="O arquivo da tabela de frete contém JSON inválido.",
        )


def calcular_frete(
    quilometragem: float,
    numero_eixos: int,
) -> dict:
    tabela = carregar_tabela_frete()
    tarifas = tabela.get("tarifas", {})

    regra = tarifas.get(str(numero_eixos))

    if regra is None:
        raise HTTPException(
            status_code=422,
            detail=(
                f"Não existe tarifa cadastrada para "
                f"{numero_eixos} eixos."
            ),
        )

    km = Decimal(str(quilometragem))
    coeficiente = Decimal(regra["coeficiente_km"])
    carga_descarga = Decimal(regra["carga_descarga"])

    custo_deslocamento = km * coeficiente
    valor_total = custo_deslocamento + carga_descarga

    custo_deslocamento = custo_deslocamento.quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP,
    )

    valor_total = valor_total.quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP,
    )

    return {
        "tabela": {
            "versao": tabela.get("versao"),
            "fonte": tabela.get("fonte"),
            "vigencia_inicio": tabela.get("vigencia_inicio"),
        },
        "quilometragem": float(km),
        "numero_eixos": numero_eixos,
        "coeficiente_km": float(coeficiente),
        "custo_deslocamento": float(custo_deslocamento),
        "custo_carga_descarga": float(carga_descarga),
        "valor_total_frete": float(valor_total),
    }