class IntegrationError(Exception):
    """Erro genérico de integração."""


class AuthenticationError(IntegrationError):
    """Falha de autenticação entre componentes/serviços."""


class VersionMismatchError(IntegrationError):
    """Incompatibilidade de versão de protocolo ou contrato."""


class ExternalTimeoutError(IntegrationError):
    """Timeout em dependência externa."""


class InvalidPayloadError(IntegrationError):
    """Payload inválido recebido da dependência externa."""


class ExternalServiceError(IntegrationError):
    """Erro retornado pela dependência externa."""
