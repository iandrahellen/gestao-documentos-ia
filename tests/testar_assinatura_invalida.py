
import os
import json
import boto3
import requests
import getpass

# Configurações externas
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
COGNITO_CLIENT_ID = os.getenv("COGNITO_CLIENT_ID")
API_URL = os.getenv("API_URL")
USUARIO = "hellen"

if not COGNITO_CLIENT_ID or not API_URL:
    raise SystemExit(
        "Configure COGNITO_CLIENT_ID e API_URL antes de executar."
    )

# Autenticação no Cognito
senha = getpass.getpass("Digite a senha do usuário: ")

cognito = boto3.client(
    "cognito-idp",
    region_name=AWS_REGION
)

try:
    autenticacao = cognito.initiate_auth(
        AuthFlow="USER_PASSWORD_AUTH",
        ClientId=COGNITO_CLIENT_ID,
        AuthParameters={
            "USERNAME": USUARIO,
            "PASSWORD": senha
        }
    )

    token = autenticacao["AuthenticationResult"]["IdToken"]
    print("\nLogin realizado com sucesso!")

except Exception as erro:
    raise SystemExit(f"Falha na autenticação: {erro}")

headers = {
    "Authorization": f"Bearer {token}"
}

# Solicitar URL temporária de upload
dados_upload = {
    "filename": "arquivo-falso.pdf",
    "content_type": "application/pdf"
}

try:
    resposta = requests.post(
        f"{API_URL.rstrip('/')}/upload",
        headers=headers,
        json=dados_upload,
        timeout=30
    )

    print("\nStatus da solicitação de upload:", resposta.status_code)

    if resposta.status_code != 200:
        print("Falha:", resposta.text)
        raise SystemExit

    resultado = resposta.json()
    s3_key = resultado["s3_key"]
    upload_url = resultado["upload_url"]

    print("URL temporária gerada com sucesso.")

    # Conteúdo propositalmente inválido
    arquivo_falso = b"ISTO NAO E UM ARQUIVO PDF"

    upload = requests.put(
        upload_url,
        data=arquivo_falso,
        headers={"Content-Type": "application/pdf"},
        timeout=30
    )

    print("\nStatus do envio ao S3:", upload.status_code)

    if upload.status_code not in [200, 204]:
        print("Falha no envio do arquivo.")
        raise SystemExit

    print("Arquivo de teste enviado ao S3.")

    # Tentar recuperar o arquivo inválido
    recuperacao = requests.get(
        f"{API_URL.rstrip('/')}/arquivo",
        headers=headers,
        params={"s3_key": s3_key},
        timeout=30
    )

    print(
        "\nStatus da tentativa de recuperação:",
        recuperacao.status_code
    )

    try:
        mensagem = recuperacao.json()
        print(
            json.dumps(
                mensagem,
                indent=4,
                ensure_ascii=False
            )
        )
    except ValueError:
        print("Resposta recebida sem JSON válido.")

    # Verificar resultado
    if recuperacao.status_code == 415:
        print("\nSUCESSO: A Lambda bloqueou o arquivo inválido!")

    elif recuperacao.status_code == 200:
        print("\nATENÇÃO: O arquivo inválido foi aceito.")

    else:
        print("\nResultado diferente do esperado.")

except requests.RequestException as erro:
    print("\nFalha na comunicação:", erro)

