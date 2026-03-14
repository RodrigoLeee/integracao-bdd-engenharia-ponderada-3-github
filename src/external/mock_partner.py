import time
from typing import Dict

from src.utils.http_client import HttpResponse


class InfoSimplesMockService:
    """Mock de parceiro externo para consulta fiscal simplificada."""

    def __init__(self):
        self.mode = "success"
        self.delay_ms = 120

    def set_mode(self, mode: str, delay_ms: int = 120) -> None:
        self.mode = mode
        self.delay_ms = delay_ms

    def handle(self, method: str, path: str, payload: Dict, headers: Dict, timeout: int) -> HttpResponse:
        start = time.time()

        if method != "POST":
            return HttpResponse(status_code=405, json_data={"error": "method_not_allowed"}, elapsed_ms=0)

        if path != "/certidoes/consulta":
            return HttpResponse(status_code=404, json_data={"error": "not_found"}, elapsed_ms=0)

        account_key = headers.get("account-key")
        app_key = headers.get("app-key")
        if not account_key or not app_key:
            return HttpResponse(status_code=401, json_data={"error": "unauthorized"}, elapsed_ms=0)

        if self.mode == "timeout":
            if self.delay_ms > timeout * 1000:
                raise TimeoutError("external timeout")

        if self.delay_ms:
            time.sleep(self.delay_ms / 1000.0)

        if self.mode == "error":
            elapsed = (time.time() - start) * 1000
            return HttpResponse(status_code=502, json_data={"error": "bad_gateway"}, elapsed_ms=elapsed)

        if self.mode == "wrong_version":
            elapsed = (time.time() - start) * 1000
            return HttpResponse(
                status_code=200,
                json_data={
                    "protocolVersion": "v2",
                    "contractVersion": "1.0.0",
                    "serviceVersion": "0.1.0",
                    "resultado": "ok",
                    "documento": payload.get("documento"),
                    "orgao": payload.get("orgao"),
                    "uf": payload.get("uf"),
                },
                elapsed_ms=elapsed,
            )

        elapsed = (time.time() - start) * 1000
        return HttpResponse(
            status_code=200,
            json_data={
                "protocolVersion": "v1",
                "contractVersion": "1.0.0",
                "serviceVersion": "0.1.0",
                "resultado": "ok",
                "documento": payload.get("documento"),
                "orgao": payload.get("orgao"),
                "uf": payload.get("uf"),
            },
            elapsed_ms=elapsed,
        )
