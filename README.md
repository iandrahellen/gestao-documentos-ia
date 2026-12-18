# Armazinity — Gestão de Documentos para IA

**Arquitetura Serverless na AWS | Segurança, armazenamento e recuperação de documentos**

## Sobre o projeto

O Armazinity é um projeto desenvolvido a partir de um Trabalho de Conclusão de Curso (TCC), com o objetivo de implementar uma solução em nuvem para armazenamento, gerenciamento e recuperação segura de documentos destinados a futuras aplicações de Inteligência Artificial.

A solução utiliza uma arquitetura serverless na AWS, com autenticação de usuários, armazenamento privado de arquivos e controle de acesso aos documentos.

O projeto também conta com um simulador visual local, desenvolvido para demonstrar as principais funcionalidades e facilitar a apresentação da solução.

## Objetivos

- Implementar armazenamento privado de documentos na AWS.
- Utilizar autenticação para identificar os usuários.
- Controlar o acesso individual aos documentos.
- Disponibilizar operações de upload e recuperação de arquivos.
- Validar os formatos e a assinatura dos arquivos recebidos.
- Aplicar serviços gerenciados e arquitetura serverless.

## Arquitetura e tecnologias

| Serviço | Utilização |
|---|---|
| Amazon S3 | Armazenamento privado dos documentos. |
| AWS Lambda | Processamento das requisições e validação dos arquivos. |
| Amazon API Gateway | Exposição dos endpoints por meio de HTTP API. |
| Amazon Cognito | Autenticação de usuários e emissão de tokens JWT. |
| AWS IAM | Gerenciamento de permissões entre os serviços. |
| Amazon CloudWatch | Registros de execução da função Lambda. |

### Diagrama da arquitetura AWS

```mermaid
flowchart TD
    U[Usuário] --> C[Amazon Cognito]
    C -->|Token JWT| U
    U -->|Requisição autenticada| API[Amazon API Gateway]
    API -->|POST /upload ou GET /arquivo| L[AWS Lambda]
    L -->|Verificação de autorização| S3[Amazon S3]
    L --> CW[Amazon CloudWatch]
    L -->|Geração de URL pré-assinada| U
    U -->|Upload ou download| S3
```

### Fluxo de funcionamento

1. O usuário realiza a autenticação pelo Amazon Cognito.
2. O Cognito fornece um token JWT para identificar o usuário.
3. O usuário envia uma requisição autenticada ao Amazon API Gateway.
4. O API Gateway valida o token por meio do autorizador JWT.
5. A AWS Lambda processa a solicitação e identifica o usuário autenticado.
6. A função verifica as permissões e gera uma URL pré-assinada para a operação solicitada.
7. O arquivo é enviado ao Amazon S3 ou recuperado diretamente por meio da URL temporária.

## Configurações implementadas na AWS

### Amazon S3

- Bucket privado: `gestao-documentos-ia-tcc-escolanuvem-2026`
- Região: `us-east-1`
- Bloqueio de acesso público habilitado.
- Versionamento habilitado.
- Criptografia padrão SSE-S3 (AES-256).
- Regra de ciclo de vida para transição de versões atuais dos objetos para S3 Glacier Instant Retrieval após 365 dias.

Os documentos são organizados utilizando uma estrutura de diretórios baseada no identificador do usuário:

```text
documentos/
└── user_id/
    └── document_id/
        └── arquivo.pdf
```

### AWS Lambda

- Função: `lambda-gestao-documentos-ia`
- Runtime: Python 3.12
- Memória: 128 MB
- Timeout: 10 segundos.
- Integração com Amazon S3.
- Validação de arquivos e controle de acesso por usuário.
- Geração de URLs pré-assinadas com validade de 300 segundos.

### Amazon API Gateway

API HTTP com os seguintes endpoints:

| Método | Endpoint | Finalidade |
|---|---|---|
| POST | `/upload` | Solicitar URL pré-assinada para envio de documento. |
| GET | `/arquivo` | Solicitar recuperação de documento autorizado. |

O acesso aos endpoints é protegido por um autorizador JWT integrado ao Amazon Cognito.

### Amazon Cognito

Responsável pela autenticação dos usuários e emissão dos tokens JWT utilizados nas requisições à API.

### AWS IAM

