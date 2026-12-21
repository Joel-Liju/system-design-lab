from fastapi import FastAPI
import random
import string
from pydantic import BaseModel
from fastapi.responses import RedirectResponse
from fastapi import HTTPException, status

app = FastAPI()

# In-memory store: code -> long_url. Replaced by Postgres in 1.3.
STORE: dict[str, str] = {}

ALPHABET =  string.digits + string.ascii_uppercase + string.ascii_lowercase  # 62 chars

class ShortenRequest(BaseModel):
    url: str

def generate_code() -> str:
    """Return a new short code not already in STORE.
    Contract: non-empty, URL-safe, unique among stored codes.
    Keep it simple. Proper ID generation is session 1.2.
    """
    while True:
        code = ''.join(random.choices(ALPHABET, k=8))
        if code not in STORE:
            return code


@app.post("/shorten", status_code=201)
def shorten(request: ShortenRequest):  # TODO: add a Pydantic body model (HttpUrl gives you the 422)
    """Body: {"url": "<http(s) url>"}
    201 -> {"code": str, "short_url": str}
    422 -> body missing, or url is not a valid http/https URL
    """
    if not request.url.startswith(("http://", "https://")):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Invalid order ID"
        )
    code = generate_code()
    STORE[code] = request.url
    return {"code": code, "short_url": f"http://localhost:8000/{code}"}


@app.get("/{code}")
def redirect(code: str):
    """302 with Location header = stored long URL.
    404 if the code is unknown."""
    if code not in STORE:
        raise HTTPException(status_code=404, detail="Code not found")

    return RedirectResponse(url=STORE[code], status_code=302)
    
    