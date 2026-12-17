import json
import os
import logging
import urllib.parse
import urllib.request
import urllib.error

logger = logging.getLogger()
logger.setLevel(os.getenv("LOG_LEVEL", "INFO"))


def _post_form(url, fields):
    data = urllib.parse.urlencode(fields).encode("utf-8")
    request = urllib.request.Request(
        url, data=data,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=15) as response:
        return json.loads(response.read().decode("utf-8"))


def _post_json(url, payload, token):
    data = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        url, data=data,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.loads(response.read().decode("utf-8"))


def create_salesforce_lead(lead):
    login_url = os.environ["SALESFORCE_LOGIN_URL"].rstrip("/")
    token_url = login_url + "/services/oauth2/token"
    token_data = _post_form(token_url, {
        "grant_type": "client_credentials",
        "client_id": os.environ["SALESFORCE_CLIENT_ID"],
        "client_secret": os.environ["SALESFORCE_CLIENT_SECRET"],
    })

    access_token = token_data["access_token"]
    instance_url = token_data["instance_url"].rstrip("/")
    api_version = os.getenv("SALESFORCE_API_VERSION", "v60.0")
    endpoint = f"{instance_url}/services/data/{api_version}/sobjects/Lead/"
    return _post_json(endpoint, lead, access_token)


def handler(event, context):
    failures = []
    for record in event.get("Records", []):
        message_id = record["messageId"]
        try:
            lead = json.loads(record["body"])
            result = create_salesforce_lead(lead)
            logger.info(
                "Salesforce Lead created; message_id=%s; salesforce_id=%s",
                message_id, result.get("id")
            )
        except Exception:
            # Do not log lead contents or credentials; SQS retries and DLQ handle failures.
            logger.exception("Lead processing failed; message_id=%s", message_id)
            failures.append({"itemIdentifier": message_id})

    return {"batchItemFailures": failures}
