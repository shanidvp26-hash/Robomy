# FastAPI server + login + door APIs with Frontend calling

from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Request



import secrets
import signal
import sys

from gpio_control import DoorRelay

app = FastAPI(title="Office Door Control API")

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # allow all origins (development only)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---- Frontend setup ----
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

security = HTTPBasic()
door = DoorRelay()

USERNAME = "admin"
PASSWORD = "admin123"


def authenticate(credentials: HTTPBasicCredentials = Depends(security)):
    correct_user = secrets.compare_digest(credentials.username, USERNAME)
    correct_pass = secrets.compare_digest(credentials.password, PASSWORD)

    if not (correct_user and correct_pass):
        raise HTTPException(status_code=401, detail="Invalid username or password")

    return credentials.username


# ---- FRONTEND PAGE ----
@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse(
        "index.html",
        {"request": request}
    )

# Add route to load your HTML page
@app.get("/", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})



# ---- API ENDPOINTS ----
@app.post("/door/open")
def open_door(user: str = Depends(authenticate)):
    door.open_door()
    return {"user": user, "door": "OPEN"}


@app.post("/door/close")
def close_door(user: str = Depends(authenticate)):
    door.close_door()
    return {"user": user, "door": "CLOSED"}


@app.get("/door/status")
def door_status(user: str = Depends(authenticate)):
    return {"user": user, "door": door.get_status()}


# ---- Graceful shutdown ----
def shutdown_handler(sig, frame):
    door.cleanup()
    sys.exit(0)


signal.signal(signal.SIGINT, shutdown_handler)
signal.signal(signal.SIGTERM, shutdown_handler)
