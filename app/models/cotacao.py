from datetime import date
from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field, model_validator


class UrgenciaEnvio(str, Enum):
    normal = "normal"
    urgente = "urgente"


class CotacaoRequest(BaseModel):
    cep_origem: str = Field(min_length=8, max_length=9)
    cep_destino: str = Field(min_length=8, max_length=9)

    peso_total_kg: float = Field(gt=0)
    valor_declarado: float = Field(ge=0)
    quantidade_volumes: int = Field(gt=0)

    numero_eixos: Literal[2, 3, 4, 5, 6, 7, 9]
    
    urgencia: UrgenciaEnvio = UrgenciaEnvio.normal
    data_limite: date | None = None

    @model_validator(mode="after")
    def validar_data_limite(self):
        if (
            self.urgencia == UrgenciaEnvio.urgente
            and self.data_limite is None
        ):
            raise ValueError(
                "A data_limite é obrigatória para envios urgentes."
            )

        return self