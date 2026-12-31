
from fastapi import FastAPI, HTTPException, Request
from contextlib import asynccontextmanager

from agent import agent
from schemas import ChatRequest, ChatResponse

import httpx
import asyncio
import time
import uuid
import logging

from collections import defaultdict, deque
from tenacity import retry, stop_after_attempt, wait_exponential


# --------------------------------
# 1. Logging configuration
# --------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)

logger = logging.getLogger("ai-agent")


# --------------------------------
# 2. Rate limiting
# --------------------------------

REQUEST_LIMIT = 10
WINDOW_SECONDS = 60

request_times = defaultdict(deque)


def check_rate_limit(client_id: str) -> bool:

    now = time.time()

    times = request_times[client_id]

    while times and now - times[0] >= WINDOW_SECONDS:
        times.popleft()

    if len(times) >= REQUEST_LIMIT:
        return False

    times.append(now)

    return True


# --------------------------------
# 3. Retry mechanism
# --------------------------------

@retry(
    stop=stop_after_attempt(2),
    wait=wait_exponential(
        multiplier=1,
        min=1,
        max=4
    )
)
async def run_agent(message: str):

    return await agent.ainvoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": message
                }
            ]
        }
    )


# --------------------------------
# 4. Application lifespan
# --------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):

    logger.info("Application starting...")

    yield

    logger.info("Application shutting down...")


# --------------------------------
# 5. FastAPI application
# --------------------------------

app = FastAPI(
    title="AI Agent API",
    version="1.0.0",
    lifespan=lifespan
)


# --------------------------------
# 6. Health check
# --------------------------------

@app.get("/health")
async def health():

    return {
        "status": "ok"
    }


# --------------------------------
# 7. Readiness check
# --------------------------------

@app.get("/ready")
async def ready():

    try:

        async with httpx.AsyncClient() as client:

            response = await client.get(
                "http://localhost:11434/api/tags",
                timeout=2.0
            )

            response.raise_for_status()

            return {
                "status": "ready"
            }

    except (httpx.HTTPError, asyncio.TimeoutError):

        raise HTTPException(
            status_code=503,
            detail="LLM service is not ready"
        )


# --------------------------------
# 8. Chat endpoint
# --------------------------------

@app.post("/chat", response_model=ChatResponse)
async def chat(request: Request, body: ChatRequest):

    request_id = str(uuid.uuid4())

    start_time = time.perf_counter()

    client_id = (
        request.client.host
        if request.client
        else "unknown"
    )

    logger.info(
        "request_started request_id=%s",
        request_id
    )

    try:

        # Rate limiting

        if not check_rate_limit(client_id):

            raise HTTPException(
                status_code=429,
                detail="Rate limit exceeded"
            )

        # Execute agent with retry and timeout

        result = await asyncio.wait_for(
            run_agent(body.message),
            timeout=30
        )

        answer = result["messages"][-1].content

        duration = time.perf_counter() - start_time

        logger.info(
            "request_completed request_id=%s duration=%.2fs",
            request_id,
            duration
        )

        return ChatResponse(
            answer=answer
        )

    except HTTPException:

        raise

    except asyncio.TimeoutError:

        logger.exception(
            "agent_timeout request_id=%s",
            request_id
        )

        raise HTTPException(
            status_code=504,
            detail="Agent request timed out"
        )

    except Exception:

        logger.exception(
            "agent_failed request_id=%s",
            request_id
        )

        raise HTTPException(
            status_code=500,
            detail="Agent execution failed"
        )
