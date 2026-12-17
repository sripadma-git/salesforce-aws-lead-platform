import json
import re

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

REQUIRED_FIELDS = ("lastName", "company")


def parse_lead(body):
    if isinstance(body, str):
        try:
            body = json.loads(body)
        except json.JSONDecodeError as exc:
            raise ValueError("Request body must be valid JSON") from exc

    if not isinstance(body, dict):
        raise ValueError("Request body must be a JSON object")

    lead = {
        "FirstName": _clean(body.get("firstName")),
        "LastName": _clean(body.get("lastName")),
        "Company": _clean(body.get("company")),
        "Email": _clean(body.get("email")),
        "Phone": _clean(body.get("phone")),
        "LeadSource": _clean(body.get("leadSource")),
    }

    missing = [field for field in REQUIRED_FIELDS if not lead.get(
        "LastName" if field == "lastName" else "Company"
    )]
    if missing:
        raise ValueError("Missing required field(s): " + ", ".join(missing))

    if lead["Email"] and not EMAIL_RE.match(lead["Email"]):
        raise ValueError("Email address is not valid")

    return {key: value for key, value in lead.items() if value}


def _clean(value):
    if value is None:
        return ""
    if not isinstance(value, (str, int, float)):
        raise ValueError("Lead fields must be simple text values")
    return str(value).strip()
