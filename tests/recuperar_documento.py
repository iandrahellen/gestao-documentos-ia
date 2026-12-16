

import os
import boto3
import getpass
import requests

# Configurações
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
COGNITO_CLIENT_ID = os.getenv("COGNITO_CLIENT_ID")
API_URL = os.getenv("API_URL")

USUARIO = "hellen"

if not COGNITO_CLIENT_ID or not API_URL:
    raise SystemExit(
        "Configure as variáveis COGNITO_CLIENT_ID e API_URL."
    )

client = boto3.client(
    "cognito-idp",
    region_name=AWS_REGION
)

# 1. Autenticar a usuária
senha = getpass.getpass("Digite a senha da Hellen: ")

try:
    auth = client.initiate_auth(
        ClientId=COGNITO_CLIENT_ID,
        AuthFlow="USER_PASSWORD_AUTH",
        AuthParameters={
            "USERNAME": USUARIO,
            "PASSWORD": senha
        }
    )

    token = auth["AuthenticationResult"]["IdToken"]
    print("\nLogin realizado com sucesso!")

except Exception as erro:
    raise SystemExit(f"Falha na autenticação: {erro}")

# 2. Informar a chave do documento
s3_key = input(
    "Cole o s3_key do documento da Hellen: "
).strip()

if not s3_key:
    raise SystemExit("A chave do documento não foi informada.")

# 3. Solicitar a URL temporária de recuperação
try:
    response = requests.get(
        f"{API_URL.rstrip('/')}/arquivo",
        headers={
            "Authorization": f"Bearer {token}"
        },
        params={
            "s3_key": s3_key
        },
        timeout=30
    )

    print("\nStatus da API:", response.status_code)

    if response.status_code != 200:
        try:
            print("Falha na solicitação:", response.json())
        except ValueError:
            print("Falha na solicitação:", response.text)

        raise SystemExit("Não foi possível recuperar o documento.")

    download_url = response.json().get("download_url")

    if not download_url:
        raise SystemExit("A API não retornou a URL de download.")

    # 4. Baixar o documento do S3
    arquivo = requests.get(
        download_url,
        timeout=60
    )

    if arquivo.status_code == 200:
        caminho = "documento_recuperado.pdf"

        with open(caminho, "wb") as f:
            f.write(arquivo.content)

        print("\nDownload realizado com sucesso!")
        print("Arquivo:", caminho)
        print("Tamanho:", len(arquivo.content), "bytes")

    else:
        print("Falha no download:", arquivo.status_code)

except requests.RequestException as erro:
    print("Erro na comunicação com a API ou S3:", erro)