A função Lambda utiliza uma role com permissões específicas para acessar os objetos no Amazon S3 e registrar sua execução no CloudWatch.

## Segurança e controle de acesso

A solução implementa mecanismos para proteger os documentos armazenados:

- Autenticação de usuários com Amazon Cognito.
- Validação de tokens JWT no API Gateway.
- Identificação do usuário autenticado na AWS Lambda.
- Verificação de propriedade do documento antes da recuperação.
- Restrição de acesso aos objetos do S3.
- Bucket sem acesso público.
- Criptografia dos objetos armazenados.
- URLs pré-assinadas temporárias.
- Validação do tipo e da assinatura dos arquivos.

A estrutura das chaves no S3 permite associar cada documento ao identificador do usuário responsável.

## Funcionalidades implementadas

- Autenticação de usuários.
- Solicitação de upload de documentos.
- Armazenamento privado no Amazon S3.
- Recuperação de documentos por URL pré-assinada.
- Isolamento de documentos entre usuários.
- Validação de formatos PDF, JPEG e PNG.
- Verificação da assinatura dos arquivos.
- Tratamento de erros e respostas HTTP.
- Registro de execução no CloudWatch.

## Testes realizados

Foram realizados testes de integração para verificar o funcionamento dos endpoints e os mecanismos de segurança.

| Cenário | Resultado esperado | Resultado |
|---|---|---|
| Upload de documento válido | Solicitação de URL pré-assinada | Sucesso |
| Recuperação de documento autorizado | Disponibilização do arquivo | Sucesso |
| Acesso a documento de outro usuário | Bloqueio da operação | HTTP 403 |
| Envio de arquivo com assinatura inválida | Rejeição do arquivo | HTTP 415 |
| Recuperação de documento inexistente | Documento não encontrado | HTTP 404 |

Os testes demonstraram o funcionamento do controle de acesso individual e das validações implementadas na função Lambda.

## Demonstração visual — Armazinity

As imagens abaixo apresentam telas do simulador visual desenvolvido para demonstrar a proposta e as funcionalidades do projeto.

**Importante:** o simulador é uma demonstração local. Suas operações, métricas e informações são simuladas e não representam consultas ou operações em tempo real nos serviços AWS.

### Dashboard

![Dashboard do Armazinity](docs/images/dashboard.png)

### Gestão de documentos

![Tela de gestão de documentos](docs/images/gestao-documentos.png)

### Upload de documentos

![Tela de upload de documentos](docs/images/upload.png)

### Segurança

![Tela demonstrativa de segurança](docs/images/seguranca.png)

### Acessar o simulador

[**Abrir demonstração visual do Armazinity**](docs/demo/armazinity-demo.html)

## Estrutura do projeto

```text
gestao-documentos-ia/
│
├── src/
│   └── lambda_function.py
│
├── tests/
│   ├── recuperar_documento.py
│   ├── testar_assinatura_invalida.py
│   ├── testar_isolamento.py
│   ├── recuperar_documento_pedro.py
│   └── upload_pedro.py
│
├── docs/
│   ├── demo/
│   │   └── armazinity-demo.html
│   │
│   └── images/
│       ├── dashboard.png
│       ├── gestao-documentos.png
│       ├── upload.png
│       └── seguranca.png
│
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
```

## Limitações e melhorias futuras

O projeto representa uma implementação acadêmica e demonstrativa. Algumas melhorias podem ser consideradas em evoluções futuras:

- Implementação de antivírus para análise dos arquivos enviados.
- Ampliação dos mecanismos de auditoria.
- Monitoramento e alertas mais detalhados.
- Aprimoramento da interface de gerenciamento.
- Integração com serviços de processamento documental e Inteligência Artificial.

## Competências aplicadas

- Arquitetura Serverless na AWS.
- Amazon S3 e armazenamento de objetos.
- AWS Lambda com Python.
- Amazon API Gateway e HTTP APIs.
- Amazon Cognito e autenticação JWT.
- AWS IAM e políticas de permissões.
- URLs pré-assinadas.
- Segurança e isolamento de dados por usuário.
- Integração entre serviços AWS.
- Testes de integração utilizando Python.
- Documentação técnica e GitHub.

---

**Projeto desenvolvido para fins acadêmicos, estudo prático e composição de portfólio profissional.**
