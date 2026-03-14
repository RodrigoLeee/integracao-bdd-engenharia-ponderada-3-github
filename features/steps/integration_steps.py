from behave import given, then, when

from src.external.mock_partner import InfoSimplesMockService
from src.integration.service import IntegrationService
from src.utils.http_client import FakeHttpClient


@given('que a integração está configurada com o parceiro em modo de sucesso')
def step_given_success(context):
    partner = InfoSimplesMockService()
    partner.set_mode("success", delay_ms=50)
    context.service = IntegrationService(FakeHttpClient(partner.handle), timeout_seconds=2)


@given('que a integração está configurada com o parceiro em modo de versão incompatível')
def step_given_wrong_version(context):
    partner = InfoSimplesMockService()
    partner.set_mode("wrong_version", delay_ms=20)
    context.service = IntegrationService(FakeHttpClient(partner.handle), timeout_seconds=2)


@given('que a integração está configurada com o parceiro em modo de timeout')
def step_given_timeout(context):
    partner = InfoSimplesMockService()
    partner.set_mode("timeout", delay_ms=3000)
    context.service = IntegrationService(FakeHttpClient(partner.handle), timeout_seconds=2)


@when('eu executo o fluxo de integração com credenciais válidas')
def step_when_execute(context):
    context.result = context.service.executar_fluxo(
        {
            "documento": "12345678000199",
            "tipoDocumento": "CNPJ",
            "orgao": "SEFAZ",
            "uf": "SP",
        },
        {"account-key": "tenant-a", "app-key": "app-a"},
    )


@then('a resposta deve ter status 200')
def step_then_200(context):
    assert context.result["http_status"] == 200


@then('o protocolo deve ser HTTP/JSON')
def step_then_protocol(context):
    assert context.result["protocol"] == "HTTP/JSON"


@then('a versão de protocolo deve ser v1')
def step_then_version(context):
    assert context.result["data"]["protocolVersion"] == "v1"


@then('o tempo de resposta deve ser menor ou igual a 5000 ms')
def step_then_time(context):
    assert context.result["duration_ms"] <= 5000


@then('a resposta deve ter status 502')
def step_then_502(context):
    assert context.result["http_status"] == 502


@then('o erro deve ser VersionMismatchError')
def step_then_version_error(context):
    assert context.result["error"] == "VersionMismatchError"


@then('a resposta deve ter status 504')
def step_then_504(context):
    assert context.result["http_status"] == 504


@then('o erro deve ser ExternalTimeoutError')
def step_then_timeout_error(context):
    assert context.result["error"] == "ExternalTimeoutError"
