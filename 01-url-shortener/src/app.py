from fastapi import FastAPI
import random
import string
from pydantic import BaseModel, AnyHttpUrl, HttpUrl
from fastapi.responses import RedirectResponse
from fastapi import HTTPException, status
from src.ids import encode, decode
from src.db import make_pool
from src.repository import LinkRepository
from contextlib import asynccontextmanager
import re


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Context manager for lifespan of the app."""
    app.state.client = make_pool()
    app.state.client.wait()
    yield
    app.state.client.close()

app = FastAPI(lifespan=lifespan)

class ShortenRequest(BaseModel):
    url: AnyHttpUrl

def validate_url_regex(url):
    pattern = r'^https?://(?:[-\w.])+(?:[:\d]+)?(?:/[\w/_.]*)?(?:\?[\w&=%.]*)?(?:#\w*)?$'
    return re.match(pattern, url)

@app.post("/shorten", status_code=201)
def shorten(request: ShortenRequest):  # TODO: add a Pydantic body model (HttpUrl gives you the 422)
    """Body: {"url": "<http(s) url>"}
    201 -> {"code": str, "short_url": str}
    422 -> body missing, or url is not a valid http/https URL
    """
    # if not validate_url_regex(str(request.url)):
    #     raise HTTPException(
    #         status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
    #         detail="Invalid URL. Must be a valid http/https URL",
    #     )
    linkRepository = LinkRepository(app.state.client)
    id = linkRepository.create(str(request.url))
    code = encode(id)
    return {"code": code, "short_url": f"http://localhost:8000/{code}"}


@app.get("/{code}")
def redirect(code: str):
    """302 with Location header = stored long URL.
    404 if the code is unknown."""
    try:
        id = decode(code)
    except ValueError:
        raise HTTPException(status_code=404, detail="Code not found")
    linkRepository = LinkRepository(app.state.client)
    long_url = linkRepository.get(id)
    if not long_url:
        raise HTTPException(status_code=404, detail="Code not found")

    return RedirectResponse(url=long_url, status_code=302)

