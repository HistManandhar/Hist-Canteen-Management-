
from starlette.middleware.sessions import SessionMiddleware
import os
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.database import engine, Base
from app import models
from app.routers import home
from app.routers import auth
from app.routers import menu
from app.routers import admin
from app.routers import cart
from app.routers import orders

# Create FastAPI application
app = FastAPI(
    title="Hist Canteen Management System"
)
load_dotenv()

app.add_middleware(
    SessionMiddleware,
    secret_key=os.getenv("SECRET_KEY")
)
app.mount("/static", StaticFiles(directory="static"), name="static")

# Create database tables
Base.metadata.create_all(bind=engine)
app.include_router(home.router)
app.include_router(auth.router)
app.include_router(menu.router)
app.include_router(admin.router)
app.include_router(cart.router)
app.include_router(orders.router)