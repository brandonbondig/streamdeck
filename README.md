# Streamdeck Command Endpoint

Minimal FastAPI scaffold for a future command endpoint.

## Install

```bash
python3 -m pip install -r requirements.txt
```

## Run

```bash
COMMAND_API_KEY=replace-with-a-long-random-secret \
uvicorn src.server:app --host 0.0.0.0 --port 3000
```

The server binds to `0.0.0.0:3000` by default.
The server will refuse to start unless `COMMAND_API_KEY` is set.
FastAPI docs and OpenAPI are disabled.

Optional environment variables:

- `HOST`
- `PORT`
- `COMMAND_API_KEY`

The server also auto-loads these values from a project-level `.env` file when you run `python src/server.py` or `uvicorn src.server:app`.

## Endpoints

### `GET /health`

Returns a simple health response.
Requires the same API key as `/command`.

### `POST /command`

Accepts a JSON payload containing a `payload` string and executes it.
Requires either an `x-api-key` header or `authorization: Bearer ...`.
Unauthenticated, malformed, and unknown routes intentionally return an empty `404`.

Example:

```bash
curl -X GET http://127.0.0.1:3000/health \
  -H 'x-api-key: replace-with-a-long-random-secret'
```

```bash
curl -X POST http://127.0.0.1:3000/command \
  -H 'content-type: application/json' \
  -H 'x-api-key: replace-with-a-long-random-secret' \
  -d '{"payload":"echo hello"}'
```
