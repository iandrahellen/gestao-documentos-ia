# Evidências de Validação de Segurança

Este documento registra os testes funcionais realizados no projeto
Armazinity — Gestão de Documentos para IA na AWS.

## 1. Isolamento de acesso entre usuários

**Script:** `tests/testar_isolamento.py`

**Objetivo:** verificar se um usuário consegue acessar documentos
pertencentes a outro usuário.

**Resultado observado:**
- Autenticação realizada com sucesso.
- Tentativa de acesso cruzado retornou HTTP 403.
- Mensagem: "Acesso não autorizado ao documento."

**Conclusão:** teste aprovado. O controle de acesso impediu
a recuperação de um documento pertencente a outro usuário.

## 2. Validação da assinatura do arquivo

**Script:** `tests/testar_assinatura_invalida.py`

**Objetivo:** verificar se a aplicação identifica conteúdo incompatível
com o formato declarado do arquivo.

**Resultado observado:**
- Autenticação realizada com sucesso.
- Solicitação de upload retornou HTTP 200.
- Envio do arquivo de teste ao S3 retornou HTTP 200.
- Tentativa de recuperação retornou HTTP 415.
- Mensagem: "O conteúdo do arquivo não corresponde ao formato declarado."

**Conclusão:** teste aprovado. A AWS Lambda identificou a incompatibilidade
e bloqueou a recuperação do arquivo inválido.

## Resumo

| Teste | Resultado |
|---|---|
| Isolamento entre usuários | Aprovado — HTTP 403 |
| Validação da assinatura do arquivo | Aprovado — HTTP 415 |

Os testes foram realizados no ambiente AWS do projeto acadêmico,
como parte da validação funcional e das melhorias para o portfólio.
