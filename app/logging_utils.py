import logging
import json
import time
import uuid
from starlette.middleware.base import BaseHTTPMiddleware

# Create logger
logger = logging.getLogger("app")
logger.setLevel(logging.INFO)

handler = logging.StreamHandler()
handler.setFormatter(logging.Formatter("%(message)s"))
logger.addHandler(handler)

class JSONLogMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        start_time = time.time()

        # Unique request id
        request_id = str(uuid.uuid4())
        request.state.request_id = request_id

        response = await call_next(request)

        latency_ms = int((time.time() - start_time) * 1000)

        log_entry = {
            "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "level": "INFO",
            "request_id": request_id,
            "method": request.method,
            "path": request.url.path,
            "status": response.status_code,
            "latency_ms": latency_ms,
        }

        # Add extra fields 
        extra = getattr(request.state, "log_extra", None)
        if extra:
            log_entry.update(extra)

        logger.info(json.dumps(log_entry))

        return response
