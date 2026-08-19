from fastapi import APIRouter, Depends
from app.models.cotacao import CotacaoRequest
from app.models.cotacao_response import CotacaoResponse
from app.security import validar_api_key
from app.services.cotacao_service import calcular_cotacao


router = APIRouter()


@router.post(
    "/cotacao",
    response_model=CotacaoResponse,
    dependencies=[Depends(validar_api_key)],
    operation_id="calcularCotacaoFrete",
    summary="Calcular cotação de frete rodoviário",
    description=(
        "Calcula uma cotação de frete rodoviário a partir dos CEPs de origem "
        "e destino e dos dados da carga. A operação valida os endereços, "
        "calcula a rota, distância, duração, pedágios e aplica a tabela "
        "de referência de frete conforme o número de eixos."
    ),
)
async def cotacao(dados: CotacaoRequest):
    return await calcular_cotacao(dados)