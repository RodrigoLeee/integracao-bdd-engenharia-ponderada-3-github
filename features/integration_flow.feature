# language: pt
Funcionalidade: Integração Core API ASIS com parceiro externo mockado
  Como exercício de engenharia de integração
  Quero validar o fluxo Core API -> parceiro externo
  Para comprovar protocolo, versões, tempos e tratamento de exceções

  Cenário: Consulta externa realizada com sucesso
    Dado que a integração está configurada com o parceiro em modo de sucesso
    Quando eu executo o fluxo de integração com credenciais válidas
    Então a resposta deve ter status 200
    E o protocolo deve ser HTTP/JSON
    E a versão de protocolo deve ser v1
    E o tempo de resposta deve ser menor ou igual a 5000 ms

  Cenário: Falha por incompatibilidade de versão
    Dado que a integração está configurada com o parceiro em modo de versão incompatível
    Quando eu executo o fluxo de integração com credenciais válidas
    Então a resposta deve ter status 502
    E o erro deve ser VersionMismatchError

  Cenário: Falha por timeout do parceiro externo
    Dado que a integração está configurada com o parceiro em modo de timeout
    Quando eu executo o fluxo de integração com credenciais válidas
    Então a resposta deve ter status 504
    E o erro deve ser ExternalTimeoutError
