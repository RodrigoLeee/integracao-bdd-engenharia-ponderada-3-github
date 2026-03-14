# Exercitar Solução Técnica — BDD e Engenharia de Integração (Ponderada 3)
Rodrigo Lee  
ASIS — fluxo assíncrono de processamento fiscal

## 1. Visão geral

Este repositório apresenta uma implementação didática, executável e rastreável de um **fluxo de integração** no contexto ASIS. O foco da atividade é demonstrar, em código e documentação, como uma solução técnica de integração pode ser estruturada, validada e aferida segundo critérios de qualidade inspirados na ISO/IEC 25010.

O fluxo selecionado foi:

**Core API ASIS -> parceiro externo de consulta fiscal (InfoSimples Mock)**

Esse recorte foi escolhido porque permite documentar, em um único exercício:

- integração interna entre módulos da Core API;
- integração externa com um provedor mockado;
- controle de qualidade com tempos, protocolos, versões e exceções;
- rastreabilidade com `X-Correlation-ID` e logs estruturados;
- cenários BDD em Gherkin e testes automatizados em Python.

## 2. Estrutura do repositório

```text
integracao-bdd-engenharia-ponderada-3-asis/
├── img/
├── features/
│   ├── integration_flow.feature
│   └── steps/
│       └── integration_steps.py
├── src/
│   ├── external/
│   │   └── mock_partner.py
│   ├── integration/
│   │   ├── adapter.py
│   │   ├── exceptions.py
│   │   ├── logging_utils.py
│   │   ├── service.py
│   │   └── version_policy.py
│   └── utils/
│       └── http_client.py
├── tests/
│   └── integration/
│       └── test_integration_flow.py
├── projeto.md
├── README.md
├── requirements.txt
└── pytest.ini
```

## 3. Componentes principais

### `src/integration/service.py`
Orquestra o fluxo de integração, gera `correlation_id`, chama o adapter externo, valida versões e retorna uma resposta consolidada.

### `src/integration/adapter.py`
Encapsula a chamada externa e aplica validações de autenticação, contrato mínimo e timeout.

### `src/integration/version_policy.py`
Centraliza a política de sincronismo entre `protocolVersion`, `contractVersion` e `serviceVersion`.

### `src/external/mock_partner.py`
Simula o parceiro externo em quatro modos:
- `success`
- `wrong_version`
- `timeout`
- `error`

### `tests/integration/test_integration_flow.py`
Materializa os critérios de aceite e os controles de qualidade em testes automatizados.

### `features/integration_flow.feature`
Expressa o comportamento esperado em Gherkin, no estilo BDD.

## 4. Fluxo implementado

1. O cliente envia uma requisição interna para a Core API.
2. A Core API recebe payload e credenciais (`account-key`, `app-key`).
3. O `IntegrationService` gera `X-Correlation-ID`.
4. O `InfoSimplesAdapter` chama o parceiro externo mockado via HTTP/JSON.
5. A resposta do parceiro é validada quanto a:
   - status HTTP;
   - timeout;
   - contrato mínimo do payload;
   - sincronismo de versões.
6. A Core API registra logs estruturados.
7. O resultado consolidado retorna com sucesso ou erro tratado.

## 5. Controles de qualidade implementados

### Tempos
- timeout configurável da dependência externa;
- medição de `duration_ms` do fluxo;
- teste com SLA de até **5000 ms**.

### Protocolos
- protocolo de transporte: **HTTP**;
- formato de mensagem: **JSON**;
- método externo esperado: **POST**.

### Versões
- `protocolVersion = v1`
- `contractVersion = 1.0.0`
- `serviceVersion = 0.1.0`

### Tratamento de exceções
- `AuthenticationError`
- `ExternalTimeoutError`
- `VersionMismatchError`
- `InvalidPayloadError`
- `ExternalServiceError`

### Rastreabilidade
- geração e propagação de `X-Correlation-ID`;
- logs com `action`, `status`, `duration_ms` e identificador de correlação.

## 6. Como executar

### Instalação

```bash
pip install -r requirements.txt
```

### Rodar os testes automatizados

```bash
pytest
```

### Rodar os cenários BDD

```bash
behave
```

## 7. Critérios cobertos

- caminho feliz da integração;
- falha de autenticação;
- timeout na dependência externa;
- divergência de versões;
- presença de `correlation_id` em logs.

## 8. Observação acadêmica

Este projeto é **paralelo** ao projeto principal do grupo, mas reutiliza o **contexto ASIS** como base de domínio. Portanto, o código aqui apresentado não substitui o repositório principal do parceiro; ele funciona como um **artefato didático de Ponderada 3**, focado especificamente em **BDD e Engenharia de Integração**.

## 9. Documento principal

A documentação completa da atividade está no arquivo [`projeto.md`](./projeto.md).
