import time
from collections import defaultdict, deque
from fastapi import  HTTPException, Request

request_log = defaultdict(deque)


def rate_limit_router(request: Request):
    client_ip = request.client.host if request.client else "unknown"
    now = time.monotonic()
    history = request_log[client_ip]

    while history and now - history[0] > 60:
        history.popleft()

    if len(history) >= 10:  
        raise HTTPException(status_code=429, detail="Too many requests on this router")

    history.append(now)