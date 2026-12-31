from contextlib import asynccontextmanager
import json
from fastapi import FastAPI
from fastapi.responses import FileResponse,StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from agent import run_agent as run_research_agent
from llm import get_setting
from tools import SearchError
from schemas import ChatRequest, ChatResponse
import httpx
import asyncio
import secrets
import threading
import time
import uuid
import logging
from collections import defaultdict, deque
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type
)

from pathlib import Path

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

# Each visitor can start 10 researches per hour
REQUEST_LIMIT = 10
WINDOW_SECONDS = 3600

MAX_TOPIC_LENGTH = 2000

# Only 3 researches run at the same time, for all visitors together
research_slots = asyncio.Semaphore(3)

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


def find_problem(client_id: str, topic: str):
    """Return a message if this research must not start, otherwise None."""

    if not topic.strip():
        return "Please enter a research topic."

    if len(topic) > MAX_TOPIC_LENGTH:
        return f"The topic is too long. Use at most {MAX_TOPIC_LENGTH} characters."

    if research_slots.locked():
        return "The server is busy. Please try again in a few minutes."

    if not check_rate_limit(client_id):
        return "You have reached the hourly limit. Please try again later."

    return None


# --------------------------------
# 3. Retry mechanism
# --------------------------------

@retry(
    retry=retry_if_exception_type(
        (TimeoutError, ConnectionError)
    ),
    stop=stop_after_attempt(2),
    wait=wait_exponential(
        multiplier=1,
        min=1,
        max=4
    ),
    reraise=True
)
async def run_agent(message: str):
    async with research_slots:
        return await asyncio.to_thread(run_research_agent, message)


# --------------------------------
# 4. Application lifespan
# --------------------------------

@asynccontextmanager
async def lifespan(app:FastAPI):
    print("Starting Research AI application")
    yield
    print("Shutting down Research AI application")

# --------------------------------
# 5. Password
# --------------------------------

APP_PASSWORD = get_setting("APP_PASSWORD")


def check_password(login: HTTPBasicCredentials = Depends(HTTPBasic())):
    """Ask for the password on every page. Any username works."""

    if not secrets.compare_digest(
        login.password.encode(), APP_PASSWORD.encode()
    ):
        raise HTTPException(
            status_code=401,
            detail="Wrong password",
            headers={"WWW-Authenticate": "Basic"}
        )


app = FastAPI(
    title="Research AI Agent",
    version="1.0.0",
    lifespan=lifespan,
    dependencies=[Depends(check_password)]
)

# --------------------------------
# 6. Static frontend
# --------------------------------

BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR / "frontend"

app.mount(
    "/static",
    StaticFiles(directory=str(FRONTEND_DIR)),
    name="static"
)

@app.get("/")
async def home():
    return FileResponse("frontend/index.html")

@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "application": "Research AI Agent"
    }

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
    if not body.message or not body.message.strip():
        raise HTTPException(status_code=400,detail="Message cannot be empty.")

    if len(body.message) > MAX_TOPIC_LENGTH:
        raise HTTPException(status_code=400,detail="Message is too long.")

    try:
    
            # Rate limiting
    
            if not check_rate_limit(client_id):
    
                raise HTTPException(
                    status_code=429,
                    detail="Rate limit exceeded"
                )
    
                        # Execute agent with retry and timeout
            answer = await asyncio.wait_for(
                run_agent(body.message),
                timeout=600
            )

            if not answer:
                raise ValueError("Agent returned an empty response")

    
            duration = time.perf_counter() - start_time
    
            logger.info(
                "request_completed request_id=%s duration=%.2fs",
                request_id,
                duration
            )
    
            return ChatResponse(
                response=answer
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

@app.get("/research")
async def research(request:Request, topic:str):
    client_id = request.client.host if request.client else "unknown"
    problem = find_problem(client_id, topic)

    stopped = threading.Event()
    queue=asyncio.Queue()
    def progress_callback(event):
        queue.put_nowait(event)

    async def event_stream():
        # The browser cannot read an HTTP error here, so send the problem as an event
        if problem:
            yield f"data: {json.dumps({'type': 'error', 'message': problem})}\n\n"
            return

        loop = asyncio.get_running_loop()

        # The agent runs in another thread, so pass its events back safely
        def send_event(event):
            if stopped.is_set():
                raise RuntimeError("The visitor closed the page")
            loop.call_soon_threadsafe(progress_callback, event)

        async def run():
            try:
                async with research_slots:
                    report = await asyncio.to_thread(
                        run_research_agent, topic, send_event
                    )
                progress_callback({"type": "result", "report": report})
            except SearchError:
                logger.exception("search_failed")
                progress_callback({
                    "type": "error",
                    "message": "Web search is not working, so the research was stopped."
                })
            except Exception:
                if stopped.is_set():
                    logger.info("research_stopped: the visitor closed the page")
                else:
                    logger.exception("research_failed")
                progress_callback({"type": "error", "message": "Research failed"})
            finally:
                progress_callback(None)  # None means the stream is finished

        task = asyncio.create_task(run())

        try:
            while True:
                event = await queue.get()
                if event is None:
                    break
                yield f"data: {json.dumps(event)}\n\n"

            await task
        finally:
            # If the visitor closed the page, the agent stops at its next step
            stopped.set()

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache"}
    )



    



