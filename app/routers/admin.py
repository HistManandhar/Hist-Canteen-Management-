
import os
import uuid

from fastapi import APIRouter, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from app.database import SessionLocal
from app.models import FoodItem, Order
from sqlalchemy import func
from datetime import datetime, timezone
router = APIRouter()

templates = Jinja2Templates(directory="templates")




# Admin Dashboard
@router.get("/admin")
def admin_dashboard(request: Request):

    db = SessionLocal()

    try:
        food_items = db.query(FoodItem).all()

        total_orders = db.query(Order).count()

        pending_orders = db.query(Order).filter(
            Order.status == "Pending"
        ).count()

        completed_orders = db.query(Order).filter(
            Order.status == "Completed"
        ).count()

        total_food_items = db.query(FoodItem).count()

        # Total Revenue from Completed Orders
        total_revenue = db.query(
            func.coalesce(func.sum(Order.total_price), 0)
        ).filter(
            Order.status == "Completed"
        ).scalar()

        # Today's Revenue (UTC)
        today = datetime.now(timezone.utc).date()

        today_revenue = db.query(
            func.coalesce(func.sum(Order.total_price), 0)
        ).filter(
            Order.status == "Completed",
            func.date(Order.created_at) == today
        ).scalar()

        # Monthly Revenue (UTC)
        now = datetime.now(timezone.utc)

        monthly_revenue = db.query(
            func.coalesce(func.sum(Order.total_price), 0)
        ).filter(
            Order.status == "Completed",
            func.extract("month", Order.created_at) == now.month,
            func.extract("year", Order.created_at) == now.year
        ).scalar()

        return templates.TemplateResponse(
            request=request,
            name="admin.html",
            context={
                "food_items": food_items,
                "total_orders": total_orders,
                "pending_orders": pending_orders,
                "completed_orders": completed_orders,
                "total_food_items": total_food_items,
                "total_revenue": total_revenue,
                "today_revenue": today_revenue,
                "monthly_revenue": monthly_revenue
            }
        )

    finally:
        db.close()





# Add Food Page
@router.get("/admin/food/add")
def add_food_page(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="add_food.html",
        context={}
    )


# Save Food Item
@router.post("/admin/food/add")
async def add_food(request: Request):

    form = await request.form()

    name = form.get("name")
    description = form.get("description")
    price = float(form.get("price"))

    image_file = form.get("image")
    image_path = None

    if image_file and image_file.filename:

        extension = os.path.splitext(
            image_file.filename
        )[1].lower()

        if extension not in [".jpg", ".jpeg", ".png", ".webp"]:
            return RedirectResponse(
                url="/admin/food/add",
                status_code=303
            )

        filename = f"{uuid.uuid4().hex}{extension}"

        upload_directory = "static/images"
        os.makedirs(upload_directory, exist_ok=True)

        file_path = os.path.join(
            upload_directory,
            filename
        )

        with open(file_path, "wb") as file:
            file.write(await image_file.read())

        image_path = f"images/{filename}"

    db = SessionLocal()

    try:
        new_food = FoodItem(
            name=name,
            description=description,
            price=price,
            image=image_path,
            available=1
        )

        db.add(new_food)
        db.commit()

        return RedirectResponse(
            url="/admin",
            status_code=303
        )

    finally:
        db.close()
# Toggle Food Availability
@router.post("/admin/food/toggle/{food_id}")
def toggle_food_availability(food_id: int):

    db = SessionLocal()

    try:
        food = db.query(FoodItem).filter(
            FoodItem.id == food_id
        ).first()

        if food:
            if food.available == 1:
                food.available = 0
            else:
                food.available = 1

            db.commit()

        return RedirectResponse(
            url="/admin",
            status_code=303
        )

    finally:
        db.close()

# Delete Food Item
@router.post("/admin/food/delete/{food_id}")
def delete_food(food_id: int):

    db = SessionLocal()

    try:
        food = db.query(FoodItem).filter(
            FoodItem.id == food_id
        ).first()

        if food:
            db.delete(food)
            db.commit()

        return RedirectResponse(
            url="/admin",
            status_code=303
        )

    finally:
        db.close()


# Edit Food Page
@router.get("/admin/food/edit/{food_id}")
def edit_food_page(food_id: int, request: Request):

    db = SessionLocal()

    try:
        food = db.query(FoodItem).filter(
            FoodItem.id == food_id
        ).first()

        if not food:
            return RedirectResponse(
                url="/admin",
                status_code=303
            )

        return templates.TemplateResponse(
            request=request,
            name="edit_food.html",
            context={
                "food": food
            }
        )

    finally:
        db.close()


# Update Food Item
@router.post("/admin/food/edit/{food_id}")
async def update_food(food_id: int, request: Request):

    form = await request.form()

    name = form.get("name")
    description = form.get("description")
    price = float(form.get("price"))

    image_file = form.get("image")

    db = SessionLocal()

    try:
        food = db.query(FoodItem).filter(
            FoodItem.id == food_id
        ).first()

        if not food:
            return RedirectResponse(
                url="/admin",
                status_code=303
            )

        # Update food information
        food.name = name
        food.description = description
        food.price = price

        # Upload new image if selected
        if image_file and image_file.filename:

            extension = os.path.splitext(
                image_file.filename
            )[1].lower()

            if extension not in [".jpg", ".jpeg", ".png", ".webp"]:
                return RedirectResponse(
                    url=f"/admin/food/edit/{food_id}",
                    status_code=303
                )

            filename = f"{uuid.uuid4().hex}{extension}"

            upload_directory = "static/images"
            os.makedirs(upload_directory, exist_ok=True)

            file_path = os.path.join(
                upload_directory,
                filename
            )

            with open(file_path, "wb") as file:
                file.write(await image_file.read())

            food.image = f"images/{filename}"

        db.commit()

        return RedirectResponse(
            url="/admin",
            status_code=303
        )

    finally:
        db.close()

# Admin - View All Orders
@router.get("/admin/orders")
def admin_orders(request: Request):

    db = SessionLocal()

    try:
        orders = (
            db.query(Order)
            .order_by(Order.created_at.desc())
            .all()
        )

        return templates.TemplateResponse(
            request=request,
            name="admin_orders.html",
            context={
                "orders": orders
            }
        )

    finally:
        db.close()

# Admin - Update Order Status
@router.post("/admin/orders/update/{order_id}")
async def update_order_status(order_id: int, request: Request):

    form = await request.form()
    new_status = form.get("status")

    allowed_statuses = [
        "Pending",
        "Preparing",
        "Ready",
        "Completed"
    ]

    if new_status not in allowed_statuses:
        return RedirectResponse(
            url="/admin/orders",
            status_code=303
        )

    db = SessionLocal()

    try:
        order = db.query(Order).filter(
            Order.id == order_id
        ).first()

        if order:
            order.status = new_status
            db.commit()

        return RedirectResponse(
            url="/admin/orders",
            status_code=303
        )

    finally:
        db.close()
