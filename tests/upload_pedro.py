import os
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

# 2. Selecionar PDF
caminho = input(
    "Digite o caminho do PDF que deseja enviar: "
).strip()

if not os.path.isfile(caminho):
    raise SystemExit("Arquivo não encontrado.")

nome_arquivo = os.path.basename(caminho)

if not nome_arquivo.lower().endswith(".pdf"):
    raise SystemExit("Selecione um arquivo PDF.")

# 3. Solicitar URL de upload
headers = {
    "Authorization": f"Bearer {token}"
}

payload = {
    "filename": nome_arquivo,
    "content_type": "application/pdf"
}

response = requests.post(
    f"{API_URL}/upload",
    headers=headers,
    json=payload,
    timeout=30
)

print("\nStatus da API:", response.status_code)

if response.status_code != 200:
    print("Erro:", response.text)
    raise SystemExit("Não foi possível gerar a URL de upload.")

dados = response.json()
upload_url = dados["upload_url"]
s3_key = dados["s3_key"]

# 4. Enviar PDF diretamente ao S3
with open(caminho, "rb") as arquivo:
    upload = requests.put(
        upload_url,
        data=arquivo,
        headers={
            "Content-Type": "application/pdf"
        },
        timeout=60
    )

if upload.status_code not in (200, 204):
    raise SystemExit(
        f"Falha no upload ao S3: HTTP {upload.status_code}"
    )

print("\nUPLOAD REALIZADO COM SUCESSO!")
print("Usuário: Pedro")
print("Chave S3:", s3_key)
print("Documento ID:", dados["documento_id"])

print("\nGuarde a chave S3 para o teste de recuperação.")
