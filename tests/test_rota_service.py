import asyncio

import httpx
import pytest
from fastapi import HTTPException

from app.services import rota_service


def test_erro_do_google_nao_vaza_detalhes(monkeypatch):
    async def mock_post(self, url, **kwargs):
        return httpx.Response(
            403,
            text="PERMISSION_DENIED project 123456",
            request=httpx.Request("POST", url),
        )

    monkeypatch.setattr(httpx.AsyncClient, "post", mock_post)

    with pytest.raises(HTTPException) as erro:
        asyncio.run(rota_service.calcular_rota("A", "B"))

    assert erro.value.status_code == 502
    assert "123456" not in erro.value.detail
