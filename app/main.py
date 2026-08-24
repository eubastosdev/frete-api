import contextlib
from fastapi import FastAPI
from starlette.routing import Mount
from app.mcp_server import mcp
from app.routes.cotacao import router as cotacao_router


mcp_app = mcp.streamable_http_app(
    json_response=True,
    streamable_http_path="/",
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
        app=mcp_app,
    )
)