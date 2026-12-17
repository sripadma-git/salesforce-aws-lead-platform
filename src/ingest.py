import json
import os
import logging
import boto3
from src.common import parse_lead

logger = logging.getLogger()
logger.setLevel(os.getenv("LOG_LEVEL", "INFO"))

sqs = boto3.client("sqs")


def handler(event, context):
    try:
        body = event.get("body", event)
        if event.get("isBase64Encoded"):
            return _response(400, {"message": "Base64 request bodies are not supported by this starter"})

        lead = parse_lead(body)
        queue_url = os.environ["LEAD_QUEUE_URL"]
        result = sqs.send_message(
            QueueUrl=queue_url,
            MessageBody=json.dumps(lead),
        )
        logger.info("Lead accepted for asynchronous processing; message_id=%s", result.get("MessageId"))
        return _response(202, {
            "message": "Lead accepted for asynchronous processing",
            "messageId": result.get("MessageId"),
        })
    except ValueError as exc:
        return _response(400, {"message": str(exc)})
    except Exception:
        logger.exception("Failed to enqueue lead")
        return _response(500, {"message": "Unable to accept lead"})


def _response(status, payload):
    return {
        "statusCode": status,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(payload),
    }
