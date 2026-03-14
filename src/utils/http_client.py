from dataclasses import dataclass
from typing import Any, Dict, Optional


@dataclass
class HttpResponse:
    status_code: int
    json_data: Dict[str, Any]
    elapsed_ms: float = 0.0

    def json(self) -> Dict[str, Any]:
        return self.json_data


class FakeHttpClient:
    """Cliente HTTP em memória para testes e execução local do exercício."""

    def __init__(self, handler):
        self.handler = handler
        self.last_request: Optional[Dict[str, Any]] = None

    def post(self, path: str, json: Dict[str, Any], headers: Optional[Dict[str, str]] = None, timeout: int = 10):
        self.last_request = {
            "method": "POST",
            "path": path,
            "json": json,
            "headers": headers or {},
            "timeout": timeout,
        }
        return self.handler("POST", path, json, headers or {}, timeout)
