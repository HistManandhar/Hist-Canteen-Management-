
from fastapi import APIRouter, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from app.database import SessionLocal
from app.models import Order

router = APIRouter()

templates = Jinja2Templates(directory="templates")


@router.get("/orders")
def my_orders(request: Request):

    student_id = request.session.get("student_id")

    if not student_id:
        return RedirectResponse("/login", status_code=303)

    db = SessionLocal()

    try:
        orders = (
            db.query(Order)
            .filter(Order.student_id == student_id)
            .order_by(Order.created_at.desc())
            .all()
        )

        return templates.TemplateResponse(
            request=request,
            name="orders.html",
            context={"orders": orders}
        )

    finally:
        db.close()

# Student - Order Confirmation
@router.get("/orders/confirmation/{order_id}")
def order_confirmation(order_id: int, request: Request):

    student_id = request.session.get("student_id")

    if not student_id:
        return RedirectResponse("/login", status_code=303)

    db = SessionLocal()

    try:
        order = db.query(Order).filter(
            Order.id == order_id,
            Order.student_id == student_id
        ).first()

        if not order:
            return RedirectResponse("/orders", status_code=303)

        return templates.TemplateResponse(
            request=request,
            name="order_confirmation.html",
            context={
                "order": order
            }
        )

    finally:
        db.close()

# Student - Cancel Order
@router.post("/orders/cancel/{order_id}")
def cancel_order(order_id: int, request: Request):

    student_id = request.session.get("student_id")

    if not student_id:
        return RedirectResponse("/login", status_code=303)

    db = SessionLocal()

    try:
        order = db.query(Order).filter(
            Order.id == order_id,
            Order.student_id == student_id
        ).first()

        if not order:
            return RedirectResponse("/orders", status_code=303)

        # Only Pending orders can be cancelled
        if order.status == "Pending":
            order.status = "Cancelled"
            db.commit()

        return RedirectResponse("/orders", status_code=303)

    finally:
        db.close()

# Student - Get Latest Order Statuses
@router.get("/orders/status-updates")
def order_status_updates(request: Request):

    student_id = request.session.get("student_id")

    if not student_id:
        return {"error": "Please login"}

    db = SessionLocal()

    try:
        orders = db.query(Order).filter(
            Order.student_id == student_id
        ).order_by(Order.created_at.desc()).all()

        return {
            "orders": [
                {
                    "id": order.id,
                    "status": order.status
                }
                for order in orders
            ]
        }

    finally:
        db.close()
