# Salesforce–AWS Lead Management Integration Platform

A starter implementation for an event-driven lead intake workflow:

1. API Gateway receives a lead submission.
2. An ingestion Lambda validates the payload and publishes it to SQS.
3. A worker Lambda consumes the message and creates a Lead in Salesforce using the Salesforce OAuth 2.0 Client Credentials flow.
4. Failed messages are retried by SQS and eventually sent to a dead-letter queue (DLQ).
5. CloudWatch captures Lambda logs and metrics.

> This is a runnable project scaffold, not evidence of a deployed or completed project. You must configure a Salesforce Connected App / External Client App for the OAuth client-credentials flow and deploy it into your own AWS account before it can work end-to-end.

## Architecture

`Client -> API Gateway -> Ingest Lambda -> SQS -> Worker Lambda -> Salesforce REST API`

SQS redrive policy routes repeatedly failing messages to a DLQ.

## Repository layout

- `template.yaml` — AWS SAM infrastructure (API, two Lambdas, SQS, DLQ, IAM permissions)
- `src/ingest.py` — validates requests and enqueues lead data
- `src/worker.py` — gets a Salesforce access token and creates a Lead
- `src/common.py` — shared response and validation helpers
- `events/lead.json` — sample API request
- `tests/` — basic unit tests
- `.env.example` — configuration reference for local testing
- `samconfig.toml.example` — optional SAM deployment configuration

## Prerequisites

- AWS account with permission to create API Gateway, Lambda, SQS, IAM roles and CloudWatch log groups.
- AWS CLI configured for the target account and region.
- AWS SAM CLI installed.
- Python 3.12.
- Salesforce Developer Edition or another Salesforce org where you can configure an OAuth client.
- A Salesforce integration user with permission to create Lead records.

## Salesforce configuration

Configure an OAuth client in Salesforce:

1. In Salesforce Setup, create/configure a Connected App or External Client App that supports OAuth 2.0 Client Credentials.
2. Enable the client-credentials flow and assign a dedicated integration user as the run-as user, following your org's current Salesforce setup screens.
3. Grant the required API scope (typically `api`) and ensure the integration user has API access and Create permission on the Lead object.
4. Obtain the consumer key and consumer secret.
5. Use your org's My Domain host as `SALESFORCE_LOGIN_URL`, for example `https://your-domain.my.salesforce.com`. Do not use a made-up domain.
6. Confirm your Salesforce API version is supported by your org; the template defaults to `v60.0`.

Salesforce setup screens and policy can vary by org. Never commit credentials to GitHub.

## Deploy to AWS

From this project directory:

```bash
sam build
sam deploy --guided
```

During guided deployment, provide:
- `SalesforceLoginUrl`: your Salesforce My Domain URL, e.g. `https://your-domain.my.salesforce.com`
- `SalesforceClientId`: consumer key
- `SalesforceClientSecret`: consumer secret
- `SalesforceApiVersion`: default `v60.0`
- `StageName`: default `prod`

SAM stores deployment configuration locally in `samconfig.toml`. Do not commit this file if it contains sensitive parameter values. For a production implementation, move the Salesforce secret to AWS Secrets Manager and grant the worker narrowly scoped access instead of passing it as a stack parameter.

## Test the API

After deployment, copy the API URL from the SAM outputs and send:

```bash
curl -X POST "YOUR_API_URL/leads" \
  -H "Content-Type: application/json" \
  -d @events/lead.json
```

Expected response: HTTP 202 with a message that the lead was accepted for asynchronous processing. This confirms queue acceptance, not Salesforce creation.

Check:
- CloudWatch log group for `LeadIngestFunction`
- CloudWatch log group for `SalesforceLeadWorker`
- SQS queue and DLQ metrics
- Salesforce Leads list for the created record

## Sample request

```json
{
  "firstName": "Padma",
  "lastName": "Example",
  "company": "Example Logistics",
  "email": "padma@example.com",
  "phone": "+910000000000",
  "leadSource": "Web"
}
```

Use test data only. Do not submit real customer personal data into a demo environment.

## Local tests

```bash
python -m unittest discover -s tests -v
```

The tests validate request parsing and field checks. They do not contact AWS or Salesforce.

## Important limitations before production

- Add API authentication/authorization (for example, a Cognito authorizer or a properly authenticated upstream caller). The sample API is intentionally a learning scaffold and should not be exposed publicly with real data as-is.
- Store Salesforce credentials in AWS Secrets Manager and rotate them.
- Add idempotency/deduplication (for example, a stable external ID and Salesforce upsert) to prevent duplicate Leads on retries.
- Add PII-safe structured logging, alarms, dashboards, throttling, and operational runbooks.
- Review Salesforce API limits, SQS retention/redrive settings, IAM permissions, and data-protection requirements.
- Validate all fields against your actual Salesforce Lead configuration and required fields.

## Resume integrity

You can keep this ZIP as a project starter and set it up later. Only describe it as an implemented project on your resume after you have deployed it, verified a Lead is created in Salesforce, tested retry/DLQ behaviour, and can explain the architecture and troubleshooting.
