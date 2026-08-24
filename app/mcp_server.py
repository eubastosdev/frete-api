from mcp.server.mcpserver import MCPServer
from app.models.cotacao import CotacaoRequest
from app.services.cotacao_service import calcular_cotacao


mcp = MCPServer(
    "Frete API MCP",
    description=(
        "Servidor MCP para cálculo de cotações de frete rodoviário."
    ),
)


@mcp.tool()
async def calcular_cotacao_frete(
    cep_origem: str,
    cep_destino: str,
    peso_total_kg: float,
    valor_declarado: float,
    quantidade_volumes: int,
    numero_eixos: int,
    urgencia: str = "normal",
    data_limite: str | None = None,
) -> dict:
    """
    Calcula uma cotação de frete rodoviário.

    Valida CEPs, calcula rota, distância, duração,
    pedágios estimados e aplica a tabela de frete.
    """

    dados = CotacaoRequest(
        cep_origem=cep_origem,
        cep_destino=cep_destino,
        peso_total_kg=peso_total_kg,
        valor_declarado=valor_declarado,
        quantidade_volumes=quantidade_volumes,
        numero_eixos=numero_eixos,
        urgencia=urgencia,
        data_limite=data_limite,
    )

    return await calcular_cotacao(dados)