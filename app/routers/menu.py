
from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates

from app.database import SessionLocal
from app.models import FoodItem

router = APIRouter()

templates = Jinja2Templates(directory="templates")


@router.get("/menu")
def menu_page(request: Request):

    db = SessionLocal()

    try:
        food_items = db.query(FoodItem).filter(
            FoodItem.available == 1
        ).all()

        return templates.TemplateResponse(
            request=request,
            name="menu.html",
            context={
                "food_items": food_items
            }
        )

    finally:
        db.close()
