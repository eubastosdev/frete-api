from datetime import date
from pydantic import BaseModel


class EnderecoResponse(BaseModel):
    cep: str
    logradouro: str | None
    bairro: str | None
    cidade: str
    estado: str


class CargaResponse(BaseModel):
    peso_total_kg: float
    valor_declarado: float
    quantidade_volumes: int
    numero_eixos: int


class PedagioResponse(BaseModel):
    valor_estimado: float
    moeda: str | None
    fonte: str


class RotaResponse(BaseModel):
    distancia_km: float
    duracao_minutos: int
    pedagios: PedagioResponse


class TabelaFreteResponse(BaseModel):
    versao: str | None
    fonte: str | None
    vigencia_inicio: str | None


class CalculoFreteResponse(BaseModel):
    tabela: TabelaFreteResponse
    quilometragem: float
    numero_eixos: int
    coeficiente_km: float
    custo_deslocamento: float
    custo_carga_descarga: float
    valor_total_frete: float


class ResumoCotacaoResponse(BaseModel):
    frete_base: float
    pedagio_estimado: float
    valor_total_cotacao: float
    moeda: str


class PrazoResponse(BaseModel):
    urgencia: str
    data_limite: date | None


class CotacaoResponse(BaseModel):
    origem: EnderecoResponse
    destino: EnderecoResponse
    carga: CargaResponse
    rota: RotaResponse
    calculo_frete: CalculoFreteResponse
    resumo_cotacao: ResumoCotacaoResponse
    prazo: PrazoResponse
    status: str