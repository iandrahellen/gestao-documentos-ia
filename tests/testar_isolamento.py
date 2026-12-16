
import os
import boto3
import getpass
import requests

# Configurações externas
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
COGNITO_CLIENT_ID = os.getenv("COGNITO_CLIENT_ID")
API_URL = os.getenv("API_URL")

if not COGNITO_CLIENT_ID or not API_URL:
    raise SystemExit(
        "Configure COGNITO_CLIENT_ID e API_URL antes de executar."
    )

# Cliente Cognito
client = boto3.client(
    "cognito-idp",
    region_name=AWS_REGION
)

# Autenticação da Priscila
senha = getpass.getpass("Senha da Priscila: ")

try:
    auth = client.initiate_auth(
        ClientId=COGNITO_CLIENT_ID,
        AuthFlow="USER_PASSWORD_AUTH",
        AuthParameters={
            "USERNAME": "priscila",
            "PASSWORD": senha
        }
    )

    token = auth["AuthenticationResult"]["IdToken"]

except Exception as erro:
    raise SystemExit(
        f"Falha na autenticação: {erro}"
    )

print("\nLogin realizado com sucesso!")

# Documento pertencente a outro usuário
s3_key = input(
    "Cole o s3_key do documento da Hellen: "
).strip()

# Tentativa de acesso usando o token da Priscila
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

    print("\nStatus HTTP:", response.status_code)
    print("Resposta:", response.json())

    if response.status_code == 403:
        print(
            "\nSUCESSO: isolamento entre usuários funcionando!"
        )

    elif response.status_code == 200:
        print(
            "\nATENÇÃO: o acesso foi permitido. "
            "Precisamos investigar."
        )

    else:
        print(
            "\nResultado diferente do esperado. "
            "Vamos analisar."
        )

except requests.RequestException as erro:
    print("\nFalha na comunicação com a API:", erro)

