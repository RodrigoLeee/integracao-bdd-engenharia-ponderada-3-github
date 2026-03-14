from typing import Dict, Optional

from src.integration.exceptions import (
    AuthenticationError,
    ExternalServiceError,
    ExternalTimeoutError,
    InvalidPayloadError,
)
from src.utils.http_client import HttpResponse


class InfoSimplesAdapter:
    """Encapsula a comunicação da Core API com o parceiro externo."""

    def __init__(self, client, timeout_seconds: int = 10):
        self._client = client
        self.timeout_seconds = timeout_seconds

    def consultar_certidao(self, payload: Dict, headers: Optional[Dict[str, str]] = None) -> HttpResponse:
        try:
            response = self._client.post(
                "/certidoes/consulta",
                json=payload,
                headers=headers or {},
                timeout=self.timeout_seconds,
            )
        except TimeoutError as exc:
            raise ExternalTimeoutError("Tempo limite excedido na dependência externa.") from exc

        if response.status_code == 401:
            raise AuthenticationError("Credenciais ausentes ou inválidas na integração externa.")

        if response.status_code != 200:
            raise ExternalServiceError(f"Serviço externo respondeu com status {response.status_code}.")

        data = response.json()
        required = {"protocolVersion", "contractVersion", "serviceVersion", "resultado"}
        if not required.issubset(set(data.keys())):
            raise InvalidPayloadError("Resposta externa não contém o contrato mínimo esperado.")

        return response
