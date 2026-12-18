

import boto3
import getpass
import requests

AWS_REGION = "us-east-1"
COGNITO_CLIENT_ID = "43dv46ss3ah0sf62v6ridpokbv"
API_URL = "https://iyzihf7k3f.execute-api.us-east-1.amazonaws.com"

USUARIO = "pedro"

client = boto3.client(
    "cognito-idp",
    region_name=AWS_REGION
)

# 1. Autenticar Pedro
senha = getpass.getpass("Digite a senha do Pedro: ")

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
    print("\nPedro autenticado com sucesso!")

except Exception as erro:
    raise SystemExit(f"Falha na autenticação: {erro}")

# 2. Informar a chave do documento do Pedro
s3_key = input(
    "Cole o s3_key do documento do Pedro: "
).strip()

if not s3_key:
    raise SystemExit("A chave do documento não foi informada.")

# 3. Solicitar URL de recuperação
try:
    response = requests.get(
        f"{API_URL}/arquivo",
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
        print("Resposta:", response.text)
        raise SystemExit("Não foi possível recuperar o documento.")

    download_url = response.json().get("download_url")

    if not download_url:
        raise SystemExit("URL de download não encontrada.")

    # 4. Baixar documento do S3
    arquivo = requests.get(
        download_url,
        timeout=60
    )

    if arquivo.status_code == 200:
        caminho = "documento_recuperado_pedro.pdf"

        with open(caminho, "wb") as f:
            f.write(arquivo.content)

        print("\nDOWNLOAD REALIZADO COM SUCESSO!")
        print("Arquivo:", caminho)
        print("Tamanho:", len(arquivo.content), "bytes")

    else:
        print("Falha no download:", arquivo.status_code)

except requests.RequestException as erro:
    print("Erro na comunicação com a API ou S3:", erro)
