import contextlib
from fastapi import FastAPI
from starlette.routing import Mount
from mcp.server.transport_security import TransportSecuritySettings
from app.mcp_server import mcp
from app.routes.cotacao import router as cotacao_router
from app.security import ExigirApiKey


transport_security = TransportSecuritySettings(
    allowed_hosts=[
        "frete-api-five.vercel.app",
        "frete-api-five.vercel.app:*",
        "127.0.0.1:*",
        "localhost:*",
    ],
    allowed_origins=[
        "https://chatgpt.com",
        "http://127.0.0.1:*",
        "http://localhost:*",
    ],
)


mcp_app = mcp.streamable_http_app(
    json_response=True,
    streamable_http_path="/",
    stateless_http=True,
    transport_security=transport_security,
)


@contextlib.asynccontextmanager
async def lifespan(app: FastAPI):
    async with mcp.session_manager.run():
        yield


app = FastAPI(
    title="Frete API",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/")
def home():
    return {
        "mensagem": "Frete API funcionando!"
    }


@app.get("/health")
def health():
    return {
        "status": "ok"
    }


app.include_router(cotacao_router)


app.router.routes.append(
    Mount(
        "/mcp",
        app=ExigirApiKey(mcp_app),
    )
)
