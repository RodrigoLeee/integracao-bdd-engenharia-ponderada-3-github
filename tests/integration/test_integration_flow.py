import logging

from src.external.mock_partner import InfoSimplesMockService
from src.integration.logging_utils import LOGGER_NAME
from src.integration.service import IntegrationService
from src.utils.http_client import FakeHttpClient


def build_service(mode: str = "success", delay_ms: int = 120):
    partner = InfoSimplesMockService()
    partner.set_mode(mode, delay_ms=delay_ms)
    client = FakeHttpClient(partner.handle)
    service = IntegrationService(client=client, timeout_seconds=2)
    return service


def valid_payload():
    return {
        "documento": "12345678000199",
        "tipoDocumento": "CNPJ",
        "orgao": "SEFAZ",
        "uf": "SP",
    }


def valid_headers():
    return {"account-key": "tenant-a", "app-key": "app-a"}


def test_fluxo_integracao_caminho_feliz_retorna_resultado_valido():
    service = build_service(mode="success", delay_ms=80)
    result = service.executar_fluxo(valid_payload(), valid_headers())

    assert result["success"] is True
    assert result["http_status"] == 200
    assert result["data"]["resultado"] == "ok"
    assert result["data"]["protocolVersion"] == "v1"
    assert result["duration_ms"] <= 5000
    assert result["correlation_id"]


def test_fluxo_integracao_falha_por_credenciais_ausentes():
    service = build_service(mode="success", delay_ms=10)
    result = service.executar_fluxo(valid_payload(), headers={})

    assert result["success"] is False
    assert result["http_status"] == 401
    assert result["error"] == "AuthenticationError"


def test_fluxo_integracao_falha_por_incompatibilidade_de_versao():
    service = build_service(mode="wrong_version", delay_ms=10)
    result = service.executar_fluxo(valid_payload(), valid_headers())

    assert result["success"] is False
    assert result["http_status"] == 502
    assert result["error"] == "VersionMismatchError"
    assert "Protocol version mismatch" in result["message"]


def test_fluxo_integracao_falha_por_timeout_externo():
    service = build_service(mode="timeout", delay_ms=3000)
    result = service.executar_fluxo(valid_payload(), valid_headers())

    assert result["success"] is False
    assert result["http_status"] == 504
    assert result["error"] == "ExternalTimeoutError"


def test_fluxo_integracao_registra_correlation_id_nos_logs(caplog):
    caplog.set_level(logging.INFO, logger=LOGGER_NAME)
    service = build_service(mode="success", delay_ms=10)

    result = service.executar_fluxo(valid_payload(), valid_headers())

    messages = [record.getMessage() for record in caplog.records if record.name == LOGGER_NAME]
    assert any(result["correlation_id"] in message for message in messages)
    assert any("integration_started" in message for message in messages)
    assert any("integration_finished" in message for message in messages)
