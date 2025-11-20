import os
from fastapi import Request
from typing import Tuple, Dict
from twilio.request_validator import RequestValidator

async def extract_twilio_fields(request: Request) -> Tuple[str, str]:
    form = await request.form()
    from_number = (form.get("From") or form.get("from") or "").strip()
    body = (form.get("Body") or form.get("body") or "").strip()
    if from_number.startswith("whatsapp:"):
        from_number = from_number.split(":", 1)[1]
    return from_number, body

async def validate_twilio_request(request: Request) -> bool:
    """Validate Twilio signature if TWILIO_AUTH_TOKEN is provided in env.
       Returns True if valid or if TWILIO_AUTH_TOKEN is not set (skip validation).
    """
    token = os.getenv("TWILIO_AUTH_TOKEN")
    if not token:
        return True
    # Twilio signs requests using the full URL and POST params
    validator = RequestValidator(token)
    signature = request.headers.get("X-Twilio-Signature", "")
    # FastAPI request.url is a starlette URL object
    url = str(request.url)
    form = await request.form()
    # form is a starlette.datastructures.FormData -> dict-like
    params = {k: v for k, v in form.items()}
    return validator.validate(url, params, signature)
