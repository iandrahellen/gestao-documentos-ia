# Gestão de Documentos para IA na AWS

## Sobre o projeto

Projeto desenvolvido a partir de um Trabalho de Conclusão de Curso (TCC), com o objetivo de implementar uma solução em nuvem para armazenamento, gerenciamento e recuperação segura de documentos destinados a futuras aplicações de Inteligência Artificial.

A solução utiliza uma arquitetura serverless na AWS, com autenticação de usuários, armazenamento privado de arquivos e geração de URLs temporárias para upload e download.

## Arquitetura e tecnologias

- **Amazon S3:** armazenamento privado dos documentos.
- **AWS Lambda:** processamento das requisições e validação dos arquivos.
- **Amazon API Gateway:** disponibilização dos endpoints REST.
- **Amazon Cognito:** autenticação dos usuários por JWT.
- **AWS IAM:** gerenciamento de permissões e acesso aos recursos.
- **Amazon CloudWatch:** monitoramento e registros de execução.

## Funcionalidades

- Autenticação de usuários.
- Upload de documentos por URL pré-assinada.
- Armazenamento individualizado por usuário.
- Recuperação de documentos com controle de acesso.
- URLs temporárias para transferência de arquivos.
- Validação inicial da assinatura dos arquivos PDF, JPEG e PNG.
- Bloqueio de arquivos cujo conteúdo não corresponde ao formato declarado.

## Endpoints

| Método | Rota | Descrição |
|---|---|---|
| POST | `/upload` | Solicita uma URL temporária para upload. |
| GET | `/arquivo` | Valida e solicita a recuperação de um documento. |

## Estrutura do repositório

```text
gestao-documentos-ia/
├── src/
│   └── lambda_function.py
├── tests/
│   ├── testar_assinatura_invalida.py
│   ├── testar_isolamento.py
│   └── recuperar_documento.py
├── docs/
├── .gitignore
└── README.md
```

## Testes realizados

| Cenário | Resultado |
|---|---|
| Autenticação de usuário | Aprovado |
| Upload de documento PDF | Aprovado |
| Recuperação de documento | Aprovado |
| Isolamento entre usuários | Aprovado |
| Bloqueio de arquivo com assinatura inválida | Aprovado |
| Documento inexistente | HTTP 404 |

## Segurança

- Bucket S3 privado.
- Bloqueio de acesso público.
- Autenticação via Amazon Cognito.
- Controle de acesso por usuário.
- URLs pré-assinadas com validade limitada.
- Criptografia de objetos com SSE-S3.
- Versionamento do bucket.
- Regra de ciclo de vida para arquivamento após 365 dias.

**Limitação:** a validação verifica a assinatura inicial do arquivo. Ela não substitui uma análise antivírus nem garante a integridade completa do documento.

## Objetivos de aprendizagem

Este projeto permitiu praticar:

- Arquitetura serverless na AWS.
- Integração entre serviços em nuvem.
- Desenvolvimento de APIs com AWS Lambda e API Gateway.
- Autenticação e autorização com Amazon Cognito.
- Armazenamento de objetos no Amazon S3.
- Segurança e controle de acesso com IAM.
- Testes de integração utilizando Python.

---

**Projeto desenvolvido para fins acadêmicos e de portfólio.**
