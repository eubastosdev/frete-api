from fastapi import FastAPI
from app.routes.cotacao import router as cotacao_router


app = FastAPI(
    title="Frete API",
    version="1.0.0",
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