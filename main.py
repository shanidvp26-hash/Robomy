from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
import secrets
import signal
import sys

from gpio_control import DoorRelay

app = FastAPI(title="Office Door Control API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

security = HTTPBasic()
door = DoorRelay()

USERNAME = "admin"
PASSWORD = "admin123"


def authenticate(credentials: HTTPBasicCredentials = Depends(security)):
    if not (
        secrets.compare_digest(credentials.username, USERNAME)
        and secrets.compare_digest(credentials.password, PASSWORD)
    ):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return credentials.username


# Login Page
@app.get("/", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})


# Door Control Page
@app.get("/control", response_class=HTMLResponse)
def control_page(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/door/open")
def open_door(user: str = Depends(authenticate)):
    door.open_door()
    return {"door": "OPEN"}


@app.post("/door/close")
def close_door(user: str = Depends(authenticate)):
    door.close_door()
    return {"door": "CLOSED"}


@app.get("/door/status")
def door_status(user: str = Depends(authenticate)):
    return {"door": door.get_status()}


def shutdown_handler(sig, frame):
    door.cleanup()
    sys.exit(0)


signal.signal(signal.SIGINT, shutdown_handler)
signal.signal(signal.SIGTERM, shutdown_handler)
