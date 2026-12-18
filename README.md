# Armazinity — Gestão de Documentos para IA

**Arquitetura Serverless AWS | Segurança, armazenamento e recuperação de documentos**

Projeto desenvolvido a partir de um Trabalho de Conclusão de Curso (TCC) da Escola da Nuvem, com o objetivo de implementar uma solução em nuvem para armazenamento, gerenciamento e recuperação segura de documentos destinados a futuras aplicações de Inteligência Artificial.

O Armazinity utiliza serviços serverless da AWS para autenticação de usuários, armazenamento privado de arquivos, controle de acesso individualizado e geração de URLs temporárias para transferência de documentos.

O projeto também possui um simulador visual em HTML, desenvolvido para demonstrar a experiência de utilização da solução e apresentar indicadores ilustrativos.

---

## Visão geral

- Autenticação de usuários por meio do Amazon Cognito.
- Upload de documentos utilizando URLs pré-assinadas.
- Armazenamento privado no Amazon S3.
- Separação dos documentos por usuário autenticado.
- Recuperação segura de documentos.
- Validação inicial da assinatura de arquivos.
- Controle de acesso implementado na AWS Lambda.

## Arquitetura e tecnologias

| Serviço | Utilização |
|---|---|
| Amazon S3 | Armazenamento privado dos documentos. |
| AWS Lambda | Processamento das requisições e validação dos arquivos. |
| Amazon API Gateway | Exposição dos endpoints por meio de HTTP API. |
| Amazon Cognito | Autenticação e emissão de tokens JWT. |
| AWS IAM | Gerenciamento de permissões entre os serviços. |
| Amazon CloudWatch | Registros de execução da função Lambda. |

### Fluxo de funcionamento

1. O usuário realiza a autenticação pelo Amazon Cognito.
2. O token JWT é utilizado nas requisições à API.
3. A API Gateway encaminha a solicitação à AWS Lambda.
4. A Lambda identifica o usuário autenticado por meio do identificador `sub`.
5. Para upload, a Lambda gera uma URL pré-assinada para envio direto ao S3.
6. Para recuperação, a Lambda verifica se o documento pertence ao usuário autenticado.
7. Após as validações, é gerada uma URL temporária para download.

## Configurações da implementação AWS

| Recurso | Configuração |
|---|---|
| Região AWS | us-east-1 |
| Amazon S3 | Bucket privado com versionamento |
| Criptografia | SSE-S3 (AES-256) |
| AWS Lambda | Python 3.12 |
| Memória Lambda | 128 MB |
| Timeout Lambda | 10 segundos |
| API Gateway | HTTP API |
| Autenticação | Cognito JWT Authorizer |
| Validade das URLs | 300 segundos |
| Ciclo de vida S3 | Transição para Glacier Instant Retrieval após 365 dias |

O bucket possui bloqueio de acesso público habilitado. Os documentos são organizados em caminhos individuais, associados ao identificador do usuário autenticado.

## Funcionalidades implementadas

- Autenticação de usuários.
- Upload de documentos por URL pré-assinada.
- Armazenamento individualizado por usuário.
- Recuperação de documentos com controle de autorização.
- Geração de URLs temporárias para upload e download.
- Validação inicial de arquivos PDF, JPEG e PNG.
- Bloqueio de arquivos cuja assinatura não corresponde ao formato declarado.
- Tratamento de erros de autenticação, autorização e documentos inexistentes.

## Endpoints da API

| Método | Rota | Descrição |
|---|---|---|
| POST | `/upload` | Solicita uma URL temporária para upload de documentos. |
| GET | `/arquivo` | Valida a autorização e solicita a recuperação de um documento. |

## Segurança e isolamento entre usuários

O controle de acesso utiliza o identificador único `sub` fornecido pelo Amazon Cognito.

Cada documento é armazenado em um caminho individual:

```text
documentos/{user_id}/{document_id}/{filename}
```

A Lambda verifica se a chave solicitada pertence ao usuário autenticado antes de permitir a recuperação.

### Usuários utilizados nos testes

- Hellen
- Priscila
- Pedro

Os usuários foram cadastrados no Amazon Cognito e utilizados para validar autenticação, upload, recuperação e isolamento de documentos.

## Testes realizados

| Cenário | Resultado |
|---|---|
| Autenticação da Hellen | Aprovado |
| Autenticação da Priscila | Aprovado |
| Autenticação do Pedro | Aprovado |
| Upload de documento PDF | Aprovado |
| Recuperação de documento da Hellen | HTTP 200 |
| Upload de documento pelo Pedro | HTTP 200 |
| Recuperação do próprio documento pelo Pedro | HTTP 200 |
| Priscila tentando acessar documento da Hellen | HTTP 403 |
| Pedro tentando acessar documento da Hellen | HTTP 403 |
| Arquivo com assinatura inválida | HTTP 415 |
| Documento inexistente | HTTP 404 |

### Validação do documento recuperado

O documento enviado e recuperado pelo Pedro passou pelas seguintes verificações:

- Assinatura inicial `%PDF-`.
- Presença do marcador final `%%EOF`.
- Download concluído com 154.239 bytes.

Essas verificações demonstram a validação básica do formato do arquivo, não uma análise completa de integridade.

## Simulador demonstrativo HTML

O projeto também conta com uma interface demonstrativa desenvolvida em HTML, chamada **Armazinity Demo**.

O simulador apresenta uma representação visual da experiência de gerenciamento de documentos e de alguns indicadores relacionados à solução.

**Importante:** o simulador é executado localmente e utiliza serviços, operações e métricas simulados. Ele não está conectado à infraestrutura AWS e não realiza operações reais no Amazon S3, Cognito, Lambda ou API Gateway.

A implementação real dos serviços AWS está documentada separadamente neste repositório.

**[Acessar o simulador Armazinity](docs/demo/armazinity-demo.html)**

## Estrutura do repositório

```text
gestao-documentos-ia/
├── docs/
│   ├── demo/
│   │   └── armazinity-demo.html
│   └── evidencias/
├── src/
│   └── lambda_function.py
├── tests/
│   ├── recuperar_documento.py
│   ├── recuperar_documento_pedro.py
│   ├── testar_assinatura_invalida.py
│   ├── testar_isolamento.py
│   └── upload_pedro.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Limitações e melhorias futuras

A implementação atual realiza validação inicial da assinatura dos arquivos, mas não possui análise antivírus nem verificação completa de integridade.

Outras funcionalidades podem ser consideradas futuramente, como:

- Análise antivírus dos documentos.
- Monitoramento e indicadores operacionais mais completos.
- Automação de implantação da infraestrutura.
- Integração com serviços de processamento de documentos para aplicações de IA.

Esses itens são possibilidades de evolução e não devem ser considerados funcionalidades já implementadas.

## Conhecimentos aplicados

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

---

**Projeto desenvolvido para fins acadêmicos, estudo prático e composição de portfólio profissional.**
