import secrets

from fastapi import Header, HTTPException, status
from starlette.datastructures import Headers
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Receive, Scope, Send

from app.config import FRETE_API_KEY


def verificar_chave(chave: str | None) -> None:
    if not chave:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API Key não informada.",
        )

    # compare_digest leva o mesmo tempo para qualquer chave, o que impede
    # descobrir a chave correta medindo o tempo de resposta.
    if not secrets.compare_digest(
        chave.encode("utf-8"),
        FRETE_API_KEY.encode("utf-8"),
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="API Key inválida.",
        )


def validar_api_key(
    x_api_key: str | None = Header(default=None),
):
    verificar_chave(x_api_key)


def extrair_chave(headers: Headers) -> str | None:
    chave = headers.get("x-api-key")

    if chave:
        return chave

    esquema, _, token = headers.get("authorization", "").partition(" ")

    if esquema.lower() == "bearer":
        return token.strip() or None

    return None


class ExigirApiKey:
    """Middleware ASGI que protege um app montado, como o do MCP.

    Depends() só vale para as rotas do FastAPI. Um app montado com Mount
    recebe a requisição direto, então a chave é verificada aqui.
    """

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(
        self,
        scope: Scope,
        receive: Receive,
        send: Send,
    ) -> None:
        if scope["type"] == "http":
            try:
                verificar_chave(extrair_chave(Headers(scope=scope)))
            except HTTPException as erro:
                resposta = JSONResponse(
                    {"detail": erro.detail},
                    status_code=erro.status_code,
                )
                await resposta(scope, receive, send)
                return

        await self.app(scope, receive, send)
