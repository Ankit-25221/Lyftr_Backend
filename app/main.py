from sqlalchemy import text
from fastapi import FastAPI, Request, Header, HTTPException
from fastapi.responses import PlainTextResponse
import hmac
import hashlib
import json
from datetime import datetime

from app.config import settings
from app.schemas import WebhookPayload
from app.models import init_db, engine
from app.logging_utils import JSONLogMiddleware
from app import storage

app = FastAPI()

# Register logging middleware
app.add_middleware(JSONLogMiddleware)

# Run on app startup
@app.on_event("startup")
def startup_event():
    init_db()

def verify_signature(raw_body: bytes, signature: str) -> bool:
    """
    Verify HMAC-SHA256 signature.
    """
    if not signature:
        return False

    expected = hmac.new(
        settings.WEBHOOK_SECRET.encode(),
        raw_body,
        hashlib.sha256
    ).hexdigest()

    return hmac.compare_digest(expected, signature)



@app.post("/webhook")
async def webhook(
    request: Request,
    x_signature: str = Header(None)
):
    raw_body = (await request.body()).strip()

    
    if not verify_signature(raw_body, x_signature):
        request.state.log_extra = {"result": "invalid_signature"}
        raise HTTPException(status_code=401, detail="invalid signature")

    
    try:
        payload = WebhookPayload(**json.loads(raw_body))
    except Exception:
        request.state.log_extra = {"result": "validation_error"}
        raise HTTPException(status_code=422, detail="validation error")

    
    data = {
        "message_id": payload.message_id,
        "from_msisdn": payload.from_,
        "to_msisdn": payload.to,
        "ts": payload.ts,
        "text": payload.text,
        "created_at": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
    }

    
    created = storage.insert_message(data)

    request.state.log_extra = {
        "message_id": payload.message_id,
        "dup": not created,
        "result": "created" if created else "duplicate"
    }

    return {"status": "ok"}



@app.get("/messages")
def get_messages(
    limit: int = 50,
    offset: int = 0,
    from_: str = None,
    since: str = None,
    q: str = None,
):
    limit = min(max(limit, 1), 100)
    offset = max(offset, 0)

    return storage.list_messages(
        limit=limit,
        offset=offset,
        from_=from_,
        since=since,
        q=q
    )



@app.get("/stats")
def get_stats():
    return storage.stats()



@app.get("/health/live")
def live():
    return PlainTextResponse("OK")

@app.get("/health/ready")
def ready():
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except Exception:
        return PlainTextResponse("DB not ready", status_code=503)

    if not settings.WEBHOOK_SECRET:
        return PlainTextResponse("Secret missing", status_code=503)

    return PlainTextResponse("OK")
