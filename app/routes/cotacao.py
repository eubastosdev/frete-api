from fastapi import APIRouter

from app.models.cotacao import CotacaoRequest
from app.models.cotacao_response import CotacaoResponse
from app.services.cotacao_service import calcular_cotacao


router = APIRouter()


@router.post(
    "/cotacao",
    response_model=CotacaoResponse,
)
async def cotacao(dados: CotacaoRequest):
    return await calcular_cotacao(dados)