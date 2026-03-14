import time
import uuid
from typing import Dict, Optional

from src.integration.adapter import InfoSimplesAdapter
from src.integration.exceptions import (
    AuthenticationError,
    ExternalServiceError,
    ExternalTimeoutError,
    InvalidPayloadError,
    VersionMismatchError,
)
from src.integration.logging_utils import log_event
from src.integration.version_policy import validate_versions


class IntegrationService:
    """Orquestra a integração entre a Core API ASIS e o parceiro externo mockado."""

    def __init__(self, client, timeout_seconds: int = 10):
        self.adapter = InfoSimplesAdapter(client=client, timeout_seconds=timeout_seconds)

    def executar_fluxo(self, payload: Dict, headers: Optional[Dict[str, str]] = None) -> Dict:
        correlation_id = str(uuid.uuid4())
        started = time.time()
        request_headers = dict(headers or {})
        request_headers["X-Correlation-ID"] = correlation_id

        log_event(
            "integration_started",
            correlation_id=correlation_id,
            endpoint="/certidoes/consulta",
            protocol="HTTP/JSON",
        )

        try:
            response = self.adapter.consultar_certidao(payload=payload, headers=request_headers)
            data = response.json()
            try:
                validate_versions(data)
            except ValueError as exc:
                raise VersionMismatchError(str(exc)) from exc

            duration_ms = round((time.time() - started) * 1000, 2)
            result = {
                "success": True,
                "http_status": 200,
                "correlation_id": correlation_id,
                "duration_ms": duration_ms,
                "protocol": "HTTP/JSON",
                "data": data,
            }
            log_event(
                "integration_finished",
                correlation_id=correlation_id,
                status="success",
                duration_ms=duration_ms,
                protocol_version=data["protocolVersion"],
                contract_version=data["contractVersion"],
                service_version=data["serviceVersion"],
            )
            return result
        except (AuthenticationError, ExternalServiceError, ExternalTimeoutError, InvalidPayloadError, VersionMismatchError) as exc:
            duration_ms = round((time.time() - started) * 1000, 2)
            status_code = 502
            error_type = exc.__class__.__name__
            if isinstance(exc, AuthenticationError):
                status_code = 401
            elif isinstance(exc, ExternalTimeoutError):
                status_code = 504
            elif isinstance(exc, InvalidPayloadError):
                status_code = 502
            elif isinstance(exc, VersionMismatchError):
                status_code = 502
            elif isinstance(exc, ExternalServiceError):
                status_code = 502

            log_event(
                "integration_failed",
                correlation_id=correlation_id,
                status="failure",
                duration_ms=duration_ms,
                error=error_type,
                message=str(exc),
            )
            return {
                "success": False,
                "http_status": status_code,
                "correlation_id": correlation_id,
                "duration_ms": duration_ms,
                "protocol": "HTTP/JSON",
                "error": error_type,
                "message": str(exc),
            }
