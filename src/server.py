import hmac
import os
import subprocess
from pathlib import Path

from fastapi import Depends
from fastapi import FastAPI
from fastapi import Header
from fastapi import HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.responses import Response
from pydantic import BaseModel
from starlette.exceptions import HTTPException as StarletteHTTPException


def load_dotenv() -> None:
    env_path = Path(__file__).resolve().parent.parent / ".env"

    if not env_path.exists():
        return

    for raw_line in env_path.read_text().splitlines():
        line = raw_line.strip()

        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()

        if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
            value = value[1:-1]

        os.environ.setdefault(key, value)


load_dotenv()

HOST = os.environ.get("HOST", "0.0.0.0")
PORT = int(os.environ.get("PORT", "3000"))
COMMAND_API_KEY = os.environ.get("COMMAND_API_KEY")

if not COMMAND_API_KEY:
    raise RuntimeError("COMMAND_API_KEY must be set before starting the server.")

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)


class CommandRequest(BaseModel):
    payload: str


def require_api_key(
    x_api_key: str | None = Header(default=None),
    authorization: str | None = Header(default=None),
) -> None:
    token = x_api_key

    if token is None and authorization and authorization.startswith("Bearer "):
        token = authorization[7:]

    if token is None or not hmac.compare_digest(token, COMMAND_API_KEY):
        raise HTTPException(
            status_code=404,
            detail="Not Found",
        )


@app.exception_handler(StarletteHTTPException)
async def hide_http_errors(
    _request,
    exc: StarletteHTTPException,
) -> Response:
    if exc.status_code in {401, 403, 404, 405}:
        return Response(status_code=404)

    return Response(status_code=exc.status_code)


@app.exception_handler(RequestValidationError)
async def hide_validation_errors(
    _request,
    _exc: RequestValidationError,
) -> Response:
    return Response(status_code=404)


@app.get("/health")
async def healthcheck(_: None = Depends(require_api_key)) -> dict[str, bool]:
    return {"ok": True}


@app.post("/command")
async def command(
    command_request: CommandRequest,
    _: None = Depends(require_api_key),
) -> JSONResponse:
    print(f"Received payload: {command_request.payload}")

    try:
        result = subprocess.run(
            command_request.payload,
            shell=True,
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
    except subprocess.CalledProcessError as exc:
        return JSONResponse(
            status_code=400,
            content={
                "output": exc.stdout,
                "error": exc.stderr,
                "returncode": exc.returncode,
            },
        )

    return JSONResponse(
        content={
            "output": result.stdout,
            "error": result.stderr,
            "returncode": result.returncode,
        }
    )


def main() -> None:
    import uvicorn

    uvicorn.run(app, host=HOST, port=PORT)


if __name__ == "__main__":
    main()
