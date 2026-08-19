from fastapi import Header, HTTPException, status
from app.config import FRETE_API_KEY


def validar_api_key(
    x_api_key: str | None = Header(default=None),
):
    if x_api_key is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API Key não informada.",
        )

    if x_api_key != FRETE_API_KEY:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="API Key inválida.",
        )