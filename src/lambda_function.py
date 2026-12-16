
import json
import os
import uuid
import re
import boto3
import base64
from botocore.exceptions import ClientError

S3_BUCKET = os.environ["S3_BUCKET"]

s3 = boto3.client("s3")

ALLOWED_TYPES = {
    "application/pdf",
    "image/jpeg",
    "image/png"
}

URL_EXPIRATION = 300

FILE_SIGNATURES = {
    "application/pdf": b"%PDF-",
    "image/jpeg": b"\xff\xd8\xff",
    "image/png": b"\x89PNG\r\n\x1a\n"
}


def response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json"
        },
        "body": json.dumps(body, ensure_ascii=False)
    }


def get_authenticated_user(event):
    authorizer = event.get("requestContext", {}).get(
        "authorizer", {}
    )

    claims = authorizer.get("jwt", {}).get("claims", {})

    if not claims:
        claims = authorizer.get("claims", {})

    return claims.get("sub")


def validate_file_signature(s3_key, content_type):
    if content_type not in FILE_SIGNATURES:
        return False

    result = s3.get_object(
        Bucket=S3_BUCKET,
        Key=s3_key,
        Range="bytes=0-7"
    )

    file_bytes = result["Body"].read(8)
    result["Body"].close()

    expected_signature = FILE_SIGNATURES[content_type]

    return file_bytes.startswith(expected_signature)


def lambda_handler(event, context):
    try:
        user_id = get_authenticated_user(event)

        if not user_id:
            return response(
                401,
                {"erro": "Usuário não autenticado."}
            )

        http_context = event.get(
            "requestContext", {}
        ).get("http", {})

        method = (
            http_context.get("method")
            or event.get("httpMethod")
            or ""
        ).upper()

        path = event.get("rawPath") or event.get("path") or ""

        query = event.get("queryStringParameters") or {}

        # Upload de documentos
        if method == "POST" and path.endswith("/upload"):

            body = event.get("body") or "{}"

            if event.get("isBase64Encoded"):
                body = base64.b64decode(body).decode("utf-8")

            data = json.loads(body)

            filename = data.get("filename", "")
            content_type = data.get("content_type", "")

            if not filename or len(filename) > 150:
                return response(
                    400,
                    {"erro": "Nome de arquivo inválido."}
                )

            if filename != os.path.basename(filename):
                return response(
                    400,
                    {"erro": "Nome de arquivo inválido."}
                )

            if not re.fullmatch(r"[\w .-]+", filename):
                return response(
                    400,
                    {
                        "erro":
                        "Nome de arquivo contém caracteres inválidos."
                    }
                )

            if content_type not in ALLOWED_TYPES:
                return response(
                    400,
                    {"erro": "Tipo de arquivo não permitido."}
                )

            document_id = str(uuid.uuid4())

            s3_key = (
                f"documentos/{user_id}/"
                f"{document_id}/{filename}"
            )

            upload_url = s3.generate_presigned_url(
                "put_object",
                Params={
                    "Bucket": S3_BUCKET,
                    "Key": s3_key,
                    "ContentType": content_type
                },
                ExpiresIn=URL_EXPIRATION
            )

            return response(
                200,
                {
                    "mensagem": "URL de upload gerada.",
                    "documento_id": document_id,
                    "s3_key": s3_key,
                    "upload_url": upload_url,
                    "validade_segundos": URL_EXPIRATION
                }
            )

        # Recuperação de documentos
        if method == "GET" and path.endswith("/arquivo"):

            s3_key = query.get("s3_key", "")

            if not s3_key.startswith(
                f"documentos/{user_id}/"
            ):
                return response(
                    403,
                    {
                        "erro":
                        "Acesso não autorizado ao documento."
                    }
                )

            try:
                metadata = s3.head_object(
                    Bucket=S3_BUCKET,
                    Key=s3_key
                )

            except ClientError as error:

                error_code = error.response["Error"]["Code"]

                if error_code in [
                    "404",
                    "NoSuchKey",
                    "NotFound"
                ]:
                    return response(
                        404,
                        {"erro": "Documento não encontrado."}
                    )

                raise

            content_type = metadata.get("ContentType", "")

            if content_type not in ALLOWED_TYPES:
                return response(
                    415,
                    {"erro": "Tipo de arquivo não permitido."}
                )

            is_valid = validate_file_signature(
                s3_key,
                content_type
            )

            if not is_valid:
                return response(
                    415,
                    {
                        "erro":
                        "O conteúdo do arquivo não corresponde "
                        "ao formato declarado."
                    }
                )

            download_url = s3.generate_presigned_url(
                "get_object",
                Params={
                    "Bucket": S3_BUCKET,
                    "Key": s3_key
                },
                ExpiresIn=URL_EXPIRATION
            )

            return response(
                200,
                {
                    "mensagem":
                    "Documento validado. URL de visualização gerada.",
                    "download_url": download_url,
                    "validade_segundos": URL_EXPIRATION
                }
            )

        return response(
            404,
            {"erro": "Rota não encontrada."}
        )

    except json.JSONDecodeError:
        return response(
            400,
            {"erro": "JSON inválido."}
        )

    except Exception as error:
        print(f"Erro na execução: {str(error)}")

        return response(
            500,
            {
                "erro":
                "Erro interno ao processar solicitação."
            }
        )

