# Exercitar Solução Técnica (BDD e Engenharia de Integração - Ponderada 3)

Rodrigo Lee  
ASIS — fluxo assíncrono de processamento fiscal  

## Sumário

- [1. Objetivo do documento](#1-objetivo-do-documento)
- [2. Contexto do projeto e recorte escolhido](#2-contexto-do-projeto-e-recorte-escolhido)
- [3. Fluxo de integração implementado](#3-fluxo-de-integração-implementado)
- [4. Estrutura de integração](#4-estrutura-de-integração)
  - [4.1 Camadas](#41-camadas)
  - [4.2 Módulos](#42-módulos)
  - [4.3 Componentes](#43-componentes)
  - [4.4 Serviços](#44-serviços)
  - [4.5 Hardware](#45-hardware)
  - [4.6 Software](#46-software)
  - [4.7 Processo de execução](#47-processo-de-execução)
- [5. Controle de qualidade da integração](#5-controle-de-qualidade-da-integração)
  - [5.1 Tempos](#51-tempos)
  - [5.2 Protocolos](#52-protocolos)
  - [5.3 Versões](#53-versões)
  - [5.4 Tratamento de exceções](#54-tratamento-de-exceções)
  - [5.5 Segurança e rastreabilidade](#55-segurança-e-rastreabilidade)
  - [5.6 Relação com ISO/IEC 25010](#56-relação-com-isoiec-25010)
- [6. Especificação BDD](#6-especificação-bdd)
- [7. Estrutura em código](#7-estrutura-em-código)
- [8. Estratégia de testes e massa de testes](#8-estratégia-de-testes-e-massa-de-testes)
- [9. Matriz de rastreabilidade](#9-matriz-de-rastreabilidade)
- [10. Como executar](#10-como-executar)
- [11. Conclusão](#11-conclusão)

## 1. Objetivo do documento

Este documento apresenta a solução técnica desenvolvida para a atividade **BDD e Engenharia de Integração — Ponderada 3**, cujo objetivo é demonstrar pelo menos um fluxo de integração implementado como código, juntamente com sua documentação técnica e seus controles de qualidade.

A proposta do exercício é aplicada ao **contexto ASIS**, reutilizando o domínio do fluxo assíncrono de processamento fiscal para produzir um repositório independente, voltado exclusivamente à disciplina. O trabalho foi construído para atender diretamente aos dois itens do enunciado:

1. **Identificar e descrever a estrutura de integração**, indicando camadas, módulos, componentes, serviços, hardware, software e processos.
2. **Documentar e codificar o controle de qualidade da integração**, incluindo tempos, protocolos, versões e tratamento de exceções.

## 2. Contexto do projeto e recorte escolhido

No contexto ASIS, o projeto principal trata da confiabilidade do fluxo assíncrono de processamento fiscal, com destaque para uploads, consultas de processo e volumetria. O domínio envolve autenticação por `account-key` e `app-key`, retorno de `processoId`, consultas no endpoint `/api/v1/processo/{processoId}` e requisitos de disponibilidade, confiabilidade e rastreabilidade.

Para esta ponderada, foi escolhido um **recorte de integração específico**:

> **Core API ASIS -> parceiro externo de consulta fiscal (InfoSimples Mock)**

Esse fluxo foi selecionado porque representa bem a engenharia de integração solicitada pela atividade. Ele contém:

- **integração interna**, entre módulos da aplicação (`service`, `adapter`, política de versões e logging);
- **integração externa**, entre a Core API e um provedor externo mockado;
- **controles de qualidade observáveis em código**, como timeout, validação contratual, sincronismo de versões e tratamento de falhas.

Além disso, esse recorte dialoga com o contexto já mapeado no projeto ASIS, no qual o sistema opera com fluxo assíncrono, autenticação por chaves, polling de status e exigência de SLAs para upload e consulta. Por isso, o exercício mantém coerência com o domínio do parceiro, mesmo sendo um repositório paralelo.

## 3. Fluxo de integração implementado

O fluxo implementado neste exercício é o seguinte:

<div align="center">
  <sub>Figura 1 - Fluxo</sub> <br><br>

  <img src="img/fluxo.png" width="800">

  <br><br>
  <sup>Fonte: Material produzido pelos autores (2026).</sup>
</div>

### Objetivo do fluxo

O objetivo do fluxo é validar uma consulta fiscal externa de forma controlada, garantindo:

- autenticação mínima por headers;
- uso padronizado de HTTP/JSON;
- sincronismo de versões entre consumidor e parceiro;
- detecção de timeout externo;
- retorno estruturado com `correlation_id` para rastreabilidade.

### Valor do fluxo no contexto ASIS

Embora o projeto principal da ASIS trate fortemente de upload e polling, a integração externa é parte essencial da solução técnica mais ampla. Nesse cenário, o mock do parceiro representa um provedor externo de dados ou validação fiscal, permitindo exercitar o comportamento esperado da aplicação quando interage com serviços de negócio de terceiros.

## 4. Estrutura de integração

### 4.1 Camadas

A solução foi organizada em quatro camadas lógicas principais.

#### a) Camada de entrada
Representa a origem da chamada. Neste exercício, ela é simulada pelos testes automatizados (`pytest`) e cenários BDD (`behave`). Em um ambiente real, essa camada corresponderia a um endpoint HTTP exposto pela Core API.

#### b) Camada de aplicação
Responsável por orquestrar o fluxo. Essa camada é representada pelo `IntegrationService`, que coordena autenticação, geração de `correlation_id`, chamada ao adapter, validação de resposta e tratamento de erro.

#### c) Camada de integração
Responsável por encapsular a comunicação com a dependência externa. Essa camada é representada pelo `InfoSimplesAdapter`, que concentra a chamada HTTP, a interpretação do status retornado e a verificação do contrato mínimo da resposta.

#### d) Camada externa
Representa o parceiro externo. No projeto, ela é simulada por `InfoSimplesMockService`, que suporta modos de sucesso, timeout, erro e incompatibilidade de versão.

### 4.2 Módulos

Os módulos principais da solução são:

- `src/integration/service.py` — orquestração do fluxo;
- `src/integration/adapter.py` — encapsulamento da integração externa;
- `src/integration/version_policy.py` — política de versionamento;
- `src/integration/logging_utils.py` — logs estruturados;
- `src/integration/exceptions.py` — exceções específicas de integração;
- `src/external/mock_partner.py` — parceiro externo mockado;
- `src/utils/http_client.py` — cliente HTTP em memória para testes.

### 4.3 Componentes

#### IntegrationService
Coordena o fluxo principal da integração. É o componente que mais se aproxima do papel de orquestrador de aplicação.

#### InfoSimplesAdapter
É o único componente autorizado a falar com o parceiro externo. Isso reduz acoplamento e facilita a substituição da dependência no futuro.

#### Version Policy
Centraliza as regras de compatibilidade entre `protocolVersion`, `contractVersion` e `serviceVersion`.

#### Logging Utils
Padroniza o formato dos logs e apoia a rastreabilidade.

#### Mock Partner
Permite testar o fluxo com previsibilidade, sem depender de ambiente externo real.

### 4.4 Serviços

A solução considera dois serviços principais.

| Serviço | Papel no fluxo |
|---|---|
| Core API | Consome a integração, valida resposta e devolve resultado consolidado |
| Parceiro externo mockado | Simula provedor externo de consulta fiscal |

### 4.5 Hardware

Embora o exercício seja executado em ambiente local de desenvolvimento, a solução foi documentada considerando os elementos mínimos de infraestrutura necessários para suportar um fluxo de integração entre serviços.

A modelagem do hardware considera os seguintes componentes:

#### Estação de desenvolvimento

O ambiente principal de execução é a máquina do desenvolvedor, responsável por:

- execução do código Python;
- execução dos testes automatizados (`pytest`);
- execução dos cenários BDD (`behave`);
- simulação do parceiro externo.

Características típicas consideradas:

- **Processador:** CPU x86_64 ou ARM com múltiplos núcleos (ex.: Intel Core i5/i7 ou equivalente)
- **Memória:** mínimo de 8 GB RAM
- **Armazenamento:** SSD local
- **Sistema operacional:** Linux, macOS ou Windows
- **Rede:** interface de rede local com suporte a loopback

#### Processo da Core API

A Core API é representada pelo processo Python responsável pela orquestração da integração.

Esse processo executa os seguintes componentes:

- `IntegrationService`
- `InfoSimplesAdapter`
- política de versionamento
- logging estruturado

Em um ambiente real de produção, esse serviço poderia executar em:

- container Docker
- instância de aplicação em cluster Kubernetes
- servidor de aplicação em infraestrutura cloud

No exercício, esse processo roda diretamente na estação de desenvolvimento.

#### Serviço externo mockado

O parceiro externo é representado por um **mock service** executado no mesmo ambiente de testes.

Esse componente simula um provedor externo de dados fiscais e permite controlar diferentes cenários de integração:

- resposta de sucesso
- erro HTTP
- incompatibilidade de versão
- timeout de resposta

A simulação em memória elimina dependência de infraestrutura externa e garante repetibilidade dos testes.

#### Rede de comunicação

A comunicação entre os componentes ocorre por meio de uma **rede local simulada**, utilizando:

- cliente HTTP em memória
- chamadas em loopback (`localhost`)

Esse modelo permite exercitar todos os aspectos de integração — protocolo, payload, timeout e tratamento de erro — sem depender de conectividade externa.

#### Observação arquitetural

Embora o ambiente de execução seja local, a separação entre:

- consumidor da integração (Core API)
- adapter de integração
- serviço externo

segue o mesmo padrão arquitetural adotado em sistemas distribuídos reais, garantindo que o fluxo possa ser facilmente migrado para uma infraestrutura de produção baseada em serviços independentes.

### 4.6 Software

Os artefatos de software utilizados são:

- **Python 3**;
- **pytest** para testes automatizados;
- **behave** para cenários BDD em Gherkin;
- **mocks** para isolamento de dependências;
- **cliente HTTP em memória** para simulação de chamadas;
- **logs estruturados** para rastreabilidade.

### 4.7 Processo de execução

O processo de execução do fluxo segue a sequência abaixo.

1. O chamador envia payload fiscal simplificado e headers de autenticação.
2. O `IntegrationService` gera um `X-Correlation-ID`.
3. O `IntegrationService` registra o início do fluxo em log.
4. O `InfoSimplesAdapter` executa a chamada ao parceiro externo mockado.
5. O adapter avalia o status HTTP retornado.
6. O serviço valida o contrato mínimo da resposta.
7. O serviço valida as versões esperadas.
8. O serviço mede o tempo total de execução (`duration_ms`).
9. O serviço registra o desfecho em log estruturado.
10. O chamador recebe um resultado consolidado de sucesso ou falha tratada.

## 5. Controle de qualidade da integração

O controle de qualidade foi projetado para atender explicitamente aos itens pedidos no enunciado: **tempos, protocolos, versões e tratamento de exceções**.

### 5.1 Tempos

A solução implementa os seguintes controles temporais:

- timeout configurável da dependência externa;
- medição do tempo total da operação em milissegundos (`duration_ms`);
- validação de SLA nos testes, usando como meta **≤ 5000 ms**.

#### Regra aplicada

- caminho feliz: a integração deve responder em até 5000 ms;
- timeout: a exceção deve ser detectada e devolvida como erro controlado;
- falhas devem encerrar o fluxo sem travamento do processo chamador.

### 5.2 Protocolos

A solução foi padronizada com os seguintes elementos de protocolo:

- **protocolo de transporte:** HTTP;
- **formato de mensagem:** JSON;
- **método da integração externa:** POST;
- **headers relevantes:** `account-key`, `app-key`, `X-Correlation-ID`.

Esses elementos aparecem tanto no código quanto na documentação BDD do fluxo.

### 5.3 Versões

A política de versionamento foi centralizada em `src/integration/version_policy.py`.

#### Versões esperadas

- `protocolVersion = v1`
- `contractVersion = 1.0.0`
- `serviceVersion = 0.1.0`

#### Regra de aceitação

A integração só é considerada válida quando as três versões retornadas pelo parceiro correspondem à política esperada do consumidor.

#### Motivação

Esse controle reduz o risco de quebra silenciosa de contrato entre serviços, principalmente em integrações evolutivas com parceiros externos.

### 5.4 Tratamento de exceções

O fluxo possui exceções específicas para tornar a falha explicitamente tratada e rastreável.

| Exceção | Situação |
|---|---|
| `AuthenticationError` | headers ausentes ou inválidos |
| `ExternalTimeoutError` | dependência externa excede o tempo limite |
| `VersionMismatchError` | versões incompatíveis entre serviços |
| `InvalidPayloadError` | payload retornado não segue contrato mínimo |
| `ExternalServiceError` | parceiro retorna erro HTTP não autorizado como 200 |

Cada exceção gera:

- resposta consolidada com `success = False`;
- `http_status` coerente com o tipo de falha;
- `message` explicando o motivo;
- log estruturado contendo tipo do erro e `correlation_id`.

### 5.5 Segurança e rastreabilidade

#### Segurança

Mesmo sendo um exercício simplificado, alguns mecanismos de proteção foram incluídos:

- rejeição de chamadas sem autenticação mínima;
- validação do método e do caminho no parceiro mockado;
- recusa de payload externo fora do contrato mínimo.

#### Rastreabilidade

A rastreabilidade foi tratada como um requisito transversal do fluxo:

- toda requisição recebe um `X-Correlation-ID` gerado no serviço;
- o identificador é propagado para a chamada externa;
- logs registram início e fim do fluxo;
- o resultado devolvido ao chamador também contém o identificador.

Isso facilita auditoria, diagnóstico de falhas e reconstrução da cadeia de integração.

### 5.6 Relação com ISO/IEC 25010

A solução de integração apresentada neste exercício foi projetada considerando atributos de qualidade definidos pela norma **ISO/IEC 25010**, que estabelece um modelo de qualidade para produtos de software.

Embora o escopo da atividade seja acadêmico, diversos atributos da norma são observáveis na implementação.

#### Confiabilidade (Reliability)

A confiabilidade do fluxo de integração é tratada por meio de:

- tratamento explícito de exceções externas;
- detecção de timeout da dependência externa;
- validação do contrato mínimo da resposta.

Esses mecanismos garantem que falhas externas não provoquem comportamento inesperado no consumidor da integração.

#### Desempenho e eficiência (Performance Efficiency)

O desempenho da integração é controlado por meio de:

- medição do tempo de execução (`duration_ms`);
- definição de SLA máximo de **5000 ms**;
- testes automatizados que verificam o cumprimento do SLA.

Esses controles permitem avaliar se a integração atende aos requisitos temporais definidos para o sistema.

#### Compatibilidade (Compatibility)

A compatibilidade entre serviços é tratada pela política de versionamento implementada em `version_policy.py`.

O fluxo valida explicitamente:

- `protocolVersion`
- `contractVersion`
- `serviceVersion`

Esse mecanismo evita incompatibilidades silenciosas entre consumidor e provedor de serviço.

#### Segurança (Security)

Mesmo em um exercício simplificado, alguns controles básicos de segurança foram incluídos:

- validação de headers de autenticação (`account-key` e `app-key`);
- rejeição de chamadas sem credenciais;
- validação de contrato mínimo do payload externo.

Esses mecanismos ajudam a evitar uso indevido da integração.

#### Manutenibilidade (Maintainability)

A arquitetura da solução favorece manutenção e evolução do sistema por meio de:

- separação entre serviço de aplicação e adapter de integração;
- encapsulamento da dependência externa;
- definição de exceções específicas de integração.

Essa organização reduz acoplamento entre módulos e facilita substituição do parceiro externo no futuro.

#### Observabilidade e rastreabilidade

Embora não seja um atributo isolado na ISO 25010, a rastreabilidade é fundamental para operação de integrações distribuídas.

O projeto implementa:

- geração de `X-Correlation-ID`;
- propagação do identificador na chamada externa;
- logs estruturados com início e fim do fluxo.

Isso permite reconstruir a cadeia de execução da integração e facilitar diagnósticos operacionais.

#### Síntese

A implementação demonstra, em escala didática, como princípios de qualidade definidos pela ISO/IEC 25010 podem ser aplicados na engenharia de integração, garantindo que o fluxo seja não apenas funcional, mas também observável, robusto e controlado.

## 6. Especificação BDD

A atividade pede BDD, então o comportamento foi formalizado em Gherkin, com cenários executáveis via `behave`.

### Cenário 1 — sucesso

```gherkin
# language: pt
Cenário: Consulta externa realizada com sucesso
  Dado que a integração está configurada com o parceiro em modo de sucesso
  Quando eu executo o fluxo de integração com credenciais válidas
  Então a resposta deve ter status 200
  E o protocolo deve ser HTTP/JSON
  E a versão de protocolo deve ser v1
  E o tempo de resposta deve ser menor ou igual a 5000 ms
```

### Cenário 2 — incompatibilidade de versão

```gherkin
Cenário: Falha por incompatibilidade de versão
  Dado que a integração está configurada com o parceiro em modo de versão incompatível
  Quando eu executo o fluxo de integração com credenciais válidas
  Então a resposta deve ter status 502
  E o erro deve ser VersionMismatchError
```

### Cenário 3 — timeout externo

```gherkin
Cenário: Falha por timeout do parceiro externo
  Dado que a integração está configurada com o parceiro em modo de timeout
  Quando eu executo o fluxo de integração com credenciais válidas
  Então a resposta deve ter status 504
  E o erro deve ser ExternalTimeoutError
```

Esses cenários transformam a documentação em artefato executável, mantendo a abordagem de **codificação como documentação de testes** já usada no projeto anterior.

## 7. Estrutura em código

### Estrutura de pastas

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
├── requirements.txt
├── pytest.ini
├── README.md
└── projeto.md
```

### Papel dos arquivos

- `features/integration_flow.feature`: especificação BDD em Gherkin;
- `features/steps/integration_steps.py`: implementação dos steps;
- `src/integration/service.py`: orquestração do fluxo;
- `src/integration/adapter.py`: encapsulamento da integração externa;
- `src/integration/version_policy.py`: regras de sincronismo de versão;
- `src/integration/exceptions.py`: catálogo de erros de integração;
- `src/integration/logging_utils.py`: logs estruturados;
- `src/external/mock_partner.py`: parceiro simulado com cenários controlados;
- `src/utils/http_client.py`: cliente em memória e resposta fake;
- `tests/integration/test_integration_flow.py`: evidência automatizada da aferição.

## 8. Estratégia de testes e massa de testes

### Estratégia de testes

A estratégia combina dois níveis de verificação.

#### a) BDD (Behave)
Valida o comportamento esperado em linguagem de negócio/técnica usando Given/When/Then.

#### b) Testes automatizados (pytest)
Valida os critérios técnicos e o contrato do fluxo em nível de código executável.

### Casos cobertos

1. **caminho feliz** com retorno válido;
2. **falha por autenticação**;
3. **falha por incompatibilidade de versão**;
4. **falha por timeout externo**;
5. **rastreabilidade por logs**.

### Massa de testes

| Caso | Entrada | Saída esperada |
|---|---|---|
| Sucesso | payload fiscal válido + headers válidos | HTTP 200, `resultado=ok`, versões válidas |
| Auth inválida | payload válido + headers ausentes | HTTP 401, `AuthenticationError` |
| Versão incompatível | payload válido + parceiro em modo `wrong_version` | HTTP 502, `VersionMismatchError` |
| Timeout | payload válido + parceiro em modo `timeout` | HTTP 504, `ExternalTimeoutError` |
| Rastreabilidade | execução válida com logging ativo | `correlation_id` presente nos logs |

### Critérios de aceite

- o fluxo nominal deve retornar sucesso;
- o tempo de resposta deve ser ≤ 5000 ms;
- a política de versão deve ser respeitada;
- falhas externas devem ser tratadas sem colapsar o fluxo;
- logs devem registrar o identificador de correlação.

## 9. Matriz de rastreabilidade

| ID | Tipo | Descrição | Artefato de código | Evidência |
|---|---|---|---|---|
| INT01 | Integração | Core API consome parceiro externo | `src/integration/service.py` | Fluxo executado com mock |
| CQ01 | Tempo | Resposta em até 5000 ms | `tests/integration/test_integration_flow.py` | `test_fluxo_integracao_caminho_feliz_retorna_resultado_valido` |
| CQ02 | Protocolo | Comunicação HTTP/JSON | `src/integration/service.py` | Assert do campo `protocol` |
| CQ03 | Versão | Sincronismo de versões | `src/integration/version_policy.py` | `test_fluxo_integracao_falha_por_incompatibilidade_de_versao` |
| CQ04 | Exceção | Timeout externo tratado | `src/integration/adapter.py` | `test_fluxo_integracao_falha_por_timeout_externo` |
| CQ05 | Segurança | Auth mínima obrigatória | `src/integration/adapter.py` | `test_fluxo_integracao_falha_por_credenciais_ausentes` |
| CQ06 | Rastreabilidade | Correlation ID em logs | `src/integration/logging_utils.py` | `test_fluxo_integracao_registra_correlation_id_nos_logs` |

## 10. Como executar

### Instalação

```bash
pip install -r requirements.txt
```

### Executar testes automatizados

```bash
pytest
```

### Executar cenários BDD

```bash
behave
```

## 11. Resultado dos Testes

<div align="center">
  <sub>Figura 2 - Resultado pytests</sub> <br><br>

  <img src="img/pytest.png" width="800">

  <br><br>
  <sup>Fonte: Material produzido pelos autores (2026).</sup>
</div>


<div align="center">
  <sub>Figura 3 - Resultado behave</sub> <br><br>

  <img src="img/behave.png" width="800">

  <br><br>
  <sup>Fonte: Material produzido pelos autores (2026).</sup>
</div>


## 12. Conclusão

A solução desenvolvida atende ao objetivo da atividade ao apresentar um **fluxo de integração implementado como código**, com documentação técnica completa e controles explícitos de qualidade.

Do ponto de vista da **estrutura de integração**, foram identificadas e descritas as camadas, os módulos, os componentes, os serviços, o hardware, o software e o processo de execução. Do ponto de vista do **controle de qualidade**, o projeto documenta e codifica tempos, protocolos, versões, exceções, segurança básica e rastreabilidade.

Além disso, a abordagem adotada preserva coerência com o contexto ASIS e com a linha metodológica já usada nas atividades anteriores: transformar regras e critérios técnicos em **evidências executáveis**, usando BDD, testes automatizados e organização reprodutível de repositório.

Assim, o repositório resultante não é apenas uma entrega textual, mas um artefato técnico completo, passível de execução, inspeção e avaliação objetiva.
