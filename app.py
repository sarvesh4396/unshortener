from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from utils import ALERTS_TEMPLATES, valid_url
import httpx

app = FastAPI()

# Create and manage a shared async HTTP client for connection pooling
@app.on_event("startup")
async def startup_event():
    app.state.http_client = httpx.AsyncClient(timeout=10.0)

@app.on_event("shutdown")
async def shutdown_event():
    await app.state.http_client.aclose()

templates = Jinja2Templates(directory="templates/", autoescape=False)


@app.get("/", response_class=HTMLResponse)
def start_page(request: Request):
    return templates.TemplateResponse("index.html", context={"request": request})


@app.post("/", response_class=HTMLResponse)
async def unshorten(request: Request, url: str = Form("")):
    if not valid_url(url):
        return templates.TemplateResponse(
            "index.html",
            context={
                "request": request,
                "final_text": ALERTS_TEMPLATES["error"].format("Not a valid LINK"),
            },
        )

    try:
        # Reuse the shared async HTTP client to avoid blocking the event loop
        response = await app.state.http_client.head(url, follow_redirects=True)
        if response.status_code == 200:
            link = str(response.url)
            return templates.TemplateResponse(
                "index.html",
                context={
                    "request": request,
                    "final_text": ALERTS_TEMPLATES["success"].format(link, link, link),
                },
            )
        else:
            return templates.TemplateResponse(
                "index.html",
                context={
                    "request": request,
                    "final_text": ALERTS_TEMPLATES["error"].format(
                        f"Status Code: {response.status_code}"
                    ),
                },
            )
    except Exception as e:
        return templates.TemplateResponse(
            "index.html",
            context={
                "request": request,
                "final_text": ALERTS_TEMPLATES["error"].format(e),
            },
        )
